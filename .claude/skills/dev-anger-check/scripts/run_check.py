"""지금 세션의 사용자 메시지를 SwearBench로 판정하고,
AI 때문에 화난 메시지와 그 바로 앞 AI 행동을 뽑는다.

- 실행마다 새 폴더(%LOCALAPPDATA%/anger-check/runs/<시각>-<무작위>)를 만들고, 그 안의 가짜 홈에
  이 세션 로그 하나만 둔다. 동시에 돌려도 서로의 결과를 덮어쓰지 않는다.
- 판정 캐시(%LOCALAPPDATA%/anger-check/home/.cache/swearbench)는 실행끼리 함께 쓰고 지우지 않으므로
  이미 판정한 메시지는 다시 보내지 않는다.
- 캐시에는 다른 세션의 판정도 쌓여 있다. 그래서 지금 세션 메시지마다 SwearBench와 같은 방식으로
  캐시 열쇠를 만들어, 열쇠가 정확히 맞는 판정만 센다.
- 판정은 judge_cmd.py가 진짜 홈의 `claude -p`로 넘긴다.
- 결과: <실행 폴더>/report/angry.md
  (AI를 향한 분노 메시지마다 분노 정도, 화난 방식, 사용자 말, 바로 앞 AI 답)

쓰는 법:
  python run_check.py --transcript <세션 jsonl 경로>   # 없으면 가장 최근 세션
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

LOCAL = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "anger-check"
CACHE_HOME = LOCAL / "home" / ".cache"
RUNS = LOCAL / "runs"
SWB = LOCAL / "venv" / "Scripts" / "swearbench.exe"
HERE = Path(__file__).resolve().parent
REAL_HOME = Path.home()

# SwearBench 0.2.1(judge.py)의 채점 기준 판. 캐시 열쇠에 들어간다.
RUBRIC_VERSION = "2"


def newest_session():
    files = list((REAL_HOME / ".claude" / "projects").glob("*/*.jsonl"))
    if not files:
        sys.exit("세션 로그가 없음")
    return max(files, key=lambda p: p.stat().st_mtime)


def text_of(content):
    """SwearBench 0.2.1(sources.py)과 같게 메시지 글을 꺼낸다. 도구 결과면 None."""
    if isinstance(content, str):
        return content
    if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return None
    parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    return "\n".join(parts) if parts else None


def cache_key(prev, text):
    """SwearBench 0.2.1(judge.py)의 캐시 열쇠와 같다."""
    raw = f"{RUBRIC_VERSION}\0{prev[-500:]}\0{text[:1500]}"
    return hashlib.sha1(raw.encode()).hexdigest()


def reactions(src):
    """SwearBench 0.2.1이 판정에 넘기는 것과 같은 (바로 앞 AI 답, 사용자 메시지)를 뽑는다."""
    rows, model, reply = [], None, ""
    for line in src.open(encoding="utf-8", errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        msg = d.get("message") or {}
        if d.get("type") == "assistant":
            if msg.get("model") and msg["model"] != "<synthetic>":
                model = msg["model"]
            t = text_of(msg.get("content") or [])
            if t and t.strip():
                reply = t
        elif d.get("type") == "user" and not d.get("isSidechain") and not d.get("isMeta"):
            t = text_of(msg.get("content") or "")
            if not t or d.get("promptSource") == "system":
                continue
            t = t.strip()
            if t.startswith(("[Request interrupted by user", "<", "Caveat:")) or not model:
                continue
            prev = reply[-900:]
            rows.append(
                {
                    "time": d.get("timestamp", "")[:16],
                    "ai": prev.strip(),
                    "user": t,
                    "key": cache_key(prev, t),
                }
            )
            reply = ""
    return rows


def load_labels(lab):
    labels = {}
    if lab.exists():
        for line in lab.open(encoding="utf-8"):
            try:
                d = json.loads(line)
                labels[d["key"]] = d
            except ValueError, KeyError, TypeError:
                pass
    return labels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript")
    a = ap.parse_args()
    if not SWB.exists():
        sys.exit(f"SwearBench가 없음: {SWB}  (python -m venv 뒤 pip install swearbench==0.2.1)")

    src = Path(a.transcript) if a.transcript else newest_session()
    RUNS.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=RUNS))
    home = run / "home"
    (home / ".claude" / "projects" / src.parent.name).mkdir(parents=True)
    shutil.copy2(src, home / ".claude" / "projects" / src.parent.name / src.name)

    out = run / "report"
    out.mkdir()
    env = dict(
        os.environ,
        HOME=str(home),
        USERPROFILE=str(home),
        XDG_CACHE_HOME=str(CACHE_HOME),
        SWB_REAL_HOME=str(REAL_HOME),
        PYTHONUTF8="1",
    )
    judge = f'"{sys.executable}" "{HERE / "judge_cmd.py"}"'
    r = subprocess.run(
        [
            str(SWB),
            "--judge",
            "command",
            "--judge-cmd",
            judge,
            "--min-reactions",
            "1",
            "--out",
            str(out / "swearbench-out"),
            "-y",
        ],
        env=env,
        capture_output=True,
    )
    (out / "swearbench.log").write_bytes(r.stdout + b"\n" + r.stderr)
    if r.returncode != 0:
        sys.exit(f"SwearBench 실패. 로그: {out / 'swearbench.log'}")

    labels = load_labels(CACHE_HOME / "swearbench" / "labels.jsonl")
    rows = reactions(src)
    angry = []
    for p in rows:
        x = labels.get(p["key"])
        if x and x.get("target") == "model" and (x.get("anger") or 0) >= 1:
            angry.append((p, x))

    md = [
        f"# AI를 향한 분노 ({src.stem})",
        "",
        f"사용자 메시지 {len(rows)}개, AI를 향한 분노 {len(angry)}개",
        "",
    ]
    for p, x in angry:
        md += [
            f"## 분노 {x.get('anger')}/4 · {', '.join(x.get('modes') or []) or '방식 없음'}",
            "",
            f"- 사용자: {p['user']}",
            "",
            "- 바로 앞 AI 답:",
            "",
            "> " + (p["ai"][:1200] or "(찾지 못함)").replace("\n", "\n> "),
            "",
        ]
    (out / "angry.md").write_text("\n".join(md), encoding="utf-8")
    print(f"angry={len(angry)}")
    print(f"report={out / 'angry.md'}")


if __name__ == "__main__":
    main()
