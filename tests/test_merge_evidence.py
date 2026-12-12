import json
from contextlib import closing

import pytest
from test_sentence_structure import change, conditional, empty_read, entry, put

from src.dialogue.db import create_dialogue


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as connection:
        yield connection


def merge_pair(db, *, multiple=False, hearsay=False, changed_source=None):
    old, text = "입금되면", "신청하고 발송할게" if multiple else "신청한대"
    first = conditional(1, old)
    first["conditions"][0]["predicate"] = "입금 확인"
    first.update(kind="held", reason="결과 대기", results=[], result_join=None)
    put(db, "화자", old, empty_read([first]))
    current = entry(2, text)
    if multiple:
        current["results"].append(dict(current["results"][0], predicate="발송"))
    if hearsay:
        current.update(hearsay=True, source="unknown")
    combined = dict(
        current, conditions=first["conditions"], condition_kind="if", condition_join="all"
    )
    if changed_source == "direct":
        combined.update(hearsay=False, source="p1")
    elif changed_source == "reporter":
        combined.update(source="p1")
    return put(db, "화자", text, empty_read([current], [change("merge", old, text, combined)]))


def test_multiple_results_keep_merged_condition(db):
    read = merge_pair(db, multiple=True)
    assert not read["processing_notes"]
    leaves = [
        json.loads(r[0])
        for r in db.execute(
            "SELECT read_item FROM sentences WHERE status IN ('simple','proposition') "
            "ORDER BY rowid"
        )
    ]
    assert [r["results"][0]["predicate"] for r in leaves] == ["신청", "발송"]
    assert all(r["conditions"][0]["predicate"] == "입금 확인" for r in leaves)
    assert db.execute("SELECT count(*) FROM merge_sources").fetchone()[0] == 2


@pytest.mark.parametrize("alter", [None, "direct", "reporter"])
def test_merge_preserves_reported_source(db, alter):
    read = merge_pair(db, hearsay=True, changed_source=alter)
    assert bool(read["processing_notes"]) == (alter is not None)
    merged = db.execute("SELECT hearsay,source_id FROM sentences WHERE origin='merge'").fetchone()
    assert (merged[:] if merged else None) == (None if alter else (1, "unknown"))


def test_duplicate_proposals_leave_the_current_part_held(db):
    old, text = "나 감", "신청하면"
    put(db, "화자", old, empty_read([entry(1, old, predicate="참석")]))
    combined = conditional(2, text)
    part = dict(combined, kind="held", reason="결과 없음", results=[], result_join=None)
    proposal = change("merge", old, text, combined)
    read = put(db, "화자", text, empty_read([part], [proposal, proposal]))
    assert read["processing_notes"] == [
        dict(path=f"revisions[{i}]", prior="m1.s1", reason="같은 앞 문장에 대체 제안이 여럿입니다")
        for i in range(2)
    ]
    assert db.execute("SELECT status,hold_reason FROM sentences WHERE id='m2.part1'").fetchone()[
        :
    ] == ("held", "묶음을 확인할 수 없는 조각")
    assert not db.execute("SELECT 1 FROM merge_sources").fetchone()


def test_overlapping_current_items_have_no_unique_merge_source(db):
    old, text = "신청하면", "참석하고 발송"
    combined = conditional(2, text)
    prior = dict(conditional(1, old), kind="held", reason="결과 없음", results=[], result_join=None)
    put(db, "화자", old, empty_read([prior]))
    current = [entry(2, text, predicate=p) for p in ("참석", "발송")]
    read = put(db, "화자", text, empty_read(current, [change("merge", old, text, combined)]))
    assert read["processing_notes"] == [
        dict(path="revisions[0]", prior="m1.s1", reason="현재 조각을 하나로 정할 수 없습니다")
    ]
    assert not db.execute("SELECT 1 FROM merge_sources").fetchone()


def test_two_proposals_cannot_consume_the_same_current_item(db):
    quotes = ["신청하면", "입금하면"]
    old, changes = [], []
    text = "참석할게"
    for quote, predicate in zip(quotes, ["신청", "입금"], strict=True):
        prior = conditional(1, quote)
        prior["conditions"][0]["predicate"] = predicate
        old.append(dict(prior, kind="held", reason="결과 없음", results=[], result_join=None))
        changes.append(change("merge", quote, text, prior))
    put(db, "화자", "신청하면, 입금하면", empty_read(old))
    read = put(db, "화자", text, empty_read([entry(2, text, predicate="참석")], changes))
    assert read["processing_notes"] == [
        dict(
            path=f"revisions[{i}]",
            prior=f"m1.s{i + 1}",
            reason="현재 조각을 하나로 정할 수 없습니다",
        )
        for i in range(2)
    ]
    assert not db.execute("SELECT 1 FROM merge_sources").fetchone()
