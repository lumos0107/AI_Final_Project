import io
import json
from urllib.error import URLError

import pytest

from src.extract.client import ModelAttempt, ModelCallError, OllamaClient
from src.extract.fill import FillValidationError, fill_slots, validate_output
from src.extract.prompt import PROMPT_VERSION, prompt_examples
from src.extract.slots import slots_to_json
from src.formula.case import case_to_data
from src.formula.tree import FormatError


class FixedClient:
    def __init__(self, raw):
        self.attempt = ModelAttempt(raw, "fixed", 1.25, {"eval_count": 17})
        self.calls = []

    def call(self, *, messages, schema):
        self.calls.append((messages, schema))
        return self.attempt


def test_fill_whole_conversation_once(mt_output, mt_dialogue, mt_example):
    client = FixedClient(json.dumps(mt_output, ensure_ascii=False))
    result = fill_slots(mt_dialogue, client)
    assert result.attempt is client.attempt
    assert result.prompt_version == PROMPT_VERSION
    assert case_to_data(result.case) == mt_example["case"]
    assert result.case.events == result.events
    assert json.loads(slots_to_json(result.slots)) == {**mt_example["slots"], "origin": "model"}
    [(messages, schema)] = client.calls
    assert schema["properties"]["origin"]["enum"] == ["model"]
    assert messages[-1]["role"] == "user"
    assert json.loads(messages[-1]["content"])["messages"] == mt_example["case"]["messages"]
    repeat = fill_slots(mt_dialogue, FixedClient(client.attempt.raw_text))
    assert slots_to_json(result.slots) == slots_to_json(repeat.slots)


@pytest.mark.parametrize(
    ("stage", "path"),
    [
        ("JSON", "output"),
        ("to_slot_data", "output.origin"),
        ("parse_slots", "slots.messages[1].items[0].results"),
        ("validate_slot_links", "slots.messages[1].items[0].evidence[0].fragments[0]"),
    ],
)
def test_failed_reply_keeps_attempt(mt_output, mt_dialogue, stage, path):
    item = mt_output["messages"][1]["items"][0]
    if stage == "to_slot_data":
        mt_output["origin"] = "manual"
    if stage == "parse_slots":
        item["results"] = []
    if stage == "validate_slot_links":
        item["evidence"][0]["fragments"] = ["원문에 없는 말"]
    raw = " \n {깨진 응답 \t" if stage == "JSON" else json.dumps(mt_output)
    client = FixedClient(raw)
    with pytest.raises(FillValidationError) as error:
        fill_slots(mt_dialogue, client)
    assert len(client.calls) == 1
    assert error.value.attempt == ModelAttempt(raw, "fixed", 1.25, {"eval_count": 17})
    assert error.value.error.path == path
    assert isinstance(error.value.__cause__, FormatError)


def test_pure_cancellation_reported_at_build():
    (dialogue, output), _ = prompt_examples()
    corrected = output["messages"][-1]["items"][0]
    corrected.update(status="correction_only", results=[])
    with pytest.raises(FormatError, match="순수 취소 미지원") as error:
        validate_output(json.dumps(output), dialogue)
    assert error.value.path == "slots.messages[3].items[0].status"
    assert error.value.__notes__ == ["build_case"]


def test_ollama_request_and_raw_content(monkeypatch, mt_dialogue):
    seen = []
    raw = " \n아직 JSON이 아닌 응답\t"

    def reply(req, *, timeout):
        seen.append(json.loads(req.data))
        assert req.full_url == "http://localhost:11434/api/chat"
        assert req.get_method() == "POST"
        assert timeout > 0
        return io.BytesIO(
            json.dumps(
                {
                    "model": "local",
                    "message": {"content": raw},
                    "prompt_eval_count": 23,
                    "eval_count": 4,
                }
            ).encode("utf-8")
        )

    monkeypatch.setattr("src.extract.client.request.urlopen", reply)
    with pytest.raises(FillValidationError) as error:
        fill_slots(mt_dialogue, OllamaClient())
    [body] = seen
    assert body["model"] == "qwen2.5:7b"
    assert body["stream"] is False
    assert body["options"]["temperature"] == 0
    assert body["format"]["type"] == "object"
    assert body["messages"][-1]["role"] == "user"
    attempt = error.value.attempt
    assert (attempt.model_id, attempt.raw_text, attempt.usage) == (
        "local",
        raw,
        {"prompt_eval_count": 23, "eval_count": 4},
    )
    assert attempt.elapsed_seconds >= 0


@pytest.mark.parametrize("failure", ["connect", "no-content"])
def test_call_failure_is_distinct(monkeypatch, mt_dialogue, failure):
    def fail(req, *, timeout):
        if failure == "connect":
            raise URLError("연결 실패")
        return io.BytesIO(b'{"error":"no model"}')

    monkeypatch.setattr("src.extract.client.request.urlopen", fail)
    with pytest.raises(ModelCallError):
        fill_slots(mt_dialogue, OllamaClient())


@pytest.mark.parametrize("bad", ['true, "hearsay": false', "NaN", "Infinity", "-Infinity"])
def test_invalid_json_members(mt_dialogue, mt_output, bad):
    raw = json.dumps(mt_output).replace('"hearsay": false', '"hearsay": ' + bad, 1)
    with pytest.raises(FormatError) as exc:
        validate_output(raw, mt_dialogue)
    assert exc.value.path == "output"


@pytest.mark.parametrize(
    ("model", "usage"), [(" ", {}), (None, {}), ("x", {"eval_count": -1}), ("x", {"n": True})]
)
def test_attempt_metadata(model, usage):
    with pytest.raises(ModelCallError):
        ModelAttempt("{}", model, 0, usage)


def test_long_item_suffix_reports_id(mt_dialogue, mt_output):
    mt_output["messages"][1]["items"][0]["id"] = "m2.s" + "1" * 4301
    with pytest.raises(FormatError) as exc:
        validate_output(json.dumps(mt_output), mt_dialogue)
    assert exc.value.path == "slots.messages[1].items[0].id"


def test_ollama_http_error_body_read_failure(unreadable_http_error, caplog, capsys):
    with pytest.raises(ModelCallError) as exc:
        OllamaClient().call(messages=[], schema={})
    assert str(exc.value) == "Ollama HTTP 502: 오류 본문을 읽지 못했습니다"
    captured = capsys.readouterr()
    assert unreadable_http_error not in str(exc.value) + caplog.text + captured.out + captured.err
