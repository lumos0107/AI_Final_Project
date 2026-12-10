"""검사된 최종 칸과 사례의 손 칸을 메시지·항목별로 대조한다."""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

from src.extract.retry import Issue
from src.extract.slots import EmptyReason, PredicateFact, SlotItem, Slots
from src.formula.case import Message


@dataclass
class FieldScore:
    matched: int = 0
    denominator: int = 0


@dataclass(frozen=True)
class SlotComparison:
    fields: dict[str, FieldScore]
    missing: tuple[str, ...] | None
    extra: tuple[str, ...] | None
    failure: Issue | None

    @property
    def processing_failed(self) -> int:
        return int(self.failure is not None)


# 키의 두 번째 값은 한 칸 안의 원소 위치 또는 표의 행 ID다.
type Cells = dict[tuple[str, int | str], object]
type Aliases = Mapping[str, Mapping[str, str]]
_MISSING = object()


def _score(scores, expected: Cells, observed: Cells):
    for (column, position), value in expected.items():
        score = scores.setdefault(column, FieldScore())
        score.denominator += 1
        if observed.get((column, position), _MISSING) == value:
            score.matched += 1


def _header(slots, predicates, events) -> Cells:
    target = slots.target
    cells = {
        ("target.predicate", 0): predicates.get(target.predicate, target.predicate),
        ("target.event", 0): events.get(target.event, target.event),
    }
    for name, table, aliases in (
        ("predicates", slots.predicates, predicates),
        ("event_names", slots.event_names, events),
        ("amount_names", slots.amount_names, {}),
    ):
        grouped = defaultdict(list)
        for key, value in table.items():
            grouped[aliases.get(key, key)].append(value)
        # 별칭과 정식 ID가 함께 나오면 중복도 표의 차이로 남긴다.
        cells[name + ".ids", 0] = sorted(aliases.get(key, key) for key in table)
        for key, values in grouped.items():
            if len(values) == 1:
                fields = asdict(values[0]) if name == "predicates" else {"name": values[0]}
                for field, value in fields.items():
                    cells[f"{name}.{field}", key] = value
    return cells


def _empty(reason: EmptyReason, refs) -> Cells:
    cells = {("empty.reason", 0): reason.reason, ("empty.note", 0): reason.note}
    if reason.merged_into is not None:
        cells["empty.merged_into", 0] = refs.get(reason.merged_into, _MISSING)
    return cells


def _item(item: SlotItem, refs, predicates, events) -> Cells:
    cells = {
        ("item.id", 0): item.id,
        ("status", 0): item.status,
        ("said_by", 0): item.said_by,
        ("source", 0): item.source,
        ("hearsay", 0): item.hearsay,
        ("evidence.messages", 0): tuple(e.message for e in item.evidence),
        ("fills.length", 0): len(item.fills),
        ("relation.kind", 0): item.relation.kind if item.relation else None,
    }
    if item.relation:
        cells["relation.item", 0] = refs.get(item.relation.item, _MISSING)
    if item.status == "held":
        cells["hold_reason", 0] = item.hold_reason
    if item.conditions:
        cells["condition_kind", 0] = item.condition_kind
        cells["join", 0] = item.join
    for i, entry in enumerate(item.evidence):
        cells["evidence.fragments", i] = entry.fragments
    for i, fill in enumerate(item.fills):
        cells["fills.message", i] = fill.message
        cells["fills.field", i] = fill.field
    for name, facts in (("conditions", item.conditions), ("results", item.results)):
        cells[name + ".length", 0] = len(facts)
        for i, fact in enumerate(facts):
            values = asdict(fact)
            cells[name + ".kind", i] = values.pop("kind")
            for field, value in values.items():
                if field == "predicate":
                    value = predicates.get(value, value)
                elif field == "event":
                    value = events.get(value, value)
                cells[f"{name}.{fact.kind}.{field}", i] = value
    return cells


def _units(slots):
    empty = {}
    items = {}
    for row in slots.messages:
        if row.empty is not None:
            empty[row.message] = row.empty
        for item in row.items:
            items[item.id] = item
    return empty, items


def _groups(items, texts):
    groups = defaultdict(list)
    for item in items.values():
        subjects = frozenset(
            f.subject
            for f in item.results
            if isinstance(f, PredicateFact) and f.subject is not None
        )
        key = tuple(e.message for e in item.evidence), subjects
        last = item.evidence[-1]
        offset = min(texts[last.message].index(part) for part in last.fragments)
        groups[key].append((offset, int(item.id.split(".s")[1]), item.id))
    return groups


def _pairs(gold_items, observed_items, messages):
    texts = {m.id: m.text for m in messages}
    gold = _groups(gold_items, texts)
    observed = _groups(observed_items, texts)
    pairs = {}
    for key, candidates in gold.items():
        for expected, actual in zip(
            sorted(candidates), sorted(observed.get(key, [])), strict=False
        ):
            pairs[expected[2]] = actual[2]
    return pairs


def _ordered_ids(ids, messages):
    order = {m.id: i for i, m in enumerate(messages)}

    def position(ref):
        message, _, number = ref.partition(".s")
        return order[message], int(number) if number else 0

    return tuple(sorted(ids, key=position))


def compare_slots(
    gold: Slots,
    final_slots: Slots | None,
    *,
    messages: Sequence[Message],
    id_aliases: Aliases,
    failure: Issue | None = None,
) -> SlotComparison:
    """같은 원문에서 검사한 두 칸 묶음 또는 처리 실패 한 건을 비교한다."""
    if (final_slots is None) != (failure is not None):
        raise ValueError("처리 실패일 때만 최종 칸 없이 실패 사유를 넘겨야 합니다")
    if set(id_aliases) != {"predicates", "events"}:
        raise ValueError("서술·사건 별칭 표가 필요합니다")
    predicates, events = id_aliases["predicates"], id_aliases["events"]
    for aliases, table in ((predicates, gold.predicates), (events, gold.event_names)):
        if any(key in table or dest not in table for key, dest in aliases.items()):
            raise ValueError("별칭은 정식 ID와 겹칠 수 없고 사례에 있는 정식 ID를 가리켜야 합니다")

    gold_empty, gold_items = _units(gold)
    gold_refs = {key: key for key in gold_items}
    empty, items = _units(final_slots) if final_slots is not None else ({}, {})
    pairs = _pairs(gold_items, items, messages)
    refs = {actual: expected for expected, actual in pairs.items()}
    scores = {}
    _score(
        scores,
        _header(gold, {}, {}),
        _header(final_slots, predicates, events) if final_slots else {},
    )
    for key, reason in gold_empty.items():
        _score(scores, _empty(reason, gold_refs), _empty(empty[key], refs) if key in empty else {})
    for key, item in gold_items.items():
        actual = _item(items[pairs[key]], refs, predicates, events) if key in pairs else {}
        _score(scores, _item(item, gold_refs, {}, {}), actual)

    if failure is not None:
        return SlotComparison(scores, None, None, failure)
    missing = (gold_empty.keys() - empty.keys()) | (gold_items.keys() - pairs.keys())
    extra = (empty.keys() - gold_empty.keys()) | (items.keys() - refs.keys())
    return SlotComparison(
        scores, _ordered_ids(missing, messages), _ordered_ids(extra, messages), None
    )
