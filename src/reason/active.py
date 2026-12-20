"""그 시점의 DB에서 빠진 문장을 거르고 활성 명제와 근거 메시지를 꺼낸다(04 문서 11장)."""

import json
from contextlib import nullcontext
from dataclasses import dataclass

from src.dialogue.db import transaction


@dataclass(frozen=True)
class Premise:
    id: str
    sentence: str
    formula: dict  # 저장 나무. 인원 조건은 아직 규칙과 k
    speaker: str
    hearsay: bool  # 자기나 기댄 문장 가운데 전해 들은 말이 있음
    evidence: tuple[str, ...]


@dataclass(frozen=True)
class Dropped:
    id: str
    reason: str  # corrected, replaced, dependency, empty_scope
    by: str | None  # 정정한 문장, 대신한 문장, 빠진 기댄 문장


def read_premises(db):
    """활성 명제(원문 순번, 원문 위치 순)와 빠진 문장을 돌려준다. 전해 들은 말은 거르지 않는다."""
    with nullcontext() if db.in_transaction else transaction(db):
        rows = {r["id"]: r for r in db.execute("SELECT rowid AS n,* FROM sentences ORDER BY rowid")}
        seqs = {r["id"]: r["seq"] for r in db.execute("SELECT id,seq FROM messages")}
        sources = {}
        for r in db.execute("SELECT * FROM merge_sources ORDER BY merged_id,position"):
            sources.setdefault(r["merged_id"], []).append(r["source_sentence_id"])
        corrected = {}
        for r in db.execute("SELECT * FROM corrections ORDER BY later_sentence_id"):
            corrected.setdefault(r["earlier_sentence_id"], r["later_sentence_id"])
    successor = {r["replaced_id"]: key for key, r in rows.items() if r["replaced_id"]}

    def leans_on(key):
        parent = rows[key]["parent_id"]
        return ([parent] if parent else []) + sources.get(key, [])

    def leads_to(old, key):
        while old in successor:
            old = successor[old]
            if old == key:
                return True
        return False

    dropped = {}

    def drop(key):
        if key not in dropped:
            dropped[key] = None  # 관계는 앞 문장만 가리키므로 돌아오지 않는다
            if key in corrected:
                dropped[key] = Dropped(key, "corrected", corrected[key])
            elif rows[key]["status"] == "replaced":
                dropped[key] = Dropped(key, "replaced", successor.get(key))
            else:
                for other in leans_on(key):
                    # 묶은 문장은 자기가 대신한 출처 때문에 빠지지 않는다.
                    # 그 묶은 문장을 다시 만든 문장도 같다.
                    mine = other not in corrected and leads_to(other, key)
                    lost = any(drop(d) for d in leans_on(other)) if mine else drop(other)
                    if lost:
                        dropped[key] = Dropped(key, "dependency", other)
                        break
        return dropped[key]

    def closure(key):
        seen, todo = [], [key]
        while todo:
            item = todo.pop()
            if item not in seen:
                seen.append(item)
                todo.extend(leans_on(item))
        return seen

    def position(key):
        spans = json.loads(rows[key]["spans"])
        first = min(spans, key=lambda s: (seqs[s["message"]], s["start"]))
        return seqs[first["message"]], first["start"], rows[key]["n"]

    premises, out = [], []
    for key, row in rows.items():
        if row["status"] != "proposition" and not (row["status"] == "replaced" and row["formula"]):
            continue
        gone = drop(key)
        if gone:
            out.append(gone)
            continue
        related = closure(key)
        messages = {rows[k]["message_id"] for k in related if rows[k]["message_id"]}
        # 보류를 풀어 준 메시지처럼, 앞 문장을 고쳐 쓰게 한 메시지도 근거에 넣는다.
        by_seq = {seq: mid for mid, seq in seqs.items()}
        messages |= {by_seq[rows[k]["created_seq"]] for k in related if rows[k]["replaced_id"]}
        premises.append(
            Premise(
                id=key,
                sentence=row["simple_text"],
                formula=json.loads(row["formula"]),
                speaker=row["speaker_id"],
                hearsay=any(rows[k]["hearsay"] for k in related),
                evidence=tuple(sorted(messages, key=seqs.__getitem__)),
            )
        )
    premises.sort(key=lambda p: position(p.id))
    return premises, out
