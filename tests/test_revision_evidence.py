from contextlib import closing
from copy import deepcopy

import pytest
from dialogue_samples import DEMOS
from test_sentence_structure import change, empty_read, entry, put

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader
from src.dialogue.relations import preserves_held_slots


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as connection:
        yield connection


@pytest.mark.parametrize("changed", [None, "predicate", "negation"])
def test_release_fills_only_unknown_subject(db, changed):
    old, text = "걔가 신청했어", "걔는 안내자야"
    held = entry(1, old)
    held.update(kind="held", reason="주체 미정")
    held["results"][0]["subject"] = None
    put(db, "화자", old, empty_read([held]))
    replacement = entry(2, text)
    replacement["results"][0]["subject"] = "@p1"
    if changed:
        replacement["results"][0][changed] = "발송" if changed == "predicate" else "안"
    raw = empty_read(revisions=[change("release_hold", old, text, replacement)])
    raw["new_entities"]["people"] = [
        dict(
            ref="@p1",
            name="안내자",
            role="human",
            aliases=[],
            evidence=[dict(message="m2", quote="안내자")],
        )
    ]
    read = put(db, "화자", text, raw)
    assert bool(read["processing_notes"]) == (changed is not None)
    assert db.execute("SELECT count(*) FROM sentences WHERE replaced_id='m1.s1'").fetchone()[
        0
    ] == int(changed is None)


def test_invalid_read_hold_does_not_undo_sibling(db):
    bad = entry(1, "첫 발언")
    del bad["condition_kind"]
    raw = empty_read([bad])
    row = append_message(db, "화자", "첫 발언", reader=FakeReader([raw, raw]))
    assert row["read"]["holds"]
    revised = entry(2, "대상 변경")
    read = put(
        db,
        "화자",
        "대상 변경. 새 발언",
        empty_read([entry(2, "새 발언")], [change("retarget", "첫 발언", "대상 변경", revised)]),
    )
    assert len(read["processing_notes"]) == 1
    assert db.execute("SELECT 1 FROM sentences WHERE simple_text IS NOT NULL").fetchone()
    assert not db.execute("SELECT 1 FROM sentences WHERE replaced_id IS NOT NULL").fetchone()


def test_release_cannot_borrow_its_own_original(db):
    messages, raw = DEMOS["pottery_fee"]
    for msg, reply in zip(messages[:3], raw[:3], strict=True):
        assert append_message(db, **msg, reader=FakeReader([reply]))["status"] == "processed"
    reply = deepcopy(raw[3])
    rev = reply["revisions"][0]
    rev["replacement"]["fills"] = [
        {"field": "event", "from": dict(rev["prior"], sentence_id="m3.s1")}
    ]
    row = append_message(db, **messages[3], reader=FakeReader([reply]))
    assert row["status"] == "processed" and row["read"]["processing_notes"]
    assert not db.execute("SELECT 1 FROM sentences WHERE replaced_id='m3.s1'").fetchone()


def test_amount_with_unknown_basis_keeps_its_original_event():
    before = entry(1, "참가비는 2만 원")
    value = dict(kind="amount_value", event=None, amount="참가비", basis="unknown", value_won=20000)
    before.update(results=[value], kind="held", reason="단위 미정")
    fixed = dict(value, basis="per_person")
    assert preserves_held_slots(before, dict(before, results=[fixed]))
    assert not preserves_held_slots(before, dict(before, results=[dict(fixed, event="e1")]))
