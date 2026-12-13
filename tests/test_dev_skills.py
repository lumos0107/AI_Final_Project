"""개발 과정용 세션 점검 Skill 스크립트의 시험. 가짜 홈과 가짜 대화 기록만 쓴다."""

import hashlib
import importlib.util
import json
import os
import subprocess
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


# run_check.py


def swearbench_key(prev, text):
    """SwearBench 0.2.1의 판정 캐시 열쇠(채점 기준 판 2)."""
    return hashlib.sha1(f"2\0{prev[-500:]}\0{text[:1500]}".encode()).hexdigest()


@pytest.fixture
def anger(tmp_path, monkeypatch):
    """가짜 LOCALAPPDATA에서 run_check.py를 불러오고, SwearBench 실행은 가짜로 바꾼다."""
    local = tmp_path / "local"
    monkeypatch.setenv("LOCALAPPDATA", str(local))
    swb = local / "anger-check" / "venv" / "Scripts" / "swearbench.exe"
    swb.parent.mkdir(parents=True)
    swb.write_bytes(b"")
    mod = load("dev-anger-check/scripts/run_check.py")
    calls = []

    def fake_run(args, **kw):
        calls.append({"args": args, **kw})
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    cache = local / "anger-check" / "home" / ".cache" / "swearbench" / "labels.jsonl"

    def write_labels(labels):
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in labels), encoding="utf-8"
        )

    def run(src):
        monkeypatch.setattr(sys, "argv", ["prog", "--transcript", str(src)])
        mod.main()

    return {"mod": mod, "calls": calls, "write_labels": write_labels, "run": run}


def parse(out):
    kv = dict(line.split("=", 1) for line in out.splitlines() if "=" in line)
    return int(kv["angry"]), Path(kv["report"])


TURNS = [("첫 답입니다", "좋아요 다음 거 해 주세요"), ("고친 답입니다", "이거 또 틀렸네 다시 해")]


def test_run_check_ignores_other_sessions(anger, tmp_path, capsys):
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", TURNS)
    anger["write_labels"](
        [
            {"key": "다른", "target": "model", "anger": 3, "quote": "다른 세션에서 화난 말"},
            {"key": "짧은", "target": "model", "anger": 2, "quote": "또"},
            {"key": swearbench_key(*TURNS[1]), "target": "none", "anger": 0, "quote": ""},
        ]
    )
    anger["run"](src)
    n, report = parse(capsys.readouterr().out)
    text = report.read_text(encoding="utf-8")
    assert n == 0
    assert "다른 세션" not in text


def test_run_check_counts_exact_message(anger, tmp_path, capsys):
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", TURNS)
    anger["write_labels"](
        [{"key": swearbench_key(*TURNS[1]), "target": "model", "anger": 2, "quote": "또 틀렸네"}]
    )
    anger["run"](src)
    n, report = parse(capsys.readouterr().out)
    text = report.read_text(encoding="utf-8")
    assert n == 1
    assert "이거 또 틀렸네 다시 해" in text
    assert "고친 답입니다" in text


def test_run_check_uses_new_folder_each_run(anger, tmp_path, capsys):
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", TURNS)
    anger["write_labels"]([])
    anger["run"](src)
    _, first = parse(capsys.readouterr().out)
    anger["run"](src)
    _, second = parse(capsys.readouterr().out)
    assert first.parent != second.parent
    assert first.exists() and second.exists()
    homes = [c["env"]["HOME"] for c in anger["calls"]]
    assert homes[0] != homes[1]


# 세션 경로를 빠뜨리면 가장 최근 세션을 고르지 않고 멈춘다.


def test_extract_requires_session(tmp_path, monkeypatch):
    mod = load("dev-session-log-review/scripts/extract_session.py")
    monkeypatch.setattr(mod, "PROJECTS", tmp_path / "none")
    with pytest.raises(SystemExit) as e:
        run_main(mod, monkeypatch, "--out", str(tmp_path / "out"))
    assert e.value.code == 2
    assert not (tmp_path / "out").exists()


def test_run_check_requires_transcript(anger, monkeypatch):
    monkeypatch.setattr(anger["mod"], "REAL_HOME", Path("/없는/홈"))
    with pytest.raises(SystemExit) as e:
        run_main(anger["mod"], monkeypatch)
    assert e.value.code == 2
    assert anger["calls"] == []


def test_run_check_fails_without_cache(anger, tmp_path, capsys):
    src = write_session(tmp_path / "projects" / "p" / "s1.jsonl", TURNS)
    with pytest.raises(SystemExit) as e:
        anger["run"](src)
    assert "판정 결과를 찾지 못함" in str(e.value.code)
    assert "angry=" not in capsys.readouterr().out


# judge_cmd.py: 판정 요청만 넘기고, 작업 폴더 밖에서 도구를 끈 채 부른다.

FAKE_CLI = """import json, os, sys
rec = {"args": sys.argv[1:], "cwd": os.getcwd(), "stdin": sys.stdin.read()}
with open(os.environ["FAKE_CLI_LOG"], "w", encoding="utf-8") as f:
    json.dump(rec, f)
print("[]")
"""


@pytest.mark.parametrize(
    "rel", ["dev-anger-check/scripts/judge_cmd.py", "dev-session-log-review/scripts/judge_cmd.py"]
)
def test_judge_cmd_isolated_without_tools(rel, tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "fake_cli.py").write_text(FAKE_CLI, encoding="utf-8")
    if sys.platform == "win32":
        (bin_dir / "claude.cmd").write_text(
            f'@"{sys.executable}" "{bin_dir / "fake_cli.py"}" %*\r\n', encoding="utf-8"
        )
    else:
        cli = bin_dir / "claude"
        cli.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{bin_dir / "fake_cli.py"}" "$@"\n')
        cli.chmod(0o755)
    log = tmp_path / "log.json"
    env = dict(os.environ, PATH=str(bin_dir), SWB_REAL_HOME=str(tmp_path / "real"))
    env["FAKE_CLI_LOG"] = str(log)
    r = subprocess.run(
        [sys.executable, str(SKILLS / rel)],
        input=b"judge this",
        capture_output=True,
        env=env,
        cwd=ROOT,
    )
    assert r.returncode == 0, r.stderr.decode(errors="replace")
    assert r.stdout.strip() == b"[]"
    rec = json.loads(log.read_text(encoding="utf-8"))
    assert rec["args"] == ["-p", "--tools", ""]
    assert rec["stdin"] == "judge this"
    cwd = Path(rec["cwd"]).resolve()
    assert cwd != ROOT and ROOT not in cwd.parents
    assert not cwd.exists()
