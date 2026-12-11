"""검사한 직접 출력에서 판정 원자와 계산 입력을 만든다."""

import re
from collections import Counter
from dataclasses import replace

from src.formula.build import _ordered_items
from src.formula.case import Case, CaseAtom, Held, Premise, case_to_data, parse_case
from src.formula.display import formula_text
from src.formula.tree import FormatError, tree_to_data


def _decision_atoms(output, dialogue, original_indices):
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
                        f"output.atoms[{original_indices[atom_id]}].id",
                        f"판정 원자 ID {atom_id!r}가 다른 의미키와 겹칩니다",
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


def display_labels(output):
    counts = Counter(row.label for row in output.atoms.values())
    labels = {}
    for atom_id, atom in output.atoms.items():
        label = atom.label
        if counts[label] > 1:
            label += f" [{atom_id}]"
        key = output.atom_keys[atom_id]
        if key[0] == "amount":
            symbol = "≤" if key[3] == "le" else "≥"
            label += f" ({symbol} {key[4]}원)"
        labels[atom_id] = label
    return labels


def build_direct_case(output, dialogue):
    original_indices = {row["id"]: i for i, row in enumerate(output.raw["atoms"])}
    people, atoms = _decision_atoms(output, dialogue, original_indices)
    labels = display_labels(output)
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
        if match:
            suffix = ".relation.item" if match[2] == ".replaces" else match[2]
            path = paths[int(match[1])] + suffix
        elif match := re.fullmatch(r"atoms\[(\d+)\](.*)", error.path):
            atom = case.atoms[int(match[1])]
            if atom.id in original_indices:
                path = f"output.atoms[{original_indices[atom.id]}]{match[2]}"
            else:
                path = "output.target.noun" if match[2] == ".label" else "output.target"
        else:
            raise
        raise FormatError(path, str(error).removeprefix(f"{error.path}: ")) from error
