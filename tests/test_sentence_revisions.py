from contextlib import closing
from copy import deepcopy

import pytest
from test_demo_dialogues import expected as demo_expected
from test_reason_demos import gold_premise
from test_sentence_structure import anchor, change, conditional, empty_read, entry, put
from test_stage_three_demos import match_atoms
from test_stage_two_demos import IDS, demo_input

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import FakeReader
from src.reason.inputs import build_input
from src.reason.judge import compare_hearsay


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


def test_missing_condition_retry_matches_pottery_answers(dialogue_db, tmp_path):
    db = dialogue_db
    name = "pottery_fee"
    messages, original = demo_input(name)
    first, second, *rest = original.responses
    reader = FakeReader([first, dict(second, items=[]), second, *rest])
    rows = append_dialogue(db, messages, reader=reader)
    reader.finish()
    assert all(row["status"] == "processed" for row in rows)
    assert [r.attempt for r in reader.requests] == [1, 1, 2, 1, 1]
    (error,) = reader.requests[2].errors
    assert error["path"].startswith("revisions[0]")
    for word in ("items", "조건", "kind", "held", "results", "[]", "result_join", "null"):
        assert word in error["reason"]
    assert "condition_join" in error["reason"]
    assert all(word in error["reason"] for word in ("fills", "묶는 앞말", "다른 앞말"))

    # 손정답은 명제의 뜻을 적으므로 저장 문장의 표기까지는 온전한 첫 응답과 견준다.
    with closing(create_dialogue(tmp_path / "clean", "demo")) as clean:
        messages, reader = demo_input(name)
        append_dialogue(clean, messages, reader=reader)
        reader.finish()
        sql = "SELECT * FROM sentences ORDER BY rowid"
        assert db.execute(sql).fetchall() == clean.execute(sql).fetchall()
    check_pottery_answers(db)


def check_pottery_answers(db):
    name = "pottery_fee"
    gold = demo_expected(name)
    point = gold["checkpoints"][-1]
    calc = build_input(db)
    names = match_atoms(db, gold["atoms"], point["last_seq"])
    assert [p.id for p in calc.premises] == [
        IDS[name][k] for k in point["on"]["active_premise_ids"]
    ]
    result = compare_hearsay(calc)
    for mode in ("on", "off"):
        got, want = result[mode], point[mode]
        assert got["status"] == want["status"]
        active = [gold_premise(calc, key, names, gold) for key in got["active_premise_ids"]]
        assert active == want["active_premise_ids"]
        assert {names[key]: (j["value"], j["evidence"]) for key, j in got["judgments"].items()} == {
            key: (j["value"], j["evidence"]) for key, j in want["judgments"].items()
        }


def pottery_retry_input():
    messages, original = demo_input("pottery_fee")
    first, second, *rest = original.responses
    # 사건 이름은 m1 원문에는 있지만 묶을 문장 m1.s1의 인용 범위 밖에 있다.
    quote = "나는 신청할게"
    first["items"][0]["evidence"][0]["quote"] = quote
    merge = second["revisions"][0]
    merge["prior"] = anchor(1, quote, "m1.s1")
    merge["replacement"]["evidence"][0]["quote"] = quote
    return messages, first, second, rest


def test_retry_borrows_event_from_prior_result(dialogue_db):
    messages, first, second, rest = pottery_retry_input()
    second["items"][0]["conditions"][0]["event"] = None
    reader = FakeReader([first, dict(second, items=[]), second, *rest])
    rows = append_dialogue(dialogue_db, messages, reader=reader)
    reader.finish()
    assert [r.attempt for r in reader.requests] == [1, 1, 2, 1, 1]
    assert all(row["status"] == "processed" and not row["read"]["processing_notes"] for row in rows)
    # 조각은 빈 칸 그대로 남고, 묶은 문장의 조건에만 앞말의 사건이 들어간다.
    stored = dialogue_db.execute("""
        SELECT id,status,json_extract(read_item,'$.conditions[0].event')
        FROM sentences WHERE created_seq<=2 ORDER BY rowid""")
    assert [tuple(r) for r in stored] == [
        ("m1.s1", "replaced", None),
        ("m2.part1", "no_proposition", None),
        ("m2.s1", "proposition", "e1"),
    ]
    check_pottery_answers(dialogue_db)


@pytest.mark.parametrize(("fragment", "merged"), [(None, "e2"), ("e2", "e1")])
def test_merge_rejects_unrelated_or_conflicting_event(dialogue_db, fragment, merged):
    messages, first, second, _ = pottery_retry_input()
    # e2는 대화에는 등록됐지만 묶을 앞 문장에는 없다.
    messages[0]["text"] += " 일요일 수업도 있어."
    first["new_entities"]["events"].append(
        dict(ref="@e2", name="일요일 수업", evidence=[dict(message="m1", quote="일요일 수업")])
    )
    second["items"][0]["conditions"][0]["event"] = fragment
    second["revisions"][0]["replacement"]["conditions"][0]["event"] = merged
    reader = FakeReader([first, second])
    rows = append_dialogue(dialogue_db, messages[:2], reader=reader)
    reader.finish()
    (note,) = rows[1]["read"]["processing_notes"]
    assert note["prior"] == "m1.s1" and "나머지" in note["reason"]
    assert not dialogue_db.execute("SELECT 1 FROM merge_sources").fetchone()
    assert [p.id for p in build_input(dialogue_db).premises] == ["m1.s1"]


def test_merge_rejects_negation_borrowed_from_prior_result(dialogue_db):
    old, new = "안 갈게", "신청하면"
    prior = entry(1, old, predicate="참석")
    prior["results"][0]["negation"] = "안"
    put(dialogue_db, "화자", old, empty_read([prior]))

    fragment = dict(
        conditional(2, new), kind="held", reason="결과 없음", results=[], result_join=None
    )
    combined = conditional(2, new)
    combined["results"] = prior["results"]
    combined["conditions"][0]["negation"] = "안"
    proposal = change("merge", old, new, combined)
    read = put(dialogue_db, "화자", new, empty_read([fragment], [proposal]))
    assert not dialogue_db.execute("SELECT 1 FROM merge_sources").fetchone()
    (note,) = read["processing_notes"]
    assert note["prior"] == "m1.s1" and "나머지와 다릅니다" in note["reason"]
    assert [p.id for p in build_input(dialogue_db).premises] == ["m1.s1"]


def test_retry_fill_outside_prior_sentence_keeps_prior_and_holds_fragment(dialogue_db):
    messages, first, second, _ = pottery_retry_input()
    second["items"][0]["fills"] = [
        {"field": "event", "from": anchor(1, "토요일 도예 수업", "m1.s1")}
    ]
    reader = FakeReader([first, dict(second, items=[]), second])
    rows = append_dialogue(dialogue_db, messages[:2], reader=reader)
    reader.finish()
    assert [r.attempt for r in reader.requests] == [1, 1, 2]
    assert rows[1]["status"] == "processed"
    (hold,) = rows[1]["read"]["holds"]
    assert hold["path"] == "items[0].fills[0].from.sentence_id"
    assert "인용" in hold["reason"]
    assert [
        tuple(r) for r in dialogue_db.execute("SELECT id,status FROM sentences ORDER BY rowid")
    ] == [
        ("m1.s1", "proposition"),
        ("m2.s1", "held"),
    ]
    assert not dialogue_db.execute("SELECT 1 FROM merge_sources").fetchone()


def test_merge_needs_independent_current_fragment(dialogue_db):
    db = dialogue_db
    put(db, "유진", "나 감", empty_read([entry(1, "나 감", predicate="참석")]))
    new = "신청하면 나도 갈게"
    missing = empty_read(revisions=[change("merge", "나 감", new, conditional(2, new))])
    reader = FakeReader([missing, missing])
    row = append_message(db, "유진", new, reader=reader)
    reader.finish()
    assert row["status"] == "processed"
    (hold,) = row["read"]["holds"]
    assert "items" in hold["reason"]
    assert not db.execute("SELECT 1 FROM merge_sources").fetchone()
    assert [
        tuple(r) for r in db.execute("SELECT status,hold_reason FROM sentences ORDER BY rowid")
    ] == [("proposition", None), ("held", hold["reason"])]
    assert [p.id for p in build_input(db).premises] == ["m1.s1"]


@pytest.mark.parametrize("sibling", [False, True])
def test_missing_result_of_merge_gets_one_retry(dialogue_db, sibling):
    old, new = "신청하면", "참석할게"
    condition = dict(
        conditional(1, old), kind="held", reason="결과 대기", results=[], result_join=None
    )
    put(dialogue_db, "화자", old, empty_read([condition]))
    proposal = change("merge", old, new, conditional(2, new))
    others = [entry(2, "발송할게", predicate="발송")] if sibling else []
    fixed = [entry(2, new, predicate="참석"), *others]
    reader = FakeReader([empty_read(others, [proposal]), empty_read(fixed, [proposal])])
    text = new + (". 발송할게" if sibling else "")
    row = append_message(dialogue_db, "화자", text, reader=reader)
    reader.finish()
    (error,) = reader.requests[1].errors
    assert all(word in error["reason"] for word in ("items", "결과", "claim", "results"))
    assert all(word in error["reason"] for word in ("fills", "묶는 앞말", "다른 앞말"))
    assert row["status"] == "processed" and not row["read"]["processing_notes"]
    assert dialogue_db.execute("SELECT count(*) FROM merge_sources").fetchone()[0] == 2


@pytest.mark.parametrize("field", ["subject", "event"])
def test_result_borrows_missing_field_from_prior_condition(dialogue_db, field):
    old, new = "내가 도예 수업에 신청하면", "참석할게"
    condition = dict(
        conditional(1, old), kind="held", reason="결과 대기", results=[], result_join=None
    )
    condition["conditions"][0]["event"] = "@e1"
    first = empty_read([condition])
    first["new_entities"]["events"].append(
        dict(ref="@e1", name="도예 수업", evidence=[dict(message="m1", quote="도예 수업")])
    )
    put(dialogue_db, "유진", old, first)
    combined = conditional(2, new)
    combined["conditions"][0]["event"] = combined["results"][0]["event"] = "e1"
    result = entry(2, new, predicate="참석")
    result["results"][0]["event"] = "e1"
    result["results"][0][field] = None
    proposal = change("merge", old, new, combined)
    read = put(dialogue_db, "유진", new, empty_read([result], [proposal]))
    assert not read["holds"] and not read["processing_notes"]
    assert [
        tuple(r) for r in dialogue_db.execute("SELECT id,status FROM sentences ORDER BY rowid")
    ] == [
        ("m1.s1", "replaced"),
        ("m2.s1", "no_proposition"),
        ("m2.s2", "proposition"),
    ]


@pytest.mark.parametrize("field", ["source", "evidence"])
def test_invalid_fragment_gets_only_its_own_error(dialogue_db, field):
    messages, original = demo_input("pottery_fee")
    first, second, *_ = original.responses
    bad = deepcopy(second)
    if field == "source":
        bad["items"][0]["source"] = "unknown"
    else:
        bad["items"][0]["evidence"][0]["quote"] = "없는 인용"
    reader = FakeReader([first, bad, second])
    rows = append_dialogue(dialogue_db, messages[:2], reader=reader)
    reader.finish()
    (error,) = reader.requests[2].errors
    assert error["path"].startswith(f"items[0].{field}")
    assert rows[-1]["status"] == "processed"


def test_release_hold_without_items_does_not_retry(dialogue_db):
    messages, original = demo_input("pottery_fee")
    replies = list(original.responses)
    replies[3]["items"] = []
    reader = FakeReader(replies)
    rows = append_dialogue(dialogue_db, messages, reader=reader)
    reader.finish()
    assert rows[-1]["status"] == "processed" and not rows[-1]["read"]["processing_notes"]
    assert [r.attempt for r in reader.requests] == [1, 1, 1, 1]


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
