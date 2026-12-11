from copy import deepcopy
from dataclasses import replace

import pytest

from src import web_input as web
from src.extract.client import ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.retry import run_slot_filling
from src.formula.tree import FormatError

pytestmark = pytest.mark.usefixtures("web_guard")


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
        dict(seconds=0.5, input=0, output=None, response="test-model", failed=True),
        dict(seconds=0.5, input=None, output=12, response="test-model", failed=False),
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
    direct_reason = "직접 발언의 출처는 말한 사람입니다"
    expected = {
        "m2.s1": ("slots.messages[1].items[0].source", direct_reason),
        "m3.s1": ("slots.messages[2].items[0].source", direct_reason),
        "m4.s1": ("slots.messages[3].items[0].source", direct_reason),
        "m5.s1": ("slots.messages[4].items[0].source", "목록에 없는 ID 'bad_source'입니다"),
    }
    assert {i["id"]: i["reason"] for r in held.rows for i in r["items"] if i["validation"]} == {
        key: f"모델 출력 검사 실패 ({path}: {reason})" for key, (path, reason) in expected.items()
    }


@pytest.mark.parametrize(
    "model,expected",
    [
        ("org/model_A-1.2:7b", "org/model_A-1.2:7b"),
        ("a" * 128, "a" * 128),
        ("a" * 129, "알 수 없는 모델 ID"),
        ("표식 model", "알 수 없는 모델 ID"),
        ("abc\nprivate", "알 수 없는 모델 ID"),
    ],
)
def test_response_id_limits(mt_dialogue, mt_output, scripted_client, model, expected):
    run = run_slot_filling(mt_dialogue, scripted_client(mt_output))
    run.model_id = model
    run.attempts[0] = replace(run.attempts[0], model_id=model)
    header = web.run_header("local", run)
    assert header["response"] == header["attempts"][0]["response"] == expected


def test_empty_people_rows_and_original_error_positions():
    rows = web.editor_rows(web.mt_input()["people"])
    blank = dict(id=" ", name=None, aliases="[]", target=False, external=False)
    rows.insert(0, blank)
    rows.append({**blank, "aliases": ""})
    dialogue, people = web.read_editor_dialogue("민수: 안녕", rows)
    assert [p.id for p in dialogue.people] == [p["id"] for p in rows[1:-1]]
    assert len(people) == len(rows) - 2
    for field, value in (("name", "누리"), ("target", True), ("aliases", '["누리"]')):
        with pytest.raises(FormatError) as exc:
            web.read_editor_dialogue("민수: 안녕", [blank, {**blank, field: value}])
        assert exc.value.path == "people[1].id"


def test_replaced_running_token_cannot_start_or_commit_over_retry():
    runs = web.LiveRuns()
    first = runs.begin("A", False)
    assert first and runs.begin("A", False) is None
    runs.interrupt_running()
    assert runs.get("A")["status"] == "interrupted" and runs.begin("A", False) is None
    second = runs.begin("A", True)
    assert second and not runs.finish("A", first, {"status": "success"})
    assert runs.get("A") is second
    assert runs.finish("A", second, {"status": "success"})
    assert not runs.begin("A", True)


def test_key_read_guard_normalizes_temporary_path(web_guard, tmp_path):
    import os

    env = web.openai_client._ENV_PATH
    env.write_text("temporary", encoding="utf-8")
    (tmp_path / "alias").mkdir()
    name = ".ENV" if os.name == "nt" else ".env"
    alias = tmp_path / "alias" / ".." / name
    assert alias.read_text(encoding="utf-8") == "temporary"
    descriptor = os.open(alias, os.O_RDONLY)
    os.close(descriptor)
    assert len(web_guard) == 2 and web_guard[0] == web_guard[1]
