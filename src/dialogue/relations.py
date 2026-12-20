"""발언의 정정과 앞 문장의 재처리를 메시지 트랜잭션 안에서 적용한다."""

import json
import re
from collections import Counter

from src.dialogue.entities import effective_catalog, names_in
from src.dialogue.propositions import CannotForm, compile_item, write_propositions
from src.dialogue.sentence_store import (
    contains,
    finish_parts,
    insert_sentence,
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
    if not old["read_item"] or len(item["results"]) != 1:
        return False
    prior = json.loads(old["read_item"])
    new = item["results"][0]
    if item["conditions"]:
        # 같은 화자가 자기 약속을 되풀이하면서 다른 사람의 참석 조건을 붙인다.
        conditions = item["conditions"]
        return (
            item["kind"] == prior.get("kind") == "claim"
            and item["condition_kind"] == "if"
            and not item["hearsay"]
            and not prior.get("hearsay")
            and not prior.get("conditions")
            and prior.get("results") == [new]
            and new.get("subject") == item["speaker"] == old["speaker_id"]
            and new["predicate"] == "참석"
            and new["negation"] is None
            and len(conditions) == 1
            and conditions[0].get("subject") not in (None, item["speaker"])
            and dict(conditions[0], subject=new["subject"]) == new
        )
    negation = new.get("negation")
    explicit = (negation == "못" and "못" in text) or (
        negation == "안" and re.search(r"(?<!\w)안", text) is not None
    )
    return explicit and any(dict(new, negation=None) == fact for fact in prior.get("results", ()))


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
    if not before.get("fills") or any(
        before.get(k) != after[k] for k in ("condition_kind", "condition_join", "result_join")
    ):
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
            if (field == "content" and f["kind"] == "fact") or field in f
        ]
        if len(candidates) > 1:
            if field == "content":
                candidates = [pos for pos in candidates if positions[pos] in facts]
            else:
                values = {f[field] for f in facts if f.get(field) is not None}
                candidates = [pos for pos in candidates if positions[pos][field] in values]
        if len(candidates) == 1:
            for key in ("subject", "event", "predicate") if field == "content" else (field,):
                allowed.setdefault((candidates[0], key), set()).add((field, source["id"]))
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


def preserves_held_slots(before, after):
    basis_only = any(
        fact.get("basis") == "unknown"
        for group in ("conditions", "results")
        for fact in before.get(group, [])
    )
    for group, join in (("conditions", "condition_join"), ("results", "result_join")):
        facts = before.get(group, [])
        if not facts:
            if after[group] and (basis_only or (group == "conditions" and before.get("results"))):
                return False
            continue
        if before[join] != after[join] or len(facts) != len(after[group]):
            return False
        if group == "conditions" and before["condition_kind"] != after["condition_kind"]:
            return False
        for old, new in zip(facts, after[group], strict=True):
            if old.keys() != new.keys():
                return False
            for key, value in old.items():
                if value == new[key] or (
                    not basis_only and key in ("subject", "event") and value is None
                ):
                    continue
                if key == "basis" and value == "unknown" and new[key] in ("per_person", "total"):
                    continue
                return False
    return True


def matches_merge_part(before, current, half):
    """현재 조각에서 비어 있던 주어와 사건만 앞 문장의 같은 칸에서 빌릴 수 있다."""
    keys = ("condition_kind", "condition_join", "result_join")
    if any(half[k] != current.get(k) for k in keys):
        return False
    prior = before.get("conditions", []) + before.get("results", [])
    for group in ("conditions", "results"):
        facts = current.get(group)
        if facts is None or len(facts) != len(half[group]):
            return False
        for part, merged in zip(facts, half[group], strict=True):
            if part.keys() != merged.keys():
                return False
            for field, value in part.items():
                if value == merged[field]:
                    continue
                if value is not None or field not in ("subject", "event"):
                    return False
                if not any(fact.get(field) == merged[field] for fact in prior):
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
    if kind != "merge" and any(
        fill["from"]["message"] == old["id"].partition(".")[0]
        for fill in replacement.get("fills", []) + before.get("fills", [])
    ):
        return "다시 만든 문장이 자기 원문을 채움으로 가리킵니다"
    if kind == "release_hold":
        if old["status"] != "held":
            return "앞 문장이 보류 상태가 아닙니다"
        if old["waiting_for_limit"]:
            if any(f["kind"] == "measure_value" for f in before.get("results", [])):
                return "비교 기준을 기다리는 값은 저장한 칸으로 다시 계산합니다"
            return "비교 기준을 기다리는 금액은 저장한 칸으로 다시 계산합니다"
        if not preserves_held_slots(before, replacement):
            return "보류 당시 이미 정해진 칸이 달라졌습니다"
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
    if not matches_merge_part(before, current, half):
        return "현재 발언이 묶음에서 앞 칸을 뺀 나머지와 다릅니다"
    result_part = before if before.get("results") else current
    for fragment in (before, current):
        if fragment is result_part or fragment.get("hearsay"):
            if (fragment["hearsay"], fragment["source"]) != (
                replacement["hearsay"],
                replacement["source"],
            ):
                return "묶음에서 조각의 전언이나 원출처가 달라졌습니다"
    return None


def revised_count_scope(before, after):
    pairs = [
        (old, new)
        for group in ("conditions", "results")
        for old, new in zip(before[group], after[group], strict=True)
    ]
    scope = []
    for field, previous in zip(("predicate", "event"), before["count_scope"], strict=True):
        changes = {
            new[field]
            for old, new in pairs
            if field in old and old[field] == previous and new[field] != previous
        }
        if len(changes) > 1:
            return None
        scope.append(next(iter(changes), previous))
    return scope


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
            obsolete = changed_fills(db, before, item)
            fills = [f for f in fills if (f["field"], f["from"]["sentence_id"]) not in obsolete]
            old_fills = [
                f for f in old_fills if (f["field"], f["from"]["sentence_id"]) not in obsolete
            ]
    explicit = {f["field"] for f in fills}
    for fill in old_fills:
        if (
            change["kind"] != "release_hold" or fill["field"] not in explicit
        ) and fill not in fills:
            fills.append(fill)
    if not merge and before.get("count_scope"):
        scope = (
            revised_count_scope(before, item)
            if change["kind"] == "retarget"
            else before["count_scope"]
        )
        item = dict(item, count_scope=scope)
    item = scoped_item(dict(item, fills=fills), db)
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
    finish_parts(db, key, item, names, spans)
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
        finish_parts(db, key, item, names, item["evidence"])

    limits = write_propositions(db)
    amounts = db.execute("""
        WITH RECURSIVE inactive(id) AS (
            SELECT id FROM sentences WHERE status='replaced'
            UNION SELECT earlier_sentence_id FROM corrections
            UNION SELECT s.id FROM sentences s JOIN inactive i ON s.parent_id=i.id
            UNION SELECT m.merged_id FROM merge_sources m
                  JOIN inactive i ON m.source_sentence_id=i.id JOIN sentences s ON s.id=m.merged_id
                  WHERE m.source_sentence_id IS NOT s.replaced_id
        )
        SELECT * FROM sentences s WHERE s.id NOT IN (SELECT id FROM inactive) AND
            ((s.status='held' AND s.waiting_for_limit=1) OR (s.status='proposition' AND EXISTS (
                SELECT 1 FROM json_each(s.read_item,'$.results') r
                WHERE json_extract(r.value,'$.kind') IN ('amount_value','measure_value'))))
        ORDER BY s.rowid""").fetchall()
    rebuilt = False
    for old in amounts:
        item = json.loads(old["read_item"])
        try:
            formula, _ = compile_item(item, limits, names)
        except CannotForm:
            continue
        if old["formula"] and json.loads(old["formula"]) == formula:
            continue
        change = dict(kind="recalculate_amount", replacement=item)
        install_replacement(db, message["id"], None, change, old, names)
        rebuilt = True
    if rebuilt:
        write_propositions(db)
