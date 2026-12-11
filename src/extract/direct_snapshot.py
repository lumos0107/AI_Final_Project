"""직접 방식 판 3의 원응답·실행 조건·파생 결과를 저장하고 대조한다."""

import json
import re
from dataclasses import asdict

from src.extract.dialogue import read_dialogue
from src.extract.direct_prompt import PROMPT_VERSION
from src.extract.direct_retry import run_direct
from src.extract.snapshot import _attempt, _compare, _RecordedClient, _text, _write_snapshot
from src.formula.case import case_to_data
from src.formula.tree import FormatError, require_fields


def _derived(run):
    return dict(
        model_id=run.model_id,
        events=[asdict(e) for e in run.events] if run.events is not None else None,
        final_output=run.output.raw if run.output else None,
        case=case_to_data(run.case) if run.case else None,
        status=run.status,
        validation_held_ids=list(run.validation_held_ids),
        counts=run.counts,
        failure=asdict(run.failure) if run.failure else None,
    )


def _read_execution(value):
    if isinstance(value, dict) and "provider" in value:
        execution = require_fields(value, ("provider", "digest", "options"), "execution")
        if execution["provider"] != "openai":
            raise FormatError("execution.provider", "지원하는 API 제공자는 openai입니다")
        if execution["digest"] is not None:
            raise FormatError("execution.digest", "OpenAI 실행의 digest는 null이어야 합니다")
        require_fields(execution["options"], (), "execution.options")
        return execution

    execution = require_fields(value, ("digest", "options"), "execution")
    if not isinstance(execution["digest"], str) or not re.fullmatch(
        r"[a-f0-9]{64}", execution["digest"]
    ):
        raise FormatError("execution.digest", "모델 digest가 필요합니다")
    options = require_fields(
        execution["options"], ("temperature", "num_ctx", "num_predict"), "execution.options"
    )
    if any(type(v) not in (int, float) for v in options.values()):
        raise FormatError("execution.options", "수치로 된 실행 옵션이 필요합니다")
    return execution


def restore_direct(data):
    fields = (
        "version",
        "method",
        "prompt_version",
        "case_id",
        "chat_text",
        "people",
        "requested_model_id",
        "execution",
        "attempts",
        "model_id",
        "events",
        "final_output",
        "case",
        "status",
        "validation_held_ids",
        "counts",
        "failure",
    )
    require_fields(data, fields, "snapshot")
    if data["method"] != "direct":
        raise FormatError("snapshot.method", "판 3에는 직접 방식이 필요합니다")
    if data["prompt_version"] != PROMPT_VERSION:
        raise FormatError(
            "snapshot.prompt_version",
            f"저장본 판 {data['prompt_version']}, 지금 {PROMPT_VERSION}, 다시 만들어야 함",
        )
    execution = _read_execution(data["execution"])
    _text(data["case_id"], "case_id")
    dialogue = read_dialogue(_text(data["chat_text"], "chat_text"), {"people": data["people"]})
    rows = data["attempts"]
    if not isinstance(rows, list) or len(rows) not in (1, 2):
        raise FormatError("attempts", "한 번 또는 두 번의 시도가 필요합니다")
    attempts = [_attempt(row, i) for i, row in enumerate(rows)]
    for i, a in enumerate(attempts):
        if a.raw_text is None and a.model_id is not None:
            raise FormatError(f"attempts[{i}].model_id", "응답 전 실패에는 응답 모델 ID가 없습니다")
    requested = data["requested_model_id"]
    if requested is not None or attempts[-1].raw_text is not None:
        _text(requested, "requested_model_id")
    client = _RecordedClient(requested, attempts)
    run = run_direct(dialogue, client)
    if client.used != len(attempts):
        raise FormatError("attempts", "원응답 재생의 시도 수가 다릅니다")
    for i, a in enumerate(run.attempts):
        _compare(asdict(a.error) if a.error else None, rows[i]["error"], f"attempts[{i}].error")
    run.attempts = attempts
    for key, value in _derived(run).items():
        _compare(value, data[key], key)
    run.execution = execution
    run.snapshot_input = {k: data[k] for k in ("case_id", "chat_text", "people")}
    return run


def save_direct_snapshot(path, pair, run, execution):
    if read_dialogue(pair["chat_text"], {"people": pair["people"]}) != run.dialogue:
        raise FormatError("snapshot", "실행에 사용한 대화와 다릅니다")
    data = dict(
        version=3,
        method="direct",
        prompt_version=run.prompt_version,
        **pair,
        requested_model_id=run.requested_model_id,
        execution=execution,
        attempts=[asdict(a) for a in run.attempts],
        **_derived(run),
    )
    serialized = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    restore_direct(json.loads(serialized))
    _write_snapshot(path, serialized)
