import json
from copy import deepcopy
from dataclasses import replace

import pytest

from src import web_input as web
from src.demo import _events
from src.extract.direct_output import validate_direct_output
from src.extract.fill import validate_output
from src.extract.slots import parse_slots
from src.formula.build import build_case
from src.formula.case import Held
from src.message_rows import build_message_rows

pytestmark = pytest.mark.usefixtures("web_guard")


def test_manual_mt_rows():
    view = web.load_mt_view(web.mt_input())
    assert view.header["source"] == "손으로 쓴 칸"
    assert view.header["prompt"] == view.header["requested"] == "해당 없음"
    m2 = view.rows[1]["items"][0]
    assert m2["sentence"] == "수빈이 MT에 가면 지현이 MT에 간다"
    assert m2["formula"] == "(수빈의 MT 참석 → 지현의 MT 참석)"
    assert m2["evidence"] == ["m2"]
    assert view.rows[4]["items"][0]["hearsay"] is True


def test_held_and_empty_rows(case_response):
    data, dialogue, output = case_response("d06")
    slots = parse_slots(data["slots"])
    case = build_case(slots, dialogue.messages, dialogue.people, _events(data)[1])
    rows = build_message_rows(dialogue, case, slots)
    (item,) = rows[1]["items"]
    assert item["id"] == "m2.s1" and item["kind"] == "held"
    assert (
        item["reason"]
        == "같은 시간에 다른 회의가 있다고 했지만 이 회의에 빠지는지는 분명하지 않다."
    )
    assert not rows[1]["row_held"]
    output["messages"][0]["empty"].update(reason="greeting", note="안부")
    extracted, _, case = validate_output(json.dumps(output), dialogue)
    row = build_message_rows(dialogue, case, extracted)[0]
    assert row["empty"] == {"reason": "greeting", "note": "안부", "merged_into": None}


def test_multiple_items_and_merged_evidence(case_response):
    _, dialogue, output = case_response("d05")
    items = output["messages"][3]["items"]
    sibling = deepcopy(items[0])
    sibling.update(id="m4.s2", evidence=[sibling["evidence"][-1]])
    items.insert(0, sibling)
    slots, _, case = validate_output(json.dumps(output), dialogue)
    rows = build_message_rows(dialogue, case, slots)
    assert rows[2]["items"] == [] and rows[2]["empty"]["merged_into"] == "m4.s1"
    assert [(i["id"], i["evidence"]) for i in rows[3]["items"]] == [
        ("m4.s1", ["m3", "m4"]),
        ("m4.s2", ["m4"]),
    ]


def test_idless_hold_stays_on_message_when_sibling_is_held(mt_dialogue, mt_output):
    items = mt_output["messages"][1]["items"]
    items[0].update(conditions=[dict(kind="count", cmp="ge", k=20, include_subject=False)])
    sibling = deepcopy(items[0])
    sibling.update(
        id="m2.s2",
        status="held",
        conditions=[],
        results=[],
        condition_kind=None,
        join=None,
        hold_reason="뜻을 정할 수 없음",
    )
    items.insert(0, sibling)
    slots, _, case = validate_output(json.dumps(mt_output), mt_dialogue)
    unknown, explicit = case.held
    assert unknown.message == explicit.message == "m2"
    # 같은 행 안 순서가 바뀌고 사유까지 중복되어도 추가 보류를 항목에 붙이지 않는다.
    case = replace(case, held=(explicit, unknown, Held("m2", explicit.reason)))
    row = build_message_rows(mt_dialogue, case, slots, ("m2.s2",))[1]
    (item,) = row["items"]
    assert (item["id"], item["reason"], item["validation"]) == ("m2.s2", "뜻을 정할 수 없음", True)
    assert row["row_held"] == [unknown.reason, "뜻을 정할 수 없음"]


def test_amount_without_threshold(mt_direct, mt_output, mt_dialogue):
    amount = dict(amount="fee", basis="per_person", event="mt1")
    mt_output["amount_names"] = [{"id": "fee", "name": "회비"}]
    mt_output["messages"][1]["items"][0].update(
        results=[dict(kind="amount_value", value_won=4000, **amount)],
        conditions=[],
        condition_kind=None,
        join=None,
    )
    mt_direct["messages"][1]["items"][0].update(
        status="amount_without_threshold",
        targets=[dict(kind="amount", **amount)],
        formula=None,
        has_condition=False,
    )
    for data, reader in ((mt_direct, validate_direct_output), (mt_output, validate_output)):
        extracted, _, case = reader(json.dumps(data), mt_dialogue)
        row = build_message_rows(mt_dialogue, case, extracted)[1]
        assert [i["kind"] for i in row["items"]] == ["amount_without_threshold"]
        assert not row["row_held"]


def test_direct_formula_rows(mt_dialogue, mt_direct):
    mt_direct["atoms"][0]["label"] = mt_direct["atoms"][1]["label"] = "참석"
    output, _, case = validate_direct_output(json.dumps(mt_direct), mt_dialogue)
    item = build_message_rows(mt_dialogue, case, output)[1]["items"][0]
    assert item["sentence"] is None
    assert item["formula"] == "(참석 [attend_subin_mt1] → 참석 [attend_jihyun_mt1])"


def test_missing_amount_premise_with_threshold_is_not_labeled(mt_output, mt_dialogue):
    amount = dict(amount="fee", basis="per_person", event="mt1")
    mt_output["amount_names"] = [{"id": "fee", "name": "회비"}]
    mt_output["messages"][1]["items"][0].update(
        results=[dict(kind="amount_value", value_won=4000, **amount)],
        conditions=[],
        condition_kind=None,
        join=None,
    )
    mt_output["messages"][2]["items"][0]["conditions"] = [
        dict(kind="amount_condition", threshold_won=5000, cmp="le", **amount)
    ]
    slots, _, case = validate_output(json.dumps(mt_output), mt_dialogue)
    assert case.premises[0].id == "m2.s1"
    # 다른 사유로 이 전제가 빠져도, 실제 계산에는 적용할 문턱이 있다.
    case = replace(case, premises=case.premises[1:], held=(Held("m2", "별도 사유"),))
    row = build_message_rows(mt_dialogue, case, slots)[1]
    assert not row["items"] and row["row_held"] == ["별도 사유"]
