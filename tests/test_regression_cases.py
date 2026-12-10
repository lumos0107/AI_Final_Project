"""원문에서 독립적으로 작성한 기대값과 식을 작은 대화마다 전수 검사한다."""

import json
import re
import runpy
from dataclasses import replace
from itertools import product
from pathlib import Path

import pytest

from src.extract.dialogue import read_dialogue
from src.extract.fill import validate_output
from src.extract.slots import parse_slots, validate_slot_links
from src.formula.build import build_case
from src.formula.case import Event
from src.formula.tree import evaluate

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "examples" / "regression"
OLD = {"d01", "d02", "d04", "d05", "d06", "d08", "d09"}
NEW = {
    "direct_conflict",
    "hearsay_conflict",
    "count",
    "fee",
    "shipping",
    "two_directions",
    "negative_scope",
}


def load(case_id):
    data = json.loads((FOLDER / f"{case_id}.json").read_text(encoding="utf-8"))
    slots = parse_slots(data["slots"])
    dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
    inputs = dialogue.messages, dialogue.people, tuple(Event(**e) for e in data["events"])
    validate_slot_links(slots, *inputs)
    return data, slots, build_case(slots, *inputs)


def test_case_inventory_and_original_messages():
    assert {path.stem for path in FOLDER.glob("*.json")} == OLD | NEW
    legacy = runpy.run_path(str(ROOT / "experiments" / "llm-first-test" / "cases.py"))["CASES"]
    for original in legacy:
        key = original["id"]
        if key in OLD:
            data, _, case = load(key)
            assert data["source"] == {"kind": "first_test", "case_id": key}
            assert [(m.id, m.said_by, m.text) for m in case.messages] == original["msgs"]


def assignments(ids):
    return [dict(zip(ids, bits, strict=True)) for bits in product((False, True), repeat=len(ids))]


@pytest.mark.parametrize("case_id", sorted(OLD | NEW))
def test_same_hand_tables_pass_model_output_validator(case_id):
    data, manual, case = load(case_id)
    slots = data["slots"]
    wire = {
        "origin": "model",
        "events": [{**e, "short_name": slots["event_names"][e["id"]]} for e in data["events"]],
        "predicates": [{"id": key, **value} for key, value in slots["predicates"].items()],
        "amount_names": [{"id": key, "name": name} for key, name in slots["amount_names"].items()],
        "target": slots["target"],
        "messages": slots["messages"],
    }
    dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
    checked, events, rebuilt = validate_output(json.dumps(wire, ensure_ascii=False), dialogue)
    assert checked == replace(manual, origin="model")
    assert events == case.events and rebuilt == case


def satisfies(rows, premises):
    return [v for v in rows if all(evaluate(p.formula, v) for p in premises)]


def evidence_ids(case, premises):
    used = {m for p in premises for m in p.evidence}
    return [m.id for m in case.messages if m.id in used]


def check_answer(case, active, rows, possible, atom, answer):
    value = answer["value"]
    values = {v[atom] for v in possible}
    if value is None:
        assert values == {True, False} and answer["evidence"] == []
        return
    assert type(value) is bool and values == {value}
    evidence = answer["evidence"]
    support = [p for p in active if set(p.evidence).issubset(evidence)]
    assert evidence_ids(case, support) == evidence
    assert {v[atom] for v in satisfies(rows, support)} == {value}
    for message in evidence:
        fewer = [p for p in support if message not in p.evidence]
        assert any(v[atom] != value for v in satisfies(rows, fewer))


@pytest.mark.parametrize("case_id", sorted(OLD | NEW))
@pytest.mark.parametrize("mode", ["on", "off"])
def test_hand_expectations(case_id, mode):
    data, slots, case = load(case_id)
    assert data["case_id"] == case_id and slots.origin == "manual"
    assert data["review"] in {"unreviewed", "reviewed"}
    if case_id in NEW:
        assert data["source"] == {"kind": "new"}
    answer = data["expected"][mode]
    replaced = {p.replaces for p in case.premises if p.replaces}
    active = [p for p in case.premises if p.id not in replaced and (mode == "on" or not p.hearsay)]
    assert [p.id for p in active] == answer["active_premise_ids"]
    rows = assignments([atom.id for atom in case.atoms])
    possible = satisfies(rows, active)
    if answer["status"] == "conflict":
        assert not possible and "people" not in answer and "external" not in answer
        core = [p for p in active if p.id in answer["conflict_premise_ids"]]
        assert [p.id for p in core] == answer["conflict_premise_ids"]
        assert evidence_ids(case, core) == answer["evidence"]
        assert not satisfies(rows, core)
        for premise in core:
            assert satisfies(rows, [p for p in core if p != premise])
        return
    assert possible and answer["status"] == "normal"
    targets = {p.id: p.target_atom_id for p in case.people if p.target}
    assert targets.keys() == answer["people"].keys()
    for person, atom in targets.items():
        check_answer(case, active, rows, possible, atom, answer["people"][person])
    external = {p.id for p in case.people if p.external}
    external_atoms = {a.id for a in case.atoms if a.person in external}
    assert answer.get("external", {}).keys() == external_atoms
    for atom in external_atoms:
        check_answer(case, active, rows, possible, atom, answer["external"][atom])


@pytest.mark.parametrize(
    ("item_id", "names", "hand_formula"),
    [
        ("m4.s1", ("yerin", "seojun", "taeho"), lambda a, b, r: not (a and b) or r),
        ("m3.s1", ("seojun", "minji", "yerin"), lambda a, b, r: not (a or b) or r),
    ],
)
def test_all_and_any_truth_tables(item_id, names, hand_formula):
    _, _, case = load("d02")
    tree = next(p.formula for p in case.premises if p.id == item_id)
    ids = [f"attend_{name}_dinner1" for name in names]
    for bits in product((False, True), repeat=3):
        assert evaluate(tree, dict(zip(ids, bits, strict=True))) is hand_formula(*bits)


@pytest.mark.parametrize(
    ("item_id", "speaker", "hand_formula"),
    [
        ("m2.s1", "yeongjin", lambda professor, speaker: professor or speaker),
        ("m3.s1", "dasom", lambda professor, speaker: not professor or not speaker),
    ],
)
def test_negation_scope_truth_tables(item_id, speaker, hand_formula):
    _, _, case = load("negative_scope")
    tree = next(p.formula for p in case.premises if p.id == item_id)
    for p, r in product((False, True), repeat=2):
        assert evaluate(
            tree, {"attend_prof_survey": p, f"attend_{speaker}_survey": r}
        ) is hand_formula(p, r)


def test_coverage_points_to_the_claimed_slots():
    checks = {
        "때만": lambda i: i.condition_kind == "only_if",
        "면": lambda i: i.condition_kind == "if",
        "서로 다른 화자의 면": lambda i: i.condition_kind == "if",
        "양방향": lambda i: i.condition_kind == "iff",
        "어도": lambda i: i.condition_kind == "even_if",
        "모두": lambda i: i.join == "all" and len(i.conditions) == 2,
        "하나라도": lambda i: i.join == "any" and len(i.conditions) == 2,
        "조건 부정": lambda i: i.conditions[0].negated and not i.results[0].negated,
        "결과 부정": lambda i: i.results[0].negated,
        "직접 단정": lambda i: not i.conditions and not i.hearsay and bool(i.results),
        "출처 미상 전언": lambda i: i.hearsay and i.source == "unknown",
        "출처 명시 전언": lambda i: i.hearsay and i.source == "dongha",
        "가능과 참석 구분": lambda i: i.results[0].predicate == "available",
        "조건 없는 응답": lambda i: not i.conditions and i.results[0].predicate == "attend",
        "연속 메시지 근거": lambda i: [e.message for e in i.evidence] == ["m3", "m4"],
        "자기 앞말 고침": lambda i: i.relation.kind == "correct" and i.relation.item == "m2.s1",
        "당사자의 전언 고침": lambda i: i.relation.kind == "correct" and i.relation.item == "m2.s1",
        "정정 없는 뒤 발언": lambda i: i.relation is None and i.results[0].negated,
        "뜻 보류": lambda i: i.status == "held" and bool(i.hold_reason),
        "앞 발언의 내용 채움": lambda i: any(
            f.field == "content" and f.message == "m3" for f in i.fills
        ),
        "인원 조건": lambda i: (
            (
                i.conditions[0].kind,
                i.conditions[0].cmp,
                i.conditions[0].k,
                i.conditions[0].include_subject,
            )
            == ("count", "ge", 3, False)
        ),
        "금액 조건": lambda i: i.conditions[0].kind == "amount_condition",
        "금액 값": lambda i: i.results[0].kind == "amount_value",
        "금액 기준 불명 보류": lambda i: i.status == "held" and "총액" in i.hold_reason,
        "주체 없는 입금 조건": lambda i: (
            i.conditions[0].predicate == "paid" and i.conditions[0].subject is None
        ),
        "입금 확인 단정": lambda i: (
            i.results[0].predicate == "paid" and i.results[0].subject is None
        ),
        "더함": lambda i: i.relation.kind == "add" and i.relation.item == "m3.s1",
    }
    cases = {key: load(key) for key in OLD | NEW}
    entries = re.findall(
        r"^\| ([^|]+) \| (\w+) \| (m\d+(?:\.s\d+)?) \|$",
        (FOLDER / "coverage.md").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    special = {"질문", "묶인 빈 행", "직접 발언 충돌", "전언 켬에서만 충돌"}
    assert {label for label, _, _ in entries} == checks.keys() | special
    assert {key for _, key, _ in entries} == OLD | NEW
    for label, key, ref in entries:
        data, slots, _ = cases[key]
        row = next(r for r in slots.messages if r.message == ref.split(".")[0])
        if label in {"질문", "묶인 빈 행"}:
            assert not row.items
            assert row.empty.reason == ("question" if label == "질문" else "merged")
            if label == "묶인 빈 행":
                assert row.empty.merged_into == "m4.s1"
        elif label in {"직접 발언 충돌", "전언 켬에서만 충돌"}:
            on, off = (data["expected"][mode] for mode in ("on", "off"))
            assert ref in on["conflict_premise_ids"]
            assert off["status"] == ("conflict" if label == "직접 발언 충돌" else "normal")
        else:
            item = next(i for i in row.items if i.id == ref)
            assert checks[label](item), (label, key, ref)


@pytest.mark.parametrize("mode", ["iff", "even_if"])
def test_two_directions_hand_formula(mode):
    _, _, case = load("two_directions")
    premise = next(p for p in case.premises if p.id == ("m2.s1" if mode == "iff" else "m3.s1"))
    for a, b in product((False, True), repeat=2):
        values = {"attend_gang_tour": a, "attend_byeol_tour": b, "rain_tour": b}
        assert evaluate(premise.formula, values) == ((a == b) if mode == "iff" else a)


def test_conflict_wording_and_tidy_statement():
    direct, _, case = load("direct_conflict")
    assert (
        case.messages[0].said_by == "daon"
        and not next(p for p in case.people if p.id == "daon").target
    )
    assert case.messages[1].said_by == "sol"
    hearsay, _, case = load("hearsay_conflict")
    assert case.messages[2].text == "가람이는 못 간다던데."
    assert direct["review"] == hearsay["review"] == "unreviewed"
    assert load("two_directions")[1].predicates["tidy"].statement == "행사가 끝나고 의자를 정리한다"
