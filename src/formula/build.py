"""대화의 칸에서 판정 원자와 전제의 논리식 나무를 만든다."""

from collections.abc import Sequence
from dataclasses import replace

from src.extract.slots import (
    AmountCondition,
    AmountValue,
    CountCondition,
    PredicateFact,
    Slots,
    validate_slot_links,
)

from .case import Case, CaseAtom, Event, Held, Message, Person, Premise, case_to_data, parse_case
from .sentences import amount_name, simple_sentence
from .tree import Atom, Count, FormatError, Operation


def _group(op, args):
    return args[0] if len(args) == 1 else Operation(op, tuple(args))


def _signed(atom, negative):
    return Operation("not", (atom,)) if negative else atom


def _ordered_items(slots, messages):
    rows = {row.message: (i, row) for i, row in enumerate(slots.messages)}
    for message in messages:
        i, row = rows[message.id]
        items = sorted(enumerate(row.items), key=lambda pair: int(pair[1].id.split(".s")[1]))
        for j, item in items:
            yield item, f"slots.messages[{i}].items[{j}]"


def _count_bound(condition):
    if condition.cmp == "gt":
        return "ge", condition.k + 1
    if condition.cmp == "lt":
        return "le", condition.k - 1
    return condition.cmp, condition.k


def _held_reason(item, target_count):
    if item.condition_kind != "even_if":
        for condition in item.conditions:
            if isinstance(condition, CountCondition):
                cmp, k = _count_bound(condition)
                available = target_count if condition.include_subject else target_count - 1
                if k < 0 or (cmp == "ge" and k > available):
                    return f"셀 수 있는 인원은 0~{available}명이라 인원 조건이 늘 거짓입니다"
    return item.hold_reason


def _threshold(condition):
    """초과와 이하, 미만과 이상이 같은 금액 원자를 가리킨다."""
    cmp = {"gt": "le", "lt": "ge"}.get(condition.cmp, condition.cmp)
    return replace(condition, cmp=cmp)


def _amount_thresholds(items):
    by_amount = {}
    seen = set()
    for item, _ in items:
        if item.condition_kind == "even_if":
            continue
        for fact in item.conditions:
            if isinstance(fact, AmountCondition):
                threshold = _threshold(fact)
                if threshold not in seen:
                    seen.add(threshold)
                    key = (fact.amount, fact.basis, fact.event)
                    by_amount.setdefault(key, []).append(threshold)
    return by_amount


class _AtomTable:
    def __init__(self, slots, people):
        self.slots = slots
        self.names = {person.id: person.name for person in people}
        self.rows = []
        self.keys = {}

    def _register(self, key, row, path):
        if row.id not in self.keys:
            self.keys[row.id] = key
            self.rows.append(row)
        elif self.keys[row.id] != key:
            raise FormatError(path, f"서로 다른 원자의 ID {row.id!r}가 겹칩니다")
        return Atom(row.id)

    def predicate(self, predicate, subject, event, path):
        noun = self.slots.predicates[predicate].noun
        label = f"{self.slots.event_names[event]} {noun}"
        if subject is None:
            atom_id = f"{predicate}_{event}"
        else:
            atom_id = f"{predicate}_{subject}_{event}"
            label = f"{self.names[subject]}의 {label}"
        row = CaseAtom(atom_id, label, subject, event)
        return self._register(("fact", predicate, subject, event), row, path)

    def amount(self, fact, path):
        atom_id = f"{fact.amount}_{fact.basis}_{fact.cmp}_{fact.threshold_won}_{fact.event}"
        bound = "이상" if fact.cmp == "ge" else "이하"
        label = f"{amount_name(self.slots, fact)} {fact.threshold_won:,}원 {bound}"
        return self._register(fact, CaseAtom(atom_id, label, None, fact.event), path)

    def fact(self, fact, path):
        atom = self.predicate(fact.predicate, fact.subject, fact.event, path)
        return _signed(atom, fact.negated)


def _condition(fact, subject, targets, atoms, path):
    if isinstance(fact, PredicateFact):
        return atoms.fact(fact, path)
    if isinstance(fact, AmountCondition):
        return _signed(atoms.amount(_threshold(fact), path), fact.cmp in ("lt", "gt"))
    members = tuple(atom for person, atom in targets if fact.include_subject or person != subject)
    cmp, k = _count_bound(fact)
    return Count(members, cmp, k)


def _amount_value(value, thresholds, atoms, path):
    comparisons = []
    for threshold in thresholds.get((value.amount, value.basis, value.event), ()):
        if threshold.cmp == "ge":
            matches = value.value_won >= threshold.threshold_won
        else:
            matches = value.value_won <= threshold.threshold_won
        comparisons.append(_signed(atoms.amount(threshold, path), not matches))
    return _group("and", comparisons) if comparisons else None


def _formula(item, path, atoms, targets, thresholds):
    first = item.results[0]
    if isinstance(first, AmountValue):
        return _amount_value(first, thresholds, atoms, f"{path}.results[0]")

    conditions = []
    if item.condition_kind != "even_if":
        for i, fact in enumerate(item.conditions):
            conditions.append(
                _condition(fact, first.subject, targets, atoms, f"{path}.conditions[{i}]")
            )
    results = [atoms.fact(fact, f"{path}.results[{i}]") for i, fact in enumerate(item.results)]
    result = _group("or", results)
    if not conditions:
        return result
    condition = _group("and" if item.join == "all" else "or", conditions)
    if item.condition_kind == "only_if":
        return Operation("imp", (result, condition))
    return Operation("iff" if item.condition_kind == "iff" else "imp", (condition, result))


def _build_formulas(slots, messages, people, events):
    validate_slot_links(slots, messages, people, events)
    atoms = _AtomTable(slots, people)
    targets = []
    case_people = []
    for i, person in enumerate(people):
        target_id = None
        if person.target or person.external:
            atom = atoms.predicate(
                slots.target.predicate, person.id, slots.target.event, f"people[{i}].id"
            )
            if person.target:
                targets.append((person.id, atom))
                target_id = atom.id
        case_people.append(replace(person, target_atom_id=target_id))

    items = []
    held = []
    for item, path in _ordered_items(slots, messages):
        if item.status == "correction_only":
            raise FormatError(f"{path}.status", "정정만 하는 항목을 계산 입력에 옮길 수 없습니다")
        reason = _held_reason(item, len(targets))
        if reason is None:
            items.append((item, path))
        else:
            held.append(Held(item.evidence[-1].message, reason))

    # 문턱을 먼저 찾되 원자 등록은 원문 순회에서 처음 쓸 때 한다.
    thresholds = _amount_thresholds(items)
    formulas = []
    for item, path in items:
        tree = _formula(item, path, atoms, targets, thresholds)
        if tree is not None:
            formulas.append((item, tree))
    return tuple(case_people), tuple(atoms.rows), formulas, tuple(held)


def build_case(
    slots: Slots, messages: Sequence[Message], people: Sequence[Person], events: Sequence[Event]
) -> Case:
    """검사한 칸과 대화 앞부분에서 형식 판 1의 계산 입력을 만든다."""
    case_people, atoms, formulas, held = _build_formulas(slots, messages, people, events)
    names = {person.id: person.name for person in case_people}
    premises = []
    emitted = set()
    for item, tree in formulas:
        relation = item.relation
        replaces = None
        if relation and relation.kind == "correct" and relation.item in emitted:
            replaces = relation.item
        premises.append(
            Premise(
                id=item.id,
                sentence=simple_sentence(slots, names, item),
                formula=tree,
                evidence=tuple(entry.message for entry in item.evidence),
                said_by=item.said_by,
                source=item.source,
                hearsay=item.hearsay,
                replaces=replaces,
            )
        )
        emitted.add(item.id)
    case = Case(1, tuple(events), case_people, atoms, tuple(messages), tuple(premises), held)
    return parse_case(case_to_data(case))
