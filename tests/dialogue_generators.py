"""한 발언의 화자와 조건에서 원문과 가짜 읽기를 함께 만든다."""

from typing import NamedTuple

from hypothesis import strategies as st
from test_sentence_structure import anchor, empty_read, entry

NAMES = ("별", "달", "솔", "빛", "산", "숲")
EVENT = "토요일 모임"


class Turn(NamedTuple):
    speaker: int
    kind: str
    # 조건·전언은 상대 번호, 인원은 하한, 취소는 앞 메시지 번호다.
    argument: int | None = None


@st.composite
def dialogues(draw):
    size = draw(st.integers(2, len(NAMES)))
    length = draw(st.integers(size, 12))
    turns = []
    last = {}
    for seq in range(2, length + 1):
        # 첫 질문에 이름을 올린 사람이 모두 한 번 이상 말한다.
        speaker = seq if seq <= size else draw(st.integers(1, size))
        kinds = ["yes", "no", "if", "if_not", "count", "report"]
        if speaker in last:
            kinds.append("cancel")
        kind = draw(st.sampled_from(kinds))
        arg = None
        if kind in ("if", "if_not", "report"):
            arg = draw(st.sampled_from([i for i in range(1, size + 1) if i != speaker]))
        elif kind == "count":
            arg = draw(st.integers(1, size - 1))
        elif kind == "cancel":
            arg = last.pop(speaker)
        if kind not in ("cancel", "report"):
            last[speaker] = seq
        turns.append(Turn(speaker, kind, arg))
    return size, turns, draw(st.integers(1, length - 1))


def opening(size):
    names = NAMES[:size]
    text = f"{', '.join(names)} 중 {EVENT}에 갈 사람?"
    question = entry(1, text)
    question.update(kind="no_proposition", reason="question", results=[], result_join=None)
    reply = empty_read([question])
    entities = reply["new_entities"]
    entities["events"].append(
        dict(ref="@e1", name=EVENT, evidence=[dict(message="m1", quote=EVENT)])
    )
    for number, name in enumerate(names, 1):
        subject = "p1" if number == 1 else f"@p{number - 1}"
        evidence = [dict(message="m1", quote=name)]
        if number > 1:
            entities["people"].append(
                dict(ref=subject, name=name, role="human", aliases=[], evidence=evidence)
            )
        entities["targets"].append(
            dict(
                ref=f"@t{number}", subject=subject, predicate="참석", event="@e1", evidence=evidence
            )
        )
    return dict(speaker=names[0], text=text), reply


def utterance(turn, messages):
    speaker, kind, arg = turn
    who = f"p{speaker}"
    conditions = []
    if kind == "yes":
        text = "나 갈게"
    elif kind == "no":
        text = "나 안 가"
    elif kind in ("if", "if_not"):
        negation = "안" if kind == "if_not" else None
        phrase = "안 가면 나는 갈게" if negation else "가면 나도 갈게"
        text = f"{NAMES[arg - 1]}이 {phrase}"
        conditions = [
            dict(kind="fact", subject=f"p{arg}", predicate="참석", event="e1", negation=negation)
        ]
    elif kind == "count":
        text = f"{arg}명 이상 가면 나도 갈게"
        conditions = [dict(kind="count", k=arg, cmp="ge", include_speaker=False)]
    elif kind == "report":
        text = f"{NAMES[arg - 1]}이 간대"
    elif kind == "cancel":
        text = f"‘{messages[arg - 1]['text']}’라고 한 말 취소할게"
    else:
        raise ValueError(kind)

    item = entry(len(messages) + 1, text, speaker=who, predicate="참석")
    if kind == "cancel":
        prior = anchor(arg, messages[arg - 1]["text"])
        item.update(
            kind="no_proposition",
            reason="cancellation",
            results=[],
            result_join=None,
            relation=dict(kind="correct", prior=prior),
        )
    else:
        fact = item["results"][0]
        fact["event"] = "e1"
        item["fills"] = [{"field": "event", "from": anchor(1, EVENT)}]
        if kind == "no":
            fact["negation"] = "안"
        elif kind == "report":
            fact["subject"] = f"p{arg}"
            item.update(hearsay=True, source="unknown")
        elif conditions:
            item.update(conditions=conditions, condition_kind="if", condition_join="all")
    return dict(speaker=NAMES[speaker - 1], text=text), empty_read([item])


def make_dialogue(size, turns):
    first, reply = opening(size)
    messages, replies = [first], [reply]
    for turn in turns:
        message, reply = utterance(turn, messages)
        messages.append(message)
        replies.append(reply)
    return messages, replies
