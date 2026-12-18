"""이 PC의 Claude Code로 메시지를 읽고 식을 세운다. API 키, 비밀번호, 토큰을 다루지 않는다.

로그인은 Claude Code가 브라우저의 승인 페이지로 한다. 앱은 로그인 명령을 띄우고 상태만 확인한다.
"""

import json
import os
import shutil
import signal
import subprocess
import tempfile
from contextlib import suppress
from pathlib import Path

from src.dialogue.db import encode
from src.dialogue.readers import SCHEMA as READ_SCHEMA
from src.dialogue.readers import CallFailure, Reply

TIMEOUT = 600
INSTALL = "https://docs.claude.com/ko/docs/claude-code/setup"


def claude_path():
    return shutil.which("claude")


def stop_tree(process):
    """명령과 그 아래에서 뜬 프로세스를 함께 끝낸다.

    명령만 끝내면 그 아래 프로세스가 출력 통로를 쥔 채 남아, 출력을 기다리는 쪽이 끝나지 않는다.
    """
    if os.name == "nt":
        killer = ["taskkill", "/T", "/F", "/PID", str(process.pid)]
        subprocess.run(killer, capture_output=True, check=False)
    else:
        with suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)


def run(args, *, stdin=None, timeout=60, cwd=None):
    """명령을 돌려 출력을 받는다. 시간이 지나면 아래 프로세스까지 끝내고 TimeoutExpired를 낸다."""
    process = subprocess.Popen(
        args,
        stdin=None if stdin is None else subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=cwd,
        start_new_session=os.name != "nt",
    )
    try:
        stdout, stderr = process.communicate(stdin, timeout=timeout)
    except BaseException:
        stop_tree(process)
        with suppress(subprocess.TimeoutExpired):
            process.communicate(timeout=10)
        raise
    return subprocess.CompletedProcess(args, process.returncode, stdout, stderr)


def status(runner=run):
    """설치와 로그인 상태. 계정 정보(이메일 등)는 꺼내지 않는다."""
    path = claude_path() if runner is run else "claude"
    if path is None:
        return dict(installed=False, logged_in=False, install=INSTALL)
    try:
        done = runner([path, "auth", "status", "--json"], timeout=30)
        found = json.loads(done.stdout or "{}")
        logged_in = isinstance(found, dict) and found.get("loggedIn") is True
    except OSError, ValueError, subprocess.TimeoutExpired:
        logged_in = False
    return dict(installed=True, logged_in=logged_in)


def start_login(popen=subprocess.Popen):
    """Claude Code의 로그인 명령을 새 창에서 띄운다. 그 명령이 브라우저의 승인 페이지를 연다.

    코드 붙여 넣기를 요구하는 경우에도 쓸 수 있게 새 콘솔 창을 연다.
    """
    path = claude_path() if popen is subprocess.Popen else "claude"
    if path is None:
        raise CallFailure("Claude Code가 설치되어 있지 않습니다")
    flags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    popen([path, "auth", "login"], creationflags=flags)


def prompt_text(messages):
    """시스템 지시문 뒤의 대화를 한 번에 보낼 글로 만든다. 다시 시도면 앞 답과 오류를 붙인다."""
    parts = []
    for message in messages[1:]:
        if message["role"] == "assistant":
            parts.append("앞에서 보낸 답:\n" + message["content"])
        elif parts:
            parts.append("앞 답에 대한 안내:\n" + message["content"])
        else:
            parts.append(message["content"])
    return "\n\n".join(parts)


class ClaudeCodeReader:
    """메시지 읽기와 식 세우기에 같이 쓰는 어댑터. 다른 어댑터와 같은 검사와 LLM 기록을 거친다."""

    def __init__(self, model=None, runner=run):
        self.model = model or "claude-code"
        self.options = {}
        self.chosen = model
        self.runner = runner

    def read(self, req):
        messages = req.messages()
        schema = getattr(req, "schema", READ_SCHEMA)
        path = claude_path() if self.runner is run else "claude"
        if path is None:
            raise CallFailure("Claude Code가 설치되어 있지 않습니다")
        args = [
            path,
            "-p",
            "--output-format",
            "json",
            "--json-schema",
            encode(schema),
            "--system-prompt-file",
            None,
            "--tools",
            "",
            "--strict-mcp-config",
            "--setting-sources",
            "project",
            "--no-session-persistence",
        ]
        if self.chosen:
            args += ["--model", self.chosen]
        with tempfile.TemporaryDirectory() as empty:
            # 지시문은 여러 줄이라 파일로 넘긴다. npm 설치의 claude.cmd는 cmd.exe를 거쳐
            # 인자 안의 줄바꿈에서 명령이 끊기기 때문이다.
            prompt = Path(empty, "system.txt")
            prompt.write_text(messages[0]["content"], encoding="utf-8")
            args[args.index("--system-prompt-file") + 1] = str(prompt)
            # 빈 폴더에서 돌려 이 PC의 프로젝트 설정과 지침 파일을 읽지 않게 한다.
            try:
                done = self.runner(args, stdin=prompt_text(messages), timeout=TIMEOUT, cwd=empty)
            except subprocess.TimeoutExpired:
                raise CallFailure("Claude Code 응답 시간이 지났습니다") from None
            except OSError as error:
                raise CallFailure(f"Claude Code를 실행하지 못했습니다: {error}") from None
        try:
            envelope = json.loads(done.stdout)
        except ValueError:
            first = (done.stderr or done.stdout or "").strip().splitlines()[:1]
            raise CallFailure("Claude Code 응답을 읽지 못했습니다: " + "".join(first)) from None
        if envelope.get("is_error") or envelope.get("subtype") != "success":
            reason = envelope.get("result") or envelope.get("subtype") or "알 수 없는 오류"
            raise CallFailure(f"Claude Code가 답하지 못했습니다: {reason}")
        value = envelope.get("structured_output")
        if value is None:
            raise CallFailure("Claude Code가 정해진 형식의 답을 내지 않았습니다")
        used = list(envelope.get("modelUsage") or {}) or [self.model]
        return Reply(encode(value), used[0])
