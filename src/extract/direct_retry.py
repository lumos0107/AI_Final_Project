"""직접 방식의 원응답과 전체 재시도 한 번을 기록한다."""

import json
from dataclasses import asdict, dataclass, field
from time import perf_counter

from src.extract.client import InvalidModelCredential, ModelCallError
from src.extract.dialogue import Dialogue
from src.extract.direct_output import DirectOutput, validate_direct_output
from src.extract.direct_prompt import PROMPT_VERSION, make_direct_prompt
from src.extract.direct_schema import make_direct_schema
from src.extract.json_input import read_json
from src.extract.repair import CannotHold, RepairItems
from src.extract.retry import Attempt, Issue
from src.formula.case import Case
from src.formula.tree import FormatError


@dataclass
class DirectRun:
    requested_model_id: str | None
    dialogue: Dialogue
    prompt_version: str = PROMPT_VERSION
    model_id: str | None = None
    attempts: list = field(default_factory=list)
    output: DirectOutput | None = None
    events: tuple | None = None
    case: Case | None = None
    failure: Issue | None = None
    temporary_held_count: int = 0
    validation_held_ids: tuple = ()
    snapshot_input: dict | None = None
    execution: dict | None = None

    @property
    def status(self):
        if self.failure:
            return "processing_failed"
        rows = self.output.messages
        if all(r.empty and r.empty.reason == "question" for r in rows):
            return "questions_only"
        if self.validation_held_ids and len(self.validation_held_ids) == sum(
            len(r.items) for r in rows
        ):
            return "all_validation_held"
        return "ok"

    @property
    def counts(self):
        held = (
            [i for r in self.output.messages for i in r.items if i.status == "held"]
            if self.output
            else []
        )
        rule = sum(i.hold_rule == "impossible_count_if" for i in held)
        fixed = len(self.validation_held_ids)
        first = self.attempts[0].error
        return dict(
            first_validation_failed=int(first is not None and first.code == "validation"),
            retry_count=len(self.attempts) - 1,
            validation_held_count=fixed,
            temporary_held_count=self.temporary_held_count,
            processing_failed=int(self.failure is not None),
            meaning_held_count=len(held) - rule - fixed,
            count_rule_held_count=rule,
        )


class _DirectRepair(RepairItems):
    def _locate(self, path):
        return super()._locate(path.replace("output.messages", "slots.messages", 1))

    def hold(self, error):
        super().hold(error)
        _, item = self.items[self.held_ids[-1]]
        for key in ("results", "conditions", "condition_kind", "join", "fills"):
            del item[key]
        item.update(formula=None, targets=[], has_condition=False, hold_rule=None)


def _repair(run, raw, error):
    repairs = None
    while True:
        issue = Issue.validation(error)
        if issue.stage == "JSON":
            run.failure = Issue("invalid_json", issue.stage, issue.path, issue.reason)
            return
        if (
            not issue.path.startswith(("output.messages[", "output.messages."))
            and issue.path != "output.messages"
        ):
            run.failure = Issue("invalid_header", issue.stage, issue.path, issue.reason)
            return
        try:
            if repairs is None:
                data = read_json(raw, "output")
                repairs = _DirectRepair(data, run.dialogue)
            repairs.hold(error)
            run.temporary_held_count = len(repairs.held_ids)
        except CannotHold as stop:
            reason = (
                stop.reason if stop.reason == issue.reason else f"{stop.reason} ({issue.reason})"
            )
            run.failure = Issue(
                stop.code,
                issue.stage,
                stop.path.replace("slots.messages", "output.messages"),
                reason,
            )
            return
        try:
            run.output, run.events, run.case = validate_direct_output(
                json.dumps(data, ensure_ascii=False), run.dialogue
            )
        except FormatError as next_error:
            error = next_error
        else:
            run.temporary_held_count = 0
            run.validation_held_ids = tuple(repairs.held_ids)
            return


def run_direct(dialogue, client):
    messages = make_direct_prompt(dialogue)
    schema = make_direct_schema(dialogue)
    run = DirectRun(client.model, dialogue)
    for number in range(2):
        start = perf_counter()
        try:
            reply = client.call(messages=messages, schema=schema)
        except ModelCallError as error:
            if isinstance(error, InvalidModelCredential):
                run.requested_model_id = None
            run.model_id = None
            reason = (
                "모델 ID에 인증 정보를 사용할 수 없습니다"
                if isinstance(error, InvalidModelCredential)
                else str(error)
            )
            run.failure = Issue("call_failed", "call", f"attempts[{number}]", reason)
            run.attempts.append(Attempt(None, None, perf_counter() - start, None, run.failure))
            break
        run.model_id = reply.model_id
        try:
            run.output, run.events, run.case = validate_direct_output(reply.raw_text, dialogue)
        except FormatError as error:
            issue = Issue.validation(error)
            run.attempts.append(Attempt(**asdict(reply), error=issue))
            if number:
                _repair(run, reply.raw_text, error)
            else:
                request = read_json(messages[-1]["content"], "request")
                request.update(
                    validation_error={"path": issue.path, "reason": issue.reason},
                    request=(
                        "앞 응답의 검사 오류를 고쳐 대화 전체의 직접 방식 JSON을 다시 작성하세요."
                    ),
                )
                messages = [
                    *messages,
                    {"role": "assistant", "content": reply.raw_text},
                    {"role": "user", "content": json.dumps(request, ensure_ascii=False)},
                ]
        else:
            run.attempts.append(Attempt(**asdict(reply), error=None))
            break
    return run
