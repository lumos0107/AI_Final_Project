"""역할이 붙은 세션 파일과 공개 MT의 원문 메시지를 읽는다."""

import json
from pathlib import Path

from src.dialogue.db import ROLES, InputError
from src.formula.tree import require_fields

# wheel은 공개 예시를 패키지 안에 두고, 소스 실행은 저장소 원본을 읽는다.
EXAMPLES = Path(__file__).parents[1] / "_examples"
if not EXAMPLES.is_dir():
    EXAMPLES = Path(__file__).parents[2] / "examples"


def load_session(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise InputError("대화 객체가 필요합니다")
    if "case" in data:
        dialogue_id = data.get("case_id")
        try:
            names = {p["id"]: p["name"] for p in data["case"]["people"]}
            rows = [
                {"speaker": names[m["said_by"]], "text": m["text"]}
                for m in data["case"]["messages"]
            ]
        except (KeyError, TypeError) as error:
            raise InputError("사례의 화자와 메시지를 확인해 주세요") from error
    else:
        require_fields(data, ("dialogue_id", "messages"), "session")
        dialogue_id, rows = data["dialogue_id"], data["messages"]
    if not isinstance(dialogue_id, str) or not dialogue_id.strip() or not isinstance(rows, list):
        raise InputError("대화 ID와 메시지 배열이 필요합니다")
    messages = []
    roles = {}
    for i, row in enumerate(rows):
        path = f"messages[{i}]"
        keys = (
            ("speaker", "text", "role")
            if isinstance(row, dict) and "role" in row
            else ("speaker", "text")
        )
        require_fields(row, keys, path)
        if not all(isinstance(row[k], str) and row[k].strip() for k in ("speaker", "text")):
            raise InputError(f"{path}: 화자와 원문이 필요합니다")
        role = row.get("role", "human")
        if role not in ROLES:
            raise InputError(f"{path}.role: 알 수 없는 역할입니다")
        if roles.setdefault(row["speaker"], role) != role:
            raise InputError(f"{path}.role: 같은 화자의 역할이 다릅니다")
        messages.append({"speaker": row["speaker"], "text": row["text"], "role": role})
    return dialogue_id, messages
