"""대화 DB를 읽어 전해 들은 말을 넣은 판정과 뺀 판정을 JSON으로 출력한다."""

import argparse
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from src.dialogue.db import InputError, encode, open_dialogue
from src.formula.tree import Atom
from src.reason.inputs import build_input, input_to_data
from src.reason.judge import compare_hearsay, find_conditions
from src.reason.tables import TooManyAtoms


def parser():
    command = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    command.add_argument("db", type=Path, help="대화 DB")
    command.add_argument("--input", action="store_true", help="판정 대신 계산 입력을 출력")
    command.add_argument("--condition", metavar="ATOM", help="이 원자가 참이 되려면?")
    command.add_argument("--hearsay", choices=("on", "off"), default="on", help="조건 찾기의 설정")
    return command


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        with closing(open_dialogue(args.db, readonly=True)) as db:
            calc = build_input(db)
        if args.input:
            print(encode(input_to_data(calc)))
        elif args.condition:
            calc.atom(args.condition)
            print(encode(find_conditions(calc, Atom(args.condition), args.hearsay)))
        else:
            print(encode(compare_hearsay(calc)))
    except (InputError, TooManyAtoms, OSError, sqlite3.Error) as error:
        print(f"오류: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
