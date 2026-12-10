import json
from dataclasses import replace
from pathlib import Path

import pytest

from src.extract.slots import parse_slots
from src.formula.build import build_case
from src.formula.case import Event, Message, case_to_data, case_to_json, parse_case
from src.formula.tree import Atom, Count, FormatError, Operation

ROOT = Path(__file__).resolve().parents[1]


def mt_data():
    return json.loads((ROOT / "examples/mt.json").read_text(encoding="utf-8"))


def fact(subject, predicate="attend", event="mt1", negation=None):
    return dict(
        kind="fact",
        subject=subject,
        predicate=predicate,
        event=event,
        negated=negation is not None,
        negation=negation,
    )


def count(cmp, k, include=False):
    return dict(kind="count", cmp=cmp, k=k, include_subject=include)


def fee(cmp="le", won=20000, **changes):
    return {
        "kind": "amount_condition",
        "amount": "fee",
        "basis": "per_person",
        "event": "mt1",
        "cmp": cmp,
        "threshold_won": won,
        **changes,
    }


def price(won, **changes):
    return {
        "kind": "amount_value",
        "amount": "fee",
        "basis": "per_person",
        "event": "mt1",
        "value_won": won,
        **changes,
    }


def proposition(*results, conditions=(), kind="if", join="all", **changes):
    return {
        "status": "proposition",
        "hearsay": False,
        "fills": [],
        "relation": None,
        "hold_reason": None,
        "results": list(results),
        "conditions": list(conditions),
        "condition_kind": kind if conditions else None,
        "join": join if conditions else None,
        **changes,
    }


def inputs(*lines, predicates=None, event_names=None):
    """각 줄은 (화자, 원문, 항목...)이다. 읽기와 이어짐 검사를 거치는 작은 대화를 만든다."""
    mt = mt_data()
    header = mt["slots"]
    header["predicates"].update(predicates or {})
    header["amount_names"] = {"fee": "회비", "deposit": "예약금"}
    header["event_names"].update(event_names or {})
    header["messages"] = []
    people = tuple(replace(p, target_atom_id=None) for p in parse_case(mt["case"]).people)
    events = tuple(Event(key, name) for key, name in header["event_names"].items())
    messages = []
    for n, (speaker, text, *entries) in enumerate(lines, 1):
        message = f"m{n}"
        messages.append(Message(message, speaker, text))
        items = [
            {
                "id": f"{message}.s{i}",
                "said_by": speaker,
                "source": speaker,
                "evidence": [{"message": message, "fragments": [text]}],
                **entry,
            }
            for i, entry in enumerate(entries, 1)
        ]
        empty = None if items else {"reason": "question", "note": None, "merged_into": None}
        header["messages"].append({"message": message, "items": items, "empty": empty})
    return parse_slots(header), tuple(messages), people, events


S = Atom("attend_subin_mt1")
J = Atom("attend_jihyun_mt1")
H = Atom("attend_junho_mt1")
P = Atom("attend_prof_mt1")
M = Atom("attend_minsu_mt1")
F = Atom("fee_per_person_le_20000_mt1")


def test_mt_build_equals_handwritten_case():
    mt = mt_data()
    expected = parse_case(mt["case"])
    result = build_case(
        parse_slots(mt["slots"]),
        expected.messages,
        [replace(p, target_atom_id=None) for p in expected.people],
        expected.events,
    )
    assert result == expected
    assert case_to_data(result) == mt["case"]


def test_case_json_round_trip():
    data = mt_data()["case"]
    case = parse_case(data)
    assert case_to_data(case) == data
    assert parse_case(json.loads(case_to_json(case))) == case


@pytest.mark.parametrize(
    ("comparison", "k", "include", "expected"),
    [
        ("ge", 2, False, Count((M, J, S), "ge", 2)),
        ("le", 2, False, Count((M, J, S), "le", 2)),
        ("gt", 2, False, Count((M, J, S), "ge", 3)),
        ("lt", 2, False, Count((M, J, S), "le", 1)),
        ("ge", 4, True, Count((M, J, S, H), "ge", 4)),
    ],
)
def test_count_tree(comparison, k, include, expected):
    item = proposition(fact("junho"), conditions=[count(comparison, k, include)])
    case = build_case(*inputs(("junho", "인원이 맞으면 나도 감", item)))
    assert not case.held
    assert case.premises[0].formula == Operation("imp", (expected, H))
    scope = "포함한" if include else "제외한"
    bound = {"ge": "이상", "le": "이하", "gt": "초과", "lt": "미만"}[comparison]
    assert case.premises[0].sentence == (
        f"준호를 {scope} 판정 대상의 MT 참석 인원이 {k}명 {bound}이면 준호가 MT에 간다"
    )


def test_amount_compared_with_later_thresholds():
    ge = Atom("fee_per_person_ge_10000_mt1")
    slots = inputs(
        ("minsu", "1인당 2만 원", proposition(price(20000))),
        ("subin", "2만 원 이하면 감", proposition(fact("subin"), conditions=[fee()])),
        (
            "junho",
            "2만 원 넘으면 안 감",
            proposition(fact("junho", negation="안"), conditions=[fee("gt")]),
        ),
        (
            "jihyun",
            "1만 원 미만이면 감",
            proposition(fact("jihyun"), conditions=[fee("lt", 10000)]),
        ),
    )
    case = build_case(*slots)
    assert [a.id for a in case.atoms[-2:]] == [F.id, ge.id]
    assert [p.formula for p in case.premises] == [
        Operation("and", (F, ge)),
        Operation("imp", (F, S)),
        Operation("imp", (Operation("not", (F,)), Operation("not", (H,)))),
        Operation("imp", (Operation("not", (ge,)), J)),
    ]
    assert [p.sentence for p in case.premises] == [
        "MT의 1인당 회비가 20,000원이다",
        "MT의 1인당 회비가 20,000원 이하이면 수빈이 MT에 간다",
        "MT의 1인당 회비가 20,000원 초과이면 준호가 MT에 안 간다",
        "MT의 1인당 회비가 10,000원 미만이면 지현이 MT에 간다",
    ]


def test_atom_id_collision_reports_slot():
    # attend_subin + 주체 없음과 attend + subin이 같은 ID를 만든다.
    pred = mt_data()["slots"]["predicates"]["attend"]
    data = inputs(
        ("subin", "출석 확인", proposition(fact(None, "attend_subin"))),
        predicates={"attend_subin": pred},
    )
    with pytest.raises(FormatError) as error:
        build_case(*data)
    assert error.value.path == "slots.messages[0].items[0].results[0]"
