"""앱과 MCP 서버가 같이 쓰는 함수(6-29)와, 바깥이 낸 답으로 읽는 어댑터를 확인한다."""

import json
from contextlib import closing

import pytest
from test_reason_lean import needs_lean
from test_stage_two_demos import demo_input

from src.dialogue.db import InputError, open_dialogue
from src.dialogue.readers import ROOT
from src.interface import core
from src.interface.scripted import NeedReply, ScriptedReader, request_data
from src.reason.ask import SCHEMA as ASK_SCHEMA


def replies(name):
    path = ROOT / "fixtures" / f"{name}_reads_v1.json"
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path):
    with closing(open_dialogue(path, readonly=True)) as db:
        return list(db.iterdump())


def build(tmp_path, name, file="a.sqlite"):
    messages, reader = demo_input(name)
    path = tmp_path / file
    core.create(path, name)
    for msg in messages:
        core.add_message(path, **msg, reader=reader)
    return path


def test_create_refuses_bad_id_and_existing_file(tmp_path):
    path = tmp_path / "d.sqlite"
    assert core.create(path, "d-1")["last_seq"] == 0
    with pytest.raises(FileExistsError):
        core.create(path, "d-1")
    with pytest.raises(InputError):
        core.create(tmp_path / "e.sqlite", "대화")


@pytest.mark.parametrize("name", ["pottery_fee", "table_instruction", "mt"])
def test_scripted_reader_asks_for_each_reply_and_ends_with_the_same_db(tmp_path, name):
    """답이 없으면 요청만 돌려주고 DB를 바꾸지 않는다.

    답을 하나씩 더해 내면 한 번에 넣은 DB와 같다.
    """
    messages, _ = demo_input(name)
    same = build(tmp_path, name)
    path = tmp_path / "b.sqlite"
    core.create(path, name)
    answers = iter(replies(name))
    for msg in messages:
        given, answering = [], None
        while True:
            before = dump(path)
            try:
                reader = ScriptedReader(given, "fixture", answering)
                row = core.add_message(path, **msg, reader=reader)
                break
            except NeedReply as need:
                assert dump(path) == before and not need.stale
                req = request_data(need.request)
                answering = req["request_id"]
                assert req["attempt"] == len(given) + 1
                assert req["messages"][0]["role"] == "system"
                assert json.loads(req["messages"][1]["content"])["message"]["text"] == msg["text"]
                given.append(next(answers))
        assert row["status"] == "processed"
    assert next(answers, None) is None
    assert core.summary(path)["processed"] == len(messages)
    assert dump(path) == dump(same)
    assert core.messages(path) == core.messages(same)


def test_messages_and_active_premises_follow_the_db(tmp_path):
    path = build(tmp_path, "table_instruction")
    rows = core.messages(path)
    assert [r["id"] for r in rows] == ["m1", "m2", "m3", "m4", "m5"]
    assert all(r["sentences"] for r in rows if r["status"] == "processed")
    found = core.active(path)
    assert found["last_seq"] == 5 and found["premises"]
    assert all(set(p["evidence"]) <= {r["id"] for r in rows} for p in found["premises"])
    assert {a["kind"] for a in found["atoms"]} <= {"target", "external", "other"}
    assert all(d["reason"] in ("corrected", "replaced", "dependency") for d in found["dropped"])


@needs_lean
def test_judge_formula_condition_and_scripted_ask_agree(tmp_path):
    path = build(tmp_path, "pottery_fee")
    judged = core.judge(path)
    assert judged["status"] == "answered" and judged["lean"]["status"] == "passed"
    target = next(a["id"] for a in core.active(path)["atoms"] if a["kind"] == "target")
    goal = dict(kind="judge", goal=dict(op="atom", id=target), premises=None)
    direct = core.formula(path, goal)
    with pytest.raises(NeedReply) as need:
        core.ask(path, "결국 어떻게 돼?", formulator=ScriptedReader([], "agent"))
    req = request_data(need.value.request)
    assert req["schema"] == ASK_SCHEMA and req["attempt"] == 1
    reader = ScriptedReader([goal], "agent", req["request_id"])
    asked = core.ask(path, "결국 어떻게 돼?", formulator=reader)
    for key in ("status", "on", "off", "changed", "formulation", "formulation_text"):
        assert asked[key] == direct[key]
    found = core.condition(path, target)
    assert found["formulation"]["kind"] == "condition" and found["status"] == "answered"


def test_wrong_formulation_is_sent_back_with_the_reasons(tmp_path):
    path = build(tmp_path, "pottery_fee")
    bad = dict(kind="judge", goal=dict(op="atom", id="nothing_here"), premises=None)
    with pytest.raises(NeedReply) as need:
        core.ask(path, "물어봄", formulator=ScriptedReader([], "agent"))
    first = request_data(need.value.request)["request_id"]
    with pytest.raises(NeedReply) as need:
        core.ask(path, "물어봄", formulator=ScriptedReader([bad], "agent", first))
    again = need.value.request
    assert again.attempt == 2 and any("nothing_here" in e for e in again.errors)
    assert not need.value.stale and request_data(again)["request_id"] != first


def ask_for_read(path, msg, given=(), answering=None):
    with pytest.raises(NeedReply) as need:
        core.add_message(path, **msg, reader=ScriptedReader(given, "agent", answering))
    return need.value


def test_reply_made_for_an_older_context_is_not_used(tmp_path):
    """답을 만드는 사이에 다른 메시지가 들어가면, 옛 답을 쓰지 않고 새 요청을 돌려준다."""
    messages, _ = demo_input("table_instruction")
    answers = replies("table_instruction")
    path = tmp_path / "d.sqlite"
    core.create(path, "d")
    second = ask_for_read(path, messages[1])  # 첫 메시지가 들어가기 전의 문맥
    first = request_data(ask_for_read(path, messages[0]).request)["request_id"]
    reader = ScriptedReader([answers[0]], "agent", first)
    assert core.add_message(path, **messages[0], reader=reader)["status"] == "processed"
    before = dump(path)
    old = request_data(second.request)["request_id"]
    late = ask_for_read(path, messages[1], [answers[1]], old)
    assert late.stale and late.request.attempt == 1 and dump(path) == before
    fresh = request_data(late.request)["request_id"]
    assert fresh != old
    reader = ScriptedReader([answers[1]], "agent", fresh)
    assert core.add_message(path, **messages[1], reader=reader)["status"] == "processed"


def test_replies_must_match_the_attempt_they_answer(tmp_path):
    """지문 없이 낸 답, 앞 답을 빼고 고친 답만 낸 것은 쓰지 않는다."""
    messages, _ = demo_input("table_instruction")
    answer = replies("table_instruction")[0]
    path = tmp_path / "d.sqlite"
    core.create(path, "d")
    before = dump(path)
    first = request_data(ask_for_read(path, messages[0]).request)["request_id"]
    assert ask_for_read(path, messages[0], [answer]).stale
    second = request_data(ask_for_read(path, messages[0], ["{}"], first).request)
    assert second["attempt"] == 2
    only_fixed = ask_for_read(path, messages[0], [answer], second["request_id"])
    assert only_fixed.stale and only_fixed.request.attempt == 1 and dump(path) == before
    reader = ScriptedReader(["{}", answer], "agent", second["request_id"])
    assert core.add_message(path, **messages[0], reader=reader)["status"] == "processed"
