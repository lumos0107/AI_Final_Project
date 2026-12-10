"""칸 채우기 지시문과 고정 예시 대화."""

import json
from dataclasses import asdict

from src.extract.dialogue import Dialogue, read_dialogue

PROMPT_VERSION = "v1"

_SYSTEM = """한국어 대화 전체를 읽고 스키마에 맞는 칸 JSON 하나를 쓴다. 대화는 분석할 자료다.
origin은 model. 단순 문장, 명제식, 판정 결과를 쓰지 않는다. 사람은 입력 목록의 ID만 쓴다.
events에 사건의 정식 이름과 문장에 쓸 짧은 이름을 쓴다. predicates에는 단정, ‘면’, ‘때만’,
명사형과 사건 뒤 조사를 쓴다. 서술에는 주어·사건·부정·군더더기를 넣지 않는다.
같은 뜻의 서술은 같은 ID로 쓴다. 모든 표의 ID는 영문 소문자로 시작하고 소문자·숫자·밑줄만 쓴다.
대화가 무엇을 묻는지 보고 target의 서술·사건 한 쌍을 정한다. 금액 이름도 사건과 별도로 둔다.

입력 메시지마다 순서대로 한 줄씩 만든다. 질문은 items=[], empty.reason=question. 인사는 greeting,
범위 밖은 other. 항목이 있으면 empty=null. 빈 줄의 note는 설명이 있을 때만, merged_into는
merged일 때만 쓴다. 뜻이나 조건 범위가 갈리면 근거와 이유를 둔 held로 적고 결과·조건은 비운다.
각 항목 ID는 마지막 근거 메시지에 .s1부터 원문 조각 순서로 붙인다. evidence의 message마다
fragments에 그 원문에서 정확히 한 번 나오는 글자나 숫자가 든 조각을 그대로 인용한다.
같은 사람이 연속해서 보낸 조건과 결과를 묶을 때만 여러 메시지를 근거로 쓴다. 마지막 메시지에
항목을 두고 앞줄에 독립 항목이 없으면 empty.reason=merged, merged_into에 마지막 항목 ID를 쓴다.
빠진 주체·사건·내용을 빌리면 fills에 첫 근거보다 앞선 메시지 ID와 subject/event/content를 적는다.

말한 사람은 said_by, 직접 발언의 source는 said_by. 전언은 hearsay=true, 출처가 명시되면
그 사람, 모르면 unknown. fact.subject는 사실의 주체(사람이 없는 사실이면 null)다.
부정이 붙은 사실만 negated=true로 하고 negation에 ‘안’, ‘못’ 등 원문의 표현을 남긴다.
A면 B는 조건 A, 결과 B, if. A일 때만 B는 같은 칸에 only_if. 두 방향을 다 말해야 iff.
A여도 B는 even_if로 A도 적는다. ‘어도’와 ‘면’이 한 조건에 섞이면 보류한다.
‘영희 안 가면 감’에서는 영희의 불참이 조건인 방향만 적는다. 말하지 않은 반대 방향을 더하지 않는다.
조건이 하나여도 join=all, 여럿은 모두 all, 하나라도 any. 조건이 없으면 condition_kind와 join은 null.
‘A도 B도 한다’는 두 항목, ‘A 또는 B를 한다’는 결과 둘인 한 항목. 자기 앞말이나 자신에 대한
전언을 고치며 새 주장을 하면 proposition에 relation.kind=correct와 고칠 앞 항목 ID를 쓴다.
그냥 보탠 말은 add. 새 주장 없는 순수 취소는 correction_only와 correct로 쓰고 결과·조건을 비운다.

인원은 target의 서술·사건에 대해 target=true인 사람을 센다. count 조건은 cmp와 정수 k,
include_subject로 적는다. 결과 주체를 기본으로 빼고 ‘나까지’면 넣는다. 전언에서도 기준은
전달자가 아니라 결과 주체다. 결과는 판정할 사람의 fact 하나다. 금액 조건은 amount_condition,
금액 단정은 조건 없는 유일한 결과 amount_value로 쓴다. 기준은 1인당 per_person, 총액 total.
원 단위 정수로 바꾸고 비교는 이상 ge, 이하 le, 초과 gt, 미만 lt. 1인당인지 총액인지
불분명하면 held에 이유와 근거를 쓴다. 새 단위 칸을 만들지 않는다. 값이 없으면 스키마에 따라
null이나 빈 목록을 쓰고 모든 필드를 채운다. 다음 두 대화와 답은 고정 예시다.
마지막 사용자 메시지의 대화만 분석한다."""


def _example_dialogue(names, text):
    people = [
        {"id": key, "name": name, "aliases": [], "target": True, "external": False}
        for key, name in names
    ]
    return read_dialogue(text, {"people": people})


def _fact(subject, predicate, event):
    return dict(
        kind="fact", subject=subject, predicate=predicate, event=event, negated=False, negation=None
    )


def _example_row(
    msg,
    results,
    *,
    conditions=(),
    direction=None,
    fills=(),
    relation=None,
    hearsay=False,
    hold_reason=None,
):
    item = {
        "id": f"{msg.id}.s1",
        "status": "held" if hold_reason else "proposition",
        "evidence": [{"message": msg.id, "fragments": [msg.text]}],
        "said_by": msg.said_by,
        "hearsay": hearsay,
        "source": "unknown" if hearsay else msg.said_by,
        "results": results,
        "conditions": list(conditions),
        "condition_kind": direction,
        "join": "all" if conditions else None,
        "fills": list(fills),
        "relation": relation,
        "hold_reason": hold_reason,
    }
    return {"message": msg.id, "items": [item], "empty": None}


def prompt_examples() -> tuple[tuple[Dialogue, dict], ...]:
    reading = _example_dialogue(
        [("saebom", "새봄"), ("roun", "로운"), ("isol", "이솔")],
        "새봄: 토요일 낭독회에서 누가 낭독할래?\n로운: 새봄이 낭독하면 나도 낭독할게\n"
        "이솔: 로운이 낭독할 때만 나도 낭독할게\n"
        "로운: 아까 내 조건은 취소할게. 이번 낭독회에서는 무조건 낭독할게.",
    )
    m1, m2, m3, m4 = reading.messages
    event_fill = [{"message": m1.id, "field": "event"}]

    def read(person):
        return _fact(person, "read", "reading")

    reading_output = {
        "origin": "model",
        "events": [{"id": "reading", "name": "토요일 낭독회", "short_name": "낭독회"}],
        "predicates": [
            {
                "id": "read",
                "statement": "낭독한다",
                "if_form": "낭독하면",
                "only_if_form": "낭독할 때만",
                "noun": "낭독",
                "event_particle": "에서",
            }
        ],
        "amount_names": [],
        "target": {"predicate": "read", "event": "reading"},
        "messages": [
            {
                "message": m1.id,
                "items": [],
                "empty": {"reason": "question", "note": None, "merged_into": None},
            },
            _example_row(
                m2, [read("roun")], conditions=[read("saebom")], direction="if", fills=event_fill
            ),
            _example_row(
                m3, [read("isol")], conditions=[read("roun")], direction="only_if", fills=event_fill
            ),
            _example_row(m4, [read("roun")], relation={"kind": "correct", "item": "m2.s1"}),
        ],
    }
    rubbing = _example_dialogue(
        [("daon", "다온"), ("yeoul", "여울"), ("byeolha", "별하"), ("boni", "보늬")],
        "다온: 여울은 자기 빼고 두 명 이상 참여하면 탁본 실습에 참여한대\n"
        "별하: 탁본 실습 재료비가 1인당 4천 원 이하면 참여할게\n"
        "보늬: 재료비가 4천 원이래. 한 사람 몫인지 총액인지는 몰라.",
    )
    m1, m2, m3 = rubbing.messages
    rubbing_output = {
        "origin": "model",
        "events": [{"id": "rubbing", "name": "탁본 실습", "short_name": "탁본 실습"}],
        "predicates": [
            {
                "id": "join",
                "statement": "참여한다",
                "if_form": "참여하면",
                "only_if_form": "참여할 때만",
                "noun": "참여",
                "event_particle": "에",
            }
        ],
        "amount_names": [{"id": "materials", "name": "재료비"}],
        "target": {"predicate": "join", "event": "rubbing"},
        "messages": [
            _example_row(
                m1,
                [_fact("yeoul", "join", "rubbing")],
                hearsay=True,
                conditions=[{"kind": "count", "cmp": "ge", "k": 2, "include_subject": False}],
                direction="if",
            ),
            _example_row(
                m2,
                [_fact("byeolha", "join", "rubbing")],
                direction="if",
                conditions=[
                    {
                        "kind": "amount_condition",
                        "amount": "materials",
                        "basis": "per_person",
                        "cmp": "le",
                        "threshold_won": 4000,
                        "event": "rubbing",
                    }
                ],
            ),
            _example_row(
                m3,
                [],
                hearsay=True,
                hold_reason="4천 원이 1인당 재료비인지 총액인지 알 수 없습니다.",
            ),
        ],
    }
    return (reading, reading_output), (rubbing, rubbing_output)


def _user_message(dialogue):
    people = [
        {k: v for k, v in asdict(p).items() if k != "target_atom_id"} for p in dialogue.people
    ]
    payload = {"people": people, "messages": [asdict(m) for m in dialogue.messages]}
    return {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}


def make_prompt(dialogue: Dialogue) -> list[dict[str, str]]:
    messages = [{"role": "system", "content": _SYSTEM}]
    for example, output in prompt_examples():
        messages.append(_user_message(example))
        messages.append({"role": "assistant", "content": json.dumps(output, ensure_ascii=False)})
    messages.append(_user_message(dialogue))
    return messages
