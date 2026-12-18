"""대화 파일과 쓰기 경계. 연결은 호출자가 닫는다."""

import json
import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

SCHEMA_VERSION = 4
RULE_VERSION = "dialogue-3"
PROMPT_VERSION = "read-2"
ROLES = ("human", "llm", "tool")
TABLES = (
    "dialogue_info",
    "participants",
    "events",
    "external_facts",
    "targets",
    "messages",
    "sentences",
    "atoms",
    "merge_sources",
    "fills",
    "corrections",
    "sentence_atoms",
    "llm_calls",
    "user_edits",
)


class InputError(ValueError):
    """대화 파일이나 입력을 현재 대화에 적용할 수 없다."""


def encode(value):
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


@contextmanager
def transaction(db, *, write=False):
    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        db.rollback()
        raise


def connect(path, *, readonly=False):
    uri = Path(path).resolve().as_uri() + ("?mode=ro" if readonly else "?mode=rw")
    db = sqlite3.connect(uri, uri=True, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA recursive_triggers=ON")
    return db


def _protect(db):
    mutable = {
        "dialogue_info": {"last_seq"},
        "messages": {"speaker_id", "status", "failure_code", "failure_reason"},
        "sentences": {"simple_text", "formula", "status", "hold_reason", "waiting_for_limit"},
    }
    for table in TABLES:
        columns = [row["name"] for row in db.execute(f"PRAGMA table_info({table})")]
        fixed = ", ".join(c for c in columns if c not in mutable.get(table, ()))
        db.execute(f"""CREATE TRIGGER protect_{table} BEFORE UPDATE OF {fixed} ON {table}
                       BEGIN SELECT RAISE(ABORT,'내용 변경 금지'); END""")
        db.execute(f"""CREATE TRIGGER retain_{table} BEFORE DELETE ON {table}
                       BEGIN SELECT RAISE(ABORT,'내용 삭제 금지'); END""")
    for table, same_key in (
        ("messages", "id=NEW.id OR seq=NEW.seq"),
        ("llm_calls", "message_id=NEW.message_id AND attempt=NEW.attempt"),
    ):
        db.execute(f"""CREATE TRIGGER retain_key_{table} BEFORE INSERT ON {table}
                       WHEN EXISTS (SELECT 1 FROM {table} WHERE {same_key})
                       BEGIN SELECT RAISE(ABORT,'이미 저장한 원문입니다'); END""")
    db.execute("""CREATE TRIGGER message_transition BEFORE UPDATE ON messages
                  WHEN OLD.status != 'pending' OR NEW.status = 'pending'
                  BEGIN SELECT RAISE(ABORT,'마감한 메시지'); END""")
    db.execute("""CREATE TRIGGER sentence_start BEFORE INSERT ON sentences
                  WHEN NEW.status != 'new' OR NEW.waiting_for_limit != 0
                       OR NEW.simple_text IS NOT NULL OR NEW.formula IS NOT NULL
                  BEGIN SELECT RAISE(ABORT,'새 문장 상태 오류'); END""")
    db.execute("""CREATE TRIGGER sentence_transition BEFORE UPDATE ON sentences
                  WHEN (NEW.simple_text IS NOT OLD.simple_text AND
                        (OLD.simple_text IS NOT NULL OR NEW.status != 'simple'))
                    OR (NEW.formula IS NOT OLD.formula AND
                        (OLD.formula IS NOT NULL OR NEW.status != 'proposition'))
                    OR (NEW.status != OLD.status AND NOT (
                        (OLD.status='new' AND
                         NEW.status IN ('split','simple','no_proposition','held'))
                        OR (OLD.status='simple' AND NEW.status IN ('proposition','held'))
                        OR (OLD.status IN ('simple','held','proposition') AND NEW.status='replaced'
                            AND EXISTS (SELECT 1 FROM sentences WHERE replaced_id=OLD.id
                                        AND origin IN ('rebuilt','merge') AND id!=OLD.id))))
                    OR (NEW.waiting_for_limit != OLD.waiting_for_limit AND NOT
                        (OLD.status='simple' AND NEW.status='held' AND NEW.waiting_for_limit=1))
                    OR (NEW.status='simple' AND NEW.simple_text IS NULL)
                    OR (NEW.status='held' AND nullif(NEW.hold_reason,'') IS NULL)
                  BEGIN SELECT RAISE(ABORT,'문장 상태 또는 내용 변경 오류'); END""")


def create_dialogue(path, dialogue_id):
    if not isinstance(dialogue_id, str) or not dialogue_id.strip():
        raise InputError("대화 ID가 필요합니다")
    path = Path(path)
    path.touch(exist_ok=False)
    db = None
    try:
        db = connect(path)
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        db.executescript("BEGIN IMMEDIATE;\n" + schema)
        _protect(db)
        db.execute(
            "INSERT INTO dialogue_info VALUES (1,?,?,?,?,0)",
            (dialogue_id, SCHEMA_VERSION, RULE_VERSION, PROMPT_VERSION),
        )
        db.commit()
    except BaseException:
        if db is not None:
            db.close()
        path.unlink()
        raise
    return db


def check_versions(info, expected, actual_label, expected_label):
    for field, name in (
        ("schema_version", "스키마"),
        ("rule_version", "규칙"),
        ("prompt_version", "지시문"),
    ):
        if info[field] != expected[field]:
            raise InputError(
                f"대화 DB의 {name} 판이 다릅니다 "
                f"({actual_label} {info[field]}, {expected_label} {expected[field]})"
            )


def open_dialogue(path, dialogue_id=None, *, readonly=False):
    db = connect(path, readonly=readonly)
    try:
        info = db.execute("SELECT * FROM dialogue_info WHERE singleton=1").fetchone()
        if info is None:
            raise InputError("대화 DB의 판 정보가 없습니다")
        check_versions(
            info,
            dict(
                schema_version=SCHEMA_VERSION,
                rule_version=RULE_VERSION,
                prompt_version=PROMPT_VERSION,
            ),
            "파일",
            "코드",
        )
        if dialogue_id is not None and dialogue_id != info["dialogue_id"]:
            raise InputError("대화 ID가 다릅니다")
    except BaseException:
        db.close()
        raise
    return db


def publish(path, destination):
    if os.name == "nt":
        os.rename(path, destination)
    else:
        os.link(path, destination)


def save_partial(path, destination):
    partial = destination.with_name(destination.name + ".partial")
    suffix = 0
    while True:
        try:
            publish(path, partial)
            return partial
        except FileExistsError:
            suffix += 1
            partial = destination.with_name(f"{destination.name}.{suffix}.partial")


@contextmanager
def new_output(destination, dialogue_id):
    """입력 전체를 읽은 뒤 완성한 파일을 새 이름으로 공개한다."""
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        path = Path(tmp) / "dialogue.sqlite"
        db = create_dialogue(path, dialogue_id)
        try:
            with closing(db):
                yield db
            publish(path, destination)
        except BaseException as error:
            partial = save_partial(path, destination)
            error.add_note(f"부분 DB {partial}")
            try:
                with closing(open_dialogue(partial, readonly=True)) as saved:
                    last = saved.execute("SELECT last_seq FROM dialogue_info").fetchone()[0]
            except sqlite3.Error, InputError:
                error.add_note("마지막 저장 순번을 읽을 수 없습니다")
            else:
                error.add_note(f"저장한 메시지 {last}개, 다음 순번 m{last + 1}")
            raise
