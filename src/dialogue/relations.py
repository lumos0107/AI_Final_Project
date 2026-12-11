"""발언의 정정과 앞 문장의 재처리를 메시지 트랜잭션 안에서 적용한다."""

import json
import re

from src.dialogue.entities import effective_catalog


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
    subjects = {r.get("subject") for r in slots["results"]}
    if subjects == {who}:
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
    if text.rstrip().endswith("?") or re.search(
        r"(?:취소|철회|정정)(?:하지\s*(?:않|마)|\s*(?:안|못))|(?:안|못)\s*(?:취소|철회|정정)", text
    ):
        return False
    if re.search(
        r"(?:^|[\s,.!?])(?:아니(?:요|야|다)?(?:[\s,.!]|$)|(?:취소|철회|정정)(?:할|합|해|했|하겠|[\s,.!]|$)|거둘|거둡|거두겠)",
        text,
    ):
        return True
    # '못 감'처럼 새 단정 자체가 같은 약속을 명시적으로 철회하는 경우.
    if not old["read_item"] or item["conditions"] or len(item["results"]) != 1:
        return False
    new = item["results"][0]
    prior = json.loads(old["read_item"])["results"]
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
        note(checked, key + ".relation", prior, reason)
