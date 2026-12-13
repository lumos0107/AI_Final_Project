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
        ("취소할 생각 없어", "유진", "correct", False, False),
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


def change(kind, old, new, complete, *, seq=2, prior_seq=1):
    evidence = [dict(message=f"m{prior_seq}", quote=old), dict(message=f"m{seq}", quote=new)]
    return dict(
        kind=kind, prior=anchor(prior_seq, old), replacement=dict(complete, evidence=evidence)
    )


def conditional(seq, quote):
    claim = entry(seq, quote, predicate="참석")
    claim.update(
        conditions=[dict(claim["results"][0], predicate="신청")],
        condition_join="all",
        condition_kind="if",
    )
    return claim


@pytest.mark.parametrize("condition_first", [False, True])
def test_merge_only_a_condition_half_in_either_order(db, condition_first):
    old, new = ("수빈이 가면ㅋㅋ", "나 감") if condition_first else ("나 감", "수빈이 가면ㅋㅋ")
    whole = conditional(2, new)
    who = dict(
        ref="@p1",
        name="수빈",
        role="human",
        aliases=[],
        evidence=[dict(message="m1" if condition_first else "m2", quote="수빈이")],
    )
    whole["conditions"][0].update(subject="p2" if condition_first else "@p1", predicate="참석")
    first = entry(1, old, predicate="참석")
    one = empty_read([first])
    if condition_first:
        one["new_entities"]["people"].append(who)
        first.update(
            kind="held",
            reason="결과 없는 조건",
            conditions=[dict(whole["conditions"][0], subject="@p1")],
            condition_kind="if",
            condition_join="all",
            results=[],
            result_join=None,
        )
    put(db, "유진", old, one)
    revision = change("merge", old, new, whole)
    current = (
        entry(2, new, predicate="참석")
        if condition_first
        else dict(
            whole,
            kind="held",
            reason="결과 없는 조건",
            results=[],
            result_join=None,
            evidence=[dict(message="m2", quote=new)],
        )
    )
    two = empty_read([current], revisions=[revision])
    if not condition_first:
        two["new_entities"]["people"].append(who)
    checked = put(db, "유진", new, two)
    assert not checked["processing_notes"]
    assert [tuple(r) for r in db.execute("SELECT id,status FROM sentences ORDER BY rowid")] == [
        ("m1.s1", "replaced"),
        ("m2.s1" if condition_first else "m2.part1", "no_proposition"),
        ("m2.s2" if condition_first else "m2.s1", "simple"),
    ]
    assert db.execute("SELECT simple_text FROM sentences WHERE origin='merge'").fetchone()[0] == (
        "수빈이 참석하면 유진이 참석한다."
    )


def test_merge_does_not_consume_a_complete_restatement(db):
    put(db, "유진", "나 감", empty_read([entry(1, "나 감", predicate="참석")]))
    current = conditional(2, "신청하면 나도 감")
    rev = change("merge", "나 감", "신청하면 나도 감", current)
    reader = FakeReader([empty_read([current], [rev]), empty_read([current])])
    row = append_message(db, "유진", "신청하면 나도 감", reader=reader)
    assert (
        len(reader.requests) == 2
        and row["status"] == "processed"
        and not db.execute("SELECT * FROM merge_sources").fetchall()
    )
    assert [r[0] for r in db.execute("SELECT status FROM sentences")] == ["simple", "simple"]


@pytest.mark.parametrize("different_speaker", [False, True])
def test_merge_needs_same_adjacent_speaker(db, different_speaker):
    put(db, "유진", "나 감", empty_read([entry(1, "나 감", predicate="참석")]))
    seq = 2 if different_speaker else 3
    if seq == 3:
        put(db, "유진", "추가", empty_read([entry(2, "추가")]))
    whole = conditional(seq, "조건")
    read = empty_read(revisions=[change("merge", "나 감", "조건", whole, seq=seq)])
    row = append_message(
        db, "다른 사람" if different_speaker else "유진", "조건", reader=FakeReader([read, read])
    )
    assert row["status"] == "processed" and row["read"]["holds"]
    assert not db.execute("SELECT * FROM merge_sources").fetchall()


@pytest.mark.parametrize("duplicate", [False, True])
def test_corrected_or_disputed_hold_never_rebuilt(db, duplicate):
    old = entry(1, "걔가 가면")
    old.update(kind="held", reason="대상 모름", results=[], result_join=None)
    put(db, "유진", "걔가 가면", empty_read([old]))
    new = entry(2, "말 취소할게")
    new.update(
        kind="no_proposition",
        reason="cancellation",
        results=[],
        result_join=None,
        relation=dict(kind="correct", prior=anchor(1, "걔가 가면")),
    )
    rev = change("release_hold", "걔가 가면", "대상 확인", conditional(2, "대상 확인"))
    read = empty_read([] if duplicate else [new], [rev, rev] if duplicate else [rev])
    checked = put(db, "유진", "말 취소할게. 대상 확인", read)
    assert len(checked["processing_notes"]) == (2 if duplicate else 1)
    assert not db.execute("SELECT id FROM sentences WHERE replaced_id IS NOT NULL").fetchall()
    assert db.execute("SELECT count(*) FROM corrections").fetchone()[0] == int(not duplicate)


def test_retarget_inherits_parent_and_location(db):
    old = entry(1, "수빈이 신청해")
    old["results"][0]["subject"] = "@p1"
    first = empty_read([old])
    first["new_entities"]["people"] = [
        dict(ref="@p1", name="수빈", aliases=[], role="human", evidence=old["evidence"])
    ]
    put(db, "유진", "수빈이 신청해", first)
    child = entry(2, "그 사람 발송", predicate="발송")
    child["results"][0]["subject"] = "p2"
    child["fills"] = [dict(field="subject", **{"from": anchor(1, "수빈이")})]
    put(db, "유진", "신청해. 그 사람 발송", empty_read([entry(2, "신청해"), child]))
    new = entry(3, "그 사람은 지현이야", predicate="발송")
    new["results"][0]["subject"] = "@p1"
    third = empty_read(
        revisions=[
            change("retarget", "그 사람 발송", "그 사람은 지현이야", new, seq=3, prior_seq=2)
        ]
    )
    third["new_entities"]["people"] = [
        dict(ref="@p1", name="지현", aliases=[], role="human", evidence=new["evidence"])
    ]
    result = put(db, "유진", "그 사람은 지현이야", third)
    assert not result["processing_notes"]
    assert tuple(
        db.execute(
            "SELECT id,parent_id,simple_text,replaced_id FROM sentences WHERE origin='rebuilt'"
        ).fetchone()
    ) == ("m2.s3", "m2.root", "지현이 발송한다.", "m2.s2")
    assert (
        db.execute("SELECT from_sentence_id FROM fills WHERE sentence_id='m2.s3'").fetchone()
        is None
    )
    assert db.execute("SELECT status FROM sentences WHERE id='m2.s2'").fetchone()[0] == "replaced"


def test_overlapping_leaves_hold_only_the_unresolved_item(db):
    first = entry(1, "두 가지 할게")
    first["results"].append(dict(first["results"][0], predicate="발송"))
    put(db, "유진", "두 가지 할게", empty_read([first]))
    ambiguous = entry(2, "나도 할게")
    ambiguous["fills"] = [dict(field="content", **{"from": anchor(1, "두 가지")})]
    good = entry(2, "신청해")
    reply = empty_read([ambiguous, good])
    row = append_message(db, "유진", "나도 할게. 신청해", reader=FakeReader([reply, reply]))
    assert row["status"] == "processed"
    assert [h["owner"] for h in row["read"]["holds"]] == ["items[0]"]
    assert [
        tuple(r)
        for r in db.execute("SELECT id,status FROM sentences WHERE id LIKE 'm2.%' ORDER BY rowid")
    ] == [("m2.root", "split"), ("m2.s1", "held"), ("m2.s2", "simple")]


def test_condition_first_merge_with_explicit_current_result_is_one_promise(db):
    old, new = "신청하면", "나 감"
    whole = conditional(2, new)
    held = dict(
        whole,
        evidence=[dict(message="m1", quote=old)],
        kind="held",
        reason="결과 없음",
        results=[],
        result_join=None,
    )
    put(db, "유진", old, empty_read([held]))
    current = entry(2, new, predicate="참석")
    read = put(db, "유진", new, empty_read([current], [change("merge", old, new, whole)]))
    assert not read["processing_notes"]
    assert [tuple(r) for r in db.execute("SELECT id,status FROM sentences ORDER BY rowid")] == [
        ("m1.s1", "replaced"),
        ("m2.s1", "no_proposition"),
        ("m2.s2", "simple"),
    ]


def test_released_hold_with_two_independent_results_has_one_replacement(db):
    old, new = "그 일 할게", "신청하고 발송할게"
    held = dict(entry(1, old), kind="held", reason="내용 모름", results=[], result_join=None)
    put(db, "유진", old, empty_read([held]))
    resolved = entry(2, new)
    resolved["results"].append(dict(resolved["results"][0], predicate="발송"))
    put(db, "유진", new, empty_read(revisions=[change("release_hold", old, new, resolved)]))
    assert [
        tuple(r)
        for r in db.execute("SELECT id,status FROM sentences WHERE replaced_id IS NOT NULL")
    ] == [("m1.s2", "split")]
    assert [
        r[0]
        for r in db.execute(
            "SELECT simple_text FROM sentences WHERE parent_id='m1.s2' ORDER BY rowid"
        )
    ] == ["유진이 신청한다.", "유진이 발송한다."]


def test_question_about_cancellation_keeps_original_promise(db):
    put(db, "유진", "신청해", empty_read([entry(1, "신청해")]))
    q = entry(2, "취소할게 맞나")
    q.update(
        kind="no_proposition",
        reason="question",
        results=[],
        result_join=None,
        relation=dict(kind="correct", prior=anchor(1, "신청해")),
    )
    read = put(db, "유진", "취소할게 맞나", empty_read([q]))
    assert read["processing_notes"] == [
        dict(path="items[0].relation", prior="m1.s1", reason="취소하는 발언이 아닙니다")
    ]
    assert not db.execute("SELECT * FROM corrections").fetchall()


@pytest.mark.parametrize(
    ("kind", "second", "links"),
    [
        ("correct", "앞말을 정정할게. 발송되면 참석해.", [("m2.s1", "m1.s1")]),
        ("add", "발송돼도 참석할게.", []),
    ],
)
def test_complete_conditional_restatement_uses_its_relation(db, kind, second, links):
    first = conditional(1, "신청하면 참석해.")
    put(db, "유진", "신청하면 참석해.", empty_read([first]))
    later = conditional(2, second)
    later["conditions"][0]["predicate"] = "발송"
    if kind == "add":
        later["condition_kind"] = "even_if"
    later["relation"] = dict(kind=kind, prior=anchor(1, "신청하면 참석해."))
    put(db, "유진", second, empty_read([later]))
    assert [tuple(row) for row in db.execute("SELECT * FROM corrections")] == links
    assert not db.execute("SELECT * FROM merge_sources").fetchall()
    assert [r[0] for r in db.execute("SELECT status FROM sentences")] == ["simple", "simple"]
