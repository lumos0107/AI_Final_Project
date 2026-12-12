import json

import pytest

from src.dialogue.db import InputError
from src.dialogue.readers import SCHEMA, CallFailure, CompatibleReader, OllamaReader, Request


@pytest.mark.parametrize("api", [True, False])
def test_request_and_reply_in_memory(monkeypatch, api):
    calls = []

    def transport(url, payload, headers):
        calls.append((url, payload, headers))
        if api:
            return {
                "model": "served",
                "choices": [{"finish_reason": "stop", "message": {"content": " { } "}}],
            }
        return {"model": "served", "message": {"content": " { } "}}

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    reader = (
        CompatibleReader("selected", transport=transport)
        if api
        else OllamaReader("selected", transport=transport)
    )
    req = Request({"known_predicates": ["참석"]})
    reply = reader.read(req)
    assert (reply.raw, reply.model) == (" { } ", "served")
    _, payload, _ = calls[0]
    assert "그대로" in payload["messages"][0]["content"]
    assert json.loads(payload["messages"][1]["content"])["known_predicates"] == ["참석"]
    schema = payload["response_format"]["json_schema"]["schema"] if api else payload["format"]
    assert schema == SCHEMA


def test_missing_environment_value(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(InputError, match="환경 변수"):
        CompatibleReader("selected", transport=lambda *_: pytest.fail("전송")).read(Request({}))


@pytest.mark.parametrize("reader_type", [OllamaReader, CompatibleReader])
def test_missing_response_fields_are_call_failures(monkeypatch, reader_type):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    reader = reader_type("test", transport=lambda *_: {})
    with pytest.raises(CallFailure):
        reader.read(Request({}))
