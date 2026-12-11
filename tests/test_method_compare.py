import json
from copy import deepcopy
from dataclasses import replace

import pytest

from src.extract.direct_output import validate_direct_output
from src.extract.fill import validate_output
from src.extract.judgment_compare import JudgmentReferences
from src.extract.method_compare import (
    atom_alignment,
    equivalent,
    formula_counts,
    method_alignment,
    on_hit,
)
from src.formula.tree import Atom, Count, Operation

A, B = Atom("a"), Atom("b")
AB = Operation("imp", (A, B))
BA = Operation("imp", (B, A))


@pytest.mark.parametrize(
    ("left", "right", "mapped", "match"),
    [
        (AB, Operation("or", (Operation("not", (A,)), B)), {"a": "a", "b": "b"}, True),
        (AB, BA, {"a": "a", "b": "b"}, False),
        (A, A, {}, False),
        (Operation("iff", (A, A)), Operation("iff", (B, B)), {}, True),
        (
            Count((A, B), "ge", 2),
            Operation("and", (Atom("x"), Atom("y"))),
            {"x": "a", "y": "b"},
            True,
        ),
        (Count((A,), "le", 0), Count((A,), "le", 0), {}, False),
    ],
)
def test_all_assignments(left, right, mapped, match):
    assert equivalent(left, right, mapped) is match


def test_amount_and_fact_keys_are_distinct_and_unmapped_is_independent():
    amount = ("amount", "fee", "per_person", "le", 20000, "e")
    gold = {"a": amount, "g": ("fact", "attend", None, "e")}
    model = {
        "m": (*amount[:-1], "model_event"),
        "a": ("amount", "cost", *amount[2:-1], "model_event"),
        "f": ("fact", "go", None, "model_event"),
        "t": ("amount", "fee", "total", "le", 20000, "model_event"),
    }
    refs = JudgmentReferences(
        {"go": "attend"}, {"model_event": "e"}, [], {"go": "attend"}, {"model_event": "e"}
    )
    mapped, _ = atom_alignment(gold, model, refs)
    assert mapped == {"m": "a", "f": "g"}
    assert equivalent(Atom("a"), Atom("m"), mapped)
    assert not equivalent(Atom("a"), Atom("a"), mapped)


def test_pairing_missing_extra_and_one_prediction_per_item(mt_output, mt_direct, mt_dialogue):
    # 정답 둘이 같은 조각과 결과 주체다. 모델에는 한 항목만 남긴다.
    row = mt_output["messages"][1]
    row["items"].append(dict(deepcopy(row["items"][0]), id="m2.s2"))
    gold, _, gold_case = validate_output(json.dumps(mt_output), mt_dialogue)
    model, _, actual = validate_direct_output(json.dumps(mt_direct), mt_dialogue)
    align = method_alignment(gold, gold_case, model, actual, {"predicates": {}, "events": {}})
    assert len(set(align["items"].values())) == len(align["items"]) == 4
    assert formula_counts(gold_case, actual, align) == (5, 4, 4, 0, 1, 0)
    # 항목 짝은 남아 있으나 이 정답 항목에서 전제가 나오지 않은 경우.
    fewer = replace(gold_case, premises=tuple(p for p in gold_case.premises if p.id != "m2.s1"))
    assert formula_counts(fewer, actual, align) == (4, 4, 3, 0, 1, 1)
    assert formula_counts(gold_case, None, None) == (5, None, 0, 0, 5, 0)
    assert formula_counts(gold_case, replace(actual, premises=()), align) == (5, 0, 0, 0, 5, 0)


def test_real_held_pair_can_gain_predicted_premise(mt_output, mt_direct, mt_dialogue):
    g = mt_output["messages"][1]["items"][0]
    g.update(
        status="held",
        hold_reason="판단 보류",
        results=[],
        conditions=[],
        condition_kind=None,
        join=None,
    )
    m = mt_direct["messages"][1]["items"][0]
    m["targets"][0]["subject"] = None
    mt_direct["atoms"].append(dict(m["targets"][0], id="meeting", label="MT 참석"))
    m["formula"] = {"op": "atom", "id": "meeting"}
    gold, _, gold_case = validate_output(json.dumps(mt_output), mt_dialogue)
    model, _, actual = validate_direct_output(json.dumps(mt_direct), mt_dialogue)
    align = method_alignment(gold, gold_case, model, actual, {"predicates": {}, "events": {}})
    assert align["items"]["m2.s1"] == "m2.s1"
    assert formula_counts(gold_case, actual, align) == (3, 4, 3, 0, 0, 1)


def test_declared_alias_precedes_single_event_mapping(mt_output, mt_direct, mt_dialogue):
    gold, _, gold_case = validate_output(json.dumps(mt_output), mt_dialogue)
    raw = json.dumps(mt_direct).replace('"mt1"', '"weekend"').replace('"attend"', '"join"')
    model, _, actual = validate_direct_output(raw, mt_dialogue)
    aliases = {"predicates": {"join": "attend"}, "events": {}}
    align = method_alignment(gold, gold_case, model, actual, aliases)
    assert align["same_target"] and [(a["source"], a["target"]) for a in align["automatic"]] == [
        ("weekend", "mt1")
    ]
    assert formula_counts(gold_case, actual, align) == (4, 4, 4, 0, 0, 0)
    model.atoms["overlap"] = model.atoms[next(iter(model.atoms))]
    model.atom_keys["overlap"] = ("fact", "attend", "subin", "weekend")
    ambiguous = method_alignment(gold, gold_case, model, actual, aliases)
    assert not ambiguous["same_target"] and "overlap" not in ambiguous["atoms"]


@pytest.mark.parametrize(
    ("target", "ids", "hit"),
    [(True, ["a"], True), (True, ["a", "extra"], False), (True, [], False), (False, ["a"], False)],
)
def test_win_requires_exact_people_and_target(target, ids, hit):
    expected = dict(status="normal", people={"a": {"value": None}})
    result = dict(
        same_target=target, on=dict(status="normal", people={i: {"value": None} for i in ids})
    )
    assert on_hit(expected, result) is hit
    assert not on_hit(expected, {"on": None})
    assert on_hit({"status": "conflict"}, {"on": {"status": "conflict"}})


def test_formula_cells_match_handwritten_counts(mt_output, mt_direct, mt_dialogue):
    gold, _, gold_case = validate_output(json.dumps(mt_output), mt_dialogue)
    model, _, model_case = validate_direct_output(json.dumps(mt_direct), mt_dialogue)
    alignment = method_alignment(
        gold, gold_case, model, model_case, {"predicates": {}, "events": {}}
    )
    # m2는 동치, m3는 불일치, m4는 정답에만, m5는 예측에만 있다.
    g2, g3, g4, _ = gold_case.premises
    m2, m3, _, m5 = model_case.premises
    actual = replace(
        model_case, premises=(m2, replace(m3, formula=Operation("not", (m3.formula,))), m5)
    )
    assert formula_counts(replace(gold_case, premises=(g2, g3, g4)), actual, alignment) == (
        3,
        3,
        1,
        1,
        1,
        1,
    )
