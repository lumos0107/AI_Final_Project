import sqlite3
from contextlib import closing

import pytest
from test_dialogue_pipeline import mt_messages, mt_reads

from src.dialogue.db import RULE_VERSION, InputError, create_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader
from src.dialogue.replay import replay_messages


@pytest.mark.parametrize("problem", ["id", "version", "messages", "edits"])
def test_replay_checks_destination_before_edits(tmp_path, problem):
    with (
        closing(create_dialogue(tmp_path / "a", "one")) as a,
        closing(create_dialogue(tmp_path / "b", "two" if problem == "id" else "one")) as b,
    ):
        apply_user_edit(a, entity_kind="event", operation="add", payload={"name": "새 사건"})
        if problem == "version":
            b.execute("DROP TRIGGER protect_dialogue_info")
            b.execute("UPDATE dialogue_info SET rule_version='old'")
        if problem == "messages":
            append_message(b, **mt_messages()[0], reader=FakeReader(mt_reads()))
        if problem == "edits":
            apply_user_edit(
                b,
                entity_kind="participant",
                operation="add",
                payload=dict(name="민수", aliases=[], role="human"),
            )
        with pytest.raises(InputError) as error:
            list(replay_messages(a, b, []))
        if problem == "id":
            assert "재생 대화 ID가 다릅니다" in str(error.value)
        if problem == "version":
            message = str(error.value)
            assert "규칙" in message and "대상 old" in message and f"원본 {RULE_VERSION}" in message
        assert not b.execute("SELECT 1 FROM events WHERE name='새 사건'").fetchone()


@pytest.mark.parametrize("table", ["messages", "llm_calls"])
def test_original_rows_reject_replacement_on_another_connection(tmp_path, table):
    path = tmp_path / "original"
    with closing(create_dialogue(path, "sample")) as db:
        append_message(db, **mt_messages()[0], reader=FakeReader(mt_reads()))
    with closing(sqlite3.connect(path)) as other:
        other.execute("PRAGMA recursive_triggers=OFF")
        with pytest.raises(sqlite3.IntegrityError):
            other.execute(f"INSERT OR REPLACE INTO {table} SELECT * FROM {table}")


def test_connect_failure_removes_new_file(tmp_path, monkeypatch):
    def fail(*args):
        raise sqlite3.OperationalError("시험 중단")

    monkeypatch.setattr("src.dialogue.db.connect", fail)
    path = tmp_path / "new"
    with pytest.raises(sqlite3.OperationalError):
        create_dialogue(path, "sample")
    assert not path.exists()


def test_replay_checks_final_hold_count(tmp_path):
    with (
        closing(create_dialogue(tmp_path / "a", "one")) as a,
        closing(create_dialogue(tmp_path / "b", "one")) as b,
    ):
        append_message(a, **mt_messages()[0], reader=FakeReader(["{", "{"]))
        a.execute("DROP TRIGGER protect_llm_calls")
        a.execute(
            """UPDATE llm_calls SET final_read=
                json_insert(final_read,'$.holds[#]',json_extract(final_read,'$.holds[0]'))
                WHERE attempt=2"""
        )
        with pytest.raises(InputError, match="재생"):
            list(replay_messages(a, b, mt_messages()[:1]))
