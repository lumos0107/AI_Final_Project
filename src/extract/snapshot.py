"""공개 사례의 한 실행을 JSON 파일에 기록하고, 모델 없이 다시 읽는다."""

import json
import math
from dataclasses import asdict, fields, replace
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.extract.client import ModelAttempt, ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.direct_retry import DirectRun
from src.extract.json_input import read_json
from src.extract.retry import Attempt, Issue, RunResult, run_slot_filling
from src.formula.tree import FormatError, require_fields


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


def _compare(expected, observed, path):
    if type(expected) is not type(observed):
        raise FormatError(path, "원응답 재검사와 자료형이 다릅니다")
    if isinstance(expected, dict):
        require_fields(observed, tuple(expected), path)
        for key, value in expected.items():
            _compare(value, observed[key], f"{path}.{key}")
    elif isinstance(expected, list):
        if len(expected) != len(observed):
            raise FormatError(path, "원응답 재검사와 목록 길이가 다릅니다")
        for i, value in enumerate(expected):
            _compare(value, observed[i], f"{path}[{i}]")
    elif expected != observed:
        raise FormatError(path, "원응답 재검사 결과와 다릅니다")


class _RecordedClient:
    def __init__(self, model, attempts):
        self.model = model
        self.attempts = iter(attempts)
        self.used = 0

    def call(self, *, messages, schema):
        attempt = next(self.attempts, None)
        if attempt is None:
            raise FormatError("attempts", "재검사에 필요한 시도가 없습니다")
        self.used += 1
        if attempt.raw_text is None:
            raise ModelCallError(attempt.error.reason)
        return ModelAttempt(
            attempt.raw_text, attempt.model_id, attempt.elapsed_seconds, attempt.usage
        )


def _derived(run):
    return {
        "model_id": run.model_id,
        "events": [asdict(e) for e in run.events] if run.events is not None else None,
        "final_slots": asdict(run.final_slots) if run.final_slots is not None else None,
        "validation_held_ids": list(run.validation_held_ids),
        "counts": run.counts,
        "failure": asdict(run.failure) if run.failure else None,
    }


def _restore(data, *, migrate=False, requested_model_id=None):
    version = data.get("version") if isinstance(data, dict) else None
    if type(version) is int and version == 3:
        if migrate:
            raise FormatError("version", "직접 저장본은 칸 저장본으로 옮길 수 없습니다")
        from src.extract.direct_snapshot import restore_direct

        return restore_direct(data)
    if type(version) is not int or version not in (1, 2):
        raise FormatError("version", "지원하는 저장본 형식 판은 1, 2, 3입니다")
    columns = (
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
    )
    require_fields(data, (*columns, "requested_model_id") if version == 2 else columns, "snapshot")
    _text(data["case_id"], "case_id")
    dialogue = read_dialogue(_text(data["chat_text"], "chat_text"), {"people": data["people"]})
    requested = data.get("requested_model_id", requested_model_id)
    if requested is not None:
        _text(requested, "requested_model_id")
    rows = data["attempts"]
    if not isinstance(rows, list) or len(rows) not in (1, 2):
        raise FormatError("attempts", "한 번 또는 두 번의 시도가 필요합니다")
    attempts = []
    for i, row in enumerate(rows):
        attempt = _attempt(row, i)
        if attempt.raw_text is None:
            if version == 2 and attempt.model_id is not None:
                raise FormatError(
                    f"attempts[{i}].model_id", "응답 전 실패에는 응답 모델 ID가 없습니다"
                )
            attempt = replace(attempt, model_id=None)
        attempts.append(attempt)
    client = _RecordedClient(requested, attempts)
    run = run_slot_filling(dialogue, client)
    if client.used != len(attempts):
        raise FormatError("attempts", "기록된 시도 수와 재검사 결과가 다릅니다")
    run.prompt_version = _text(data["prompt_version"], "prompt_version")
    run.source = "saved"
    run.snapshot_input = {key: data[key] for key in ("case_id", "chat_text", "people")}
    for i, (saved, replayed) in enumerate(zip(attempts, run.attempts, strict=True)):
        if not migrate:
            actual = asdict(replayed.error) if replayed.error else None
            _compare(actual, rows[i]["error"], f"attempts[{i}].error")
        run.attempts[i] = replace(saved, error=replayed.error)
    if not migrate:
        for key, value in _derived(run).items():
            if version == 1 and key == "model_id" and attempts[-1].raw_text is None:
                continue
            _compare(json.loads(json.dumps(value)), data[key], key)
    return run


def save_snapshot(
    path: Path, *, case_id: str, chat_text: str, people_data: dict, result: RunResult
) -> None:
    if chat_text != result.dialogue.source_text:
        raise FormatError("chat_text", "실행 때의 원문과 다릅니다")
    if read_dialogue(chat_text, people_data) != result.dialogue:
        raise FormatError("people", "실행 때의 사람 목록이나 메시지와 다릅니다")
    data = {
        "version": 2,
        "case_id": case_id,
        "chat_text": chat_text,
        "people": people_data["people"],
        "requested_model_id": result.requested_model_id,
        "prompt_version": result.prompt_version,
        "attempts": [asdict(a) for a in result.attempts],
        **_derived(result),
    }
    serialized = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if _restore(read_json(serialized, "snapshot")).case != result.case:
        raise FormatError("case", "원응답에서 얻은 계산 결과가 실행 당시와 다릅니다")
    _write_snapshot(path, serialized)


def _write_snapshot(path, serialized):
    temp = NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False)
    temp_path = Path(temp.name)
    try:
        with temp:
            temp.write(serialized)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def check_snapshot_pair(saved, expected):
    reasons = {
        "case_id": "사례 파일과 다른 사례의 저장본입니다",
        "chat_text": "사례 파일의 원문과 다릅니다",
        "people": "사례 파일의 사람 목록과 다릅니다",
    }
    require_fields(expected, tuple(reasons), "input")
    for key, reason in reasons.items():
        path = f"snapshot.{key}"
        if not isinstance(saved, dict) or key not in saved:
            raise FormatError(path, "짝을 확인할 칸이 없습니다")
        try:
            _compare(expected[key], saved[key], path)
        except FormatError as error:
            raise FormatError(path, reason) from error


def replay_snapshot(path: Path, *, expected_input: dict | None = None) -> RunResult | DirectRun:
    """원응답을 재생하고, 짝이 주어지면 같은 원문과 순서 있는 사람 목록인지 확인한다."""
    try:
        data = read_json(path.read_text(encoding="utf-8"), "snapshot")
    except (OSError, UnicodeError) as error:
        raise FormatError(str(path), f"저장본을 읽을 수 없습니다 ({error})") from error
    if expected_input is not None:
        check_snapshot_pair(data, expected_input)
    return _restore(data)


def migrate_snapshot(path: Path, *, requested_model_id: str | None = None) -> RunResult:
    """기존 시도 기록으로 v1을 재검사해 v2로 옮긴다. 요청 ID는 실행 기록에서 받는다."""
    data = read_json(path.read_text(encoding="utf-8"), "snapshot")
    if isinstance(data, dict) and data.get("version") == 2:
        return _restore(data)
    run = _restore(data, migrate=True, requested_model_id=requested_model_id)
    save_snapshot(
        path,
        case_id=data["case_id"],
        chat_text=data["chat_text"],
        people_data={"people": data["people"]},
        result=run,
    )
    return run
