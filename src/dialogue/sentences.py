"""검사한 발언을 고정된 한국어 문장 틀로 읽는다."""


def particle(name, consonant, vowel):
    last = ord(name[-1]) - ord("가")
    return name + (consonant if 0 <= last <= 11171 and last % 28 else vowel)


# 평서형, 조건형. 명사형 서술은 부정어를 명사와 '하다' 사이에 둔다.
def phrase(fact, names, speaker):
    kind = fact["kind"]
    event = names.get(fact.get("event"), "")
    if kind == "count":
        scope = "포함하고" if fact["include_speaker"] else "제외하고"
        cmp = {"ge": "이상", "le": "이하", "gt": "초과", "lt": "미만"}[fact["cmp"]]
        counted = f"{fact['k']}명 {particle(cmp, '이', '가')}"
        return f"{particle(speaker, '을', '를')} {scope} {counted} 참석한다"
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
    if predicate in ("참석", "신청", "발송", "회비 납부"):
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


def joined(facts, join, names, speaker, shown):
    def render(fact):
        event = fact.get("event")
        if event in shown:
            fact = dict(fact, event=None)
        elif event is not None:
            shown.add(event)
        return phrase(fact, names, speaker)

    if len(facts) == 1:
        return render(facts[0])
    first = facts[0]
    if first["kind"] == "fact" and all(
        fact.get("subject") and dict(fact, subject=None) == dict(first, subject=None)
        for fact in facts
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


def simple_sentence(item, names):
    who = names[item["speaker"]]
    shown = set()

    def part(which):
        key = "conditions" if which == "condition" else "results"
        return joined(item[key], item[which + "_join"], names, who, shown)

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
