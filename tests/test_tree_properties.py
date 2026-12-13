from hypothesis import example, given, settings
from hypothesis import strategies as st

from src.formula.tree import (
    Atom,
    Count,
    Operation,
    atom_ids,
    evaluate,
    parse_tree,
    tree_from_json,
    tree_to_data,
    tree_to_json,
)

ATOMS = st.builds(Atom, st.from_regex(r"[a-z][a-z0-9_]{0,11}", fullmatch=True))
MEMBERS = st.lists(ATOMS, unique=True, max_size=8).map(tuple)
COUNTS = st.builds(Count, MEMBERS, st.sampled_from(("ge", "le")), st.integers(min_value=0))
ARITIES = {"not": (1, 1), "and": (2, 4), "or": (2, 4), "imp": (2, 2), "iff": (2, 2)}


@st.composite
def operations(draw, children):
    op = draw(st.sampled_from(tuple(ARITIES)))
    low, high = ARITIES[op]
    return Operation(op, tuple(draw(st.lists(children, min_size=low, max_size=high))))


TREES = st.recursive(ATOMS | COUNTS, operations, max_leaves=12)


@settings(max_examples=100, deadline=None)
@given(tree=TREES)
@example(tree=Atom("a"))
@example(tree=Count((), "ge", 0))
@example(tree=Count((Atom("p1"),), "le", 2))
@example(tree=Operation("and", (Atom("a"), Atom("a"), Count((), "le", 0))))
def test_tree_round_trips(tree):
    assert tree_from_json(tree_to_json(tree)) == tree
    assert parse_tree(tree_to_data(tree)) == tree


@st.composite
def counted_groups(draw):
    members = draw(MEMBERS)
    size = draw(st.integers(0, len(members)))
    present = frozenset(draw(st.permutations(members))[:size])
    threshold = draw(
        st.sampled_from((0, max(0, size - 1), size, size + 1, len(members) + 1))
        | st.integers(min_value=0)
    )
    return members, present, threshold


@settings(max_examples=100, deadline=None)
@given(group=counted_groups())
@example(group=((), frozenset(), 0))
@example(group=((Atom("a"),), frozenset(), 1))
@example(group=((Atom("a"), Atom("b")), frozenset((Atom("a"), Atom("b"))), 2))
@example(group=((Atom("a"), Atom("b")), frozenset((Atom("b"),)), 1))
def test_count_matches_group_size(group):
    members, present, threshold = group
    values = {atom.id: atom in present for atom in members}
    values.setdefault("other", True)
    assert evaluate(Count(members, "ge", threshold), values) is (len(present) >= threshold)
    assert evaluate(Count(members, "le", threshold), values) is (len(present) <= threshold)


@st.composite
def assigned_terms(draw):
    terms = tuple(draw(st.lists(TREES, min_size=2, max_size=4)))
    ids = sorted({key for term in terms for key in atom_ids(term)})
    return terms, draw(st.fixed_dictionaries({key: st.booleans() for key in ids}))


@settings(max_examples=80, deadline=None)
@given(case=assigned_terms())
@example(case=((Atom("a"), Atom("a")), {"a": True}))
@example(case=((Atom("a"), Atom("a")), {"a": False}))
@example(case=((Atom("a"), Atom("b")), {"a": True, "b": False}))
@example(case=((Count((), "ge", 1), Count((), "le", 0)), {}))
def test_de_morgan_laws(case):
    terms, values = case
    negations = tuple(Operation("not", (term,)) for term in terms)
    for op, dual in (("and", "or"), ("or", "and")):
        group = Operation(op, terms)
        negated = evaluate(Operation("not", (group,)), values)
        assert negated is (not evaluate(group, values))
        assert negated is evaluate(Operation(dual, negations), values)
