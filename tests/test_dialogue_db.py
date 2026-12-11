import sqlite3
from contextlib import closing

import pytest

from src.dialogue.db import TABLES, InputError, create_dialogue, open_dialogue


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
