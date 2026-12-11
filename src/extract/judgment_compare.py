"""손 정답을 읽고 모델 판정을 같은 항목·대상·원자 기준으로 대조한다."""

from dataclasses import dataclass
from itertools import zip_longest

from src.extract.compare import _pairs, _reference_aliases, _units
from src.formula.tree import FormatError, english_id, require_fields

_MISSING = object()


def _object(value, path):
    if not isinstance(value, dict):
        raise FormatError(path, "객체가 필요합니다")
    return value


def _field(data, key, path=""):
    if key not in data:
        raise FormatError(f"{path}.{key}" if path else key, "필수 칸이 없습니다")
    return data[key]


def _diff(path, expected, actual):
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(expected.keys() | actual.keys()):
            yield from _diff(
                f"{path}.{key}", expected.get(key, _MISSING), actual.get(key, _MISSING)
            )
    elif isinstance(expected, list) and isinstance(actual, list):
        for i, (left, right) in enumerate(zip_longest(expected, actual, fillvalue=_MISSING)):
            yield from _diff(f"{path}[{i}]", left, right)
    elif type(expected) is not type(actual) or expected != actual:
        difference = {"path": path}
        if expected is not _MISSING:
            difference["expected"] = expected
        if actual is not _MISSING:
            difference["actual"] = actual
        yield difference


def _ids(value, path):
    if not isinstance(value, list) or not all(isinstance(key, str) for key in value):
        raise FormatError(path, "ID 배열이 필요합니다")
    return value


def _answer_values(table, path):
    values = {}
    for key, answer in _object(table, path).items():
        at = f"{path}.{key}"
        value = _field(_object(answer, at), "value", at)
        if value is not None and type(value) is not bool:
            raise FormatError(f"{at}.value", "참·거짓 또는 null이 필요합니다")
        values[key] = {"value": value}
    return values


def expected_modes(data):
    expected = _object(data.get("expected", {}), "expected")
    for key in expected:
        if key not in ("on", "off", "changed_people", "sources", "conditions", "wrong_goal"):
            raise FormatError(f"expected.{key}", "알 수 없는 정답 칸입니다")
    if "changed_people" in expected:
        for i, key in enumerate(_ids(expected["changed_people"], "expected.changed_people")):
            english_id(key, f"expected.changed_people[{i}]")
    modes = {}
    for mode in ("on", "off"):
        if mode not in expected:
            continue
        path = f"expected.{mode}"
        row = _object(expected[mode], path)
        status = _field(row, "status", path)
        if status not in ("normal", "conflict"):
            raise FormatError(f"{path}.status", "normal 또는 conflict가 필요합니다")
        active = _ids(_field(row, "active_premise_ids", path), f"{path}.active_premise_ids")
        projected = {"status": status, "active_premise_ids": active}
        if status == "normal":
            for key in ("people", "external"):
                if key == "people" or key in row:
                    projected[key] = _answer_values(_field(row, key, path), f"{path}.{key}")
        modes[mode] = projected
    return modes


def read_aliases(data, gold):
    aliases = data.get("id_aliases", {"predicates": {}, "events": {}})
    require_fields(aliases, ("predicates", "events"), "id_aliases")
    for name, table in (("predicates", gold.predicates), ("events", gold.event_names)):
        for key, dest in _object(aliases[name], f"id_aliases.{name}").items():
            if not isinstance(dest, str) or dest not in table or key in table:
                raise FormatError(
                    f"id_aliases.{name}.{key}", "사례의 정식 ID로 가는 별칭이 필요합니다"
                )
    return aliases


def predicate_atom_keys(slots, case, predicates, events):
    """원자의 사람·사건으로 접미사를 정해 밑줄이 있는 ID도 온전히 대응한다."""
    keys = {}
    for atom in case.atoms:
        suffix = f"_{atom.person}_{atom.event}" if atom.person is not None else f"_{atom.event}"
        predicate = atom.id.removesuffix(suffix)
        if atom.id.endswith(suffix) and predicate in slots.predicates:
            keys[atom.id] = (predicates[predicate], atom.person, events[atom.event])
    return keys


@dataclass
class JudgmentReferences:
    predicates: dict
    events: dict
    automatic: list
    predicate_ids: dict
    event_ids: dict


def judgment_references(gold, gold_events, model, model_events, aliases):
    """한 사건 대화의 판정·식 대조에 적용할 ID와 자동 대응 근거를 만든다."""
    events = dict(aliases["events"])
    predicates = dict(aliases["predicates"])
    automatic = []
    if len(gold_events) == len(model_events) == 1:
        for mapping, kind, source, target, reason in (
            (events, "사건", model_events[0].id, gold_events[0].id, "정답·모델 사건 하나"),
            (predicates, "서술", model.target.predicate, gold.target.predicate, "판정 대상 서술"),
        ):
            if source != target and source not in mapping:
                mapping[source] = target
                automatic.append(dict(kind=kind, source=source, target=target, reason=reason))
    event_ids = [e.id for e in model_events]
    return JudgmentReferences(
        _reference_aliases(model.predicates, predicates),
        _reference_aliases(event_ids, events),
        automatic,
        {k: predicates.get(k, k) for k in model.predicates},
        {k: events.get(k, k) for k in event_ids},
    )


def automatic_text(automatic):
    if automatic is None:
        return "대응 자료 없음"
    return (
        ", ".join(f"{a['kind']} {a['source']} → {a['target']}({a['reason']})" for a in automatic)
        or "없음"
    )


def judgment_alignment(gold, gold_case, run, aliases):
    model = run.final_slots
    pairs = _pairs(_units(gold)[1], _units(model)[1], gold_case.messages)
    refs = judgment_references(gold, gold_case.events, model, run.events, aliases)
    gold_keys = predicate_atom_keys(
        gold, gold_case, {k: k for k in gold.predicates}, {e.id: e.id for e in gold_case.events}
    )
    by_key = {key: atom for atom, key in gold_keys.items()}
    model_keys = predicate_atom_keys(model, run.case, refs.predicates, refs.events)
    candidates = predicate_atom_keys(model, run.case, refs.predicate_ids, refs.event_ids)
    return {
        "automatic": refs.automatic,
        "attendance": refs.predicates[model.target.predicate] == "attend",
        "items": {model_id: gold_id for gold_id, model_id in pairs.items()},
        "expected_target": [gold.target.predicate, gold.target.event],
        "model_target": [model.target.predicate, model.target.event],
        "same_target": (refs.predicates[model.target.predicate], refs.events[model.target.event])
        == (gold.target.predicate, gold.target.event),
        "ambiguous_atoms": {
            atom: by_key[key]
            for atom, key in candidates.items()
            if key != model_keys[atom] and key in by_key
        },
        "atoms": {atom: by_key[key] for atom, key in model_keys.items() if key in by_key},
    }


def score_mode(expected, actual, alignment, path):
    """한 설정에서 분자·분모와 단건 명령에 보여 줄 차이를 함께 계산한다."""
    diffs = list(_diff(f"{path}.status", expected["status"], actual["status"]))
    scores = {"status": [int(not diffs), 1], "people": None, "external": None}
    active = actual["active_premise_ids"]
    aligned = [alignment["items"].get(key) for key in active]
    active_match = None not in aligned and set(aligned) == set(expected["active_premise_ids"])
    scores["active"] = [int(active_match), 1]
    if not active_match:
        display = [
            mapped if mapped is not None else f"짝 없음({key})"
            for key, mapped in zip(active, aligned, strict=True)
        ]
        diffs.append(
            {
                "path": f"{path}.active_premise_ids",
                "expected": sorted(set(expected["active_premise_ids"])),
                "actual": sorted(set(display)),
            }
        )
    if expected["status"] == "conflict":
        return scores, diffs
    normal = actual["status"] == "normal"
    same_target = alignment["same_target"]
    if not same_target:
        diffs.append(
            {
                "path": f"{path}.target (판정 대상 다름)",
                "expected": alignment["expected_target"],
                "actual": alignment["model_target"],
            }
        )
    matched = 0
    for key, answer in expected["people"].items():
        value = actual["people"].get(key, {}).get("value", _MISSING) if normal else _MISSING
        if same_target and answer["value"] is value:
            matched += 1
        elif same_target and normal:
            diffs.extend(_diff(f"{path}.people.{key}.value", answer["value"], value))
    if normal:
        for key in sorted(actual["people"].keys() - expected["people"].keys()):
            diffs.extend(
                _diff(f"{path}.people.{key}.value", _MISSING, actual["people"][key]["value"])
            )
    scores["people"] = [matched, len(expected["people"])]
    if "external" in expected:
        external = {}
        failures = []
        for key, row in actual["external"].items():
            mapped = alignment["atoms"].get(key)
            if mapped is None or mapped in external:
                failures.append(
                    {
                        "path": f"{path}.external.{key}",
                        "unmapped_atom": key,
                        "target": mapped or alignment.get("ambiguous_atoms", {}).get(key),
                    }
                )
            else:
                external[mapped] = {"value": row["value"]}
        errors = list(_diff(f"{path}.external", expected["external"], external))
        scores["external"] = [int(normal and not failures and not errors), 1]
        diffs.extend(failures)
        diffs.extend(errors)
    return scores, diffs
