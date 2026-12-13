"""대화 파일을 새 DB에 넣고 각 메시지의 검사 결과를 JSON 한 줄로 출력한다."""

import argparse
import json
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from src.dialogue.db import InputError, encode, new_output, open_dialogue, transaction
from src.dialogue.pipeline import append_message
from src.dialogue.readers import ROOT, CompatibleReader, FakeReader, OllamaReader
from src.dialogue.replay import replay_messages
from src.dialogue.session import load_session


def parser():
    command = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    command.add_argument("dialogue", type=Path, help="대화 파일")
    command.add_argument("--db", required=True, type=Path, help="새로 만들 대화 DB")
    command.add_argument("--model", choices=("fake", "replay", "ollama", "openai"), default="fake")
    command.add_argument("--records", type=Path, help="재생할 대화 DB")
    command.add_argument("--responses", type=Path, help="가짜 응답 JSON 배열")
    command.add_argument("--model-id", help="실제 모델 ID")
    command.add_argument("--endpoint", help="호환 API 주소")
    return command


def response_elements(path):
    text = path.read_text(encoding="utf-8-sig").strip(" \t\r\n")
    if not (text.startswith("[") and text.endswith("]")):
        raise InputError("가짜 응답 배열이 필요합니다")
    whitespace = re.compile(r"[ \t\r\n]*")
    pos = whitespace.match(text, 1).end()
    elements = []
    if pos == len(text) - 1:
        return elements
    decoder = json.JSONDecoder()
    while True:
        value, end = decoder.raw_decode(text, pos)
        elements.append(text[pos:end] if isinstance(value, dict) else value)
        pos = whitespace.match(text, end).end()
        if pos == len(text) - 1:
            return elements
        if text[pos] != ",":
            raise InputError("가짜 응답 사이에 쉼표가 필요합니다")
        pos = whitespace.match(text, pos + 1).end()


def make_reader(args, dialogue_id, messages):
    if args.model == "fake":
        path = args.responses
        if path is None:
            if (dialogue_id, messages) != load_session(ROOT.parents[1] / "examples/mt.json"):
                raise InputError("이 대화에는 --responses로 가짜 응답을 지정해 주세요")
            path = ROOT / "fixtures/mt_reads_v1.json"
        return FakeReader(response_elements(path))
    if not args.model_id or not args.model_id.strip():
        raise InputError("실제 모델의 --model-id가 필요합니다")
    if args.model == "ollama":
        return OllamaReader(args.model_id)
    reader = (
        CompatibleReader(args.model_id, args.endpoint)
        if args.endpoint is not None
        else CompatibleReader(args.model_id)
    )
    reader.credentials()
    return reader


def run(args):
    if (args.model == "replay") != (args.records is not None):
        raise InputError("--records는 기록 재생에만 필요합니다")
    if args.responses and args.model != "fake" or args.endpoint and args.model != "openai":
        raise InputError("모델 종류와 선택한 옵션이 다릅니다")
    if args.model in ("fake", "replay") and args.model_id:
        raise InputError("가짜 모델·재생에는 모델 ID를 지정하지 않습니다")
    key, messages = load_session(args.dialogue)
    reader = None if args.model == "replay" else make_reader(args, key, messages)
    failed = False
    with new_output(args.db, key) as db:
        if args.model == "replay":
            with closing(open_dialogue(args.records, key, readonly=True)) as src, transaction(src):
                for row in replay_messages(src, db, messages):
                    print(encode(row))
                    failed |= row["status"] == "failed"
        else:
            for msg in messages:
                row = append_message(db, **msg, reader=reader)
                print(encode(row))
                failed |= row["status"] == "failed"
            if isinstance(reader, FakeReader):
                reader.finish()
    return int(failed)


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        return run(args)
    except (OSError, ValueError, sqlite3.Error) as error:
        category = "DB 오류" if isinstance(error, sqlite3.Error) else "입력 오류"
        print(f"{category}: {error}", *getattr(error, "__notes__", ()), sep="\n", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
