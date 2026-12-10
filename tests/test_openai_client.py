import json
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from uuid import uuid4

import pytest

from src.extract import openai_client
from src.extract.client import ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.model_output import make_output_schema
from src.extract.openai_client import OpenAIClient
from src.extract.prompt import make_prompt
from src.extract.retry import run_slot_filling
from src.extract.snapshot import save_snapshot

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def check_strict_schema(node, path="$"):
    # https://developers.openai.com/api/docs/guides/structured-outputs#supported-schemas
    # 이 프로젝트에서 쓰는 공식 지원 키워드만 허용하고, 새 키워드는 먼저 검토한다.
    allowed = {"type", "properties", "required", "additionalProperties", "enum", "items", "anyOf"}
    assert isinstance(node, dict), path
    assert not (node.keys() - allowed), (path, node.keys() - allowed)
    if path == "$":
        assert node.get("type") == "object" and "anyOf" not in node, path
    types = node.get("type", [])
    types = types if isinstance(types, list) else [types]
    assert types or node.get("anyOf"), path
    assert set(types) <= {"object", "array", "string", "integer", "number", "boolean", "null"}, path
    if "object" in types:
        assert node.get("additionalProperties") is False, path
        props = node["properties"]
        assert sorted(node["required"]) == sorted(props), path
        for name, child in props.items():
            check_strict_schema(child, f"{path}.{name}")
    if "array" in types:
        check_strict_schema(node["items"], f"{path}.items")
    for i, option in enumerate(node.get("anyOf", [])):
        check_strict_schema(option, f"{path}.anyOf[{i}]")


@pytest.mark.parametrize("case_id", ["d05", "d06", "fee", "shipping", "count"])
def test_dialogue_schema_obeys_strict_rules(case_id):
    case = json.loads((EXAMPLES / "regression" / f"{case_id}.json").read_text(encoding="utf-8"))
    dialogue = read_dialogue(case["chat_text"], {"people": case["people"]})
    check_strict_schema(make_output_schema(dialogue))


@pytest.mark.parametrize(
    "invalid",
    [
        {"type": "array", "items": {"type": "string"}},
        {
            "type": "object",
            "anyOf": [{"type": "string"}],
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        {"type": "object", "properties": {}, "required": [], "additionalProperties": True},
        {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": [],
            "additionalProperties": False,
        },
        {
            "type": "object",
            "properties": {
                "a": {"type": "array", "items": {"anyOf": [{"type": "string", "not": {}}]}}
            },
            "required": ["a"],
            "additionalProperties": False,
        },
    ],
)
def test_strict_checker_rejects_invalid_schemas(invalid):
    with pytest.raises(AssertionError):
        check_strict_schema(invalid)


@pytest.fixture
def credential(monkeypatch):
    value = "fixture-" + uuid4().hex
    monkeypatch.setattr(openai_client, "_read_api_key", lambda _: value)
    return value


def response_body(raw):
    return {
        "status": "completed",
        "model": "test-returned",
        "output": [
            {"type": "reasoning"},
            {
                "type": "message",
                "role": "assistant",
                "content": [{"type": "output_text", "text": raw}],
            },
        ],
        "usage": {"input_tokens": 24, "output_tokens": 0, "total_tokens": 24},
    }


def fake_http(monkeypatch, payload):
    calls = []

    def send(req, *, timeout):
        calls.append(req)
        if isinstance(payload, Exception):
            raise payload
        return BytesIO(payload if isinstance(payload, bytes) else json.dumps(payload).encode())

    monkeypatch.setattr(openai_client.request, "urlopen", send)
    return calls


def test_request_model_schema_and_usage(monkeypatch, credential, mt_dialogue, mt_output):
    raw = " \n" + json.dumps(mt_output, ensure_ascii=False) + "\t"
    calls = fake_http(monkeypatch, response_body(raw))
    run = run_slot_filling(mt_dialogue, OpenAIClient("test-requested"))
    assert run.case is not None and run.failure is None
    (req,) = calls
    assert req.full_url == "https://api.openai.com/v1/responses" and req.get_method() == "POST"
    assert req.get_header("Authorization") == "Bearer " + credential
    assert credential not in req.data.decode("utf-8") and credential not in repr(run)
    body = json.loads(req.data)
    assert body["model"] == "test-requested" and body["store"] is False
    assert body["input"] == make_prompt(mt_dialogue)
    assert body["text"]["format"] == {
        "type": "json_schema",
        "name": "slots",
        "strict": True,
        "schema": make_output_schema(mt_dialogue),
    }
    (attempt,) = run.attempts
    assert attempt.model_id == "test-returned" and attempt.raw_text == raw
    assert (
        attempt.usage == {"input_tokens": 24, "output_tokens": 0} and attempt.elapsed_seconds >= 0
    )


@pytest.mark.parametrize("contents", [None, "# 설정\nOTHER=unused", "OPENAI_API_KEY=  "])
def test_missing_key_stops_before_transport(monkeypatch, tmp_path, contents):
    path = tmp_path / ".env"
    if contents is not None:
        path.write_text(contents, encoding="utf-8")
    monkeypatch.setattr(openai_client, "_ENV_PATH", path)
    monkeypatch.setenv("OPENAI_API_KEY", "ignored-test-environment")
    calls = fake_http(monkeypatch, {})
    with pytest.raises(ModelCallError, match=r"\.env.*OPENAI_API_KEY"):
        OpenAIClient("test").call(messages=[], schema={})
    assert not calls


def test_key_is_only_read_during_call(monkeypatch):
    reads = []
    marker = uuid4().hex

    def read(path, *, encoding):
        reads.append(path)
        return f"# 소개\nOPENAI_API_KEY = '{marker}'\n"

    monkeypatch.setattr(Path, "read_text", read)
    fake_http(monkeypatch, response_body("{}"))
    client = OpenAIClient("test")
    assert not reads and marker not in repr(client)
    client.call(messages=[], schema={})
    assert reads == [EXAMPLES.parent / ".env"]


@pytest.mark.parametrize("status", [401, 429])
def test_http_failure_excludes_secrets(
    monkeypatch, credential, tmp_path, mt_dialogue, capsys, status
):
    error = HTTPError("unused", status, credential, {}, BytesIO(credential.encode()))
    fake_http(monkeypatch, error)
    run = run_slot_filling(mt_dialogue, OpenAIClient("test"))
    assert run.failure.reason == f"OpenAI HTTP {status}" and len(run.attempts) == 1
    assert run.attempts[0].raw_text is None
    people = json.loads((EXAMPLES / "mt_people.json").read_text(encoding="utf-8"))
    path = tmp_path / "failure.json"
    save_snapshot(
        path,
        case_id="mt",
        chat_text=(EXAMPLES / "mt_chat.txt").read_text(encoding="utf-8"),
        people_data=people,
        result=run,
    )
    out, err = capsys.readouterr()
    assert credential not in path.read_text(encoding="utf-8") + repr(run) + out + err


@pytest.mark.parametrize(
    ("usage", "expected"), [(None, {}), ({}, {}), ({"input_tokens": 0}, {"input_tokens": 0})]
)
def test_available_usage_only(monkeypatch, credential, usage, expected):
    payload = response_body("{}")
    if usage is None:
        del payload["usage"]
    else:
        payload["usage"] = usage
    fake_http(monkeypatch, payload)
    assert OpenAIClient("test").call(messages=[], schema={}).usage == expected


@pytest.mark.parametrize(
    ("bad", "reason"),
    [
        ("request", "연결"),
        ("json", "JSON"),
        ("incomplete", "완료"),
        ("refusal", "거절"),
        ("missing", "글자"),
        ("usage", "토큰"),
        ("echo", "인증 정보"),
    ],
)
def test_abnormal_reply(monkeypatch, credential, bad, reason):
    payload = response_body("{}")
    if bad == "request":
        payload = URLError(credential)
    elif bad == "json":
        payload = b"{"
    elif bad == "incomplete":
        payload["status"] = "incomplete"
    elif bad == "refusal":
        payload["output"][-1]["content"] = [{"type": "refusal", "refusal": credential}]
    elif bad == "missing":
        payload["output"] = []
    elif bad == "echo":
        payload = response_body(credential)
    else:
        payload["usage"]["output_tokens"] = -1
    fake_http(monkeypatch, payload)
    with pytest.raises(ModelCallError, match=reason) as caught:
        OpenAIClient("test").call(messages=[], schema={})
    assert credential not in str(caught.value)
