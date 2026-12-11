"""기록한 응답을 입력 순서에 맞춰 다시 읽고 원문을 빈 DB에 넣는다."""

import json
from contextlib import closing
from pathlib import Path

from src.dialogue.db import TABLES, InputError, new_output, open_dialogue, transaction
from src.dialogue.edits import apply_recorded_edit
from src.dialogue.pipeline import append_message
from src.dialogue.readers import CallFailure, Reply, context_ids


class ReplayReader:
    def __init__(self, db):
        self.dialogue_id = db.execute("SELECT dialogue_id FROM dialogue_info").fetchone()[0]
        self.rows = db.execute("""SELECT message_id, attempt, first_seq, last_seq, context_ids,
                                    request_hash, prompt_version, retry_errors, requested_model,
                                    options, raw_text, response_model, call_error, errors
                                 FROM llm_calls ORDER BY last_seq, attempt""")

    def read(self, req):
        row = next(self.rows, None)
        if row is None:
            raise InputError("저장한 호출 기록이 부족합니다")
        ctx = req.context
        ids = context_ids(ctx)
        expected = dict(
            message_id=ctx["message"]["id"],
            first_seq=1,
            last_seq=ctx["message"]["seq"],
            attempt=req.attempt,
            prompt_version=ctx["prompt_version"],
            request_hash=req.digest(),
        )
        if self.dialogue_id != ctx["dialogue_id"]:
            raise InputError("재생 대화 ID가 다릅니다")
        for key, value in expected.items():
            if row[key] != value:
                raise InputError(f"호출 기록의 {key} 값이 입력과 다릅니다")
        if json.loads(row["context_ids"]) != ids or json.loads(row["retry_errors"]) != req.errors:
            raise InputError("호출에 넘긴 목록 또는 재요청 오류가 다릅니다")
        self.model = row["requested_model"]
        self.options = json.loads(row["options"])
        if row["call_error"] is not None:
            raise CallFailure(row["call_error"])
        truncated = any(e["path"] == "response.finish_reason" for e in json.loads(row["errors"]))
        return Reply(row["raw_text"], row["response_model"], truncated)

    def finish(self):
        if next(self.rows, None) is not None:
            raise InputError("사용하지 않은 호출 기록이 남았습니다")


def check_destination(source, dest):
    query = "SELECT dialogue_id,schema_version,rule_version,prompt_version FROM dialogue_info"
    if tuple(source.execute(query).fetchone()) != tuple(dest.execute(query).fetchone()):
        raise InputError("재생 대화 ID 또는 판이 다릅니다")
    last = dest.execute("SELECT last_seq FROM dialogue_info").fetchone()[0]
    if last or any(
        dest.execute(f"SELECT 1 FROM {t} LIMIT 1").fetchone()
        for t in TABLES
        if t != "dialogue_info"
    ):
        raise InputError("재생 목적지 DB가 비어 있어야 합니다")


def hold_count(read):
    if read is None:
        return 0
    return (
        len(read["holds"])
        + sum(item["kind"] == "held" for item in read["items"])
        + sum(r["replacement"]["kind"] == "held" for r in read["revisions"])
    )


def replay_messages(source, dest, messages, *, hook=None):
    """주어진 원문 순서에 맞춰 저장한 호출과 사용자 고침을 함께 적용한다."""
    check_destination(source, dest)
    reader = ReplayReader(source)
    edits = iter(source.execute("SELECT * FROM user_edits ORDER BY edit_seq").fetchall())
    edit = next(edits, None)

    def apply_through(seq):
        nonlocal edit
        while edit is not None and edit["after_seq"] == seq:
            apply_recorded_edit(dest, edit)
            edit = next(edits, None)

    apply_through(0)
    for seq, msg in enumerate(messages, 1):
        row = append_message(dest, **msg, reader=reader, hook=hook)
        saved = source.execute(
            """SELECT m.status,c.final_read FROM messages m
                LEFT JOIN llm_calls c ON m.id=c.message_id AND c.final_read IS NOT NULL
                WHERE m.seq=?""",
            (seq,),
        ).fetchone()
        if saved is None or row["status"] != saved["status"]:
            raise InputError(f"재생 메시지 m{seq}의 처리 상태가 다릅니다")
        actual = dest.execute(
            "SELECT final_read FROM llm_calls WHERE message_id=? AND final_read IS NOT NULL",
            (row["message"],),
        ).fetchone()
        if hold_count(json.loads(actual[0]) if actual else None) != hold_count(
            json.loads(saved["final_read"]) if saved["final_read"] else None
        ):
            raise InputError(f"재생 메시지 m{seq}의 보류 수가 다릅니다")
        yield row
        apply_through(seq)
    reader.finish()
    if edit is not None:
        raise InputError("적용하지 않은 사용자 고침이 남았습니다")


def rebuild_dialogue(source_path, destination, *, hook=None):
    destination = Path(destination)
    with closing(open_dialogue(source_path, readonly=True)) as source, transaction(source):
        key = source.execute("SELECT dialogue_id FROM dialogue_info").fetchone()[0]
        with new_output(destination, key) as dest:
            rows = source.execute(
                "SELECT speaker_name AS speaker,text,role FROM messages ORDER BY seq"
            )
            for _ in replay_messages(source, dest, (dict(row) for row in rows), hook=hook):
                pass
    return destination
