"""파트 B에 전달할 계산 입력의 자료형과 참조 검사."""

import re
from dataclasses import dataclass

from .tree import (
    Atom,
    Count,
    FormatError,
    Tree,
    english_id,
    parse_tree,
    require_fields,
)


@dataclass(frozen=True)
class Event:
    id: str
    name: str


@dataclass(frozen=True)
class Person:
    id: str
    name: str
    aliases: tuple[str, ...]
    speaker: bool
    target: bool
    external: bool
    target_atom_id: str | None


@dataclass(frozen=True)
class CaseAtom:
    id: str
    label: str
    person: str | None
    event: str


@dataclass(frozen=True)
class Message:
    id: str
    said_by: str
    text: str


@dataclass(frozen=True)
class Premise:
    id: str
    formula: Tree
    evidence: tuple[str, ...]
    said_by: str
    source: str
    hearsay: bool
    replaces: str | None
    sentence: str


@dataclass(frozen=True)
class Held:
    message: str
    reason: str


@dataclass(frozen=True)
class Case:
    version: int
    events: tuple[Event, ...]
    people: tuple[Person, ...]
    atoms: tuple[CaseAtom, ...]
    messages: tuple[Message, ...]
    premises: tuple[Premise, ...]
    held: tuple[Held, ...]


def _text(value, path):
    if not isinstance(value, str) or not value.strip():
        raise FormatError(path, "빈칸이 아닌 문자열이 필요합니다")
    return value


def _boolean(value, path):
    if type(value) is not bool:
        raise FormatError(path, "참·거짓 값이 필요합니다")
    return value


def _message_id(value, path):
    if not isinstance(value, str) or not re.fullmatch(r"m[1-9][0-9]*", value):
        raise FormatError(path, "m1 같은 메시지 ID가 필요합니다")
    return value


def _premise_id(value, path):
    if not isinstance(value, str) or not re.fullmatch(r"m[1-9][0-9]*\.s[1-9][0-9]*", value):
        raise FormatError(path, "m2.s1 같은 전제 ID가 필요합니다")
    return value


def _optional(reader):
    def read(value, path):
        return None if value is None else reader(value, path)

    return read


def _array(value, path):
    if not isinstance(value, list):
        raise FormatError(path, "배열이 필요합니다")
    return value


def _strings(reader):
    def read(value, path):
        return tuple(reader(item, f"{path}[{i}]") for i, item in enumerate(_array(value, path)))

    return read


def _rows(data, key, row_type, **columns):
    """열 이름과 읽기 함수를 짝지어, 각 오류에 행과 열의 경로를 붙인다."""
    rows = []
    for i, value in enumerate(_array(data[key], key)):
        path = f"{key}[{i}]"
        row = require_fields(value, tuple(columns), path)
        rows.append(row_type(**{k: read(row[k], f"{path}.{k}") for k, read in columns.items()}))
    return tuple(rows)


def parse_case(value: object) -> Case:
    """사례 파일의 case 객체를 읽고, 모양과 이어짐을 모두 검사한다."""
    data = require_fields(
        value, ("version", "events", "people", "atoms", "messages", "premises", "held"), "case"
    )
    if type(data["version"]) is not int or data["version"] != 1:
        raise FormatError("case.version", "지원하는 형식 판은 정수 1입니다")
    case = Case(
        version=1,
        events=_rows(data, "events", Event, id=english_id, name=_text),
        people=_rows(
            data,
            "people",
            Person,
            id=english_id,
            name=_text,
            aliases=_strings(_text),
            speaker=_boolean,
            target=_boolean,
            external=_boolean,
            target_atom_id=_optional(english_id),
        ),
        atoms=_rows(
            data,
            "atoms",
            CaseAtom,
            id=english_id,
            label=_text,
            person=_optional(english_id),
            event=english_id,
        ),
        messages=_rows(data, "messages", Message, id=_message_id, said_by=english_id, text=_text),
        premises=_rows(
            data,
            "premises",
            Premise,
            id=_premise_id,
            formula=parse_tree,
            evidence=_strings(_message_id),
            said_by=english_id,
            source=english_id,
            hearsay=_boolean,
            replaces=_optional(_premise_id),
            sentence=_text,
        ),
        held=_rows(data, "held", Held, message=_message_id, reason=_text),
    )
    validate_links(case)
    return case


def _index(rows, table):
    result = {}
    for i, row in enumerate(rows):
        if row.id in result:
            raise FormatError(f"{table}[{i}].id", f"ID {row.id!r}가 중복되었습니다")
        result[row.id] = row
    return result


def _lookup(table, key, path):
    if key not in table:
        raise FormatError(path, f"목록에 없는 ID {key!r}입니다")
    return table[key]


def _check_formula(tree, atoms, targets, path):
    if isinstance(tree, Atom):
        _lookup(atoms, tree.id, f"{path}.id")
        return
    for i, arg in enumerate(tree.args):
        child_path = f"{path}.args[{i}]"
        _check_formula(arg, atoms, targets, child_path)
        if isinstance(tree, Count) and arg.id not in targets:
            raise FormatError(f"{child_path}.id", "인원은 판정할 사람의 원자만 셉니다")


def _validate_replacements(premises, by_id, message_order):
    """각 정정이 끝나는지 먼저 보고, 고치는 문장이 실제로 뒤에 있는지 확인한다."""
    checked = set()
    positions = {p.id: i for i, p in enumerate(premises)}
    for start in premises:
        chain = set()
        current = start
        while current.replaces is not None and current.id not in checked:
            path = f"premises[{positions[current.id]}].replaces"
            chain.add(current.id)
            if current.replaces in chain:
                raise FormatError(path, "정정이 고리를 이룹니다")
            current = _lookup(by_id, current.replaces, path)
        checked.update(chain)

    def order(premise_id):
        message, number = premise_id.split(".s")
        return message_order[message], int(number)

    for i, premise in enumerate(premises):
        if premise.replaces is not None and order(premise.replaces) >= order(premise.id):
            raise FormatError(f"premises[{i}].replaces", "정정은 앞선 전제를 가리켜야 합니다")


def validate_links(case: Case) -> None:
    """다른 표의 ID, 판정할 원자의 소유자, 정정 고리를 검사한다."""
    events = _index(case.events, "events")
    people = _index(case.people, "people")
    atoms = _index(case.atoms, "atoms")
    messages = _index(case.messages, "messages")
    premises = _index(case.premises, "premises")

    for i, atom in enumerate(case.atoms):
        _lookup(events, atom.event, f"atoms[{i}].event")
        if atom.person is not None:
            _lookup(people, atom.person, f"atoms[{i}].person")

    for i, person in enumerate(case.people):
        path = f"people[{i}].target_atom_id"
        if person.id == "unknown":
            raise FormatError(f"people[{i}].id", "unknown은 원래 출처 모름을 나타냅니다")
        if person.target != (person.target_atom_id is not None):
            raise FormatError(path, "판정할 사람에게 판정 원자 하나를 지정해야 합니다")
        if person.target_atom_id is not None:
            atom = _lookup(atoms, person.target_atom_id, path)
            if atom.person != person.id:
                raise FormatError(path, "판정 원자의 사람이 다릅니다")

    for i, msg in enumerate(case.messages):
        path = f"messages[{i}].said_by"
        if not _lookup(people, msg.said_by, path).speaker:
            raise FormatError(path, "말한 사람 표시가 필요합니다")

    targets = {person.target_atom_id for person in case.people if person.target}
    for i, p in enumerate(case.premises):
        path = f"premises[{i}]"
        _check_formula(p.formula, atoms, targets, f"{path}.formula")
        if not p.evidence:
            raise FormatError(f"{path}.evidence", "근거 메시지가 하나 이상 필요합니다")
        for j, message_id in enumerate(p.evidence):
            _lookup(messages, message_id, f"{path}.evidence[{j}]")
        owner_id = p.id.split(".")[0]
        owner = _lookup(messages, owner_id, f"{path}.id")
        if owner_id not in p.evidence:
            raise FormatError(f"{path}.evidence", "전제 ID의 메시지가 근거에 있어야 합니다")
        _lookup(people, p.said_by, f"{path}.said_by")
        if owner.said_by != p.said_by:
            raise FormatError(f"{path}.said_by", "원문 메시지의 말한 사람과 다릅니다")
        if p.source != "unknown":
            _lookup(people, p.source, f"{path}.source")
        if not p.hearsay and p.source != p.said_by:
            raise FormatError(f"{path}.source", "직접 발언의 원래 출처는 말한 사람입니다")

    _validate_replacements(
        case.premises, premises, {msg.id: i for i, msg in enumerate(case.messages)}
    )
    for i, held in enumerate(case.held):
        _lookup(messages, held.message, f"held[{i}].message")
