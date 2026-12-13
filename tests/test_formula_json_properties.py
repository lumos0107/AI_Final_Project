from copy import deepcopy

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st
from test_stored_tree import RULE
from test_tree_properties import ATOMS, TREES

from src.dialogue.stored_tree import inspect_formula
from src.formula.tree import FormatError, parse_tree, tree_to_data

JSON_VALUES = st.recursive(
    st.none()
    | st.booleans()
    | st.integers()
    | st.floats(allow_nan=False, allow_infinity=False)
    | st.text(),
    lambda values: st.lists(values, max_size=4) | st.dictionaries(st.text(), values, max_size=4),
    max_leaves=16,
)
RULES = st.fixed_dictionaries(
    {
        "from": st.just("targets"),
        "predicate": st.text(alphabet="참석여부신청abc", min_size=1, max_size=12),
        "event": st.none() | st.integers(1, 1000).map("e{}".format),
        "exclude_subject": st.none() | st.integers(1, 1000).map("p{}".format),
    }
)
STORED_COUNTS = st.builds(
    dict, op=st.just("count"), rule=RULES, cmp=st.sampled_from(("ge", "le")), k=st.integers(0)
)
STORED_TREES = st.recursive(
    ATOMS.map(tree_to_data) | STORED_COUNTS,
    lambda children: st.builds(
        dict, op=st.sampled_from(("and", "or")), args=st.lists(children, min_size=2, max_size=4)
    ),
    max_leaves=10,
)


def nodes(root):
    yield root
    for child in root.get("args", ()):
        yield from nodes(child)


@st.composite
def formula_documents(draw):
    form = draw(st.sampled_from(("json", "expanded", "stored")))
    if form == "json":
        return draw(JSON_VALUES), None
    value = draw(TREES.map(tree_to_data) if form == "expanded" else STORED_TREES)
    if draw(st.booleans()):
        value = deepcopy(value)
        node = draw(st.sampled_from(list(nodes(value))))
        if "rule" in node and draw(st.booleans()):
            node = node["rule"]
        node[draw(st.sampled_from(tuple(node)))] = draw(JSON_VALUES)
        return value, None
    return value, form if any(node["op"] == "count" for node in nodes(value)) else "both"


def check_expanded(value):
    assert tree_to_data(parse_tree(value)) == value


def check_stored(value):
    atoms, rules = inspect_formula(value)
    assert atoms == {node["id"] for node in nodes(value) if node["op"] == "atom"}
    assert rules == [node["rule"] for node in nodes(value) if node["op"] == "count"]


@pytest.mark.parametrize(
    "form,check",
    [("expanded", check_expanded), ("stored", check_stored)],
    ids=("expanded", "stored"),
)
@settings(max_examples=120, deadline=None)
@given(case=formula_documents())
@example(case=([], "invalid"))
@example(case=({}, "invalid"))
@example(case=({"op": "atom", "id": "a_0"}, "both"))
@example(case=({"op": "not", "args": [{"op": []}]}, "invalid"))
@example(case=({"op": "count", "args": [], "cmp": "ge", "k": 0}, "expanded"))
@example(
    case=({"op": "count", "args": [{"op": "atom", "id": "a"}] * 2, "cmp": "le", "k": 1}, "invalid")
)
@example(case=({"op": "count", "rule": RULE, "cmp": "ge", "k": True}, "invalid"))
@example(case=({"op": "count", "rule": {**RULE, "event": []}, "cmp": "le", "k": 1}, "invalid"))
@example(
    case=({"op": "and", "args": [{"op": "count", "rule": RULE, "cmp": "le", "k": 1}] * 2}, "stored")
)
def test_formula_json_contract(form, check, case):
    value, accepted_by = case
    try:
        check(value)
    except FormatError as error:
        assert accepted_by not in ("both", form)
        assert error.path == "formula" or error.path.startswith("formula.")
    else:
        assert accepted_by in (None, "both", form)
