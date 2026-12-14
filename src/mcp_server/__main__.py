"""대화 명제 분석 MCP 서버를 stdio로 띄운다. 예: python -m src.mcp_server --dir 대화폴더"""

import argparse
from pathlib import Path

from src.interface.core import LEAN_RUNNERS, lean_runner
from src.mcp_server.server import make_server


def main(argv=None):
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--dir", type=Path, default=Path("dialogues"), help="대화 DB를 두는 폴더")
    command.add_argument(
        "--lean",
        choices=LEAN_RUNNERS,
        default="direct",
        help="Lean 검증을 실행할 길. mcp는 lean-lsp-mcp 서버를 거치고, 안 되면 direct로 돌아간다",
    )
    args = command.parse_args(argv)
    args.dir.mkdir(parents=True, exist_ok=True)
    make_server(args.dir.resolve(), lean_runner(args.lean)).run()


if __name__ == "__main__":
    main()
