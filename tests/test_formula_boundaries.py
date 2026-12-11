from copy import deepcopy

import pytest
from test_propositions import FORMS, NAMES, limit_item, value_item
from test_sentence_structure import empty_read, entry, put

from src.dialogue.results import message_result
from src.dialogue.sentences import simple_sentence


@pytest.mark.parametrize("other_subject", ["p1", None])
def test_split_uses_one_count_scope(db, other_subject):
    item = entry(1, "세 명 이상 신청하면 나는 신청하고 발송한다")
    item.update(
        condition_kind="if",
        condition_join="all",
        conditions=[dict(kind="count", cmp="ge", k=3, include_speaker=False)],
    )
    item["results"].append(dict(item["results"][0], subject=other_subject, predicate="발송"))
    read = empty_read([item])
    if other_subject:
        read["new_entities"]["targets"] = [
            dict(ref="@t1", subject="p1", predicate="신청", event=None, evidence=item["evidence"])
        ]
    put(db, "유진", item["evidence"][0]["quote"], read)
    rows = message_result(db, "m1")["sentences"]
    if other_subject is None:
        first, second = [row for row in rows if row["formula"]]
        for row in (first, second):
            assert row["formula"]["args"][0]["rule"]["predicate"] == "신청"
            assert "3명 이상이 신청하면" in row["simple_text"]
    else:
        assert [(r["status"], r["formula"]) for r in rows] == [("held", None)]


def test_two_events_remain_visible_in_result():
    item = deepcopy(FORMS[3])
    item["conditions"][1]["event"] = "e2"
    names = dict(NAMES, e2="강연")
    for event, name in (("e1", "MT"), ("e2", "강연")):
        item["results"][0]["event"] = event
        assert simple_sentence(item, names).endswith(f"{name}에 참석한다.")


def test_each_fact_keeps_its_event_when_another_event_appears():
    item = deepcopy(FORMS[3])
    item["results"][0]["event"] = "e2"
    text = simple_sentence(item, dict(NAMES, e2="강연"))
    assert text.count("MT에") == 2 and text.count("강연에") == 1


@pytest.mark.parametrize("model_hold", [True, False])
def test_waiting_amount_replaced_only_by_a_formula(db, model_hold):
    value = value_item(1, "금액")
    if model_hold:
        value.update(kind="held", reason="비교할 금액 기준이 없습니다")
    else:
        value.update(
            condition_kind="if",
            condition_join="all",
            conditions=[dict(kind="count", cmp="ge", k=2, include_speaker=True)],
        )
    for i, item in enumerate([value, limit_item(2, "기준"), entry(3, "다음")], 1):
        put(db, "유진", item["evidence"][0]["quote"], empty_read([item]))
        assert (
            db.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "held"
        ), i
        assert not db.execute("SELECT id FROM sentences WHERE replaced_id='m1.s1'").fetchall()
