import json
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

from src.extract.slots import parse_slots, slots_from_json, slots_to_json, validate_slot_links
from src.formula.case import Message, parse_case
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


def test_header_tables_sort_multiple_ids():
    data = bundle(item())
    data["predicates"]["pay"] = {**data["predicates"]["attend"], "statement": "낸다"}
    data["event_names"]["trip"] = "여행"
    reverse = deepcopy(data)
    for field in ("predicates", "event_names"):
        reverse[field] = dict(reversed(reverse[field].items()))
    assert slots_to_json(parse_slots(reverse)) == slots_to_json(parse_slots(data))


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


@pytest.fixture
def mt():
    path = Path(__file__).resolve().parents[1] / "examples" / "mt.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["slots"], parse_case(data["case"])


def validate(data, case):
    slots = parse_slots(data)
    validate_slot_links(slots, case.messages, case.people, case.events)
    return slots


def test_mt_handwritten_slots(mt):
    data, case = mt
    slots = validate(data, case)
    assert slots.origin == "manual"
    assert (slots.target.predicate, slots.target.event) == ("attend", "mt1")
    assert slots.event_names == {"mt1": "MT"}
    assert slots.messages[0].empty.reason == "question"
    assert not slots.messages[0].items
    items = [row.items[0] for row in slots.messages[1:]]
    assert [p.id for p in items] == [p.id for p in case.premises]
    assert [p.results[0].subject for p in items] == ["jihyun", "subin", "junho", "prof"]
    assert [[f.subject for f in p.conditions] for p in items] == [
        ["subin"],
        ["prof"],
        ["jihyun", "subin"],
        [],
    ]
    assert [p.condition_kind for p in items] == ["if", "if", "if", None]
    assert [p.join for p in items] == ["all", "all", "all", None]
    for p, premise in zip(items, case.premises, strict=True):
        assert [(f.message, f.field) for f in p.fills] == [("m1", "event")]
        assert (p.said_by, p.source, p.hearsay) == (
            premise.said_by,
            premise.source,
            premise.hearsay,
        )
        assert tuple(e.message for e in p.evidence) == premise.evidence
        for f in (*p.results, *p.conditions):
            assert (f.predicate, f.event) == ("attend", "mt1")
    assert items[1].evidence[0].fragments == ("교수님 안 오시면 ㄱㄱ",)
    assert items[1].conditions[0].negation == "안"
    assert items[3].results[0].negation == "못"
    assert json.loads(slots_to_json(slots)) == data


# 각 사본에서 한 곳을 바꾼다. 경로는 원문 순번이 아니라 실제 JSON 배열 위치이다.
@pytest.mark.parametrize(
    ("keys", "value", "path"),
    [
        (("messages", 0, "message"), "m2", "slots.messages[1].message"),
        (("messages", 1, "items", 0, "id"), "m3.s1", "slots.messages[2].items[0].id"),
        (("messages", 1, "items", 0, "id"), "m1.s1", "slots.messages[1].items[0].id"),
        (
            ("messages", 1, "items", 0, "evidence", 0, "message"),
            "m99",
            "slots.messages[1].items[0].evidence[0].message",
        ),
        (
            ("messages", 2, "items", 0, "evidence", 0, "fragments"),
            ["교수가 오면"],
            "slots.messages[2].items[0].evidence[0].fragments[0]",
        ),
        (("messages", 4, "items", 0, "said_by"), "junho", "slots.messages[4].items[0].said_by"),
        (("messages", 4, "items", 0, "source"), "ghost", "slots.messages[4].items[0].source"),
        (
            ("messages", 1, "items", 0, "results", 0, "subject"),
            "ghost",
            "slots.messages[1].items[0].results[0].subject",
        ),
        (
            ("messages", 1, "items", 0, "conditions", 0, "predicate"),
            "sing",
            "slots.messages[1].items[0].conditions[0].predicate",
        ),
        (
            ("messages", 1, "items", 0, "conditions", 0, "event"),
            "hike",
            "slots.messages[1].items[0].conditions[0].event",
        ),
        (("target", "predicate"), "bad", "slots.target.predicate"),
        (("target", "event"), "hike", "slots.target.event"),
        (("event_names",), {}, "slots.target.event"),
        (("event_names", "hike"), "등산", "slots.event_names.hike"),
        (
            ("messages", 1, "items", 0, "fills", 0, "message"),
            "m2",
            "slots.messages[1].items[0].fills[0].message",
        ),
        (
            ("messages", 1, "items", 0, "fills", 0, "message"),
            "m3",
            "slots.messages[1].items[0].fills[0].message",
        ),
        (
            ("messages", 1, "items", 0, "relation"),
            {"kind": "add", "item": "m4.s1"},
            "slots.messages[1].items[0].relation.item",
        ),
        (
            ("messages", 1, "items", 0, "relation"),
            {"kind": "correct", "item": "m1.s9"},
            "slots.messages[1].items[0].relation.item",
        ),
        (
            ("messages", 3, "items", 0, "relation"),
            {"kind": "correct", "item": "m2.s1"},
            "slots.messages[3].items[0].relation.item",
        ),
    ],
)
def test_broken_reference_from_mt(mt, keys, value, path):
    data, case = mt
    owner = data
    for key in keys[:-1]:
        owner = owner[key]
    owner[keys[-1]] = value
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == path


def test_missing_message(mt):
    data, case = mt
    del data["messages"][0]
    with pytest.raises(FormatError, match="m1") as error:
        validate(data, case)
    assert error.value.path == "slots.messages"


def one_message(mt, slot, text="나도 감"):
    _, case = mt
    return bundle(slot), replace(case, messages=(Message("m1", slot["said_by"], text),))


@pytest.mark.parametrize(
    ("speaker", "subject", "hearsay", "valid"),
    [
        ("junho", "junho", False, True),
        ("ta", "junho", True, True),
        ("ta", "ta", True, False),
        ("jihyun", "junho", False, False),
    ],
)
def test_count_uses_subject_not_reporter(mt, speaker, subject, hearsay, valid):
    data, case = one_message(
        mt,
        conditional(
            COUNT,
            results=[fact(subject)],
            said_by=speaker,
            hearsay=hearsay,
            source="unknown" if hearsay else speaker,
        ),
    )
    if valid:
        validate(data, case)
    else:
        with pytest.raises(FormatError) as error:
            validate(data, case)
        assert error.value.path == "slots.messages[0].items[0].results[0].subject"


@pytest.fixture
def joined(mt):
    _, case = mt
    messages = (
        Message("m1", "minsu", "MT?"),
        Message("m2", "subin", "지현이 가면"),
        Message("m3", "subin", "나도 갈게"),
    )
    case = replace(case, messages=messages)
    slot = conditional(
        fact("jihyun"),
        id="m3.s1",
        evidence=[
            {"message": "m2", "fragments": ["지현이 가면"]},
            {"message": "m3", "fragments": ["나도 갈게"]},
        ],
        fills=[{"message": "m1", "field": "event"}],
    )
    data = bundle(slot)
    data["messages"] = [
        {
            "message": "m1",
            "items": [],
            "empty": {"reason": "question", "note": None, "merged_into": None},
        },
        {
            "message": "m2",
            "items": [],
            "empty": {"reason": "merged", "note": None, "merged_into": "m3.s1"},
        },
        {"message": "m3", "items": [slot], "empty": None},
    ]
    return data, case


def test_joined_and_anchor(joined):
    data, case = joined
    validate(data, case)

    data["messages"].reverse()  # 판단 기준은 slots의 줄 순서가 아니라 원문 순서이다.
    validate(data, case)
    data["messages"][0]["items"][0]["fills"][0]["message"] = "m2"
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[0].items[0].fills[0].message"


def test_join_requires_adjacent_messages_by_one_speaker(joined):
    data, case = joined
    one, two, three = case.messages
    middle = Message("m4", "subin", "잠깐")
    data["messages"].append(
        {
            "message": "m4",
            "items": [],
            "empty": {"reason": "other", "note": None, "merged_into": None},
        }
    )
    with pytest.raises(FormatError) as error:
        validate(data, replace(case, messages=(one, two, middle, three)))
    assert error.value.path == "slots.messages[2].items[0].evidence[1].message"
    data["messages"].pop()
    with pytest.raises(FormatError) as error:
        validate(data, replace(case, messages=(one, replace(two, said_by="ta"), three)))
    assert error.value.path == "slots.messages[2].items[0].said_by"


def test_join_link_checked_in_both_directions(joined):
    data, case = joined
    data["messages"][1]["empty"].update(reason="other", merged_into=None)
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[1].empty"
    data["messages"][0]["empty"].update(reason="merged", merged_into="m3.s1")
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[0].empty.merged_into"


def test_joined_item_id_uses_last_evidence(joined):
    data, case = joined
    data["messages"][1]["empty"]["merged_into"] = "m2.s1"
    data["messages"][2]["items"][0]["id"] = "m2.s1"
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[2].items[0].id"


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("회비 2만 원이에요", "1인당인지 총액인지 모름"),
        ("수빈이 안 가도 교수님이 부르면 갈 거야", "어도와 면이 한 항목에 섞임"),
    ],
)
def test_held_item_keeps_source_text_only_as_evidence(mt, text, reason):
    held = item(
        status="held",
        results=[],
        hold_reason=reason,
        evidence=[{"message": "m1", "fragments": [text]}],
    )
    data, case = one_message(mt, held, text)
    parsed = validate(data, case).messages[0].items[0]
    assert parsed.hold_reason == reason
    assert parsed.results == parsed.conditions == ()


@pytest.mark.parametrize(
    ("speaker", "kind", "valid"),
    [
        ("subin", "correct", True),
        ("ta", "correct", True),
        ("jihyun", "correct", False),
        ("subin", "add", True),
    ],
)
def test_who_can_correct_a_report(mt, speaker, kind, valid):
    text = "수빈이 간대"
    first = item(
        said_by="ta",
        source="unknown",
        hearsay=True,
        evidence=[{"message": "m1", "fragments": [text]}],
    )
    data, case = one_message(mt, first, text)
    second = item(
        id="m2.s1",
        said_by=speaker,
        source=speaker,
        evidence=[
            {
                "message": "m2",
                "fragments": ["아니다, 방금 말 취소" if kind == "correct" else "거기에 나도 갈게"],
            }
        ],
        relation={"kind": kind, "item": "m1.s1"},
    )
    if kind == "correct":
        second.update(status="correction_only", results=[])
    msg2 = Message("m2", speaker, second["evidence"][0]["fragments"][0])
    data["messages"].append({"message": "m2", "items": [second], "empty": None})
    case = replace(case, messages=(*case.messages, msg2))
    if valid:
        validate(data, case)
    else:
        with pytest.raises(FormatError) as error:
            validate(data, case)
        assert error.value.path == "slots.messages[1].items[0].relation.item"


def test_amount_names_and_subjectless_fact(mt):
    data, case = one_message(mt, conditional(FEE, fact(None), results=[fact()]))
    validate(data, case)
    del data["amount_names"]["fee"]
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[0].items[0].conditions[0].amount"


def test_split_clauses_share_verbatim_fragments(mt):
    first = conditional(
        fact("prof", negated=True, negation="안"),
        evidence=[{"message": "m1", "fragments": ["교수님 안 오시면", "나도 가고"]}],
    )
    second = deepcopy(first)
    second.update(id="m1.s2", results=[fact("jihyun")])
    second["evidence"][0]["fragments"] = ["교수님 안 오시면", "지현이도 데려감"]
    data, case = one_message(mt, first, "교수님 안 오시면 나도 가고 지현이도 데려감")
    data["messages"][0]["items"].append(second)
    parsed = validate(data, case).messages[0].items
    assert [(p.results[0].predicate, p.results[0].subject) for p in parsed] == [
        ("attend", "subin"),
        ("attend", "jihyun"),
    ]


def test_even_if_count_accepts_result_alternatives(mt):
    entry = conditional(
        COUNT,
        results=[fact("subin"), fact("junho")],
        condition_kind="even_if",
        said_by="ta",
        source="ta",
    )
    data, case = one_message(mt, entry)
    validate(data, case)
    entry["condition_kind"] = "if"
    with pytest.raises(FormatError) as error:
        parse_slots(data)
    assert error.value.path.endswith(".results")


def test_merge_leaves_earlier_independent_statement(joined):
    data, case = joined
    _, m2, _ = case.messages
    msg = replace(m2, text="나는 갈게. 지현이 가면")
    case = replace(case, messages=(case.messages[0], msg, case.messages[2]))
    own = item(id="m2.s1", evidence=[{"message": "m2", "fragments": ["나는 갈게"]}])
    data["messages"][1].update(items=[own], empty=None)
    parsed = validate(data, case)
    assert [p.id for row in parsed.messages for p in row.items] == ["m2.s1", "m3.s1"]


def test_merge_requires_condition(joined):
    data, case = joined
    entry = data["messages"][2]["items"][0]
    entry.update(conditions=[], condition_kind=None, join=None)
    msgs = (
        case.messages[0],
        Message("m2", "subin", "나 갈게"),
        Message("m3", "subin", "회비도 낼게"),
    )
    for evidence, msg in zip(entry["evidence"], msgs[1:], strict=True):
        evidence["fragments"] = [msg.text]
    with pytest.raises(FormatError) as error:
        validate(data, replace(case, messages=msgs))
    assert error.value.path == "slots.messages[2].items[0].conditions"


def test_fragment_position_and_number(mt):
    text = "MT는 갈게. 등산도 갈게."
    first = item(evidence=[{"message": "m1", "fragments": ["MT는 갈게"]}])
    second = item(id="m1.s2", evidence=[{"message": "m1", "fragments": ["등산도 갈게"]}])
    data, case = one_message(mt, first, text)
    data["messages"][0]["items"] = [second, first]
    validate(data, case)
    second["evidence"][0]["fragments"] = ["갈게"]
    with pytest.raises(FormatError, match="길게") as error:
        validate(data, case)
    assert error.value.path.endswith("items[0].evidence[0].fragments[0]")
    second["evidence"][0]["fragments"] = ["MT는 갈게"]
    first["evidence"][0]["fragments"] = ["등산도 갈게"]
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[0].items[0].id"


def test_fragment_requires_alphanumeric(mt):
    data, case = one_message(mt, item(), "나도 감")
    msg = Message("m2", "subin", "아 아니다, 2번은 취소.")
    correction = item(
        id="m2.s1", relation=CORRECT, evidence=[{"message": "m2", "fragments": ["."]}]
    )
    data["messages"].append({"message": "m2", "items": [correction], "empty": None})
    case = replace(case, messages=(*case.messages, msg))
    with pytest.raises(FormatError) as error:
        validate(data, case)
    assert error.value.path == "slots.messages[1].items[0].evidence[0].fragments[0]"
    correction["evidence"][0]["fragments"] = ["2", "취소"]
    validate(data, case)
