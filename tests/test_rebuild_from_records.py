import sqlite3
from contextlib import closing
from shutil import copyfile

import pytest
from dialogue_samples import DEMOS, append_prefix
from test_dialogue_replay import contents
from test_sentence_structure import empty_read, entry

from src.dialogue.db import TABLES, create_dialogue, open_dialogue, transaction
from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_dialogue
from src.dialogue.readers import CallFailure, FakeReader
from src.dialogue.replay import rebuild_dialogue

RECORD_TABLES = {"dialogue_info", "messages", "llm_calls", "user_edits"}


def check_rebuild(original, *, hook=None):
    """원문, LLM 기록, 사용자 고침만 남긴 사본에서 복원하고 그 결과로 다시 복원한다."""
    with closing(open_dialogue(original, readonly=True)) as db:
        expected = contents(db)

    records = original.with_name("records")
    copyfile(original, records)
    with closing(open_dialogue(records)) as db:
        # messages.speaker_id를 유지하고 참여자까지 비우려고 사본 연결에서만 제약을 푼다.
        db.setconfig(sqlite3.SQLITE_DBCONFIG_ENABLE_TRIGGER, False)
        db.setconfig(sqlite3.SQLITE_DBCONFIG_ENABLE_FKEY, False)
        with transaction(db, write=True):
            for table in TABLES:
                if table not in RECORD_TABLES:
                    db.execute(f"DELETE FROM {table}")

    with closing(open_dialogue(records, readonly=True)) as db:
        assert contents(db) == {
            table: expected[table] if table in RECORD_TABLES else [] for table in TABLES
        }

    source = records
    for destination in (original.with_name("rebuilt"), original.with_name("again")):
        rebuild_dialogue(source, destination, hook=hook)
        with closing(open_dialogue(destination, readonly=True)) as db:
            assert contents(db) == expected
        source = destination


@pytest.mark.parametrize("name", DEMOS)
def test_rebuild_demo_from_original_text_llm_calls_and_user_edits(tmp_path, name):
    original = tmp_path / "original"
    messages, _ = DEMOS[name]
    with closing(create_dialogue(original, name)) as db:
        append_prefix(db, name, len(messages))
    check_rebuild(original)


def test_rebuild_mixed_from_original_text_llm_calls_and_user_edits(tmp_path):
    def mismatch(db, msg):
        if msg["seq"] == 4:
            db.execute("INSERT INTO sentence_atoms VALUES ('m1.s1','dlg_p1_attend_e1')")

    original = tmp_path / "original"
    messages, replies = DEMOS["mt"]
    text = "나도\x00신청할게"
    last = empty_read([entry(5, text)])
    reader = FakeReader([replies[0], "{", replies[1], CallFailure("응답 없음"), replies[3], last])
    with closing(create_dialogue(original, "mixed")) as db:
        rows = append_dialogue(db, messages[:2], reader=reader, hook=mismatch)
        apply_user_edit(
            db,
            entity_kind="participant",
            entity_id="p1",
            operation="rename",
            payload={"name": "진행자"},
        )
        rest = [*messages[2:4], dict(speaker="진행자", text=text)]
        rows.extend(append_dialogue(db, rest, reader=reader, hook=mismatch))
        reader.finish()
        assert [req.attempt for req in reader.requests] == [1, 1, 2, 1, 1, 1]
        assert [row["status"] for row in rows] == [
            "processed",
            "processed",
            "failed",
            "failed",
            "processed",
        ]
        assert rows[2]["failure"] == {"code": "call", "reason": "응답 없음"}
        assert rows[3]["failure"]["code"] == "check"
        assert rows[3]["failure"]["reason"].startswith("검사 8 ")
        stored = db.execute("SELECT speaker_id, text FROM messages WHERE seq=5").fetchone()
        assert tuple(stored) == ("p1", text)
    check_rebuild(original, hook=mismatch)
