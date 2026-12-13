import json

import pytest
from test_sentence_structure import anchor, change, empty_read, entry, put
from test_stage_two_demos import demo_input

from src.dialogue.db import InputError
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import CallFailure, FakeReader
from src.dialogue.results import message_result


def test_message_result_has_formula_fills_and_raw_text(db):
    messages, reader = demo_input("mt")
    rows = append_dialogue(db, messages, reader=reader)
    result = rows[1]["result"]
    assert result == json.loads(json.dumps(message_result(db, "m2")))
    assert result["text"] == messages[1]["text"] and result["speaker"] == "지현"
    [leaf] = result["sentences"]
    assert leaf["formula"] == dict(
        op="imp",
        args=[dict(op="atom", id="dlg_p3_attend_e1"), dict(op="atom", id="dlg_p2_attend_e1")],
    )
    assert leaf["fills"] == [dict(field="event", from_sentence_id="m1.s1")]
    assert leaf["atom_ids"] == ["dlg_p2_attend_e1", "dlg_p3_attend_e1"]
    assert rows[0]["result"]["sentences"][0]["formula"] is None


def test_result_has_parent_children_and_source_spans(db):
    put(
        db, "유진", "신청, 발송", empty_read([entry(1, "발송", predicate="발송"), entry(1, "신청")])
    )
    root, first, second = message_result(db, "m1")["sentences"]
    assert root["status"] == "split" and root["formula"] is None
    assert first["parent_id"] == second["parent_id"] == root["id"]
    assert [s["spans"][0]["start"] for s in (first, second)] == [0, 4]


def test_merge_appears_at_both_sources_and_release_at_original(db):
    messages, reader = demo_input("pottery_fee")
    rows = append_dialogue(db, messages, reader=reader)
    m1 = message_result(db, "m1")["sentences"]
    m2 = message_result(db, "m2")["sentences"]
    assert m1[0]["status"] == "replaced" and m1[0]["formula"] is not None
    assert m1[1] == next(s for s in m2 if s["id"] == "m2.s1")
    assert m1[1]["merge_sources"] == ["m1.s1", "m2.part1"]
    old, new = message_result(db, "m3")["sentences"]
    assert new["replaced_id"] == old["id"] and new["formula"]["op"] == "atom"
    assert new["hearsay"] is True and new["source_id"] == "unknown"
    assert rows[2]["result"]["sentences"][0]["status"] == "held"
    assert all(s["id"] != new["id"] for s in rows[3]["result"]["sentences"])


def test_failed_and_missing_message_results(db):
    row = append_message(db, "유진", "확인", reader=FakeReader([CallFailure("시험 중단")]))
    result = message_result(db, "m1")
    assert row["result"] == result and result["sentences"] == []
    assert result["failure"] == dict(code="call", reason="시험 중단")
    with pytest.raises(InputError, match="없는 메시지"):
        message_result(db, "m2")


def test_lookup_exposes_both_correction_directions(db):
    messages, reader = demo_input("table_instruction")
    append_dialogue(db, messages, reader=reader)
    leaves = [message_result(db, mid)["sentences"][0] for mid in ("m1", "m2", "m4")]
    assert [(s["corrects"], s["corrected_by"]) for s in leaves] == [
        ([], []),
        ([], ["m4.s1"]),
        (["m2.s1"], []),
    ]


@pytest.mark.parametrize("operation", ["correction", "retarget"])
def test_message_result_explains_rejected_relation(db, operation):
    put(db, "화자", "신청", empty_read([entry(1, "신청")]))
    text = "추가 신청"
    later = entry(2, text)
    if operation == "correction":
        later["relation"] = dict(kind="add", prior=anchor(1, "신청"))
        read = empty_read([later])
    else:
        read = empty_read(revisions=[change("retarget", "신청", text, later)])
    row = append_message(db, "화자", text, reader=FakeReader([read]))
    (note,) = row["read"]["processing_notes"]
    assert note["prior"] == "m1.s1" and note["reason"]
    assert (
        message_result(db, "m2")["processing_notes"] == row["result"]["processing_notes"] == [note]
    )


def test_message_result_shows_the_rejected_declaration(db):
    item = entry(1, "신청해")
    read = empty_read([item])
    read["new_entities"]["events"] = [dict(ref="@e1", name="", evidence=item["evidence"])]
    row = append_message(db, "화자", "신청해", reader=FakeReader([read, read]))
    assert row["status"] == "processed"
    (hold,) = row["read"]["holds"]
    assert hold["owner"] == "new_entities.events[0]" and hold["reason"]
    result = message_result(db, "m1")
    assert result["declaration_holds"] == row["result"]["declaration_holds"] == [hold]
    assert result["sentences"][0]["status"] == "proposition"
