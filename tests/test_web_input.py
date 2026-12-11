from copy import deepcopy
from dataclasses import replace

import pytest

from src import web_input as web
from src.extract.client import ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.retry import run_slot_filling
from src.formula.tree import FormatError


def test_people_from_editor():
    rows = web.editor_rows(web.mt_input()["people"])
    rows[0]["aliases"] = '["별명", "별명 둘"]'
    rows[1]["aliases"] = ""
    people = web.people_from_editor(rows)["people"]
    assert people[0]["aliases"] == ["별명", "별명 둘"] and people[1]["aliases"] == []
    assert not people[4]["target"] and not people[4]["external"]


@pytest.mark.parametrize(
    "field,value,path",
    [
        ("id", "", "people[1].id"),
        ("id", "minsu", "people[1].id"),
        ("aliases", '{"a":1}', "people[1].aliases"),
        ("aliases", '["별명", 3]', "people[1].aliases[1]"),
        ("aliases", "별명", "people[1].aliases"),
        ("external", True, "people[1].external"),
    ],
)
def test_input_error_paths(field, value, path):
    rows = web.editor_rows(web.mt_input()["people"])
    rows[1][field] = value
    with pytest.raises(FormatError) as exc:
        read_dialogue("민수: 안녕", web.people_from_editor(rows))
    assert exc.value.path == path


def test_session_key_includes_order_and_source():
    people = web.mt_input()["people"]
    args = ["saved", "칸", "model", "v1", "가: 안녕", people, "a.json"]
    original = web.input_key(*args)
    aliases = deepcopy(people)
    aliases[-1]["aliases"].append("다른 이름")
    for index, value in [
        (0, "local"),
        (1, "직접"),
        (2, "other"),
        (3, "v2"),
        (4, "가: 안녕 "),
        (5, people[::-1]),
        (5, aliases),
        (6, "b.json"),
    ]:
        other = list(args)
        other[index] = value
        assert web.input_key(*other) != original


def test_attempt_header(mt_dialogue, mt_output, scripted_client):
    run = run_slot_filling(mt_dialogue, scripted_client("{", mt_output))
    run.requested_model_id = None
    run.attempts[0] = replace(run.attempts[0], usage={"input_tokens": 0})
    h = web.run_header("saved", run, "saved.json")
    assert h["requested"] == "기록 없음" and h["filename"] == "saved.json"
    assert h["attempts"] == [
        dict(seconds=0.5, input=0, output=None),
        dict(seconds=0.5, input=None, output=12),
    ]


def test_run_status_rows(mt_dialogue, mt_output, scripted_client):
    failed = web.run_pasted(
        mt_dialogue, scripted_client(ModelCallError("private response")), "local"
    )
    assert failed.header["status"] == "processing_failed" and failed.case is None
    assert failed.error == "attempts[0] · 모델 연결과 설정을 확인해 주세요"
    assert [r["text"] for r in failed.rows] == [m.text for m in mt_dialogue.messages]
    questions = deepcopy(mt_output)
    for row in questions["messages"]:
        row.update(items=[], empty=dict(reason="question", note=None, merged_into=None))
    only = web.run_pasted(mt_dialogue, scripted_client(questions), "local")
    assert only.header["status"] == "questions_only" and len(only.rows) == 5
    assert [r["empty"]["reason"] for r in only.rows] == ["question"] * 5
    for row in mt_output["messages"][1:]:
        row["items"][0]["source"] = "bad_source"
    held = web.run_pasted(mt_dialogue, scripted_client("{", mt_output), "local")
    assert held.header["status"] == "all_validation_held"
    assert [r["items"][0]["id"] for r in held.rows[1:]] == ["m2.s1", "m3.s1", "m4.s1", "m5.s1"]
    assert all(r["items"][0]["validation"] for r in held.rows[1:])
    assert held.rows[1]["items"][0]["reason"] == (
        "모델 출력 검사 실패 (slots.messages[1].items[0].source: "
        "직접 발언의 출처는 말한 사람입니다)"
    )
    assert [r["items"][0]["reason"] for r in held.rows[1:]] == [h.reason for h in held.case.held]
