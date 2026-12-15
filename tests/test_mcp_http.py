"""MCP 서버를 인터넷에 여는 길(--http)을 확인한다. 열쇠로 막고, 사람마다 대화가 따로다."""

import json
import socket
import threading
import time

import anyio
import httpx2
import pytest
import uvicorn
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.shared._httpx_utils import create_mcp_http_client
from test_mcp_server import TOOLS, replies
from test_stage_two_demos import demo_input

from src.dialogue.db import InputError
from src.mcp_server.http import PATH, http_app, read_users, user_of
from src.mcp_server.server import make_server

USERS = dict(first="k" * 32, second="q" * 32)


@pytest.fixture
def address(tmp_path):
    """서버를 빈 포트에 띄우고 주소를 준다."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    app = http_app(make_server(tmp_path, users=USERS))
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    assert server.started
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(10)


def as_user(address, key, steps):
    """그 열쇠로 연결해 steps(call)를 돌린다."""

    async def main():
        http = create_mcp_http_client(headers={"Authorization": f"Bearer {key}"})
        async with http, Client(streamable_http_client(address + PATH, http_client=http)) as client:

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


def test_users_are_read_one_per_line_and_bad_lines_are_refused():
    assert read_users(f"# 팀\nfirst={'k' * 32}\n\n second = {'q' * 32} \n") == USERS
    for bad in ("", "first", "first=short", f"한글={'k' * 32}", f"a={'k' * 32}\na={'q' * 32}"):
        with pytest.raises(InputError):
            read_users(bad)
    with pytest.raises(InputError):
        read_users(f"a={'k' * 32}\nb={'k' * 32}")  # 같은 열쇠를 두 사람이 쓰면 안 된다


def test_key_names_its_owner():
    assert user_of({"authorization": f"Bearer {'q' * 32}"}, USERS) == "second"
    assert user_of({"authorization": f"bearer {'k' * 32}"}, USERS) == "first"
    for headers in (None, {}, {"authorization": "k" * 32}, {"authorization": "Bearer nope"}):
        assert user_of(headers, USERS) is None


def test_requests_without_the_key_stop_before_the_server(address):
    assert httpx2.get(address + "/healthz").json() == dict(status="ok")
    body = dict(jsonrpc="2.0", id=1, method="tools/list")
    for headers in ({}, {"Authorization": "Bearer wrong-key-wrong-key-wrong-key"}):
        answer = httpx2.post(address + PATH, json=body, headers=headers)
        assert answer.status_code == 401 and "error" in answer.json()


def test_each_user_reads_and_keeps_their_own_dialogues(address, tmp_path):
    """한 사람이 넣은 대화는 다른 사람의 목록에 없고, 같은 이름으로 따로 만들 수 있다."""
    messages, _ = demo_input("table_instruction")
    answers = list(replies("table_instruction"))

    async def first(client, call):
        tools = await client.list_tools()
        await call("create_dialogue", dialogue="work")
        asked = await call("add_message", dialogue="work", **messages[0])
        done = await call(
            "add_message",
            dialogue="work",
            **messages[0],
            reads=[answers[0]],
            request_id=asked["request_id"],
        )
        return {t.name for t in tools.tools}, asked["status"], done["status"]

    async def second(client, call):
        before = await call("list_dialogues")
        theirs = await call("get_messages", dialogue="work")
        made = await call("create_dialogue", dialogue="work")
        return before, theirs, made, await call("list_dialogues")

    async def listed(client, call):
        return await call("list_dialogues")

    assert as_user(address, USERS["first"], first) == (TOOLS, "need_read", "processed")
    before, theirs, made, after = as_user(address, USERS["second"], second)
    assert before == [] and "error" in theirs
    assert made["last_seq"] == 0 and [d["last_seq"] for d in after] == [0]
    assert [d["last_seq"] for d in as_user(address, USERS["first"], listed)] == [1]
    assert sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*.sqlite")) == [
        "first/work.sqlite",
        "second/work.sqlite",
    ]
