"""계산 입력 하나와 요청 하나로 전제 충돌과 원자마다 확정·미정을 판정한다."""

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import product
from typing import Literal

from src.formula.case import Case, Premise
from src.formula.tree import FormatError, evaluate, require_fields

type Hearsay = Literal["on", "off"]
type Value = bool | None


@dataclass(frozen=True)
class Query:
    """판정을 요청할 때의 설정. 지금은 전언 켬·끔 하나."""

    hearsay: Hearsay


@dataclass(frozen=True)
class Judgment:
    status: Literal["normal", "conflict"]
    active_premise_ids: tuple[str, ...]
    people: dict[str, Value]
    external: dict[str, Value]

    def to_data(self) -> dict:
        """사례 파일 expected의 on·off와 같은 칸 이름으로 바꾼다(근거는 2단계)."""
        return {
            "status": self.status,
            "active_premise_ids": list(self.active_premise_ids),
            "people": {key: {"value": value} for key, value in self.people.items()},
            "external": {key: {"value": value} for key, value in self.external.items()},
        }


def parse_query(value: object) -> Query:
    data = require_fields(value, ("hearsay",), "query")
    if data["hearsay"] not in ("on", "off"):
        raise FormatError("query.hearsay", "on 또는 off가 필요합니다")
    return Query(data["hearsay"])


def active_premises(case: Case, query: Query) -> tuple[Premise, ...]:
    """다른 전제가 정정한 전제를 먼저 빼고, 전언 끔이면 남은 것 가운데 전언을 뺀다."""
    replaced = {p.replaces for p in case.premises if p.replaces is not None}
    kept = (p for p in case.premises if p.id not in replaced)
    return tuple(p for p in kept if query.hearsay == "on" or not p.hearsay)


def models(case: Case, premises: tuple[Premise, ...]) -> Iterator[dict[str, bool]]:
    """원자 표의 모든 참·거짓 배정 가운데 전제를 모두 지키는 것을 차례로 돌려준다."""
    ids = [atom.id for atom in case.atoms]
    for bits in product((False, True), repeat=len(ids)):
        row = dict(zip(ids, bits, strict=True))
        if all(evaluate(p.formula, row) for p in premises):
            yield row


def judge(case: Case, query: Query) -> Judgment:
    active = active_premises(case, query)
    possible: dict[str, set[bool]] = {atom.id: set() for atom in case.atoms}
    found = False
    for row in models(case, active):
        found = True
        for atom_id, value in row.items():
            possible[atom_id].add(value)
    active_ids = tuple(p.id for p in active)
    if not found:
        return Judgment("conflict", active_ids, {}, {})

    def value(atom_id: str) -> Value:
        values = possible[atom_id]
        return next(iter(values)) if len(values) == 1 else None

    external_people = {p.id for p in case.people if p.external}
    return Judgment(
        status="normal",
        active_premise_ids=active_ids,
        people={p.id: value(p.target_atom_id) for p in case.people if p.target},
        external={a.id: value(a.id) for a in case.atoms if a.person in external_people},
    )
