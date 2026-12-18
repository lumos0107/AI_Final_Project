import json
from contextlib import closing
from io import BytesIO
from urllib.error import HTTPError

import pytest
from test_dialogue_replay import contents
from test_sentence_structure import empty_read, entry, put

from src.dialogue.__main__ import main
from src.dialogue.db import open_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import CompatibleReader, FakeReader, OllamaReader


def check_failure(db, before, row, code, reason):
    assert row["status"] == "failed" and row["read"] is None
    assert row["failure"] == {"code": code, "reason": reason}
    message = db.execute("SELECT * FROM messages WHERE id='m2'").fetchone()
    assert (message["status"], message["failure_code"], message["failure_reason"]) == (
        "failed",
        code,
        reason,
    )
    assert message["speaker_id"] is None
    after = contents(db)
    assert after["dialogue_info"][0][-1] == 2
    for table in ("messages", "llm_calls"):
        assert after[table][:-1] == before[table]
    for table in before.keys() - {"dialogue_info", "messages", "llm_calls"}:
        assert after[table] == before[table]
    (call,) = db.execute("SELECT * FROM llm_calls WHERE message_id='m2'")
    assert call["attempt"] == 1
    if code == "call":
        assert call["call_error"] == reason and call["raw_text"] is None
    else:
        assert call["call_error"] is None and call["raw_text"]


def test_inferred_role_mismatch_keeps_only_message_and_call(db):
    text = "안내자가 신청한대"
    item = entry(1, text)
    item.update(hearsay=True, source="@p1")
    item["results"][0]["subject"] = "@p1"
    first = empty_read([item])
    first["new_entities"]["people"] = [
        dict(ref="@p1", name="안내자", role="human", aliases=[], evidence=item["evidence"])
    ]
    put(db, "가", text, first)
    before = contents(db)
    reader = FakeReader([empty_read([entry(2, "신청했어", speaker="p2")])])
    row = append_message(db, "안내자", "신청했어", role="tool", reader=reader)
    check_failure(
        db, before, row, "speaker", "앞 발언에서 추정한 역할과 현재 화자의 역할이 다릅니다"
    )


@pytest.mark.parametrize(
    ("envelope", "reason"),
    [
        (dict(message=dict(content=None), model="fixture"), "응답 원문과 모델 ID가 필요합니다"),
        (
            dict(choices=[dict(finish_reason="stop", message={"refusal": "거절"})]),
            "모델이 완성한 응답을 반환하지 않았습니다",
        ),
    ],
)
def test_unusable_model_reply_does_not_register_speaker(db, monkeypatch, envelope, reason):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    put(db, "가", "신청", empty_read([entry(1, "신청")]))
    before = contents(db)
    adapter = CompatibleReader if "choices" in envelope else OllamaReader
    reader = adapter("fixture", transport=lambda *_: envelope)
    row = append_message(db, "나", "나도", reader=reader)
    check_failure(db, before, row, "call", reason)


class UnreadableBody(BytesIO):
    def read(self, *args):
        raise OSError("본문 없음")


@pytest.mark.parametrize(
    ("endpoint", "body", "detail"),
    [
        ("http://localhost", b'{"message":', ""),
        ("http://127.0.0.1", b'{"error": {"message": null}}', ""),
        ("http://localhost", b'["private"]', ""),
        ("http://localhost", b"try later", " try later"),
        ("http://localhost", None, ""),
    ],
)
def test_http_failure_records_only_readable_reason(db, monkeypatch, endpoint, body, detail):
    def unavailable(*args, **kwargs):
        stream = BytesIO(body) if body is not None else UnreadableBody()
        raise HTTPError(endpoint, 503, "unavailable", {}, stream)

    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    monkeypatch.setattr("src.dialogue.readers.request.urlopen", unavailable)
    put(db, "가", "신청", empty_read([entry(1, "신청")]))
    before = contents(db)
    row = append_message(db, "나", "나도", reader=CompatibleReader("fixture", endpoint))
    check_failure(db, before, row, "call", "HTTPError HTTP 503" + detail)


@pytest.mark.parametrize("model", ["ollama", "openai"])
def test_cli_records_unreadable_server_reply(tmp_path, monkeypatch, capsys, model):
    def unreadable(*args, **kwargs):
        return BytesIO(b"not json")

    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    monkeypatch.setattr("src.dialogue.readers.request.urlopen", unreadable)
    path, dest = tmp_path / "session", tmp_path / "output"
    session = dict(dialogue_id="d", messages=[dict(speaker="가", text="신청")])
    path.write_text(json.dumps(session), encoding="utf-8")
    args = [str(path), "--db", str(dest), "--model", model, "--model-id", "fixture"]
    assert main(args) == 1
    row = json.loads(capsys.readouterr().out)
    reason = "모델 서버 응답을 읽을 수 없습니다 (JSONDecodeError)"
    assert row["status"] == "failed" and row["failure"] == dict(code="call", reason=reason)
    with closing(open_dialogue(dest, readonly=True)) as saved:
        tables = contents(saved)
        assert all(
            not tables[t] for t in tables.keys() - {"dialogue_info", "messages", "llm_calls"}
        )
        assert len(tables["messages"]) == len(tables["llm_calls"]) == 1
        assert saved.execute("SELECT failure_reason FROM messages").fetchone()[0] == reason
        assert saved.execute("SELECT call_error FROM llm_calls").fetchone()[0] == reason
