"""Claude Code 세션 로그 하나만 따로 떼어 내 점검용 폴더를 만든다.

- 점검용 폴더 = 가짜 홈. 그 안의 .claude/projects/<폴더>/<세션>.jsonl 에 세션 하나만 복사한다.
  SwearBench는 홈의 .claude/projects 전체를 읽으므로, 홈을 이 폴더로 바꿔 실행하면 이 세션만 본다.
- 사람이 읽을 수 있게 messages.md 도 만든다: 사용자가 직접 친 메시지와, 그 바로 앞 AI 답의 글.

쓰는 법:
  python extract_session.py --out <점검용 폴더>               # 가장 최근에 바뀐 세션
  python extract_session.py --out <폴더> --session <세션 ID 또는 jsonl 경로>

--out 은 없거나 비어 있는 새 폴더여야 한다. 이미 무언가 든 폴더면 지우지 않고 멈춘다.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"


def find_session(arg):
    if arg:
        p = Path(arg)
        if p.is_file():
            return p
        hits = list(PROJECTS.glob(f"*/{arg}.jsonl"))
        if not hits:
            sys.exit(f"세션을 찾지 못함: {arg}")
        return hits[0]
    files = [p for p in PROJECTS.glob("*/*.jsonl")]
    if not files:
        sys.exit("세션 로그가 없음")
    return max(files, key=lambda p: p.stat().st_mtime)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content if b.get("type") == "text")


def is_typed_by_user(d):
    """사용자가 직접 친 메시지만. 도구 결과, 요약 이어받기, 시스템이 넣은 글은 뺀다."""
    if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
        return False
    c = (d.get("message") or {}).get("content")
    if not isinstance(c, str):
        return False
    s = c.strip()
    if s.startswith("This session is being continued") or s.startswith("<"):
        return False
    return bool(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--session")
    a = ap.parse_args()

    src = find_session(a.session)
    out = Path(a.out)
    dst = out / ".claude" / "projects" / src.parent.name / src.name
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        sys.exit(f"이미 있는 폴더라 멈춤: {out}  (비어 있거나 없는 새 폴더를 주세요)")
    dst.parent.mkdir(parents=True)
    shutil.copy2(src, dst)

    rows, last_ai = [], ""
    for line in src.open(encoding="utf-8"):
        d = json.loads(line)
        if d.get("type") == "assistant" and not d.get("isSidechain"):
            t = text_of((d.get("message") or {}).get("content") or [])
            if t.strip():
                last_ai = t.strip()
        elif is_typed_by_user(d):
            rows.append((d.get("timestamp", "")[:16], last_ai, d["message"]["content"].strip()))
            last_ai = ""

    md = [f"# 세션 {src.stem}", "", f"사용자 메시지 {len(rows)}개", ""]
    for i, (ts, ai, me) in enumerate(rows, 1):
        md += [
            f"## {i}. {ts}",
            "",
            "**바로 앞 AI 답**",
            "",
            "> " + (ai[:1500] or "(없음)").replace("\n", "\n> "),
            "",
            "**사용자**",
            "",
            "> " + me.replace("\n", "\n> "),
            "",
        ]
    (out / "messages.md").write_text("\n".join(md), encoding="utf-8")

    print(f"session={src}")
    print(f"fake_home={out}")
    print(f"user_messages={len(rows)}")
    print(f"messages_md={out / 'messages.md'}")


if __name__ == "__main__":
    main()
