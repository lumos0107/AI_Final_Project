from contextlib import closing
from copy import deepcopy

import pytest
from test_sentence_structure import anchor, change, conditional, empty_read, entry, put
from test_stage_two_demos import demo_input

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader


# 이 묶음은 같은 초기 대화 연결을 쓰는 시험들이다.
@pytest.fixture
def dialogue_db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "demo")) as connection:
        yield connection


@pytest.mark.parametrize("kind", ["release_hold", "merge"])
def test_invalid_revision_gets_one_retry(dialogue_db, kind):
    c = dialogue_db
    old = entry(1, "갈 사람?")
    old.update(kind="no_proposition", reason="question", results=[], result_join=None)
    put(c, "유진", "갈 사람?", empty_read([old]))
    fixed = empty_read([entry(2, "신청")])
    wrong = empty_read(revisions=[change(kind, "갈 사람?", "신청", conditional(2, "신청"))])
    reader = FakeReader([wrong, fixed])
    result = append_message(c, "유진", "신청", reader=reader)
    assert len(reader.requests) == 2 and result["status"] == "processed"


def test_merge_needs_independent_current_fragment(dialogue_db):
    c = dialogue_db
    put(c, "유진", "나 감", empty_read([entry(1, "나 감", predicate="참석")]))
    new = "신청하면 나도 갈게"
    read = put(
        c, "유진", new, empty_read(revisions=[change("merge", "나 감", new, conditional(2, new))])
    )
    assert read["processing_notes"] and not c.execute("SELECT * FROM merge_sources").fetchall()


@pytest.mark.parametrize(
    "text,expected", [("취소 없이 그대로 진행할게", 0), ("아까 한 말 취소할래", 1)]
)
def test_withdrawal_and_continuation(dialogue_db, text, expected):
    c = dialogue_db
    put(c, "유진", "신청", empty_read([entry(1, "신청")]))
    item = entry(2, text)
    item.update(
        kind="no_proposition",
        reason="cancellation",
        results=[],
        result_join=None,
        relation=dict(kind="correct", prior=anchor(1, "신청")),
    )
    put(c, "유진", text, empty_read([item]))
    assert c.execute("SELECT count(*) FROM corrections").fetchone()[0] == expected


def test_external_reporter_can_retract_other_subject(dialogue_db):
    c = dialogue_db
    old = entry(1, "교수가 수빈 신청이래")
    old.update(hearsay=True, source="@x1")
    old["results"][0]["subject"] = "@p1"
    r = empty_read([old])
    r["new_entities"]["people"] = [
        dict(ref="@p1", name="수빈", role="human", aliases=[], evidence=old["evidence"])
    ]
    r["new_entities"]["external"] = [
        dict(
            ref="@x1",
            name="교수",
            predicate="참석",
            event=None,
            aliases=["선생님"],
            evidence=old["evidence"],
        )
    ]
    put(c, "유진", "교수가 수빈 신청이래", r)
    new = entry(2, "아니, 취소", speaker="p3")
    new["relation"] = dict(kind="correct", prior=anchor(1, "신청"))
    put(c, "선생님", "아니, 취소", empty_read([new]))
    assert c.execute("SELECT count(*) FROM corrections").fetchone()[0] == 1


@pytest.mark.parametrize("change_field", ["result", "source", "relation", "current_part"])
def test_release_preserves_claim_and_source(dialogue_db, change_field):
    c = dialogue_db
    msgs, reader = demo_input("pottery_fee")
    responses = list(reader.responses)
    for msg, raw in zip(msgs[:3], responses[:3], strict=True):
        assert append_message(c, **msg, reader=FakeReader([raw]))["status"] == "processed"
    last = responses[3]
    item = last["revisions"][0]["replacement"]
    if change_field == "result":
        item["results"].append(entry(4, "발송", speaker="p2", predicate="발송")["results"][0])
    elif change_field == "source":
        item.update(hearsay=False, source="p2")
    elif change_field == "relation":
        item["relation"] = dict(kind="correct", prior=anchor(1, "신청할게"))
    row = append_message(c, **msgs[3], reader=FakeReader([last]))
    if change_field in ("result", "relation"):
        assert row["read"]["processing_notes"]
        assert c.execute("SELECT status FROM sentences WHERE id='m3.s1'").fetchone()[0] == "held"
    else:
        key = "m3.s2" if change_field == "source" else "m4.part1"
        assert c.execute("SELECT hearsay,source_id FROM sentences WHERE id=?", (key,)).fetchone()[
            :
        ] == (1, "unknown")


@pytest.mark.parametrize(
    "field", ["result_subject", "condition_kind", "negation", "proper_subject"]
)
def test_retarget_changes_only_borrowed_value(dialogue_db, field):
    c = dialogue_db
    old = entry(1, "수빈 참석", predicate="참석")
    old["results"][0]["subject"] = "@p1"
    r = empty_read([old])
    r["new_entities"]["people"] = [
        dict(ref="@p1", name="수빈", role="human", aliases=[], evidence=old["evidence"])
    ]
    put(c, "유진", "수빈 참석", r)
    item = conditional(2, "걔 참석하면 내가 발송")
    item["conditions"][0].update(subject="p2", predicate="참석")
    item["results"][0].update(predicate="발송")
    borrowed = "content" if field in ("negation", "condition_kind") else "subject"
    item["fills"] = [dict(field=borrowed, **{"from": anchor(1, "수빈")})]
    put(c, "유진", "걔 참석하면 내가 발송", empty_read([item]))
    revised = deepcopy(item)
    revised["fills"] = []
    if field == "condition_kind":
        revised["condition_kind"] = "only_if"
    elif field == "negation":
        revised["results"][0]["negation"] = "안"
    else:
        revised["results" if field == "result_subject" else "conditions"][0]["subject"] = "@p1"
    raw = empty_read(
        revisions=[
            change("retarget", "걔 참석하면 내가 발송", "지현이야", revised, seq=3, prior_seq=2)
        ]
    )
    raw["new_entities"]["people"] = [
        dict(
            ref="@p1",
            name="지현",
            role="human",
            aliases=[],
            evidence=[dict(message="m3", quote="지현")],
        )
    ]
    read = put(c, "유진", "지현이야", raw)
    assert bool(read["processing_notes"]) == (field != "proper_subject")
    if field == "proper_subject":
        assert not c.execute("SELECT * FROM fills WHERE sentence_id='m2.s2'").fetchall()


def test_internal_fill_stays_on_fragment(dialogue_db):
    c = dialogue_db
    first = conditional(1, "신청하면")
    first.update(kind="held", reason="결과 없음", results=[], result_join=None)
    put(c, "유진", "신청하면", empty_read([first]))
    current = entry(2, "나 감", predicate="참석")
    current["fills"] = [dict(field="event", **{"from": anchor(1, "신청하면")})]
    combined = conditional(2, "나 감")
    combined["fills"] = current["fills"]
    read = put(
        c, "유진", "나 감", empty_read([current], [change("merge", "신청하면", "나 감", combined)])
    )
    assert read["processing_notes"] == []
    assert c.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "replaced"
    assert [
        tuple(row)
        for row in c.execute(
            "SELECT merged_id,position,source_sentence_id FROM merge_sources ORDER BY position"
        )
    ] == [("m2.s2", 1, "m1.s1"), ("m2.s2", 2, "m2.s1")]
    assert [
        (r["sentence_id"], r["from_sentence_id"]) for r in c.execute("SELECT * FROM fills")
    ] == [("m2.s1", "m1.s1")]
