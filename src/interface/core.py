"""대화 DB를 열고, 메시지를 넣고, 결과와 판정을 꺼내는 함수. 앱과 MCP 서버가 같이 쓴다.

함수마다 DB를 새로 열고 닫는다. 앱과 MCP 서버가 같은 파일을 번갈아 써도 된다.
"""

import re
from contextlib import closing
from pathlib import Path

from src.dialogue.db import InputError, create_dialogue, open_dialogue, transaction
from src.dialogue.pipeline import append_message
from src.dialogue.results import message_result
from src.formula.tree import tree_to_data
from src.reason.ask import answer_formula, answer_request, judge_all
from src.reason.inputs import build_input
from src.reason.lean import run_lean
from src.reason.lean_mcp import McpLean
from src.reason.lean_remote import RemoteLean

DIALOGUE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
LEAN_RUNNERS = ("direct", "mcp")


def lean_runner(kind):
    """Lean을 실행할 길을 고른다.

    direct는 lean 명령을 직접, mcp는 lean-lsp-mcp 서버를 거친다. http로 시작하는 주소를 주면
    올려 둔 Lean 검증 서버에 맡기고, 서버에 닿지 못하면 이 PC의 lean-lsp-mcp로 돌아간다.
    """
    if kind.startswith(("http://", "https://")):
        return RemoteLean(kind, fallback=McpLean())
    return McpLean() if kind == "mcp" else run_lean


def lean_choice(text):
    """명령줄의 --lean 값을 확인한다. direct, mcp, 또는 Lean 검증 서버의 주소."""
    if text in LEAN_RUNNERS or text.startswith(("http://", "https://")):
        return text
    raise ValueError(text)


def create(path, dialogue_id):
    """새 대화 DB를 만든다. 같은 이름의 파일이 있으면 FileExistsError."""
    if not isinstance(dialogue_id, str) or not DIALOGUE_ID.fullmatch(dialogue_id):
        raise InputError("대화 ID는 영문, 숫자, _, - 로 64자까지 씁니다")
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"이미 있는 파일입니다: {path.name}")
    create_dialogue(path, dialogue_id).close()
    return summary(path)


def summary(path):
    with closing(open_dialogue(path, readonly=True)) as db, transaction(db):
        info = db.execute("SELECT dialogue_id,last_seq FROM dialogue_info").fetchone()
        people = [
            dict(id=r["id"], name=r["name"], role=r["role"])
            for r in db.execute("SELECT id,name,role FROM participants ORDER BY rowid")
        ]
        counts = dict(db.execute("SELECT status,count(*) FROM messages GROUP BY status").fetchall())
    return dict(
        path=str(Path(path)),
        dialogue_id=info["dialogue_id"],
        last_seq=info["last_seq"],
        people=people,
        processed=counts.get("processed", 0),
        failed=counts.get("failed", 0),
    )


def add_message(path, speaker, text, *, reader, role="human"):
    """메시지 하나를 넣는다. 읽기는 reader가 하고, 검사·처리·기록은 1~3단계 그대로다."""
    with closing(open_dialogue(path)) as db:
        return append_message(db, speaker, text, reader=reader, role=role)


def messages(path):
    """메시지마다 원문과 그 자리의 문장, 조각, 단순 문장, 명제식, 채움, 보류를 돌려준다."""
    with closing(open_dialogue(path, readonly=True)) as db, transaction(db):
        keys = [r[0] for r in db.execute("SELECT id FROM messages ORDER BY seq")]
        return [message_result(db, key) for key in keys]


def calc_input(path):
    with closing(open_dialogue(path, readonly=True)) as db:
        return build_input(db)


def active(path):
    """지금 유효한 활성 명제와 근거 메시지, 빠진 문장과 그 까닭, 원자의 한글 대응표."""
    calc = calc_input(path)
    names = dict(calc.names)
    return dict(
        dialogue_id=calc.dialogue_id,
        last_seq=calc.last_seq,
        premises=[
            dict(
                id=p.id,
                sentence=p.sentence,
                formula=tree_to_data(p.formula),
                said_by=names.get(p.speaker, p.speaker),
                hearsay=p.hearsay,
                evidence=list(p.evidence),
            )
            for p in calc.premises
        ],
        dropped=[dict(id=d.id, reason=d.reason, by=d.by) for d in calc.dropped],
        atoms=[dict(id=a.id, label=a.label, kind=a.kind) for a in calc.atoms],
    )


def judge(path, runner=run_lean):
    """요청 없이 모든 원자를 전해 들은 말을 넣은 설정과 뺀 설정으로 판정하고 Lean으로 검증한다."""
    return judge_all(calc_input(path), runner)


def ask(path, text, *, formulator, runner=run_lean):
    """요청 문장을 formulator가 식으로 세우고, 계산하고, Lean으로 검증한다."""
    return answer_request(calc_input(path), text, formulator, runner)


def formula(path, data, runner=run_lean):
    """세운 식을 직접 넣어 같은 계산과 검증을 한다."""
    return answer_formula(calc_input(path), data, runner)


def condition(path, atom, runner=run_lean):
    """원자 하나가 참이 되려면 무엇이 더 정해져야 하는지 찾는다("참이 되려면?")."""
    data = dict(kind="condition", goal=dict(op="atom", id=atom), premises=None)
    return answer_formula(calc_input(path), data, runner)
