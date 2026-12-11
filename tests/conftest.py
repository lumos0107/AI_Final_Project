import json
from copy import deepcopy
from pathlib import Path

import pytest

from src.extract.client import ModelAttempt, ModelCallError
from src.extract.dialogue import read_dialogue


class ScriptedClient:
    model = "test-model"

    def __init__(self, *replies):
        self.replies = iter(replies)
        self.calls = []

    def call(self, *, messages, schema):
        self.calls.append((messages, schema))
        reply = next(self.replies)
        if isinstance(reply, ModelCallError):
            raise reply
        raw = reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
        return ModelAttempt(raw, self.model, 0.5, {"eval_count": 12})


@pytest.fixture
def scripted_client():
    return ScriptedClient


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


@pytest.fixture
def case_response():
    """회귀 사례를 읽고 가짜 클라이언트에 넘길 독립된 응답을 만든다."""

    def load(case_id):
        folder = Path(__file__).resolve().parents[1] / "examples" / "regression"
        data = json.loads((folder / f"{case_id}.json").read_text(encoding="utf-8"))
        dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
        slots = deepcopy(data["slots"])
        output = {
            "origin": "model",
            "target": slots["target"],
            "messages": slots["messages"],
            "predicates": [dict(id=k, **v) for k, v in slots["predicates"].items()],
            "amount_names": [dict(id=k, name=v) for k, v in slots["amount_names"].items()],
            "events": [dict(**e, short_name=slots["event_names"][e["id"]]) for e in data["events"]],
        }
        return data, dialogue, output

    return load
