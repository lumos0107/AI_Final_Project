"""공개 MT 예의 손정답을 대조한다. 이 모듈의 전수 검사는 테스트 전용이다."""

import json
import re
from itertools import product
from pathlib import Path

import pytest

from src.formula.case import parse_case
from src.formula.tree import evaluate

MT = Path(__file__).resolve().parents[1] / "examples" / "mt.json"


@pytest.fixture(scope="module")
def mt():
    data = json.loads(MT.read_text(encoding="utf-8"))
    case = parse_case(data["case"])
    ids = [atom.id for atom in case.atoms]
    assignments = [dict(zip(ids, bits, strict=True)) for bits in product((False, True), repeat=5)]
    assert len(assignments) == 32
    return case, data["expected"], assignments


def active_premises(case, mode):
    # MT m1~m5에는 정정이 없고 m5만 전언이다.
    assert all(p.replaces is None for p in case.premises)
    return [p for p in case.premises if mode == "on" or not p.hearsay]


def matching(assignments, premises):
    return [row for row in assignments if all(evaluate(p.formula, row) for p in premises)]


def assert_support(rows, active, evidence, atom, value, messages):
    subset = [p for p in active if set(p.evidence) <= set(evidence)]
    used = {msg for p in subset for msg in p.evidence}
    assert evidence == [msg.id for msg in messages if msg.id in used]
    models = matching(rows, subset)
    assert models and all(row[atom] is value for row in models)
    # 이 MT 손정답의 각 근거가 실제로 쓰였는지도 확인한다.
    for msg in evidence:
        fewer = [p for p in subset if msg not in p.evidence]
        assert any(row[atom] is not value for row in matching(rows, fewer))


def test_premise_meanings_for_all_32_assignments(mt):
    case, _, rows = mt
    for row in rows:
        jihyun = row["attend_jihyun_mt1"]
        subin = row["attend_subin_mt1"]
        junho = row["attend_junho_mt1"]
        prof = row["attend_prof_mt1"]
        assert {p.id: evaluate(p.formula, row) for p in case.premises} == {
            "m2.s1": not subin or jihyun,
            "m3.s1": prof or subin,
            "m4.s1": not (jihyun and subin) or junho,
            "m5.s1": not prof,
        }


@pytest.mark.parametrize(("mode", "model_count"), [("on", 2), ("off", 12)])
def test_status_people_external_and_evidence(mt, mode, model_count):
    case, expected, rows = mt
    answers = expected[mode]
    active = active_premises(case, mode)
    assert [p.id for p in active] == answers["active_premise_ids"]
    models = matching(rows, active)
    assert len(models) == model_count
    assert answers["status"] == "normal"

    targets = {p.id: p.target_atom_id for p in case.people if p.target}
    assert targets.keys() == answers["people"].keys()
    external_people = {p.id for p in case.people if p.external}
    external_atoms = {a.id for a in case.atoms if a.person in external_people}
    assert external_atoms == answers["external"].keys() == {"attend_prof_mt1"}
    conclusions = {atom: answers["people"][person] for person, atom in targets.items()}
    conclusions.update(answers["external"])
    for atom, answer in conclusions.items():
        possible = {row[atom] for row in models}
        value = answer["value"]
        if value is None:
            assert possible == {False, True}
            assert answer["evidence"] == []
        else:
            assert type(value) is bool and possible == {value}
            assert_support(rows, active, answer["evidence"], atom, value, case.messages)


def test_changed_people(mt):
    _, expected, _ = mt
    on, off = expected["on"]["people"], expected["off"]["people"]
    changed = {person for person in on if on[person]["value"] != off[person]["value"]}
    assert changed == set(expected["changed_people"]) == {"subin", "jihyun", "junho"}
    assert len(changed) == len(expected["changed_people"])


def test_junho_conditions_in_each_scope(mt):
    case, expected, rows = mt
    conditions = expected["conditions"]
    goal = conditions["goal"]
    assert (conditions["hearsay"], goal) == ("off", "attend_junho_mt1")
    active = active_premises(case, "off")
    models = matching(rows, active)
    targets = {p.target_atom_id for p in case.people if p.target} - {goal}
    scopes = conditions["scopes"]
    assert [set(scope["allowed_atoms"]) for scope in scopes] == [
        targets,
        targets | {"attend_prof_mt1"},
    ]
    for scope in scopes:
        assert len(scope["allowed_atoms"]) == len(set(scope["allowed_atoms"]))
        sufficient = set()
        for atom in scope["allowed_atoms"]:
            for value in (False, True):
                possible = [row for row in models if row[atom] is value]
                if possible and all(row[goal] for row in possible):
                    sufficient.add((atom, value))
        answers = scope["answers"]
        assert {(a["atom"], a["value"]) for a in answers} == sufficient
        assert len(answers) == len(sufficient)
        for answer in answers:
            assumed = [row for row in rows if row[answer["atom"]] is answer["value"]]
            assert_support(assumed, active, answer["evidence"], goal, True, case.messages)


def test_readme_result_table(mt):
    case, expected, _ = mt
    readme = (MT.parents[1] / "README.md").read_text(encoding="utf-8")
    section = readme.split("## 2.", 1)[1].split("## 3.", 1)[0]
    rows = re.findall(r"^\| (켬|끔) \| ([^|]+) \| ([^|]+) \|$", section, re.MULTILINE)
    assert [row[0] for row in rows] == ["켬", "끔"]
    for setting, attending, undecided in rows:
        answers = expected[{"켬": "on", "끔": "off"}[setting]]["people"]
        people = {p.name: answers[p.id] for p in case.people if p.target}
        observed = {}
        if attending != "없음":
            for cell in attending.split(", "):
                match = re.fullmatch(r"([^()]+)\((m\d+(?:·m\d+)*)\)", cell)
                assert match
                name, evidence = match.groups()
                assert name not in observed
                observed[name] = {"value": True, "evidence": evidence.split("·")}
        if undecided != "없음":
            for name in undecided.split(", "):
                assert name not in observed
                observed[name] = {"value": None, "evidence": []}
        assert observed == people


def test_counterexample_for_wrong_goal(mt):
    case, expected, rows = mt
    wrong = expected["wrong_goal"]
    assert wrong["hearsay"] == "off" and wrong["result"] == "fails"
    assert wrong["atom"] == "attend_subin_mt1" and wrong["value"] is True
    active = active_premises(case, "off")
    counterexamples = [row for row in matching(rows, active) if row[wrong["atom"]] is False]
    witness = wrong["counterexample"]
    assert all(type(value) is bool for value in witness.values())
    assert witness in counterexamples
