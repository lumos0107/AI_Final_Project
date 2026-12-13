from copy import deepcopy

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st
from test_propositions import FORMS, LIMIT
from test_read_rendering import NAMES, WORDS, claim_items

from src.dialogue.atoms import atom_id
from src.dialogue.propositions import MissingLimit, compile_item
from src.dialogue.readers import SCHEMA
from src.dialogue.stored_tree import inspect_formula
from src.dialogue.validation import shape
from src.formula.tree import english_id


@pytest.mark.parametrize(
    ("cmp", "truths"),
    [
        ("ge", (False, True, True)),
        ("gt", (False, False, True)),
        ("le", (True, True, False)),
        ("lt", (True, False, False)),
    ],
)
@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_amount_comparison_at_each_boundary(cmp, truths, delta):
    item = deepcopy(FORMS[15])
    threshold = 20000
    item["results"][0]["value_won"] = threshold + delta
    bound = dict(LIMIT, cmp=cmp, threshold_won=threshold)
    tree, definitions = compile_item(
        item, {("e1", "회비", "per_person"): {(cmp, threshold): bound}}, NAMES
    )
    (key,) = definitions
    atom = dict(op="atom", id=key)
    assert tree == (atom if truths[delta + 1] else dict(op="not", args=[atom]))


@settings(max_examples=35, deadline=None)
@given(k=st.integers(min_value=0))
@example(k=0)
@example(k=1)
@example(k=2)
def test_all_count_comparisons_for_each_threshold(k):
    item = deepcopy(FORMS[13])
    for cmp in ("gt", "ge", "lt", "le"):
        item["conditions"][0].update(cmp=cmp, k=k)
        tree, _ = compile_item(item, {}, NAMES)
        condition = tree["args"][0]
        if cmp == "lt" and k == 0:
            assert condition["op"] == "not"
            (condition,) = condition["args"]
            comparison, threshold = "ge", 0
        else:
            comparison, threshold = {
                "ge": ("ge", k),
                "le": ("le", k),
                "gt": ("ge", k + 1),
                "lt": ("le", k - 1),
            }[cmp]
        assert (condition["op"], condition["cmp"], condition["k"]) == (
            "count",
            comparison,
            threshold,
        )


@settings(max_examples=100, deadline=None)
@given(item=claim_items(), available=st.booleans())
def test_complete_read_compiles_with_matching_amount_limits(item, available):
    shape(item, SCHEMA["$defs"]["item"], "item")
    if any(f["kind"] == "count" for f in item["conditions"]):
        item = dict(item, count_scope=("신청", "e1"))
    values = [f for f in item["results"] if f["kind"] == "amount_value"]
    limits = {}
    for fact in values:
        event, amount, basis = fact["event"], fact["amount"], fact["basis"]
        limit = dict(
            kind="amount_limit",
            event=event,
            amount=amount,
            basis=basis,
            cmp="le",
            threshold_won=20000,
        )
        limits[event, amount, basis] = {("le", 20000): limit}
    if values and not available:
        with pytest.raises(MissingLimit):
            compile_item(item, {}, NAMES)
        return
    formula, definitions = compile_item(item, limits, NAMES)
    atoms, _ = inspect_formula(formula)
    assert atoms and atoms == set(definitions)
    assert all(atom_id(*fields[:3]) == key for key, fields in definitions.items())


INDICES = st.integers(min_value=1)
SUBJECTS = st.none() | INDICES.map("p{}".format) | INDICES.map("x{}".format)
EVENT_IDS = st.none() | INDICES.map("e{}".format)
PREDICATES = WORDS | st.sampled_from(["참석", "신청", "발송", "attend", "a_b"])
MEANINGS = st.tuples(SUBJECTS, PREDICATES, EVENT_IDS)


@settings(max_examples=125, deadline=None)
@given(first=MEANINGS, second=MEANINGS)
@example(first=("p1", "참석", None), second=("p1", "attend", None))
@example(first=(None, "신청", "e1"), second=("x1", "신청", "e1"))
@example(first=("p1", "발송", None), second=("p1", "발송", "e1"))
def test_atom_id_distinguishes_valid_meanings(first, second):
    keys = [atom_id(*first)]
    for pos in range(3):
        other = (*first[:pos], second[pos], *first[pos + 1 :])
        key = atom_id(*other)
        assert (keys[0] == key) == (first == other)
        keys.append(key)
    assert (keys[0] == atom_id(*second)) == (first == second)
    assert all(key.isascii() and english_id(key, "id") == key for key in keys)
