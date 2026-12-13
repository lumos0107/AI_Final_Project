"""대화 명제 분석 MCP 서버를 stdio로 띄운다. 예: python -m src.mcp_server --dir 대화폴더"""

import argparse
from pathlib import Path

from src.mcp_server.server import make_server


def main(argv=None):
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--dir", type=Path, default=Path("dialogues"), help="대화 DB를 두는 폴더")
    args = command.parse_args(argv)
    args.dir.mkdir(parents=True, exist_ok=True)
    make_server(args.dir.resolve()).run()


if __name__ == "__main__":
    main()
