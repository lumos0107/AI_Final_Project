import json
from copy import deepcopy
from pathlib import Path

import pytest

from src.extract.compare import FieldScore, compare_slots
from src.extract.dialogue import read_dialogue
from src.extract.retry import Issue
from src.extract.slots import parse_slots, validate_slot_links
from src.formula.case import Event

FOLDER = Path(__file__).resolve().parents[1] / "examples" / "regression"


def fixture(case_id):
    data = json.loads((FOLDER / f"{case_id}.json").read_text(encoding="utf-8"))
    actual = deepcopy(data["slots"])
    actual["origin"] = "model"
    return data, actual


def compare(data, actual, failure=None):
    dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
    gold = parse_slots(data["slots"])
    observed = parse_slots(actual) if actual is not None else None
    # 사건 ID를 다르게 쓴 관측 칸도 자기 사건 표와 원문에서 유효해야 한다.
    gold_events = [Event(**e) for e in data["events"]]
    names = {e.id: e.name for e in gold_events}
    events = None
    if observed:
        aliases = data["id_aliases"]["events"]
        events = tuple(
            Event(k, names.get(aliases.get(k, k), v)) for k, v in observed.event_names.items()
        )
        validate_slot_links(observed, dialogue.messages, dialogue.people, events)
    return compare_slots(
        gold,
        observed,
        messages=dialogue.messages,
        id_aliases=data["id_aliases"],
        failure=failure,
        gold_events=gold_events,
        final_events=events,
    )


@pytest.mark.parametrize("case_id", [p.stem for p in sorted(FOLDER.glob("*.json"))])
def test_self_comparison_ignores_origin(case_id):
    data, actual = fixture(case_id)
    scores = compare(data, actual)
    assert scores.missing == scores.extra == ()
    assert scores.processing_failed == 0 and scores.failure is None and scores.fields
    assert all(s.matched == s.denominator > 0 for s in scores.fields.values())
    assert "origin" not in scores.fields


def test_missing_and_extra_include_empty_rows_and_keep_denominators():
    data, actual = fixture("d01")
    baseline = compare(data, actual)
    rows = actual["messages"]
    rows[1].update(items=[], empty={"reason": "other", "merged_into": None, "note": None})
    extra = deepcopy(rows[2]["items"][0])
    extra["id"] = "m3.s2"
    rows[2]["items"].append(extra)
    result = compare(data, actual)
    assert result.missing == ("m2.s1",) and result.extra == ("m2", "m3.s2")
    assert result.fields["status"] == FieldScore(2, 3)
    assert result.fields["empty.reason"] == FieldScore(1, 1)
    assert {k: s.denominator for k, s in result.fields.items()} == {
        k: s.denominator for k, s in baseline.fields.items()
    }


def test_direction_and_count_fields_are_independent():
    data, actual = fixture("count")
    item = actual["messages"][-1]["items"][0]
    item["condition_kind"] = "only_if"
    item["conditions"][0].update(cmp="gt", k=2, include_subject=True)
    result = compare(data, actual)
    assert result.missing == result.extra == ()
    for field in (
        "condition_kind",
        "conditions.count.cmp",
        "conditions.count.k",
        "conditions.count.include_subject",
    ):
        assert result.fields[field] == FieldScore(0, 1)
    assert result.fields["conditions.kind"] == FieldScore(1, 1)


def test_amount_held_reason_and_free_text_are_separate():
    data, actual = fixture("fee")
    condition = actual["messages"][1]["items"][0]["conditions"][0]
    condition.update(basis="total", threshold_won=19000)
    actual["messages"][2]["items"][0]["results"][0]["value_won"] = 17000
    actual["messages"][3]["items"][0]["hold_reason"] = "버스비 기준 미정"
    result = compare(data, actual)
    for field in (
        "conditions.amount_condition.basis",
        "conditions.amount_condition.threshold_won",
        "results.amount_value.value_won",
        "hold_reason",
    ):
        assert result.fields[field] == FieldScore(0, 1)
    assert result.fields["status"] == FieldScore(3, 3)


def test_same_item_id_cannot_override_evidence_or_subject():
    data, actual = fixture("d05")
    rows = actual["messages"]
    rows[2]["empty"].update(reason="other", merged_into=None)
    rows[3]["items"][0]["evidence"].pop(0)
    rows[1]["items"][0]["results"][0]["subject"] = "siwoo"
    result = compare(data, actual)
    assert result.missing == result.extra == ("m2.s1", "m4.s1")
    assert result.fields["relation.item"] == FieldScore(0, 1)


def test_ties_use_fragment_position_then_numeric_suffix_without_field_optimization():
    data, _ = fixture("d01")
    row = data["slots"]["messages"][1]
    original = row["items"][0]
    # 서로 다른 조각 위치와 같은 위치를 한 메시지에서 모두 확인한다.
    siblings = []
    for num, fragment in [(1, "나"), (2, "감"), (10, "감")]:
        item = deepcopy(original)
        item["id"] = f"m2.s{num}"
        item["evidence"][0]["fragments"] = [fragment]
        siblings.append(item)
    siblings[-1]["hearsay"] = True
    row["items"] = siblings
    actual = deepcopy(data["slots"])
    observed = actual["messages"][1]["items"]
    observed[1]["hearsay"], observed[2]["hearsay"] = True, False
    for item, num in zip(observed, (3, 11, 12), strict=True):
        item["id"] = f"m2.s{num}"
    observed.reverse()
    result = compare(data, actual)
    assert result.missing == result.extra == ()
    assert result.fields["hearsay"] == FieldScore(3, 5)
    assert result.fields["evidence.fragments"] == FieldScore(5, 5)
    assert result.fields["item.id"] == FieldScore(2, 5)


def test_result_subject_set_ignores_result_order_but_cells_keep_it():
    data, _ = fixture("d01")
    results = data["slots"]["messages"][1]["items"][0]["results"]
    results.append({**results[0], "subject": "jiwoo"})
    actual = deepcopy(data["slots"])
    actual["messages"][1]["items"][0]["results"].reverse()
    result = compare(data, actual)
    assert result.missing == result.extra == ()
    assert result.fields["results.fact.subject"] == FieldScore(2, 4)


def test_references_follow_paired_items_and_reordered_rows():
    data, actual = fixture("d05")
    rows = actual["messages"]
    rows[1]["items"][0]["id"] = "m2.s7"
    rows[4]["items"][0]["relation"]["item"] = "m2.s7"
    rows[3]["items"][0]["id"] = "m4.s8"
    rows[2]["empty"]["merged_into"] = "m4.s8"
    rows.reverse()
    result = compare(data, actual)
    assert result.missing == result.extra == ()
    for field in ("relation.item", "empty.merged_into"):
        assert result.fields[field] == FieldScore(1, 1)
    assert result.fields["item.id"] == FieldScore(2, 4)


@pytest.mark.parametrize("registered", [True, False])
def test_event_and_predicate_aliases_only_when_declared(registered):
    data, actual = fixture("shipping")
    p, e = ("dispatch", "order17") if registered else ("deliver", "purchase")
    actual["predicates"][p] = actual["predicates"].pop("ship")
    actual["event_names"][e] = actual["event_names"].pop("order_17")
    actual["target"].update(predicate=p, event=e)
    for row in actual["messages"]:
        for item in row["items"]:
            for fact in item["conditions"] + item["results"]:
                fact["event"] = e
                if fact["predicate"] == "ship":
                    fact["predicate"] = p
    result = compare(data, actual)
    assert result.missing == result.extra == ()
    for key in ("target.event", "target.predicate", "event_names.ids", "predicates.ids"):
        assert result.fields[key] == FieldScore(int(registered), 1)
    assert result.fields["results.fact.predicate"] == FieldScore(2 if registered else 1, 2)
    assert result.fields["conditions.fact.event"] == FieldScore(int(registered), 1)
    if registered:
        assert all(s.matched == s.denominator for s in result.fields.values())


def test_ambiguous_header_and_unknown_alias_destination():
    data, actual = fixture("shipping")
    actual["predicates"]["dispatch"] = actual["predicates"]["ship"]
    result = compare(data, actual)
    assert result.fields["predicates.ids"] == FieldScore(0, 1)
    assert result.fields["predicates.noun"] == FieldScore(1, 2)
    data["id_aliases"]["predicates"]["dispatch"] = "absent"
    with pytest.raises(ValueError, match="별칭"):
        compare(data, actual)


def test_failure_keeps_all_gold_denominators_and_reason():
    data, actual = fixture("fee")
    baseline = compare(data, actual)
    failure = Issue("invalid_json", "JSON", "output", "둘째 응답을 읽을 수 없습니다")
    result = compare(data, None, failure)
    assert result.processing_failed == 1 and result.failure == failure
    assert result.extra is None and result.missing is None
    assert result.fields == {k: FieldScore(0, s.denominator) for k, s in baseline.fields.items()}
    with pytest.raises(ValueError):
        compare(data, None)
    with pytest.raises(ValueError):
        compare(data, actual, failure)


@pytest.mark.parametrize("kind", ["relation", "merged"])
def test_invalid_gold_reference_is_error(kind):
    data, actual = fixture("d05")
    rows = data["slots"]["messages"]
    if kind == "merged":
        rows[2]["empty"]["merged_into"] = "m9.s9"
    else:
        rows[4]["items"][0]["relation"]["item"] = "m9.s9"
    with pytest.raises(ValueError, match="m9.s9"):
        compare(data, actual)


def test_exact_evidence_pairs_before_position():
    data, actual = fixture("d01")
    data["chat_text"] = data["chat_text"].replace("나 감", "음, 간다")
    before = data["slots"]["messages"][1]["items"][0]
    before["evidence"][0]["fragments"] = ["간다"]
    items = actual["messages"][1]["items"]
    items[0]["evidence"][0]["fragments"] = ["음"]
    items.append({**deepcopy(before), "id": "m2.s2"})
    result = compare(data, actual)
    assert result.extra == ("m2.s1",) and not result.missing
    assert (
        result.fields["evidence.fragments"].matched
        == result.fields["evidence.fragments"].denominator
    )


def test_colliding_aliases_in_fact_references():
    data, actual = fixture("shipping")
    actual["predicates"]["dispatch"] = actual["predicates"]["ship"]
    actual["event_names"]["order17"] = actual["event_names"]["order_17"]
    result = compare(data, actual)
    assert result.fields["results.fact.event"].matched == 0
    assert result.fields["results.fact.predicate"].matched == 1


def test_full_event_name_has_own_column():
    data, actual = fixture("d01")
    events = [Event(**e) for e in data["events"]]
    result = compare_slots(
        parse_slots(data["slots"]),
        parse_slots(actual),
        messages=read_dialogue(data["chat_text"], {"people": data["people"]}).messages,
        id_aliases=data["id_aliases"],
        gold_events=events,
        final_events=[Event(events[0].id, "다른 이름")],
    )
    assert result.fields["events.name"] == FieldScore(0, 1)
    assert result.fields["event_names.name"] == FieldScore(1, 1)
