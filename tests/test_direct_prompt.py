import json
from itertools import product

import pytest

from src.extract.direct_output import validate_direct_output
from src.extract.direct_prompt import direct_examples, make_direct_prompt
from src.extract.fill import validate_output
from src.extract.prompt import _user_message, prompt_examples
from src.formula.tree import Count, atom_ids, evaluate


@pytest.mark.parametrize("index", [0, 1], ids=["낭독회", "탁본"])
def test_examples_match_before_and_after_conversion(index):
    d, slots = prompt_examples()[index]
    other, direct = direct_examples()[index]
    assert _user_message(d) == _user_message(other)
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
    assert messages[-1] == _user_message(mt_dialogue)
    assert [m["role"] for m in messages] == [
        "system",
        "user",
        "assistant",
        "user",
        "assistant",
        "user",
    ]
    assert json.loads(messages[-1]["content"]).keys() == {"people", "messages"}
