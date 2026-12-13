"""UserPromptSubmit hook (개발 과정용): 사용자 메시지에 욕이 늘어나면
dev-anger-check Skill을 돌리라는 알림을 Claude에게 붙인다.

- 욕은 사용자가 따로 설명하지 않아도 기분이 드러나는 가장 분명한 지표다.
- 조건: 이번 메시지에 욕 2개 이상, 또는 최근 3개 메시지 가운데 2개 이상에 욕.
  한 번 알린 뒤 5개 메시지 동안은 다시 알리지 않는다.
- 상태는 <LOCALAPPDATA>/anger-check/state.json 에 둔다. 메시지 원문은 저장하지 않는다.
"""

import json
import os
import re
import sys
from pathlib import Path

WORDS = [
    r"ㅅㅂ",
    r"ㅆㅂ",
    r"시발",
    r"씨발",
    r"시바",
    r"싮",
    r"ㅅ발",
    r"병신",
    r"ㅄ",
    r"ㅂㅅ",
    r"좆",
    r"ㅈ같",
    r"ㅈ나",
    r"ㅈㄴ",
    r"존나",
    r"지랄",
    r"개새",
    r"꺼져",
    r"똥덩",
    r"fuck",
    r"뻐킹",
    r"뻑킹",
    r"미친",
]
PAT = re.compile("|".join(WORDS), re.I)
STATE = (
    Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    / "anger-check"
    / "state.json"
)


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    prompt = data.get("prompt") or ""
    n = len(PAT.findall(prompt))
    try:
        st = json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        st = {}
    sid = data.get("session_id", "")
    if st.get("session") != sid:
        st = {"session": sid, "recent": [], "since": 99}
    st["recent"] = (st["recent"] + [n])[-3:]
    st["since"] += 1
    fire = (n >= 2 or sum(1 for x in st["recent"] if x) >= 2) and st["since"] >= 5
    if fire:
        st["since"] = 0
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st), encoding="utf-8")
    if fire:
        msg = (
            "[anger-check] 사용자 메시지에 욕이 늘었습니다. "
            "지금 하던 답은 그대로 하고, 따로 dev-anger-check Skill을 "
            "백그라운드 서브에이전트로 돌리세요(Agent 도구, run_in_background). 세션 로그: "
            + str(data.get("transcript_path", ""))
        )
        out = {
            "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}
        }
        sys.stdout.write(json.dumps(out, ensure_ascii=True))
    sys.exit(0)


if __name__ == "__main__":
    main()
