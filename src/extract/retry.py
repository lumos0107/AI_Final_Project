"""대화 전체의 모델 시도, 검사 실패와 최종 칸을 한 실행으로 묶는다."""

import json
from dataclasses import asdict, dataclass, field
from time import perf_counter

from src.extract.client import ModelCallError, SlotClient
from src.extract.dialogue import Dialogue
from src.extract.fill import validate_output
from src.extract.model_output import make_output_schema, read_event_table
from src.extract.prompt import PROMPT_VERSION, make_prompt
from src.extract.repair import CannotHold, RepairItems
from src.extract.slots import Slots
from src.formula.case import Case, Event
from src.formula.tree import FormatError


@dataclass(frozen=True)
class Issue:
    code: str
    stage: str
    path: str
    reason: str

    @classmethod
    def validation(cls, error):
        stage = getattr(error, "__notes__", ["JSON"])[0]
        reason = str(error).removeprefix(f"{error.path}: ")
        return cls("validation", stage, error.path, reason)


@dataclass(frozen=True)
class Attempt:
    model_id: str | None
    raw_text: str | None
    elapsed_seconds: float
    usage: dict[str, int] | None
    error: Issue | None


@dataclass
class RunResult:
    model_id: str | None
    prompt_version: str = PROMPT_VERSION
    source: str = "live"
    attempts: list[Attempt] = field(default_factory=list)
    events: tuple[Event, ...] | None = None
    final_slots: Slots | None = None
    case: Case | None = None
    failure: Issue | None = None
    validation_held_ids: tuple[str, ...] = ()

    @property
    def counts(self):
        first_error = self.attempts[0].error
        explicit = (
            sum(item.status == "held" for row in self.final_slots.messages for item in row.items)
            if self.final_slots
            else 0
        )
        repaired = len(self.validation_held_ids)
        return {
            "first_validation_failed": int(
                first_error is not None and first_error.code == "validation"
            ),
            "retry_count": len(self.attempts) - 1,
            "validation_held_count": repaired,
            "processing_failed": int(self.failure is not None),
            "meaning_held_count": explicit - repaired,
            "count_rule_held_count": len(self.case.held) - explicit if self.case else 0,
        }

    @property
    def status(self):
        if self.failure:
            return "processing_failed"
        rows = self.final_slots.messages
        if all(row.empty and row.empty.reason == "question" for row in rows):
            return "questions_only"
        if self.validation_held_ids and len(self.validation_held_ids) == sum(
            len(r.items) for r in rows
        ):
            return "all_validation_held"
        return "ok"

    @property
    def source_label(self):
        return "저장한 모델 출력" if self.source == "saved" else "그 자리에서 부른 출력"


def _retry_prompt(messages, raw, issue):
    payload = json.loads(messages[-1]["content"])
    payload.update(
        validation_error={"path": issue.path, "reason": issue.reason},
        request="앞 응답의 검사 오류를 고쳐 대화 전체의 칸 JSON을 다시 작성하세요.",
    )
    return [
        *messages,
        {"role": "assistant", "content": raw},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ]


def _known_events(raw):
    try:
        output = json.loads(raw)
        return read_event_table(output.get("events"))[0] if isinstance(output, dict) else None
    except ValueError, RecursionError:
        return None


def _terminal_issue(error):
    issue = Issue.validation(error)
    if issue.stage == "JSON":
        return Issue("invalid_json", issue.stage, issue.path, issue.reason)
    if issue.path != "output.messages" and (
        issue.stage == "to_slot_data"
        or issue.path.startswith(
            (
                "slots.target",
                "slots.predicates",
                "slots.event_names",
                "slots.amount_names",
                "events[",
                "atoms[",
                "people[",
            )
        )
    ):
        return Issue("invalid_header", issue.stage, issue.path, issue.reason)
    return None


def _repair_second(run, raw, dialogue, error):
    run.failure = _terminal_issue(error)
    if run.failure:
        return
    output = json.loads(raw)
    try:
        repairs = RepairItems(output, dialogue)
        while True:
            repairs.hold(error)
            try:
                checked = validate_output(json.dumps(output, ensure_ascii=False), dialogue)
            except FormatError as next_error:
                error = next_error
                run.failure = _terminal_issue(error)
                if run.failure:
                    return
            else:
                run.final_slots, run.events, run.case = checked
                run.validation_held_ids = tuple(repairs.held_ids)
                return
    except CannotHold as stop:
        original = Issue.validation(error)
        reason = (
            stop.reason if stop.reason == original.reason else f"{stop.reason} ({original.reason})"
        )
        run.failure = Issue(stop.code, original.stage, stop.path, reason)


def run_slot_filling(dialogue: Dialogue, client: SlotClient) -> RunResult:
    messages = make_prompt(dialogue)
    schema = make_output_schema(dialogue)
    run = RunResult(getattr(client, "model", None))
    for number in (1, 2):
        start = perf_counter()
        try:
            reply = client.call(messages=messages, schema=schema)
        except ModelCallError as error:
            issue = Issue("call_failed", "call", f"attempts[{number - 1}]", str(error))
            run.attempts.append(Attempt(run.model_id, None, perf_counter() - start, None, issue))
            run.failure = issue
            return run
        run.model_id = reply.model_id
        try:
            checked = validate_output(reply.raw_text, dialogue)
        except FormatError as error:
            issue = Issue.validation(error)
            run.attempts.append(Attempt(**asdict(reply), error=issue))
            run.events = _known_events(reply.raw_text)
            if number == 1:
                messages = _retry_prompt(messages, reply.raw_text, issue)
            else:
                _repair_second(run, reply.raw_text, dialogue, error)
        else:
            run.attempts.append(Attempt(**asdict(reply), error=None))
            run.final_slots, run.events, run.case = checked
            return run
    return run
