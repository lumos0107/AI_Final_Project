import json
import sqlite3
from contextlib import closing
from copy import deepcopy

import pytest

from src.dialogue.db import InputError, create_dialogue, open_dialogue
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import ROOT, CallFailure, FakeReader


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "test")) as conn:
        yield conn


def mt_reads():
    return json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf-8"))


def mt_messages():
    case = json.loads((ROOT.parents[1] / "examples/mt.json").read_text(encoding="utf-8"))["case"]
    names = {p["id"]: p["name"] for p in case["people"]}
    return [dict(speaker=names[m["said_by"]], text=m["text"]) for m in case["messages"]]


@pytest.mark.parametrize("failure", [AssertionError(), KeyError("prior"), ValueError("내부 검사")])
@pytest.mark.parametrize("where", ["check", "validation"])
def test_internal_failure_keeps_exception_type(db, monkeypatch, failure, where):
    def fail(*args):
        raise failure

    if where == "validation":
        monkeypatch.setattr("src.dialogue.validation.Inspector.inspect", fail)
    reader = FakeReader(mt_reads()[:1])
    row = append_message(
        db, **mt_messages()[0], reader=reader, hook=fail if where == "check" else None
    )
    reason = row["failure"]["reason"]
    assert row["failure"]["code"] == where and type(failure).__name__ in reason
    assert db.execute("SELECT failure_reason FROM messages").fetchone()[0] == reason
    assert len(reader.requests) == 1


def test_every_message_gets_its_prefix_and_vocabulary(db):
    reader = FakeReader(mt_reads())
    rows = append_dialogue(db, mt_messages(), reader=reader)
    assert all(row["status"] == "processed" and not row["read"]["holds"] for row in rows)
    assert [len(req.context["history"]) for req in reader.requests] == list(range(5))
    assert [req.context["known_predicates"] for req in reader.requests] == [
        [],
        *(["참석"] for _ in range(4)),
    ]
    assert [row["read"]["new_predicates"] for row in rows] == [["참석"], [], [], [], []]
    assert [r[0] for r in db.execute("SELECT new_predicates FROM llm_calls ORDER BY last_seq")] == [
        '["참석"]',
        "[]",
        "[]",
        "[]",
        "[]",
    ]
    assert db.execute("SELECT count(*) FROM participants").fetchone()[0] == 5
    assert db.execute("SELECT count(*) FROM sentences").fetchone()[0] == 5
    assert db.execute("SELECT count(*) FROM fills").fetchone()[0] == 4
    assert db.execute("SELECT count(*) FROM atoms").fetchone()[0] == 5
    assert db.execute("SELECT count(*) FROM sentence_atoms").fetchone()[0] == 8
    for table in ("merge_sources", "corrections"):
        assert db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0


def test_retry_outside_write_lock_and_no_stale_commit(db, tmp_path):
    class Concurrent(FakeReader):
        def read(self, req):
            assert not db.in_transaction
            if req.attempt == 2:
                with closing(open_dialogue(tmp_path / "d")) as other:
                    append_message(other, **mt_messages()[0], reader=FakeReader(mt_reads()))
            return super().read(req)

    with pytest.raises(InputError, match="바뀌었습니다"):
        append_message(db, **mt_messages()[0], reader=Concurrent(["{", *mt_reads()]))
    assert db.execute("SELECT count(*) FROM messages").fetchone()[0] == 1
    assert db.execute("SELECT count(*) FROM llm_calls").fetchone()[0] == 1


@pytest.mark.parametrize("second", ["valid", "mixed", "invalid"])
def test_retry_keeps_raw_and_holds_only_bad_item(db, second):
    good = mt_reads()[0]
    bad = deepcopy(good["items"][0])
    bad["speaker"] = "p404"
    if second == "mixed":
        good["items"].append(bad)
    raw = " [" if second == "invalid" else json.dumps(good)
    reader = FakeReader(["{", raw])
    row = append_message(db, **mt_messages()[0], reader=reader)
    assert row["status"] == "processed"
    assert len(row["read"]["items"]) == (0 if second == "invalid" else 1)
    assert [r["owner"] for r in row["read"]["holds"]] == {
        "valid": [],
        "mixed": ["items[1]"],
        "invalid": ["message"],
    }[second]
    logs = db.execute("SELECT * FROM llm_calls ORDER BY attempt").fetchall()
    assert [r["raw_text"] for r in logs] == ["{", raw]
    assert logs[0]["errors"] == logs[1]["retry_errors"] and logs[0]["errors"] != "[]"
    assert logs[1]["final_held"] == (second != "valid")


def test_failure_rolls_back_effects_but_keeps_call_and_continues(db):
    def fail(conn, msg):
        if msg["seq"] == 1:
            assert conn.execute("SELECT count(*) FROM targets").fetchone()[0] == 1
            raise RuntimeError("시험 실패")

    reader = FakeReader([mt_reads()[0], CallFailure("응답 없음"), mt_reads()[0]])
    msg = mt_messages()[0]
    row = append_message(db, **msg, reader=reader, hook=fail)
    assert row["status"] == "failed" and row["failure"]["reason"] == "시험 실패 (RuntimeError)"
    for table in ("participants", "targets", "events"):
        assert db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0
    row = append_message(db, "다른 화자", "다음", reader=reader)
    assert row["failure"]["code"] == "call"
    good = mt_reads()[0]
    for field in (
        good["items"][0],
        good["new_entities"]["events"][0],
        good["new_entities"]["targets"][0],
    ):
        field["evidence"][0]["message"] = "m3"
    row = append_message(db, **msg, reader=FakeReader([good]))
    assert row["status"] == "processed" and not row["read"]["holds"]
    assert db.execute("SELECT last_seq FROM dialogue_info").fetchone()[0] == 3
    assert [r[0] for r in db.execute("SELECT attempt FROM llm_calls")] == [1, 1, 1]


def test_new_fact_predicate_propagates_without_a_target(db):
    first, second = mt_reads()[:2]
    second["items"][0]["results"][0]["predicate"] = "회비 납부"
    reader = FakeReader([first, second, CallFailure("중단")])
    rows = append_dialogue(db, mt_messages()[:3], reader=reader)
    assert rows[1]["read"]["new_predicates"] == ["회비 납부"]
    assert reader.requests[2].context["known_predicates"] == ["참석", "회비 납부"]


@pytest.mark.parametrize(
    "method",
    [
        "make_sentences",
        "make_propositions",
        "apply_corrections",
        "reprocess_sentences",
        "check_message",
    ],
)
def test_failure_in_each_processing_step(db, monkeypatch, method):
    def fail(*args):
        raise ValueError("중간 실패")

    monkeypatch.setattr("src.dialogue.pipeline." + method, fail)
    result = append_message(db, **mt_messages()[0], reader=FakeReader(mt_reads()))
    assert result["status"] == "failed"
    assert db.execute("SELECT count(*) FROM participants").fetchone()[0] == 0
    assert db.execute("SELECT count(*) FROM llm_calls").fetchone()[0] == 1
    assert tuple(db.execute("SELECT status,speaker_id FROM messages").fetchone()) == (
        "failed",
        None,
    )


def test_first_attempt_entities_are_not_committed(db):
    first, second = mt_reads()[0], mt_reads()[0]
    first["items"][0]["extra"] = True
    second["new_entities"]["events"] = []
    reader = FakeReader([first, second])
    row = append_message(db, **mt_messages()[0], reader=reader)
    assert [h["owner"] for h in row["read"]["holds"]] == ["new_entities.targets[0]"]
    assert db.execute("SELECT count(*) FROM events").fetchone()[0] == 0
    assert reader.requests[0].context == reader.requests[1].context
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE llm_calls SET raw_text='{}'")


def test_reserved_steps_run_in_order(db, monkeypatch):
    from src.dialogue import pipeline

    steps = []

    def observe(name):
        original = getattr(pipeline, name)

        def record(*args):
            steps.append(name)
            return original(*args)

        return record

    expected = [
        "make_sentences",
        "make_propositions",
        "apply_corrections",
        "reprocess_sentences",
        "check_message",
    ]
    for step in expected:
        monkeypatch.setattr(pipeline, step, observe(step))
    append_message(db, **mt_messages()[0], reader=FakeReader(mt_reads()))
    assert steps == expected
