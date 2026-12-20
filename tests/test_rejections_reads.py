import json

import pytest
from test_dialogue_replay import contents
from test_sentence_structure import anchor, change, conditional, empty_read, entry, put

from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader

TEXT = "모임에 갈게"


def reply(**changes):
    return empty_read([dict(entry(2, TEXT, predicate="참석"), **changes)])


@pytest.mark.parametrize("fixed", [False, True], ids=["twice", "fixed"])
@pytest.mark.parametrize(
    ("bad", "path", "reason"),
    [
        (reply(evidence="모임"), "items[0].evidence", "배열이 필요"),
        (reply(evidence=["모임"]), "items[0].evidence[0]", "객체가 필요"),
        (reply(evidence=[]), "items[0].evidence", "현재 메시지까지"),
        (
            reply(evidence=[dict(message="m2", quote="불참")]),
            "items[0].evidence[0].quote",
            "인용 위치",
        ),
        (
            reply(
                conditions=[dict(kind="count", k=-1, cmp="ge", include_speaker=False)],
                condition_join="all",
                condition_kind="if",
            ),
            "items[0].conditions[0].k",
            "0 이상의 정수",
        ),
        (reply(speaker="e1"), "items[0].speaker", "참조 ID 종류"),
        (reply(speaker="p2"), "items[0].speaker", "원문의 화자"),
        (reply(hearsay=True, source=None), "items[0].source", "전언 출처"),
        (reply(source="p2"), "items[0].source", "직접 발언"),
        (reply(condition_join="all"), "items[0].condition_join", "목록이 있으면 묶음을"),
        (reply(condition_kind="if"), "items[0].condition_kind", "조건 목록과 조건 종류"),
        (reply(hearsay="아니요"), "items[0].hearsay", "참·거짓"),
        (reply(results=[], result_join=None), "items[0].reason", "발언 종류와 결과"),
        (reply(kind="no_proposition", reason="question"), "items[0].reason", "명제 없는 말"),
        (
            reply(kind="no_proposition", reason="cancellation", results=[], result_join=None),
            "items[0].relation",
            "취소한 앞 문장",
        ),
        (
            reply(relation=dict(kind="correct", prior=anchor(1, "신청", "m1.s9"))),
            "items[0].relation.prior.sentence_id",
            "인용을 포함하는 앞 문장",
        ),
        (dict(reply(), items={}), "items", "목록이 필요"),
        (empty_read(), "items", "발언 또는 변경 제안"),
        (r'{"\ud800": 1}', "output", "저장할 수 없는 JSON 키"),
    ],
)
def test_bad_read_is_held_or_repaired_on_second_attempt(db, bad, path, reason, fixed):
    put(db, "가", "신청", empty_read([entry(1, "신청")]))
    apply_user_edit(
        db,
        entity_kind="participant",
        operation="add",
        payload=dict(name="나", aliases=[], role="human"),
    )
    apply_user_edit(db, entity_kind="event", operation="add", payload=dict(name="모임"))
    before = contents(db)
    good = reply()
    good["new_entities"]["events"] = [
        dict(ref="@e1", name="모임", evidence=[dict(message="m2", quote="모임")])
    ]
    good["items"][0]["results"][0]["event"] = "@e1"
    reader = FakeReader([bad, good if fixed else bad])
    row = append_message(db, "가", TEXT, reader=reader)
    reader.finish()
    assert row["status"] == "processed" and row["failure"] is None
    errors = check_attempts(db, row, path, reason, fixed)

    after = contents(db)
    for table in before.keys() - {
        "dialogue_info",
        "messages",
        "llm_calls",
        "sentences",
        "atoms",
        "sentence_atoms",
    }:
        assert before[table] == after[table]
    assert after["sentences"][:-1] == before["sentences"]
    status, hold = db.execute(
        "SELECT status,hold_reason FROM sentences WHERE id='m2.s1'"
    ).fetchone()
    if fixed:
        assert (status, hold) == ("proposition", None)
        assert not row["read"]["holds"]
        atoms = db.execute("""SELECT subject_id,predicate,event_id FROM atoms a
                              JOIN sentence_atoms s ON a.id=s.atom_id WHERE sentence_id='m2.s1'""")
        assert [tuple(r) for r in atoms] == [("p1", "참석", "e1")]
    else:
        assert (status, hold) == ("held", errors[0]["reason"])
        assert after["atoms"] == before["atoms"]
        assert after["sentence_atoms"] == before["sentence_atoms"]


def check_attempts(db, row, path, reason, fixed):
    first, second = db.execute(
        "SELECT * FROM llm_calls WHERE message_id=? ORDER BY attempt", (row["message"],)
    )
    assert (first["attempt"], second["attempt"]) == (1, 2)
    errors = json.loads(first["errors"])
    assert len(errors) == 1 and errors[0]["path"] == path and reason in errors[0]["reason"]
    assert first["final_read"] is None and json.loads(second["retry_errors"]) == errors
    assert json.loads(second["errors"]) == ([] if fixed else errors)
    assert json.loads(second["final_read"]) == row["read"]
    assert bool(second["final_held"]) is not fixed
    if not fixed:
        (hold,) = row["read"]["holds"]
        assert (hold["path"], hold["reason"]) == (path, errors[0]["reason"])
    return errors


@pytest.mark.parametrize("fixed", [False, True], ids=["twice", "fixed"])
@pytest.mark.parametrize("other", [False, True], ids=["missing-quote", "other-speaker"])
def test_merge_needs_both_quotes_and_same_speaker(db, other, fixed):
    old, new = "신청하면", "갈게"
    first = conditional(1, old)
    first.update(kind="held", reason="결과 없음", results=[], result_join=None)
    put(db, "가", old, empty_read([first]))
    speaker = "p2" if other else "p1"
    item = entry(2, new, speaker=speaker, predicate="참석")
    merge = change("merge", old, new, conditional(2, new))
    if not other:
        merge["replacement"]["evidence"].pop(0)
    bad = empty_read([item], [merge])
    reader = FakeReader([bad, empty_read([item]) if fixed else bad])
    row = append_message(db, "나" if other else "가", new, reader=reader)
    reader.finish()
    assert row["status"] == "processed"
    field = "prior" if other else "replacement.evidence"
    reason = "같은 화자의 이웃" if other else "앞 발언의 근거"
    check_attempts(db, row, "revisions[0]." + field, reason, fixed)
    assert not db.execute("SELECT 1 FROM merge_sources").fetchall()
    assert db.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "held"
    assert [tuple(r) for r in db.execute("SELECT subject_id,predicate FROM atoms")] == [
        (speaker, "참석")
    ]
    holds = db.execute("SELECT hold_reason FROM sentences WHERE created_seq=2 AND status='held'")
    assert [r[0] for r in holds] == [h["reason"] for h in row["read"]["holds"]]
