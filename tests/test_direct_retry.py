import json
from copy import deepcopy

import pytest

from src.extract.client import ModelCallError
from src.extract.direct_retry import run_direct


@pytest.mark.parametrize(
    ("op", "n"), [("not", 0), ("not", 2), ("imp", 1), ("imp", 3), ("iff", 1), ("iff", 3)]
)
def test_bad_arity_retries_entire_direct_output(mt_dialogue, mt_direct, scripted_client, op, n):
    bad = deepcopy(mt_direct)
    bad["messages"][1]["items"][0]["formula"] = {
        "op": op,
        "args": [{"op": "atom", "id": "attend_prof_mt1"}] * n,
    }
    raw = " \n" + json.dumps(bad) + "\n"
    client = scripted_client(raw, mt_direct)
    run = run_direct(mt_dialogue, client)
    (first, schema), (second, same_schema) = client.calls
    assert schema == same_schema and first == second[:-2]
    assert second[-2] == {"role": "assistant", "content": raw}
    retry = json.loads(second[-1]["content"])
    assert retry.pop("validation_error") == dict(
        path="output.messages[1].items[0].formula.args", reason=run.attempts[0].error.reason
    )
    assert "직접 방식 JSON" in retry.pop("request")
    assert retry == json.loads(first[-1]["content"])
    assert run.case and run.status == "ok" and not run.failure
    assert run.counts["first_validation_failed"] == run.counts["retry_count"] == 1
    assert run.counts["validation_held_count"] == 0


@pytest.mark.parametrize(
    ("kind", "failure"),
    [
        ("header", "invalid_header"),
        ("json", "invalid_json"),
        ("cancellation", "pure_cancellation"),
        ("correct", "correction_would_be_lost"),
        ("row", "unmapped"),
        ("bad_id", "unmapped"),
    ],
)
def test_terminal_errors(mt_dialogue, mt_direct, scripted_client, kind, failure):
    item = mt_direct["messages"][2]["items"][0]
    if kind in ("cancellation", "correct"):
        before = mt_direct["messages"][1]["items"][0]
        before.update(
            hearsay=True,
            source="unknown",
            has_condition=False,
            formula={"op": "atom", "id": "attend_subin_mt1"},
        )
        before["targets"][0]["subject"] = "subin"
    if kind == "json":
        mt_direct = "{"
    elif kind == "header":
        del mt_direct["target"]
    elif kind == "cancellation":
        item.update(
            status="correction_only",
            formula=None,
            targets=[],
            has_condition=False,
            relation={"kind": "correct", "item": "m2.s1"},
        )
    elif kind == "correct":
        item.update(
            formula={"op": "imp", "args": []}, relation={"kind": "correct", "item": "m2.s1"}
        )
    elif kind == "row":
        mt_direct["messages"][2]["empty"] = mt_direct["messages"][0]["empty"]
    else:
        item["id"] = "m3.s" + "1" * 4301
    run = run_direct(mt_dialogue, scripted_client(mt_direct, mt_direct))
    assert run.status == "processing_failed" and run.case is None
    assert run.failure.code == failure and run.counts["retry_count"] == 1
    assert (
        run.attempts[-1].error.path
        == {
            "json": "output",
            "header": "output.target",
            "cancellation": "output.messages[2].items[0].status",
            "correct": "output.messages[2].items[0].formula.args",
            "row": "output.messages[2].empty",
            "bad_id": "output.messages[2].items[0].id",
        }[kind]
    )


def test_header_can_be_replaced_by_second_output(mt_dialogue, mt_direct, scripted_client):
    run = run_direct(mt_dialogue, scripted_client({}, mt_direct))
    assert run.status == "ok" and len(run.case.premises) == 4


@pytest.mark.parametrize("first", [True, False])
def test_transport_failure_is_terminal(mt_dialogue, scripted_client, first):
    replies = [] if first else ["{"]
    run = run_direct(mt_dialogue, scripted_client(*replies, ModelCallError("연결 실패")))
    assert run.failure.code == "call_failed" and run.case is None and run.model_id is None
    assert run.counts["retry_count"] == int(not first)


def test_second_invalid_item_only_and_local_hold_counts(mt_dialogue, mt_direct, scripted_client):
    from dataclasses import replace

    rows = mt_direct["messages"]
    messages = list(mt_dialogue.messages)
    text = "나 빼고 다섯 명 이상 가면 나도 갈게"
    messages[2] = replace(messages[2], text=text)
    mt_dialogue = replace(mt_dialogue, messages=tuple(messages))
    rows[2]["items"][0]["evidence"][0]["fragments"] = [text]
    rows[1]["items"][0]["formula"] = {"op": "imp", "args": []}
    rows[2]["items"][0].update(
        status="held", formula=None, hold_reason="인원 범위 밖", hold_rule="impossible_count_if"
    )
    rows[3]["items"][0].update(
        status="held", formula=None, targets=[], has_condition=False, hold_reason="뜻 모름"
    )
    run = run_direct(mt_dialogue, scripted_client("bad", mt_direct))
    assert run.status == "ok" and run.validation_held_ids == ("m2.s1",)
    assert len(run.case.premises) == 1 and len(run.case.held) == 3
    assert (
        run.counts["meaning_held_count"]
        == run.counts["validation_held_count"]
        == run.counts["count_rule_held_count"]
        == 1
    )


def test_all_held_and_questions_only(mt_dialogue, mt_direct, scripted_client):
    for row in mt_direct["messages"][1:]:
        row["items"][0]["formula"] = {"op": "iff", "args": []}
    run = run_direct(mt_dialogue, scripted_client("{", mt_direct))
    assert run.status == "all_validation_held" and len(run.validation_held_ids) == 4
    for row in mt_direct["messages"]:
        row.update(items=[], empty=dict(reason="question", note=None, merged_into=None))
    run = run_direct(mt_dialogue, scripted_client(mt_direct))
    assert run.status == "questions_only" and not run.case.premises


@pytest.mark.parametrize(
    "variant",
    [
        "valid",
        "nonconsecutive",
        "wrong_merge",
        "missing_condition",
        "duplicate_fragment",
        "bad_sibling_order",
    ],
)
def test_grouping_and_repair_parity(mt_dialogue, mt_output, mt_direct, scripted_client, variant):
    from dataclasses import replace

    from src.extract.direct_output import validate_direct_output
    from src.extract.fill import validate_output
    from src.formula.tree import FormatError

    msgs = list(mt_dialogue.messages)
    msgs[1] = replace(msgs[1], said_by=msgs[2].said_by, text="수빈이 가면 다시 수빈이 가면")
    if variant == "nonconsecutive":
        msgs[0] = replace(msgs[0], said_by=msgs[2].said_by, text=msgs[1].text)
    dialogue = replace(mt_dialogue, messages=tuple(msgs))
    for output, read in ((mt_output, validate_output), (mt_direct, validate_direct_output)):
        rows = output["messages"]
        rows[1].update(items=[], empty=dict(reason="merged", note=None, merged_into="m3.s1"))
        target = rows[2]["items"][0]
        target["evidence"].insert(0, dict(message="m2", fragments=[msgs[1].text]))
        if variant == "nonconsecutive":
            rows[0]["empty"], rows[1]["empty"] = rows[1]["empty"], rows[0]["empty"]
            target["evidence"][0]["message"] = "m1"
        elif variant == "wrong_merge":
            rows[1]["empty"]["merged_into"] = "m4.s1"
        elif variant == "missing_condition":
            if output is mt_direct:
                target["has_condition"] = False
            else:
                target.update(conditions=[], condition_kind=None, join=None)
        elif variant == "duplicate_fragment":
            target["evidence"][0]["fragments"] = ["수빈이 가면"]
        elif variant == "bad_sibling_order":
            sibling = deepcopy(target)
            sibling["id"] = "m3.s2"
            sibling["evidence"] = [dict(message="m3", fragments=["ㅇㅇ"])]
            target["evidence"][-1]["fragments"] = ["ㄱㄱ"]
            rows[2]["items"].append(sibling)
        if variant == "valid":
            read(json.dumps(output), dialogue)
        else:
            with pytest.raises(FormatError) as exc:
                read(json.dumps(output), dialogue)
            expected = {
                "nonconsecutive": "messages[2].items[0].evidence[1].message",
                "wrong_merge": "messages[1].empty.merged_into",
                "missing_condition": "messages[2].items[0]."
                + ("has_condition" if output is mt_direct else "conditions"),
                "duplicate_fragment": "messages[2].items[0].evidence[0].fragments[0]",
                "bad_sibling_order": "messages[2].items[1].id",
            }
            assert exc.value.path.partition(".")[2] == expected[variant]

    if variant == "valid":
        target["formula"] = {"op": "imp", "args": []}
        run = run_direct(dialogue, scripted_client("{", mt_direct))
        assert run.validation_held_ids == ("m3.s1",)
        assert run.output.messages[1].empty.reason == "other"
        assert run.output.messages[1].empty.merged_into is None
        assert run.output.messages[2].items[0].evidence[0].message == "m3"


def test_result_subject_can_correct_hearsay(mt_dialogue, mt_direct, mt_output):
    from src.extract.direct_output import validate_direct_output
    from src.extract.fill import validate_output
    from src.formula.tree import FormatError

    for out, read in ((mt_output, validate_output), (mt_direct, validate_direct_output)):
        before = out["messages"][1]["items"][0]
        before.update(hearsay=True, source="unknown")
        result = before["targets" if out is mt_direct else "results"][0]
        result["subject"] = "subin"
        if out is mt_direct:
            before.update(formula={"op": "atom", "id": "attend_subin_mt1"}, has_condition=False)
        else:
            before.update(conditions=[], condition_kind=None, join=None)
        after = out["messages"][2]["items"][0]
        after["relation"] = dict(kind="correct", item="m2.s1")
        assert read(json.dumps(out), mt_dialogue)[2].premises[1].replaces == "m2.s1"
        result["subject"] = "jihyun"
        if out is mt_direct:
            before["formula"]["id"] = "attend_jihyun_mt1"
        with pytest.raises(FormatError, match="전언"):
            read(json.dumps(out), mt_dialogue)


def test_invalid_owner_id_precedes_relation_and_can_retry(mt_direct, mt_dialogue, scripted_client):
    from src.extract.direct_output import validate_direct_output
    from src.formula.tree import FormatError

    bad = deepcopy(mt_direct)
    bad["messages"][1]["items"][0]["relation"] = {"kind": "add", "item": "m99.s1"}
    bad["messages"][2]["items"][0]["id"] = "m99.s1"
    with pytest.raises(FormatError) as exc:
        validate_direct_output(json.dumps(bad), mt_dialogue)
    client = scripted_client(bad, mt_direct)
    assert run_direct(mt_dialogue, client).status == "ok"
    assert (
        json.loads(client.calls[1][0][-1]["content"])["validation_error"]["path"]
        == exc.value.path
        == "output.messages[2].items[0].id"
    )


@pytest.mark.parametrize("collision", [True, False])
def test_retry_points_to_original_atom_after_decision_atoms(
    mt_dialogue, mt_direct, scripted_client, collision
):
    bad = deepcopy(mt_direct)
    bad["atoms"].append(
        dict(bad["atoms"][0], predicate="other", id="attend_minsu_mt1" if collision else "other")
    )
    field = "id" if collision else "label"
    client = scripted_client(bad, mt_direct)
    run = run_direct(mt_dialogue, client)
    assert run.status == "ok"
    retry = json.loads(client.calls[1][0][-1]["content"])
    assert retry["validation_error"]["path"] == "output.atoms[4]." + field
    assert (
        json.loads(client.calls[1][0][-2]["content"])["atoms"][4][field] == bad["atoms"][4][field]
    )


def test_retry_maps_replaces_to_relation_item(mt_dialogue, mt_direct, scripted_client, monkeypatch):
    from src.extract import direct_case
    from src.formula.tree import FormatError

    parse = direct_case.parse_case

    def reject_first(data):
        if data["premises"][1]["replaces"]:
            raise FormatError("premises[1].replaces", "앞 전제 참조 오류")
        return parse(data)

    monkeypatch.setattr(direct_case, "parse_case", reject_first)
    bad = deepcopy(mt_direct)
    before = bad["messages"][1]["items"][0]
    before.update(hearsay=True, source="unknown", formula={"op": "atom", "id": "attend_subin_mt1"})
    before["targets"][0]["subject"] = "subin"
    bad["messages"][2]["items"][0]["relation"] = dict(kind="correct", item="m2.s1")
    client = scripted_client(bad, mt_direct)
    assert run_direct(mt_dialogue, client).status == "ok"
    assert (
        json.loads(client.calls[1][0][-1]["content"])["validation_error"]["path"]
        == "output.messages[2].items[0].relation.item"
    )


def test_failed_repair_keeps_last_error_and_separates_temporary_holds(
    mt_dialogue, mt_direct, scripted_client
):
    before = mt_direct["messages"][1]["items"][0]
    before.update(hearsay=True, source="unknown", formula={"op": "atom", "id": "missing"})
    before["targets"][0]["subject"] = "subin"
    mt_direct["messages"][2]["items"][0]["relation"] = dict(kind="correct", item="m2.s1")
    run = run_direct(mt_dialogue, scripted_client("{", mt_direct))
    assert run.failure.code == "correction_would_be_lost"
    assert "전언만 고칠 수" in run.failure.reason and "보류" in run.failure.reason
    assert run.failure.path == "output.messages[2].items[0].relation.item"
    assert run.counts["temporary_held_count"] == 1 and run.counts["validation_held_count"] == 0
