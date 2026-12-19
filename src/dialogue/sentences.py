"""검사한 발언을 고정된 한국어 문장 틀로 읽는다."""

from src.dialogue.measures import description

NOMINAL_PREDICATES = ("참석", "신청", "발송", "회비 납부")


def particle(name, consonant, vowel):
    last = ord(name[-1]) - ord("가")
    return name + (consonant if 0 <= last <= 11171 and last % 28 else vowel)


# 평서형, 조건형. 명사형 서술은 부정어를 명사와 '하다' 사이에 둔다.
def phrase(fact, names, speaker):
    kind = fact["kind"]
    event = names.get(fact.get("event"), "")
    if kind in ("measure_limit", "measure_value"):
        return " ".join(filter(None, (event, description(fact)))) + "이다"
    if kind in ("count", "quantified"):
        scope = "포함하고" if fact["include_speaker"] else "제외하고"
        if fact["k"] == "all":
            counted = "모든 사람이"
        elif fact["k"] == "some":
            counted = "누군가가" if kind == "quantified" else "한 사람이라도"
        else:
            cmp = {"ge": "이상", "le": "이하", "gt": "초과", "lt": "미만"}[fact["cmp"]]
            counted = f"{fact['k']}명 {particle(cmp, '이', '가')}"
        action = phrase(
            dict(
                kind="fact",
                subject=None,
                predicate=fact["predicate"],
                event=fact.get("event"),
                negation=None,
            ),
            names,
            speaker,
        )
        text = f"{particle(speaker, '을', '를')} {scope} {counted} {action}"
        return f"「{text}」는 사실이 아니다" if fact.get("negated") else text
    if kind in ("amount_limit", "amount_value"):
        amount = " ".join(filter(None, (event, fact["amount"])))
        basis = {"per_person": "1인당", "total": "총액"}[fact["basis"]]
        if kind == "amount_value":
            return f"{particle(amount, '은', '는')} {basis} {fact['value_won']:,}원이다"
        cmp = {"ge": "이상", "le": "이하", "gt": "초과", "lt": "미만"}[fact["cmp"]]
        return f"{particle(amount, '이', '가')} {basis} {fact['threshold_won']:,}원 {cmp}이다"

    subject = names.get(fact["subject"], "")
    prefix = particle(subject, "이", "가") + " " if subject else ""
    predicate = fact["predicate"]
    neg = fact["negation"]
    event_text = event + "에 " if event else ""
    if neg == "기타":
        positive = phrase(dict(fact, negation=None), names, speaker)
        return f"「{positive}」라는 말이 사실이 아니다"
    modifier = f"{neg} " if neg else ""
    if predicate in NOMINAL_PREDICATES:
        verb = predicate + (" " if neg else "") + modifier + "한다"
    elif predicate == "답변에 표를 넣다":
        verb = "답변에 표를 " + modifier + "넣는다"
    elif predicate == "입금 확인":
        verb = "입금이 확인" + (" " + modifier if neg else "") + "된다"
    else:
        prefix = subject + "에 대해 " if subject else ""
        event_text = event + "에서 " if event else ""
        verb = f"서술 「{predicate}」의 내용이 성립" + (" " + modifier if neg else "") + "한다"
    return prefix + event_text + verb


def joined(facts, join, names, speaker, shown, *, mark_unspecified=False):
    def render(fact):
        event = fact.get("event")
        if shown is not None and event in shown:
            fact = dict(fact, event=None)
        elif shown is not None and event is not None:
            shown.add(event)
        text = phrase(fact, names, speaker)
        return "(사건 미지정) " + text if mark_unspecified and event is None else text

    if len(facts) == 1:
        return render(facts[0])
    first = facts[0]
    if (
        shown is not None
        and first["kind"] == "fact"
        and all(
            fact.get("subject") and dict(fact, subject=None) == dict(first, subject=None)
            for fact in facts
        )
    ):
        subjects = [names[fact["subject"]] for fact in facts]
        group = " ".join(particle(name, "과", "와") for name in subjects[:-1])
        if join == "all":
            group += (
                " "
                + particle(subjects[-1], "이", "가")
                + (" 둘 다" if len(facts) == 2 else " 모두")
            )
        else:
            group += f" {subjects[-1]} 중 한 사람이라도"
        return f"{group} {render(dict(first, subject=None))}"
    parts = [f"「{render(fact)}」" for fact in facts]
    ending = "모두 성립한다" if join == "all" else "중 하나 이상이 성립한다"
    return f"{', '.join(parts)} {ending}"


def clause(text, kind):
    for plain, forms in (
        ("한다", {"if": "하면", "only_if": "할 때만", "and": "하고"}),
        ("된다", {"if": "되면", "only_if": "될 때만", "and": "되고"}),
        ("넣는다", {"if": "넣으면", "only_if": "넣을 때만", "and": "넣고"}),
        ("아니다", {"if": "아니면", "only_if": "아닐 때만", "and": "아니고"}),
        ("이다", {"if": "이면", "only_if": "일 때만", "and": "이고"}),
    ):
        if text.endswith(plain):
            return text.removesuffix(plain) + forms[kind]
    raise ValueError("문장 틀에 대응하는 조건 어미가 없습니다")


def count_scope(item, targets=()):
    if "count_scope" in item:
        return tuple(item["count_scope"]) if item["count_scope"] else None
    results = {
        (r["predicate"], r["event"])
        for r in item["results"]
        if r["kind"] == "fact" and (r["subject"] or "").startswith("p")
    }
    if len(results) > 1:
        return None
    # 조건 절에서 서술이 분명하면 그 짝을 먼저 쓴다.
    clauses = [q["quote"].split("면", 1)[0] for q in item["evidence"] if "면" in q["quote"]]
    scopes = {
        (predicate, event)
        for predicate, event in (targets or results)
        if any(
            predicate in clause or (predicate == "참석" and clause.endswith("가"))
            for clause in clauses
        )
    }
    if len(scopes) == 1:
        return next(iter(scopes))
    if len(targets) == 1:
        (target,) = targets
        if any(
            clause.rstrip().endswith(("명이", "명 이상이", "명 이하이", "명 초과이", "명 미만이"))
            for clause in clauses
        ):
            return target
        # '신청하면 발송'처럼 조건에 다른 행동을 명시한 경우에는 결과로 대신 셀 수 없다.
        named_actions = tuple(predicate + "하" for predicate in NOMINAL_PREDICATES)
        if target in results and not any(
            clause.rstrip().endswith(named_actions) for clause in clauses
        ):
            return target
    return None


def simple_sentence(item, names):
    who = names[item["speaker"]]
    conditions = item["conditions"] if item["condition_kind"] != "even_if" else []
    results = item["results"]
    result_events = {f["event"] for f in results if f.get("event")}
    events = result_events | {f["event"] for f in conditions if f.get("event")}
    if any(f["kind"] == "count" for f in conditions):
        scope = count_scope(item)
        if scope is None:
            raise ValueError("인원 조건에서 셀 대상을 정할 수 없습니다")
        predicate, event = scope
        if event:
            events.add(event)
        count_event = None if len(events) == 1 and event in result_events else event
        conditions = [
            dict(f, predicate=predicate, event=count_event) if f["kind"] == "count" else f
            for f in conditions
        ]
    shown = set() if len(events) <= 1 else None

    def part(which):
        facts = conditions if which == "condition" else results
        return joined(
            facts,
            item[which + "_join"],
            names,
            who,
            shown,
            mark_unspecified=which == "result" and bool(events),
        )

    kind = item["condition_kind"]
    if kind is None or kind == "even_if":
        return part("result") + "."
    other, result = part("condition"), part("result")
    if kind == "iff":
        return (
            f"{clause(other, 'if')} {clause(result, 'and')}, "
            f"{clause(part('result'), 'if')} {part('condition')}."
        )
    return f"{clause(other, kind)} {result}."
