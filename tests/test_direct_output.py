import json
from copy import deepcopy

import pytest

from src.extract.direct_output import validate_direct_output
from src.extract.direct_schema import make_direct_schema
from src.extract.fill import validate_output
from src.extract.judgment_compare import expected_modes
from src.extract.openai_client import _check_schema_limits
from src.formula.tree import FormatError
from src.reason.judge import Query, judge


def check(output, dialogue):
    return validate_direct_output(json.dumps(output), dialogue)


def test_handwritten_mt_judgments(mt_dialogue, mt_direct, mt_example):
    output, _, case = check(mt_direct, mt_dialogue)
    assert len(output.raw["atoms"]) == 4
    assert case.people[0].target_atom_id == "attend_minsu_mt1"
    assert case.people[-1].target_atom_id is None
    for mode in ("on", "off"):
        answer = judge(case, Query(mode)).to_data()
        for key in ("status", "active_premise_ids", "people", "external"):
            assert answer[key] == expected_modes(mt_example)[mode][key]


@pytest.mark.parametrize(
    "change",
    [
        "extra",
        "duplicate_id",
        "duplicate_key",
        "collision",
        "unknown_atom",
        "event",
        "subject",
        "bad_tree",
    ],
)
def test_direct_format_errors(mt_direct, mt_dialogue, change):
    atoms = mt_direct["atoms"]
    if change == "extra":
        atoms[0]["extra"] = 1
    elif change == "duplicate_id":
        atoms[1]["id"] = atoms[0]["id"]
    elif change == "duplicate_key":
        atoms.append({**atoms[0], "id": "other"})
    elif change == "collision":
        atoms.append({**atoms[0], "id": "attend_minsu_mt1", "predicate": "other"})
    elif change == "unknown_atom":
        mt_direct["messages"][1]["items"][0]["formula"] = {"op": "atom", "id": "attend_minsu_mt1"}
    elif change in ("event", "subject"):
        atoms[0][change] = "absent"
    else:
        mt_direct["messages"][1]["items"][0]["formula"] = {"op": "not", "args": []}
    paths = {
        "extra": "atoms[0].extra",
        "duplicate_id": "atoms[1].id",
        "duplicate_key": "atoms[4].id",
        "collision": "atoms[4].id",
        "event": "atoms[0].event",
        "subject": "atoms[0].subject",
        "unknown_atom": "messages[1].items[0].formula.id",
        "bad_tree": "messages[1].items[0].formula.args",
    }
    with pytest.raises(FormatError) as exc:
        check(mt_direct, mt_dialogue)
    assert exc.value.path == "output." + paths[change]


def test_recursive_strict_schema(mt_dialogue):
    schema = make_direct_schema(mt_dialogue)
    assert schema["type"] == "object" and "anyOf" not in schema
    seen = set()

    def walk(node):
        if id(node) in seen:
            return
        seen.add(id(node))
        assert node.keys() <= {
            "type",
            "enum",
            "anyOf",
            "properties",
            "required",
            "items",
            "additionalProperties",
            "$ref",
            "$defs",
            "description",
        }
        if "$ref" in node:
            name = node["$ref"].removeprefix("#/$defs/")
            walk(schema["$defs"][name])
        if node.get("type") == "object":
            assert node["additionalProperties"] is False
            assert set(node["required"]) == set(node["properties"])
            for field in node["properties"].values():
                walk(field)
        if "items" in node:
            walk(node["items"])
        for option in node.get("anyOf", []):
            walk(option)

    walk(schema)
    assert all(id(n) in seen for n in schema["$defs"].values())
    _check_schema_limits(schema)


@pytest.mark.parametrize(
    ("change", "valid"),
    [
        ("speaker", False),
        ("source", False),
        ("absent_fragment", False),
        ("punctuation", False),
        ("last", False),
        ("long_id", False),
        ("duplicate", False),
        ("row_empty", False),
        ("missing_row", False),
        ("bad_correct", False),
        ("future_add", False),
        ("row_order", True),
        ("id_gap", True),
    ],
)
def test_common_rules_match(mt_output, mt_direct, mt_dialogue, change, valid):
    for output, read in ((mt_output, validate_output), (mt_direct, validate_direct_output)):
        rows = output["messages"]
        item = rows[1]["items"][0]
        if change == "speaker":
            item["said_by"] = item["source"] = "subin"
        elif change == "source":
            item["source"] = "unknown"
        elif change == "absent_fragment":
            item["evidence"][0]["fragments"] = ["없는 조각"]
        elif change == "punctuation":
            item["evidence"][0]["fragments"] = ["?"]
        elif change == "last":
            item["id"] = "m1.s1"
        elif change == "long_id":
            item["id"] = "m2.s" + "1" * 4301
        elif change == "duplicate":
            rows[1]["items"].append(deepcopy(item))
        elif change == "row_empty":
            rows[1]["empty"] = deepcopy(rows[0]["empty"])
        elif change == "missing_row":
            rows.pop(0)
        elif change == "bad_correct":
            rows[2]["items"][0]["relation"] = {"kind": "correct", "item": "m2.s1"}
        elif change == "future_add":
            item["relation"] = {"kind": "add", "item": "m3.s1"}
        elif change == "row_order":
            rows.reverse()
        elif change == "id_gap":
            item["id"] = "m2.s999999999"
        if valid:
            read(json.dumps(output), mt_dialogue)
        else:
            prefix = "messages[1].items[0]."
            paths = {
                "speaker": prefix + "said_by",
                "source": prefix + "source",
                "absent_fragment": prefix + "evidence[0].fragments[0]",
                "punctuation": prefix + "evidence[0].fragments[0]",
                "last": prefix + "id",
                "long_id": prefix + "id",
                "duplicate": "messages[1].items[1].id",
                "row_empty": "messages[1].empty",
                "missing_row": "messages",
                "bad_correct": "messages[2].items[0].relation.item",
                "future_add": prefix + "relation.item",
            }
            with pytest.raises(FormatError) as exc:
                read(json.dumps(output), mt_dialogue)
            assert exc.value.path.partition(".")[2] == paths[change]


def test_amount_without_threshold_and_later_correction(mt_direct, mt_dialogue):
    item = mt_direct["messages"][1]["items"][0]
    amount = dict(kind="amount", amount="fee", basis="total", event="mt1")
    item.update(
        status="amount_without_threshold", targets=[amount], formula=None, has_condition=False
    )
    row = mt_direct["messages"][1]
    extra = {
        **deepcopy(item),
        "id": "m2.s2",
        "status": "proposition",
        "formula": {"op": "atom", "id": mt_direct["atoms"][0]["id"]},
        "targets": [{k: v for k, v in mt_direct["atoms"][0].items() if k not in ("id", "label")}],
        "relation": {"kind": "correct", "item": "m2.s1"},
    }
    row["items"].append(extra)
    _, _, case = check(mt_direct, mt_dialogue)
    assert not case.held and case.premises[0].id == "m2.s2" and case.premises[0].replaces is None
    row["items"][1] = {**deepcopy(item), "id": "m2.s2", "relation": extra["relation"]}
    with pytest.raises(FormatError, match="새 전제가 없는"):
        check(mt_direct, mt_dialogue)


@pytest.mark.parametrize("with_condition", [True, False])
def test_amount_is_an_unconditional_single_result(
    mt_output, mt_direct, mt_dialogue, with_condition
):
    for raw, read in ((mt_output, validate_output), (mt_direct, validate_direct_output)):
        item = raw["messages"][1]["items"][0]
        common = dict(amount="fee", basis="total", event="mt1")
        if raw is mt_direct:
            amounts = [dict(kind="amount", **common)]
            item.update(
                targets=amounts if with_condition else [*amounts, *item["targets"]],
                has_condition=with_condition,
            )
        else:
            raw["amount_names"] = [{"id": "fee", "name": "회비"}]
            amounts = [dict(kind="amount_value", value_won=4000, **common)]
            if with_condition:
                item["results"] = amounts
            else:
                item.update(
                    results=[*amounts, *item["results"]],
                    conditions=[],
                    join=None,
                    condition_kind=None,
                )
        with pytest.raises(FormatError, match="금액 단정"):
            read(json.dumps(raw), mt_dialogue)


@pytest.mark.parametrize(
    ("args", "suffix"),
    [
        ([{"op": "atom", "id": "attend_prof_mt1"}], "[0].id"),
        ([{"op": "atom", "id": "attend_subin_mt1"}] * 2, "[1].id"),
        ([{"op": "not", "args": [{"op": "atom", "id": "attend_subin_mt1"}]}], "[0]"),
    ],
)
def test_count_members_report_original_item_path(mt_direct, mt_dialogue, args, suffix):
    count = {
        "op": "count",
        "cmp": "ge",
        "k": 0,
        "args": args,
    }
    mt_direct["messages"][1]["items"][0]["formula"] = {
        "op": "imp",
        "args": [count, {"op": "atom", "id": "attend_jihyun_mt1"}],
    }
    with pytest.raises(FormatError) as issue:
        check(mt_direct, mt_dialogue)
    assert issue.value.path == "output.messages[1].items[0].formula.args[0].args" + suffix


@pytest.mark.parametrize("side", ["left", "right", "missing"])
def test_fact_target_occurs_in_formula_on_either_side(mt_direct, mt_dialogue, side):
    item = mt_direct["messages"][1]["items"][0]
    if side == "left":
        item["formula"]["args"].reverse()
    if side == "missing":
        item["targets"].append(dict(item["targets"][0], subject="junho"))
        with pytest.raises(FormatError) as exc:
            check(mt_direct, mt_dialogue)
        assert exc.value.path == "output.messages[1].items[0].targets[1]"
    else:
        check(mt_direct, mt_dialogue)


@pytest.mark.parametrize(
    "subject,hearsay,multiple,field",
    [
        ("prof", False, False, "targets[0].subject"),
        ("subin", False, False, "targets[0].subject"),
        (None, True, False, "targets[0].subject"),
        ("jihyun", False, True, "targets"),
        ("subin", True, False, None),
        ("jihyun", False, False, None),
    ],
)
def test_count_requires_one_target_person_fact(
    mt_direct, mt_dialogue, subject, hearsay, multiple, field
):
    from dataclasses import replace

    # 두 판정 대상과 외부인이 있는 한 메시지. 셈 목록은 양쪽 사람을 정확히 포함한다.
    dialogue = replace(
        mt_dialogue,
        people=tuple(p for p in mt_dialogue.people if p.id in ("jihyun", "subin", "prof")),
        messages=mt_dialogue.messages[1:2],
    )
    mt_direct["messages"] = mt_direct["messages"][1:2]
    mt_direct["atoms"] = [a for a in mt_direct["atoms"] if a["subject"] != "junho"]
    item = mt_direct["messages"][0]["items"][0]
    item["targets"][0]["subject"] = subject
    if multiple:
        item["targets"].append(dict(item["targets"][0], subject="subin"))
    if subject is None:
        mt_direct["atoms"].append(dict(item["targets"][0], id="general", label="참석"))
    item["hearsay"] = hearsay

    def leaf(person):
        return {"op": "atom", "id": f"attend_{person}_mt1" if person else "general"}

    count = {"op": "count", "args": [leaf("jihyun"), leaf("subin")], "cmp": "ge", "k": 1}
    item["formula"] = {"op": "imp", "args": [count, leaf(subject)]}
    if field:
        with pytest.raises(FormatError) as exc:
            check(mt_direct, dialogue)
        assert exc.value.path == "output.messages[0].items[0]." + field
    else:
        check(mt_direct, dialogue)


@pytest.mark.parametrize("change", ["match", "person", "amount", "basis", "event"])
def test_amount_formula_uses_only_matching_amount_atoms(mt_direct, mt_dialogue, change):
    target = dict(kind="amount", amount="fee", basis="per_person", event="mt1")
    bound = dict(target, id="fee_bound", label="회비", cmp="le", threshold_won=20000)
    if change == "event":
        mt_direct["events"].append(dict(id="party", name="모임", short_name="모임"))
    if change in ("amount", "basis", "event"):
        bound[change] = {"amount": "travel", "basis": "total", "event": "party"}[change]
    mt_direct["atoms"].append(bound)
    item = mt_direct["messages"][1]["items"][0]
    item.update(
        targets=[target],
        has_condition=False,
        formula={
            "op": "not",
            "args": [
                {"op": "atom", "id": "attend_jihyun_mt1" if change == "person" else "fee_bound"}
            ],
        },
    )
    if change == "match":
        check(mt_direct, mt_dialogue)
    else:
        with pytest.raises(FormatError) as exc:
            check(mt_direct, mt_dialogue)
        assert exc.value.path == "output.messages[1].items[0].formula.args[0].id"


@pytest.mark.parametrize("position", ["earlier", "later", "declared"])
def test_amount_without_threshold_checks_other_proposition_formulas(
    mt_direct, mt_dialogue, position
):
    target = dict(kind="amount", amount="fee", basis="per_person", event="mt1")
    mt_direct["atoms"].append(dict(target, id="bound", label="회비", cmp="le", threshold_won=20000))
    index = 2 if position == "earlier" else 1
    item = mt_direct["messages"][index]["items"][0]
    item.update(
        status="amount_without_threshold", targets=[target], has_condition=False, formula=None
    )
    if position == "declared":
        check(mt_direct, mt_dialogue)
        return
    mt_direct["messages"][3 - index]["items"][0]["formula"]["args"][0] = {
        "op": "atom",
        "id": "bound",
    }
    with pytest.raises(FormatError) as exc:
        check(mt_direct, mt_dialogue)
    assert exc.value.path == f"output.messages[{index}].items[0].status"
