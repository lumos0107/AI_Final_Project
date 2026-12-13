from contextlib import closing
from copy import deepcopy

import pytest
from dialogue_samples import DEMOS
from test_dialogue_replay import contents

from src.dialogue.db import create_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import FakeReader
from src.dialogue.replay import replay_messages


def test_mentioned_role_conflict_preserves_session(tmp_path):
    messages, replies = DEMOS["table_instruction"]
    replies = deepcopy(replies[:3])
    replies[0]["new_entities"]["people"][0]["role"] = "human"
    with (
        closing(create_dialogue(tmp_path / "source", "d")) as db,
        closing(create_dialogue(tmp_path / "copy", "d")) as copy,
    ):
        reader = FakeReader(replies)
        rows = append_dialogue(db, messages[:3], reader=reader)
        reader.finish()
        assert [r["status"] for r in rows] == ["processed", "failed", "processed"]
        assert "역할" in rows[1]["failure"]["reason"]
        assert [r[0] for r in db.execute("SELECT message_id FROM llm_calls ORDER BY rowid")] == [
            "m1",
            "m2",
            "m3",
        ]
        assert list(replay_messages(db, copy, messages[:3])) == rows
        assert contents(copy) == contents(db)


def test_shared_external_title_does_not_identify_new_name(tmp_path):
    messages, replies = DEMOS["mt"]
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        apply_user_edit(
            db,
            entity_kind="external",
            operation="add",
            payload=dict(name="첫 담당자", aliases=["담당"], predicate="참석", event=None),
        )
        read = deepcopy(replies[0])
        quote = "다음 담당자"
        read["new_entities"]["external"] = [
            dict(
                ref="@x1",
                name=quote,
                aliases=["담당"],
                predicate="참석",
                event=None,
                evidence=[dict(message="m1", quote=quote)],
            )
        ]
        read["items"][0].update(hearsay=True, source="@x1")
        reader = FakeReader([read, read])
        row = append_message(
            db, messages[0]["speaker"], messages[0]["text"] + " " + quote, reader=reader
        )
        reader.finish()
        assert {h["owner"] for h in row["read"]["holds"]} == {
            "new_entities.external[0]",
            "items[0]",
        }
        assert db.execute("SELECT count(*) FROM external_facts").fetchone()[0] == 1


def test_external_fact_cannot_be_a_target_of_itself(tmp_path):
    messages, replies = DEMOS["mt"]
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        ext = apply_user_edit(
            db,
            entity_kind="external",
            operation="add",
            payload=dict(name="안내자", aliases=[], predicate="참석", event=None),
        )
        target = dict(subject=ext, predicate="참석", event=None)
        with pytest.raises(ValueError, match="외부 사실"):
            apply_user_edit(db, entity_kind="target", operation="add", payload=target)
        read = deepcopy(replies[0])
        read["new_entities"]["targets"][0].update(target)
        row = append_message(db, **messages[0], reader=FakeReader([read, read]))
        assert [hold["owner"] for hold in row["read"]["holds"]] == ["new_entities.targets[0]"]
        assert not db.execute("SELECT * FROM targets").fetchall()
        db.execute(
            "INSERT INTO targets(id,subject_id,predicate,event_id,evidence) VALUES (?,?,?,?,?)",
            ("t1", ext, "참석", None, "[]"),
        )
        apply_user_edit(db, entity_kind="target", operation="exclude", entity_id="t1", payload={})
        with pytest.raises(ValueError, match="외부 사실"):
            apply_user_edit(
                db, entity_kind="target", operation="include", entity_id="t1", payload={}
            )
