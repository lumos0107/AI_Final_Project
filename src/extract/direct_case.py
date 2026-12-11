"""검사한 직접 출력에서 판정 원자와 계산 입력을 만든다."""

import re
from dataclasses import replace

from src.formula.build import _ordered_items
from src.formula.case import Case, CaseAtom, Held, Premise, case_to_data, parse_case
from src.formula.display import formula_text
from src.formula.tree import FormatError, tree_to_data


def _decision_atoms(output, dialogue):
    by_key = {key: atom_id for atom_id, key in output.atom_keys.items()}
    atoms = {}
    people = []
    for person in dialogue.people:
        target_id = None
        if person.target or person.external:
            target = output.target
            key = ("fact", target.predicate, person.id, target.event)
            atom_id = by_key.get(key)
            if atom_id is None:
                atom_id = f"{target.predicate}_{person.id}_{target.event}"
                if atom_id in output.atom_keys:
                    raise FormatError(
                        "output.atoms", f"판정 원자 ID {atom_id!r}가 다른 의미키와 겹칩니다"
                    )
                label = f"{person.name}의 {output.event_names[target.event]} {target.noun}"
                output.atoms[atom_id] = CaseAtom(atom_id, label, person.id, target.event)
                output.atom_keys[atom_id] = key
            atoms[atom_id] = output.atoms[atom_id]
            if person.target:
                target_id = atom_id
        people.append(replace(person, target_atom_id=target_id))
    atoms.update(output.atoms)
    return tuple(people), atoms


def build_direct_case(output, dialogue):
    people, atoms = _decision_atoms(output, dialogue)
    labels = {key: row.label for key, row in atoms.items()}
    premises, held, paths = [], [], []
    emitted = set()
    for item, path in _ordered_items(output, dialogue.messages):
        path = path.replace("slots.messages", "output.messages")
        if item.status == "correction_only":
            raise FormatError(f"{path}.status", "순수 취소 미지원")
        correct = item.relation is not None and item.relation.kind == "correct"
        if item.formula is None:
            if correct:
                raise FormatError(
                    f"{path}.relation", "새 전제가 없는 고침을 계산 입력에 옮길 수 없습니다"
                )
            if item.status == "held":
                held.append(Held(item.evidence[-1].message, item.hold_reason))
            continue
        replaces = item.relation.item if correct and item.relation.item in emitted else None
        premises.append(
            Premise(
                id=item.id,
                formula=item.formula,
                evidence=tuple(e.message for e in item.evidence),
                said_by=item.said_by,
                source=item.source,
                hearsay=item.hearsay,
                replaces=replaces,
                sentence=formula_text(tree_to_data(item.formula), labels),
            )
        )
        paths.append(path)
        emitted.add(item.id)
    case = Case(
        1,
        output.events,
        people,
        tuple(atoms.values()),
        dialogue.messages,
        tuple(premises),
        tuple(held),
    )
    try:
        return parse_case(case_to_data(case))
    except FormatError as error:
        match = re.fullmatch(r"premises\[(\d+)\](.*)", error.path)
        if not match:
            raise
        path = paths[int(match[1])] + match[2]
        raise FormatError(path, str(error).removeprefix(f"{error.path}: ")) from error
