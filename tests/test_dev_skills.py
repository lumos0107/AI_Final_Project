"""개발 과정용 세션 점검 Skill 스크립트의 시험. 가짜 홈과 가짜 대화 기록만 쓴다."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".claude" / "skills"


def load(rel):
    path = SKILLS / rel
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_session(path, turns):
    """turns: (ai 답, 사용자 메시지) 쌍의 목록으로 가짜 세션 기록을 만든다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, (ai, user) in enumerate(turns):
        lines.append(
            {
                "type": "assistant",
                "message": {"model": "m-1", "content": [{"type": "text", "text": ai}]},
            }
        )
        lines.append(
            {
                "type": "user",
                "uuid": f"u{i}",
                "timestamp": f"2026-12-13T10:0{i}:00Z",
                "message": {"content": user},
            }
        )
    path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines), encoding="utf-8")
    return path


def run_main(mod, monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["prog", *args])
    mod.main()


# extract_session.py


def test_extract_refuses_existing_folder(tmp_path, monkeypatch):
    mod = load("dev-session-log-review/scripts/extract_session.py")
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", [("답", "질문")])
    out = tmp_path / "out"
    (out / ".git").mkdir(parents=True)
    (out / ".git" / "HEAD").write_text("ref", encoding="utf-8")
    (out / "keep.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        run_main(mod, monkeypatch, "--out", str(out), "--session", str(src))
    assert e.value.code not in (0, None)
    assert (out / ".git" / "HEAD").read_text(encoding="utf-8") == "ref"
    assert (out / "keep.txt").read_text(encoding="utf-8") == "keep"


def test_extract_keeps_source_folder(tmp_path, monkeypatch):
    mod = load("dev-session-log-review/scripts/extract_session.py")
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", [("답", "질문")])
    with pytest.raises(SystemExit):
        run_main(mod, monkeypatch, "--out", str(src.parent), "--session", str(src))
    assert src.exists()


def test_extract_new_folder(tmp_path, monkeypatch, capsys):
    mod = load("dev-session-log-review/scripts/extract_session.py")
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", [("답", "질문")])
    out = tmp_path / "out"
    run_main(mod, monkeypatch, "--out", str(out), "--session", str(src))
    assert (out / ".claude" / "projects" / "p" / "s1.jsonl").exists()
    assert "질문" in (out / "messages.md").read_text(encoding="utf-8")
    assert "user_messages=1" in capsys.readouterr().out
