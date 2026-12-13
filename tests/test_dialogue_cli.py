import json
import sqlite3
import subprocess
import sys
from contextlib import closing

import pytest

from src.dialogue.__main__ import main, parser
from src.dialogue.db import open_dialogue
from src.dialogue.readers import ROOT
from src.dialogue.session import load_session

MT = ROOT.parents[1] / "examples/mt.json"


def test_cli_writes_utf8_on_cp949_streams(tmp_path, monkeypatch):
    dialogue = json.loads((ROOT.parents[1] / "examples/demo/mt.json").read_text(encoding="utf-8"))
    reads = json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf-8"))
    dialogue["messages"][-1]["text"] += "😢"
    reads[-1]["items"][0]["evidence"][0]["quote"] = dialogue["messages"][-1]["text"]
    session, responses, db = tmp_path / "session.json", tmp_path / "reads.json", tmp_path / "db"
    session.write_text(json.dumps(dialogue, ensure_ascii=False), encoding="utf-8")
    responses.write_text(json.dumps(reads, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setenv("PYTHONIOENCODING", "cp949")
    command = [sys.executable, "-m", "src.dialogue", str(session), "--db", str(db)]
    result = subprocess.run(
        [*command, "--model", "fake", "--responses", str(responses)], capture_output=True
    )
    assert result.returncode == 0, result.stderr
    lines = result.stdout.decode("utf-8").splitlines()
    assert len(lines) == 5
    assert "😢" in json.loads(lines[-1])["read"]["items"][0]["evidence"][0]["quote"]
    assert db.is_file() and not (tmp_path / "db.partial").exists()

    error = subprocess.run([*command, "--model", "replay"], capture_output=True)
    assert error.returncode == 2
    assert "입력 오류" in error.stderr.decode("utf-8")


@pytest.mark.parametrize("model", ["fake", "replay", "ollama", "openai"])
def test_model_options(model):
    assert parser().parse_args(["input", "--db", "out", "--model", model]).model == model
    assert parser().parse_args(["input", "--db", "out"]).model == "fake"


def test_mt_default_and_replay_in_temporary_files(tmp_path, capsys, monkeypatch):
    def forbidden(*args):
        pytest.fail("실제 전송")

    monkeypatch.setattr("socket.socket.connect", forbidden)
    first, second = tmp_path / "첫 DB", tmp_path / "다음 DB"
    assert main([str(MT), "--db", str(first)]) == 0
    output = capsys.readouterr().out
    rows = [json.loads(line) for line in output.splitlines()]
    assert [r["message"] for r in rows] == ["m1", "m2", "m3", "m4", "m5"]
    assert [r["read"]["items"][0]["kind"] for r in rows] == ["no_proposition", *(["claim"] * 4)]
    assert rows[0]["result"]["sentences"][0]["status"] == "no_proposition"
    assert rows[1]["result"]["sentences"][0]["formula"]["op"] == "imp"
    assert main([str(MT), "--db", str(second), "--model", "replay", "--records", str(first)]) == 0
    assert capsys.readouterr().out == output
    assert main([str(MT), "--db", str(first)]) == 2


def test_session_roles_and_text(tmp_path):
    rows = [
        dict(speaker="질문자", text="  확인해 줘\n다음 줄"),
        dict(speaker="답변자", role="llm", text="답변"),
        dict(speaker="조회", role="tool", text="결과"),
    ]
    path = tmp_path / "session.json"
    path.write_text(json.dumps(dict(dialogue_id="work", messages=rows)), encoding="utf-8")
    _, msgs = load_session(path)
    assert msgs[0]["text"] == rows[0]["text"] and [m["role"] for m in msgs] == [
        "human",
        "llm",
        "tool",
    ]
    reads = []
    for i, m in enumerate(msgs, 1):
        key = f"p{i}"
        reads.append(
            dict(
                new_entities=dict(people=[], events=[], external=[], targets=[]),
                revisions=[],
                items=[
                    dict(
                        kind="no_proposition",
                        reason="other",
                        speaker=key,
                        source=key,
                        evidence=[dict(message=f"m{i}", quote=m["text"])],
                        hearsay=False,
                        fills=[],
                        conditions=[],
                        condition_join=None,
                        condition_kind=None,
                        results=[],
                        result_join=None,
                        relation=None,
                    )
                ],
            )
        )
    fixture = tmp_path / "reads.json"
    fixture.write_text(json.dumps(reads), encoding="utf-8")
    assert main([str(path), "--db", str(tmp_path / "d"), "--responses", str(fixture)]) == 0
    with closing(open_dialogue(tmp_path / "d")) as db:
        assert [r[0] for r in db.execute("SELECT role FROM participants ORDER BY rowid")] == [
            "human",
            "llm",
            "tool",
        ]
        assert [r[0] for r in db.execute("SELECT text FROM messages ORDER BY seq")] == [
            m["text"] for m in rows
        ]


def test_cli_replay_different_input_leaves_no_file(tmp_path):
    src = tmp_path / "a"
    assert main([str(MT), "--db", str(src)]) == 0
    src_key, msgs = load_session(MT)
    msgs[-1]["text"] += "!"
    path = tmp_path / "changed.json"
    path.write_text(json.dumps(dict(dialogue_id=src_key, messages=msgs)), encoding="utf-8")
    dest = tmp_path / "b"
    assert main([str(path), "--db", str(dest), "--model", "replay", "--records", str(src)]) == 2
    assert not dest.exists()


@pytest.mark.parametrize("issue", ["duplicate", "surrogate"])
def test_object_response_file_preserves_original_text(tmp_path, issue):
    _, messages = load_session(MT)
    msg = tmp_path / "session.json"
    msg.write_text(
        json.dumps({"dialogue_id": "sample", "messages": messages[:1]}), encoding="utf-8"
    )
    good = json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf-8"))[0]
    original = json.dumps(good, indent=2)
    if issue == "duplicate":
        bad = original.replace('"kind":', '"kind":"held", "kind":', 1)
    else:
        good["new_entities"]["events"][0]["name"] = "\ud800"
        bad = json.dumps(good, indent=2)
    path, dest = tmp_path / "reads.json", tmp_path / "dialogue"
    path.write_text("[\n" + bad + ",\n" + original + "\n]", encoding="utf-8")
    assert main([str(msg), "--db", str(dest), "--responses", str(path)]) == 0
    with closing(open_dialogue(dest)) as db:
        calls = list(db.execute("SELECT raw_text,errors FROM llm_calls ORDER BY attempt"))
        assert [call[0] for call in calls] == [bad, original]
        assert json.loads(calls[0][1]) and not json.loads(calls[1][1])


@pytest.mark.parametrize("storage_error", [False, True])
def test_failed_session_keeps_committed_prefix(tmp_path, monkeypatch, capsys, storage_error):
    from src.dialogue import __main__ as cli

    replies = json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf-8"))
    responses, dest = tmp_path / "responses", tmp_path / "session.db"
    responses.write_text(json.dumps(replies[:1]), encoding="utf-8")
    if storage_error:
        append = cli.append_message

        def stop(db, **kwargs):
            if db.execute("SELECT last_seq FROM dialogue_info").fetchone()[0] == 1:
                raise sqlite3.OperationalError("저장 중단")
            return append(db, **kwargs)

        monkeypatch.setattr(cli, "append_message", stop)
    assert main([str(MT), "--db", str(dest), "--responses", str(responses)]) == 2
    detail = capsys.readouterr().err
    assert "m2" in detail and ".partial" in detail
    assert ("DB 오류" if storage_error else "입력 오류") in detail
    assert not dest.exists()
    with closing(open_dialogue(tmp_path / "session.db.partial", readonly=True)) as db:
        assert db.execute("SELECT last_seq FROM dialogue_info").fetchone()[0] == 1
        assert [r[0] for r in db.execute("SELECT message_id FROM llm_calls")] == ["m1"]
