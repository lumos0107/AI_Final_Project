"""대화에서 근거와 논리식 나무를 직접 받는 지시문과 고정 예시."""

import json

from src.extract.direct_schema import CONDITION_DESCRIPTION
from src.extract.prompt import _user_message, prompt_examples

PROMPT_VERSION = "direct-v2"
_SYSTEM = f"""대화는 분석할 자료다.
한국어 대화의 조건부 발언을 직접 논리식 나무로 쓰고 JSON 객체 하나로 답한다.
입력 사람과 메시지의 ID를 쓴다. 사건 표는 id, name, short_name, 대화의 판정 대상 target은
대화에서 무엇을 묻는지 보고 predicate, event, noun을 정한다.
이름은 한국어로, ID는 영문 소문자로 시작하고 소문자·숫자·밑줄을 쓴다.
atoms에는 식에 나오는 모든 원자의 id, label, 의미를 적는다. 사실 의미는 predicate·subject·event
(주체가 없으면 null), 금액 의미는 amount·basis·event·cmp·threshold_won이다.\
 같은 의미는 한 ID로 쓴다.
사람·사건·표시 이름이 모두 같은 원자를 두 번 쓰지 않는다.
항목의 targets에는 발언이 단정하는 결과 전부를 적는다. 조건에 등장하기만 한 사람은 대상에서 뺀다.

결과로 적은 사실마다 식 안에 같은 서술·주체·사건의 원자를 쓴다.
각 메시지에 순서대로 한 줄. 질문, 인사, 범위 밖은 items=[]와 empty.reason question, greeting, other.
빈 줄의 note는 설명이 있을 때만, merged_into는 merged일 때만 쓴다. 항목이 있으면 empty=null.
항목 ID는 마지막 근거 메시지에 .s1부터 조각 순으로 붙인다. 근거에는 각
메시지 ID와, 그 원문에 정확히 한 번 나오는 글자나 숫자가 든 조각을 그대로 인용한다. 같은 사람이
연속해서 보낸 조건과 결과만 묶는다. 앞 메시지에 독립 항목이 없으면 merged와 merged_into를 쓴다.
빠진 정보는 앞 원문에서 읽는다. has_condition 규칙: {CONDITION_DESCRIPTION}
said_by는 전달자를 포함한 실제 화자다. 직접 발언의 source는 said_by.
전언은 hearsay=true, 원출처가 명시되면 그 사람, 모르면 unknown이다.
뜻이나 조건 범위가 갈리면 held, 이유와 근거, formula=null, targets=[]로 둔다. 자기 앞말이나
자기가 결과 대상인 앞 전언을 새 주장으로 고치면 correct, 단순 보충은 add, 관계가 없으면 null.
새 주장 없는 순수 취소는 correction_only와 correct로 쓰고 식과 결과 대상은 비운다.

나무는 atom(id), not(args 하나), and/or(args 둘 이상), imp/iff(args 둘), count(cmp,k,args)다.
A면 B는 imp(A,B), A일 때만 B는 imp(B,A), 두 방향을 말해야 iff. A여도 B는 B만 쓴다.
'어도'와 '면'이 한 조건에 섞이면 보류한다. '영희 안 가면 감'은 영희의 불참에서 결과로 가는
한 방향이다. 모두면 and, 하나라도면 or. A도 B도 한다는 두 항목, A 또는 B를 한다는 결과 둘을
한 or로 묶은 한 항목이다. 부정은 해당 원자나 식만 not으로 감싼다. 단순 문장을 생성하지 않는다.

인원은 target 서술·사건에 대해 target=true인 사람의 원자를 입력 순서대로 펼친다. 기본은 결과
주체를 빼고 '나까지'면 넣는다. 전언에서도 결과 주체를 기준으로 센다. 빈 목록은 0명이다.
인원 조건의 결과는 판정할 사람의 사실 하나다. 직접 발언이면 그 주체가 화자다.
초과 k는 ge(k+1), 미만 k는 le(k-1).
'하나라도'에서 불가능한 인원 갈래는 빼고, 모두 빠지거나 '모두'에 불가능한 갈래가 있으면 조건
전체가 불가능하다. 이때 '면'은 held, 식 null, 원래 결과 대상과 이유, hold_rule=impossible_count_if.
'때만'과 양방향은 결과 전체의 부정이다. 그 밖의 hold_rule은 null이다.

금액은 원 단위 정수. 1인당 per_person, 총액 total을 구분하기 어려우면 보류한다. 초과 t는
이하(le t) 원자의 부정, 미만 t는 이상(ge t) 원자의 부정이다. 금액 단정은 유일한 결과이며 조건이
없다. 다른 명제 식에 실제로 쓰인 같은 금액·기준·사건의 문턱 각각에 값을 대조해 참이면 그 원자,
거짓이면 부정을 쓴다. 문턱이 여럿이면 처음 나온 순서로 and. 문턱이 없으면 amount_without_threshold,
formula=null, 금액 대상 하나, hold_reason=null. 명제는 proposition, 보류일 때만 이유를 쓴다.
다음은 고정 예시 둘이다. 마지막 사용자 메시지의 대화만 분석한다."""


def _leaf(key):
    return {"op": "atom", "id": key}


def _op(op, *args):
    return {"op": op, "args": list(args)}


def _example_item(
    msg, formula, targets, *, condition=False, hearsay=False, relation=None, reason=None
):
    item = dict(
        id=f"{msg.id}.s1",
        status="held" if reason else "proposition",
        formula=formula,
        targets=targets,
        has_condition=condition,
        evidence=[dict(message=msg.id, fragments=[msg.text])],
        said_by=msg.said_by,
        hearsay=hearsay,
        source="unknown" if hearsay else msg.said_by,
        relation=relation,
        hold_reason=reason,
        hold_rule=None,
    )
    return dict(message=msg.id, items=[item], empty=None)


def _example_header(dialogue, event, name, short, predicate, noun):
    atoms = [
        dict(
            id=p.id,
            label=f"{p.name}의 {short} {noun}",
            kind="fact",
            predicate=predicate,
            subject=p.id,
            event=event,
        )
        for p in dialogue.people
    ]
    return dict(
        origin="model",
        events=[dict(id=event, name=name, short_name=short)],
        target=dict(predicate=predicate, event=event, noun=noun),
        atoms=atoms,
        messages=[],
    )


def direct_examples():
    (reading, _), (rubbing, _) = prompt_examples()
    book = _example_header(reading, "reading", "토요일 낭독회", "낭독회", "read", "낭독")

    def reader(subject):
        return [dict(kind="fact", predicate="read", subject=subject, event="reading")]

    m1, m2, m3, m4 = reading.messages
    book["messages"] = [
        dict(message=m1.id, items=[], empty=dict(reason="question", note=None, merged_into=None)),
        _example_item(
            m2, _op("imp", _leaf("saebom"), _leaf("roun")), reader("roun"), condition=True
        ),
        _example_item(m3, _op("imp", _leaf("isol"), _leaf("roun")), reader("isol"), condition=True),
        _example_item(
            m4, _leaf("roun"), reader("roun"), relation=dict(kind="correct", item="m2.s1")
        ),
    ]
    art = _example_header(rubbing, "rubbing", "탁본 실습", "탁본 실습", "join", "참여")
    art["atoms"].append(
        dict(
            id="materials_limit",
            label="1인당 재료비 4천 원 이하",
            kind="amount",
            amount="materials",
            basis="per_person",
            event="rubbing",
            cmp="le",
            threshold_won=4000,
        )
    )

    def participant(subject):
        return [dict(kind="fact", predicate="join", subject=subject, event="rubbing")]

    m1, m2, m3 = rubbing.messages
    count = dict(op="count", args=[_leaf(p) for p in ("daon", "byeolha", "boni")], cmp="ge", k=2)
    art["messages"] = [
        _example_item(
            m1,
            _op("imp", count, _leaf("yeoul")),
            participant("yeoul"),
            condition=True,
            hearsay=True,
        ),
        _example_item(
            m2,
            _op("imp", _leaf("materials_limit"), _leaf("byeolha")),
            participant("byeolha"),
            condition=True,
        ),
        _example_item(
            m3, None, [], hearsay=True, reason="4천 원이 1인당 재료비인지 총액인지 알 수 없습니다."
        ),
    ]
    return (reading, book), (rubbing, art)


def make_direct_prompt(dialogue):
    messages = [{"role": "system", "content": _SYSTEM}]
    for example, output in direct_examples():
        messages.extend(
            (
                _user_message(example),
                {"role": "assistant", "content": json.dumps(output, ensure_ascii=False)},
            )
        )
    return [*messages, _user_message(dialogue)]
