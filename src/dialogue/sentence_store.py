"""원문에 속한 문장과 조각을 순서대로 저장한다."""

from dataclasses import dataclass, field

from src.dialogue.db import encode
from src.dialogue.entities import effective_catalog, names_in
from src.dialogue.sentences import count_scope, simple_sentence


@dataclass
class SentenceBatch:
    items: dict = field(default_factory=dict)
    paths: dict = field(default_factory=dict)
    revision_sources: dict = field(default_factory=dict)
    deferred: set = field(default_factory=set)


def next_leaf(db, message_id):
    # 번호를 다시 쓰지 않는다. 같은 원문의 다시 만든 문장도 다음 번호를 받는다.
    count = db.execute("SELECT count(*) FROM sentences WHERE id GLOB ?", (message_id + ".s[0-9]*",))
    return f"{message_id}.s{count.fetchone()[0] + 1}"


def insert_sentence(
    db, key, origin, speaker, spans, *, item=None, message=None, parent=None, replaced=None
):
    db.execute(
        """INSERT INTO sentences(id,origin,message_id,parent_id,replaced_id,speaker_id,spans,
                                 hearsay,source_id,status,read_item,created_seq)
           VALUES (?,?,?,?,?,?,?,?,?,'new',?,(SELECT max(seq) FROM messages))""",
        (
            key,
            origin,
            message,
            parent,
            replaced,
            speaker,
            encode(spans),
            bool(item and item["hearsay"]),
            item["source"] if item else speaker,
            encode(item) if item else None,
        ),
    )


def finish_sentence(db, key, item, names):
    text, reason = None, None
    if item["kind"] == "claim":
        status, text = "simple", simple_sentence(item, names)
    elif item["kind"] == "held":
        status, reason = "held", item["reason"]
    else:
        status = "no_proposition"
    db.execute(
        "UPDATE sentences SET status=?,simple_text=?,hold_reason=? WHERE id=?",
        (status, text, reason, key),
    )
    for fill in item.get("fills", ()):
        db.execute(
            "INSERT OR IGNORE INTO fills VALUES (?,?,?)",
            (key, fill["from"]["sentence_id"], fill["field"]),
        )


def scoped_item(item, db=None):
    if (
        item["kind"] != "claim"
        or item["condition_kind"] == "even_if"
        or not any(f["kind"] == "count" for f in item["conditions"])
    ):
        return item
    targets = {
        (row["predicate"], row["event"])
        for row in (effective_catalog(db)["targets"].values() if db is not None else ())
        if not row.get("excluded") and (row["subject"] or "").startswith("p")
    }
    scope = count_scope(item, targets)
    if scope is None:
        return dict(
            item,
            kind="held",
            reason="인원 조건에서 셀 대상의 서술과 사건을 하나로 정할 수 없습니다",
        )
    return dict(item, count_scope=scope)


def leaves(item):
    if (
        item["kind"] == "claim"
        and item["result_join"] == "all"
        and len(item["results"]) > 1
        and item["condition_kind"] not in ("only_if", "iff")
    ):
        return [dict(item, results=[result]) for result in item["results"]]
    return [item]


def finish_parts(db, key, item, names, spans):
    parts = leaves(item)
    if len(parts) == 1:
        finish_sentence(db, key, item, names)
        return
    db.execute("UPDATE sentences SET status='split' WHERE id=?", (key,))
    for part in parts:
        leaf = next_leaf(db, key.partition(".")[0])
        insert_sentence(db, leaf, "split", item["speaker"], spans, item=part, parent=key)
        finish_sentence(db, leaf, part, names)


def contains(spans, quotes):
    return bool(quotes) and all(
        any(
            s["message"] == q["message"] and s["start"] <= q["start"] and q["end"] <= s["end"]
            for s in spans
        )
        for q in quotes
    )


def other_half(old, combined):
    """두 메시지를 인용한 merge에서 앞 칸을 그대로 떼어 낼 수 있을 때의 뒤 칸."""
    if not old or not combined["conditions"] or not combined["results"]:
        return None
    if old.get("conditions") and not old.get("results"):
        keys = ("conditions", "condition_kind", "condition_join")
        rest = dict(conditions=[], condition_kind=None, condition_join=None)
    elif old.get("results") and not old.get("conditions") and old["kind"] == "claim":
        keys = ("results", "result_join")
        rest = dict(kind="held", reason="결과 없는 조건 조각", results=[], result_join=None)
    else:
        return None
    if all(old[k] == combined[k] for k in keys):
        return dict(combined, **rest)
    return None


def make_sentences(db, message, checked):
    mid, speaker = message["id"], message["speaker_id"]
    whole = [dict(message=mid, quote=message["text"], start=0, end=len(message["text"]))]
    entries = [scoped_item(item, db) for item in checked.items]
    item_paths = [f"items[{i}]" for i in checked.item_indices]
    for hold in checked.holds:
        if hold["owner"].startswith("new_entities.") and entries:
            continue  # 선언 오류의 기록은 llm_calls에 남는다.
        spans = [s for s in hold.get("evidence", []) if s["message"] == mid]
        entries.append(
            dict(
                kind="held",
                reason=hold["reason"],
                speaker=speaker,
                source=speaker,
                hearsay=False,
                evidence=spans or whole,
            )
        )

    batch = SentenceBatch()
    sources = {}
    parts = set()
    for i, change in enumerate(checked.revisions):
        quotes = [s for s in change["replacement"]["evidence"] if s["message"] == mid]
        matches = [
            j
            for j, item in enumerate(entries)
            if any(
                a["start"] < b["end"] and b["start"] < a["end"]
                for a in item["evidence"]
                for b in quotes
            )
        ]
        if not matches:
            matches = [len(entries)]
            parts.add(matches[0])
            part = dict(
                kind="no_proposition",
                reason="other",
                speaker=speaker,
                source=speaker,
                hearsay=False,
                evidence=quotes,
            )
            if change["kind"] == "merge":
                # 현재 인용을 별도로 읽은 항목이 없어서는 묶음을 확인할 수 없다.
                part.update(kind="held", reason="현재 조건 또는 결과 조각을 따로 읽지 못했습니다")
                entries.append(part)
                continue
            entries.append(part)
        if len(matches) == 1 and contains(entries[matches[0]]["evidence"], quotes):
            j = matches[0]
            if change["kind"] != "merge" and len(leaves(entries[j])) > 1:
                continue
            if (
                entries[j].get("kind") == "no_proposition"
                and entries[j].get("reason") == "other"
                or (
                    change["kind"] == "merge"
                    and entries[j].get("conditions")
                    and not entries[j].get("results")
                )
            ):
                parts.add(j)
            sources[i] = j

    merged = {j for i, j in sources.items() if checked.revisions[i]["kind"] == "merge"}
    fragments = [
        (j, leaf)
        for j, item in enumerate(entries)
        for leaf in ([item] if j in merged else leaves(item))
    ]
    parent = None
    if len(fragments) > 1:
        parent = mid + ".root"
        insert_sentence(db, parent, "message", speaker, whole, message=mid)
        db.execute("UPDATE sentences SET status='split' WHERE id=?", (parent,))
    names = names_in(db)
    order = sorted(
        fragments,
        key=lambda pair: min(
            (q["start"] for q in pair[1]["evidence"]), default=len(message["text"])
        ),
    )
    part_count = 0
    for j, item in order:
        if j in parts:
            part_count += 1
            key = f"{mid}.part{part_count}"
        else:
            key = next_leaf(db, mid)
        insert_sentence(
            db,
            key,
            "split" if parent else "message",
            speaker,
            item["evidence"],
            item=item,
            message=None if parent else mid,
            parent=parent,
        )
        batch.items[key] = item
        if j < len(item_paths):
            batch.paths[key] = item_paths[j]
        for i, index in sources.items():
            if index == j:
                batch.revision_sources[i] = key
                if checked.revisions[i]["kind"] == "merge":
                    batch.deferred.add(key)
        if key not in batch.deferred:
            finish_sentence(db, key, item, names)
    return batch
