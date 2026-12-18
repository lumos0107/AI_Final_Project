"""대화 명제 분석 MCP 서버를 띄운다. 기본은 stdio, --http면 인터넷에 여는 길이다.

예: python -m src.mcp_server --dir 대화폴더
"""

import argparse
import os
from pathlib import Path

import uvicorn

from src.dialogue.db import InputError
from src.interface.core import LEAN_RUNNERS, lean_runner
from src.mcp_server.http import USERS_ENV, http_app, users_from_env
from src.mcp_server.server import make_server


def main(argv=None):
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--dir", type=Path, default=Path("dialogues"), help="대화 DB를 두는 폴더")
    command.add_argument(
        "--lean",
        choices=LEAN_RUNNERS,
        default="mcp",
        help="Lean 검증을 실행할 길. mcp는 lean-lsp-mcp 서버를 거치고, 안 되면 direct로 돌아간다. "
        "direct는 lean 명령을 직접 실행한다",
    )
    command.add_argument(
        "--http",
        action="store_true",
        help=f"인터넷에 여는 길(streamable HTTP)로 띄운다. 열쇠는 환경 변수 {USERS_ENV}에 "
        "'이름=열쇠'를 한 줄에 하나씩 넣는다. 사람마다 --dir 아래 자기 폴더를 쓴다",
    )
    command.add_argument("--host", default="127.0.0.1", help="--http일 때 들을 주소")
    command.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", "8000")),
        help="--http일 때 들을 포트. 기본은 환경 변수 PORT, 없으면 8000",
    )
    args = command.parse_args(argv)
    args.dir.mkdir(parents=True, exist_ok=True)
    if not args.http:
        return make_server(args.dir.resolve(), lean_runner(args.lean)).run()
    try:
        users = users_from_env()
    except InputError as error:
        command.error(str(error))
    server = make_server(args.dir.resolve(), lean_runner(args.lean), users)
    uvicorn.run(http_app(server), host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
