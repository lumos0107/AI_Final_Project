"""시험용 MCP 서버. lean_run_code 도구가 정해 둔 진단을 돌려준다. Lean은 부르지 않는다."""

import json
import os
import time

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("fake-lean")

FOUND = "The prover found a counterexample, consider the following assignment:\na = false\n"


@mcp.tool()
def lean_run_code(code: str) -> dict:
    if "SLOW" in code:
        time.sleep(30)
    if "BROKEN" in code:
        raise ToolError("고장")
    last = len(code.splitlines())
    diagnostics = [
        dict(severity="info", message='"checked to the end"', line=last, column=1),
        dict(severity="error", message=FOUND, line=6, column=24),
        dict(severity="info", message='"4.36.0"', line=3, column=1),
    ]
    if "ENVIRONMENT" in code:
        # 서버가 받은 환경 변수 이름과 설정값을 진단 글로 돌려준다.
        seen = dict(names=sorted(os.environ), limit=os.environ.get("LEAN_MCP_MAX_OUTPUT_CHARS"))
        diagnostics = [dict(severity="error", message=json.dumps(seen), line=1, column=1)]
    if "FAILED_WITHOUT_ERROR" in code:
        diagnostics = [d for d in diagnostics if d["severity"] != "error"]
    return dict(success=False, timed_out="TIMED_OUT" in code, diagnostics=diagnostics)


if __name__ == "__main__":
    mcp.run()
