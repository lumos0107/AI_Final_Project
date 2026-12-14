import json
from contextlib import closing

import pytest
from test_sentence_structure import anchor, conditional, empty_read, entry, put

from src.dialogue.db import create_dialogue
from src.dialogue.relations import withdraws
from src.reason.active import read_premises


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as connection:
        yield connection


@pytest.mark.parametrize("text", ["나 안 감", "나 안가", "나 안감", "안갈래"])
@pytest.mark.parametrize(("kind", "withdrawn"), [("correct", True), ("add", False)])
def test_negative_attendance_restatement(db, text, kind, withdrawn):
    old = "나 감"
    put(db, "화자", old, empty_read([entry(1, old, predicate="참석")]))
    current = entry(2, text, predicate="참석")
    current["results"][0]["negation"] = "안"
    current["relation"] = dict(kind=kind, prior=anchor(1, old))
    put(db, "화자", text, empty_read([current]))
    active, dropped = read_premises(db)
    assert [p.id for p in active] == (["m2.s1"] if withdrawn else ["m1.s1", "m2.s1"])
    assert [(p.id, p.reason, p.by) for p in dropped] == (
        [("m1.s1", "corrected", "m2.s1")] if withdrawn else []
    )


@pytest.mark.parametrize("kind", ["correct", "add"])
@pytest.mark.parametrize(
    "text",
    [
        "아 근데 수빈이 가면 갈게",
        "근데 수빈이 가면 갈게",
        "아 그런데 수빈이 가면 갈게",
        "아근데 수빈이 가면 갈게",
    ],
)
def test_complete_conditional_restatement(db, text, kind):
    old = "나 감"
    put(db, "화자", old, empty_read([entry(1, old, predicate="참석")]))
    current = conditional(2, text)
    current["conditions"][0].update(subject="@p1", predicate="참석")
    current["relation"] = dict(kind=kind, prior=anchor(1, old))
    read = empty_read([current])
    read["new_entities"]["people"] = [
        dict(
            ref="@p1",
            name="수빈",
            role="human",
            aliases=[],
            evidence=[dict(message="m2", quote="수빈이")],
        )
    ]
    put(db, "화자", text, read)
    assert [tuple(r) for r in db.execute("SELECT * FROM corrections")] == (
        [("m2.s1", "m1.s1")] if kind == "correct" else []
    )
    assert not db.execute("SELECT 1 FROM merge_sources").fetchone()


@pytest.mark.parametrize(
    ("text", "negation", "withdrawn"),
    [
        ("아까 신청 취소", None, True),
        ("철회할게요", None, True),
        ("정정합니다", None, True),
        ("아니, 다시 말할게", None, True),
        ("아뇨", None, True),
        ("이번 신청은 거둘게요", None, True),
        ("거두겠습니다", None, True),
        ("나 못 감", "못", True),
        ("나 못 감?", "못", False),
        ("취소할게요?", None, False),
        ("취소하지 않을게", None, False),
        ("철회하지 마", None, False),
        ("정정 안 해", None, False),
        ("안 취소", None, False),
        ("취소 없이 계속", None, False),
        ("「취소」라고 들었어", None, False),
        ("“철회할게요”라고 했대", None, False),
        ("‘취소’ 다음 단어", None, False),
        ("그대로 진행할게", None, False),
        ("나는 감", "못", False),
        ("나는 감", "안", False),
        ("미안, 나는 감", "안", False),
        ("그냥 안 가", "안", True),
        ("나 안 감?", "안", False),
        ("「안」이라고 들었어", "안", False),
    ],
)
def test_withdrawal_evidence(text, negation, withdrawn):
    first = entry(1, "나 감", predicate="참석")
    prior = dict(read_item=json.dumps(first), speaker_id="p1", hearsay=False)
    current = entry(2, text, predicate="참석")
    current["results"][0]["negation"] = negation
    assert withdraws(current, prior) == withdrawn
