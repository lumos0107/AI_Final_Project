import json
from copy import deepcopy

import pytest

from src.extract.slots import parse_slots, slots_from_json, slots_to_json
from src.formula.tree import FormatError


def fact(subject="subin", **changes):
    return {
        "kind": "fact",
        "subject": subject,
        "predicate": "attend",
        "event": "mt1",
        "negated": False,
        "negation": None,
        **changes,
    }


def item(**changes):
    return {
        "id": "m1.s1",
        "status": "proposition",
        "said_by": "subin",
        "source": "subin",
        "hearsay": False,
        "evidence": [{"message": "m1", "fragments": ["나도 감"]}],
        "results": [fact()],
        "conditions": [],
        "condition_kind": None,
        "join": None,
        "fills": [],
        "relation": None,
        "hold_reason": None,
        **changes,
    }


def bundle(*items):
    return {
        "origin": "manual",
        "predicates": {
            "attend": {
                "statement": "간다",
                "if_form": "가면",
                "only_if_form": "갈 때만",
                "noun": "참석",
                "event_particle": "에",
            }
        },
        "event_names": {"mt1": "MT"},
        "amount_names": {"fee": "회비"},
        "target": {"predicate": "attend", "event": "mt1"},
        "messages": [{"message": "m1", "items": list(items), "empty": None}],
    }


COUNT = {"kind": "count", "cmp": "gt", "k": 3, "include_subject": False}
FEE = {
    "kind": "amount_condition",
    "cmp": "le",
    "threshold_won": 20000,
    "amount": "fee",
    "basis": "per_person",
    "event": "mt1",
}
PRICE = {
    "kind": "amount_value",
    "value_won": 15000,
    "amount": "fee",
    "basis": "total",
    "event": "mt1",
}
CORRECT = {"kind": "correct", "item": "m1.s1"}


def conditional(*conditions, **changes):
    return item(
        **{"conditions": list(conditions), "condition_kind": "if", "join": "all", **changes}
    )


@pytest.mark.parametrize(
    "slot",
    [
        conditional(COUNT),
        conditional({**COUNT, "cmp": "lt", "k": 0, "include_subject": True}),
        conditional(FEE),
        item(results=[PRICE]),
        item(results=[fact(None, predicate="payment_confirmed")]),
        conditional(fact(), condition_kind="even_if"),
        conditional(fact(), condition_kind="only_if"),
        conditional(fact(), condition_kind="iff"),
        conditional(fact(), fact("jihyun"), join="any"),
        item(results=[fact("subin"), fact("jihyun")]),
        item(results=[fact(negated=True, negation="못")]),
        item(results=[fact(negated=True, negation="아니다")]),
        item(relation=CORRECT),
        item(relation={"kind": "add", "item": "m1.s1"}),
        item(status="held", results=[], hold_reason="1인당인지 총액인지 모름"),
        item(status="correction_only", results=[], relation=CORRECT),
        item(evidence=[{"message": "m1", "fragments": ["교수님 안 오시면", "지현이도 데려감"]}]),
    ],
)
def test_shapes_and_stable_json(slot):
    data = bundle(slot)
    parsed = slots_from_json(json.dumps(data))
    encoded = slots_to_json(parsed)
    assert json.loads(encoded) == data
    assert slots_from_json(encoded) == parsed
    reordered = dict(reversed(data.items()))
    reordered["predicates"]["attend"] = dict(reversed(data["predicates"]["attend"].items()))
    assert slots_to_json(parse_slots(reordered)) == encoded


@pytest.mark.parametrize(
    ("slot", "field"),
    [
        (item(conditions=[], condition_kind="if"), "condition_kind"),
        (item(join="all"), "join"),
        (conditional(fact(), join=None), "join"),
        (conditional(fact(), condition_kind=None), "condition_kind"),
        (conditional(PRICE), "conditions[0].kind"),
        (item(results=[FEE]), "results[0].kind"),
        (item(results=[COUNT]), "results[0].kind"),
        (conditional({**FEE, "basis": "unknown"}), "conditions[0].basis"),
        (item(results=[{**PRICE, "basis": "unknown"}]), "results[0].basis"),
        (item(results=[PRICE, fact()]), "results"),
        (conditional(fact(), results=[PRICE]), "results"),
        (conditional({**COUNT, "k": True}), "conditions[0].k"),
        (conditional({**COUNT, "k": -1}), "conditions[0].k"),
        (conditional({**COUNT, "include_subject": 1}), "conditions[0].include_subject"),
        (conditional({**FEE, "threshold_won": 2.5}), "conditions[0].threshold_won"),
        (conditional(COUNT, results=[fact(None)]), "results[0].subject"),
        (conditional(COUNT, results=[fact(), fact("junho")]), "results"),
        (item(results=[fact(negated=True)]), "results[0].negation"),
        (item(results=[fact(negation="안")]), "results[0].negation"),
        (item(status="held", results=[]), "hold_reason"),
        (item(status="held", hold_reason="불분명"), "results"),
        (conditional(fact(), status="held", hold_reason="불분명", results=[]), "conditions"),
        (item(status="correction_only", relation=CORRECT), "results"),
        (
            item(status="correction_only", results=[], relation={"kind": "add", "item": "m1.s1"}),
            "relation",
        ),
        (item(source="unknown"), "source"),
        (item(evidence=[]), "evidence"),
        (item(evidence=[{"message": "m1", "fragments": []}]), "evidence[0].fragments"),
        (item(formula={}), "formula"),
        (item(id="m1"), "id"),
    ],
)
def test_bad_item_path(slot, field):
    with pytest.raises(FormatError) as error:
        parse_slots(bundle(slot))
    assert error.value.path == f"slots.messages[0].items[0].{field}"


def test_empty_message_reason_and_optional_note():
    data = bundle()
    row = data["messages"][0]
    with pytest.raises(FormatError) as error:
        parse_slots(data)
    assert error.value.path == "slots.messages[0].empty"
    for reason in ("question", "greeting", "merged", "other"):
        row["empty"] = {
            "reason": reason,
            "note": None,
            "merged_into": "m2.s1" if reason == "merged" else None,
        }
        assert json.loads(slots_to_json(parse_slots(data))) == data
    row["empty"]["note"] = "추임새"
    assert parse_slots(data).messages[0].empty.note == "추임새"
    row["empty"]["merged_into"] = "m2.s1"
    with pytest.raises(FormatError) as error:
        parse_slots(data)
    assert error.value.path == "slots.messages[0].empty.merged_into"


def test_header_and_malformed_json():
    data = bundle(item())
    data["origin"] = "model"
    assert parse_slots(data).origin == "model"
    bad = deepcopy(data)
    del bad["predicates"]["attend"]["if_form"]
    with pytest.raises(FormatError) as error:
        parse_slots(bad)
    assert error.value.path == "slots.predicates.attend.if_form"
    with pytest.raises(FormatError, match="JSON 1행"):
        slots_from_json("{")
