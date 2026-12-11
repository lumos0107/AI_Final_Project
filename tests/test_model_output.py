import json
import runpy
from pathlib import Path

import pytest

from src.extract.fill import validate_output
from src.extract.model_output import make_output_schema, to_slot_data
from src.extract.prompt import make_prompt, prompt_examples
from src.formula.case import Event
from src.formula.tree import FormatError


def matches(value, schema):
    """시험에 쓰는 출력 스키마의 키워드만 확인한다."""
    types = {
        str: "string",
        bool: "boolean",
        int: "integer",
        dict: "object",
        list: "array",
        type(None): "null",
    }
    if "anyOf" in schema and not any(matches(value, alt) for alt in schema["anyOf"]):
        return False
    allowed = schema.get("type", [])
    allowed = [allowed] if isinstance(allowed, str) else allowed
    if allowed and types.get(type(value)) not in allowed:
        return False
    if "enum" in schema and value not in schema["enum"]:
        return False
    if isinstance(value, dict) and "properties" in schema:
        fields = schema["properties"]
        return (
            set(schema["required"]) <= value.keys()
            and (schema["additionalProperties"] or value.keys() <= fields.keys())
            and all(matches(value[k], fields[k]) for k in value.keys() & fields.keys())
        )
    if isinstance(value, list) and "items" in schema:
        return all(matches(entry, schema["items"]) for entry in value)
    return True


def test_wire_tables_round_trip(mt_example, mt_output, mt_dialogue):
    assert matches(mt_output, make_output_schema(mt_dialogue))
    events, data = to_slot_data(mt_output)
    assert events == tuple(Event(**e) for e in mt_example["case"]["events"])
    assert data == {**mt_example["slots"], "origin": "model"}


def test_allowed_ids_are_specific_to_field(mt_dialogue):
    root = make_output_schema(mt_dialogue)
    row = root["properties"]["messages"]["items"]["properties"]
    fields = row["items"]["items"]["properties"]
    subjects = fields["results"]["items"]["anyOf"][0]["properties"]["subject"]
    people = [p.id for p in mt_dialogue.people]
    assert fields["said_by"]["enum"] == [p.id for p in mt_dialogue.people if p.speaker]
    assert subjects["enum"] == [*people, None]
    assert fields["source"]["enum"] == [*people, "unknown"]
    for ref in (
        row["message"],
        *(fields[key]["items"]["properties"]["message"] for key in ("evidence", "fills")),
    ):
        assert ref["enum"] == [m.id for m in mt_dialogue.messages]


@pytest.mark.parametrize(
    ("where", "key", "value"),
    [
        ("item", "said_by", "prof"),
        ("item", "source", None),
        ("result", "subject", "unknown"),
        ("message", "message", "m99"),
        ("evidence", "message", "m99"),
        ("fill", "message", "m99"),
        ("item", "extra", True),
        ("result", "predicate", None),
        ("result", "k", 2),
        ("result", "kind", "count"),
        ("root", "origin", "manual"),
    ],
)
def test_schema_rejects_bad_values(mt_dialogue, mt_output, where, key, value):
    row = mt_output["messages"][1]
    item = row["items"][0]
    locations = {
        "root": mt_output,
        "message": row,
        "item": item,
        "result": item["results"][0],
        "evidence": item["evidence"][0],
        "fill": item["fills"][0],
    }
    locations[where][key] = value
    assert not matches(mt_output, make_output_schema(mt_dialogue))


def test_missing_required_key(mt_output, mt_dialogue):
    del mt_output["messages"][0]["empty"]["note"]
    assert not matches(mt_output, make_output_schema(mt_dialogue))


def test_fact_variants_by_position(mt_output, mt_dialogue):
    fields = make_output_schema(mt_dialogue)["properties"]["messages"]["items"]["properties"][
        "items"
    ]["items"]["properties"]
    fact = {**mt_output["messages"][1]["items"][0]["results"][0], "subject": None}
    count = {"kind": "count", "cmp": "ge", "k": 2, "include_subject": False}
    condition = {
        "kind": "amount_condition",
        "amount": "fee",
        "basis": "total",
        "cmp": "le",
        "threshold_won": 20,
        "event": "mt1",
    }
    value = {
        "kind": "amount_value",
        "amount": "fee",
        "basis": "total",
        "value_won": 20,
        "event": "mt1",
    }
    for entry, result_ok, condition_ok in [
        (fact, True, True),
        (count, False, True),
        (condition, False, True),
        (value, True, False),
        ({**count, "k": False}, False, False),
        ({**condition, "value_won": 20}, False, False),
    ]:
        assert matches([entry], fields["results"]) is result_ok
        assert matches([entry], fields["conditions"]) is condition_ok


@pytest.mark.parametrize("table", ["events", "predicates", "amount_names"])
def test_duplicate_ids_have_original_index(mt_output, table):
    if table == "amount_names":
        mt_output[table] = [{"id": "materials", "name": "재료비"}]
    mt_output[table].append(mt_output[table][0].copy())
    with pytest.raises(FormatError) as error:
        to_slot_data(mt_output)
    assert error.value.path == f"{table}[1].id"


@pytest.mark.parametrize(
    ("table", "field", "value"),
    [
        ("events", "short_name", " "),
        ("events", "name", 15),
        ("predicates", "statement", None),
        ("events", "surplus", False),
        ("predicates", "id", "Wrong"),
    ],
)
def test_check_header_before_conversion(mt_output, table, field, value):
    mt_output[table][0][field] = value
    with pytest.raises(FormatError) as error:
        to_slot_data(mt_output)
    assert error.value.path == f"{table}[0].{field}"


def test_fixed_examples_are_valid_and_distinct_from_evaluation(mt_dialogue):
    cases_path = Path(__file__).resolve().parents[1] / "experiments" / "llm-first-test" / "cases.py"
    evaluation = {m.text for m in mt_dialogue.messages}
    for case in runpy.run_path(str(cases_path))["CASES"]:
        evaluation.update(text for _, _, text in case["msgs"])
    prompt = make_prompt(mt_dialogue)
    for i, (dialogue, output) in enumerate(prompt_examples()):
        example_input = json.loads(prompt[1 + 2 * i]["content"])
        assert [v["text"] for v in example_input["messages"]] == [m.text for m in dialogue.messages]
        assert evaluation.isdisjoint(m.text for m in dialogue.messages)
        raw = prompt[2 + 2 * i]["content"]
        assert json.loads(raw) == output
        assert matches(output, make_output_schema(dialogue))
        _, _, case = validate_output(raw, dialogue)
        if i == 0:
            assert [p.id for p in case.premises] == ["m2.s1", "m3.s1", "m4.s1"]
            assert case.premises[-1].replaces == "m2.s1"
        else:
            assert case.premises[0].hearsay
            assert len(case.premises) == 2
            assert [h.message for h in case.held] == ["m3"]
