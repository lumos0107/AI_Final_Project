import pytest
from test_app_api import NoReader
from test_mcp_server import feed, replies, session
from test_reason_lean import needs_lean
from test_stage_seven_criteria import NAMES
from test_stage_two_demos import demo_input

from src.app.api import Api


@needs_lean
@pytest.mark.parametrize("name", NAMES)
def test_mcp_messages_premises_and_judgment_match_app(tmp_path, name):
    folder = tmp_path / "app"
    folder.mkdir()
    api = Api(folder, reader_factory=NoReader())
    loaded = api.load_demo(name)
    assert loaded["created"]
    # 비교 제외 목록은 []이다. 앱이 정한 대화 이름을 MCP에서도 쓴다.
    dialogue = loaded["name"]

    async def steps(client, call):
        made = await call("create_dialogue", dialogue=dialogue)
        assert made["last_seq"] == 0
        answers = replies(name)
        rows = await feed(call, name, dialogue, answers)
        assert list(answers) == []
        assert [row["status"] for row in rows] == ["processed"] * len(rows)
        messages = await call("get_messages", dialogue=dialogue)
        active = await call("get_active_premises", dialogue=dialogue)
        judged = await call("judge_dialogue", dialogue=dialogue)
        return messages, active, judged

    messages, active, judged = session(tmp_path / "mcp", steps)
    view = api.view(dialogue)
    expected = api.judge(dialogue)
    assert messages == view["messages"]
    assert active == view["active"]
    assert expected["status"] == "answered"
    assert expected["lean"]["status"] == "passed" and expected["lean"]["claims"]
    for mode in ("on", "off"):
        judgments = expected[mode]["judgments"]
        assert judgments and all("evidence" in result for result in judgments.values())
    assert judged == expected


@needs_lean
def test_mcp_conflict_before_correction_matches_app(tmp_path):
    # 대화가 끝나면 충돌이 이미 풀리므로 지시와 어긋난 답변까지만 넣는다.
    name = "table_instruction"
    messages, reader = demo_input(name)
    folder = tmp_path / "app"
    folder.mkdir()
    api = Api(folder, reader_factory=lambda: reader)
    assert api.create(name)["last_seq"] == 0
    for message in messages[:2]:
        row = api.add_message(name, message["speaker"], message["role"], message["text"])
        assert row["status"] == "processed"

    async def steps(client, call):
        made = await call("create_dialogue", dialogue=name)
        assert made["last_seq"] == 0
        answers = replies(name)
        for message in messages[:2]:
            args = dict(dialogue=name, **message, model="fixture")
            request = await call("add_message", **args)
            assert request["status"] == "need_read"
            row = await call(
                "add_message", **args, request_id=request["request_id"], reads=[next(answers)]
            )
            assert row["status"] == "processed"
        return await call("judge_dialogue", dialogue=name)

    judged = session(tmp_path / "mcp", steps)
    expected = api.judge(name)
    assert expected["status"] == "answered" and expected["lean"]["status"] == "passed"
    for mode in ("on", "off"):
        assert expected[mode]["status"] == "conflict"
        assert expected[mode]["conflict"]["evidence"] == ["m1", "m2"]
    assert judged == expected
