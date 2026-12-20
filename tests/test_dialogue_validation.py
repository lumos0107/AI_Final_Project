import json
from copy import deepcopy
from pathlib import Path

import pytest

from src.dialogue.validation import validate_read

FORMS = json.loads((Path(__file__).parent / "data/dialogue_forms.json").read_text(encoding="utf-8"))
TYPES = (
    "if",
    "only_if",
    "iff",
    "both",
    "either",
    "negative_if",
    "negative_result",
    "both_negative",
    "claim",
    "reported",
    "even_if",
    "then",
    "reply",
    "count",
    "money_condition",
    "money_value",
    "shipping",
)


def previous_sentence(text):
    return dict(
        id="m1.s1",
        status="no_proposition",
        parent_id=None,
        spans=[dict(message="m1", start=0, end=len(text))],
    )


def inspect(item, discoveries=None, *, other=None, text=None, revisions=None):
    current = dict(
        id="m2", seq=2, speaker_id=item["speaker"], text=text or item["evidence"][0]["quote"]
    )
    context = dict(
        message=current,
        history=[dict(id="m1", seq=1, text="MT 갈 사람?", speaker_id="p1")],
        sentences=[previous_sentence("MT 갈 사람?")],
        known_predicates=["참석"],
    )
    groups = dict(
        people={f"p{i}": {"id": f"p{i}", "name": str(i), "role": "human"} for i in range(1, 9)},
        events={"e1": {"id": "e1", "name": "MT"}},
        external={"x1": {"id": "x1", "name": "교수"}},
        targets={},
    )
    new = {k: [] for k in groups}
    new.update(discoveries or {})
    root = {"new_entities": new, "items": [item, *(other or [])], "revisions": revisions or []}
    return validate_read(json.dumps(root), context, groups)


EXPECTED_SPEAKERS = (
    "p2",
    "p2",
    "p2",
    "p4",
    "p4",
    "p3",
    "p3",
    "p3",
    "p3",
    "p5",
    "p3",
    "p3",
    "p3",
    "p1",
    "p1",
    "p7",
    "p8",
)
EXPECTED_CONDITIONS = (
    "if",
    "only_if",
    "iff",
    "if",
    "if",
    "if",
    "if",
    "if",
    None,
    None,
    "even_if",
    None,
    None,
    "if",
    "if",
    None,
    "if",
)


@pytest.mark.parametrize("index", range(len(TYPES)), ids=TYPES)
def test_form(index):
    item = FORMS[index]
    assert item["speaker"] == EXPECTED_SPEAKERS[index]
    assert item["condition_kind"] == EXPECTED_CONDITIONS[index]
    result = inspect(item)
    assert result.errors == []
    (row,) = result.items
    for k in ("results", "conditions", "condition_kind", "hearsay"):
        assert row[k] == item[k]
    assert row["evidence"][0]["start"] == 0
    if item is FORMS[-1]:
        assert set(result.new_predicates) == {"입금 확인", "발송"}


@pytest.mark.parametrize(
    "change", ["id", "quote", "repeat", "future", "self_fill", "join", "extra", "sentence"]
)
def test_item_errors_leave_sibling(change):
    good = FORMS[0]
    bad = deepcopy(good)
    text = good["evidence"][0]["quote"]
    if change == "id":
        bad["results"][0]["subject"] = "p55"
    elif change == "quote":
        bad["evidence"][0]["quote"] = "없는 글"
    elif change == "repeat":
        bad["evidence"][0]["quote"] = "도"
        text += " 그래도"
    elif change == "future":
        bad["evidence"][0]["message"] = "m3"
    elif change == "self_fill":
        bad["fills"][0]["from"].update(message="m2", quote=text)
    elif change == "join":
        bad["conditions"] = []
    elif change == "extra":
        bad["extra"] = True
    else:
        bad["fills"][0]["from"]["sentence_id"] = "없는 문장"
    result = inspect(good, other=[bad], text=text)
    assert len(result.items) == len(result.holds) == 1
    assert result.errors[0]["path"].startswith("items[1]")


def test_unknown_money_basis_is_held():
    item = deepcopy(FORMS[-2])
    item["results"][0]["basis"] = "unknown"
    result = inspect(item)
    assert not result.errors and result.held and result.items[0]["kind"] == "held"


def test_invalid_declaration_holds_dependents():
    item = deepcopy(FORMS[0])
    item["results"][0]["subject"] = "@p1"
    bad = dict(
        ref="@p1",
        name="봄",
        aliases=[],
        role="human",
        evidence=[dict(message="m2", quote="다른 말")],
    )
    result = inspect(item, {"people": [bad]}, other=[FORMS[0]])
    assert [h["owner"] for h in result.holds] == ["new_entities.people[0]", "items[0]"]
    assert len(result.items) == 1 and not result.new_entities["people"]


def test_conditional_question_carries_condition():
    item = deepcopy(FORMS[0])
    item["evidence"][0]["quote"] = "그럼 갈게"
    item["fills"][0]["field"] = "content"
    msg = dict(id="m1", seq=1, text="수빈이 가면 갈래?", speaker_id="p1")
    item["fills"][0]["from"]["quote"] = msg["text"]
    ctx = dict(
        history=[msg],
        message=dict(id="m2", seq=2, text="그럼 갈게", speaker_id="p2"),
        sentences=[previous_sentence(msg["text"])],
        known_predicates=["참석"],
    )
    groups = dict(
        people={k: {} for k in ("p1", "p2", "p3")}, events={"e1": {}}, targets={}, external={}
    )
    root = dict(items=[item], new_entities={k: [] for k in groups}, revisions=[])
    checked = validate_read(json.dumps(root), ctx, groups)
    assert not checked.errors and checked.items[0]["condition_kind"] == "if"


@pytest.mark.parametrize("kind", ["merge", "release_hold", "retarget"])
def test_revision_keeps_both_citations(kind):
    item = deepcopy(FORMS[0])
    item.update(speaker="p1", source="p1", fills=[])
    old = {"message": "m1", "quote": "MT"}
    item["evidence"].insert(0, old)
    revision = dict(kind=kind, prior={**old, "sentence_id": None}, replacement=item)
    sibling = deepcopy(FORMS[8])
    sibling.update(speaker="p1", source="p1")
    result = inspect(sibling, text="수빈이 가면 나도 감. 나 갈게", revisions=[revision])
    if kind in ("merge", "release_hold"):
        assert result.errors and not result.revisions
        return
    assert not result.errors
    assert [q["message"] for q in result.revisions[0]["replacement"]["evidence"]] == ["m1", "m2"]


@pytest.mark.parametrize("kind", ["correct", "add"])
def test_prior_relation_resolves_from_quote(kind):
    item = deepcopy(FORMS[8])
    item["relation"] = dict(kind=kind, prior=dict(message="m1", quote="MT", sentence_id=None))
    if kind == "correct":
        item.update(kind="no_proposition", reason="cancellation", results=[], result_join=None)
        item["evidence"][0]["quote"] = "아까 말은 취소할게"
    result = inspect(item)
    assert not result.errors and result.items[0]["relation"]["prior"]["start"] == 0


def test_condition_fragment_remains_held():
    item = deepcopy(FORMS[0])
    item.update(kind="held", reason="결과 없는 조건", results=[], result_join=None)
    item["evidence"][0]["quote"] = "수빈이 가면"
    checked = inspect(item)
    assert not checked.errors and checked.held and checked.items[0]["conditions"]


def test_result_disjunction_stays_one_item():
    item = deepcopy(FORMS[8])
    item.update(
        results=[*item["results"], dict(item["results"][0], subject="p2")], result_join="any"
    )
    item["evidence"][0]["quote"] = "나나 지현이 중 하나는 감"
    result = inspect(item)
    assert not result.errors and len(result.items) == 1 and result.items[0]["result_join"] == "any"


@pytest.mark.parametrize("group", ["results", "conditions"])
def test_single_part_without_join_reads_as_all(group):
    item = deepcopy(FORMS[0])
    join = "result_join" if group == "results" else "condition_join"
    assert len(item[group]) == 1
    item[join] = None
    result = inspect(item)
    assert result.errors == []
    assert result.items[0][join] == "all"


def test_join_still_required_for_two_parts():
    item = deepcopy(FORMS[8])
    item["results"].append(dict(item["results"][0], subject="p4"))
    item["result_join"] = None
    result = inspect(item)
    assert result.errors[0]["path"] == "items[0].result_join"


def test_direct_source_written_as_speaker_word():
    item = deepcopy(FORMS[8])
    item["source"] = "speaker"
    result = inspect(item)
    assert result.errors == []
    assert result.items[0]["source"] == item["speaker"]


@pytest.mark.parametrize(
    ("word", "code"),
    [("질문", "question"), ("인사", "greeting"), ("취소", "cancellation"), ("기타", "other")],
)
def test_no_proposition_reason_in_korean(word, code):
    item = deepcopy(FORMS[8])
    item.update(kind="no_proposition", reason=word, results=[], result_join=None)
    if code == "cancellation":
        item["relation"] = dict(
            kind="correct", prior=dict(message="m1", quote="MT 갈 사람?", sentence_id="m1.s1")
        )
    result = inspect(item)
    assert result.errors == []
    assert result.items[0]["reason"] == code
