"""앱의 Claude Code 연결(6-27, 6-28). 실제 호출 시험은 CLAUDE_CODE_LIVE=1일 때만 돈다."""

import json
import os
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest
from test_stage_two_demos import demo_input

from src.app import claude_code
from src.app.claude_code import ClaudeCodeReader, prompt_text
from src.dialogue.readers import CallFailure, Request
from src.interface import core
from src.reason.ask import AskRequest

live = pytest.mark.skipif(os.environ.get("CLAUDE_CODE_LIVE") != "1", reason="실제 호출")


def done(stdout, stderr=""):
    return SimpleNamespace(stdout=stdout, stderr=stderr, returncode=0)


def envelope(value, **more):
    data = dict(type="result", subtype="success", is_error=False, structured_output=value)
    data["modelUsage"] = {"claude-test": {}}
    return json.dumps(data | more)


def test_status_reads_only_the_login_flag():
    seen = []

    def runner(args, **kw):
        seen.append(args)
        return done(json.dumps(dict(loggedIn=True, email="someone@example.com")))

    assert claude_code.status(runner) == dict(installed=True, logged_in=True)
    assert seen == [["claude", "auth", "status", "--json"]]
    assert claude_code.status(lambda a, **k: done("not json"))["logged_in"] is False
    assert claude_code.status(lambda a, **k: done("[1]"))["logged_in"] is False


def test_login_opens_the_login_command_in_a_new_window():
    calls = []
    claude_code.start_login(lambda args, **kw: calls.append((args, kw)))
    assert calls[0][0] == ["claude", "auth", "login"]


def test_reader_sends_schema_and_system_prompt_and_returns_structured_output():
    seen = {}

    def runner(args, *, stdin, timeout, cwd):
        prompt = args[args.index("--system-prompt-file") + 1]
        seen.update(args=args, stdin=stdin, cwd=cwd, prompt=open(prompt, encoding="utf-8").read())
        return done(envelope({"kind": "none", "goal": None, "premises": None}))

    req = AskRequest({"request": "물음", "atoms": [], "premises": []})
    reply = ClaudeCodeReader(runner=runner).read(req)
    assert json.loads(reply.raw) == {"kind": "none", "goal": None, "premises": None}
    assert reply.model == "claude-test"
    args = seen["args"]
    assert json.loads(args[args.index("--json-schema") + 1]) == req.schema
    assert seen["prompt"] == req.messages()[0]["content"]
    # npm 설치의 claude.cmd는 cmd.exe를 거치므로 인자에 줄바꿈이나 %가 있으면 안 된다.
    assert not any("\n" in a or "%" in a for a in args)
    assert args[args.index("--tools") + 1] == "" and "--no-session-persistence" in args
    assert json.loads(seen["stdin"])["request"] == "물음"
    assert not os.path.exists(seen["cwd"])  # 빈 임시 폴더에서 돌리고 지운다


def test_retry_prompt_carries_previous_answer_and_errors():
    req = Request({"message": {"id": "m1"}}, 2, '{"items":[]}', [{"path": "x", "reason": "y"}])
    text = prompt_text(req.messages())
    assert "앞에서 보낸 답:" in text and '{"items":[]}' in text and "앞 답에 대한 안내:" in text


@pytest.mark.parametrize(
    "result",
    [
        done("", "Not logged in"),
        done(envelope(None)),
        done(envelope({"a": 1}, is_error=True, result="Invalid API key")),
    ],
)
def test_failures_become_call_failures(result):
    with pytest.raises(CallFailure):
        ClaudeCodeReader(runner=lambda *a, **k: result).read(AskRequest({}))


def test_run_returns_output_and_exit_code():
    code = "import sys; print(sys.stdin.read().upper()); sys.exit(3)"
    done = claude_code.run([sys.executable, "-c", code], stdin="abc", timeout=30)
    assert (done.stdout.strip(), done.returncode) == ("ABC", 3)


def test_timeout_also_stops_a_child_that_holds_the_output():
    """명령 아래에서 뜬 프로세스가 출력을 쥐고 있어도, 시간 제한이 지나면 곧 끝난다."""
    child = "import time; time.sleep(120)"
    parent = f"import subprocess, sys; subprocess.run([sys.executable, '-c', {child!r}])"
    started = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        claude_code.run([sys.executable, "-c", parent], stdin="", timeout=2)
    assert time.monotonic() - started < 30


def test_timeout_is_a_call_failure():
    def runner(*a, **k):
        raise subprocess.TimeoutExpired("claude", 1)

    with pytest.raises(CallFailure):
        ClaudeCodeReader(runner=runner).read(AskRequest({}))


@live
def test_live_claude_code_reads_a_demo_message(tmp_path):
    messages, _ = demo_input("table_instruction")
    path = tmp_path / "live.sqlite"
    core.create(path, "live")
    row = core.add_message(path, **messages[0], reader=ClaudeCodeReader())
    assert row["status"] == "processed", row["failure"]
    assert core.messages(path)[0]["sentences"]
