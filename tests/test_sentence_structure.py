import json
import sqlite3
from contextlib import closing

import pytest

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader
from src.dialogue.validation import Inspector
from src.formula.tree import FormatError


def empty_read(items=(), revisions=()):
    return dict(
        new_entities=dict(people=[], events=[], external=[], targets=[]),
        items=list(items),
        revisions=list(revisions),
    )


def entry(seq, quote, *, speaker="p1", predicate="신청"):
    return dict(
        kind="claim",
        reason=None,
        speaker=speaker,
        source=speaker,
        hearsay=False,
        evidence=[dict(message=f"m{seq}", quote=quote)],
        relation=None,
        fills=[],
        results=[
            dict(kind="fact", subject=speaker, predicate=predicate, event=None, negation=None)
        ],
        result_join="all",
        conditions=[],
        condition_join=None,
        condition_kind=None,
    )


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as conn:
        yield conn


def put(db, speaker, text, reply):
    row = append_message(db, speaker, text, reader=FakeReader([reply]))
    assert row["status"] == "processed", row
    return row["read"]


@pytest.mark.parametrize(
    ("key", "replaced", "sibling", "answer"),
    [
        (None, False, False, "leaf"),
        (None, True, False, "root"),
        ("root", False, True, "root"),
        (None, False, True, None),
        ("leaf", True, False, None),
        ("wrong", False, False, None),
    ],
)
def test_anchor_prefers_descendants_only_on_the_same_branch(key, replaced, sibling, answer):
    prior = dict(id="m1", seq=1, text="조건과 결과")
    span = dict(message="m1", start=0, end=6)
    root = dict(id="root", parent_id=None, spans=[span], status="split")
    leaf = dict(root, id="leaf", parent_id="root", status="replaced" if replaced else "simple")
    rows = [root, leaf]
    if sibling:
        rows.append(dict(leaf, id="other", status="simple"))
    context = dict(
        message=dict(id="m2", seq=2), history=[prior], sentences=rows, known_predicates=[]
    )
    inspector = Inspector(context, {})
    anchor = dict(message="m1", quote="조건", sentence_id=key)
    if answer is None:
        with pytest.raises(FormatError, match="sentence_id"):
            inspector.anchor(anchor, "prior")
    else:
        assert inspector.anchor(anchor, "prior") == prior
        assert anchor["sentence_id"] == answer


def test_split_parent_source_and_local_explanation(db):
    direct = entry(1, "나는 신청해")
    heard = entry(1, "도우미는 발송한대", predicate="발송")
    heard.update(source="unknown", hearsay=True)
    read = empty_read([heard, direct])
    heard["results"][0]["subject"] = "@p1"
    read["new_entities"]["people"].append(
        dict(ref="@p1", name="도우미", role="human", aliases=[], evidence=heard["evidence"])
    )
    put(db, "유진", "나는 신청해. 도우미는 발송한대.", read)
    assert [
        tuple(r)
        for r in db.execute(
            "SELECT id,parent_id,status,hearsay,source_id FROM sentences ORDER BY rowid"
        )
    ] == [
        ("m1.root", None, "split", 0, "p1"),
        ("m1.s1", "m1.root", "simple", 0, "p1"),
        ("m1.s2", "m1.root", "simple", 1, "unknown"),
    ]
    assert not db.execute("SELECT * FROM fills").fetchall()
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE sentences SET status='replaced' WHERE id='m1.s1'")
    reply = entry(2, "나도")
    reply["fills"] = [
        {"field": "content", "from": dict(message="m1", quote="나는 신청해", sentence_id=None)}
    ]
    put(db, "유진", "나도", empty_read([reply]))
    assert tuple(db.execute("SELECT * FROM fills").fetchone()) == ("m2.s1", "m1.s1", "content")


@pytest.mark.parametrize(
    ("join", "condition_kind", "count"),
    [("all", "if", 2), ("any", "if", 1), ("all", "only_if", 1), ("all", "iff", 1)],
)
def test_split_only_independent_results(db, join, condition_kind, count):
    msg = entry(1, "약속")
    msg.update(
        result_join=join,
        condition_join="all",
        condition_kind=condition_kind,
        conditions=[dict(msg["results"][0], predicate="입금 확인", subject=None)],
    )
    msg["results"].append(dict(msg["results"][0], predicate="발송"))
    put(db, "유진", "약속", empty_read([msg]))
    rows = db.execute("SELECT read_item FROM sentences WHERE status='simple'").fetchall()
    assert len(rows) == count
    assert all(json.loads(row[0])["conditions"] == msg["conditions"] for row in rows)


def anchor(seq, quote, key=None):
    return dict(message=f"m{seq}", quote=quote, sentence_id=key)


@pytest.mark.parametrize(
    ("second", "who", "relation", "fragment", "allowed"),
    [
        ("아까 말 취소할게", "유진", "correct", False, True),
        ("아까 말 취소할게", "수빈", "correct", False, False),
        ("나는 신청해", "유진", "correct", False, False),
        ("취소하지 않을게", "유진", "correct", False, False),
        ("나도 신청할게", "유진", "add", False, False),
        ("아니, 수빈이 가면", "유진", "correct", True, False),
    ],
)
def test_correction_requires_all_conditions(db, second, who, relation, fragment, allowed):
    put(db, "유진", "신청해", empty_read([entry(1, "신청해")]))
    item = entry(2, second, speaker="p1" if who == "유진" else "p2")
    item["relation"] = dict(kind=relation, prior=anchor(1, "신청해"))
    if fragment:
        item.update(
            kind="held",
            reason="결과 없음",
            conditions=item["results"],
            condition_kind="if",
            condition_join="all",
            results=[],
            result_join=None,
        )
    read = put(db, who, second, empty_read([item]))
    links = [tuple(r) for r in db.execute("SELECT * FROM corrections")]
    assert links == ([("m2.s1", "m1.s1")] if allowed else [])
    assert bool(read["processing_notes"]) != allowed


def test_party_to_report_can_correct_and_later_cancel_without_restoring(db):
    item = entry(1, "수빈은 못 온대")
    item.update(hearsay=True, source="unknown")
    item["results"][0].update(subject="@p1", negation="못", predicate="참석")
    read = empty_read([item])
    read["new_entities"]["people"] = [
        dict(ref="@p1", name="수빈", role="human", aliases=[], evidence=item["evidence"])
    ]
    put(db, "유진", "수빈은 못 온대", read)
    correction = entry(2, "아니, 나는 가", speaker="p2", predicate="참석")
    correction["relation"] = dict(kind="correct", prior=anchor(1, "수빈은 못 온대"))
    put(db, "수빈", "아니, 나는 가", empty_read([correction]))
    cancellation = entry(3, "방금 말 취소", speaker="p2")
    cancellation.update(
        kind="no_proposition",
        reason="cancellation",
        results=[],
        result_join=None,
        relation=dict(kind="correct", prior=anchor(2, "나는 가")),
    )
    put(db, "수빈", "방금 말 취소", empty_read([cancellation]))
    assert [tuple(r) for r in db.execute("SELECT * FROM corrections ORDER BY rowid")] == [
        ("m2.s1", "m1.s1"),
        ("m3.s1", "m2.s1"),
    ]
    assert (
        db.execute("SELECT status FROM sentences WHERE id='m3.s1'").fetchone()[0]
        == "no_proposition"
    )
