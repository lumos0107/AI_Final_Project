"""최종 칸에서 꼴이 나타난 빈 행과 항목 ID를 모은다."""

from collections import defaultdict
from itertools import combinations

from src.extract.slots import PredicateFact, Slots


def _facts(facts):
    return [fact for fact in facts if isinstance(fact, PredicateFact)]


def _atom(fact, aliases):
    return (
        fact.subject,
        aliases["predicates"].get(fact.predicate, fact.predicate),
        aliases["events"].get(fact.event, fact.event),
    )


def _item_forms(item, aliases, items, validation_held):
    if item.status == "held" and item.id not in validation_held:
        yield "뜻 보류"
        reason = item.hold_reason
        basis = any(word in reason for word in ("총액", "1인당", "인당", "한 사람 몫"))
        unknown = any(
            word in reason
            for word in (
                "모르",
                "몰라",
                "모름",
                "불명",
                "불분명",
                "미정",
                "불확실",
                "정해지지",
                "알 수 없",
                "인지",
            )
        )
        if basis and unknown:
            yield "금액 기준 불명 보류"
    directions = {"only_if": "때만", "if": "면", "iff": "양방향", "even_if": "어도"}
    if item.condition_kind in directions:
        yield directions[item.condition_kind]
    if len(item.conditions) >= 2:
        yield {"all": "모두", "any": "하나라도"}[item.join]
    conditions, results = _facts(item.conditions), _facts(item.results)
    if any(f.negated for f in conditions):
        yield "조건 부정"
    if any(f.negated for f in results):
        yield "결과 부정"
    if not item.conditions and item.results and not item.hearsay:
        yield "직접 단정"
        for fact in results:
            _, predicate, _ = _atom(fact, aliases)
            if predicate == "attend" and not fact.negated and fact.subject == item.said_by:
                yield "조건 없는 응답"
            if predicate == "available" and not fact.negated:
                yield "가능과 참석 구분"
            if predicate == "paid" and fact.subject is None and not fact.negated:
                yield "입금 확인 단정"
    if item.hearsay:
        yield "출처 미상 전언" if item.source == "unknown" else "출처 명시 전언"
    if len(item.evidence) > 1:
        yield "연속 메시지 근거"
    if any(fill.field == "content" for fill in item.fills):
        yield "앞 발언의 내용 채움"
    if any(f.kind == "count" for f in item.conditions):
        yield "인원 조건"
    if any(f.kind == "amount_condition" for f in item.conditions):
        yield "금액 조건"
    if any(f.kind == "amount_value" for f in item.results):
        yield "금액 값"
    if any(
        f.subject is None and not f.negated and _atom(f, aliases)[1] == "paid" for f in conditions
    ):
        yield "주체 없는 입금 조건"
    if item.relation:
        if item.relation.kind == "add":
            yield "더함"
        else:
            previous = items[item.relation.item]
            if previous.said_by == item.said_by:
                yield "자기 앞말 고침"
            elif previous.hearsay and any(
                f.subject == item.said_by for f in _facts(previous.results)
            ):
                yield "당사자의 전언 고침"


def _context_forms(items, aliases, found):
    # 항목 번호를 원문의 정수 순서로 읽는다. 출력 행 순서는 달라질 수 있다.
    def position(item):
        message, number = item.id[1:].split(".s")
        return int(message), int(number)

    ordered = sorted(items.values(), key=position)
    replaced = {i.relation.item for i in ordered if i.relation and i.relation.kind == "correct"}
    direct_facts = defaultdict(list)
    implications = defaultdict(list)
    previous_results = set()
    for item in ordered:
        if item.status != "proposition" or item.id in replaced:
            continue
        conditions, results = _facts(item.conditions), _facts(item.results)
        for result in results:
            atom = _atom(result, aliases)
            if not item.conditions:
                if len(item.results) == 1:
                    direct_facts[atom].append((item, result.negated))
                if (
                    item.relation is None
                    and not item.hearsay
                    and result.negated
                    and (item.said_by, atom) in previous_results
                ):
                    found["정정 없는 뒤 발언"].add(item.id)
            elif not item.hearsay and not result.negated:
                previous_results.add((item.said_by, atom))
        if (
            item.condition_kind == "if"
            and len(item.conditions) == len(item.results) == 1
            and conditions
            and results
        ):
            condition = (_atom(conditions[0], aliases), conditions[0].negated)
            result = (_atom(results[0], aliases), results[0].negated)
            for earlier in implications[result, condition]:
                if earlier.said_by != item.said_by:
                    found["서로 다른 화자의 면"].update((earlier.id, item.id))
            implications[condition, result].append(item)

    for claims in direct_facts.values():
        for (first, negated), (second, opposite) in combinations(claims, 2):
            if first.id == second.id or negated == opposite:
                continue
            label = (
                "전언 포함 반대 단정 쌍" if first.hearsay or second.hearsay else "직접 발언 충돌"
            )
            found[label].update((first.id, second.id))


def observed_forms(slots: Slots, aliases, validation_held=()) -> dict[str, set[str]]:
    """한 꼴이 한 항목 안에 여러 번 있어도 그 항목은 한 번만 센다."""
    found = defaultdict(set)
    items = {item.id: item for row in slots.messages for item in row.items}
    for row in slots.messages:
        if row.empty and row.empty.reason in {"merged", "question"}:
            label = "질문" if row.empty.reason == "question" else "묶인 빈 행"
            found[label].add(row.message)
        for item in row.items:
            for label in _item_forms(item, aliases, items, validation_held):
                found[label].add(item.id)
    _context_forms(items, aliases, found)
    return dict(found)
