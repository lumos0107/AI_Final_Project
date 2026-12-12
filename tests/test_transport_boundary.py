import json
from contextlib import closing
from copy import deepcopy
from io import BytesIO
from urllib.error import HTTPError

import pytest
from test_dialogue_pipeline import mt_messages, mt_reads

from src.dialogue.__main__ import main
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
        stored = db.execute("SELECT options,request_hash FROM llm_calls").fetchone()
        assert json.loads(stored[0]) == {"temperature": 0, "omitted_keys": ["api_key", "unrelated"]}
        with closing(create_dialogue(tmp_path / "copy", "sample")) as copied:
            list(replay_messages(db, copied, mt_messages()[:1]))
            assert copied.execute("SELECT options,request_hash FROM llm_calls").fetchone() == stored
        assert stored[1] == reader.requests[0].digest()


def test_remote_plaintext_endpoint_rejected_before_transport(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    with pytest.raises(InputError):
        CompatibleReader(
            "test", "http://remote.invalid/v1", transport=lambda *_: pytest.fail("전송")
        ).read(Request({}))


def test_local_reader_retries_complete_but_truncated_json(tmp_path):
    replies = iter(("length", "stop"))
    raw = json.dumps(mt_reads()[0])

    def transport(*args):
        return dict(message={"content": raw}, model="fixture", done_reason=next(replies))

    with (
        closing(create_dialogue(tmp_path / "d", "d")) as db,
        closing(create_dialogue(tmp_path / "copy", "d")) as copy,
    ):
        msg = mt_messages()[0]
        row = append_message(db, **msg, reader=OllamaReader("fixture", transport=transport))
        errors = [
            json.loads(r[0]) for r in db.execute("SELECT errors FROM llm_calls ORDER BY attempt")
        ]
        assert (
            len(errors) == 2 and errors[0][0]["path"] == "response.finish_reason" and not errors[1]
        )
        assert list(replay_messages(db, copy, [msg])) == [row]


@pytest.mark.parametrize(
    "endpoint", [None, "http://remote.invalid/", "https://", "https://example.invalid:bad"]
)
def test_model_configuration_precedes_empty_session(tmp_path, monkeypatch, capsys, endpoint):
    path, db = tmp_path / "session", tmp_path / "db"
    path.write_text(json.dumps(dict(dialogue_id="d", messages=[])), encoding="utf-8")
    args = [str(path), "--db", str(db), "--model", "openai", "--model-id", "fixture"]
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    if endpoint is not None:
        monkeypatch.setenv("OPENAI_API_KEY", "fixture")
        args += ["--endpoint", endpoint]
    assert main(args) == 2
    assert "입력 오류" in capsys.readouterr().err and not db.exists()


def test_call_error_keeps_safe_http_excerpt(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture-credential")

    def unavailable(*args, **kwargs):
        body = (
            b'{"message":"try later","token":"sample-private","detail":"Bearer fixture-credential"}'
        )
        raise HTTPError("https://example.invalid", 503, "unavailable", {}, BytesIO(body))

    monkeypatch.setattr("src.dialogue.readers.request.urlopen", unavailable)
    with closing(create_dialogue(tmp_path / "db", "d")) as db:
        append_message(db, **mt_messages()[0], reader=CompatibleReader("fixture"))
        reason = db.execute("SELECT call_error FROM llm_calls").fetchone()[0]
        assert all(piece in reason for piece in ("HTTPError", "503", "try later"))
        assert "sample-private" not in reason and "fixture-credential" not in reason
