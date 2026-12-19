"""읽기 칸의 잎 하나를 저장 나무와 원자 연결로 옮긴다."""

import json
import operator
from collections import defaultdict

from src.dialogue.atoms import atom_id, ensure_atom
from src.dialogue.db import encode
from src.dialogue.entities import names_in
from src.dialogue.measures import LIMITS, VALUES, description, magnitude
from src.dialogue.sentences import count_scope
from src.dialogue.stored_tree import inspect_formula

WAITING_FOR_LIMIT = "비교할 금액 기준이 없습니다"
COMPARE = {"ge": operator.ge, "le": operator.le, "gt": operator.gt, "lt": operator.lt}


class CannotForm(ValueError):
    """이 발언을 명제 하나로 정할 수 없다."""


class MissingLimit(CannotForm):
    """비교 기준이 들어오면 같은 칸으로 식을 다시 만들 수 있다."""


def operation(op, *args):
    return {"op": op, "args": list(args)}


def joined(nodes, join):
    return nodes[0] if len(nodes) == 1 else operation({"all": "and", "any": "or"}[join], *nodes)


def comparison_group(fact):
    if fact["kind"] in ("measure_limit", "measure_value"):
        return fact["event"], fact["metric"], fact["dimension"], fact["unit"]
    return fact["event"], fact["amount"], fact["basis"]


def limits_in(db, names):
    rows = db.execute("""SELECT read_item,status FROM sentences
                         WHERE status='simple' OR formula IS NOT NULL ORDER BY rowid""")
    previous, candidates = [], []
    for raw, status in rows:
        item = json.loads(raw)
        limits = [f for f in item["conditions"] if f["kind"] in LIMITS]
        if limits and item["condition_kind"] != "even_if":
            if status == "simple":
                candidates.append((item, limits))
            else:
                previous.extend(limits)

    # 같은 메시지의 값과 조건은 순서에 상관없이 만난다. 식을 못 만든
    # 조건을 빼면서, 그 조건에만 의존했던 값도 같이 보류되도록 한다.
    while True:
        groups = defaultdict(dict)
        for fact in previous + [f for _, limits in candidates for f in limits]:
            groups[comparison_group(fact)][fact["cmp"], magnitude(fact)] = fact
        valid = []
        for item, limits in candidates:
            try:
                compile_item(item, groups, names)
            except CannotForm:
                continue
            valid.append((item, limits))
        if len(valid) == len(candidates):
            return groups
        candidates = valid


def limit_predicate(fact):
    if fact["kind"] == "measure_limit":
        return description(fact)
    basis = {"per_person": "1인당", "total": "총액"}[fact["basis"]]
    bound = fact["threshold_won"]
    won = f"{bound // 10000:,}만 원" if bound and bound % 10000 == 0 else f"{bound:,}원"
    cmp = {"ge": "이상", "le": "이하", "gt": "초과", "lt": "미만"}[fact["cmp"]]
    return f"{fact['amount']} {basis} {won} {cmp}"


def count_node(fact, item):
    scope = (
        (fact["predicate"], fact["event"]) if fact["kind"] == "quantified" else count_scope(item)
    )
    if scope is None:
        raise CannotForm("인원 조건에서 셀 대상의 서술과 사건을 하나로 정할 수 없습니다")
    predicate, event = scope
    rule = {
        "from": "targets",
        "predicate": predicate,
        "event": event,
        "exclude_subject": None if fact["include_speaker"] else item["speaker"],
    }
    cmp, k = fact.get("cmp", "ge"), fact["k"]
    if cmp == "lt" and k == 0:
        return operation("not", dict(op="count", rule=rule, cmp="ge", k=0))
    if cmp == "gt":
        cmp, k = "ge", k + 1
    elif cmp == "lt":
        cmp, k = "le", k - 1
    return dict(op="count", rule=rule, cmp=cmp, k=k)


def compile_item(item, limits, names):
    """완전한 식이 생겼을 때만 호출자가 원자와 식을 함께 쓴다."""
    definitions = {}

    def atom(subject, predicate, event, label=None):
        key = atom_id(subject, predicate, event)
        definitions[key] = (subject, predicate, event, label)
        return {"op": "atom", "id": key}

    def limit_atom(fact):
        predicate = limit_predicate(fact)
        label = " ".join(filter(None, (names.get(fact["event"]), predicate))) + "이다."
        return atom(None, predicate, fact["event"], label)

    def node(fact):
        kind = fact["kind"]
        if kind == "fact":
            positive = atom(fact["subject"], fact["predicate"], fact["event"])
            return operation("not", positive) if fact["negation"] else positive
        if kind in ("count", "quantified"):
            counted = count_node(fact, item)
            return operation("not", counted) if fact.get("negated") else counted
        if kind in LIMITS:
            return limit_atom(fact)
        bounds = limits.get(comparison_group(fact))
        if not bounds:
            raise MissingLimit(
                WAITING_FOR_LIMIT
                if kind == "amount_value"
                else "같은 대상과 단위의 비교 기준이 없습니다"
            )
        values = []
        for (cmp, threshold), limit in sorted(bounds.items()):
            leaf = limit_atom(limit)
            true = COMPARE[cmp](magnitude(fact), threshold)
            values.append(leaf if true else operation("not", leaf))
        return joined(values, "all")

    result = joined([node(fact) for fact in item["results"]], item["result_join"])
    kind = item["condition_kind"]
    if kind in (None, "even_if"):
        return result, definitions
    condition = joined([node(fact) for fact in item["conditions"]], item["condition_join"])
    if kind == "only_if":
        return operation("imp", result, condition), definitions
    return operation("iff" if kind == "iff" else "imp", condition, result), definitions


def write_propositions(db, *, defer_values=False):
    names = names_in(db)
    limits = limits_in(db, names)
    for key, raw in db.execute(
        "SELECT id,read_item FROM sentences WHERE status='simple' ORDER BY rowid"
    ).fetchall():
        item = json.loads(raw)
        if defer_values and any(r["kind"] in VALUES for r in item["results"]):
            continue  # 자리 7이 같은 메시지에 묶인 비교 조건을 추가할 수 있다.
        try:
            formula, definitions = compile_item(item, limits, names)
        except CannotForm as error:
            db.execute(
                "UPDATE sentences SET status='held',hold_reason=?,waiting_for_limit=? WHERE id=?",
                (str(error), isinstance(error, MissingLimit), key),
            )
            continue
        atom_ids, _ = inspect_formula(formula)
        for subject, predicate, event, label in definitions.values():
            ensure_atom(db, subject, predicate, event, names, label=label)
        db.execute(
            "UPDATE sentences SET formula=?,status='proposition' WHERE id=?", (encode(formula), key)
        )
        db.executemany(
            "INSERT INTO sentence_atoms VALUES (?,?)",
            [(key, member) for member in sorted(atom_ids)],
        )
    return limits
