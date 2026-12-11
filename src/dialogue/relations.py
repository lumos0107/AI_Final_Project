"""발언의 정정과 앞 문장의 재처리를 메시지 트랜잭션 안에서 적용한다."""

import json
import re
from collections import Counter

from src.dialogue.entities import effective_catalog, names_in
from src.dialogue.propositions import CannotForm, compile_item, write_propositions
from src.dialogue.sentence_store import (
    contains,
    finish_sentence,
    insert_sentence,
    leaves,
    next_leaf,
    other_half,
    scoped_item,
)


def note(checked, path, prior, reason):
    checked.processing_notes.append(dict(path=path, prior=prior, reason=reason))


def sentence(db, key):
    return dict(db.execute("SELECT * FROM sentences WHERE id=?", (key,)).fetchone())


def has_correction(db, key):
    return db.execute("SELECT 1 FROM corrections WHERE earlier_sentence_id=?", (key,)).fetchone()


def party_to_hearsay(db, old, who, at_seq=None):
    if not old["hearsay"]:
        return False
    slots = json.loads(old["read_item"])
    subjects = {r.get("subject") for r in slots.get("results", ())}
    if subjects == {who} or old["source_id"] == who:
        return True
    catalog = effective_catalog(db, at_seq=at_seq)
    candidates = {old["source_id"]}
    if len(subjects) == 1:
        candidates.update(subjects)
    return any(external_matches(catalog, key, who) for key in candidates)


def external_matches(catalog, key, who):
    external = catalog["external"].get(key)
    if not external or external.get("excluded"):
        return False
    names = {external["name"], *external["aliases"]}
    matches = [
        p["id"]
        for p in catalog["people"].values()
        if not p.get("excluded") and names.intersection([p["name"], *p["aliases"]])
    ]
    return matches == [who]


def withdraws(item, old):
    # 철회 의사는 현재 발언의 인용에서 확인한다. 단순한 재지시·질문·취소의 부정은 제외한다.
    text = " ".join(s["quote"] for s in item["evidence"])
    text = re.sub(r"「[^」]*」|“[^”]*”|‘[^’]*’", "", text)
    if text.rstrip().endswith("?") or re.search(
        r"(?:취소|철회|정정)\s*없이|(?:취소|철회|정정)(?:하지\s*(?:않|마)|\s*(?:안|못))|(?:안|못)\s*(?:취소|철회|정정)",
        text,
    ):
        return False
    if re.search(
        r"(?:^|[\s,.!?])(?:아니(?:요|야|다)?|아뇨|"
        r"(?:취소|철회|정정)(?:할래요?|할게요?|합니다|해요?|했어요?|하겠습니다|한다|함)?|"
        r"거둘게요?|거둡니다|거두겠습니다)(?=[\s,.!]|$)",
        text,
    ):
        return True
    # '못 감'처럼 새 단정 자체가 같은 약속을 명시적으로 철회하는 경우.
    if not old["read_item"] or item["conditions"] or len(item["results"]) != 1:
        return False
    new = item["results"][0]
    prior = json.loads(old["read_item"]).get("results", ())
    return (
        new.get("negation") == "못"
        and "못" in text
        and any(dict(new, negation=None) == fact for fact in prior)
    )


def correction_problem(db, item, old, at_seq=None):
    if item["relation"]["kind"] == "add":
        return "더함으로 읽은 발언입니다"
    elif item["kind"] == "no_proposition" and item["reason"] != "cancellation":
        return "취소하는 발언이 아닙니다"
    elif item["conditions"] and not item["results"]:
        return "결과 없는 조건 조각입니다"
    elif old["speaker_id"] != item["speaker"] and not party_to_hearsay(
        db, old, item["speaker"], at_seq
    ):
        return "같은 화자 또는 전언의 당사자가 아닙니다"
    elif not withdraws(item, old):
        return "앞말을 분명히 거두는 표현이 없습니다"
    return None


def apply_corrections(db, batch, checked):
    for key, item in batch.items.items():
        relation = item.get("relation")
        if not relation:
            continue
        prior = relation["prior"]["sentence_id"]
        old = sentence(db, prior)
        reason = correction_problem(db, item, old)
        if not reason:
            # 앞 순번 검사는 anchor에서 끝났다. 다른 정정 행은 지우지 않는다.
            db.execute("INSERT INTO corrections VALUES (?,?)", (key, prior))
            continue
        note(checked, batch.paths[key] + ".relation", prior, reason)


def changed_fills(db, before, after):
    """원래 빌린 값의 위치가 하나로 정해지는 변경만 허용한다."""
    if any(before[k] != after[k] for k in ("condition_kind", "condition_join", "result_join")):
        return None
    positions = {}
    for group in ("conditions", "results"):
        if len(before[group]) != len(after[group]):
            return None
        for i, fact in enumerate(before[group]):
            positions[group, i] = fact
    allowed = {}
    for fill in before.get("fills", []):
        field = fill["field"]
        source = sentence(db, fill["from"]["sentence_id"])
        prior = json.loads(source["read_item"] or "{}")
        facts = prior.get("conditions", []) + prior.get("results", [])
        candidates = [
            pos
            for pos, f in positions.items()
            if f["kind"] == "fact" and (field == "content" or field in f)
        ]
        if len(candidates) > 1:
            if field == "content":
                candidates = [pos for pos in candidates if positions[pos] in facts]
            else:
                values = {f[field] for f in facts if f.get(field) is not None}
                candidates = [pos for pos in candidates if positions[pos][field] in values]
        if len(candidates) == 1:
            for key in ("subject", "event", "predicate") if field == "content" else (field,):
                allowed.setdefault((candidates[0], key), set()).add(field)
    changed = set()
    for pos, old in positions.items():
        new = after[pos[0]][pos[1]]
        for key in old.keys() | new.keys():
            if old.get(key) != new.get(key):
                fields = allowed.get((pos, key))
                if not fields:
                    return None
                changed.update(fields)
    return changed or None


def same_amount_claim(before, after):
    for key in ("condition_kind", "condition_join", "result_join"):
        if before[key] != after[key]:
            return False
    for group in ("conditions", "results"):
        if len(before[group]) != len(after[group]):
            return False
        for old, new in zip(before[group], after[group], strict=True):
            if old.get("basis") == "unknown" and new.get("basis") in ("per_person", "total"):
                new = dict(new, basis="unknown")
            if old != new:
                return False
    return True


def revision_problem(db, change, old, current, mid):
    kind, replacement = change["kind"], change["replacement"]
    if old["status"] not in ("simple", "held", "proposition") or has_correction(db, old["id"]):
        return "이미 정정·대체됐거나 다시 만들 수 없는 문장입니다"
    if replacement["kind"] != "claim":
        return "새 칸으로 단순 문장을 만들 수 없습니다"
    prior_msg = change["prior"]["message"]
    quotes = [q for q in replacement["evidence"] if q["message"] == prior_msg]
    if not contains(json.loads(old["spans"]), quotes):
        return "변경 제안이 앞 문장의 원문 범위를 벗어났습니다"
    before = json.loads(old["read_item"]) if old["read_item"] else {}
    if kind != "merge" and replacement.get("relation") != before.get("relation"):
        return "앞 문장과의 정정 관계가 달라졌습니다"
    if kind == "release_hold":
        if old["status"] != "held":
            return "앞 문장이 보류 상태가 아닙니다"
        if any(
            f.get("basis") == "unknown"
            for f in before.get("results", []) + before.get("conditions", [])
        ) and not same_amount_claim(before, replacement):
            return "금액의 단위 이외에 달라진 칸이 있습니다"
        return None
    if kind == "retarget":
        return None if changed_fills(db, before, replacement) else "앞 채움 대상의 변경이 아닙니다"

    # 뒤 조각의 역할은 칸의 차이와 원문 소속으로 확인한다.
    if int(prior_msg[1:]) + 1 != int(mid[1:]) or old["speaker_id"] != current["speaker"]:
        return "같은 화자의 이웃한 두 발언이 아닙니다"
    if {s["message"] for s in replacement["evidence"]} != {prior_msg, mid}:
        return "묶음의 두 인용 소속이 맞지 않습니다"
    half = other_half(before, replacement)
    if half is None or current.get("relation") or replacement["relation"]:
        return "결과 없는 조건 조각과 결과 발언 한 쌍이 아닙니다"
    keys = ("conditions", "results", "condition_kind", "condition_join", "result_join")
    if any(half[k] != current.get(k) for k in keys):
        return "현재 발언이 묶음에서 앞 칸을 뺀 나머지와 다릅니다"
    return None


def install_replacement(db, mid, source, change, old, names):
    item = change["replacement"]
    merge = change["kind"] == "merge"
    before = json.loads(old["read_item"] or "{}")
    old_fills = before.get("fills", [])
    fills = item["fills"].copy()
    if merge:
        old_fills = old_fills + json.loads(sentence(db, source)["read_item"]).get("fills", [])
        inside = {s["message"] for s in item["evidence"]}
        fills = [f for f in fills if f["from"]["message"] not in inside]
        old_fills = [f for f in old_fills if f["from"]["message"] not in inside]
    else:
        item = dict(item, hearsay=bool(old["hearsay"]), source=old["source_id"])
        if change["kind"] == "retarget":
            changed = changed_fills(db, before, item)
            obsolete = {
                (f["field"], f["from"]["sentence_id"]) for f in old_fills if f["field"] in changed
            }
            fills = [f for f in fills if (f["field"], f["from"]["sentence_id"]) not in obsolete]
            old_fills = [f for f in old_fills if f["field"] not in changed]
    explicit = {f["field"] for f in fills}
    for fill in old_fills:
        if (merge or fill["field"] not in explicit) and fill not in fills:
            fills.append(fill)
    if not merge and "count_scope" in before:
        item = dict(item, count_scope=before["count_scope"])
    item = scoped_item(dict(item, fills=fills))
    position = mid if merge else old["id"].split(".")[0]
    key = next_leaf(db, position)
    spans = item["evidence"] if merge else json.loads(old["spans"])
    insert_sentence(
        db,
        key,
        "merge" if merge else "rebuilt",
        old["speaker_id"],
        spans,
        item=item,
        message=None if merge else old["message_id"],
        parent=None if merge else old["parent_id"],
        replaced=old["id"],
    )
    if merge:
        db.executemany(
            "INSERT INTO merge_sources VALUES (?,?,?)", [(key, 1, old["id"]), (key, 2, source)]
        )
    else:
        db.execute(
            """INSERT INTO merge_sources SELECT ?,position,source_sentence_id
                      FROM merge_sources WHERE merged_id=?""",
            (key, old["id"]),
        )
    parts = leaves(item)
    if len(parts) > 1:
        db.execute("UPDATE sentences SET status='split' WHERE id=?", (key,))
    for part in parts:
        leaf = key
        if len(parts) > 1:
            leaf = next_leaf(db, position)
            insert_sentence(db, leaf, "split", old["speaker_id"], spans, item=part, parent=key)
        finish_sentence(db, leaf, part, names)
    db.execute("UPDATE sentences SET status='replaced' WHERE id=?", (old["id"],))


def reprocess_sentences(db, message, batch, checked):
    changes = checked.revisions
    targets = Counter(c["prior"]["sentence_id"] for c in changes)
    merge_sources = Counter(
        batch.revision_sources.get(i) for i, c in enumerate(changes) if c["kind"] == "merge"
    )
    consumed = set()
    names = names_in(db)
    order = sorted(
        range(len(changes)),
        key=lambda i: (int(changes[i]["prior"]["message"][1:]), changes[i]["prior"]["start"], i),
    )
    for i in order:
        change = changes[i]
        prior = change["prior"]["sentence_id"]
        source = batch.revision_sources.get(i)
        old = sentence(db, prior)
        if targets[prior] > 1:
            problem = "같은 앞 문장에 대체 제안이 여럿입니다"
        elif not source or (change["kind"] == "merge" and merge_sources[source] != 1):
            problem = "현재 조각을 하나로 정할 수 없습니다"
        else:
            problem = revision_problem(db, change, old, batch.items[source], message["id"])
        if problem:
            note(checked, f"revisions[{checked.revision_indices[i]}]", prior, problem)
            continue
        install_replacement(db, message["id"], source, change, old, names)
        if change["kind"] == "merge":
            consumed.add(source)
    for key, item in batch.items.items():
        if key not in batch.deferred:
            continue
        if key in consumed:
            item = dict(item, kind="no_proposition")
        elif ".part" in key:
            item = dict(item, kind="held", reason="묶음을 확인할 수 없는 조각")
        finish_sentence(db, key, item, names)

    limits = write_propositions(db)
    waiting = db.execute(
        """SELECT * FROM sentences WHERE status='held' AND waiting_for_limit=1
           AND NOT EXISTS (SELECT 1 FROM corrections WHERE earlier_sentence_id=sentences.id)
           ORDER BY rowid""",
    ).fetchall()
    released = False
    for old in waiting:
        item = json.loads(old["read_item"])
        try:
            compile_item(item, limits, names)
        except CannotForm:
            continue
        change = dict(kind="release_hold", replacement=item)
        install_replacement(db, message["id"], None, change, old, names)
        released = True
    if released:
        write_propositions(db)
