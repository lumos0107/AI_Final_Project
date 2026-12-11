import sqlite3
from contextlib import closing

import pytest

from src.dialogue.db import InputError, create_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.entities import effective_catalog
from src.dialogue.pipeline import append_message
from src.dialogue.readers import CallFailure, FakeReader


def test_edit_keeps_original_and_checks_evidence(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:

        def edit(**kw):
            return apply_user_edit(db, entity_kind="participant", **kw)

        p = edit(operation="add", payload={"name": "수빈", "aliases": [], "role": "human"})
        append_message(db, "수빈", "나 갈게", reader=FakeReader([CallFailure("실패")]))
        ev = [{"message": "m1", "quote": "갈게"}]
        edit(operation="rename", entity_id=p, payload={"name": "수빈이"}, evidence=ev)
        edit(operation="set_aliases", entity_id=p, payload={"aliases": ["수빈"]})
        assert effective_catalog(db)["people"][p]["name"] == "수빈이"
        assert db.execute("SELECT name FROM participants").fetchone()[0] == "수빈"
        assert [r[0] for r in db.execute("SELECT after_seq FROM user_edits ORDER BY edit_seq")] == [
            0,
            1,
            1,
        ]
        with pytest.raises(InputError, match="인용"):
            edit(
                operation="rename",
                entity_id=p,
                payload={"name": "봄"},
                evidence=[{"message": "m1", "quote": "취소"}],
            )
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("DELETE FROM user_edits")
        assert db.execute("SELECT count(*) FROM user_edits").fetchone()[0] == 3


def test_edit_target_and_external(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        ext = apply_user_edit(
            db,
            entity_kind="external",
            operation="add",
            payload=dict(name="교수", aliases=[], predicate="참석", event=None),
        )
        target = apply_user_edit(
            db,
            entity_kind="target",
            operation="add",
            payload=dict(subject=ext, predicate="발표", event=None),
        )

        def change(kind, key, op):
            apply_user_edit(db, entity_kind=kind, entity_id=key, operation=op, payload={})

        with pytest.raises(InputError):
            change("external", ext, "exclude")
        change("target", target, "exclude")
        change("external", ext, "exclude")
        with pytest.raises(InputError):
            change("target", target, "include")
        change("external", ext, "include")
        change("target", target, "include")
        assert not effective_catalog(db)["targets"][target]["excluded"]


def test_edit_during_call_invalidates_context(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:

        class EditReader:
            model = "test"
            options = {}

            def read(self, req):
                assert not db.in_transaction
                apply_user_edit(
                    db, entity_kind="event", operation="add", payload={"name": "봄 모임"}
                )
                raise CallFailure("응답 없음")

        with pytest.raises(InputError, match="고침이 바뀌"):
            append_message(db, "봄", "안녕", reader=EditReader())
        assert db.execute("SELECT count(*) FROM messages").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM llm_calls").fetchone()[0] == 0
