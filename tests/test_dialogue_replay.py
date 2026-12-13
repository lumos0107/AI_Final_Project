import json
from contextlib import closing

import pytest
from dialogue_samples import calls_through

from src.dialogue.db import TABLES, InputError, create_dialogue, open_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import ROOT, CallFailure, FakeReader
from src.dialogue.replay import ReplayReader, rebuild_dialogue
from src.dialogue.session import load_session


def data():
    case = json.loads((ROOT.parents[1] / "examples/mt.json").read_text(encoding="utf-8"))["case"]
    names = {p["id"]: p["name"] for p in case["people"]}
    return (
        [dict(speaker=names[m["said_by"]], text=m["text"]) for m in case["messages"]],
        json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf-8")),
    )


def contents(db):
    return {
        t: [tuple(row) for row in db.execute(f"SELECT * FROM {t} ORDER BY rowid")] for t in TABLES
    }


@pytest.mark.parametrize("name", ["mt", "pottery_fee", "table_instruction"])
def test_prefix_calls_and_rebuilt_dialogue(tmp_path, name):
    key, msgs = load_session(ROOT.parents[1] / "examples/demo" / f"{name}.json")
    outputs = json.loads((ROOT / "fixtures" / f"{name}_reads_v1.json").read_text(encoding="utf-8"))
    with (
        closing(create_dialogue(tmp_path / "a", key)) as a,
        closing(create_dialogue(tmp_path / "b", key)) as b,
    ):
        rows = append_dialogue(a, msgs, reader=FakeReader(outputs))
        assert all(row["status"] == "processed" for row in rows)
        cut = len(msgs) - 1
        append_dialogue(b, msgs[:cut], reader=FakeReader(outputs[:cut]))
        assert len(calls_through(b, cut)) == cut
        assert calls_through(b, cut) == calls_through(a, cut)
        expected = contents(a)
        assert expected["atoms"] and expected["sentence_atoms"] and len(expected) == 14
        assert a.execute("SELECT count(*) FROM sentences WHERE formula IS NOT NULL").fetchone()[0]
    rebuild_dialogue(tmp_path / "a", tmp_path / "new")
    with closing(open_dialogue(tmp_path / "new")) as rebuilt:
        assert contents(rebuilt) == expected


def test_rebuild_applies_edits_after_their_message(tmp_path):
    msgs, outputs = data()
    with closing(create_dialogue(tmp_path / "a", "mt")) as db:
        apply_user_edit(db, entity_kind="event", operation="add", payload={"name": "다른 날"})
        reader = FakeReader(["{", *outputs])
        append_dialogue(db, msgs[:2], reader=reader)
        apply_user_edit(
            db,
            entity_kind="participant",
            entity_id="p3",
            operation="set_aliases",
            payload={"aliases": ["수빈이"]},
            evidence=[{"message": "m2", "quote": "수빈이"}],
        )
        append_message(db, "수빈이", msgs[2]["text"], reader=reader)
        apply_user_edit(
            db,
            entity_kind="participant",
            entity_id="p1",
            operation="rename",
            payload={"name": "진행자"},
        )
        expected = contents(db)
    rebuild_dialogue(tmp_path / "a", tmp_path / "b")
    with closing(open_dialogue(tmp_path / "b")) as b:
        assert contents(b) == expected


def test_processing_failure_is_computed_again(tmp_path):
    msgs, outputs = data()

    def fail(db, msg):
        raise ValueError("마무리 시험 실패")

    with closing(create_dialogue(tmp_path / "a", "mt")) as db:
        append_message(db, **msgs[0], reader=FakeReader(outputs), hook=fail)
        append_message(db, "다른 화자", "원문", reader=FakeReader([CallFailure("호출 실패")]))
        expected = contents(db)
    rebuild_dialogue(tmp_path / "a", tmp_path / "b", hook=fail)
    with closing(open_dialogue(tmp_path / "b")) as b:
        assert contents(b) == expected

    # 같은 원응답을 훅 없이 다시 처리하면 첫 메시지는 성공한다.
    with (
        closing(create_dialogue(tmp_path / "c", "mt")) as c,
        closing(open_dialogue(tmp_path / "a")) as a,
    ):
        result = append_message(c, **msgs[0], reader=ReplayReader(a))
        assert result["status"] == "processed"


@pytest.mark.parametrize(
    "key,value",
    [
        ("first_seq", 4),
        ("prompt_version", "read-other"),
        ("request_hash", "different"),
        ("attempt", 2),
        ("context_ids", "{}"),
    ],
)
def test_record_mismatch_stops_before_writing(tmp_path, key, value):
    msgs, outputs = data()
    with (
        closing(create_dialogue(tmp_path / "a", "mt")) as a,
        closing(create_dialogue(tmp_path / "b", "mt")) as b,
    ):
        append_message(a, **msgs[0], reader=FakeReader(outputs))
        replay = ReplayReader(a)
        row = dict(next(replay.rows))
        row[key] = value
        replay.rows = iter([row])
        with pytest.raises(InputError):
            append_message(b, **msgs[0], reader=replay)
        assert b.execute("SELECT count(*) FROM messages").fetchone()[0] == 0


def test_extra_and_missing_calls(tmp_path):
    msgs, outputs = data()
    with (
        closing(create_dialogue(tmp_path / "a", "mt")) as a,
        closing(create_dialogue(tmp_path / "b", "mt")) as b,
    ):
        append_message(a, **msgs[0], reader=FakeReader(["{", *outputs]))
        with pytest.raises(InputError, match="남았"):
            ReplayReader(a).finish()
        replay = ReplayReader(a)
        replay.rows = iter([next(replay.rows)])
        with pytest.raises(InputError, match="부족"):
            append_message(b, **msgs[0], reader=replay)
        assert not b.execute("SELECT * FROM messages").fetchall()


def test_rebuild_without_failure_hook_rechecks_raw_response(tmp_path):
    msgs, outputs = data()

    def fail(db, message):
        raise ValueError("작성 중 실패")

    with closing(create_dialogue(tmp_path / "a", "mt")) as db:
        result = append_message(db, **msgs[0], reader=FakeReader(outputs), hook=fail)
        assert result["status"] == "failed"
    with pytest.raises(InputError, match="재생"):
        rebuild_dialogue(tmp_path / "a", tmp_path / "b")
    assert not (tmp_path / "b").exists()


def test_rebuild_repeats_integrity_failure_with_same_hook(tmp_path):
    messages, outputs = data()

    def mismatch(db, msg):
        if msg["seq"] == 2:
            db.execute("INSERT INTO sentence_atoms VALUES ('m1.s1','dlg_p1_attend_e1')")

    with closing(create_dialogue(tmp_path / "source", "mt")) as a:
        rows = append_dialogue(a, messages[:2], reader=FakeReader(outputs[:2]), hook=mismatch)
        assert rows[1]["failure"]["reason"].startswith("검사 8 ")
        expected = contents(a)
        assert not expected["sentence_atoms"] and len(expected["atoms"]) == 1
    rebuild_dialogue(tmp_path / "source", tmp_path / "replay", hook=mismatch)
    with closing(open_dialogue(tmp_path / "replay")) as b:
        assert contents(b) == expected
