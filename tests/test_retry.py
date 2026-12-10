import json
from copy import deepcopy
from dataclasses import replace

import pytest

from src.extract.client import ModelCallError
from src.extract.prompt import prompt_examples
from src.extract.repair import CannotHold, RepairItems
from src.extract.retry import run_slot_filling
from src.formula.case import case_to_data
from src.formula.tree import FormatError


def test_first_success(mt_dialogue, mt_output, mt_example, scripted_client):
    client = scripted_client(mt_output)
    run = run_slot_filling(mt_dialogue, client)
    assert case_to_data(run.case) == mt_example["case"]
    assert len(client.calls) == 1
    assert set(run.counts.values()) == {0}
    assert run.status == "ok"
    assert run.source_label == "그 자리에서 부른 출력"


@pytest.mark.parametrize("path", ["results[0].subject", "fills[0].message", "join"])
def test_retry_contains_input_and_exact_diagnostic(mt_dialogue, mt_output, scripted_client, path):
    wrong = deepcopy(mt_output)
    item = wrong["messages"][1]["items"][0]
    if path == "join":
        item["join"] = False
    elif path.startswith("fills"):
        item["fills"][0]["message"] = "m99"
    else:
        item["results"][0]["subject"] = "outsider"
    raw = " \n" + json.dumps(wrong) + "\n "
    client = scripted_client(raw, mt_output)
    run = run_slot_filling(mt_dialogue, client)
    (first, schema), (second, retry_schema) = client.calls
    assert second[:-2] == first and retry_schema == schema
    assert second[-2] == {"role": "assistant", "content": raw}
    payload = json.loads(second[-1]["content"])
    for k, v in json.loads(first[-1]["content"]).items():
        assert payload[k] == v
    assert payload["validation_error"] == {
        "path": "slots.messages[1].items[0]." + path,
        "reason": run.attempts[0].error.reason,
    }
    assert run.status == "ok" and run.final_slots is not None
    assert run.counts["retry_count"] == run.counts["first_validation_failed"] == 1
    assert run.counts["validation_held_count"] == 0


def test_only_bad_sibling_in_second_output_held(mt_output, mt_dialogue, scripted_client):
    row = mt_output["messages"][1]
    item = row["items"][0]
    sibling = deepcopy(item)
    sibling.update(id="m2.s2", evidence=[{"message": "m2", "fragments": ["나도 감"]}])
    row["items"].append(sibling)
    item["evidence"][0]["fragments"] = ["없는 말", "수빈이 가면"]
    mt_output["messages"].reverse()
    run = run_slot_filling(mt_dialogue, scripted_client("깨짐", mt_output))
    assert run.validation_held_ids == ("m2.s1",)
    held, kept = run.final_slots.messages[-2].items
    assert held.evidence[0].fragments == ("수빈이 가면",)
    assert "모델 출력 검사 실패" in held.hold_reason
    assert "slots.messages[3].items[0]" in held.hold_reason
    assert kept.id == "m2.s2"
    assert [p.id for p in run.case.premises] == ["m2.s2", "m3.s1", "m4.s1", "m5.s1"]


@pytest.mark.parametrize("kind", ["correct", "add"])
def test_preserve_correction_when_repairing(kind, scripted_client):
    (dialogue, output), _ = prompt_examples()
    item = output["messages"][-1]["items"][0]
    item["relation"]["kind"] = kind
    item["results"][0]["subject"] = "outsider"
    run = run_slot_filling(dialogue, scripted_client(output, output))
    if kind == "correct":
        assert run.failure.code == "correction_would_be_lost"
        assert run.failure.path == "slots.messages[3].items[0].results[0].subject"
        assert run.case is None and run.final_slots is None
        assert run.counts["validation_held_count"] == 0
    else:
        assert run.validation_held_ids == ("m4.s1",)
        assert run.final_slots.messages[-1].items[0].relation is None
        assert [p.id for p in run.case.premises] == ["m2.s1", "m3.s1"]


def test_unmerge_and_fallback_to_owner_text(mt_output, mt_dialogue, scripted_client):
    rows = mt_output["messages"]
    before = rows[1]
    before.update(items=[], empty={"reason": "merged", "note": None, "merged_into": "m3.s1"})
    messages = list(mt_dialogue.messages)
    messages[1] = replace(messages[1], said_by=messages[2].said_by)
    dialogue = replace(mt_dialogue, messages=tuple(messages))
    rows[2]["items"][0]["evidence"] = [
        {"message": "m2", "fragments": [messages[1].text]},
        {"message": "m3", "fragments": ["없는 원문"]},
    ]
    run = run_slot_filling(dialogue, scripted_client(mt_output, mt_output))
    assert run.validation_held_ids == ("m3.s1",)
    empty = run.final_slots.messages[1].empty
    assert empty.reason == "other" and empty.merged_into is None and "m3.s1" in empty.note
    [evidence] = run.final_slots.messages[2].items[0].evidence
    assert evidence.message == "m3" and evidence.fragments == (messages[2].text,)


@pytest.mark.parametrize(
    ("problem", "code"),
    [
        ("json", "invalid_json"),
        ("header", "invalid_header"),
        ("target", "invalid_header"),
        ("missing", "unmapped"),
        ("duplicate", "unmapped"),
        ("wrong_id", "unmapped"),
        ("ambiguous_item", "unmapped"),
        ("cancel", "pure_cancellation"),
    ],
)
def test_dialogue_failures(mt_output, mt_dialogue, scripted_client, problem, code):
    rows = mt_output["messages"]
    if problem == "header":
        mt_output["predicates"] = {}
    elif problem == "target":
        mt_output["target"]["event"] = "elsewhere"
    elif problem == "missing":
        rows.pop(0)
    elif problem == "duplicate":
        rows.append(rows[0])
    elif problem == "wrong_id":
        rows[1]["message"] = "m99"
    elif problem == "ambiguous_item":
        rows[1]["items"].append(deepcopy(rows[1]["items"][0]))
    elif problem == "cancel":
        (mt_dialogue, mt_output), _ = prompt_examples()
        mt_output["messages"][-1]["items"][0].update(status="correction_only", results=[])
    reply = "[" if problem == "json" else mt_output
    run = run_slot_filling(mt_dialogue, scripted_client(reply, reply))
    assert run.failure.code == code and run.failure.path and run.failure.reason
    assert run.case is None and run.final_slots is None
    assert run.counts["processing_failed"] == 1
    assert run.status == "processing_failed"


@pytest.mark.parametrize("no_letters", [True, False])
def test_unusable_evidence(mt_output, mt_dialogue, scripted_client, no_letters):
    row = mt_output["messages"][1]
    item = row["items"][0]
    if no_letters:
        msgs = list(mt_dialogue.messages)
        msgs[1] = replace(msgs[1], text="?!")
        mt_dialogue = replace(mt_dialogue, messages=tuple(msgs))
    else:
        sibling = deepcopy(item)
        sibling.update(id="m2.s2", evidence=[{"message": "m2", "fragments": ["없는 말"]}])
        item["evidence"][0]["fragments"] = ["가면"]
        row["items"].append(sibling)
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    assert run.failure.code == "evidence_order"
    assert run.case is None


@pytest.mark.parametrize("second", [True, False])
def test_call_failure_counts(mt_dialogue, scripted_client, second):
    replies = ["broken"] if second else []
    client = scripted_client(*replies, ModelCallError("연결 실패"))
    run = run_slot_filling(mt_dialogue, client)
    assert run.failure.code == "call_failed"
    assert run.counts["retry_count"] == run.counts["first_validation_failed"] == int(second)
    assert len(client.calls) == 1 + int(second)
    assert run.attempts[-1].raw_text is None and run.attempts[-1].usage is None


def test_three_separate_hold_counts(scripted_client):
    _, (dialogue, output) = prompt_examples()
    output["messages"][0]["items"][0]["conditions"][0]["k"] = 100
    output["messages"][1]["items"][0]["source"] = "outside"
    run = run_slot_filling(dialogue, scripted_client("?", output))
    assert run.counts == {
        "first_validation_failed": 1,
        "retry_count": 1,
        "validation_held_count": 1,
        "processing_failed": 0,
        "meaning_held_count": 1,
        "count_rule_held_count": 1,
    }
    assert len(run.case.held) == 3


def test_all_questions_and_all_repaired_are_distinct(mt_dialogue, mt_output, scripted_client):
    for row in mt_output["messages"][1:]:
        row["items"][0]["results"] = []
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    assert run.status == "all_validation_held" and run.case.premises == ()
    assert run.counts["validation_held_count"] == 4
    for row in mt_output["messages"]:
        row.update(items=[], empty={"reason": "question", "note": None, "merged_into": None})
    run = run_slot_filling(mt_dialogue, scripted_client(mt_output))
    assert run.status == "questions_only" and run.case.premises == ()
    assert run.counts["validation_held_count"] == 0


def test_new_error_on_dependent_correction_is_detected(mt_output, mt_dialogue, scripted_client):
    first = mt_output["messages"][1]["items"][0]
    first.update(hearsay=True, source="unknown")
    first["results"][0]["subject"] = "subin"
    first["fills"][0]["message"] = "m99"
    mt_output["messages"][2]["items"][0]["relation"] = {"kind": "correct", "item": "m2.s1"}
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    assert run.failure.code == "correction_would_be_lost"
    assert run.failure.path == "slots.messages[2].items[0].relation.item"
    assert run.counts["validation_held_count"] == 0 and run.case is None


def test_no_progress_and_item_bound(mt_output, mt_dialogue):
    repairs = RepairItems(mt_output, mt_dialogue)
    for key in list(repairs.items):
        repairs.hold(FormatError(key, "시험"))
    assert len(repairs.held_ids) == len(repairs.items)
    with pytest.raises(CannotHold) as stopped:
        repairs.hold(FormatError("m2.s1", "시험"))
    assert stopped.value.code == "no_progress"


@pytest.mark.parametrize(
    "relation",
    [
        {"kind": "corret", "item": "m2.s1"},
        {"kind": "add", "item": "m4.s1"},
        {"kind": "add", "item": "m99.s1"},
        {"kind": "add"},
        [],
        "add",
        "missing",
    ],
)
def test_ambiguous_correction_fails(relation, scripted_client):
    (dialogue, output), _ = prompt_examples()
    item = output["messages"][-1]["items"][0]
    if relation == "missing":
        del item["relation"]
    else:
        item["relation"] = relation
    run = run_slot_filling(dialogue, scripted_client("?", output))
    assert run.failure.code == "correction_would_be_lost" and run.case is None


def test_only_actual_evidence_is_unmerged(mt_dialogue, mt_output, scripted_client):
    rows = mt_output["messages"]
    for row in rows[:2]:
        row.update(items=[], empty={"reason": "merged", "merged_into": "m3.s1", "note": None})
    item = rows[2]["items"][0]
    item["evidence"].insert(0, {"message": "m2", "fragments": ["수빈이 가면"]})
    item["results"] = []
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    assert run.failure.path == "slots.messages[0].empty.merged_into"


def test_conflicting_claims_with_ambiguous_row_header_fail(mt_output, scripted_client):
    from src.extract.dialogue import read_dialogue

    dialogue = read_dialogue(
        "가람: 나 갈게\n봄: 가람 안 가",
        {
            "people": [
                {"id": k, "name": n, "aliases": [], "target": True, "external": False}
                for k, n in [("garam", "가람"), ("bom", "봄")]
            ]
        },
    )
    rows = []
    for i, msg in enumerate(dialogue.messages):
        item = deepcopy(mt_output["messages"][1]["items"][0])
        item.update(
            id=msg.id + ".s1",
            said_by=msg.said_by,
            source=msg.said_by,
            evidence=[{"message": msg.id, "fragments": [msg.text]}],
            conditions=[],
            condition_kind=None,
            join=None,
            fills=[],
        )
        item["results"][0].update(subject="garam", negated=bool(i), negation="안" if i else None)
        rows.append({"message": msg.id, "empty": None, "items": [item]})
    mt_output["messages"] = rows
    assert len(run_slot_filling(dialogue, scripted_client(mt_output)).case.premises) == 2
    rows[1]["empty"] = {"reason": "question", "note": None, "merged_into": None}
    run = run_slot_filling(dialogue, scripted_client(mt_output, mt_output))
    assert run.failure.code == "unmapped" and run.failure.path == "slots.messages[1].empty"
    assert run.case is None


def test_long_id_in_second_reply(mt_output, mt_dialogue, scripted_client):
    mt_output["messages"][1]["items"][0]["id"] = "m2.s" + "1" * 4301
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    assert run.failure.code == "unmapped" and run.failure.path == "slots.messages[1].items[0].id"


def test_distinguish_requested_and_returned_model(mt_dialogue, mt_output, scripted_client):
    from src.extract.client import ModelAttempt

    client = scripted_client()
    client.call = lambda **_: ModelAttempt(json.dumps(mt_output), "returned", 0.1, {})
    run = run_slot_filling(mt_dialogue, client)
    assert run.requested_model_id == client.model and run.model_id == "returned"
    failed = run_slot_filling(mt_dialogue, scripted_client("?", ModelCallError("연결 실패")))
    assert failed.model_id is failed.attempts[-1].model_id is failed.events is None


def test_fill_cli_uses_retry(mt_output, scripted_client, monkeypatch):
    from pathlib import Path

    from src.extract import fill

    examples = Path(__file__).resolve().parents[1] / "examples"
    client = scripted_client("?", mt_output)
    monkeypatch.setattr(fill, "OllamaClient", lambda _: client)
    monkeypatch.setattr(
        "sys.argv",
        [
            "fill",
            "--chat",
            str(examples / "mt_chat.txt"),
            "--people",
            str(examples / "mt_people.json"),
        ],
    )
    assert fill.main() == 0 and len(client.calls) == 2


def test_second_response_rejects_duplicate_key(mt_dialogue, mt_output, scripted_client):
    raw = json.dumps(mt_output).replace('"hearsay": false', '"hearsay": true, "hearsay": false', 1)
    run = run_slot_filling(mt_dialogue, scripted_client(raw, raw))
    assert run.failure.code == "invalid_json" and run.counts["retry_count"] == 1
