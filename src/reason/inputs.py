"""활성 명제에서 그 시점의 계산 입력을 만든다. 인원 조건의 셀 사람을 여기서 펼친다."""

from contextlib import nullcontext
from dataclasses import dataclass

from src.dialogue.db import InputError, transaction
from src.dialogue.entities import effective_catalog
from src.formula.tree import Atom, Count, Operation, Tree, tree_to_data
from src.reason.active import Dropped, read_premises


@dataclass(frozen=True)
class AtomInfo:
    id: str
    label: str
    kind: str  # target(판정할 대상), external(외부 사실), other(금액 기준 등)
    subject: str | None
    predicate: str
    event: str | None


@dataclass(frozen=True)
class CalcPremise:
    id: str
    sentence: str
    formula: Tree
    speaker: str
    hearsay: bool
    evidence: tuple[str, ...]


@dataclass(frozen=True)
class CalcInput:
    dialogue_id: str
    last_seq: int
    atoms: tuple[AtomInfo, ...]
    premises: tuple[CalcPremise, ...]
    dropped: tuple[Dropped, ...] = ()
    names: tuple[tuple[str, str], ...] = ()  # (참여자 ID, 이름)

    def atom(self, key):
        for atom in self.atoms:
            if atom.id == key:
                return atom
        raise InputError(f"없는 원자입니다: {key}")


class EmptyScope(InputError):
    """판정 대상이 생기면 같은 규칙을 다시 펼친다."""


def expand(node, targets, people, path="formula"):
    """저장 나무를 계산 나무로 바꾼다. 인원 규칙은 지금의 판정할 대상으로 펼친다.

    인원은 판정할 대상 가운데 대화 참여자인 주체만 센다. 외부 사실은 세지 않는다(04 문서 3장).
    """
    op = node["op"]
    if op == "atom":
        return Atom(node["id"])
    if op != "count":
        args = (expand(a, targets, people, f"{path}.args[{i}]") for i, a in enumerate(node["args"]))
        return Operation(op, tuple(args))
    rule = node["rule"]
    members = tuple(
        Atom(atom)
        for subject, predicate, event, atom in targets
        if predicate == rule["predicate"]
        and event == rule["event"]
        and subject in people
        and subject != rule["exclude_subject"]
    )
    k = node["k"]
    if k in ("all", "some"):
        if not members:
            raise EmptyScope("셀 사람이 없습니다")
        k = len(members) if k == "all" else 1
    return Count(members, node["cmp"], k)


def build_input(db):
    with nullcontext() if db.in_transaction else transaction(db):
        info = db.execute("SELECT dialogue_id,last_seq FROM dialogue_info").fetchone()
        catalog = effective_catalog(db)
        rows = list(db.execute("SELECT * FROM atoms ORDER BY rowid"))
        premises, dropped = read_premises(db)
    by_meaning = {(r["subject_id"], r["predicate"], r["event_id"]): r["id"] for r in rows}
    targets = []
    for target in catalog["targets"].values():
        if target.get("excluded"):
            continue
        meaning = target["subject"], target["predicate"], target["event"]
        if meaning not in by_meaning:
            raise InputError(f"판정할 대상에 원자가 없습니다: {target['id']}")
        targets.append((*meaning, by_meaning[meaning]))
    target_atoms = {atom for *_, atom in targets}
    people = set(catalog["people"])

    def kind(row):
        if row["id"] in target_atoms:
            return "target"
        fact = catalog["external"].get(row["subject_id"])
        return "external" if fact and not fact.get("excluded") else "other"

    atoms = tuple(
        AtomInfo(r["id"], r["label"], kind(r), r["subject_id"], r["predicate"], r["event_id"])
        for r in rows
    )
    active = []
    dropped = list(dropped)
    for p in premises:
        try:
            formula = expand(p.formula, targets, people)
        except EmptyScope:
            dropped.append(Dropped(p.id, "empty_scope", None))
            continue
        active.append(CalcPremise(p.id, p.sentence, formula, p.speaker, p.hearsay, p.evidence))
    return CalcInput(
        dialogue_id=info["dialogue_id"],
        last_seq=info["last_seq"],
        atoms=atoms,
        premises=tuple(active),
        dropped=tuple(dropped),
        names=tuple((key, p["name"]) for key, p in catalog["people"].items()),
    )


def input_to_data(calc):
    """넘기는 형식. 저장하지 않고 요청 때마다 다시 만든다."""
    return dict(
        version=2,
        dialogue_id=calc.dialogue_id,
        last_seq=calc.last_seq,
        atoms=[
            dict(id=a.id, label=a.label, kind=a.kind, subject=a.subject, event=a.event)
            for a in calc.atoms
        ],
        premises=[
            dict(
                id=p.id,
                sentence=p.sentence,
                formula=tree_to_data(p.formula),
                said_by=p.speaker,
                hearsay=p.hearsay,
                evidence=list(p.evidence),
            )
            for p in calc.premises
        ],
        dropped=[dict(id=d.id, reason=d.reason, by=d.by) for d in calc.dropped],
    )
