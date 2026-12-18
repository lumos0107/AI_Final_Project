import json
import sqlite3
import subprocess
import sys
from contextlib import closing

import pytest
from test_dialogue_replay import contents
from test_sentence_structure import empty_read, entry, put

from src.dialogue.__main__ import main
from src.dialogue.db import InputError, create_dialogue, open_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.replay import ReplayReader
from src.dialogue.session import load_session
from src.formula.tree import FormatError


def session(*messages):
    return dict(dialogue_id="d", messages=list(messages))


MESSAGE = dict(speaker="가", text="신청할게")


def write_session(tmp_path, data):
    path = tmp_path / "session.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("data", "error", "reason"),
    [
        ([], InputError, "대화 객체"),
        (
            {"case_id": "d", "case": {"people": [], "messages": [{"said_by": "p9"}]}},
            InputError,
            "사례의 화자와 메시지",
        ),
        (dict(dialogue_id=" ", messages=[]), InputError, "대화 ID와 메시지 배열"),
        (dict(dialogue_id="d", messages={}), InputError, "대화 ID와 메시지 배열"),
        (session("신청할게"), FormatError, "객체가 필요"),
        (session(dict(MESSAGE, text=" ")), InputError, "화자와 원문"),
        (session(dict(MESSAGE, role="observer")), InputError, "알 수 없는 역할"),
        (session(MESSAGE, dict(MESSAGE, role="tool")), InputError, "같은 화자의 역할"),
    ],
)
def test_bad_session_leaves_existing_dialogue_intact(db, tmp_path, data, error, reason):
    put(db, "가", MESSAGE["text"], empty_read([entry(1, MESSAGE["text"])]))
    before = contents(db)
    path = write_session(tmp_path, data)
    with pytest.raises(error, match=reason):
        load_session(path)
    assert contents(db) == before
    # 명령줄에서도 대화 파일 검사 뒤에만 출력 DB를 만든다.
    dest = tmp_path / "output"
    result = subprocess.run(
        [sys.executable, "-m", "src.dialogue", path, "--db", dest],
        capture_output=True,
        encoding="utf-8",
    )
    assert result.returncode == 2 and not result.stdout
    assert "입력 오류" in result.stderr and reason in result.stderr
    assert not list(tmp_path.glob("output*"))


@pytest.mark.parametrize(
    ("args", "reason"),
    [
        ([], "--responses로 가짜 응답"),
        (["--model", "ollama"], "--model-id가 필요"),
        (["--model", "replay"], "--records는 기록 재생"),
        (["--records", "other"], "--records는 기록 재생"),
        (["--endpoint", "http://localhost"], "모델 종류와 선택한 옵션"),
        (["--model-id", "fixture"], "모델 ID를 지정하지"),
    ],
)
def test_cli_rejects_options_before_creating_db(tmp_path, capsys, args, reason):
    path = write_session(tmp_path, session(MESSAGE))
    assert main([str(path), "--db", str(tmp_path / "output"), *args]) == 2
    detail = capsys.readouterr().err
    assert "입력 오류" in detail and reason in detail
    assert not list(tmp_path.glob("output*"))


@pytest.mark.parametrize(
    ("messages", "raw", "reason", "partial"),
    [
        ([MESSAGE], "{}", "가짜 응답 배열", False),
        ([MESSAGE], "[{} {}]", "쉼표가 필요", False),
        ([MESSAGE], "[]", "가짜 모델의 응답이 부족", True),
        ([], "[{}]", "사용하지 않은 가짜 응답", True),
    ],
)
def test_invalid_response_file_preserves_existing_partial(
    db, tmp_path, capsys, messages, raw, reason, partial
):
    path = write_session(tmp_path, session(*messages))
    responses = tmp_path / "reads"
    responses.write_text(raw, encoding="utf-8")
    dest = tmp_path / "out"
    previous = tmp_path / "out.partial"
    previous.write_bytes(b"previous")
    assert main([str(path), "--db", str(dest), "--responses", str(responses)]) == 2
    detail = capsys.readouterr().err
    assert "입력 오류" in detail and reason in detail
    assert not dest.exists() and previous.read_bytes() == b"previous"
    saved = tmp_path / "out.1.partial"
    assert saved.exists() is partial
    if partial:
        assert "out.1.partial" in detail and "다음 순번 m1" in detail
        with closing(open_dialogue(saved, readonly=True)) as copy:
            assert contents(copy) == contents(db)


@pytest.mark.parametrize(
    ("after", "reason"),
    [
        (None, "판 정보가 없습니다"),
        (0, "저장한 사용자 고침 1: 고칠 ID가 없습니다"),
        (1, "적용하지 않은 사용자 고침"),
    ],
)
def test_cli_rejects_incomplete_replay_records(db, tmp_path, capsys, after, reason):
    path = write_session(tmp_path, session())
    source, dest = tmp_path / "records", tmp_path / "out"
    if after is None:
        with closing(sqlite3.connect(source)) as broken:
            broken.execute("CREATE TABLE dialogue_info(singleton INTEGER PRIMARY KEY)")
    else:
        with closing(create_dialogue(source, "d")) as broken:
            broken.execute(
                """INSERT INTO user_edits VALUES
                   (1,?,'participant','p9','rename','{"name":"가"}','[]')""",
                (after,),
            )
    original = source.read_bytes()
    args = [str(path), "--db", str(dest), "--model", "replay", "--records", str(source)]
    assert main(args) == 2
    detail = capsys.readouterr().err
    assert "입력 오류" in detail and reason in detail and "다음 순번 m1" in detail
    assert not dest.exists() and source.read_bytes() == original
    with closing(open_dialogue(tmp_path / "out.partial", readonly=True)) as copy:
        assert contents(copy) == contents(db)


def test_cli_rejects_unencodable_dialogue_id(tmp_path, capsys):
    path = write_session(tmp_path, dict(dialogue_id="\ud800", messages=[]))
    responses = tmp_path / "reads"
    responses.write_text("[]", encoding="utf-8")
    dest = tmp_path / "out"
    assert main([str(path), "--db", str(dest), "--responses", str(responses)]) == 2
    detail = capsys.readouterr().err
    assert "입력 오류" in detail and "utf-8" in detail and "surrogates not allowed" in detail
    assert not list(tmp_path.glob("out*"))


def test_saved_fake_reply_belongs_to_its_own_dialogue(db, tmp_path):
    with closing(create_dialogue(tmp_path / "source", "another")) as source:
        text = MESSAGE["text"]
        put(source, "가", text, empty_read([entry(1, text)]))
        original = contents(source)
        before = contents(db)
        with pytest.raises(InputError, match="재생 대화 ID가 다릅니다"):
            append_message(db, **MESSAGE, reader=ReplayReader(source))
        assert contents(db) == before and contents(source) == original
