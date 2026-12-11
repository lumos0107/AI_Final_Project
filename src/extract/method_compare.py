"""손 전제와 모델 전제를 근거·대상으로 짝짓고 모든 원자 배정에서 비교한다."""

from itertools import product

from src.extract.compare import _pairs, _units
from src.extract.direct_output import DirectOutput
from src.extract.judgment_compare import judgment_references
from src.extract.slots import AmountCondition, PredicateFact
from src.formula.build import _AtomTable, _select_conditions, _threshold
from src.formula.tree import FormatError, atom_ids, evaluate


def slot_atom_keys(slots, case):
    # 생성기가 쓰는 ID와 의미키를 같은 등록 함수에서 얻는다. 밑줄로 ID를 분해하지 않는다.
    table = _AtomTable(slots, case.people)
    for person in case.people:
        if person.target or person.external:
            table.predicate(slots.target.predicate, person.id, slots.target.event, "target")
    emitted = {p.id for p in case.premises}
    target_count = sum(p.target for p in case.people)
    for row in slots.messages:
        for item in row.items:
            if item.id not in emitted:
                continue
            indices, _ = _select_conditions(item, target_count)
            for fact in (*(item.conditions[i] for i in indices), *item.results):
                if isinstance(fact, PredicateFact):
                    table.predicate(fact.predicate, fact.subject, fact.event, item.id)
                elif isinstance(fact, AmountCondition):
                    table.amount(_threshold(fact), item.id)
    keys = {}
    for atom in case.atoms:
        key = table.keys[atom.id]
        if isinstance(key, AmountCondition):
            key = ("amount", key.amount, key.basis, key.cmp, key.threshold_won, key.event)
        keys[atom.id] = key
    return keys


def _translated(key, predicates, events):
    if key[0] == "fact":
        return ("fact", predicates[key[1]], key[2], events[key[-1]])
    return (*key[:-1], events[key[-1]])


def atom_alignment(gold, model, refs):
    by_key = {v: k for k, v in gold.items()}
    if len(by_key) != len(gold) or len(set(model.values())) != len(model):
        raise FormatError("atoms", "원자 ID와 의미키가 일대일이어야 합니다")
    mapped = {}
    ambiguous = {}
    for atom, key in model.items():
        strict = _translated(key, refs.predicates, refs.events)
        candidate = _translated(key, refs.predicate_ids, refs.event_ids)
        if strict in by_key:
            mapped[atom] = by_key[strict]
        elif candidate in by_key:
            ambiguous[atom] = by_key[candidate]
    return mapped, ambiguous


def method_alignment(gold, gold_case, model, model_case, aliases):
    pairs = _pairs(_units(gold)[1], _units(model)[1], gold_case.messages)
    refs = judgment_references(gold, gold_case.events, model, model_case.events, aliases)
    keys = model.atom_keys if isinstance(model, DirectOutput) else slot_atom_keys(model, model_case)
    mapped, ambiguous = atom_alignment(slot_atom_keys(gold, gold_case), keys, refs)
    target = model.target
    return dict(
        automatic=refs.automatic,
        attendance=refs.predicates[target.predicate] == "attend",
        items={v: k for k, v in pairs.items()},
        atoms=mapped,
        ambiguous_atoms=ambiguous,
        expected_target=[gold.target.predicate, gold.target.event],
        model_target=[target.predicate, target.event],
        same_target=(refs.predicates[target.predicate], refs.events[target.event])
        == (gold.target.predicate, gold.target.event),
    )


def equivalent(expected, actual, mapped):
    left = {key: ("gold", key) for key in atom_ids(expected)}
    right = {
        key: (("gold", mapped[key]) if key in mapped else ("model", key))
        for key in atom_ids(actual)
    }
    variables = sorted(set(left.values()) | set(right.values()))
    for assignment in product((False, True), repeat=len(variables)):
        values = dict(zip(variables, assignment, strict=True))
        if evaluate(expected, {k: values[v] for k, v in left.items()}) != evaluate(
            actual, {k: values[v] for k, v in right.items()}
        ):
            return False
    return True


def formula_counts(gold, model, alignment):
    expected = {p.id: p.formula for p in gold.premises}
    if model is None:
        return (len(expected), None, 0, 0, len(expected), 0)
    actual = {p.id: p.formula for p in model.premises}
    gold_count, model_count = len(expected), len(actual)
    if len(set(alignment["items"].values())) != len(alignment["items"]):
        raise FormatError("items", "정답 항목에 예측 항목 둘을 짝지을 수 없습니다")
    same = different = missing = extra = 0
    for model_id, gold_id in alignment["items"].items():
        left, right = expected.pop(gold_id, None), actual.pop(model_id, None)
        if left is None:
            extra += int(right is not None)
        elif right is None:
            missing += 1
        elif equivalent(left, right, alignment["atoms"]):
            same += 1
        else:
            different += 1
    missing += len(expected)
    extra += len(actual)
    if gold_count != same + different + missing or model_count != same + different + extra:
        raise FormatError("premises", "전제 수와 식 비교 집계가 다릅니다")
    return gold_count, model_count, same, different, missing, extra


def on_hit(expected, result):
    actual = result["on"]
    if actual is None or actual["status"] != expected["status"]:
        return False
    if expected["status"] == "conflict":
        return True
    return result["same_target"] and {k: v["value"] for k, v in actual["people"].items()} == {
        k: v["value"] for k, v in expected["people"].items()
    }
