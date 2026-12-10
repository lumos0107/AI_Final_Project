"""대화를 한 번 보내 칸을 얻고 원문·계산 입력과 대조한다."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from src.extract.client import ModelAttempt, ModelCallError, OllamaClient, SlotClient
from src.extract.dialogue import Dialogue, read_dialogue
from src.extract.model_output import make_output_schema, to_slot_data
from src.extract.prompt import PROMPT_VERSION, make_prompt
from src.extract.slots import Slots, parse_slots, validate_slot_links
from src.formula.build import build_case
from src.formula.case import Case, Event
from src.formula.tree import FormatError


@dataclass(frozen=True)
class FillResult:
    slots: Slots
    events: tuple[Event, ...]
    case: Case
    attempt: ModelAttempt
    prompt_version: str


class FillValidationError(ValueError):
    def __init__(self, attempt: ModelAttempt, error: FormatError):
        self.attempt = attempt
        self.error = error
        super().__init__(str(error))


def validate_output(raw_text: str, dialogue: Dialogue) -> tuple[Slots, tuple[Event, ...], Case]:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as error:
        raise FormatError(
            "output", f"JSON {error.lineno}행 {error.colno}열: {error.msg}"
        ) from error
    stage = "to_slot_data"
    try:
        events, slot_data = to_slot_data(data)
        stage = "parse_slots"
        slots = parse_slots(slot_data)
        inputs = dialogue.messages, dialogue.people, events
        stage = "validate_slot_links"
        validate_slot_links(slots, *inputs)
        stage = "build_case"
        case = build_case(slots, *inputs)
    except FormatError as error:
        if stage == "build_case" and any(
            error.path == f"slots.messages[{i}].items[{j}].status"
            and item.status == "correction_only"
            for i, row in enumerate(slots.messages)
            for j, item in enumerate(row.items)
        ):
            unsupported = FormatError(error.path, "순수 취소 미지원")
            unsupported.add_note(stage)
            raise unsupported from error
        error.add_note(stage)
        raise
    return slots, events, case


def fill_slots(dialogue: Dialogue, client: SlotClient) -> FillResult:
    attempt = client.call(messages=make_prompt(dialogue), schema=make_output_schema(dialogue))
    try:
        slots, events, case = validate_output(attempt.raw_text, dialogue)
    except FormatError as error:
        raise FillValidationError(attempt, error) from error
    return FillResult(slots, events, case, attempt, PROMPT_VERSION)


def _print_attempt(attempt, version):
    print(f"{attempt.model_id} ({version}), {attempt.elapsed_seconds:.2f}초, {attempt.usage}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chat", type=Path, required=True)
    parser.add_argument("--people", type=Path, required=True)
    parser.add_argument("--model", default="qwen2.5:7b")
    args = parser.parse_args()
    try:
        dialogue = read_dialogue(
            args.chat.read_text(encoding="utf-8-sig"),
            json.loads(args.people.read_text(encoding="utf-8-sig")),
        )
        result = fill_slots(dialogue, OllamaClient(args.model))
    except FillValidationError as error:
        _print_attempt(error.attempt, PROMPT_VERSION)
        print("검사 실패", *getattr(error.error, "__notes__", ["JSON"]), error)
        print("원래 글자 앞 500자")
        print(error.attempt.raw_text[:500])
        return 1
    except (OSError, ValueError, ModelCallError) as error:
        print(error)
        return 1
    _print_attempt(result.attempt, result.prompt_version)
    print(f"세 검사 통과. 전제 {len(result.case.premises)}개, 보류 {len(result.case.held)}개")
    for premise in result.case.premises:
        print(premise.id, premise.sentence)
    for held in result.case.held:
        print(held.message, held.reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
