import json
from itertools import product

import pytest

from src.extract.direct_output import validate_direct_output
from src.extract.direct_prompt import direct_examples, make_direct_prompt
from src.extract.fill import validate_output
from src.extract.prompt import make_prompt, prompt_examples
from src.formula.tree import Count, atom_ids, evaluate


@pytest.mark.parametrize("index", [0, 1], ids=["낭독회", "탁본"])
def test_examples_match_before_and_after_conversion(index):
    d, slots = prompt_examples()[index]
    other, direct = direct_examples()[index]
    assert make_prompt(d)[-1] == make_direct_prompt(other)[-1]
    for left, right in zip(slots["messages"], direct["messages"], strict=True):
        assert left["message"] == right["message"] and left["empty"] == right["empty"]
        for a, b in zip(left["items"], right["items"], strict=True):
            for key in (
                "id",
                "status",
                "evidence",
                "said_by",
                "hearsay",
                "source",
                "relation",
                "hold_reason",
            ):
                assert a[key] == b[key]
            assert bool(a["conditions"]) == b["has_condition"]
            assert [
                {k: v for k, v in r.items() if k not in ("negated", "negation")}
                for r in a["results"]
            ] == b["targets"]
    gold = validate_output(json.dumps(slots), d)[2]
    output, _, case = validate_direct_output(json.dumps(direct), d)
    predicate = next(p for p in slots["predicates"] if p["id"] == slots["target"]["predicate"])
    assert direct["target"] == dict(slots["target"], noun=predicate["noun"])
    for a, b in zip(gold.people, case.people, strict=True):
        assert a.id == b.id and a.target == b.target
        if a.target:
            assert output.atom_keys[b.target_atom_id] == (
                "fact",
                predicate["id"],
                a.id,
                slots["target"]["event"],
            )
            assert a.target_atom_id == f"{predicate['id']}_{a.id}_{slots['target']['event']}"
    assert gold.held == case.held
    checked = 0
    for a, b in zip(gold.premises, case.premises, strict=True):
        assert (a.id, a.replaces) == (b.id, b.replaces)
        aliases = {}
        for key in atom_ids(b.formula):
            meaning = output.atom_keys[key]
            if meaning[0] == "fact":
                _, predicate, person, event = meaning
                aliases[key] = f"{predicate}_{person}_{event}"
            else:
                _, amount, basis, cmp, threshold, event = meaning
                aliases[key] = f"{amount}_{basis}_{cmp}_{threshold}_{event}"
        keys = sorted(set(atom_ids(a.formula)) | set(aliases.values()))
        for values in product((True, False), repeat=len(keys)):
            assignment = dict(zip(keys, values, strict=True))
            assert evaluate(a.formula, assignment) == evaluate(
                b.formula, {k: assignment[v] for k, v in aliases.items()}
            )
            checked += 1
    if index == 0:
        assert [n.id for n in case.premises[1].formula.args] == ["isol", "roun"]
        assert case.premises[-1].replaces == "m2.s1"
        assert checked == 10
    else:
        first = case.premises[0]
        count = first.formula.args[0]
        assert isinstance(count, Count) and [n.id for n in count.args] == [
            "daon",
            "byeolha",
            "boni",
        ]
        assert first.hearsay and first.source == "unknown"
        last = output.messages[-1].items[0]
        assert last.status == "held" and last.hearsay and last.source == "unknown"
        assert checked == 20


def test_primary_input_is_identical_in_both_prompts(mt_dialogue):
    messages = make_direct_prompt(mt_dialogue)
    assert messages[-1] == make_prompt(mt_dialogue)[-1]
    assert [m["role"] for m in messages] == [
        "system",
        "user",
        "assistant",
        "user",
        "assistant",
        "user",
    ]
    assert json.loads(messages[-1]["content"]).keys() == {"people", "messages"}


def test_last_user_message_matches_handwritten_literal_with_aliases():
    from src.extract.dialogue import read_dialogue

    d = read_dialogue(
        "봄: 갈게",
        {"people": [dict(id="spring", name="새봄", aliases=["봄"], target=True, external=False)]},
    )
    expected = {
        "role": "user",
        "content": (
            '{"people": [{"id": "spring", "name": "새봄", "aliases": ["봄"], "speaker": true, '
            '"target": true, "external": false}], "messages": ['
            '{"id": "m1", "said_by": "spring", "text": "갈게"}]}'
        ),
    }
    assert make_prompt(d)[-1] == make_direct_prompt(d)[-1] == expected


def test_direct_prompt_includes_shared_judgment_rules(mt_dialogue):
    from src.extract.direct_schema import CONDITION_DESCRIPTION, make_direct_schema

    system = make_direct_prompt(mt_dialogue)[0]["content"]
    for part in (
        "분석할 자료",
        "무엇을 묻는지",
        "명시되면 그 사람, 모르면 unknown",
        "question, greeting, other",
        "merged_into",
        "사람·사건·표시 이름",
        CONDITION_DESCRIPTION,
    ):
        assert part in system
    item = make_direct_schema(mt_dialogue)["$defs"]["Item"]
    assert item["properties"]["has_condition"]["description"] == CONDITION_DESCRIPTION


def _fee_outputs(text):
    from src.extract.prompt import _example_dialogue

    d = _example_dialogue([("byeolha", "별하"), ("daon", "다온")], text)
    _, slots = prompt_examples()[1]
    _, direct = direct_examples()[1]
    direct["atoms"] = [a for a in direct["atoms"] if a.get("subject") in ("byeolha", "daon")]
    return d, slots, direct


def test_mixed_even_if_and_if_is_one_meaning_hold_in_both_methods(scripted_client):
    from src.extract.direct_prompt import _example_item
    from src.extract.direct_retry import run_direct
    from src.extract.prompt import _example_row
    from src.extract.retry import run_slot_filling

    d, slots, direct = _fee_outputs("별하: 비가 와도 다온이 가면 갈게")
    msg = d.messages[0]
    reason = "어도와 면의 범위가 갈립니다"
    slots["messages"] = [_example_row(msg, [], hold_reason=reason)]
    direct["messages"] = [_example_item(msg, None, [], reason=reason)]
    for run in (
        run_slot_filling(d, scripted_client(slots)),
        run_direct(d, scripted_client(direct)),
    ):
        assert run.status == "ok" and not run.case.premises
        assert run.counts["meaning_held_count"] == 1 and run.counts["retry_count"] == 0


def test_even_if_fee_leaves_no_threshold_for_amount_value(scripted_client):
    from src.extract.direct_prompt import _example_item
    from src.extract.direct_retry import run_direct
    from src.extract.prompt import _example_row, _fact
    from src.extract.retry import run_slot_filling

    d, slots, direct = _fee_outputs(
        "별하: 1인당 회비가 2만 원 이하여도 갈게\n다온: 1인당 회비는 1만 8천 원이야"
    )
    slots["amount_names"] = [{"id": "fee", "name": "회비"}]
    m1, m2 = d.messages
    amount = dict(amount="fee", basis="per_person", event="rubbing")
    fact = _fact("byeolha", "join", "rubbing")
    slots["messages"] = [
        _example_row(
            m1,
            [fact],
            conditions=[dict(kind="amount_condition", cmp="le", threshold_won=20000, **amount)],
            direction="even_if",
        ),
        _example_row(m2, [dict(kind="amount_value", value_won=18000, **amount)]),
    ]
    direct["messages"] = [
        _example_item(
            m1,
            {"op": "atom", "id": "byeolha"},
            [{k: v for k, v in fact.items() if k not in ("negation", "negated")}],
            condition=True,
        ),
        _example_item(m2, None, [dict(kind="amount", **amount)]),
    ]
    direct["messages"][1]["items"][0]["status"] = "amount_without_threshold"
    for run in (
        run_slot_filling(d, scripted_client(slots)),
        run_direct(d, scripted_client(direct)),
    ):
        assert run.status == "ok" and run.counts["retry_count"] == 0 and not run.case.held
        (premise,) = run.case.premises
        assert premise.id == "m1.s1" and premise.formula.id == next(
            p.target_atom_id for p in run.case.people if p.id == "byeolha"
        )
