import json
import re
from dataclasses import replace
from pathlib import Path

import pytest

from src.extract.slots import parse_slots
from src.formula.build import build_case
from src.formula.case import Event, Held, Message, case_to_data, case_to_json, parse_case
from src.formula.tree import Atom, Count, FormatError, Operation, evaluate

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


def test_direction_by_assignment():
    values = {S.id: False, H.id: True}
    outcomes = []
    for kind in ("if", "only_if", "iff"):
        entry = proposition(fact("junho"), conditions=[fact("subin")], kind=kind)
        case = build_case(*inputs(("junho", "수빈과 나의 참석 조건", entry)))
        outcomes.append(evaluate(case.premises[0].formula, values))
    assert outcomes == [True, False, False]


def test_hearsay_count_excludes_result_subject():
    entry = proposition(fact("junho"), conditions=[count("ge", 2)], hearsay=True, source="unknown")
    case = build_case(*inputs(("subin", "준호는 두 명 이상 가면 간대", entry)))
    (premise,) = case.premises
    assert (premise.said_by, premise.hearsay, premise.source) == ("subin", True, "unknown")
    assert premise.formula == Operation("imp", (Count((M, J, S), "ge", 2), H))
    assert (
        premise.sentence == "준호를 제외한 판정 대상의 MT 참석 인원이 2명 이상이면 준호가 MT에 간다"
    )


@pytest.mark.parametrize("condition", [count("lt", 0), count("gt", 3), count("ge", 5, True)])
def test_impossible_count_is_held(condition):
    item = proposition(fact("junho"), conditions=[condition])
    case = build_case(*inputs(("junho", "인원이 맞으면 감", item)))
    assert not case.premises
    (held,) = case.held
    assert held.message == "m1" and "늘 거짓" in held.reason


def test_even_if_discards_conditions_before_count_and_amount():
    entry = proposition(fact("junho"), conditions=[count("lt", 0), fee()], kind="even_if")
    case = build_case(
        *inputs(
            ("junho", "인원이나 회비가 어떻든 나는 감", entry),
            ("minsu", "1인당 2만 원", proposition(price(20000))),
        )
    )
    (premise,) = case.premises
    assert (premise.formula, premise.sentence) == (H, "준호가 MT에 간다")
    assert not case.held and F.id not in {atom.id for atom in case.atoms}


@pytest.mark.parametrize(
    ("value", "cmp", "truth"),
    [
        (15000, "le", True),
        (21000, "le", False),
        (19999, "ge", False),
        (20000, "ge", True),
    ],
)
def test_amount_value_selects_atom_or_negation(value, cmp, truth):
    case = build_case(
        *inputs(
            ("subin", "2만 원 기준이면 감", proposition(fact("subin"), conditions=[fee(cmp)])),
            ("minsu", "회비 금액을 알려 줌", proposition(price(value))),
        )
    )
    atom = Atom(f"fee_per_person_{cmp}_20000_mt1")
    assert case.premises[1].formula == (atom if truth else Operation("not", (atom,)))
    assert case.premises[1].sentence == f"MT의 1인당 회비가 {value:,}원이다"


@pytest.mark.parametrize(
    "other",
    [
        {"basis": "total"},
        {"amount": "deposit"},
        {"event": "trip"},
    ],
)
def test_unmatched_amount_is_neither_premise_nor_held(other):
    case = build_case(
        *inputs(
            ("subin", "MT 1인당 회비 기준", proposition(fact("subin"), conditions=[fee()])),
            ("minsu", "다른 금액", proposition(price(20000, **other))),
            event_names={"trip": "여행"},
        )
    )
    assert [p.id for p in case.premises] == ["m1.s1"]
    assert not case.held


@pytest.mark.parametrize(("relation", "expected"), [("correct", "m1.s1"), ("add", None)])
def test_relations_preserve_both_premises(relation, expected):
    case = build_case(
        *inputs(
            ("subin", "나 감", proposition(fact("subin"))),
            (
                "subin",
                "교수님 오시면 감",
                proposition(
                    fact("subin"),
                    conditions=[fact("prof")],
                    relation={"kind": relation, "item": "m1.s1"},
                ),
            ),
        )
    )
    assert [p.replaces for p in case.premises] == [None, expected]


@pytest.mark.parametrize(
    "earlier",
    [
        proposition(status="held", hold_reason="누구를 말했는지 모름"),
        proposition(price(15000)),
    ],
)
def test_correction_of_item_without_premise(earlier):
    case = build_case(
        *inputs(
            ("subin", "앞서 한 말", earlier),
            (
                "subin",
                "아까 말 고칠게 나도 감",
                proposition(fact("subin"), relation={"kind": "correct", "item": "m1.s1"}),
            ),
        )
    )
    assert [(p.id, p.replaces) for p in case.premises] == [("m2.s1", None)]
    assert case.held == ((Held("m1", earlier["hold_reason"]),) if earlier["hold_reason"] else ())


def test_correction_only_reports_original_path():
    data = inputs(
        ("subin", "나 감", proposition(fact("subin"))),
        (
            "subin",
            "아까 거 취소",
            proposition(status="correction_only", relation={"kind": "correct", "item": "m1.s1"}),
        ),
    )
    with pytest.raises(FormatError) as error:
        build_case(replace(data[0], messages=data[0].messages[::-1]), *data[1:])
    assert error.value.path == "slots.messages[0].items[0].status"


def test_merged_evidence_excludes_fill_source():
    data = inputs(
        ("minsu", "금요일에 MT 갈 사람?"),
        ("subin", "나도"),
        (
            "subin",
            "수빈 말고 교수님 가면",
            proposition(
                fact("subin"),
                conditions=[fact("prof")],
                evidence=[
                    {"message": "m2", "fragments": ["나도"]},
                    {"message": "m3", "fragments": ["교수님 가면"]},
                ],
                fills=[{"message": "m1", "field": "event"}],
            ),
        ),
    )
    slots = data[0]
    a, b, c = slots.messages
    b = replace(b, empty=replace(b.empty, reason="merged", merged_into="m3.s1"))
    case = build_case(replace(slots, messages=(a, b, c)), *data[1:])
    assert case.premises[0].evidence == ("m2", "m3")
    assert not case.held


OTHER_PREDICATES = {
    "payment_confirmed": {
        "statement": "입금이 확인된다",
        "if_form": "입금이 확인되면",
        "only_if_form": "입금이 확인될 때만",
        "noun": "입금 확인",
        "event_particle": "",
    },
    "ship": {
        "statement": "바로 발송한다",
        "if_form": "바로 발송하면",
        "only_if_form": "바로 발송할 때만",
        "noun": "발송",
        "event_particle": "을",
    },
}


def test_target_from_slots_and_deterministic_order():
    ship = fact("minsu", "ship", "order")
    confirmed = fact(None, "payment_confirmed", "order")
    slots, msgs, people, events = inputs(
        (
            "minsu",
            "입금 확인되면 발송. 금액은 만 원",
            proposition(price(10000), id="m1.s10"),
            proposition(ship, conditions=[confirmed], id="m1.s2"),
        ),
        ("subin", "1인당 2만 원 이하면 참석", proposition(fact("subin"), conditions=[fee()])),
        predicates=OTHER_PREDICATES,
        event_names={"order": "주문"},
    )
    slots = replace(slots, target=replace(slots.target, predicate="ship", event="order"))
    a, b = slots.messages
    shuffled = replace(slots, messages=(b, replace(a, items=a.items[::-1])))
    case = build_case(slots, msgs, people, events)
    assert case_to_json(case) == case_to_json(build_case(slots, msgs, people, events))
    assert case_to_json(case) == case_to_json(build_case(shuffled, msgs, people, events))
    assert [p.id for p in case.premises] == ["m1.s2", "m1.s10", "m2.s1"]
    assert [a.id for a in case.atoms] == [
        "ship_minsu_order",
        "ship_jihyun_order",
        "ship_subin_order",
        "ship_junho_order",
        "ship_prof_order",
        "payment_confirmed_order",
        F.id,
        S.id,
    ]
    assert case.people[0].target_atom_id == "ship_minsu_order"
    assert case.atoms[5].person is None and case.atoms[5].label == "주문 입금 확인"
    assert case.premises[0].sentence == "주문 입금이 확인되면 민수가 주문을 바로 발송한다"


def test_result_disjunction_and_mixed_condition_text():
    entry = proposition(
        fact("junho"),
        fact("subin", negation="못"),
        conditions=[fact("prof"), fee()],
        join="any",
        kind="only_if",
    )
    case = build_case(*inputs(("junho", "교수 참석이나 회비 조건일 때만 둘 중 하나", entry)))
    (premise,) = case.premises
    assert premise.formula == Operation(
        "imp",
        (
            Operation("or", (H, Operation("not", (S,)))),
            Operation("or", (P, F)),
        ),
    )
    assert premise.sentence == (
        "‘교수가 MT에 간다’, ‘MT의 1인당 회비가 20,000원 이하이다’ 중 하나 이상이 성립할 때만 "
        "‘준호가 MT에 간다’, ‘수빈이 MT에 못 간다’ 중 하나 이상이 성립한다"
    )


def _table_examples():
    s, j, h, p = (fact(name) for name in ("subin", "jihyun", "junho", "prof"))
    examples = [
        ("~면", "jihyun", proposition(j, conditions=[s]), "수빈이 MT에 가면 지현이 MT에 간다"),
        (
            "~때만",
            "jihyun",
            proposition(j, conditions=[s], kind="only_if"),
            "수빈이 MT에 갈 때만 지현이 MT에 간다",
        ),
        (
            "두 방향",
            "jihyun",
            proposition(j, conditions=[s], kind="iff"),
            "‘수빈이 MT에 간다’와 ‘지현이 MT에 간다’의 참·거짓이 같다",
        ),
        (
            "둘 다",
            "junho",
            proposition(h, conditions=[j, s]),
            "지현과 수빈이 둘 다 MT에 가면 준호가 MT에 간다",
        ),
        (
            "하나라도",
            "junho",
            proposition(h, conditions=[j, s], join="any"),
            "지현과 수빈 중 한 명 이상이 MT에 가면 준호가 MT에 간다",
        ),
        (
            "조건 부정",
            "subin",
            proposition(s, conditions=[fact("prof", negation="안")]),
            "교수가 MT에 안 가면 수빈이 MT에 간다",
        ),
        (
            "결과 부정",
            "subin",
            proposition(fact("subin", negation="안"), conditions=[p]),
            "교수가 MT에 가면 수빈이 MT에 안 간다",
        ),
        ("단정", "subin", proposition(s), "수빈이 MT에 간다"),
        (
            "전언",
            "ta",
            proposition(fact("prof", negation="못"), hearsay=True, source="unknown"),
            "교수가 MT에 못 간다",
        ),
        (
            "인원",
            "junho",
            proposition(h, conditions=[count("ge", 2)]),
            "준호를 제외한 판정 대상의 MT 참석 인원이 2명 이상이면 준호가 MT에 간다",
        ),
        (
            "다른 약속",
            "minsu",
            proposition(
                fact("minsu", "ship", "order"),
                conditions=[fact(None, "payment_confirmed", "order")],
            ),
            "주문 입금이 확인되면 민수가 주문을 바로 발송한다",
        ),
        (
            "금액 조건",
            "subin",
            proposition(s, conditions=[fee()]),
            "MT의 1인당 회비가 20,000원 이하이면 수빈이 MT에 간다",
        ),
    ]
    for label, speaker, item, sentence in examples:
        case = build_case(
            *inputs(
                (speaker, sentence, item),
                predicates=OTHER_PREDICATES,
                event_names={"order": "주문"},
            )
        )
        yield label, case.premises[0], sentence
    case = build_case(
        *inputs(
            ("subin", "회비가 2만 원 이하면 감", proposition(s, conditions=[fee()])),
            ("minsu", "1인당 회비 1만 5천 원", proposition(price(15000))),
        )
    )
    yield "금액 단정", case.premises[1], "MT의 1인당 회비가 15,000원이다"


def _table_notation(tree):
    if isinstance(tree, Atom):
        return {
            M.id: "민수",
            S.id: "S",
            J.id: "J",
            H.id: "H",
            P.id: "P",
            F.id: "F",
            "payment_confirmed_order": "payment_confirmed",
            "ship_minsu_order": "ship_order",
        }[tree.id]
    args = ", ".join(_table_notation(a) for a in tree.args)
    if isinstance(tree, Count):
        return f"count({tree.cmp}, {tree.k}, [{args}])"
    return f"{tree.op}({args})"


def test_format_table_thirteen_rows_against_conversion():
    doc = (ROOT / "docs/design/03_formats.md").read_text(encoding="utf-8")
    section = doc.split("## 4.", 1)[1].split("## 5.", 1)[0]
    rows = {}
    for line in section.splitlines():
        if line.startswith("| ") and not line.startswith("| 꼴 |"):
            label, _, notation = (cell.strip() for cell in line.strip("|").split("|"))
            rows[label] = re.findall(r"`([^`]+)`", notation)
    examples = list(_table_examples())
    assert len(rows) == len(examples) == 13
    assert list(rows) == [label for label, _, _ in examples]
    for label, premise, sentence in examples:
        assert premise.sentence == sentence, label
        expected = [_table_notation(premise.formula)]
        if premise.hearsay:
            assert premise.source == "unknown"
            expected.append("hearsay: true")
        assert rows[label] == expected, label


@pytest.mark.parametrize(
    ("condition", "kind"),
    [
        (fact("prof"), "even_if"),
        (None, "if"),
    ],
)
def test_even_if_and_unconditional_reply_yield_result_only(condition, kind):
    text = "교수님 오셔도 나 감" if condition else "그럼 나 감"
    entry = proposition(fact("subin"), conditions=[condition] if condition else [], kind=kind)
    case = build_case(*inputs(("subin", text, entry)))
    assert (case.premises[0].formula, case.premises[0].sentence) == (S, "수빈이 MT에 간다")


def test_results_sharing_predicate_use_or():
    entry = proposition(fact("junho"), fact("subin"))
    case = build_case(*inputs(("junho", "나나 수빈이 중 한 명 이상 감", entry)))
    assert case.premises[0].formula == Operation("or", (H, S))
    assert case.premises[0].sentence == "준호와 수빈 중 한 명 이상이 MT에 간다"


def test_other_negation_on_subjectless_fact():
    entry = proposition(
        fact("minsu", "ship", "order"),
        conditions=[fact(None, "payment_confirmed", "order", "아니다")],
    )
    case = build_case(
        *inputs(
            ("minsu", "입금 확인이 아니면 내가 발송", entry),
            predicates=OTHER_PREDICATES,
            event_names={"order": "주문"},
        )
    )
    assert (
        case.premises[0].sentence
        == "‘주문 입금이 확인된다’라는 말이 사실이 아니면 민수가 주문을 바로 발송한다"
    )
    assert case.premises[0].formula == Operation(
        "imp",
        (
            Operation("not", (Atom("payment_confirmed_order"),)),
            Atom("ship_minsu_order"),
        ),
    )


def test_count_uses_custom_target_with_empty_population():
    entry = proposition(fact("minsu", "ship", "order"), conditions=[count("le", 0)])
    slots, msgs, people, events = inputs(
        ("minsu", "다른 발송자가 없으면 내가 발송", entry),
        predicates=OTHER_PREDICATES,
        event_names={"order": "주문"},
    )
    slots = replace(slots, target=replace(slots.target, predicate="ship", event="order"))
    only_minsu = [replace(p, target=p.id == "minsu") for p in people]
    case = build_case(slots, msgs, only_minsu, events)
    assert case.premises[0].formula == Operation(
        "imp", (Count((), "le", 0), Atom("ship_minsu_order"))
    )
    assert (
        case.premises[0].sentence
        == "민수를 제외한 판정 대상의 주문 발송 인원이 0명 이하이면 민수가 주문을 바로 발송한다"
    )
    case = build_case(slots, msgs, people, events)
    condition = case.premises[0].formula.args[0]
    assert condition.args == tuple(
        Atom(f"ship_{who}_order") for who in ("jihyun", "subin", "junho")
    )
