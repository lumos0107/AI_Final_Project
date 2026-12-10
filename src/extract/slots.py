"""대화 전체의 칸 묶음. JSON 모양 검사와 원문에 대한 이어짐 검사를 제공한다."""

import json
import re
from dataclasses import asdict, dataclass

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
_item_id = _id(re.compile(r"m[1-9][0-9]*\.s[1-9][0-9]*"))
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
    id=_item_id,
    status=_choice("proposition", "held", "correction_only"),
    evidence=_items(
        _record(Evidence, message=_message_id, fragments=_items(_text, required=True)),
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
    relation=_nullable(_record(Relation, kind=_choice("correct", "add"), item=_item_id)),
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
    if any(isinstance(fact, CountCondition) for fact in item.conditions):
        if len(item.results) != 1 or not isinstance(item.results[0], PredicateFact):
            raise FormatError(f"{path}.results", "인원 조건에는 일반 사실 결과 하나가 필요합니다")
        if item.results[0].subject is None:
            raise FormatError(f"{path}.results[0].subject", "인원 조건 결과의 주체가 필요합니다")
    return item


_read_message = _record(
    MessageSlots,
    message=_message_id,
    items=_items(_parse_item),
    empty=_nullable(
        _record(
            EmptyReason,
            reason=_choice("question", "greeting", "merged", "other"),
            note=_nullable(_text),
            merged_into=_nullable(_item_id),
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
