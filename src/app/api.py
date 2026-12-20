"""앱 화면(HTML)이 부르는 함수. 결과는 JSON으로 바꿀 수 있는 값으로 돌려준다.

화면에서 부른 일이 입력이나 DB 때문에 안 되면 {"error": 까닭}을 돌려준다.
"""

import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from src.app import claude_code
from src.dialogue.db import InputError, new_output, open_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import ROOT, CallFailure, FakeReader
from src.dialogue.session import EXAMPLES, load_session
from src.interface import core
from src.interface.core import DIALOGUE_ID
from src.reason.lean import run_lean
from src.reason.tables import TooManyAtoms

DEMOS = EXAMPLES / "demo"
EXPECTED = (InputError, TooManyAtoms, CallFailure, OSError, ValueError, sqlite3.Error)
LINE = re.compile(
    r"^(?P<speaker>[^:：()（）]+?)\s*(?:[(（](?P<role>사람|LLM|llm|도구)[)）])?\s*[:：]\s*(?P<text>.+)$"
)
ROLES = {"사람": "human", "LLM": "llm", "llm": "llm", "도구": "tool"}


def strip_source(result):
    if isinstance(result, dict) and isinstance(result.get("lean"), dict):
        result["lean"].pop("source", None)
    return result


def guarded(func):
    def run(self, *args):
        try:
            return func(self, *args)
        except EXPECTED as error:
            return dict(error=str(error) or type(error).__name__)

    run.__name__ = func.__name__
    run.__doc__ = func.__doc__
    return run


def parse_lines(text):
    """'화자: 메시지' 한 줄에 메시지 하나. 화자 뒤 (LLM), (도구)로 역할을 적을 수 있다."""
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        found = LINE.match(line.strip())
        if not found:
            raise InputError(f"{number}번째 줄: '화자: 메시지' 모양이 아닙니다")
        role = ROLES.get(found["role"] or "사람", "human")
        rows.append(dict(speaker=found["speaker"].strip(), role=role, text=found["text"].strip()))
    if not rows:
        raise InputError("넣을 메시지가 없습니다")
    return rows


class Api:
    """화면이 부르는 함수 묶음. 화면에 열 함수만 밑줄 없는 이름으로 둔다.

    pywebview는 밑줄로 시작하지 않는 속성을 따라 들어가 그 안의 함수까지 화면에 연다.
    """

    def __init__(
        self, folder, reader_factory=claude_code.ClaudeCodeReader, login=None, lean=run_lean
    ):
        self._folder = Path(folder)
        self._reader_factory = reader_factory
        self._login_command = login or claude_code.start_login
        self._lean = lean

    def _path(self, name):
        if not isinstance(name, str) or not DIALOGUE_ID.fullmatch(name):
            raise InputError("대화 이름은 영문, 숫자, _, - 로 64자까지 씁니다")
        return self._folder / f"{name}.sqlite"

    def _existing(self, name):
        path = self._path(name)
        if not path.is_file():
            raise InputError(f"없는 대화입니다: {name}")
        return path

    def claude_status(self):
        """Claude Code 설치와 로그인 상태."""
        return claude_code.status()

    @guarded
    def login(self):
        """Claude Code 로그인 명령을 띄운다. 브라우저에 승인 페이지가 열린다."""
        self._login_command()
        return dict(started=True)

    def dialogues(self):
        found = []
        for path in sorted(self._folder.glob("*.sqlite")):
            try:
                row = core.summary(path)
            except EXPECTED:
                continue
            row.pop("path")
            row["name"] = path.stem
            found.append(row)
        return found

    @guarded
    def create(self, name):
        result = core.create(self._path(name), name)
        result.pop("path")
        return result

    @guarded
    def parse(self, text):
        return parse_lines(text)

    @guarded
    def add_message(self, name, speaker, role, text):
        """메시지 하나를 넣는다. 읽기는 이 PC의 Claude Code가 한다."""
        if role not in ("human", "llm", "tool"):
            raise InputError("역할은 사람, LLM, 도구 가운데 하나입니다")
        reader = self._reader_factory()
        return core.add_message(self._existing(name), speaker, text, reader=reader, role=role)

    @guarded
    def demos(self):
        return sorted(p.stem for p in DEMOS.glob("*.json") if not p.stem.endswith("_expected"))

    @guarded
    def load_demo(self, demo):
        """데모 대화를 저장해 둔 읽기 결과로 넣는다(Claude Code를 부르지 않음)."""
        if demo not in self.demos():
            raise InputError(f"없는 데모입니다: {demo}")
        name = f"demo-{demo}".replace("_", "-")
        path = self._path(name)
        _, messages = load_session(DEMOS / f"{demo}.json")
        if path.exists():
            # 사용자가 뒤에 이어 쓴 메시지는 보존하고 원래 데모 부분만 확인한다.
            with closing(open_dialogue(path, readonly=True)) as db:
                rows = db.execute(
                    "SELECT speaker_name, role, text, status FROM messages ORDER BY seq LIMIT ?",
                    (len(messages),),
                ).fetchall()
            expected = [(m["speaker"], m["role"], m["text"], "processed") for m in messages]
            if [tuple(row) for row in rows] != expected:
                raise InputError(
                    f"{name}에 다른 대화나 미완성 데모가 있습니다. 새 폴더에서 열어 주세요."
                )
            return dict(name=name, created=False)
        replies = json.loads((ROOT / "fixtures" / f"{demo}_reads_v1.json").read_text("utf-8"))
        reader = FakeReader(replies)
        with new_output(path, name) as db:
            for message in messages:
                result = append_message(db, **message, reader=reader)
                if result["status"] == "failed":
                    raise InputError(
                        f"{result['message']} 처리 실패: {result['failure']['reason']}"
                    )
            reader.finish()
        return dict(name=name, created=True)

    @guarded
    def view(self, name):
        """대화 화면에 필요한 것: 요약, 메시지별 결과, 활성 명제와 원자 대응표."""
        path = self._existing(name)
        return dict(
            summary=core.summary(path), messages=core.messages(path), active=core.active(path)
        )

    @guarded
    def judge(self, name):
        return strip_source(core.judge(self._existing(name), self._lean))

    @guarded
    def ask(self, name, text):
        """요청 문장을 Claude Code가 식으로 세우고, 계산하고, Lean으로 검증한다."""
        reader = self._reader_factory()
        return strip_source(
            core.ask(self._existing(name), text, formulator=reader, runner=self._lean)
        )

    @guarded
    def formula(self, name, text):
        try:
            data = json.loads(text)
        except ValueError:
            raise InputError("식은 JSON으로 적습니다") from None
        return strip_source(core.formula(self._existing(name), data, self._lean))

    @guarded
    def condition(self, name, atom):
        return strip_source(core.condition(self._existing(name), atom, self._lean))
