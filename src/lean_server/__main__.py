"""Lean 검증 MCP 서버를 주소로 열어 띄운다. 대화는 받지 않고 Lean 파일만 실행한다.

예: python -m src.lean_server --port 8000
"""

import argparse
import os

import uvicorn

from src.interface.core import LEAN_RUNNERS, lean_runner
from src.lean_server.server import http_app, make_server


def main(argv=None):
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument(
        "--lean",
        choices=LEAN_RUNNERS,
        default="mcp",
        help="Lean을 실행할 길. mcp는 lean-lsp-mcp 서버를 거치고, 안 되면 direct로 돌아간다",
    )
    command.add_argument("--host", default="127.0.0.1", help="들을 주소")
    command.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT") or "8000"),
        help="들을 포트. 기본은 환경 변수 PORT, 없거나 비었으면 8000",
    )
    args = command.parse_args(argv)
    app = http_app(make_server(lean_runner(args.lean)))
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
