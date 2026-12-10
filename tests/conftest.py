import json
from pathlib import Path

import pytest

from src.extract.dialogue import read_dialogue


@pytest.fixture
def mt_example():
    examples = Path(__file__).resolve().parents[1] / "examples"
    return json.loads((examples / "mt.json").read_text(encoding="utf-8"))


@pytest.fixture
def mt_dialogue():
    examples = Path(__file__).resolve().parents[1] / "examples"
    return read_dialogue(
        (examples / "mt_chat.txt").read_text(encoding="utf-8"),
        json.loads((examples / "mt_people.json").read_text(encoding="utf-8")),
    )


@pytest.fixture
def mt_output(mt_example):
    slots = mt_example["slots"]
    return {
        "origin": "model",
        "events": [
            {**e, "short_name": slots["event_names"][e["id"]]} for e in mt_example["case"]["events"]
        ],
        "predicates": [{"id": key, **value} for key, value in slots["predicates"].items()],
        "amount_names": [
            {"id": key, "name": value} for key, value in slots["amount_names"].items()
        ],
        "target": slots["target"],
        "messages": slots["messages"],
    }
