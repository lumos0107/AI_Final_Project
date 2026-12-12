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
