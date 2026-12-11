import json
from copy import deepcopy
from dataclasses import asdict, replace
from itertools import product

import pytest

from src.demo import _events, read_analysis
from src.extract.compare import _pairs, _units
from src.extract.dialogue import read_dialogue
from src.extract.judgment_compare import judgment_references, predicate_atom_keys, read_aliases
from src.extract.judgment_report import EXAMPLES, case_paths
from src.extract.retry import run_slot_filling
from src.extract.slots import AmountCondition, AmountValue, CountCondition, parse_slots
from src.extract.snapshot import replay_snapshot, save_snapshot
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


def applicable_thresholds(slots, value, events, target_count):
    thresholds = set()
    for item in _units(slots)[1].values():
        if item.status != "proposition" or item.condition_kind == "even_if":
            continue
        if item.join == "all" and any(
            impossible_count(c, target_count)
            for c in item.conditions
            if isinstance(c, CountCondition)
        ):
            continue
        for c in item.conditions:
            if isinstance(c, AmountCondition) and (c.amount, c.basis, events[c.event]) == (
                value.amount,
                value.basis,
                events[value.event],
            ):
                bound = {"gt": "le", "lt": "ge"}.get(c.cmp, c.cmp)
                thresholds.add((bound, c.threshold_won))
    return thresholds


def impossible_count(condition, target_count):
    lower, upper = 0, target_count - int(not condition.include_subject)
    return {
        "gt": upper <= condition.k,
        "ge": upper < condition.k,
        "lt": lower >= condition.k,
        "le": lower > condition.k,
    }[condition.cmp]


def selected_items(gold, gold_case, run, aliases):
    model = run.final_slots
    gold_items, model_items = _units(gold)[1], _units(model)[1]
    pairs = _pairs(gold_items, model_items, gold_case.messages)
    gp, ge = {k: k for k in gold.predicates}, {e.id: e.id for e in gold_case.events}
    refs = judgment_references(gold, gold_case.events, model, run.events, aliases)
    mp, me, automatic = refs.predicates, refs.events, refs.automatic
    gold_trees = {p.id: p.formula for p in gold_case.premises}
    model_trees = {p.id: p.formula for p in run.case.premises}
    selected, held, threshold_diffs = {}, set(), {}
    for g, m in pairs.items():
        left, right = gold_items[g], model_items[m]
        if semantic_fields(left, gp, ge) != semantic_fields(right, mp, me):
            continue
        if any(isinstance(f, CountCondition) for f in left.conditions):
            if (gold.target.predicate, gold.target.event) != (
                mp[model.target.predicate],
                me[model.target.event],
            ):
                continue
        if left.status == "held":
            assert g not in gold_trees and m not in model_trees
            held.add((g, m))
            continue
        if left.results and isinstance(left.results[0], AmountValue):
            gt = applicable_thresholds(
                gold, left.results[0], ge, sum(p.target for p in gold_case.people)
            )
            mt = applicable_thresholds(
                model, right.results[0], me, sum(p.target for p in run.case.people)
            )
            assert (g in gold_trees) == bool(gt) and (m in model_trees) == bool(mt)
            if gt != mt:
                threshold_diffs[g, m] = (gt, mt)
                continue
            if not gt:
                continue
        assert g in gold_trees and m in model_trees
        facts = (*right.conditions, *right.results)
        predicates = {f.predicate for f in facts if hasattr(f, "predicate")}
        events = {f.event for f in facts if hasattr(f, "event")}
        if any(isinstance(f, CountCondition) for f in facts):
            predicates.add(model.target.predicate)
            events.add(model.target.event)
        used = tuple(
            a["kind"]
            for a in automatic
            if a["source"] in (events if a["kind"] == "사건" else predicates)
        )
        selected[g, m] = used
    return selected, held, threshold_diffs, atom_keys(model, run.case, mp, me)


def positive(a):
    return a


def negative(a):
    return not a


def implies(a, b):
    return not a or b


# 사건과 사람은 원문에 붙인 손 ID다. 인자 순서는 손식의 변수 순서다.
HAND = {
    "mt": (
        "mt1",
        {
            "m2.s1": ("subin jihyun", implies, 4, ("사건",)),
            "m5.s1": ("prof", negative, 2, ("사건",)),
        },
    ),
    "count": (
        "stars",
        {
            "m2.s1": ("sori", positive, 2, ("사건",)),
            "m3.s1": ("san", positive, 2, ("사건",)),
            "m4.s1": ("hae", positive, 2, ("사건",)),
            "m5.s1": (
                "sori san hae hosu",
                lambda s, n, h, r: not (s and n and h) or r,
                16,
                ("사건",),
            ),
        },
    ),
    "d01": (
        "hike1",
        {
            "m3.s1": ("doyun seoyeon", implies, 4, ("사건", "서술")),
            "m4.s1": ("doyun jiwoo", implies, 4, ("사건", "서술")),
        },
    ),
    "d02": ("dinner1", {"m2.s1": ("seojun", positive, 2, ("사건",))}),
    "d04": (
        "study1",
        {
            "m3.s1": ("minjae", positive, 2, ("사건", "서술")),
            "m4.s1": ("harin", negative, 2, ("사건", "서술")),
        },
    ),
    "d05": (
        "movie1",
        {
            "m5.s1": ("gunwoo", positive, 2, ("사건", "서술")),
            "m6.s1": ("gunwoo siwoo", implies, 4, ("사건", "서술")),
        },
    ),
    "d06": ("meet1", {"m4.s1": ("nayeon", positive, 2, ("사건",))}),
    "d08": (
        "mt2",
        {
            "m2.s1": ("yeonwoo dohyun", implies, 4, ("사건",)),
            "m3.s1": ("dohyun yeonwoo", implies, 4, ("사건",)),
            "m4.s1": ("sea yeonwoo", implies, 4, ("사건",)),
        },
    ),
    "d09": (
        "party2",
        {
            "m3.s1": ("dongha", positive, 2, ("사건",)),
            "m4.s1": ("hayoon", positive, 2, ("사건",)),
            "m5.s1": ("dongha sieun", implies, 4, ("사건",)),
        },
    ),
    "direct_conflict": (
        "choir",
        {"m2.s1": ("boram", positive, 2, ("사건",)), "m3.s1": ("boram", negative, 2, ("사건",))},
    ),
    "hearsay_conflict": ("walk", {"m2.s1": ("garam", positive, 2, ())}),
    "negative_scope": (
        "survey",
        {
            "m2.s1": ("prof yeongjin", lambda p, y: p or y, 4, ("사건",)),
            "m3.s1": ("prof dasom", lambda p, d: not p or not d, 4, ("사건",)),
        },
    ),
    "fee": ("pottery", {}),
    "shipping": ("order_17", {}),
    "two_directions": ("tour", {}),
}


def check_hand_formula(tree, atom_map, event, reference):
    people, rule, expected_count, _ = reference
    variables = [("attend", person, event) for person in people.split()]
    atoms = {k: atom_map[k] for k in atom_ids(tree)}
    keys = list(dict.fromkeys([*variables, *atoms.values()]))
    count = 0
    for bits in product((False, True), repeat=len(keys)):
        assignment = dict(zip(keys, bits, strict=True))
        expect = rule(*(assignment[key] for key in variables))
        assert evaluate(tree, {k: assignment[v] for k, v in atoms.items()}) is expect, assignment
        count += 1
    assert count == expected_count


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
    selected, held, diffs, model_atoms = selected_items(gold, case, run, aliases)
    event, hand = HAND[path.stem]
    assert selected == {(k, k): row[3] for k, row in hand.items()}
    assert held == ({("m2.s1", "m2.s1")} if path.stem == "d06" else set())
    assert diffs == {}
    model_trees = {p.id: p.formula for p in run.case.premises}
    gold_trees = {p.id: p.formula for p in case.premises}
    gold_atoms = atom_keys(
        gold, case, {k: k for k in gold.predicates}, {e.id: e.id for e in case.events}
    )
    for ref, row in hand.items():
        check_hand_formula(model_trees[ref], model_atoms, event, row)
        check_hand_formula(gold_trees[ref], gold_atoms, event, row)

    corrections = verify_corrections(gold, case)
    if path.stem == "d05":
        assert corrections["m5.s1"] == "m2.s1"
        premises = {p.id: p for p in case.premises}
        assert "m2.s1" in premises and "m5.s1" in premises
        assert premises["m5.s1"].replaces == "m2.s1"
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
    reference = ("one two", implies, 4, ())
    keys = {"x": ("attend", "one", "event"), "y": ("attend", "two", "event")}
    right = Operation("or", (Operation("not", (Atom("x"),)), Atom("y")))
    check_hand_formula(right, keys, "event", reference)
    with pytest.raises(AssertionError):
        check_hand_formula(right, dict(keys, y=("attend", "three", "event")), "event", reference)
    with pytest.raises(AssertionError):
        check_hand_formula(Operation("imp", (Atom("y"), Atom("x"))), keys, "event", reference)


def test_saved_truth_inventory_is_nonempty():
    rows = [row for _, items in HAND.values() for row in items.values()]
    assert (len(rows), sum(row[2] for row in rows), sum(bool(row[3]) for row in rows)) == (
        25,
        84,
        24,
    )


@pytest.mark.parametrize(
    ("bound", "expected_diffs", "emitted"),
    [
        (20000, {}, True),
        (19000, {("m3.s1", "m3.s1"): ({("le", 20000)}, {("le", 19000)})}, True),
        (None, {("m3.s1", "m3.s1"): ({("le", 20000)}, set())}, False),
    ],
)
def test_amount_value_selection_depends_on_other_messages(
    case_response, scripted_client, bound, expected_diffs, emitted
):
    data, dialogue, output = case_response("fee")
    condition = output["messages"][1]["items"][0]
    if bound is None:
        condition.update(
            status="held",
            hold_reason="문턱 모름",
            conditions=[],
            results=[],
            condition_kind=None,
            join=None,
        )
    else:
        condition["conditions"][0]["threshold_won"] = bound
    run = run_slot_filling(dialogue, scripted_client(output))
    assert run.status == "ok"
    gold = parse_slots(data["slots"])
    case = build_case(gold, dialogue.messages, dialogue.people, _events(data)[1])
    selected, _, diffs, _ = selected_items(gold, case, run, data["id_aliases"])
    assert diffs == expected_diffs
    assert (("m3.s1", "m3.s1") in selected) == (bound == 20000)
    assert "m3.s1" in {p.id for p in case.premises}
    assert ("m3.s1" in {p.id for p in run.case.premises}) == emitted


@pytest.mark.parametrize("isolated", [False, True])
def test_unknown_amount_basis_in_model_response_stays_held(
    case_response, scripted_client, isolated
):
    data, dialogue, output = case_response("fee")
    item = output["messages"][3]["items"][0]
    item.update(
        status="proposition",
        condition_kind="if",
        join="all",
        hold_reason=None,
        conditions=[
            dict(
                kind="amount_condition",
                amount="fee",
                event="pottery",
                basis="unknown",
                cmp="le",
                threshold_won=6000,
            )
        ],
        results=[
            dict(
                kind="fact",
                subject="miso",
                predicate="attend",
                event="pottery",
                negated=False,
                negation=None,
            )
        ],
    )
    ref = "m4"
    if isolated:
        ref = "m2"
        lines = data["chat_text"].splitlines()
        dialogue = read_dialogue("\n".join([lines[0], lines[-1]]), {"people": data["people"]})
        output["messages"] = [output["messages"][0], output["messages"][3]]
        output["messages"][1]["message"] = ref
        item["id"] = f"{ref}.s1"
        item["evidence"][0]["message"] = ref
    run = run_slot_filling(dialogue, scripted_client(output, output))
    assert run.status == ("all_validation_held" if isolated else "ok")
    assert run.validation_held_ids == (f"{ref}.s1",) and run.counts["retry_count"] == 1
    assert any(h.message == ref and "금액 기준" in h.reason for h in run.case.held)
    assert all(ref not in p.evidence for p in run.case.premises)
    if isolated:
        assert run.case.premises == ()


@pytest.mark.parametrize("extra", [False, True])
def test_model_reverse_implication_changes_active_score(
    case_response, scripted_client, tmp_path, extra
):
    data, dialogue, output = case_response("negative_scope")
    if extra:
        items = output["messages"][1]["items"]
        reverse = deepcopy(items[0])
        reverse.update(id="m2.s2", conditions=reverse["results"], results=reverse["conditions"])
        items.append(reverse)
    run = run_slot_filling(dialogue, scripted_client(output))
    assert run.status == "ok" and not run.validation_held_ids
    case = tmp_path / "case.json"
    case.write_text(json.dumps(data), encoding="utf-8")
    saved = tmp_path / "saved.json"
    save_snapshot(
        saved,
        case_id=data["case_id"],
        chat_text=data["chat_text"],
        people_data={"people": data["people"]},
        result=run,
    )
    result = read_analysis(case, snapshot_path=saved)
    for mode in ("on", "off"):
        assert result["scores"][mode]["active"] == [int(not extra), 1]
        assert ("m2.s2" in result[mode]["active_premise_ids"]) == extra
    assert result["comparison"]["status"] == ("mismatch" if extra else "match")
