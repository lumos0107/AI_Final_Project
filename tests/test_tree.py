import json
from itertools import product

import pytest

from src.formula.tree import (
    FormatError,
    atom_ids,
    evaluate,
    parse_tree,
    tree_from_json,
    tree_to_data,
    tree_to_json,
)

A = {"op": "atom", "id": "a"}
B = {"op": "atom", "id": "b"}


def node(op, *args):
    return {"op": op, "args": list(args)}


def count(cmp, k, *args):
    return {**node("count", *args), "cmp": cmp, "k": k}


@pytest.mark.parametrize(
    ("data", "truth_table"),
    [
        (A, [False, False, True, True]),
        (node("not", A), [True, True, False, False]),
        (node("and", A, B, A), [False, False, False, True]),
        (node("or", A, B, A), [False, True, True, True]),
        (node("imp", A, B), [True, True, False, True]),
        (node("iff", A, B), [True, False, False, True]),
        (count("ge", 1, A, B), [False, True, True, True]),
        (count("le", 1, A, B), [True, True, True, False]),
        (count("ge", 0), [True] * 4),
        (count("le", 0), [True] * 4),
        (count("ge", 3, A, B), [False] * 4),
    ],
)
def test_json_round_trip_and_truth_table(data, truth_table):
    tree = tree_from_json(json.dumps(data))
    assert tree_to_data(tree) == data
    assert tree_from_json(tree_to_json(tree)) == tree
    reordered = dict(reversed(data.items()))
    assert tree_to_json(parse_tree(reordered)) == tree_to_json(tree)
    assert [evaluate(tree, {"a": a, "b": b}) for a, b in product((False, True), repeat=2)] == (
        truth_table
    )


@pytest.mark.parametrize(
    ("data", "path"),
    [
        (None, "formula"),
        ({}, "formula.op"),
        ({"op": []}, "formula.op"),
        ({"op": "atom"}, "formula.id"),
        ({"op": "atom", "id": "수빈"}, "formula.id"),
        ({**A, "args": []}, "formula.args"),
        ({"op": "not", "args": {}}, "formula.args"),
        (node("not"), "formula.args"),
        (node("imp", A), "formula.args"),
        (node("iff", A, A, A), "formula.args"),
        (node("and", A), "formula.args"),
        (node("or"), "formula.args"),
        (node("imp", A, node("xor", A, B)), "formula.args[1].op"),
        (count("gt", 0, B), "formula.cmp"),
        (count("le", -1), "formula.k"),
        (count("ge", True), "formula.k"),
        (count("le", 1.5), "formula.k"),
        (count("le", 1, node("not", A)), "formula.args[0]"),
        (count("le", 1, A, A), "formula.args[1].id"),
    ],
)
def test_bad_node_reports_path(data, path):
    with pytest.raises(FormatError) as error:
        parse_tree(data)
    assert error.value.path == path
    assert str(error.value).startswith(f"{path}:")


def test_atom_ids_are_sorted_and_unique():
    tree = parse_tree(node("imp", count("ge", 1, B, A), node("not", B)))
    assert atom_ids(tree) == ["a", "b"]


def test_malformed_json_reports_location():
    with pytest.raises(FormatError, match=r"formula: JSON 1행"):
        tree_from_json("{")


def test_evaluate_requires_boolean_values_for_all_atoms():
    tree = parse_tree(node("and", A, B))
    with pytest.raises(KeyError, match="b"):
        evaluate(tree, {"a": False})
    with pytest.raises(ValueError, match="b"):
        evaluate(tree, {"a": False, "b": 1})
