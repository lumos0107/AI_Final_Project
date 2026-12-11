"""대화 전체의 칸 묶음. JSON 모양 검사와 원문에 대한 이어짐 검사를 제공한다."""

import json
import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass

from src.formula.case import Event, Message, Person
from src.formula.tree import FormatError, english_id, require_fields


@dataclass(frozen=True)
class Predicate:
    statement: str
    if_form: str
    only_if_form: str
    noun: str
    event_particle: str


@dataclass(frozen=True)
class Target:
    predicate: str
    event: str


@dataclass(frozen=True)
class Evidence:
    message: str
    fragments: tuple[str, ...]


@dataclass(frozen=True)
class Fill:
    message: str
    field: str


@dataclass(frozen=True)
class Relation:
    kind: str
    item: str


@dataclass(frozen=True)
class PredicateFact:
    kind: str
    subject: str | None
    predicate: str
    event: str
    negated: bool
    negation: str | None


@dataclass(frozen=True)
class CountCondition:
    kind: str
    cmp: str
    k: int
    include_subject: bool


@dataclass(frozen=True)
class AmountCondition:
    kind: str
    amount: str
    basis: str
    cmp: str
    threshold_won: int
    event: str


@dataclass(frozen=True)
class AmountValue:
    kind: str
    amount: str
    basis: str
    value_won: int
    event: str


type Condition = PredicateFact | CountCondition | AmountCondition
type Result = PredicateFact | AmountValue


@dataclass(frozen=True)
class SlotItem:
    id: str
    status: str
    evidence: tuple[Evidence, ...]
    said_by: str
    hearsay: bool
    source: str
    results: tuple[Result, ...]
    conditions: tuple[Condition, ...]
    condition_kind: str | None
    join: str | None
    fills: tuple[Fill, ...]
    relation: Relation | None
    hold_reason: str | None


@dataclass(frozen=True)
class EmptyReason:
    reason: str
    note: str | None
    merged_into: str | None


@dataclass(frozen=True)
class MessageSlots:
    message: str
    items: tuple[SlotItem, ...]
    empty: EmptyReason | None


@dataclass(frozen=True)
class Slots:
    origin: str
    predicates: dict[str, Predicate]
    amount_names: dict[str, str]
    event_names: dict[str, str]
    target: Target
    messages: tuple[MessageSlots, ...]


def _text(value, path):
    if not isinstance(value, str) or not value.strip():
        raise FormatError(path, "빈칸이 아닌 문자열이 필요합니다")
    return value


def _bool(value, path):
    if type(value) is not bool:
        raise FormatError(path, "참·거짓 값이 필요합니다")
    return value


def _fragment(value, path):
    text = _text(value, path)
    if not any(char.isalnum() for char in text):
        raise FormatError(path, "근거 조각에 글자나 숫자가 하나 이상 필요합니다")
    return text


def _particle(value, path):
    return "" if value == "" else _text(value, path)


def _natural(value, path):
    if type(value) is not int or value < 0:
        raise FormatError(path, "0 이상의 정수가 필요합니다")
    return value


def _id(pattern):
    def read(value, path):
        if not isinstance(value, str) or not pattern.fullmatch(value):
            raise FormatError(path, "ID 형식이 맞지 않습니다")
        return value

    return read


def _choice(*options):
    def read(value, path):
        if value not in options:
            raise FormatError(path, f"허용한 값: {', '.join(options)}")
        return value

    return read


def _nullable(reader):
    def read(value, path):
        return None if value is None else reader(value, path)

    return read


def _items(reader, *, required=False):
    def read(value, path):
        if not isinstance(value, list):
            raise FormatError(path, "배열이 필요합니다")
        if required and not value:
            raise FormatError(path, "항목이 하나 이상 필요합니다")
        return tuple(reader(item, f"{path}[{i}]") for i, item in enumerate(value))

    return read


def _table(reader):
    def read(value, path):
        if not isinstance(value, dict):
            raise FormatError(path, "ID를 키로 하는 표가 필요합니다")
        result = {}
        for key, item in value.items():
            field_path = f"{path}.{key}"
            english_id(key, field_path)
            result[key] = reader(item, field_path)
        return result

    return read


def _record(cls, **columns):
    """칸 이름과 검사 함수를 짝지어 해당 자료형을 읽는다."""

    def read(value, path):
        row = require_fields(value, tuple(columns), path)
        return cls(**{name: parse(row[name], f"{path}.{name}") for name, parse in columns.items()})

    return read


_message_id = _id(re.compile(r"m[1-9][0-9]*"))
read_item_id = _id(re.compile(r"m[1-9][0-9]*\.s[1-9][0-9]{0,8}"))
_comparison = _choice("ge", "le", "gt", "lt")


def _basis(value, path):
    if value == "unknown":
        raise FormatError(path, "금액 기준 모름은 보류 사유에 적고 결과와 조건은 비웁니다")
    return _choice("per_person", "total")(value, path)


_read_predicate_fact = _record(
    PredicateFact,
    kind=_choice("fact"),
    subject=_nullable(english_id),
    predicate=english_id,
    event=english_id,
    negated=_bool,
    negation=_nullable(_text),
)
_read_count = _record(
    CountCondition,
    kind=_choice("count"),
    cmp=_comparison,
    k=_natural,
    include_subject=_bool,
)
_read_amount_condition = _record(
    AmountCondition,
    kind=_choice("amount_condition"),
    amount=english_id,
    basis=_basis,
    cmp=_comparison,
    threshold_won=_natural,
    event=english_id,
)
_read_amount_value = _record(
    AmountValue,
    kind=_choice("amount_value"),
    amount=english_id,
    basis=_basis,
    value_won=_natural,
    event=english_id,
)


def _fact_reader(**kinds):
    def read(value, path):
        if not isinstance(value, dict):
            raise FormatError(path, "사실 객체가 필요합니다")
        kind = value.get("kind")
        if not isinstance(kind, str) or kind not in kinds:
            raise FormatError(f"{path}.kind", f"이 자리에 쓸 수 없는 사실 꼴 {kind!r}")
        fact = kinds[kind](value, path)
        if isinstance(fact, PredicateFact) and fact.negated != (fact.negation is not None):
            raise FormatError(f"{path}.negation", "부정 여부와 부정 표현이 다릅니다")
        return fact

    return read


_read_item = _record(
    SlotItem,
    id=read_item_id,
    status=_choice("proposition", "held", "correction_only"),
    evidence=_items(
        _record(Evidence, message=_message_id, fragments=_items(_fragment, required=True)),
        required=True,
    ),
    said_by=english_id,
    hearsay=_bool,
    source=english_id,
    results=_items(_fact_reader(fact=_read_predicate_fact, amount_value=_read_amount_value)),
    conditions=_items(
        _fact_reader(
            fact=_read_predicate_fact, count=_read_count, amount_condition=_read_amount_condition
        )
    ),
    condition_kind=_nullable(_choice("if", "only_if", "iff", "even_if")),
    join=_nullable(_choice("all", "any")),
    fills=_items(_record(Fill, message=_message_id, field=_choice("subject", "event", "content"))),
    relation=_nullable(_record(Relation, kind=_choice("correct", "add"), item=read_item_id)),
    hold_reason=_nullable(_text),
)


def _parse_item(value, path):
    item = _read_item(value, path)
    if (item.status == "held") != (item.hold_reason is not None):
        raise FormatError(f"{path}.hold_reason", "보류일 때만 이유를 적어야 합니다")
    if (item.status == "proposition") != bool(item.results):
        raise FormatError(f"{path}.results", "명제 항목에만 결과를 하나 이상 둡니다")
    if item.status != "proposition" and item.conditions:
        raise FormatError(f"{path}.conditions", "보류와 정정만 항목은 조건을 비웁니다")
    if item.status == "correction_only" and (
        item.relation is None or item.relation.kind != "correct"
    ):
        raise FormatError(f"{path}.relation", "정정만 항목에는 고침 관계가 필요합니다")
    if bool(item.conditions) != (item.condition_kind is not None):
        raise FormatError(f"{path}.condition_kind", "조건 유무와 조건 종류가 다릅니다")
    if bool(item.conditions) != (item.join is not None):
        raise FormatError(f"{path}.join", "조건 유무와 조건 묶음이 다릅니다")
    if not item.hearsay and item.source != item.said_by:
        raise FormatError(f"{path}.source", "직접 발언의 출처는 말한 사람입니다")
    if any(isinstance(fact, AmountValue) for fact in item.results):
        if len(item.results) != 1 or item.conditions:
            raise FormatError(f"{path}.results", "금액 단정은 조건 없는 유일한 결과여야 합니다")
    if _uses_count(item):
        if len(item.results) != 1 or not isinstance(item.results[0], PredicateFact):
            raise FormatError(f"{path}.results", "인원 조건에는 일반 사실 결과 하나가 필요합니다")
        if item.results[0].subject is None:
            raise FormatError(f"{path}.results[0].subject", "인원 조건 결과의 주체가 필요합니다")
    return item


def _uses_count(item):
    return item.condition_kind != "even_if" and any(
        isinstance(fact, CountCondition) for fact in item.conditions
    )


_read_message = _record(
    MessageSlots,
    message=_message_id,
    items=_items(_parse_item),
    empty=_nullable(
        _record(
            EmptyReason,
            reason=_choice("question", "greeting", "merged", "other"),
            note=_nullable(_text),
            merged_into=_nullable(read_item_id),
        )
    ),
)


def _parse_message(value, path):
    row = _read_message(value, path)
    if bool(row.items) == (row.empty is not None):
        raise FormatError(f"{path}.empty", "항목이 없을 때만 이유를 적습니다")
    if row.empty and (row.empty.reason == "merged") != (row.empty.merged_into is not None):
        raise FormatError(f"{path}.empty.merged_into", "묶인 줄에는 묶은 항목 ID가 필요합니다")
    return row


_read_slots = _record(
    Slots,
    origin=_choice("manual", "model"),
    predicates=_table(
        _record(
            Predicate,
            statement=_text,
            if_form=_text,
            only_if_form=_text,
            noun=_text,
            event_particle=_particle,
        )
    ),
    amount_names=_table(_text),
    event_names=_table(_text),
    target=_record(Target, predicate=english_id, event=english_id),
    messages=_items(_parse_message),
)


def parse_slots(value: object) -> Slots:
    """json.loads로 얻은 slots 객체의 자료형과 항목 모양을 검사한다."""
    return _read_slots(value, "slots")


def slots_from_json(text: str) -> Slots:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        raise FormatError("slots", f"JSON {error.lineno}행 {error.colno}열: {error.msg}") from error
    return parse_slots(value)


def slots_to_json(slots: Slots) -> str:
    """표 키를 정렬하고, 원문·조건·결과·조각 배열의 순서를 보존한다."""
    return json.dumps(asdict(slots), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _known(key, table, path):
    if key not in table:
        raise FormatError(path, f"목록에 없는 ID {key!r}입니다")


def _index_slots(slots, messages):
    rows = {}
    items = {}
    for i, row in enumerate(slots.messages):
        path = f"slots.messages[{i}]"
        _known(row.message, messages, f"{path}.message")
        if row.message in rows:
            raise FormatError(f"{path}.message", "메시지 줄이 중복되었습니다")
        rows[row.message] = (row, path)
        for j, item in enumerate(row.items):
            item_path = f"{path}.items[{j}]"
            if item.id in items:
                raise FormatError(f"{item_path}.id", "항목 ID가 중복되었습니다")
            items[item.id] = item
    for message_id in messages:
        if message_id not in rows:
            raise FormatError("slots.messages", f"{message_id}의 메시지 줄이 빠졌습니다")
    return rows, items


def _check_evidence(item, path, owner, messages, order, rows):
    """첫 근거의 메시지 순번과 마지막 근거 안의 첫 글자 위치를 돌려준다."""
    positions = []
    if len(item.evidence) > 1 and not item.conditions:
        raise FormatError(f"{path}.conditions", "여러 메시지를 묶으려면 조건 조각이 필요합니다")
    for i, evidence in enumerate(item.evidence):
        evidence_path = f"{path}.evidence[{i}]"
        _known(evidence.message, messages, f"{evidence_path}.message")
        msg = messages[evidence.message]
        if item.said_by != msg.said_by:
            raise FormatError(f"{path}.said_by", "근거 메시지의 말한 사람과 다릅니다")
        offsets = []
        for j, fragment in enumerate(evidence.fragments):
            field = f"{evidence_path}.fragments[{j}]"
            _fragment(fragment, field)
            offset = msg.text.find(fragment)
            if offset < 0:
                raise FormatError(field, "원문에 없는 조각입니다")
            if msg.text.find(fragment, offset + 1) >= 0:
                raise FormatError(field, "조각이 여러 번 나옵니다. 원문을 더 길게 인용해 주세요")
            offsets.append(offset)
        position = order[msg.id]
        if positions and position != positions[-1] + 1:
            raise FormatError(f"{evidence_path}.message", "근거는 원문 순서로 이어져야 합니다")
        positions.append(position)

    last = item.evidence[-1].message
    if item.id.partition(".")[0] != last or owner != last:
        raise FormatError(f"{path}.id", "마지막 근거 메시지의 줄과 ID를 써야 합니다")
    for evidence in item.evidence[:-1]:
        row, row_path = rows[evidence.message]
        if not row.items and (row.empty is None or row.empty.merged_into != item.id):
            raise FormatError(
                f"{row_path}.empty", f"앞 메시지에 {item.id}로 묶였다고 적어야 합니다"
            )
    return positions[0], min(offsets)


def _check_relation(item, path, items, order):
    relation = item.relation
    if relation is None:
        return
    ref_path = f"{path}.relation.item"
    _known(relation.item, items, ref_path)
    before = items[relation.item]

    def position(item_id):
        message, number = item_id.split(".s")
        return order[message], int(number)

    if position(before.id) >= position(item.id):
        raise FormatError(ref_path, "앞 항목만 가리킬 수 있습니다")
    if relation.kind == "correct" and item.said_by != before.said_by:
        subjects = {f.subject for f in before.results if isinstance(f, PredicateFact)}
        if not before.hearsay or item.said_by not in subjects:
            raise FormatError(ref_path, "자기 앞말이나 자신에 대한 전언만 고칠 수 있습니다")


def _check_facts(item, path, slots, people, events):
    for field, facts in (("results", item.results), ("conditions", item.conditions)):
        for i, fact in enumerate(facts):
            fact_path = f"{path}.{field}[{i}]"
            if isinstance(fact, CountCondition):
                continue  # 인원 조건은 묶음 머리의 target을 사용한다.
            _known(fact.event, events, f"{fact_path}.event")
            _known(fact.event, slots.event_names, f"{fact_path}.event")
            if isinstance(fact, PredicateFact):
                _known(fact.predicate, slots.predicates, f"{fact_path}.predicate")
                if fact.subject is not None:
                    _known(fact.subject, people, f"{fact_path}.subject")
            else:
                _known(fact.amount, slots.amount_names, f"{fact_path}.amount")

    if _uses_count(item):
        # 모양 검사에서 주체가 있는 일반 사실 결과 하나임을 확인했다.
        subject = item.results[0].subject
        subject_path = f"{path}.results[0].subject"
        if not people[subject].target:
            raise FormatError(subject_path, "인원 조건 결과의 주체는 판정할 사람이어야 합니다")
        if not item.hearsay and item.said_by != subject:
            raise FormatError(subject_path, "직접 발언의 인원 조건 주체는 말한 사람입니다")


def validate_slot_links(
    slots: Slots, messages: Sequence[Message], people: Sequence[Person], events: Sequence[Event]
) -> None:
    """읽은 칸을 원문·사람·행사 표와 대조한다. 계산 결과나 전제는 필요하지 않다."""
    message_by_id = {msg.id: msg for msg in messages}
    order = {msg.id: i for i, msg in enumerate(messages)}
    person_by_id = {person.id: person for person in people}
    event_ids = {event.id for event in events}
    for key in slots.event_names:
        _known(key, event_ids, f"slots.event_names.{key}")
    _known(slots.target.predicate, slots.predicates, "slots.target.predicate")
    _known(slots.target.event, event_ids, "slots.target.event")
    _known(slots.target.event, slots.event_names, "slots.target.event")

    rows, items = _index_slots(slots, message_by_id)
    for row, path in rows.values():
        if row.empty and row.empty.merged_into is not None:
            dest = row.empty.merged_into
            ref_path = f"{path}.empty.merged_into"
            _known(dest, items, ref_path)
            if not any(ev.message == row.message for ev in items[dest].evidence[:-1]):
                raise FormatError(ref_path, "묶은 항목의 앞 근거에 이 메시지가 없습니다")
        anchors = []
        for j, item in enumerate(row.items):
            item_path = f"{path}.items[{j}]"
            _known(item.said_by, person_by_id, f"{item_path}.said_by")
            if item.source != "unknown":
                _known(item.source, person_by_id, f"{item_path}.source")
            first, offset = _check_evidence(
                item, item_path, row.message, message_by_id, order, rows
            )
            anchors.append((int(item.id.split(".s")[1]), offset, item_path))
            for n, fill in enumerate(item.fills):
                ref_path = f"{item_path}.fills[{n}].message"
                _known(fill.message, order, ref_path)
                if order[fill.message] >= first:
                    raise FormatError(ref_path, "채움은 첫 근거보다 앞선 메시지만 가리킵니다")
            _check_facts(item, item_path, slots, person_by_id, event_ids)
        previous = -1
        for _, offset, item_path in sorted(anchors):
            if offset < previous:
                raise FormatError(f"{item_path}.id", "항목 번호와 원문 조각의 순서가 다릅니다")
            previous = offset

    # 모든 항목 ID가 원문 메시지와 맞는지 확인한 뒤 정정·더함의 선후를 비교한다.
    for row, path in rows.values():
        for j, item in enumerate(row.items):
            _check_relation(item, f"{path}.items[{j}]", items, order)
