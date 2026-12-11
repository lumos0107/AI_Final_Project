"""원자 이름을 뜻으로 맞춘 뒤 손정답의 잎과 나무를 매 시점에 비교한다."""

import json

import pytest
from test_stage_two_demos import DEMOS, demo_input, evidence

from src.dialogue.pipeline import append_message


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
        expected = {
            (p["first_seq"], tuple(p["evidence"])): p
            for p in gold["premises"].values()
            if p["first_seq"] <= seq
        }
        matched = []
        for row in db.execute("SELECT * FROM sentences WHERE formula IS NOT NULL ORDER BY rowid"):
            key = row["id"]
            identity = (seen.setdefault(key, seq), tuple(evidence(db, key)))
            premise = expected[identity]
            assert gold_ids(json.loads(row["formula"]), mapping) == premise["formula"], (
                name,
                seq,
                key,
            )
            assert bool(row["hearsay"]) == premise["hearsay"]
            matched.append(identity)
        assert sorted(matched) == sorted(expected)
    reader.finish()
