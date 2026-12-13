"""데모 대화의 시점마다 판정, 근거, 충돌, 조건 찾기, 켬·끔 차이를 손정답과 대조한다."""

import json

import pytest
from test_stage_three_demos import match_atoms
from test_stage_two_demos import DEMOS, demo_input

from src.dialogue.pipeline import append_message
from src.formula.tree import evaluate, tree_to_data
from src.reason.inputs import build_input
from src.reason.judge import compare_hearsay

NAMES = ["mt", "pottery_fee", "table_instruction"]


def renamed(tree, names):
    if tree["op"] == "atom":
        return dict(tree, id=names[tree["id"]])
    return dict(tree, args=[renamed(a, names) for a in tree["args"]])


def gold_premise(calc, premise_id, names, gold):
    """우리 전제 ID를 근거와 식이 같은 손정답 전제 이름으로 바꾼다."""
    premise = next(p for p in calc.premises if p.id == premise_id)
    formula = renamed(tree_to_data(premise.formula), names)
    (label,) = [
        key
        for key, g in gold["premises"].items()
        if g["evidence"] == list(premise.evidence)
        and g["formula"] == formula
        and g["hearsay"] == premise.hearsay
    ]
    return label


def check_premise_ids(calc, answer, mode):
    """근거 전제 ID가 모두 활성 전제이고, 그 전제들의 근거 메시지 합이 답의 근거와 같은가."""
    active = {p.id: p for p in calc.premises if mode == "on" or not p.hearsay}
    assert answer["active_premise_ids"] == list(active)
    found = [got for got in answer["judgments"].values() if got["value"] is not None]
    found += [c for got in answer["judgments"].values() for c in got.get("conditions", [])]
    for item in found:
        assert item["premise_ids"] and set(item["premise_ids"]) <= set(active), item
        messages = {m for key in item["premise_ids"] for m in active[key].evidence}
        assert sorted(messages, key=lambda m: int(m[1:])) == item["evidence"], item


def check_models(calc, answer, names, gold, expected, mode):
    """미정의 두 배정은 우리 것과 손정답 것 모두 활성 명제를 지키고 값이 갈려야 한다."""
    active = [p for p in calc.premises if mode == "on" or not p.hearsay]
    back = {v: k for k, v in names.items()}
    for atom, result in answer["judgments"].items():
        if result["value"] is not None:
            continue
        want = expected["judgments"][names[atom]]
        for field, value in (("when_true", True), ("when_false", False)):
            named = gold["assignments"][want[field]]
            theirs = {back[k]: v for k, v in named.items() if k in back}
            for model in (result[field], theirs):
                assert model[atom] is value
                assert all(evaluate(p.formula, model) for p in active), (atom, field)


@pytest.mark.parametrize("name", NAMES)
def test_demo_judgments_at_each_checkpoint(db, name):
    gold = json.loads((DEMOS / f"{name}_expected.json").read_text(encoding="utf8"))
    points = {p["last_seq"]: p for p in gold["checkpoints"]}
    messages, reader = demo_input(name)
    for seq, message in enumerate(messages, 1):
        assert append_message(db, **message, reader=reader)["status"] == "processed"
        if seq not in points:
            continue
        point = points[seq]
        names = match_atoms(db, gold["atoms"], seq)
        calc = build_input(db)
        assert calc.last_seq == seq
        kinds = {names[a.id]: a.kind for a in calc.atoms}
        assert kinds == {
            key: {"amount": "other"}.get(a["kind"], a["kind"])
            for key, a in gold["atoms"].items()
            if a["first_seq"] <= seq
        }
        result = compare_hearsay(calc)
        for mode in ("on", "off"):
            answer, expected = result[mode], point[mode]
            assert answer["status"] == expected["status"], (seq, mode)
            active = [gold_premise(calc, p, names, gold) for p in answer["active_premise_ids"]]
            assert active == expected["active_premise_ids"], (seq, mode)
            if expected["status"] == "conflict":
                assert answer["judgments"] == {}
                clash = answer["conflict"]
                assert clash["evidence"] == expected["conflict"]["evidence"]
                assert [
                    gold_premise(calc, p, names, gold) for p in clash["premise_ids"]
                ] == expected["conflict"]["premise_ids"]
                continue
            assert {names[a] for a in answer["judgments"]} == set(expected["judgments"])
            for atom, got in answer["judgments"].items():
                want = expected["judgments"][names[atom]]
                assert got["value"] is want["value"], (seq, mode, atom)
                assert got["evidence"] == want["evidence"], (seq, mode, atom)
                assert ("conditions" in got) == ("conditions" in want), (seq, mode, atom)
                if "conditions" in want:
                    found = [
                        {k: v for k, v in c.items() if k != "premise_ids"}
                        | {"formula": renamed(c["formula"], names)}
                        for c in got["conditions"]
                    ]
                    assert found == want["conditions"], (seq, mode, atom)
            check_premise_ids(calc, answer, mode)
            check_models(calc, answer, names, gold, expected, mode)
        # 손정답의 차이 목록은 사람이 적은 순서라 묶음으로 견준다. 우리 순서는 원자가 생긴 순서다.
        changed = [names[a] for a in result["changed_targets"]]
        assert sorted(changed) == sorted(point["changed_targets"]), seq
        assert len(changed) == len(set(changed))
    reader.finish()


def test_table_demo_shows_conflict_then_valid_instruction_after_retraction(db):
    messages, reader = demo_input("table_instruction")
    states = []
    for message in messages:
        append_message(db, **message, reader=reader)
        result = compare_hearsay(build_input(db))
        states.append((result["on"]["status"], result["state"]))
    clash = dict(on="conflict", off="conflict")
    assert states == [
        ("normal", None),
        ("conflict", clash),
        ("conflict", clash),
        ("normal", None),
        ("normal", None),
    ]
    calc = build_input(db)
    (atom,) = calc.atoms
    answer = compare_hearsay(calc)["on"]["judgments"][atom.id]
    # 요약 뒤에도 지금 유효한 지시가 근거 메시지와 함께 나온다.
    assert answer["value"] is False and answer["evidence"] == ["m3"]
    assert [d.reason for d in calc.dropped] == ["corrected"]
