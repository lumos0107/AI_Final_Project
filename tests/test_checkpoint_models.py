import json
from collections import defaultdict
from itertools import product

import pytest
from dialogue_samples import append_prefix
from test_stage_three_demos import gold_ids, match_atoms
from test_stage_two_demos import DEMOS

from src.formula.tree import evaluate, parse_tree


def active_trees(db, mapping, mode):
    excluded = {r[0] for r in db.execute("SELECT earlier_sentence_id FROM corrections")}
    excluded.update(
        r[0] for r in db.execute("SELECT replaced_id FROM sentences WHERE replaced_id IS NOT NULL")
    )
    sources = defaultdict(set)
    for merged, source in db.execute("SELECT merged_id,source_sentence_id FROM merge_sources"):
        sources[merged].add(source)
    trees = []
    for row in db.execute("SELECT * FROM sentences ORDER BY rowid"):
        key = row["id"]
        deps = sources[key] - {row["replaced_id"]}
        if row["parent_id"]:
            deps.add(row["parent_id"])
        if (
            key in excluded
            or row["status"] == "replaced"
            or deps & excluded
            or (mode == "off" and row["hearsay"])
        ):
            excluded.add(key)
        elif row["status"] == "proposition":
            trees.append(parse_tree(gold_ids(json.loads(row["formula"]), mapping)))
    return trees


@pytest.mark.parametrize(
    ("name", "seq", "mode"),
    [
        (name, seq, mode)
        for name, points in (
            ("mt", [5]),
            ("pottery_fee", range(1, 5)),
            ("table_instruction", range(1, 6)),
        )
        for seq in points
        for mode in ("on", "off")
    ],
)
def test_checkpoint_models_match_all_judgments(db, name, seq, mode):
    gold = json.loads((DEMOS / f"{name}_expected.json").read_text(encoding="utf-8"))
    append_prefix(db, name, seq)
    mapping = match_atoms(db, gold["atoms"], seq)
    trees = active_trees(db, mapping, mode)
    keys = sorted(mapping.values())
    models = []
    for bits in product((False, True), repeat=len(keys)):
        values = dict(zip(keys, bits, strict=True))
        if all(evaluate(tree, values) for tree in trees):
            models.append(values)
    expected = next(c[mode] for c in gold["checkpoints"] if c["last_seq"] == seq)
    assert expected["status"] == ("normal" if models else "conflict")
    for atom, judgment in expected.get("judgments", {}).items():
        seen = {m[atom] for m in models}
        assert seen == ({False, True} if judgment["value"] is None else {judgment["value"]})
        if judgment["value"] is None:
            for field, value in (("when_true", True), ("when_false", False)):
                witness = gold["assignments"][judgment[field]]
                assert witness[atom] is value
                assert {k: witness[k] for k in keys} in models
