"""데스크톱 앱을 띄운다. 예: python -m src.app --dir 대화폴더"""

import argparse
from pathlib import Path

import webview

from src.app.api import Api
from src.interface.core import LEAN_RUNNERS, lean_runner

WEB = Path(__file__).with_name("web")


def main(argv=None):
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--dir", type=Path, default=Path("dialogues"), help="대화 DB를 두는 폴더")
    command.add_argument("--debug", action="store_true", help="개발자 도구를 연다")
    command.add_argument(
        "--lean",
        choices=LEAN_RUNNERS,
        default="mcp",
        help="Lean 검증을 실행할 길. mcp는 lean-lsp-mcp 서버를 거치고, 안 되면 direct로 돌아간다. "
        "direct는 lean 명령을 직접 실행한다",
    )
    args = command.parse_args(argv)
    args.dir.mkdir(parents=True, exist_ok=True)
    webview.create_window(
        "대화 명제 분석",
        url=str(WEB / "index.html"),
        js_api=Api(args.dir.resolve(), lean=lean_runner(args.lean)),
        width=1280,
        height=800,
        min_size=(1024, 640),
    )
    webview.start(debug=args.debug)


if __name__ == "__main__":
    main()
