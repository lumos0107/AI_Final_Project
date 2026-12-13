"""원자 이름을 뜻으로 맞춘 뒤 손정답의 잎과 나무를 매 시점에 비교한다."""

import json
import sys
from collections import Counter

import pytest
from test_sentence_structure import empty_read, entry
from test_stage_two_demos import DEMOS, demo_input, evidence

from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader


def match_atoms(db, expected, seq):
    by_meaning = {
        (a["subject"], a["predicate"], a["event"]): key
        for key, a in expected.items()
        if a["first_seq"] <= seq
    }
    rows = db.execute("""
        SELECT a.id,coalesce(p.name,x.name),a.predicate,e.name FROM atoms a
        LEFT JOIN participants p ON p.id=a.subject_id
        LEFT JOIN external_facts x ON x.id=a.subject_id
        LEFT JOIN events e ON e.id=a.event_id ORDER BY a.id""")
    matched = {
        key: by_meaning[(subject, predicate, event)] for key, subject, predicate, event in rows
    }
    assert sorted(matched.values()) == sorted(by_meaning.values())
    return matched


def gold_ids(tree, mapping):
    if tree["op"] == "atom":
        return dict(tree, id=mapping[tree["id"]])
    return dict(tree, args=[gold_ids(a, mapping) for a in tree["args"]])


@pytest.mark.parametrize("name", ["mt", "pottery_fee", "table_instruction"])
def test_demo_formula_after_every_message(db, name):
    gold = json.loads((DEMOS / f"{name}_expected.json").read_text(encoding="utf8"))
    messages, reader = demo_input(name)
    seen = {}
    for seq, message in enumerate(messages, 1):
        result = append_message(db, **message, reader=reader)
        assert result["status"] == "processed" and not result["read"]["processing_notes"]
        mapping = match_atoms(db, gold["atoms"], seq)
        if name == "table_instruction":
            assert list(mapping) == ["dlg_p2_u" + "답변에 표를 넣다".encode().hex() + "_none"]
        expected = Counter(
            (
                p["first_seq"],
                tuple(p["evidence"]),
                json.dumps(p["formula"], sort_keys=True),
                p["hearsay"],
            )
            for p in gold["premises"].values()
            if p["first_seq"] <= seq
        )
        actual = Counter()
        for row in db.execute("SELECT * FROM sentences WHERE formula IS NOT NULL ORDER BY rowid"):
            key = row["id"]
            formula = gold_ids(json.loads(row["formula"]), mapping)
            actual[
                seen.setdefault(key, seq),
                tuple(evidence(db, key)),
                json.dumps(formula, sort_keys=True),
                bool(row["hearsay"]),
            ] += 1
        assert actual == expected, f"{name} m{seq} 명제 목록 불일치"
    reader.finish()


@pytest.mark.parametrize("actual", [["발송"], ["발송", "발송"], ["신청", "발송"]])
def test_demo_comparison_counts_siblings(db, tmp_path, monkeypatch, actual):
    predicates = ("신청", "발송")
    gold = dict(atoms={}, premises={})
    item = entry(1, "신청과 발송")
    read = empty_read([item])
    for i, predicate in enumerate(predicates):
        key = f"a{i}"
        gold["atoms"][key] = dict(subject="유진", predicate=predicate, event=None, first_seq=1)
        gold["premises"][key] = dict(
            first_seq=1, evidence=["m1"], hearsay=False, formula=dict(op="atom", id=key)
        )
        read["new_entities"]["targets"].append(
            dict(
                ref=f"@t{i + 1}",
                subject="p1",
                predicate=predicate,
                event=None,
                evidence=item["evidence"],
            )
        )
    item["results"] = [dict(item["results"][0], predicate=p) for p in actual]
    (tmp_path / "siblings_expected.json").write_text(json.dumps(gold), encoding="utf8")
    module = sys.modules[__name__]
    monkeypatch.setattr(module, "DEMOS", tmp_path)
    monkeypatch.setattr(
        module,
        "demo_input",
        lambda _: ([dict(speaker="유진", text="신청과 발송")], FakeReader([read])),
    )
    if list(predicates) == actual:
        test_demo_formula_after_every_message(db, "siblings")
    else:
        with pytest.raises(AssertionError, match=r"^siblings m1 명제 목록 불일치"):
            test_demo_formula_after_every_message(db, "siblings")
