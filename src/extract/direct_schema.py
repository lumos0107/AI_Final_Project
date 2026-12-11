"""사람·메시지 목록과 재귀 논리식을 담는 직접 출력 스키마."""

from src.extract.model_output import _array, _choices, _record

CONDITION_DESCRIPTION = (
    "일반 사실 명제는 원발언에 조건 조각이 있으면 true다. 여도에서 조건을 생략해도 true다. "
    "일반 보류·검사 보류·순수 취소·금액 단정(문턱 없음 포함)은 false, 인원 규칙 보류는 true다."
)


def _ref(name):
    return {"$ref": f"#/$defs/{name}"}


def _union(*schemas):
    return {"anyOf": list(schemas)}


def _optional(schema):
    return _union(schema, {"type": "null"})


def make_direct_schema(dialogue):
    people = [p.id for p in dialogue.people]
    speakers = [p.id for p in dialogue.people if p.speaker]
    message = _choices(*(m.id for m in dialogue.messages))
    string = {"type": "string"}
    integer = {"type": "integer"}
    boolean = {"type": "boolean"}
    fact = dict(
        kind=_choices("fact"), predicate=string, subject=_choices(*people, None), event=string
    )
    amount = dict(
        kind=_choices("amount"), amount=string, basis=_choices("per_person", "total"), event=string
    )
    definitions = {
        "FactAtom": _record(id=string, label=string, **fact),
        "AmountAtom": _record(
            id=string, label=string, **amount, cmp=_choices("ge", "le"), threshold_won=integer
        ),
        "FactTarget": _record(**fact),
        "AmountTarget": _record(**amount),
        "Leaf": _record(op=_choices("atom"), id=string),
        "Operation": _record(
            op=_choices("not", "and", "or", "imp", "iff"), args=_array(_ref("Node"))
        ),
        "Count": _record(
            op=_choices("count"), cmp=_choices("ge", "le"), k=integer, args=_array(_ref("Leaf"))
        ),
        "Node": _union(_ref("Leaf"), _ref("Operation"), _ref("Count")),
        "Evidence": _record(message=message, fragments=_array(string)),
        "Relation": _record(kind=_choices("correct", "add"), item=string),
        "Empty": _record(
            reason=_choices("question", "greeting", "other", "merged"),
            note=_optional(string),
            merged_into=_optional(string),
        ),
        "Item": _record(
            id=string,
            status=_choices("proposition", "held", "correction_only", "amount_without_threshold"),
            formula=_optional(_ref("Node")),
            targets=_array(_union(_ref("FactTarget"), _ref("AmountTarget"))),
            has_condition={**boolean, "description": CONDITION_DESCRIPTION},
            evidence=_array(_ref("Evidence")),
            said_by=_choices(*speakers),
            hearsay=boolean,
            source=_choices(*people, "unknown"),
            relation=_optional(_ref("Relation")),
            hold_reason=_optional(string),
            hold_rule=_choices("impossible_count_if", None),
        ),
        "Row": _record(message=message, items=_array(_ref("Item")), empty=_optional(_ref("Empty"))),
    }
    return {
        **_record(
            origin=_choices("model"),
            events=_array(_record(id=string, name=string, short_name=string)),
            target=_record(predicate=string, event=string, noun=string),
            atoms=_array(_union(_ref("FactAtom"), _ref("AmountAtom"))),
            messages=_array(_ref("Row")),
        ),
        "$defs": definitions,
    }
