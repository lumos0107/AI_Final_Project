"""Lean 검증을 올려 둔 Lean 검증 MCP 서버(src/lean_server)에 맡기는 실행기.

run_lean과 같은 꼴로 부른다. 이 PC에 Lean이 없어도 검증을 받는다. 서버로 가는 것은
Lean 파일 글(원자 ID로 적힌 식)뿐이고, 대화 원문과 DB는 이 PC에 남는다.
서버에 닿지 못하면 fallback(이 PC의 Lean 직접 실행)으로 돌아간다.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor

import anyio
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from src.reason.lean import TIMEOUT, run_lean

TOOL = "verify_lean"
MARGIN = 60  # 서버가 Lean을 처음 띄울 때 걸리는 시간까지 기다린다


class RemoteLean:
    def __init__(self, url, fallback=run_lean):
        self.url = url
        self.fallback = fallback

    def __call__(self, source, timeout=TIMEOUT):
        try:
            # 부르는 쪽이 이벤트 루프 안일 수 있어, 따로 둔 스레드에서 연결한다.
            with ThreadPoolExecutor(1) as pool:
                return pool.submit(anyio.run, self._ask, source, timeout).result()
        except Exception as error:
            reason = f"{type(error).__name__}: {error}".strip().splitlines()[0]
            print(
                f"Lean 검증 서버를 쓰지 못해 이 PC의 Lean을 실행합니다 ({reason})",
                file=sys.stderr,
            )
        return self.fallback(source, timeout)

    async def _ask(self, source, timeout):
        with anyio.fail_after(timeout + MARGIN):
            async with Client(streamable_http_client(self.url)) as client:
                result = await client.call_tool(TOOL, dict(source=source))
        text = "".join(getattr(c, "text", "") for c in result.content)
        if result.is_error:
            raise RuntimeError(text.strip() or "도구 오류")
        data = result.structured_content
        if data is None:
            data = json.loads(text)
        if "output" not in data:
            data = data["result"]
        return None if data["timed_out"] else data["output"]
