"""손정답과 문장 구조를 시점별로 대조한다. 판정은 4단계에서 한다."""

import json
from contextlib import closing

import pytest

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import ROOT, FakeReader
from src.dialogue.session import load_session

DEMOS = ROOT.parents[1] / "examples" / "demo"
IDS = {
    "pottery_fee": {"p1": "m1.s1", "p2": "m2.s1", "p3": "m3.s2"},
    "table_instruction": {"p1": "m1.s1", "p2": "m2.s1", "p3": "m3.s1"},
    "mt": {f"m{i}.s1": f"m{i}.s1" for i in range(2, 6)},
}


def demo_input(name):
    _, messages = load_session(DEMOS / f"{name}.json")
    replies = json.loads((ROOT / "fixtures" / f"{name}_reads_v1.json").read_text(encoding="utf-8"))
    return messages, FakeReader(replies)


def evidence(db, key):
    # 부모와 묶음 출처를 따라가고, 앞 문장을 고쳐 쓰게 한 메시지(보류 풀림 등)를 더한다.
    # 채움으로 빌린 메시지로는 근거를 늘리지 않는다.
    return [
        r[0]
        for r in db.execute(
            """
        WITH RECURSIVE sources(id) AS (
            VALUES(?) UNION SELECT parent_id FROM sentences JOIN sources USING(id)
                              WHERE parent_id IS NOT NULL
                      UNION SELECT source_sentence_id FROM merge_sources
                            JOIN sources ON merged_id=id
        )
        SELECT DISTINCT m.id FROM sources JOIN sentences s USING(id)
               JOIN messages m ON m.id=s.message_id
                  OR (s.replaced_id IS NOT NULL AND m.seq=s.created_seq)
               ORDER BY m.seq""",
            (key,),
        )
    ]


@pytest.mark.parametrize("name", IDS)
def test_demo_sentence_structure_at_each_prefix(tmp_path, name):
    gold = json.loads((DEMOS / f"{name}_expected.json").read_text(encoding="utf-8"))
    points = {p["last_seq"]: p for p in gold["checkpoints"]}
    messages, reader = demo_input(name)
    with closing(create_dialogue(tmp_path / "demo", name)) as db:
        for seq, msg in enumerate(messages, 1):
            result = append_message(db, **msg, reader=reader)
            assert result["status"] == "processed" and not result["read"]["processing_notes"]
            assert not result["read"]["holds"]
            rows = {r["id"]: r for r in db.execute("SELECT * FROM sentences")}
            assert all(r["parent_id"] is None for r in rows.values())
            simple = set()
            for label, premise in gold["premises"].items():
                key = IDS[name][label]
                if seq < premise["first_seq"]:
                    assert key not in rows
                    continue
                row = rows[key]
                assert evidence(db, key) == premise["evidence"]
                assert bool(row["hearsay"]) == premise["hearsay"] and row["simple_text"]
                replaced = name == "pottery_fee" and label == "p1" and seq >= 2
                assert row["status"] == ("replaced" if replaced else "proposition")
                if not replaced:
                    simple.add(key)
            assert simple == {key for key, r in rows.items() if r["status"] == "proposition"}
            if seq not in points:
                continue
            for out in points[seq]["excluded"]:
                key = out["message"] + ".s1"
                old = rows[key]
                if out["reason"] == "corrected":
                    assert tuple(
                        db.execute(
                            "SELECT * FROM corrections WHERE earlier_sentence_id=?", (key,)
                        ).fetchone()
                    ) == (out["by"] + ".s1", key)
                else:
                    assert old["status"] == out["reason"]
                if out["reason"] == "held":
                    assert "1인당" in old["hold_reason"]
                if out["reason"] == "replaced":
                    (successor,) = [r for r in rows.values() if r["replaced_id"] == key]
                    assert successor["origin"] == ("merge" if out["by"] == "m2" else "rebuilt")
            if name == "table_instruction":
                assert db.execute("SELECT count(*) FROM corrections").fetchone()[0] == int(seq >= 4)
            if name == "mt":
                assert [
                    tuple(r) for r in db.execute("SELECT * FROM fills ORDER BY sentence_id")
                ] == [(f"m{i}.s1", "m1.s1", "event") for i in range(2, 6)]
        reader.finish()


def test_merge_keeps_replaced_source_for_stage_four(tmp_path):
    messages, reader = demo_input("pottery_fee")
    with closing(create_dialogue(tmp_path / "pottery", "pottery_fee")) as db:
        for message in messages[:2]:
            assert append_message(db, **message, reader=reader)["status"] == "processed"
        merged = db.execute(
            "SELECT id,status,replaced_id FROM sentences WHERE origin='merge'"
        ).fetchone()
        assert tuple(merged) == ("m2.s1", "proposition", "m1.s1")
        assert [
            tuple(row)
            for row in db.execute(
                """
            SELECT source_sentence_id,status FROM merge_sources
            JOIN sentences ON sentences.id=source_sentence_id WHERE merged_id=? ORDER BY position
        """,
                (merged["id"],),
            )
        ] == [("m1.s1", "replaced"), ("m2.part1", "no_proposition")]
        assert evidence(db, merged["id"]) == ["m1", "m2"]


def test_late_failure_rolls_back_merge_and_old_status(tmp_path):
    messages, reader = demo_input("pottery_fee")

    def fail(db, msg):
        assert (
            db.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "replaced"
        )
        assert db.execute("SELECT count(*) FROM merge_sources").fetchone()[0] == 2
        raise ValueError("마무리 직전 중단")

    with closing(create_dialogue(tmp_path / "pottery", "pottery_fee")) as db:
        append_message(db, **messages[0], reader=reader)
        result = append_message(db, **messages[1], reader=reader, hook=fail)
        assert result["failure"] == {"code": "check", "reason": "마무리 직전 중단 (ValueError)"}
        assert [tuple(r) for r in db.execute("SELECT id,status FROM sentences")] == [
            ("m1.s1", "proposition")
        ]
        assert db.execute("SELECT count(*) FROM merge_sources").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM llm_calls").fetchone()[0] == 2
