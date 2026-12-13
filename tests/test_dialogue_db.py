import sqlite3
from contextlib import closing
from itertools import product

import pytest

from src.dialogue import db as dialogue_db
from src.dialogue.db import TABLES, InputError, create_dialogue, open_dialogue


@pytest.mark.parametrize(
    ("constant", "stored", "label"),
    [
        ("SCHEMA_VERSION", dialogue_db.SCHEMA_VERSION - 1, "스키마"),
        ("RULE_VERSION", "old-rule", "규칙"),
        ("PROMPT_VERSION", "old-prompt", "지시문"),
    ],
)
def test_open_reports_file_and_code_versions(tmp_path, monkeypatch, constant, stored, label):
    path = tmp_path / "dialogue"
    expected = getattr(dialogue_db, constant)
    with monkeypatch.context() as patch:
        patch.setattr(dialogue_db, constant, stored)
        create_dialogue(path, "d").close()
    with pytest.raises(InputError) as error, closing(open_dialogue(path, readonly=True)):
        pass
    message = str(error.value)
    assert label in message and f"파일 {stored}" in message and f"코드 {expected}" in message


def test_create_and_reopen(tmp_path):
    path = tmp_path / "대화.sqlite"
    with closing(create_dialogue(path, "d")) as db:
        assert {
            r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")
        } == set(TABLES)
        assert db.execute("SELECT last_seq FROM dialogue_info").fetchone()[0] == 0
    with closing(open_dialogue(path, "d")) as db:
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    with pytest.raises(InputError), closing(open_dialogue(path, "other")):
        pass
    with pytest.raises(FileExistsError):
        create_dialogue(path, "d")


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE participants SET name='새 이름'",
        "DELETE FROM participants",
        "INSERT OR REPLACE INTO participants VALUES ('p1','가람','[]','human','[]')",
    ],
)
def test_content_is_immutable(tmp_path, sql):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        db.execute("INSERT INTO participants VALUES ('p1','봄','[]','human','[]')")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(sql)
        assert db.execute("SELECT name FROM participants").fetchone()[0] == "봄"


def test_atom_uniqueness_with_missing_event_and_subject(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        db.execute("INSERT INTO atoms VALUES ('a','확인',NULL,'확인',NULL)")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO atoms VALUES ('b','다른 이름',NULL,'확인',NULL)")


def test_sentence_content_can_only_be_filled_once(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        db.execute("INSERT INTO participants VALUES ('p1','봄','[]','human','[]')")
        db.execute("""INSERT INTO messages VALUES
                      ('m1',1,'봄','human','나 갈게','p1','processed',NULL,NULL)""")
        db.execute("""INSERT INTO sentences(id,origin,message_id,speaker_id,
                                           spans,hearsay,status,created_seq)
                      VALUES ('s1','message','m1','p1','[]',0,'new',1)""")
        db.execute("UPDATE sentences SET status='simple',simple_text='봄이 간다'")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE sentences SET simple_text='봄이 못 간다'")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE messages SET text='바꾼 말'")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE messages SET status='pending',speaker_id=NULL")


TRANSITIONS = {
    "new": {"split", "simple", "no_proposition", "held"},
    "simple": {"proposition", "held", "replaced"},
    "held": {"replaced"},
    "proposition": {"replaced"},
    "split": set(),
    "no_proposition": set(),
    "replaced": set(),
}


@pytest.mark.parametrize(("before", "after"), list(product(TRANSITIONS, repeat=2)))
def test_sentence_status_pairs(tmp_path, before, after):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        db.execute("INSERT INTO participants VALUES ('p1','화자','[]','human','[]')")
        db.execute(
            "INSERT INTO messages VALUES ('m1',1,'화자','human','발언','p1','processed',NULL,NULL)"
        )
        insert = """INSERT INTO sentences(id,origin,replaced_id,speaker_id,
                                          spans,hearsay,status,created_seq)
                    VALUES (?,?,?,'p1','[]',0,'new',1)"""
        db.execute(insert, ("original", "message", None))
        db.execute(insert, ("replacement", "rebuilt", "original"))

        def set_status(state):
            db.execute(
                """UPDATE sentences SET status=?,
                       simple_text=CASE WHEN ?='simple' THEN '문장' ELSE simple_text END,
                       hold_reason=CASE WHEN ?='held' THEN '근거 대기' ELSE hold_reason END,
                       formula=CASE WHEN ?='proposition' THEN '{"op":"atom","id":"a"}'
                                    ELSE formula END
                       WHERE id='original'""",
                (state,) * 4,
            )

        if before == "proposition":
            set_status("simple")
        elif before == "replaced":
            set_status("held")
        set_status(before)
        if after == before or after in TRANSITIONS[before]:
            set_status(after)
        else:
            with pytest.raises(sqlite3.IntegrityError):
                set_status(after)
        actual = db.execute("SELECT status FROM sentences WHERE id='original'").fetchone()[0]
        assert actual == (after if after in TRANSITIONS[before] else before)
