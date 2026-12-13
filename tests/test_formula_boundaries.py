import json
from copy import deepcopy

import pytest
from test_propositions import FORMS, NAMES, limit_item, value_item
from test_sentence_structure import anchor, change, empty_read, entry, put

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


@pytest.mark.parametrize("kind", ["if", "only_if", "iff"])
def test_result_event_and_unspecified_event_read_differently(kind):
    item = deepcopy(FORMS[0])
    item["condition_kind"] = kind
    at_event = simple_sentence(item, NAMES)
    item["results"][0]["event"] = None
    unspecified = simple_sentence(item, NAMES)
    assert at_event != unspecified
    assert "MT" in at_event and "사건 미지정" in unspecified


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


@pytest.mark.parametrize("offered_price", [15000, 25000])
def test_waiting_amount_uses_only_its_recorded_read(db, offered_price):
    old, text = "회비 1인당 만오천 원", "2만 원 이하면 신청"
    value = value_item(1, old)
    put(db, "화자", old, empty_read([value]))
    raw, waiting = db.execute("SELECT read_item,waiting_for_limit FROM sentences").fetchone()
    assert waiting == 1
    proposal = change("release_hold", old, text, value)
    proposal["replacement"]["results"][0]["value_won"] = offered_price
    read = put(db, "화자", text, empty_read([limit_item(2, text)], [proposal]))
    assert read["processing_notes"]
    new = db.execute("SELECT read_item,formula FROM sentences WHERE replaced_id='m1.s1'").fetchone()
    assert new["read_item"] == raw and json.loads(new["formula"])["op"] == "atom"


def test_disjunctive_amount_waits_for_both_limits(db):
    value = value_item(1, "회비 또는 재료비")
    value.update(
        result_join="any", results=[value["results"][0], dict(value["results"][0], amount="재료비")]
    )
    put(db, "화자", "회비 또는 재료비", empty_read([value]))
    assert db.execute("SELECT waiting_for_limit,status FROM sentences").fetchone()[:] == (1, "held")
    put(db, "화자", "회비 기준", empty_read([limit_item(2, "회비 기준")]))
    assert not db.execute("SELECT 1 FROM sentences WHERE replaced_id='m1.s1'").fetchone()
    put(db, "화자", "재료비 기준", empty_read([limit_item(3, "재료비 기준", amount="재료비")]))
    (raw,) = db.execute("SELECT formula FROM sentences WHERE replaced_id='m1.s1'").fetchone()
    formula = json.loads(raw)
    assert formula["op"] == "or" and len({a["id"] for a in formula["args"]}) == 2


def counted(seq, quote, predicate, event=None):
    item = entry(seq, quote, predicate=predicate)
    item["results"][0]["event"] = event
    item.update(
        condition_kind="if",
        condition_join="all",
        conditions=[dict(kind="count", cmp="ge", k=3, include_speaker=False)],
    )
    return item


@pytest.mark.parametrize(
    ("text", "cmp", "bound"),
    [
        ("세 명 이상 가면 나도 갈게", "ge", 3),
        ("세 명 이상 참석하면 나도 갈게", "ge", 3),
        ("세 명 이상 오면 나도 갈게", "ge", 3),
        ("세 명 넘게 오면 나도 갈게", "ge", 3),
        ("세 명 넘게 오면 나도 갈게", "gt", 4),
    ],
)
def test_count_uses_unique_attendance_target(db, text, cmp, bound):
    first = entry(1, "모임에 보라도 참석해", predicate="참석")
    evidence = first["evidence"]
    read = empty_read([first])
    read["new_entities"]["events"] = [dict(ref="@e1", name="모임", evidence=evidence)]
    read["new_entities"]["people"] = [
        dict(ref="@p1", name="보라", aliases=[], role="human", evidence=evidence)
    ]
    read["new_entities"]["targets"] = [
        dict(ref=f"@t{i}", subject=person, predicate="참석", event="@e1", evidence=evidence)
        for i, person in enumerate(("p1", "@p1"), 1)
    ]
    put(db, "화자", evidence[0]["quote"], read)
    item = counted(2, text, "참석", "e1")
    item["conditions"][0]["cmp"] = cmp
    put(db, "화자", text, empty_read([item]))
    (sentence,) = message_result(db, "m2")["sentences"]
    assert sentence["status"] == "proposition"
    assert sentence["formula"]["op"] == "imp"
    condition, result = sentence["formula"]["args"]
    rule = {"from": "targets", "predicate": "참석", "event": "e1", "exclude_subject": "p1"}
    assert condition == dict(op="count", cmp="ge", k=bound, rule=rule)
    assert result == dict(op="atom", id="dlg_p1_attend_e1")


@pytest.mark.parametrize("include", [False, True])
def test_count_uses_the_registered_condition_action(db, include):
    text = "세 명 이상 신청하면 내가 발송한다"
    item = counted(1, text, "발송")
    item["conditions"][0]["include_speaker"] = include
    read = empty_read([item])
    read["new_entities"]["targets"] = [
        dict(ref="@t1", subject="p1", predicate="신청", event=None, evidence=item["evidence"])
    ]
    put(db, "화자", text, read)
    (sentence,) = message_result(db, "m1")["sentences"]
    condition, result = sentence["formula"]["args"]
    assert condition["rule"] == dict(
        predicate="신청",
        event=None,
        exclude_subject=None if include else "p1",
        **{"from": "targets"},
    )
    assert result["id"] == "dlg_p1_ship_none"
    assert "신청하면" in sentence["simple_text"] and sentence["simple_text"].endswith("발송한다.")


@pytest.mark.parametrize(
    ("text", "predicates", "result"),
    [
        ("세 명 이상이면 발송할게", ("신청", "참석"), "발송"),
        ("세 명 이상 신청하면 내가 발송한다", ("발송",), "발송"),
        ("세 명 이상 신청하면 내가 발송한다", (), "발송"),
        ("세 명 이상 오면 나도 갈게", ("참석", "신청"), "참석"),
    ],
)
def test_count_holds_when_the_target_scope_is_ambiguous(db, text, predicates, result):
    item = counted(1, text, result)
    read = empty_read([item])
    read["new_entities"]["targets"] = [
        dict(ref=f"@t{i}", subject="p1", predicate=p, event=None, evidence=item["evidence"])
        for i, p in enumerate(predicates, 1)
    ]
    put(db, "화자", text, read)
    (sentence,) = message_result(db, "m1")["sentences"]
    assert sentence["status"] == "held" and sentence["formula"] is None


@pytest.mark.parametrize("field", ["event", "content"])
def test_retarget_recalculates_borrowed_count_scope(db, field):
    first = entry(1, "금요일 신청")
    first["results"][0]["event"] = "@e1"
    read = empty_read([first])
    read["new_entities"]["events"] = [dict(ref="@e1", name="금요일", evidence=first["evidence"])]
    read["new_entities"]["targets"] = [
        dict(ref="@t1", subject="p1", predicate="신청", event="@e1", evidence=first["evidence"])
    ]
    put(db, "화자", "금요일 신청", read)
    text = "거기 세 명 신청하면 나도 신청"
    old = counted(2, text, "신청", "e1")
    old["fills"] = [{"field": field, "from": anchor(1, "금요일 신청")}]
    put(db, "화자", text, empty_read([old]))
    new = deepcopy(old)
    new["fills"] = []
    if field == "event":
        new["results"][0]["event"] = "@e1"
    else:
        new["results"][0]["predicate"] = "참석"
    clarification = "토요일이야" if field == "event" else "참석이야"
    raw = empty_read(revisions=[change("retarget", text, clarification, new, seq=3, prior_seq=2)])
    if field == "event":
        raw["new_entities"]["events"] = [
            dict(ref="@e1", name="토요일", evidence=[dict(message="m3", quote="토요일")])
        ]
    checked = put(db, "화자", clarification, raw)
    assert not checked["processing_notes"]
    row = db.execute("SELECT formula FROM sentences WHERE replaced_id='m2.s1'").fetchone()
    condition, result = json.loads(row[0])["args"]
    scope = ("신청", "e2") if field == "event" else ("참석", "e1")
    assert (condition["rule"]["predicate"], condition["rule"]["event"]) == scope
    assert (
        db.execute("SELECT predicate,event_id FROM atoms WHERE id=?", (result["id"],)).fetchone()[:]
        == scope
    )


def test_retarget_borrowed_condition_keeps_the_separate_result(db):
    first = entry(1, "참가 신청")
    read = empty_read([first])
    read["new_entities"]["targets"] = [
        dict(ref="@t1", subject="p1", predicate="신청", event=None, evidence=first["evidence"])
    ]
    put(db, "화자", "참가 신청", read)
    text = "세 명 이상 신청하고 나도 신청하면 발송"
    old = counted(2, text, "발송")
    old["conditions"].append(first["results"][0])
    old["fills"] = [{"field": "content", "from": anchor(1, "참가 신청")}]
    put(db, "화자", text, empty_read([old]))
    new = deepcopy(old)
    new["fills"] = []
    new["conditions"][1]["predicate"] = "참석"
    clarification = "앞 조건의 신청은 참석이야"
    revision = change("retarget", text, clarification, new, seq=3, prior_seq=2)
    read = put(db, "화자", clarification, empty_read(revisions=[revision]))
    assert not read["processing_notes"]
    row = db.execute("SELECT formula FROM sentences WHERE replaced_id='m2.s1'").fetchone()
    group, result = json.loads(row[0])["args"]
    count, fact = group["args"]
    assert count["rule"]["predicate"] == "참석" and fact["id"] == "dlg_p1_attend_none"
    assert result["id"] == "dlg_p1_ship_none"
