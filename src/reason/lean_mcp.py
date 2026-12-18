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

from src.reason.lean import MAX_REC_DEPTH, TIMEOUT, TOOLCHAIN, run_lean

COMMAND = ("uvx", "lean-lsp-mcp==0.33.0")
TOOL = "lean_run_code"
# 질의를 바깥 검색 서버로 보내는 도구는 끈다. 이 서버가 식을 바깥 검색 서비스에 보내지 않게 한다.
OUTSIDE_TOOLS = "lean_leansearch,lean_loogle,lean_leanfinder,lean_hammer_premise"
# 서버에는 정한 변수만 넘긴다. PATH 같은 기본 변수는 MCP SDK가 더한다.
# 그래서 키가 든 환경 변수는 실행 때 받은 바깥 패키지에 넘어가지 않는다.
SETTINGS = dict(
    LEAN_MCP_DISABLED_TOOLS=OUTSIDE_TOOLS,
    LEAN_MCP_MAX_OUTPUT_CHARS="0",  # 진단 글을 자르지 않는다. 잘리면 반례의 배정을 읽지 못한다.
)
PASSED_ON = ("ELAN_HOME", "UV_CACHE_DIR", "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY")
# 직접 실행이 주는 재귀 한도(-DmaxRecDepth)와 같게 둔다. 큰 식에서 이 길만 떨어지지 않게 한다.
LAKEFILE = f'name = "check"\n\n[leanOptions]\nmaxRecDepth = {MAX_REC_DEPTH}\n'
NO_ERROR_SHOWN = "lean-lsp-mcp가 실패로 표시했지만 오류 진단이 없습니다"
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


def server_env(folder):
    passed = {name: os.environ[name] for name in PASSED_ON if name in os.environ}
    return passed | SETTINGS | dict(LEAN_PROJECT_PATH=str(folder))


def read_result(result):
    """도구 결과에서 Lean 출력 글을 꺼낸다. Lean 시간 초과면 None.

    서버가 실패로 표시했는데 오류 진단이 없으면 오류 줄을 더해, 통과로 읽히지 않게 한다.
    반례도 실패로 표시되므로 실패 표시만으로 결과를 정하지 않는다.
    """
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
    lines = json_lines(data["diagnostics"])
    if data.get("success") is not True and all(
        d["severity"] != "error" for d in data["diagnostics"]
    ):
        lines += json.dumps(dict(severity="error", data=NO_ERROR_SHOWN), ensure_ascii=False) + "\n"
    return lines


class McpLean:
    """연결 하나를 열어 두고 Lean 파일 글을 차례로 맡긴다.

    연결하지 못하거나 도구가 오류를 내면 연결을 닫고, 그 뒤로는 fallback(직접 실행)만 쓴다.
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
        self._closing = []  # 버린 연결이 다 닫혔는지 알리는 표시. close()가 기다린다.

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
                self.close()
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
                ready, closed = Future(), threading.Event()
                self._serving = asyncio.run_coroutine_threadsafe(
                    self._serve(self._jobs, ready, closed), self._loop
                )
                self._closing.append(closed)
                try:
                    ready.result(self.connect_timeout)
                except BaseException:
                    self._drop()
                    raise
            done = Future()
            self._loop.call_soon_threadsafe(self._jobs.put_nowait, (source, timeout, done))
            try:
                result = done.result(timeout + MARGIN)
            except BaseException:
                self._drop()
                raise
            if result is None:
                # 버린 연결이 닫히기를 여기서 기다리지 않는다. 다음에 부르면 새로 연결한다.
                self._serving = None
        return None if result is None else read_result(result)

    def _drop(self):
        """지금 연결을 버린다. 뒤늦게 연결된 서버가 남지 않게 그만두게 한다."""
        self._serving.cancel()
        self._serving = None

    async def _serve(self, jobs, ready, closed):
        """연결을 연 작업이 닫기까지 맡는다. 시간 초과나 오류가 나면 연결을 버린다."""
        try:
            with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
                Path(folder, "lean-toolchain").write_text(TOOLCHAIN + "\n", encoding="utf-8")
                Path(folder, "lakefile.toml").write_text(LAKEFILE, encoding="utf-8")
                params = StdioServerParameters(
                    command=self.command[0], args=list(self.command[1:]), env=server_env(folder)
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
        finally:
            closed.set()

    def close(self):
        """연결과 스레드를 닫고, 버린 연결이 닫히는 것도 기다린다. 다시 부르면 새로 연결한다."""
        with self._lock:
            if self._loop is None:
                return
            if self._serving is not None and not self._serving.done():
                self._loop.call_soon_threadsafe(self._jobs.put_nowait, None)
                try:
                    self._serving.result(MARGIN)
                except BaseException:
                    self._serving.cancel()
            for closed in self._closing:
                closed.wait(MARGIN)
            self._closing = []
            self._loop.call_soon_threadsafe(self._loop.stop)
            self._thread.join(MARGIN)
            self._loop, self._thread, self._jobs, self._serving = None, None, None, None
        atexit.unregister(self.close)
