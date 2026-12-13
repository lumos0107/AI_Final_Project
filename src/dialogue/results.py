"""현재 DB에서 원문 한 건과 그 자리에 속한 문장·조각을 읽는다."""

import json
from contextlib import nullcontext

from src.dialogue.db import InputError, transaction


def message_result(db, message_id):
    with nullcontext() if db.in_transaction else transaction(db):
        message = db.execute("SELECT * FROM messages WHERE id=?", (message_id,)).fetchone()
        if message is None:
            raise InputError(f"없는 메시지입니다: {message_id}")
        result = dict(
            id=message_id,
            seq=message["seq"],
            speaker=message["speaker_name"],
            text=message["text"],
            status=message["status"],
            failure=None,
            sentences=[],
        )
        final = db.execute(
            "SELECT final_read FROM llm_calls WHERE message_id=? AND final_read IS NOT NULL",
            (message_id,),
        ).fetchone()
        if final:
            read = json.loads(final["final_read"])
            if notes := read.get("processing_notes"):
                result["processing_notes"] = notes
            declarations = [
                hold for hold in read.get("holds", []) if hold["owner"].startswith("new_entities.")
            ]
            if declarations:
                result["declaration_holds"] = declarations
        if message["status"] == "failed":
            result["failure"] = dict(code=message["failure_code"], reason=message["failure_reason"])
            return result

        rows = db.execute(
            """
            WITH RECURSIVE owned(id) AS (
                SELECT id FROM sentences WHERE message_id=?
                UNION SELECT s.id FROM sentences s JOIN owned ON s.parent_id=owned.id
                UNION SELECT m.merged_id FROM merge_sources m
                      JOIN owned ON m.source_sentence_id=owned.id
            )
            SELECT s.id,s.origin,s.parent_id,s.replaced_id,s.spans,s.simple_text,s.formula,
                   s.hearsay,s.source_id,s.status,s.hold_reason
            FROM sentences s JOIN owned USING(id) ORDER BY s.rowid""",
            (message_id,),
        )
        for row in rows:
            sentence = dict(row)
            key = row["id"]
            sentence.update(
                spans=json.loads(row["spans"]),
                hearsay=bool(row["hearsay"]),
                formula=json.loads(row["formula"]) if row["formula"] else None,
                corrects=[
                    r[0]
                    for r in db.execute(
                        "SELECT earlier_sentence_id FROM corrections WHERE later_sentence_id=? "
                        "ORDER BY earlier_sentence_id",
                        (key,),
                    )
                ],
                corrected_by=[
                    r[0]
                    for r in db.execute(
                        "SELECT later_sentence_id FROM corrections WHERE earlier_sentence_id=? "
                        "ORDER BY later_sentence_id",
                        (key,),
                    )
                ],
                merge_sources=[
                    r[0]
                    for r in db.execute(
                        "SELECT source_sentence_id FROM merge_sources WHERE merged_id=? "
                        "ORDER BY position",
                        (key,),
                    )
                ],
                fills=[
                    dict(r)
                    for r in db.execute(
                        "SELECT field,from_sentence_id FROM fills WHERE sentence_id=? "
                        "ORDER BY from_sentence_id,field",
                        (key,),
                    )
                ],
                atom_ids=[
                    r[0]
                    for r in db.execute(
                        "SELECT atom_id FROM sentence_atoms WHERE sentence_id=? ORDER BY atom_id",
                        (key,),
                    )
                ],
            )
            result["sentences"].append(sentence)
        # 원문 위치가 같은 부모·자식과 같은 자리에 생긴 대체 행은 생성 순서를 따른다.
        result["sentences"].sort(
            key=lambda s: min(
                (q["start"] for q in s["spans"] if q["message"] == message_id),
                default=len(message["text"]),
            )
        )
        return result
