"""서술 표에 적힌 활용형과 고정된 우리말 틀로 단순 문장을 쓴다."""

from dataclasses import replace

from src.extract.slots import AmountCondition, AmountValue, CountCondition, PredicateFact

from .tree import FormatError

_COPULA = {"statement": "이다", "if_form": "이면", "only_if_form": "일 때만"}
_COMPARE = {"ge": "이상", "le": "이하", "gt": "초과", "lt": "미만"}
JOIN_OPERATORS = {"all": "and", "any": "or"}
# 같은 조건 종류에서 문장에 넣을 활용형과 나무 연산자를 고른다.
CONDITION_RULES = {
    "if": ("if_form", "imp"),
    "only_if": ("only_if_form", "imp"),
    "iff": ("statement", "iff"),
    "even_if": (None, None),
}
_PARTICLE_PAIRS = {
    word: pair for pair in (("을", "를"), ("은", "는"), ("이", "가"), ("과", "와")) for word in pair
}


def validate_condition_rules(item, path):
    for field, table in (("condition_kind", CONDITION_RULES), ("join", JOIN_OPERATORS)):
        value = getattr(item, field)
        if item.conditions:
            if not isinstance(value, str) or value not in table:
                raise FormatError(f"{path}.{field}", "조건에 쓸 수 없는 값입니다")
        elif value is not None:
            raise FormatError(f"{path}.{field}", "조건이 없으면 비워야 합니다")


def _particle(name, consonant, vowel):
    syllable = ord(name.rstrip()[-1]) - ord("가")
    return consonant if 0 <= syllable <= ord("힣") - ord("가") and syllable % 28 else vowel


def amount_name(slots, fact):
    event = slots.event_names[fact.event]
    amount = slots.amount_names[fact.amount]
    if fact.basis == "per_person":
        return f"{event}의 1인당 {amount}"
    return f"{event}의 {amount} 총액"


def _quoted_negation(statement, form):
    ending = {"statement": "아니다", "if_form": "아니면", "only_if_form": "아닐 때만"}
    return f"‘{statement}’라는 말이 사실이 {ending[form]}"


def _predicate(slots, fact, subject, form):
    pred = slots.predicates[fact.predicate]
    name = slots.event_names[fact.event]
    pair = _PARTICLE_PAIRS.get(pred.event_particle)
    event = name + (_particle(name, *pair) if pair else pred.event_particle)
    prefix = f"{subject} " if subject else ""
    if fact.negated and fact.negation not in ("안", "못"):
        return _quoted_negation(f"{prefix}{event} {pred.statement}", form)
    negation = f"{fact.negation} " if fact.negated else ""
    return f"{prefix}{event} {negation}{getattr(pred, form)}"


def _clause(slots, names, fact, form, result_subject):
    if isinstance(fact, PredicateFact):
        name = names[fact.subject] if fact.subject is not None else ""
        subject = name + _particle(name, "이", "가") if name else ""
        return _predicate(slots, fact, subject, form)
    if isinstance(fact, CountCondition):
        name = names[result_subject]
        scope = "포함한" if fact.include_subject else "제외한"
        target = slots.target
        noun = f"{slots.event_names[target.event]} {slots.predicates[target.predicate].noun}"
        group = f"{name}{_particle(name, '을', '를')} {scope} 판정 대상"
        return f"{group}의 {noun} 인원이 {fact.k}명 {_COMPARE[fact.cmp]}{_COPULA[form]}"
    name = amount_name(slots, fact)
    subject = name + _particle(name, "이", "가")
    if isinstance(fact, AmountCondition):
        return f"{subject} {fact.threshold_won:,}원 {_COMPARE[fact.cmp]}{_COPULA[form]}"
    return f"{subject} {fact.value_won:,}원{_COPULA[form]}"


def _shared_predicate(facts):
    first = facts[0]
    if not isinstance(first, PredicateFact) or first.negation not in (None, "안", "못"):
        return False
    return all(
        isinstance(fact, PredicateFact)
        and fact.subject is not None
        and replace(fact, subject=first.subject) == first
        for fact in facts
    ) and len({fact.subject for fact in facts}) == len(facts)


def _clauses(slots, names, facts, join, form, result_subject=None):
    if len(facts) == 1:
        return _clause(slots, names, facts[0], form, result_subject)
    if _shared_predicate(facts):
        people = [names[fact.subject] for fact in facts]
        pair = f"{people[-2]}{_particle(people[-2], '과', '와')} {people[-1]}"
        together = ", ".join([*people[:-2], pair])
        if join == "all":
            quantifier = "둘 다" if len(people) == 2 else "모두"
            subject = f"{together}{_particle(people[-1], '이', '가')} {quantifier}"
        else:
            subject = f"{together} 중 한 명 이상이"
        return _predicate(slots, facts[0], subject, form)

    clauses = [_clause(slots, names, f, "statement", result_subject) for f in facts]
    quoted = ", ".join(f"‘{clause}’" for clause in clauses)
    ending = {"statement": "성립한다", "if_form": "성립하면", "only_if_form": "성립할 때만"}
    quantifier = "모두" if join == "all" else "중 하나 이상이"
    return f"{quoted} {quantifier} {ending[form]}"


def simple_sentence(slots, names, item, *, negate_result=False):
    validate_condition_rules(item, "item")
    first = item.results[0]
    if negate_result:
        clauses = [_clause(slots, names, fact, "statement", None) for fact in item.results]
        if len(clauses) == 1:
            return _quoted_negation(clauses[0], "statement")
        return ", ".join(f"‘{clause}’" for clause in clauses) + " 중 어느 것도 성립하지 않는다"
    if isinstance(first, AmountValue):
        return _clause(slots, names, first, "statement", None)
    result = _clauses(slots, names, item.results, "any", "statement")
    if not item.conditions or item.condition_kind == "even_if":
        return result
    form, _ = CONDITION_RULES[item.condition_kind]
    condition = _clauses(slots, names, item.conditions, item.join, form, first.subject)
    if item.condition_kind == "iff":
        particle = _particle(condition, "과", "와")
        return f"‘{condition}’{particle} ‘{result}’의 참·거짓이 같다"
    return f"{condition} {result}"
