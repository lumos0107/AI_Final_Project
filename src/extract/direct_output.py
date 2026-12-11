"""모델의 직접 출력을 읽고 원문 근거와 대상, 원자 의미키를 검사한다."""

from dataclasses import dataclass

from src.extract import slots
from src.extract.json_input import read_json
from src.extract.model_output import read_event_table
from src.formula.case import CaseAtom
from src.formula.tree import (
    FormatError,
    Tree,
    atom_references,
    english_id,
    parse_tree,
    require_fields,
)


@dataclass(frozen=True)
class DirectTarget:
    predicate: str
    event: str
    noun: str


@dataclass(frozen=True)
class DirectItem:
    id: str
    status: str
    formula: Tree | None
    targets: tuple
    has_condition: bool
    evidence: tuple
    said_by: str
    hearsay: bool
    source: str
    relation: slots.Relation | None
    hold_reason: str | None
    hold_rule: str | None

    @property
    def conditions(self):
        # 묶음 근거 검사에는 원발언의 조건 유무만 필요하다.
        return self.has_condition

    @property
    def results(self):
        # 정정 자격과 항목 짝짓기는 결과 사실의 주체만 읽는다.
        return tuple(
            slots.PredicateFact("fact", t["subject"], t["predicate"], t["event"], False, None)
            for t in self.targets
            if t["kind"] == "fact"
        )


@dataclass
class DirectOutput:
    raw: dict
    events: tuple
    event_names: dict
    target: DirectTarget
    messages: tuple
    atoms: dict
    atom_keys: dict

    @property
    def predicates(self):
        return (
            {self.target.predicate}
            | {k[1] for k in self.atom_keys.values() if k[0] == "fact"}
            | {
                t["predicate"]
                for row in self.messages
                for item in row.items
                for t in item.targets
                if t["kind"] == "fact"
            }
        )


def _meaning(row, path, people, events, *, atom=False):
    if not isinstance(row, dict) or row.get("kind") not in ("fact", "amount"):
        raise FormatError(f"{path}.kind", "사실 또는 금액 종류가 필요합니다")
    fields = ["kind", "event"]
    if atom:
        fields.extend(("id", "label"))
    if row["kind"] == "fact":
        fields.extend(("predicate", "subject"))
    else:
        fields.extend(("amount", "basis"))
        if atom:
            fields.extend(("cmp", "threshold_won"))
    require_fields(row, tuple(fields), path)
    event = english_id(row["event"], f"{path}.event")
    slots._known(event, events, f"{path}.event")
    if row["kind"] == "fact":
        subject = slots._nullable(english_id)(row["subject"], f"{path}.subject")
        if subject is not None:
            slots._known(subject, people, f"{path}.subject")
        return ("fact", english_id(row["predicate"], f"{path}.predicate"), subject, event)
    name = english_id(row["amount"], f"{path}.amount")
    basis = slots._basis(row["basis"], f"{path}.basis")
    if not atom:
        return ("amount", name, basis, event)
    cmp = slots._choice("ge", "le")(row["cmp"], f"{path}.cmp")
    threshold = slots._natural(row["threshold_won"], f"{path}.threshold_won")
    return ("amount", name, basis, cmp, threshold, event)


def _read_atoms(rows, people, events):
    if not isinstance(rows, list):
        raise FormatError("output.atoms", "원자 배열이 필요합니다")
    atoms, keys, seen = {}, {}, set()
    for i, row in enumerate(rows):
        path = f"output.atoms[{i}]"
        key = _meaning(row, path, people, events, atom=True)
        atom_id = english_id(row["id"], f"{path}.id")
        if atom_id in atoms or key in seen:
            raise FormatError(f"{path}.id", "원자 ID와 의미키가 일대일이어야 합니다")
        label = slots._text(row["label"], f"{path}.label")
        atoms[atom_id] = CaseAtom(atom_id, label, row.get("subject"), row["event"])
        keys[atom_id] = key
        seen.add(key)
    return atoms, keys


def _read_item(value, path, people, events, atoms):
    def target(row, field):
        _meaning(row, field, people, events)
        return row

    read = slots._record(
        DirectItem,
        id=slots.read_item_id,
        status=slots._choice("proposition", "held", "correction_only", "amount_without_threshold"),
        formula=slots._nullable(parse_tree),
        targets=slots._items(target),
        has_condition=slots._bool,
        evidence=slots._items(
            slots._record(
                slots.Evidence,
                message=slots._message_id,
                fragments=slots._items(slots._fragment, required=True),
            ),
            required=True,
        ),
        said_by=english_id,
        hearsay=slots._bool,
        source=english_id,
        relation=slots._nullable(
            slots._record(
                slots.Relation, kind=slots._choice("correct", "add"), item=slots.read_item_id
            )
        ),
        hold_reason=slots._nullable(slots._text),
        hold_rule=slots._nullable(slots._choice("impossible_count_if")),
    )
    item = read(value, path)
    if (item.status == "proposition") != (item.formula is not None):
        raise FormatError(f"{path}.formula", "명제에만 식이 필요합니다")
    if item.formula is not None:
        for key, ref in atom_references(item.formula, f"{path}.formula"):
            slots._known(key, atoms, ref)
    if (item.status == "held") != (item.hold_reason is not None):
        raise FormatError(f"{path}.hold_reason", "보류에만 이유가 필요합니다")
    if item.hold_rule and (item.status != "held" or not item.has_condition):
        raise FormatError(f"{path}.hold_rule", "인원 규칙 보류에는 조건이 필요합니다")
    if item.has_condition and (
        item.status == "correction_only" or (item.status == "held" and not item.hold_rule)
    ):
        raise FormatError(f"{path}.has_condition", "보류와 정정만 항목은 조건 조각을 비웁니다")
    needs_targets = item.status in ("proposition", "amount_without_threshold") or bool(
        item.hold_rule
    )
    if bool(item.targets) != needs_targets:
        raise FormatError(f"{path}.targets", "항목 상태와 결과 대상이 다릅니다")
    if item.status == "amount_without_threshold" and (
        len(item.targets) != 1 or item.targets[0]["kind"] != "amount" or item.has_condition
    ):
        raise FormatError(f"{path}.targets", "문턱 없는 금액 단정에는 금액 대상 하나가 필요합니다")
    if any(t["kind"] == "amount" for t in item.targets) and (
        len(item.targets) != 1 or item.has_condition
    ):
        raise FormatError(f"{path}.targets", "금액 단정은 조건 없는 유일한 결과여야 합니다")
    if item.status == "correction_only" and (not item.relation or item.relation.kind != "correct"):
        raise FormatError(f"{path}.relation", "정정만 항목에는 고침 관계가 필요합니다")
    if not item.hearsay and item.source != item.said_by:
        raise FormatError(f"{path}.source", "직접 발언의 출처는 말한 사람입니다")
    return item


def _links(output, dialogue):
    messages = {m.id: m for m in dialogue.messages}
    order = {key: i for i, key in enumerate(messages)}
    people = {p.id for p in dialogue.people}
    rows, items = slots._index_slots(output, messages)
    for row, path in rows.values():
        if row.empty and row.empty.merged_into is not None:
            dest = row.empty.merged_into
            field = f"{path}.empty.merged_into"
            slots._known(dest, items, field)
            if not any(e.message == row.message for e in items[dest].evidence[:-1]):
                raise FormatError(field, "묶은 항목의 앞 근거에 이 메시지가 없습니다")
        anchors = []
        for j, item in enumerate(row.items):
            field = f"{path}.items[{j}]"
            slots._known(item.said_by, people, f"{field}.said_by")
            if item.source != "unknown":
                slots._known(item.source, people, f"{field}.source")
            _, offset = slots._check_evidence(item, field, row.message, messages, order, rows)
            anchors.append((int(item.id.split(".s")[1]), offset, field))
            slots._check_relation(item, field, items, order)
        previous = -1
        for _, offset, field in sorted(anchors):
            if offset < previous:
                raise FormatError(f"{field}.id", "항목 번호와 원문 조각의 순서가 다릅니다")
            previous = offset


def _parse(data, dialogue):
    require_fields(data, ("origin", "events", "target", "atoms", "messages"), "output")
    slots._choice("model")(data["origin"], "output.origin")
    events, names = read_event_table(data["events"])
    target = slots._record(DirectTarget, predicate=english_id, event=english_id, noun=slots._text)(
        data["target"], "output.target"
    )
    slots._known(target.event, names, "output.target.event")
    people = {p.id for p in dialogue.people}
    atoms, keys = _read_atoms(data["atoms"], people, names)

    def read_row(row, path):
        require_fields(row, ("message", "items", "empty"), path)
        message = slots._message_id(row["message"], f"{path}.message")

        def read_item(item, field):
            return _read_item(item, field, people, names, atoms)

        items = slots._items(read_item)(row["items"], f"{path}.items")
        empty = None
        if not items:
            empty = slots._parse_message(row, path).empty
        elif row["empty"] is not None:
            raise FormatError(f"{path}.empty", "항목이 없을 때만 이유를 적습니다")
        return slots.MessageSlots(message, items, empty)

    rows = slots._items(read_row)(data["messages"], "output.messages")
    output = DirectOutput(data, events, names, target, rows, atoms, keys)
    _links(output, dialogue)
    return output


def validate_direct_output(raw_text, dialogue):
    from src.extract.direct_case import build_direct_case

    data = read_json(raw_text, "output")
    try:
        output = _parse(data, dialogue)
        case = build_direct_case(output, dialogue)
        return output, output.events, case
    except FormatError as error:
        path = error.path
        if path.startswith("slots.messages"):
            path = path.replace("slots.messages", "output.messages", 1)
            if path.endswith(".conditions"):
                path = path.removesuffix(".conditions") + ".has_condition"
        mapped = FormatError(path, str(error).removeprefix(f"{error.path}: "))
        mapped.add_note("direct_output")
        raise mapped from error
