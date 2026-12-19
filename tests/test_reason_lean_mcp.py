"""Lean 검증을 MCP 서버에 맡기는 실행기(McpLean)를 시험용 서버로 확인한다."""

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_app_api import NoReader
from test_mcp_server import feed, replies, session
from test_reason_lean import atom, needs_lean, op

from src.app.api import Api
from src.dialogue.readers import Reply
from src.interface import core
from src.reason.lean import Claim, lean_source, read_outcomes, run_lean
from src.reason.lean_mcp import NO_ERROR_SHOWN, McpLean, json_lines

FAKE = (sys.executable, str(Path(__file__).parent / "data" / "fake_lean_mcp.py"))
CLAIMS = [Claim("cx", "follows", (), goal=atom("a"))]
live = pytest.mark.skipif(os.environ.get("LEAN_MCP_LIVE") != "1", reason="실제 호출")


def never(source, timeout):
    raise AssertionError("직접 실행으로 돌아가면 안 됩니다")


@pytest.fixture
def lean():
    runner = McpLean(command=FAKE, fallback=never)
    yield runner
    runner.close()


def statuses(output):
    source, spans = lean_source(CLAIMS)
    return [(o.name, o.status, o.assignment) for o in read_outcomes(CLAIMS, spans, output)]


def test_diagnostics_become_the_lines_lean_prints():
    found = "The prover found a counterexample, consider the following assignment:\na = false\n"
    text = json_lines(
        [
            dict(severity="info", message='"checked to the end"', line=9, column=1),
            dict(severity="error", message=found, line=6, column=24),
            dict(severity="info", message='"4.36.0"', line=3, column=1),
        ]
    )
    assert [line[:25] for line in text.splitlines()] == [
        '{"severity": "information',
        '{"severity": "error", "da',
        '{"severity": "information',
    ]
    assert '"pos": {"line": 6, "column": 23}' in text
    assert statuses(text) == [("cx", "counterexample", {"a": False})]


def test_source_is_checked_through_the_server_on_one_connection(lean):
    source, _ = lean_source(CLAIMS)
    assert statuses(lean(source)) == [("cx", "counterexample", {"a": False})]
    serving = lean._serving
    assert statuses(lean(source)) == [("cx", "counterexample", {"a": False})]
    assert lean._serving is serving and lean.broken is None


def test_timeout_returns_none_and_the_next_call_reconnects(lean):
    source, _ = lean_source(CLAIMS)
    assert lean(source + "\n-- SLOW", timeout=2) is None
    assert statuses(lean(source)) == [("cx", "counterexample", {"a": False})]
    assert lean.broken is None


def test_failure_without_an_error_diagnostic_is_not_read_as_proved(lean):
    """서버가 실패로 표시했는데 오류 진단이 없으면 통과가 아니라 검증 오류다."""
    source, spans = lean_source(CLAIMS)
    outcomes = read_outcomes(CLAIMS, spans, lean(source + "\n-- FAILED_WITHOUT_ERROR"))
    assert [(o.status, o.message) for o in outcomes] == [("error", NO_ERROR_SHOWN)]
    assert lean.broken is None


def test_server_gets_only_the_chosen_environment(lean, monkeypatch):
    """키가 든 환경 변수는 바깥 패키지에 넘어가지 않고, 진단 글은 자르지 않게 띄운다."""
    monkeypatch.setenv("SOME_SERVICE_API_KEY", "secret")
    monkeypatch.setenv("ELAN_HOME", "somewhere")
    output = lean("-- ENVIRONMENT")
    seen = json.loads(json.loads(output.splitlines()[0])["data"])
    assert "SOME_SERVICE_API_KEY" not in seen["names"] and seen["limit"] == "0"
    assert {"PATH", "ELAN_HOME", "LEAN_PROJECT_PATH", "LEAN_MCP_DISABLED_TOOLS"} <= set(
        seen["names"]
    )


def test_close_waits_for_a_connection_dropped_after_a_timeout():
    runner = McpLean(command=FAKE, fallback=never)
    source, _ = lean_source(CLAIMS)
    assert runner(source + "\n-- SLOW", timeout=2) is None
    assert statuses(runner(source)) == [("cx", "counterexample", {"a": False})]
    dropped = list(runner._closing)
    runner.close()
    assert len(dropped) == 2 and all(closed.is_set() for closed in dropped)


def test_timeout_reported_by_the_server_returns_none(lean):
    source, _ = lean_source(CLAIMS)
    assert lean(source + "\n-- TIMED_OUT") is None
    assert lean.broken is None


@pytest.mark.parametrize(
    ("command", "mark"),
    [(("no-such-lean-mcp-command",), ""), (FAKE, "\n-- BROKEN")],
    ids=["cannot-start", "tool-error"],
)
def test_falls_back_to_direct_run_and_stays_there(command, mark, capsys):
    calls = []

    def direct(source, timeout):
        calls.append(timeout)
        return "direct"

    runner = McpLean(command=command, fallback=direct)
    try:
        assert runner("code" + mark, 7) == "direct"
        assert runner("code", 8) == "direct"
        assert runner._loop is None  # 직접 실행으로 바꿀 때 연결과 스레드를 닫는다
    finally:
        runner.close()
    assert calls == [7, 8] and runner.broken
    assert capsys.readouterr().err.count("Lean을 직접 실행합니다") == 1


def test_close_before_any_call_does_nothing():
    McpLean(command=FAKE).close()


def test_runner_is_chosen_by_name():
    assert core.lean_runner("direct") is run_lean
    assert isinstance(core.lean_runner("mcp"), McpLean)


@pytest.mark.parametrize(("options", "kind"), [((), "mcp"), (("--lean", "direct"), "direct")])
def test_mcp_server_uses_lean_mcp_unless_told_otherwise(tmp_path, monkeypatch, options, kind):
    from src.mcp_server import __main__ as entry

    chosen = []
    monkeypatch.setattr(entry, "lean_runner", lambda name: chosen.append(name) or name)
    monkeypatch.setattr(entry, "make_server", lambda *args, **kwargs: SimpleNamespace(run=int))
    entry.main(["--dir", str(tmp_path), *options])
    assert chosen == [kind]


def test_app_hands_its_runner_to_every_check(tmp_path):
    sources = []

    def timed_out(source, timeout=None):
        sources.append(source)
        return None

    class Formulator:
        options = {}

        def read(self, req):
            return Reply(json.dumps(goal), "fixture")

    api = Api(tmp_path, reader_factory=NoReader(), lean=timed_out)
    api.load_demo("pottery_fee")
    name = "demo-pottery-fee"
    atoms = api.view(name)["active"]["atoms"]
    target = next(a["id"] for a in atoms if a["kind"] == "target")
    goal = dict(kind="judge", goal=dict(op="atom", id=target), premises=None)
    judged = api.judge(name)
    assert judged["status"] == "verification_failed" and "on" not in judged
    assert all("시간" in error for t in judged["tries"] for error in t["errors"])
    # 길마다 따로 센다. 한 길이라도 고른 실행기를 안 쓰면 잡힌다.
    api._reader_factory = Formulator
    for check in (
        lambda: api.judge(name),
        lambda: api.formula(name, json.dumps(goal)),
        lambda: api.condition(name, target),
        lambda: api.ask(name, "결국 어떻게 돼?"),
    ):
        before = len(sources)
        check()
        assert len(sources) > before


@live
@needs_lean
def test_our_server_gives_the_same_judgment_through_either_runner(tmp_path, capfd):
    def judged_with(kind):
        answers = replies("pottery_fee")

        async def steps(client, call):
            await call("create_dialogue", dialogue="pottery_fee")
            await feed(call, "pottery_fee", "pottery_fee", answers)
            return await call("judge_dialogue", dialogue="pottery_fee")

        return session(tmp_path / kind, steps, "--lean", kind)

    direct, through_server = judged_with("direct"), judged_with("mcp")
    assert direct == through_server
    assert through_server["lean"]["status"] == "passed"
    assert (
        "직접 실행합니다" not in capfd.readouterr().err
    )  # 서버 안에서 직접 실행으로 돌아가지 않았다


@live
@needs_lean
def test_real_server_agrees_with_direct_run():
    claims = [
        Claim("ok", "follows", (atom("a"),), goal=atom("a")),
        Claim("cx", "follows", (), goal=op("and", atom("a"), atom("at"))),
        Claim("bad", "holds", (atom("a"),), values=dict(a=False)),
        Claim("clash", "clash", (atom("a"), op("not", atom("a")))),
    ]
    source, spans = lean_source(claims)
    runner = McpLean(fallback=never)
    try:
        through_server = read_outcomes(claims, spans, runner(source))
    finally:
        runner.close()
    assert through_server == read_outcomes(claims, spans, run_lean(source))
    assert [o.status for o in through_server] == ["proved", "counterexample", "refuted", "proved"]
