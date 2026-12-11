"""기록한 응답을 입력 순서에 맞춰 다시 읽고 원문을 빈 DB에 넣는다."""

import json
import os
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from src.dialogue.db import InputError, create_dialogue, open_dialogue, transaction
from src.dialogue.edits import apply_recorded_edit
from src.dialogue.pipeline import append_message
from src.dialogue.readers import CallFailure, Reply


class ReplayReader:
    def __init__(self, db):
        self.dialogue_id = db.execute("SELECT dialogue_id FROM dialogue_info").fetchone()[0]
        self.rows = iter(db.execute("SELECT * FROM llm_calls ORDER BY last_seq,attempt").fetchall())

    def read(self, req):
        row = next(self.rows, None)
        if row is None:
            raise InputError("저장한 호출 기록이 부족합니다")
        ctx = req.context
        ids = {kind: [r["id"] for r in rows] for kind, rows in ctx["entities"].items()}
        ids.update(
            sentences=[r["id"] for r in ctx["sentences"]], predicates=ctx["known_predicates"]
        )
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
        return Reply(row["raw_text"], row["response_model"])

    def finish(self):
        if next(self.rows, None) is not None:
            raise InputError("사용하지 않은 호출 기록이 남았습니다")


def replay_messages(source, dest, messages, *, hook=None):
    """주어진 원문 순서에 맞춰 저장한 호출과 사용자 고침을 함께 적용한다."""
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
        yield append_message(dest, **msg, reader=reader, hook=hook)
        apply_through(seq)
    reader.finish()
    if edit is not None:
        raise InputError("적용하지 않은 사용자 고침이 남았습니다")


def rebuild_dialogue(source_path, destination, *, hook=None):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    with (
        closing(open_dialogue(source_path, readonly=True)) as source,
        transaction(source),
        TemporaryDirectory(dir=destination.parent) as tmp,
    ):
        key = source.execute("SELECT dialogue_id FROM dialogue_info").fetchone()[0]
        path = Path(tmp) / "rebuilt.sqlite"
        with closing(create_dialogue(path, key)) as dest:
            rows = source.execute(
                "SELECT speaker_name AS speaker,text,role FROM messages ORDER BY seq"
            )
            for _ in replay_messages(source, dest, (dict(row) for row in rows), hook=hook):
                pass
        os.link(path, destination)
    return destination
