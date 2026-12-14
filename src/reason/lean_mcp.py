"""Lean 검증을 lean-lsp-mcp(MCP 서버)에 맡기는 실행기. 쓰지 못하면 직접 실행으로 돌아간다.

run_lean과 같은 꼴로 부른다. 서버가 돌려준 진단을 `lean --json` 출력과 같은 줄로 바꿔
돌려주므로, 결과를 읽는 쪽(read_outcomes)은 어느 길로 왔는지 몰라도 된다.
"""

import asyncio
import atexit
import json
import os
import sys
import threading
from concurrent.futures import Future
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import Client, StdioServerParameters

from src.reason.lean import TIMEOUT, TOOLCHAIN, run_lean

COMMAND = ("uvx", "lean-lsp-mcp==0.33.0")
TOOL = "lean_run_code"
# 질의를 바깥 검색 서버로 보내는 도구는 끈다. 검증할 식이 PC 밖으로 나가지 않게 한다.
OUTSIDE_TOOLS = "lean_leansearch,lean_loogle,lean_leanfinder,lean_hammer_premise"
SEVERITY = {"info": "information"}
CONNECT_TIMEOUT = 180
MARGIN = 30


def json_lines(diagnostics):
    """서버의 진단 목록을 `lean --json`이 내는 줄로 바꾼다. 서버의 칸 번호는 1부터 센다."""
    rows = sorted(diagnostics, key=lambda d: (d["line"], d["column"]))
    return "".join(
        json.dumps(
            dict(
                severity=SEVERITY.get(d["severity"], d["severity"]),
                data=d["message"],
                pos=dict(line=d["line"], column=d["column"] - 1),
            ),
            ensure_ascii=False,
        )
        + "\n"
        for d in rows
    )


def read_result(result):
    """도구 결과에서 Lean 출력 글을 꺼낸다. Lean 시간 초과면 None."""
    text = "".join(getattr(c, "text", "") for c in result.content)
    if result.is_error:
        raise RuntimeError(text.strip() or "도구 오류")
    data = result.structured_content
    if data is None:
        data = json.loads(text)
    if "diagnostics" not in data:
        data = data["result"]
    if data.get("timed_out"):
        return None
    return json_lines(data["diagnostics"])


class McpLean:
    """연결 하나를 열어 두고 Lean 파일 글을 차례로 맡긴다.

    연결하지 못하거나 도구가 오류를 내면 그 뒤로는 fallback(직접 실행)만 쓴다.
    """

    def __init__(self, command=COMMAND, fallback=run_lean, connect_timeout=CONNECT_TIMEOUT):
        self.command = tuple(command)
        self.fallback = fallback
        self.connect_timeout = connect_timeout
        self.broken = None
        self._lock = threading.Lock()
        self._loop = None
        self._thread = None
        self._jobs = None
        self._serving = None

    def __call__(self, source, timeout=TIMEOUT):
        if self.broken is None:
            try:
                return self._ask(source, timeout)
            except Exception as error:
                self.broken = f"{type(error).__name__}: {error}".strip().splitlines()[0]
                print(
                    f"lean-lsp-mcp를 쓰지 못해 Lean을 직접 실행합니다 ({self.broken})",
                    file=sys.stderr,
                )
        return self.fallback(source, timeout)

    def _ask(self, source, timeout):
        with self._lock:
            if self._loop is None:
                self._loop = asyncio.new_event_loop()
                self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)
                self._thread.start()
                atexit.register(self.close)
            if self._serving is None or self._serving.done():
                self._jobs = asyncio.Queue()
                ready = Future()
                self._serving = asyncio.run_coroutine_threadsafe(
                    self._serve(self._jobs, ready), self._loop
                )
                ready.result(self.connect_timeout)
            done = Future()
            self._loop.call_soon_threadsafe(self._jobs.put_nowait, (source, timeout, done))
            try:
                result = done.result(timeout + MARGIN)
            except BaseException:
                self._serving = None
                raise
            if result is None:
                # 버린 연결이 닫히기를 기다리지 않는다. 다음에 부르면 새로 연결한다.
                self._serving = None
        return None if result is None else read_result(result)

    async def _serve(self, jobs, ready):
        """연결을 연 작업이 닫기까지 맡는다. 시간 초과나 오류가 나면 연결을 버린다."""
        try:
            with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
                Path(folder, "lean-toolchain").write_text(TOOLCHAIN + "\n", encoding="utf-8")
                Path(folder, "lakefile.toml").write_text('name = "check"\n', encoding="utf-8")
                env = dict(
                    os.environ, LEAN_PROJECT_PATH=folder, LEAN_MCP_DISABLED_TOOLS=OUTSIDE_TOOLS
                )
                params = StdioServerParameters(
                    command=self.command[0], args=list(self.command[1:]), env=env
                )
                async with Client(params) as client:
                    ready.set_result(None)
                    while (job := await jobs.get()) is not None:
                        source, timeout, done = job
                        try:
                            call = client.call_tool(TOOL, dict(code=source))
                            done.set_result(await asyncio.wait_for(call, timeout))
                        except TimeoutError:
                            done.set_result(None)
                            return
                        except Exception as error:
                            done.set_exception(error)
                            return
        except Exception as error:
            if not ready.done():
                ready.set_exception(error)

    def close(self):
        """연결과 뒤에서 돌던 스레드를 닫는다. 다시 부르면 새로 연결한다."""
        with self._lock:
            if self._loop is None:
                return
            if self._serving is not None and not self._serving.done():
                self._loop.call_soon_threadsafe(self._jobs.put_nowait, None)
                try:
                    self._serving.result(MARGIN)
                except Exception:
                    self._serving.cancel()
            self._loop.call_soon_threadsafe(self._loop.stop)
            self._thread.join(MARGIN)
            self._loop, self._thread, self._jobs, self._serving = None, None, None, None
        atexit.unregister(self.close)
