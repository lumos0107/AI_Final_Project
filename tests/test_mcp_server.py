"""MCP 서버(6-11 ~ 6-14)를 실제 stdio 연결로 불러, 에이전트가 읽고 제출하는 흐름을 확인한다."""

import json
import sys

import anyio
from mcp import Client, StdioServerParameters
from test_reason_lean import needs_lean
from test_stage_two_demos import demo_input

from src.dialogue.readers import ROOT
from src.interface import core
from src.interface.scripted import ScriptedReader

TOOLS = {
    "list_dialogues",
    "create_dialogue",
    "add_message",
    "get_messages",
    "get_active_premises",
    "judge_dialogue",
    "ask",
    "check_formula",
    "find_condition",
}


def session(folder, steps, *options):
    """서버를 띄우고 steps(client)를 돌린다. 도구 결과는 구조화된 값으로 꺼낸다."""

    async def main():
        # 시험은 lean-lsp-mcp를 내려받지 않도록, 따로 고르지 않으면 Lean을 직접 실행한다.
        lean = () if "--lean" in options else ("--lean", "direct")
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "src.mcp_server", "--dir", str(folder), *lean, *options],
        )
        async with Client(params) as client:

            async def call(name, **args):
                result = await client.call_tool(name, args)
                text = "".join(getattr(c, "text", "") for c in result.content)
                if result.is_error:
                    return dict(error=text)
                value = result.structured_content
                if value is None:
                    return json.loads(text)
                return value.get("result", value) if isinstance(value, dict) else value

            return await steps(client, call)

    return anyio.run(main)


def replies(name):
    return iter(json.loads((ROOT / "fixtures" / f"{name}_reads_v1.json").read_text("utf-8")))


async def feed(call, name, dialogue, answers):
    """에이전트처럼: 넣기 → need_read면 읽은 JSON을 reads에 더해 다시 부르기."""
    messages, _ = demo_input(name)
    rows = []
    for msg in messages:
        reads, answering = [], None
        while True:
            row = await call(
                "add_message",
                dialogue=dialogue,
                **msg,
                reads=reads,
                request_id=answering,
                model="fixture",
            )
            if row.get("status") != "need_read":
                break
            answering = row["request_id"]
            assert row["attempt"] == len(reads) + 1 and not row["stale"]
            assert row["input"]["message"]["text"] == msg["text"]
            assert row["schema"]["type"] == "object" and row["instructions"]
            reads.append(next(answers))
        rows.append(row)
    return rows


def build_with_core(tmp_path, name):
    messages, reader = demo_input(name)
    path = tmp_path / "core.sqlite"
    core.create(path, name)
    for msg in messages:
        core.add_message(path, **msg, reader=reader)
    return path


def test_tools_are_listed_with_descriptions(tmp_path):
    (tmp_path / "junk.sqlite").write_text("DB가 아닌 파일", encoding="utf-8")

    async def steps(client, call):
        listed = await client.list_tools()
        await call("create_dialogue", dialogue="d1")
        found = await call("list_dialogues")
        return {t.name: t.description for t in listed.tools}, client.instructions, found

    tools, guide, found = session(tmp_path, steps)
    assert set(tools) == TOOLS and all(tools.values())
    assert "need_read" in guide
    assert [d["dialogue_id"] for d in found] == ["d1"]  # 읽을 수 없는 파일은 건너뜀


def test_listed_name_opens_a_file_whose_inner_id_differs(tmp_path):
    core.create(tmp_path / "inner.sqlite", "inner")
    (tmp_path / "inner.sqlite").rename(tmp_path / "renamed.sqlite")

    async def steps(client, call):
        listed = await call("list_dialogues")
        opened = await call("get_messages", dialogue=listed[0]["name"])
        by_inner_id = await call("get_messages", dialogue=listed[0]["dialogue_id"])
        return listed, opened, by_inner_id

    listed, opened, by_inner_id = session(tmp_path, steps)
    assert [(d["name"], d["dialogue_id"]) for d in listed] == [("renamed", "inner")]
    assert opened == [] and "error" in by_inner_id


def test_agent_reads_each_message_and_gets_the_same_db_as_the_app(tmp_path):
    folder = tmp_path / "dialogues"
    answers = replies("table_instruction")

    async def steps(client, call):
        made = await call("create_dialogue", dialogue="table_instruction")
        again = await call("create_dialogue", dialogue="table_instruction")
        bad = await call("create_dialogue", dialogue="../escape")
        rows = await feed(call, "table_instruction", "table_instruction", answers)
        listed = await call("list_dialogues")
        shown = await call("get_messages", dialogue="table_instruction", from_seq=4)
        active = await call("get_active_premises", dialogue="table_instruction")
        missing = await call("get_active_premises", dialogue="none")
        return made, again, bad, rows, listed, shown, active, missing

    made, again, bad, rows, listed, shown, active, missing = session(folder, steps)
    assert made["last_seq"] == 0 and "error" in again and "error" in bad
    assert [r["status"] for r in rows] == ["processed"] * 5
    assert listed == [
        dict(
            name="table_instruction",
            dialogue_id="table_instruction",
            last_seq=5,
            people=listed[0]["people"],
            processed=5,
            failed=0,
        )
    ]
    assert [m["id"] for m in shown] == ["m4", "m5"]
    same = build_with_core(tmp_path, "table_instruction")
    mine = folder / "table_instruction.sqlite"
    assert core.messages(mine) == core.messages(same)
    assert active == core.active(same)
    assert "create_dialogue" in missing["error"]


def test_reads_made_before_another_message_came_in_are_sent_back(tmp_path):
    """읽는 사이에 앱이 같은 대화에 메시지를 넣으면, 옛 읽기를 쓰지 않고 새 요청을 준다."""
    messages, _ = demo_input("table_instruction")
    answers = list(replies("table_instruction"))
    core.create(tmp_path / "d.sqlite", "d")

    async def steps(client, call):
        second = dict(dialogue="d", **messages[1], model="fixture")
        asked = await call("add_message", **second)
        from_app = ScriptedReader(
            [answers[0]],
            "fixture",
            (await call("add_message", dialogue="d", **messages[0]))["request_id"],
        )
        core.add_message(tmp_path / "d.sqlite", **messages[0], reader=from_app)
        late = await call(
            "add_message", **second, reads=[answers[1]], request_id=asked["request_id"]
        )
        seen = await call("get_messages", dialogue="d")
        done = await call(
            "add_message", **second, reads=[answers[1]], request_id=late["request_id"]
        )
        return asked, late, seen, done

    asked, late, seen, done = session(tmp_path, steps)
    assert asked["status"] == "need_read" and not asked["stale"]
    assert late["status"] == "need_read" and late["stale"] and late["attempt"] == 1
    assert late["request_id"] != asked["request_id"] and [m["id"] for m in seen] == ["m1"]
    assert late["input"]["message"]["text"] == messages[1]["text"]
    assert done["status"] == "processed" and done["message"] == "m2"


@needs_lean
def test_agent_formulates_a_request_and_gets_the_same_answer_as_direct_formula(tmp_path):
    folder = tmp_path / "dialogues"
    answers = replies("pottery_fee")

    async def steps(client, call):
        await call("create_dialogue", dialogue="pottery_fee")
        await feed(call, "pottery_fee", "pottery_fee", answers)
        atoms = (await call("get_active_premises", dialogue="pottery_fee"))["atoms"]
        target = next(a["id"] for a in atoms if a["kind"] == "target")
        goal = dict(kind="judge", goal=dict(op="atom", id=target), premises=None)
        first = await call("ask", dialogue="pottery_fee", request="결국 어떻게 돼?")
        wrong = dict(kind="judge", goal=dict(op="atom", id="nope"), premises=None)
        ask = dict(dialogue="pottery_fee", request="결국 어떻게 돼?")
        retry = await call("ask", **ask, formulations=[wrong], request_id=first["request_id"])
        only_fixed = await call("ask", **ask, formulations=[goal], request_id=retry["request_id"])
        asked = await call("ask", **ask, formulations=[wrong, goal], request_id=retry["request_id"])
        direct = await call("check_formula", dialogue="pottery_fee", formulation=goal)
        judged = await call("judge_dialogue", dialogue="pottery_fee")
        found = await call("find_condition", dialogue="pottery_fee", atom=target)
        return first, retry, only_fixed, asked, direct, judged, found

    first, retry, only_fixed, asked, direct, judged, found = session(folder, steps)
    assert first["status"] == "need_formulation" and first["attempt"] == 1
    assert {"request", "atoms", "premises"} <= set(first["input"])
    assert retry["status"] == "need_formulation" and retry["attempt"] == 2
    assert any("nope" in m["content"] for m in retry["retry"])
    assert only_fixed["status"] == "need_formulation" and only_fixed["stale"]
    assert only_fixed["attempt"] == 1 and only_fixed["request_id"] == first["request_id"]
    assert asked["status"] == "answered" and asked["formulation_text"]
    for key in ("on", "off", "changed", "formulation"):
        assert asked[key] == direct[key]
    assert "source" not in asked["lean"] and asked["lean"]["status"] == "passed"
    assert judged["status"] == "answered" and judged["lean"]["status"] == "passed"
    assert found["formulation"]["kind"] == "condition"
