import json
from contextlib import closing
from copy import deepcopy

import pytest
from dialogue_samples import DEMOS
from test_sentence_structure import anchor, change, conditional, empty_read, entry, put

from src.dialogue.db import create_dialogue, open_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader
from src.dialogue.relations import preserves_held_slots
from src.dialogue.replay import rebuild_dialogue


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


def test_unlocated_hold_records_the_original_message_span(db):
    text = "신청해. 아직 정해지지 않았어."
    read = empty_read([entry(1, "신청해"), entry(1, "없는 인용")])
    row = append_message(db, "화자", text, reader=FakeReader([read, read]))
    assert row["status"] == "processed"
    assert [h["owner"] for h in row["read"]["holds"]] == ["items[1]"]
    held = db.execute("SELECT spans FROM sentences WHERE status='held'").fetchone()
    assert json.loads(held[0]) == [dict(message="m1", start=0, end=len(text), quote=text)]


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


def test_rebuilt_sentence_can_borrow_from_intervening_message(db, tmp_path):
    old = "걔가 가면 나도"
    item = conditional(1, old)
    item["conditions"][0].update(subject=None, predicate="참석")
    put(db, "화자", old, empty_read([dict(item, kind="held", reason="주체 미정")]))
    put(db, "안내자", "내가 가", empty_read([entry(2, "내가 가", speaker="p2", predicate="참석")]))
    fixed = deepcopy(item)
    fixed["conditions"][0]["subject"] = "p2"
    fixed["fills"] = [{"field": "subject", "from": anchor(2, "내가 가")}]
    proposal = change("release_hold", old, "맞아", fixed, seq=3)
    read = put(
        db, "안내자", "맞아. 접수해", empty_read([entry(3, "접수해", speaker="p2")], [proposal])
    )
    assert not read["processing_notes"]
    source = db.execute("PRAGMA database_list").fetchone()["file"]
    rebuild_dialogue(source, tmp_path / "copy")
    with closing(open_dialogue(tmp_path / "copy")) as replayed:
        for connection in (db, replayed):
            assert connection.execute(
                "SELECT message_id,created_seq FROM sentences WHERE replaced_id='m1.s1'"
            ).fetchone()[:] == ("m1", 3)
            assert connection.execute("SELECT * FROM fills").fetchone()[:] == (
                "m1.s2",
                "m2.s1",
                "subject",
            )
            assert connection.execute(
                "SELECT 1 FROM sentences WHERE id LIKE 'm3.%' AND status='proposition'"
            ).fetchone()


@pytest.mark.parametrize("repeat_fill", [False, True])
def test_retarget_keeps_other_subject_source(db, repeat_fill):
    put(db, "안내자", "내가 등록", empty_read([entry(1, "내가 등록", predicate="등록")]))
    put(db, "접수자", "내가 신청", empty_read([entry(2, "내가 신청", speaker="p2")]))
    old = "그 사람이 등록하면 저 사람이 신청"
    item = conditional(3, old)
    item["conditions"][0].update(subject="p1", predicate="등록")
    item["results"][0].update(subject="p2", predicate="신청")
    item["fills"] = [
        {"field": "subject", "from": anchor(1, "내가 등록")},
        {"field": "subject", "from": anchor(2, "내가 신청")},
    ]
    put(db, "안내자", old, empty_read([item]))
    new = deepcopy(item)
    new["conditions"][0]["subject"] = "p3"
    new["fills"] = new["fills"][1:] if repeat_fill else []
    clarification = "등록하는 건 나야"
    proposal = change("retarget", old, clarification, new, seq=4, prior_seq=3)
    read = put(db, "담당자", clarification, empty_read(revisions=[proposal]))
    assert not read["processing_notes"]
    assert [
        tuple(r)
        for r in db.execute("SELECT field,from_sentence_id FROM fills WHERE sentence_id='m3.s2'")
    ] == [("subject", "m2.s1")]


@pytest.mark.parametrize("field", ["subject", "content"])
@pytest.mark.parametrize("ambiguous", [False, True])
def test_retarget_identifies_the_borrowed_fact(db, field, ambiguous):
    put(db, "안내자", "내가 신청", empty_read([entry(1, "내가 신청")]))
    old = "그 사람이 신청하면 접수"
    item = conditional(2, old)
    item["results"][0].update(
        subject="p1" if ambiguous else "p2", predicate="신청" if ambiguous else "접수"
    )
    item["fills"] = [{"field": field, "from": anchor(1, "내가 신청")}]
    item.update(speaker="p2", source="p2")
    put(db, "접수자", old, empty_read([item]))
    new = deepcopy(item)
    new["conditions"][0]["subject"] = "p2"
    if field == "content":
        new["conditions"][0]["predicate"] = "재신청"
    new["fills"] = []
    proposal = change("retarget", old, "내가 했어", new, seq=3, prior_seq=2)
    read = put(db, "접수자", "내가 했어", empty_read(revisions=[proposal]))
    assert bool(read["processing_notes"]) == ambiguous
    assert (
        bool(db.execute("SELECT 1 FROM sentences WHERE replaced_id='m2.s1'").fetchone())
        != ambiguous
    )


@pytest.mark.parametrize(
    ("kind", "other_change"),
    [
        (k, change)
        for k in ("amount_value", "amount_limit")
        for change in (None, "amount", "basis", "number")
    ]
    + [("amount_limit", "cmp")],
)
def test_retarget_changes_only_the_borrowed_amount_event(db, kind, other_change):
    initial = conditional(1, "도예 신청")
    limit = dict(
        kind="amount_limit",
        amount="참가비",
        basis="per_person",
        event="@e1",
        cmp="le",
        threshold_won=20000,
    )
    initial["conditions"] = [limit]
    initial["results"][0]["event"] = "@e1"
    first = empty_read([initial])
    first["new_entities"]["events"] = [dict(ref="@e1", name="도예", evidence=initial["evidence"])]
    put(db, "화자", "도예 신청", first)
    old = "참가비는 2만 원" if kind == "amount_value" else "참가비 2만 원 이하면 신청"
    item = entry(2, old)
    item["fills"] = [{"field": "event", "from": anchor(1, "도예")}]
    if kind == "amount_value":
        group, number = "results", "value_won"
        item[group] = [
            dict(kind=kind, amount="참가비", event="e1", basis="per_person", value_won=20000)
        ]
    else:
        group, number = "conditions", "threshold_won"
        item.update(conditions=[dict(limit, event="e1")], condition_join="all", condition_kind="if")
    put(db, "화자", old, empty_read([item]))
    new = deepcopy(item)
    new["fills"] = []
    fact = new[group][0]
    fact["event"] = "@e1"
    if other_change == "number":
        fact[number] += 1
    elif other_change == "cmp":
        fact["cmp"] = "gt"
    elif other_change:
        fact[other_change] = "총회비" if other_change == "amount" else "total"
    clarification = "목공이야"
    raw = empty_read(revisions=[change("retarget", old, clarification, new, seq=3, prior_seq=2)])
    raw["new_entities"]["events"] = [
        dict(ref="@e1", name="목공", evidence=[dict(message="m3", quote="목공")])
    ]
    read = put(db, "화자", clarification, raw)
    assert bool(read["processing_notes"]) == (other_change is not None)
    row = db.execute("SELECT read_item FROM sentences WHERE replaced_id='m2.s1'").fetchone()
    if other_change:
        assert row is None
    else:
        assert json.loads(row[0])[group] == [dict(item[group][0], event="e2")]


def test_message_that_releases_a_hold_is_evidence(db):
    from src.reason.active import read_premises

    messages, raw = DEMOS["pottery_fee"]
    for msg, reply in zip(messages, raw, strict=True):
        assert append_message(db, **msg, reader=FakeReader([reply]))["status"] == "processed"
    premises, _ = read_premises(db)
    released = [p for p in premises if p.hearsay]
    assert [p.evidence for p in released] == [("m3", "m4")]
