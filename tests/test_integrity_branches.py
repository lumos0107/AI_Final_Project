import json

import pytest
from test_dialogue_integrity import alter, failure
from test_sentence_structure import change, conditional, empty_read, entry, put
from test_stage_two_demos import demo_input

from src.dialogue.db import InputError
from src.dialogue.edits import apply_user_edit
from src.dialogue.integrity import check_message
from src.dialogue.pipeline import append_dialogue


def test_message_sentence_creation_sequence_matches_its_message(db):
    failure(
        db,
        2,
        lambda c: alter(c, "sentences", "UPDATE sentences SET created_seq=1 WHERE id='m2.s1'"),
        "생성 순번",
    )


@pytest.mark.parametrize(
    "fields",
    ["parent_id='m2.s1'", "origin='rebuilt',replaced_id='m1.s2'"],
    ids=["parent", "replacement"],
)
def test_dependency_must_be_an_earlier_row(db, fields):
    failure(
        db,
        3,
        lambda c: alter(c, "sentences", f"UPDATE sentences SET {fields} WHERE id='m1.s1'"),
        "뒤 문장에 의존",
    )


def test_correction_must_point_backwards(db):
    failure(
        db, 3, lambda c: c.execute("INSERT INTO corrections VALUES ('m1.s1','m2.s1')"), "정정 순서"
    )


def test_external_fact_requires_its_own_atom(db):
    apply_user_edit(
        db,
        entity_kind="external",
        operation="add",
        payload=dict(name="안내", aliases=[], predicate="도착", event=None),
    )
    failure(
        db,
        10,
        lambda c: alter(c, "atoms", "DELETE FROM atoms WHERE subject_id='x1'"),
        "외부 사실에 원자가 없음",
    )


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO atoms SELECT 'other',label,subject_id,predicate,event_id FROM atoms LIMIT 1",
        "UPDATE atoms SET id='dlg_p1_u_none',predicate='' WHERE id='dlg_p1_apply_none'",
        "UPDATE atoms SET id='이름' WHERE id='dlg_p1_apply_none'",
    ],
    ids=["duplicate-meaning", "empty-predicate", "non-ascii"],
)
def test_different_id_empty_predicate_and_non_ascii_are_rejected(db, sql):
    failure(db, 9, lambda c: alter(c, "atoms", sql))


@pytest.fixture
def merged(db):
    first = [entry(1, "참석해", predicate="참석"), entry(1, "발송해", predicate="발송")]
    put(db, "화자", "참석해. 발송해", empty_read(first))
    whole = conditional(2, "신청하면")
    part = dict(whole, kind="held", reason="결과 없음", results=[], result_join=None)
    checked = put(
        db, "화자", "신청하면", empty_read([part], [change("merge", "참석해", "신청하면", whole)])
    )
    assert not checked["processing_notes"]
    put(db, "화자", "접수", empty_read([entry(3, "접수")]))
    return db


def reject_change(db, table, sql, number, detail, params=()):
    message = dict(db.execute("SELECT * FROM messages ORDER BY seq DESC LIMIT 1").fetchone())
    check_message(db, message)
    alter(db, table, sql, params)
    with pytest.raises(InputError, match=rf"^검사 {number} .*{detail}"):
        check_message(db, message)


@pytest.mark.parametrize(
    ("table", "sql", "number", "detail"),
    [
        (
            "merge_sources",
            "UPDATE merge_sources SET source_sentence_id='m3.s1' WHERE position=2",
            3,
            "뒤 문장에 의존",
        ),
        (
            "sentences",
            "UPDATE sentences SET replaced_id='m1.s2' WHERE origin='merge'",
            2,
            "대체한 문장이 묶음 출처에 없음",
        ),
        (
            "sentences",
            "UPDATE sentences SET message_id='m1' WHERE id='m1.s1'",
            2,
            "출처와 원래 자리",
        ),
        (
            "sentences",
            "UPDATE sentences SET spans=(SELECT spans FROM sentences WHERE id='m1.s1') "
            "WHERE id='m3.s1'",
            2,
            "원문 위치의 출처",
        ),
        (
            "sentences",
            "UPDATE sentences SET spans=json_remove(spans,'$[1]') WHERE origin='merge'",
            13,
            "묶음 인용",
        ),
        (
            "sentences",
            "UPDATE sentences SET spans=json_set(spans,'$[0]',json_extract("
            "(SELECT spans FROM sentences WHERE id='m1.s2'),'$[0]')) WHERE origin='merge'",
            13,
            "묶음 인용",
        ),
    ],
    ids=[
        "future-source",
        "missing-replaced-source",
        "split-origin",
        "wrong-message",
        "missing-span",
        "sibling-span",
    ],
)
def test_merge_and_split_sources_match_their_spans(merged, table, sql, number, detail):
    reject_change(merged, table, sql, number, detail)


@pytest.fixture
def released(db):
    messages, reader = demo_input("pottery_fee")
    assert all(row["status"] == "processed" for row in append_dialogue(db, messages, reader=reader))
    return db


@pytest.mark.parametrize("seq", [2, 5], ids=["before-source", "after-current"])
def test_rebuilt_creation_sequence_stays_between_source_and_current(released, seq):
    reject_change(
        released,
        "sentences",
        "UPDATE sentences SET created_seq=? WHERE id='m3.s2'",
        3,
        "생성 순번",
        (seq,),
    )


def test_rebuilt_sentence_must_keep_the_original_spans(released):
    reject_change(
        released,
        "sentences",
        "UPDATE sentences SET spans='[]' WHERE id='m3.s2'",
        2,
        "출처와 원래 자리",
    )


@pytest.mark.parametrize("keep_formula", [False, True])
def test_replaced_unknown_amount_requires_a_previous_hold(released, keep_formula):
    if keep_formula:
        value = dict(
            kind="amount_value", amount="참가비", basis="unknown", event="e1", value_won=18000
        )
        sql = (
            "UPDATE sentences SET hold_reason='단위 미정',read_item=json_set(read_item,"
            "'$.results[0]',json(?)) WHERE id='m1.s1'"
        )
        params = (json.dumps(value),)
    else:
        sql, params = "UPDATE sentences SET hold_reason=NULL WHERE id='m3.s1'", ()
    reject_change(released, "sentences", sql, 18, "금액 단위", params)
