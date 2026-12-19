"""대화 명제 분석 MCP 서버를 stdio로 띄운다. 대화 DB는 이 PC의 --dir 폴더에 둔다.

예: python -m src.mcp_server --dir 대화폴더
"""

import argparse
from pathlib import Path

from src.interface.core import lean_choice, lean_runner
from src.mcp_server.server import make_server


def main(argv=None):
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument(
        "--dir",
        type=lambda text: Path(text).expanduser(),
        default=Path("dialogues"),
        help="대화 DB를 두는 폴더. ~로 시작하면 홈 폴더 아래로 읽는다",
    )
    command.add_argument(
        "--lean",
        type=lean_choice,
        metavar="{direct,mcp,주소}",
        default="mcp",
        help="Lean 검증을 실행할 길. mcp는 lean-lsp-mcp 서버를 거치고, 안 되면 direct로 돌아간다. "
        "direct는 lean 명령을 직접 실행한다. http로 시작하는 주소를 주면 올려 둔 "
        "Lean 검증 서버에 맡겨, 이 PC에 Lean이 없어도 된다",
    )
    args = command.parse_args(argv)
    args.dir.mkdir(parents=True, exist_ok=True)
    make_server(args.dir.resolve(), lean_runner(args.lean)).run()


if __name__ == "__main__":
    main()
