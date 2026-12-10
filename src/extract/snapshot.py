"""공개 사례의 한 실행을 JSON 파일에 기록하고, 모델 없이 다시 읽는다."""

import json
import math
from dataclasses import asdict, fields
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.extract.dialogue import read_dialogue
from src.extract.retry import Attempt, Issue, RunResult
from src.extract.slots import parse_slots
from src.formula.build import build_case
from src.formula.case import Event
from src.formula.tree import FormatError, english_id, require_fields


def _text(value, path):
    if not isinstance(value, str) or not value.strip():
        raise FormatError(path, "빈칸이 아닌 문자열이 필요합니다")
    return value


def _record(cls, value, path):
    return require_fields(value, tuple(f.name for f in fields(cls)), path)


def _issue(value, path):
    if value is None:
        return None
    row = _record(Issue, value, path)
    return Issue(**{key: _text(v, f"{path}.{key}") for key, v in row.items()})


def _attempt(value, i):
    path = f"attempts[{i}]"
    row = _record(Attempt, value, path)
    error = _issue(row["error"], f"{path}.error")
    raw = row["raw_text"]
    if error and error.code == "call_failed":
        if raw is not None or row["usage"] is not None:
            raise FormatError(path, "응답 전 실패에는 원래 글자와 사용량이 없습니다")
    else:
        if not isinstance(raw, str) or (error and error.code != "validation"):
            raise FormatError(path, "모델의 원래 글자와 검사 결과가 필요합니다")
        usage = row["usage"]
        if not isinstance(usage, dict) or any(type(n) is not int or n < 0 for n in usage.values()):
            raise FormatError(f"{path}.usage", "사용량에는 0 이상의 정수를 씁니다")
    if raw is not None or row["model_id"] is not None:
        _text(row["model_id"], f"{path}.model_id")
    elapsed = row["elapsed_seconds"]
    if type(elapsed) not in (float, int) or elapsed < 0 or not math.isfinite(elapsed):
        raise FormatError(f"{path}.elapsed_seconds", "0 이상의 유한한 시간이 필요합니다")
    return Attempt(row["model_id"], raw, elapsed, row["usage"], error)


def _events(rows):
    if rows is None:
        return None
    if not isinstance(rows, list):
        raise FormatError("events", "사건 행 배열이 필요합니다")
    events = {}
    for i, value in enumerate(rows):
        path = f"events[{i}]"
        row = _record(Event, value, path)
        key = english_id(row["id"], f"{path}.id")
        if key in events:
            raise FormatError(f"{path}.id", "사건 ID가 중복되었습니다")
        events[key] = Event(key, _text(row["name"], f"{path}.name"))
    return tuple(events.values())


def _restore(data):
    require_fields(
        data,
        (
            "version",
            "case_id",
            "chat_text",
            "people",
            "model_id",
            "prompt_version",
            "events",
            "attempts",
            "validation_held_ids",
            "final_slots",
            "counts",
            "failure",
        ),
        "snapshot",
    )
    if type(data["version"]) is not int or data["version"] != 1:
        raise FormatError("version", "지원하는 저장본 형식 판은 1입니다")
    _text(data["case_id"], "case_id")
    dialogue = read_dialogue(_text(data["chat_text"], "chat_text"), {"people": data["people"]})
    attempts = data["attempts"]
    if not isinstance(attempts, list) or len(attempts) not in (1, 2):
        raise FormatError("attempts", "한 번 또는 두 번의 시도가 필요합니다")
    run = RunResult(
        data["model_id"],
        _text(data["prompt_version"], "prompt_version"),
        source="saved",
        events=_events(data["events"]),
        failure=_issue(data["failure"], "failure"),
        attempts=[_attempt(value, i) for i, value in enumerate(attempts)],
    )
    if run.model_id != run.attempts[-1].model_id:
        raise FormatError("model_id", "마지막으로 부른 모델과 다릅니다")
    if len(attempts) == 2 and not run.counts["first_validation_failed"]:
        raise FormatError("attempts[1]", "첫 응답이 검사에 실패한 경우에만 다시 부릅니다")
    ids = data["validation_held_ids"]
    if (
        not isinstance(ids, list)
        or not all(isinstance(v, str) for v in ids)
        or len(set(ids)) != len(ids)
    ):
        raise FormatError("validation_held_ids", "중복 없는 보류 항목 ID 목록이 필요합니다")
    last = run.attempts[-1].error
    if run.failure:
        if data["final_slots"] is not None or ids or last is None:
            raise FormatError("failure", "처리 실패에는 최종 칸과 최종 보류 항목이 없습니다")
        if last.code == "call_failed" and run.failure != last:
            raise FormatError("failure", "응답 전 실패의 위치와 사유가 시도 기록과 다릅니다")
        if last.code == "validation" and len(attempts) != 2:
            raise FormatError("attempts", "검사 실패 뒤에 다시 시킨 기록이 필요합니다")
    else:
        if run.events is None or data["final_slots"] is None:
            raise FormatError("final_slots", "성공본에는 사건 표와 최종 칸이 필요합니다")
        if bool(ids) != bool(last) or (last and (len(attempts) != 2 or last.code != "validation")):
            raise FormatError("validation_held_ids", "보류 변환과 마지막 시도의 결과가 다릅니다")
        slots = parse_slots(data["final_slots"])
        if slots.origin != "model":
            raise FormatError("slots.origin", "저장한 모델 칸에는 model을 씁니다")
        held = {item.id for row in slots.messages for item in row.items if item.status == "held"}
        if not held.issuperset(ids):
            raise FormatError("validation_held_ids", "최종 칸에서 찾을 수 없는 보류 항목입니다")
        run.case = build_case(slots, dialogue.messages, dialogue.people, run.events)
        run.final_slots = slots
        run.validation_held_ids = tuple(ids)
    counts = require_fields(data["counts"], tuple(run.counts), "counts")
    for key, expected in run.counts.items():
        if type(counts[key]) is not int or counts[key] != expected:
            raise FormatError(f"counts.{key}", "시도 기록 및 최종 칸과 집계가 다릅니다")
    return run


def save_snapshot(
    path: Path, *, case_id: str, chat_text: str, people_data: dict, result: RunResult
) -> None:
    data = {
        "version": 1,
        "case_id": case_id,
        "chat_text": chat_text,
        "people": people_data["people"],
        "model_id": result.model_id,
        "prompt_version": result.prompt_version,
        "events": [asdict(e) for e in result.events] if result.events is not None else None,
        "attempts": [asdict(a) for a in result.attempts],
        "validation_held_ids": list(result.validation_held_ids),
        "final_slots": asdict(result.final_slots) if result.final_slots is not None else None,
        "counts": result.counts,
        "failure": asdict(result.failure) if result.failure else None,
    }
    serialized = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if _restore(json.loads(serialized)).case != result.case:
        raise FormatError("chat_text", "입력과 최종 칸에서 만든 계산 결과가 실행 당시와 다릅니다")
    temp = NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False)
    temp_path = Path(temp.name)
    try:
        with temp:
            temp.write(serialized)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def replay_snapshot(path: Path) -> RunResult:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise FormatError(
            "snapshot", f"JSON {error.lineno}행 {error.colno}열: {error.msg}"
        ) from error
    return _restore(data)
