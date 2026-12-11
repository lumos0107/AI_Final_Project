import json
from copy import deepcopy
from pathlib import Path

import pytest

from src.dialogue.sentences import simple_sentence

FORMS = json.loads((Path(__file__).parent / "data/dialogue_forms.json").read_text(encoding="utf-8"))
NAMES = dict(
    p1="민수",
    p2="지현",
    p3="수빈",
    p4="준호",
    p5="조교",
    p6="서연",
    p7="총무",
    p8="판매자",
    x1="교수",
    e1="MT",
)


@pytest.mark.parametrize(
    ("item", "text"),
    list(
        zip(
            FORMS,
            [
                "수빈이 MT에 참석하면 지현이 MT에 참석한다.",
                "수빈이 MT에 참석할 때만 지현이 MT에 참석한다.",
                "수빈이 MT에 참석하면 지현이 MT에 참석하고, "
                "지현이 MT에 참석하면 수빈이 MT에 참석한다.",
                "지현과 수빈이 둘 다 MT에 참석하면 준호가 MT에 참석한다.",
                "지현과 수빈 중 한 사람이라도 MT에 참석하면 준호가 MT에 참석한다.",
                "교수가 MT에 참석 안 하면 수빈이 MT에 참석한다.",
                "교수가 MT에 참석하면 수빈이 MT에 참석 안 한다.",
                "서연이 MT에 참석 안 하면 수빈이 MT에 참석 안 한다.",
                "수빈이 MT에 참석한다.",
                "교수가 MT에 참석 못 한다.",
                "수빈이 MT에 참석한다.",
                "수빈이 MT에 참석한다.",
                "수빈이 MT에 참석한다.",
                "민수를 제외하고 3명 이상이 참석하면 민수가 MT에 참석한다.",
                "MT 회비가 1인당 20,000원 이하이면 민수가 MT에 참석한다.",
                "MT 회비는 1인당 15,000원이다.",
                "입금이 확인되면 판매자가 발송한다.",
            ],
            strict=True,
        )
    ),
)
def test_simple_form(item, text):
    assert simple_sentence(item, NAMES) == text


def test_unknown_predicate_and_other_negation():
    item = deepcopy(FORMS[8])
    item["results"][0].update(predicate="새 서술", negation="기타", event=None)
    assert (
        simple_sentence(item, NAMES)
        == "「수빈에 대해 서술 「새 서술」의 내용이 성립한다」라는 말이 사실이 아니다."
    )
