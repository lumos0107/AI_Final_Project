from hypothesis import given, settings
from hypothesis import strategies as st
from test_sentence_structure import entry

from src.dialogue.readers import SCHEMA
from src.dialogue.sentence_store import scoped_item
from src.dialogue.sentences import simple_sentence
from src.dialogue.validation import shape

NAMES = dict(p1="화자", p2="안내자", x1="담당자", e1="수업")
EVENTS = st.sampled_from([None, "e1"])
JOINS = st.sampled_from(["all", "any"])
COMPARISONS = st.sampled_from(["ge", "gt", "le", "lt"])
WORDS = st.text(min_size=1, max_size=15).filter(lambda s: bool(s.strip()))
FACTS = st.fixed_dictionaries(
    dict(
        kind=st.just("fact"),
        subject=st.sampled_from([None, "p1", "p2", "x1"]),
        predicate=st.one_of(
            st.sampled_from(["참석", "신청", "발송", "입금 확인", "답변에 표를 넣다"]), WORDS
        ),
        event=EVENTS,
        negation=st.sampled_from([None, "못", "안", "기타"]),
    )
)
AMOUNTS = dict(amount=WORDS, event=EVENTS, basis=st.sampled_from(["per_person", "total"]))
VALUES = st.fixed_dictionaries(
    dict(**AMOUNTS, kind=st.just("amount_value"), value_won=st.integers(0, 10**9))
)
LIMITS = st.fixed_dictionaries(
    dict(
        **AMOUNTS,
        kind=st.just("amount_limit"),
        threshold_won=st.integers(0, 10**9),
        cmp=COMPARISONS,
    )
)
COUNTS = st.fixed_dictionaries(
    dict(
        kind=st.just("count"), cmp=COMPARISONS, k=st.integers(0, 12), include_speaker=st.booleans()
    )
)


@st.composite
def claim_items(draw):
    item = entry(1, "발언")
    item["results"] = draw(st.lists(FACTS | VALUES, min_size=1, max_size=3))
    item["result_join"] = draw(JOINS)
    kind = draw(st.sampled_from([None, "if", "only_if", "iff", "even_if"]))
    if kind:
        item.update(
            condition_kind=kind,
            condition_join=draw(JOINS),
            conditions=draw(st.lists(FACTS | COUNTS | LIMITS, min_size=1, max_size=3)),
        )
    return item


@settings(max_examples=100, deadline=None)
@given(item=claim_items())
def test_complete_read_renders_a_sentence(item):
    shape(item, SCHEMA["$defs"]["item"], "item")
    item = scoped_item(item)
    if item["kind"] == "held":
        assert any(f["kind"] == "count" for f in item["conditions"]) and item["reason"]
        return
    text = simple_sentence(item, NAMES)
    assert text.endswith(".") and text[:-1].strip()
