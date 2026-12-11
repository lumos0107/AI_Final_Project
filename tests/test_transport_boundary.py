import json
from contextlib import closing
from copy import deepcopy

import pytest
from test_dialogue_pipeline import mt_messages, mt_reads

from src.dialogue.db import InputError, create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import CallFailure, CompatibleReader, FakeReader, OllamaReader, Request
from src.dialogue.replay import replay_messages
from src.dialogue.session import load_session


def test_session_rejects_role_collision_before_processing(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(
        json.dumps(
            dict(
                dialogue_id="s",
                messages=[dict(speaker="봄", role=r, text="내용") for r in ("human", "tool")],
            )
        ),
        encoding="utf8",
    )
    with pytest.raises(InputError):
        load_session(path)


@pytest.mark.parametrize("adapter", [OllamaReader, CompatibleReader])
def test_transport_exception_is_a_call_failure(monkeypatch, adapter):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")

    def interrupted(*args):
        raise RuntimeError("시험 중단")

    with pytest.raises(CallFailure):
        adapter("test", transport=interrupted).read(Request({}))


def test_truncated_reply_is_recorded_then_retried(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    replies = iter([("length", '{"items":['), ("stop", json.dumps(mt_reads()[0]))])

    def transport(*args):
        finish, content = next(replies)
        return {
            "model": "served",
            "choices": [{"finish_reason": finish, "message": {"content": content}}],
        }

    with closing(create_dialogue(tmp_path / "d", "sample")) as db:
        row = append_message(
            db, **mt_messages()[0], reader=CompatibleReader("asked", transport=transport)
        )
        assert row["status"] == "processed"
        assert db.execute(
            "SELECT raw_text,response_model FROM llm_calls WHERE attempt=1"
        ).fetchone()[:] == ('{"items":[', "served")


def test_complete_truncated_response_preserves_missing_quote_on_retry(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    kept = mt_reads()[0]
    kept["items"][0]["evidence"][0]["quote"] = "갈 사람?"
    other = deepcopy(kept["items"][0])
    other["evidence"] = [dict(message="m1", quote="다른 질문?")]
    first = dict(kept, items=[*kept["items"], other])
    replies = iter([("length", first), ("stop", kept)])

    def transport(*args):
        finish, raw = next(replies)
        return {
            "model": "served",
            "choices": [{"finish_reason": finish, "message": {"content": json.dumps(raw)}}],
        }

    with closing(create_dialogue(tmp_path / "d", "sample")) as db:
        message = dict(speaker="민수", text=mt_messages()[0]["text"] + " 다른 질문?")
        row = append_message(db, **message, reader=CompatibleReader("asked", transport=transport))
        with closing(create_dialogue(tmp_path / "copy", "sample")) as replay:
            assert list(replay_messages(db, replay, [message])) == [row]
        assert [q["quote"] for h in row["read"]["holds"] for q in h.get("evidence", [])] == [
            "다른 질문?"
        ]


def test_only_generation_options_are_recorded(tmp_path):
    reader = FakeReader([mt_reads()[0]])
    reader.options = {"temperature": 0, "api_key": "fixture", "unrelated": "other"}
    with closing(create_dialogue(tmp_path / "d", "sample")) as db:
        append_message(db, **mt_messages()[0], reader=reader)
        assert json.loads(db.execute("SELECT options FROM llm_calls").fetchone()[0]) == {
            "temperature": 0
        }


def test_remote_plaintext_endpoint_rejected_before_transport(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    with pytest.raises(InputError):
        CompatibleReader(
            "test", "http://remote.invalid/v1", transport=lambda *_: pytest.fail("전송")
        ).read(Request({}))
