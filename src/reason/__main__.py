"""대화 DB를 읽어 판정을 Lean 검증과 함께 JSON으로 출력한다.

요청 없이 부르면 모든 원자를 전해 들은 말을 넣은 설정과 뺀 설정으로 판정한다.
--ask는 요청 문장을 LLM이 식으로 세워 계산하고, --formula는 식을 직접 넣어 같은 계산을 한다.
"""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from src.dialogue.db import InputError, encode, open_dialogue
from src.reason.ask import (
    FakeFormulator,
    answer_formula,
    answer_request,
    judge_all,
    model_formulator,
)
from src.reason.inputs import build_input, input_to_data
from src.reason.tables import TooManyAtoms


def parser():
    command = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    command.add_argument("db", type=Path, help="대화 DB")
    command.add_argument("--input", action="store_true", help="판정 대신 계산 입력을 출력")
    command.add_argument("--ask", metavar="문장", help="요청 문장")
    command.add_argument("--formula", metavar="JSON", help="세운 식 JSON 또는 @파일")
    command.add_argument("--model", choices=("fake", "ollama", "openai"), default="fake")
    command.add_argument("--responses", type=Path, help="가짜 모델의 응답 JSON 배열")
    command.add_argument("--model-id", help="실제 모델 ID")
    command.add_argument("--endpoint", help="호환 API 주소")
    command.add_argument("--lean-file", type=Path, help="만든 Lean 파일을 여기에 저장")
    return command


def formulator(args):
    if args.model == "fake":
        if args.responses is None:
            raise InputError("가짜 모델에는 --responses가 필요합니다")
        responses = json.loads(args.responses.read_text(encoding="utf-8-sig"))
        if not isinstance(responses, list):
            raise InputError("가짜 응답 배열이 필요합니다")
        return FakeFormulator(responses)
    if not args.model_id or not args.model_id.strip():
        raise InputError("실제 모델의 --model-id가 필요합니다")
    return model_formulator(args.model, args.model_id, args.endpoint)


def run(args):
    if sum([args.input, args.ask is not None, args.formula is not None]) > 1:
        raise InputError("--input, --ask, --formula는 하나만 고릅니다")
    if args.lean_file is not None and args.lean_file.resolve() == args.db.resolve():
        raise InputError("Lean 파일을 대화 DB와 같은 경로에 쓸 수 없습니다")
    with closing(open_dialogue(args.db, readonly=True)) as db:
        calc = build_input(db)
    if args.input:
        return input_to_data(calc)
    if args.ask is not None:
        return answer_request(calc, args.ask, formulator(args))
    if args.formula is not None:
        text = args.formula
        if text.startswith("@"):
            text = Path(text[1:]).read_text(encoding="utf-8-sig")
        return answer_formula(calc, json.loads(text))
    return judge_all(calc)


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result = run(args)
    except (InputError, TooManyAtoms, OSError, ValueError, sqlite3.Error) as error:
        print(f"오류: {error}", file=sys.stderr)
        return 2
    source = result.get("lean", {}).pop("source", None)
    if args.lean_file and source is not None:
        args.lean_file.write_text(source, encoding="utf-8")
    print(encode(result))
    return 0 if result.get("status", "answered") == "answered" else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
