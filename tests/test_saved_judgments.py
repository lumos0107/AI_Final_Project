import json
from dataclasses import asdict, replace
from itertools import product

import pytest

from src.demo import _events, read_analysis
from src.extract.compare import _pairs, _reference_aliases, _units
from src.extract.judgment_compare import predicate_atom_keys, read_aliases
from src.extract.judgment_report import EXAMPLES, case_paths
from src.extract.slots import AmountCondition, parse_slots
from src.extract.snapshot import replay_snapshot
from src.formula.build import build_case
from src.formula.tree import Atom, Operation, atom_ids, evaluate

CASES = case_paths(EXAMPLES)


@pytest.mark.parametrize(("path", "saved"), CASES, ids=[p.stem for p, _ in CASES])
def test_two_independent_replays_reproduce_both_judgments(path, saved, monkeypatch):
    monkeypatch.setattr("socket.socket.connect", lambda *_: pytest.fail("저장본에서 연결"))
    first = read_analysis(path, snapshot_path=saved)
    second = read_analysis(path, snapshot_path=saved)
    assert first["snapshot_status"] == second["snapshot_status"]
    for mode in ("on", "off"):
        if first["snapshot_status"] in ("ok", "questions_only"):
            assert first[mode] is not None and first[mode] is not second[mode]
        else:
            assert first[mode] is None
        assert first[mode] == second[mode]


def semantic_fields(item, predicates, events):
    def fact_fields(fact):
        fields = asdict(fact)
        # 부정의 표면 표현은 문장에 쓰고, 식에는 부정 여부를 쓴다.
        fields.pop("negation", None)
        if "predicate" in fields:
            fields["predicate"] = predicates[fields["predicate"]]
        if "event" in fields:
            fields["event"] = events[fields["event"]]
        return fields

    return (
        item.status,
        item.condition_kind,
        item.join,
        [fact_fields(f) for f in item.conditions],
        [fact_fields(f) for f in item.results],
    )


def atom_keys(slots, case, predicates, events):
    keys = predicate_atom_keys(slots, case, predicates, events)
    for row in slots.messages:
        for item in row.items:
            for fact in item.conditions:
                if isinstance(fact, AmountCondition):
                    bound = {"gt": "le", "lt": "ge"}.get(fact.cmp, fact.cmp)
                    key = f"{fact.amount}_{fact.basis}_{bound}_{fact.threshold_won}_{fact.event}"
                    keys[key] = (
                        "amount",
                        fact.amount,
                        fact.basis,
                        bound,
                        fact.threshold_won,
                        events[fact.event],
                    )
    return keys


def compare_truth_tables(left, right, gold_keys, model_keys):
    gold_ids, model_ids = atom_ids(left), atom_ids(right)
    keys = list(
        dict.fromkeys([*(gold_keys[k] for k in gold_ids), *(model_keys[k] for k in model_ids)])
    )
    for bits in product((False, True), repeat=len(keys)):
        assignment = dict(zip(keys, bits, strict=True))
        gold = {k: assignment[gold_keys[k]] for k in gold_ids}
        model = {k: assignment[model_keys[k]] for k in model_ids}
        assert evaluate(left, gold) is evaluate(right, model), (gold, model)
    return 2 ** len(keys)


def checked_formulas(gold, gold_case, run, aliases):
    model = run.final_slots
    if model is None:
        return {}
    gold_items, model_items = _units(gold)[1], _units(model)[1]
    pairs = _pairs(gold_items, model_items, gold_case.messages)
    gp, ge = {k: k for k in gold.predicates}, {e.id: e.id for e in gold_case.events}
    mp = _reference_aliases(model.predicates, aliases["predicates"])
    me = _reference_aliases([e.id for e in run.events], aliases["events"])
    gold_keys = atom_keys(gold, gold_case, gp, ge)
    model_keys = atom_keys(model, run.case, mp, me)
    gold_trees = {p.id: p.formula for p in gold_case.premises}
    model_trees = {p.id: p.formula for p in run.case.premises}
    checked = {}
    for g, m in pairs.items():
        if semantic_fields(gold_items[g], gp, ge) != semantic_fields(model_items[m], mp, me):
            continue
        left, right = gold_trees.get(g), model_trees.get(m)
        assert (left is None) == (right is None), (g, m)
        if left is not None:
            checked[g] = compare_truth_tables(left, right, gold_keys, model_keys)
        else:
            checked[g] = 0
    return checked


def verify_corrections(slots, case):
    premises = {p.id: p for p in case.premises}
    corrected = {}
    for item in _units(slots)[1].values():
        if item.relation and item.relation.kind == "correct":
            previous = item.relation.item
            corrected[item.id] = previous
            assert premises[item.id].replaces == (previous if previous in premises else None)
    return corrected


def reference(path, run):
    data = json.loads(path.read_text(encoding="utf-8"))
    gold = parse_slots(data["slots"])
    _, events = _events(data)
    case = build_case(gold, run.dialogue.messages, run.dialogue.people, events)
    return gold, case, read_aliases(data, gold)


@pytest.mark.parametrize(("path", "saved"), CASES, ids=[p.stem for p, _ in CASES])
def test_paired_semantics_and_correction_targets(path, saved):
    run = replay_snapshot(saved)
    gold, case, aliases = reference(path, run)
    checked_formulas(gold, case, run, aliases)
    corrections = verify_corrections(gold, case)
    if path.stem == "d05":
        assert corrections["m5.s1"] == "m2.s1"
    if run.final_slots is not None:
        verify_corrections(run.final_slots, run.case)


def test_single_negative_condition_and_ambiguous_fee_never_emit_extra_premises():
    cases = {p.stem: (p, s) for p, s in CASES}
    path, saved = cases["negative_scope"]
    _, case, _ = reference(path, replay_snapshot(saved))
    assert [p.formula for p in case.premises if "m2" in p.evidence] == [
        Operation(
            "imp", (Operation("not", (Atom("attend_prof_survey"),)), Atom("attend_yeongjin_survey"))
        )
    ]
    path, saved = cases["fee"]
    gold, case, _ = reference(path, replay_snapshot(saved))
    item = _units(gold)[1]["m4.s1"]
    assert item.status == "held" and "총액" in item.hold_reason
    assert [(h.message, h.reason) for h in case.held if h.message == "m4"] == [
        ("m4", item.hold_reason)
    ]
    assert all("m4" not in p.evidence and p.id != item.id for p in case.premises)


def test_correction_chosen_from_slots_with_held_previous_item():
    path, saved = next(pair for pair in CASES if pair[0].stem == "d05")
    run = replay_snapshot(saved)
    gold, case, _ = reference(path, run)
    rows = []
    for row in gold.messages:
        items = tuple(
            replace(i, status="held", results=(), hold_reason="뜻 보류") if i.id == "m2.s1" else i
            for i in row.items
        )
        rows.append(replace(row, items=items))
    slots = replace(gold, messages=tuple(rows))
    rebuilt = build_case(slots, case.messages, run.dialogue.people, case.events)
    assert verify_corrections(slots, rebuilt) == {"m5.s1": "m2.s1"}
    assert "m2.s1" not in {p.id for p in rebuilt.premises}
    assert next(p for p in rebuilt.premises if p.id == "m5.s1").replaces is None


def test_truth_table_compares_every_assignment_with_independent_unmatched_atoms():
    left = Operation("imp", (Atom("a"), Atom("b")))
    right = Operation("or", (Operation("not", (Atom("x"),)), Atom("y")))
    gold = {"a": "one", "b": "two"}
    model = {"x": "one", "y": "two"}
    assert compare_truth_tables(left, right, gold, model) == 4
    with pytest.raises(AssertionError):
        compare_truth_tables(left, right, gold, dict(model, y="three"))
    with pytest.raises(AssertionError):
        compare_truth_tables(left, Operation("imp", (Atom("y"), Atom("x"))), gold, model)
