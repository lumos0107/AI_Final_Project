"""올려 두고 쓰는 Lean 검증 MCP 서버. 대화도 열쇠도 받지 않는다.

도구는 하나다. 대화 명제 분석 MCP 서버가 만든 Lean 파일 글을 받아 실행하고 Lean 출력을 돌려준다.
대화 DB는 쓰는 사람의 PC에 남고, 여기로 오는 것은 원자 ID로 적힌 식뿐이다.
아무 Lean 코드나 실행하지 않도록, 우리 서버가 만드는 꼴의 파일만 받는다.
"""

import re

import anyio
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from src.reason.lean import END, TIMEOUT, run_lean

PATH = "/mcp"
TOOL = "verify_lean"
MAX_SOURCE = 400_000
GUIDE = """Lean 검증만 하는 서버. 대화 명제 분석 MCP 서버(dialogue-propositions)가 --lean 옵션에
이 주소를 받아 부른다. 사람이나 에이전트가 직접 부를 도구는 없다."""

NAME = r"(?:[A-Za-z_][A-Za-z0-9_]*|«[A-Za-z0-9_]+»)"
# 식에는 이름, 숫자, 괄호와 Bool·비트벡터 연산 기호만 온다. 점, 따옴표, 명령(#...)은 올 수 없다.
EXPR = r"[A-Za-z0-9_«»()!&|=≤+# ]+"
HEAD = ("import Std.Tactic.BVDecide", "", "#eval Lean.versionString", "")
LINES = [
    re.compile(pattern)
    for pattern in (
        r"",
        r"-- [^\r]*",
        rf"theorem {NAME}(?: :)?",
        rf"    \({NAME}(?: {NAME})* : Bool\)",
        rf"    \(H[0-9]+ : {EXPR} = true\)",
        rf"    : (?:False|{EXPR} = true) := by bv_decide",
        rf"    (?:\(|&& ){EXPR}(?:\) = true := by decide)?",
    )
]


def refusal(source):
    """받을 수 없는 Lean 파일이면 까닭을, 받을 수 있으면 None을 돌려준다."""
    if not isinstance(source, str) or len(source) > MAX_SOURCE:
        return "Lean 파일이 너무 깁니다"
    lines = source.split("\n")
    if tuple(lines[: len(HEAD)]) != HEAD or lines[-1] != f'#eval "{END}"':
        return "이 서버가 받는 꼴의 Lean 파일이 아닙니다"
    for number, line in enumerate(lines[len(HEAD) : -1], len(HEAD) + 1):
        if not any(pattern.fullmatch(line) for pattern in LINES):
            return f"이 서버가 받는 꼴의 Lean 파일이 아닙니다({number}번째 줄)"
    return None


def make_server(lean=run_lean):
    mcp = MCPServer("dialogue-lean", instructions=GUIDE)
    one_at_a_time = anyio.Lock()

    @mcp.tool(name=TOOL)
    async def verify_lean(source: str) -> dict:
        """대화 명제 분석 서버가 만든 Lean 파일 글을 실행하고 Lean 출력(JSON 줄)을 돌려준다.

        timed_out이 true면 Lean이 시간 안에 끝나지 않은 것이고 output은 비어 있다.
        """
        problem = refusal(source)
        if problem:
            raise ToolError(problem)
        async with one_at_a_time:
            output = await anyio.to_thread.run_sync(lean, source, TIMEOUT)
        return dict(output=output or "", timed_out=output is None)

    return mcp


def http_app(server):
    """서버를 ASGI 앱으로 만든다. /healthz는 살아 있는지만 답한다."""
    # 요청마다 따로 답한다(세션과 흘려보내기 없음).
    # 바깥 주소로 받으므로 로컬 개발용 Host 검사는 끈다.
    inner = server.streamable_http_app(
        streamable_http_path=PATH,
        json_response=True,
        stateless_http=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )

    async def alive(request):
        return JSONResponse(dict(status="ok"))

    return Starlette(
        routes=[Route("/healthz", alive), Mount("/", app=inner)],
        lifespan=inner.router.lifespan_context,
    )
