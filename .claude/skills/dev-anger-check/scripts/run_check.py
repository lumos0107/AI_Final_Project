"""지금 세션의 사용자 메시지를 SwearBench로 판정하고,
AI 때문에 화난 메시지와 그 바로 앞 AI 행동을 뽑는다.

- 가짜 홈(%LOCALAPPDATA%/anger-check/home)에 이 세션 로그 하나만 둔다.
  판정 캐시(.cache/swearbench)는 지우지 않으므로 이미 판정한 메시지는 다시 보내지 않는다.
- 판정은 judge_cmd.py가 진짜 홈의 `claude -p`로 넘긴다.
- 결과: <가짜 홈>/report/angry.md
  (AI를 향한 분노 메시지마다 분노 정도, 화난 방식, 사용자 말, 바로 앞 AI 답)

쓰는 법:
  python run_check.py --transcript <세션 jsonl 경로>   # 없으면 가장 최근 세션
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

LOCAL = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "anger-check"
HOME = LOCAL / "home"
SWB = LOCAL / "venv" / "Scripts" / "swearbench.exe"
HERE = Path(__file__).resolve().parent
REAL_HOME = Path.home()


def newest_session():
    files = list((REAL_HOME / ".claude" / "projects").glob("*/*.jsonl"))
    if not files:
        sys.exit("세션 로그가 없음")
    return max(files, key=lambda p: p.stat().st_mtime)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content if b.get("type") == "text")


def typed_by_user(d):
    if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
        return False
    c = (d.get("message") or {}).get("content")
    if not isinstance(c, str):
        return False
    s = c.strip()
    return bool(s) and not s.startswith("This session is being continued") and not s.startswith("<")


def pairs(src):
    rows, last_ai = [], ""
    for line in src.open(encoding="utf-8"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "assistant" and not d.get("isSidechain"):
            t = text_of((d.get("message") or {}).get("content") or [])
            if t.strip():
                last_ai = t.strip()
        elif typed_by_user(d):
            rows.append(
                {
                    "time": d.get("timestamp", "")[:16],
                    "ai": last_ai,
                    "user": d["message"]["content"].strip(),
                }
            )
            last_ai = ""
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript")
    a = ap.parse_args()
    if not SWB.exists():
        sys.exit(f"SwearBench가 없음: {SWB}  (python -m venv 뒤 pip install swearbench==0.2.1)")

    src = Path(a.transcript) if a.transcript else newest_session()
    proj = HOME / ".claude" / "projects"
    if proj.exists():
        shutil.rmtree(proj)
    (proj / src.parent.name).mkdir(parents=True)
    shutil.copy2(src, proj / src.parent.name / src.name)

    out = HOME / "report"
    out.mkdir(parents=True, exist_ok=True)
    env = dict(
        os.environ,
        HOME=str(HOME),
        USERPROFILE=str(HOME),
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

    labels = []
    lab = HOME / ".cache" / "swearbench" / "labels.jsonl"
    if lab.exists():
        for line in lab.open(encoding="utf-8"):
            try:
                labels.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    angry = [x for x in labels if x.get("target") == "model" and x.get("anger", 0) >= 1]

    rows = pairs(src)
    md = [
        f"# AI를 향한 분노 ({src.stem})",
        "",
        f"사용자 메시지 {len(rows)}개, AI를 향한 분노 {len(angry)}개",
        "",
    ]
    for x in angry:
        q = (x.get("quote") or "").strip()
        hit = next((p for p in rows if q and q[:20] in p["user"]), None)
        md += [
            f"## 분노 {x.get('anger')}/4 · {', '.join(x.get('modes') or []) or '방식 없음'}",
            "",
            f"- 사용자: {hit['user'] if hit else q}",
            "",
            "- 바로 앞 AI 답:",
            "",
            "> " + ((hit or {}).get("ai", "")[:1200] or "(찾지 못함)").replace("\n", "\n> "),
            "",
        ]
    (out / "angry.md").write_text("\n".join(md), encoding="utf-8")
    print(f"angry={len(angry)}")
    print(f"report={out / 'angry.md'}")


if __name__ == "__main__":
    main()
