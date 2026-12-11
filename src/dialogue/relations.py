"""발언의 정정과 앞 문장의 재처리를 메시지 트랜잭션 안에서 적용한다."""

import json
import re
from collections import Counter

from src.dialogue.entities import effective_catalog
from src.dialogue.sentence_store import (
    contains,
    finish_sentence,
    insert_sentence,
    leaves,
    next_leaf,
    other_half,
)
from src.dialogue.sentences import names_in


def note(checked, path, prior, reason):
    checked.processing_notes.append(dict(path=path, prior=prior, reason=reason))


def sentence(db, key):
    return dict(db.execute("SELECT * FROM sentences WHERE id=?", (key,)).fetchone())


def has_correction(db, key):
    return db.execute("SELECT 1 FROM corrections WHERE earlier_sentence_id=?", (key,)).fetchone()


def party_to_hearsay(db, old, who):
    if not old["hearsay"]:
        return False
    slots = json.loads(old["read_item"])
    subjects = {r.get("subject") for r in slots.get("results", ())}
    if subjects == {who} or old["source_id"] == who:
        return True
    if len(subjects) != 1:
        return False
    catalog = effective_catalog(db)
    external = catalog["external"].get(subjects.pop())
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
        r"(?:취소|철회|정정)(?:하지\s*(?:않|마)|\s*(?:안|못))|(?:안|못)\s*(?:취소|철회|정정)", text
    ):
        return False
    if re.search(
        r"(?:^|[\s,.!?])(?:아니(?:요|야|다)?|아뇨|"
        r"(?:취소|철회|정정)(?:할게요?|합니다|해요?|했어요?|하겠습니다|한다|함)?|"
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


def apply_corrections(db, batch, checked):
    for key, item in batch.items.items():
        relation = item.get("relation")
        if not relation:
            continue
        prior = relation["prior"]["sentence_id"]
        old = sentence(db, prior)
        if relation["kind"] == "add":
            reason = "더함으로 읽은 발언입니다"
        elif item["kind"] == "no_proposition" and item["reason"] != "cancellation":
            reason = "취소하는 발언이 아닙니다"
        elif item["conditions"] and not item["results"]:
            reason = "결과 없는 조건 조각입니다"
        elif old["speaker_id"] != item["speaker"] and not party_to_hearsay(
            db, old, item["speaker"]
        ):
            reason = "같은 화자 또는 전언의 당사자가 아닙니다"
        elif not withdraws(item, old):
            reason = "앞말을 분명히 거두는 표현이 없습니다"
        else:
            # 앞 순번 검사는 anchor에서 끝났다. 다른 정정 행은 지우지 않는다.
            db.execute("INSERT INTO corrections VALUES (?,?)", (key, prior))
            continue
        note(checked, batch.paths[key] + ".relation", prior, reason)


def retargets(db, old, before, after):
    fields = {r[0] for r in db.execute("SELECT field FROM fills WHERE sentence_id=?", (old["id"],))}
    if not fields:
        return False
    keys = ("conditions", "results", "condition_kind", "condition_join", "result_join")
    if all(before.get(k) == after[k] for k in keys):
        return False
    if "content" in fields:
        return True
    for key in ("conditions", "results"):
        left, right = before.get(key, []), after[key]
        if len(left) != len(right):
            return False
        for a, b in zip(left, right, strict=True):
            if {k: v for k, v in a.items() if k not in fields} != {
                k: v for k, v in b.items() if k not in fields
            }:
                return False
    return all(before[k] == after[k] for k in keys[2:])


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
    if kind == "release_hold":
        if old["status"] != "held":
            return "앞 문장이 보류 상태가 아닙니다"
        # 기준만 모르는 금액은 원래 값과 사건을 보존해야 풀린다.
        for group in ("results", "conditions"):
            for fact in before.get(group, ()):
                if fact.get("basis") == "unknown" and not any(
                    new.get("basis") in ("per_person", "total")
                    and dict(new, basis="unknown") == fact
                    for new in replacement[group]
                ):
                    return "보류였던 금액의 기준을 정할 수 없습니다"
        return None
    if kind == "retarget":
        return None if retargets(db, old, before, replacement) else "앞 채움 대상의 변경이 아닙니다"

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
        # 새 칸이 직접 지정한 필드를 우선하고 그대로 빌리는 나머지는 물려받는다.
        db.execute(
            """INSERT OR IGNORE INTO fills SELECT ?,from_sentence_id,field FROM fills
                      WHERE sentence_id=? AND field NOT IN
                          (SELECT field FROM fills WHERE sentence_id=?)""",
            (leaf, old["id"], leaf),
        )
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
