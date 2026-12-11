"""대화에 맞는 모델 출력 스키마와 사건·칸 표 변환."""

from src.extract.dialogue import Dialogue
from src.formula.case import Event
from src.formula.tree import FormatError, english_id, require_fields


def _record(**fields):
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


def _array(item):
    return {"type": "array", "items": item}


def _nullable(schema):
    return {**schema, "type": [schema["type"], "null"]}


def _choices(*values):
    types = ["string", "null"] if None in values else "string"
    return {"type": types, "enum": list(values)}


def make_output_schema(dialogue: Dialogue) -> dict:
    people = [p.id for p in dialogue.people]
    message = _choices(*(m.id for m in dialogue.messages))
    string = {"type": "string"}
    boolean = {"type": "boolean"}
    integer = {"type": "integer"}
    cmp = _choices("ge", "le", "gt", "lt")
    basis = _choices("per_person", "total")
    fact = _record(
        kind=_choices("fact"),
        subject=_choices(*people, None),
        predicate=string,
        event=string,
        negated=boolean,
        negation=_nullable(string),
    )
    count = _record(kind=_choices("count"), cmp=cmp, k=integer, include_subject=boolean)
    amount_condition = _record(
        kind=_choices("amount_condition"),
        amount=string,
        basis=basis,
        cmp=cmp,
        threshold_won=integer,
        event=string,
    )
    amount_value = _record(
        kind=_choices("amount_value"), amount=string, basis=basis, value_won=integer, event=string
    )
    item = _record(
        id=string,
        status=_choices("proposition", "held", "correction_only"),
        evidence=_array(_record(message=message, fragments=_array(string))),
        said_by=_choices(*(p.id for p in dialogue.people if p.speaker)),
        hearsay=boolean,
        source=_choices(*people, "unknown"),
        results=_array({"anyOf": [fact, amount_value]}),
        conditions=_array({"anyOf": [fact, count, amount_condition]}),
        condition_kind=_choices("if", "only_if", "iff", "even_if", None),
        join=_choices("all", "any", None),
        fills=_array(_record(message=message, field=_choices("subject", "event", "content"))),
        relation=_nullable(_record(kind=_choices("correct", "add"), item=string)),
        hold_reason=_nullable(string),
    )
    empty = _record(
        reason=_choices("question", "greeting", "merged", "other"),
        note=_nullable(string),
        merged_into=_nullable(string),
    )
    return _record(
        origin=_choices("model"),
        events=_array(_record(id=string, name=string, short_name=string)),
        predicates=_array(
            _record(
                id=string,
                statement=string,
                if_form=string,
                only_if_form=string,
                noun=string,
                event_particle=string,
            )
        ),
        amount_names=_array(_record(id=string, name=string)),
        target=_record(predicate=string, event=string),
        messages=_array(_record(message=message, items=_array(item), empty=_nullable(empty))),
    )


def _table(rows, name, fields):
    if not isinstance(rows, list):
        raise FormatError(name, "행 배열이 필요합니다")
    result = {}
    for i, value in enumerate(rows):
        path = f"{name}[{i}]"
        row = require_fields(value, ("id", *fields), path)
        key = english_id(row["id"], f"{path}.id")
        if key in result:
            raise FormatError(f"{path}.id", f"표에 ID {key!r}가 두 번 나옵니다")
        for field in fields:
            cell = row[field]
            if field == "event_particle" and cell == "":
                continue
            if not isinstance(cell, str) or not cell.strip():
                raise FormatError(f"{path}.{field}", "빈칸이 아닌 문자열이 필요합니다")
        result[key] = {field: row[field] for field in fields}
    return result


def read_event_table(rows: object) -> tuple[tuple[Event, ...], dict[str, str]]:
    events = _table(rows, "events", ("name", "short_name"))
    return (
        tuple(Event(key, row["name"]) for key, row in events.items()),
        {key: row["short_name"] for key, row in events.items()},
    )


def to_slot_data(output: object) -> tuple[tuple[Event, ...], dict]:
    """목록의 원래 행에서 중복 ID를 거절한 뒤 사건 표와 칸 JSON을 만든다."""
    data = require_fields(
        output, ("origin", "events", "predicates", "amount_names", "target", "messages"), "output"
    )
    if data["origin"] != "model":
        raise FormatError("output.origin", "모델 출력에는 model을 씁니다")
    events, event_names = read_event_table(data["events"])
    predicates = _table(
        data["predicates"],
        "predicates",
        ("statement", "if_form", "only_if_form", "noun", "event_particle"),
    )
    amounts = _table(data["amount_names"], "amount_names", ("name",))
    return events, {
        "origin": "model",
        "predicates": predicates,
        "amount_names": {key: row["name"] for key, row in amounts.items()},
        "event_names": event_names,
        "target": data["target"],
        "messages": data["messages"],
    }
