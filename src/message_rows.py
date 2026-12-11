"""검사된 대화와 계산 입력에서 원문 옆에 표시할 항목을 만든다."""

from collections import Counter
from dataclasses import asdict

from src.extract.direct_case import display_labels
from src.extract.direct_output import DirectOutput
from src.formula.build import amount_items_without_threshold
from src.formula.case import case_to_data
from src.formula.display import formula_text


def case_message_rows(case_data, empty_by_message, *, direct=False, labels=None):
    """판 1 계산 입력의 전제·보류를 마지막 근거 행에 놓는다."""
    names = {p["id"]: p["name"] for p in case_data["people"]}
    if not labels:
        labels = {a["id"]: a["label"] for a in case_data["atoms"]}
    rows = {
        m["id"]: dict(
            id=m["id"],
            name=names[m["said_by"]],
            text=m["text"],
            empty=empty_by_message.get(m["id"]),
            items=[],
            row_held=[],
        )
        for m in case_data["messages"]
    }
    for p in case_data["premises"]:
        row = rows[p["evidence"][-1]]
        row["items"].append(
            dict(
                id=p["id"],
                kind="premise",
                evidence=p["evidence"],
                hearsay=p["hearsay"],
                replaces=p["replaces"],
                sentence=None if direct else p["sentence"],
                formula=formula_text(p["formula"], labels),
            )
        )
    for held in case_data["held"]:
        rows[held["message"]]["row_held"].append(held["reason"])
    return list(rows.values())


def build_message_rows(dialogue, case, extracted, validation_held_ids=()):
    """추출 항목의 ID를 사용하고 ID가 없는 계산 보류는 행 전체에 남긴다."""
    if case is None:
        names = {p.id: p.name for p in dialogue.people}
        return [
            dict(id=m.id, name=names[m.said_by], text=m.text, empty=None, items=[], row_held=[])
            for m in dialogue.messages
        ]
    direct = isinstance(extracted, DirectOutput)
    slots = {r.message: r for r in extracted.messages}
    rows = case_message_rows(
        case_to_data(case),
        {r.message: asdict(r.empty) for r in slots.values() if r.empty},
        direct=direct,
        labels=display_labels(extracted) if direct else None,
    )
    no_threshold = (
        set()
        if direct
        else amount_items_without_threshold(extracted, dialogue.messages, dialogue.people)
    )
    held_ids = set(validation_held_ids)
    for row in rows:
        premise_ids = {p["id"] for p in row["items"]}
        known_reasons = Counter()
        for item in slots[row["id"]].items:
            if item.status == "held" or item.id in held_ids:
                entry = dict(
                    kind="held",
                    reason=item.hold_reason or "모델 출력 검사 실패",
                    validation=item.id in held_ids,
                )
                known_reasons[item.hold_reason] += 1
            elif item.status == "amount_without_threshold" or (
                item.id in no_threshold and item.id not in premise_ids
            ):
                entry = dict(kind="amount_without_threshold")
            else:
                continue
            row["items"].append(
                dict(
                    entry,
                    id=item.id,
                    evidence=[e.message for e in item.evidence],
                    hearsay=item.hearsay,
                )
            )
        row["items"].sort(key=lambda i: int(i["id"].split(".s")[1]))
        # 중복된 이유도 항목 자체에 기록된 개수만 제외한다.
        remaining = []
        for reason in row["row_held"]:
            if known_reasons[reason]:
                known_reasons[reason] -= 1
            else:
                remaining.append(reason)
        row["row_held"] = remaining
    return rows
