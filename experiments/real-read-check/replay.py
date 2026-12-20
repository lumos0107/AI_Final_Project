"""저장해 둔 실제 모델 응답 세 벌을 지금 코드에 다시 넣고 판정을 찍는다. LLM은 부르지 않는다."""

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.dialogue.readers import Reply  # noqa: E402
from src.dialogue.session import load_session  # noqa: E402
from src.interface import core  # noqa: E402

HERE = Path(__file__).resolve().parent
FILES = ("1_first_read.json", "2_after_first_fix.json", "3_after_second_fix.json")


class StoredReader:
    """메시지와 시도 번호로 저장한 응답을 돌려준다. 다시 물은 응답이 없으면 앞 응답을 한 번 더 준다."""

    model = "stored"
    options: dict = {}

    def __init__(self, rows):
        self.rows = {(r["message"], r["attempt"]): json.dumps(r["read"], ensure_ascii=False) for r in rows}
        self.repeated = []

    def read(self, request):
        key = (request.context["message"]["id"], request.attempt)
        if key not in self.rows:
            self.repeated.append(key[0])
            key = (key[0], 1)
        return Reply(self.rows[key], "stored")


def replay(name):
    _, messages = load_session(ROOT / "examples/demo/pottery_fee.json")
    reader = StoredReader(json.loads((HERE / name).read_text(encoding="utf-8")))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "check.sqlite"
        core.create(path, "pottery_fee")
        for message in messages:
            core.add_message(path, **message, reader=reader)
        result = core.judge(path)
        labels = {a["id"]: a["label"] for a in core.active(path)["atoms"]}
    print(f"\n{name} (다시 물은 답이 저장돼 있지 않아 같은 답을 한 번 더 쓴 메시지: {reader.repeated or '없음'})")
    for mode, title in (("on", "전언 넣음"), ("off", "전언 뺌")):
        for atom, judgment in result[mode]["judgments"].items():
            value = {True: "참", False: "거짓", None: "미정"}[judgment["value"]]
            print(f"  {title} | {labels[atom]} | {value} | 근거 {', '.join(judgment['evidence'] or []) or '-'}")
    print(f"  Lean 검증: {result['lean']['status']}")


if __name__ == "__main__":
    for file in FILES:
        replay(file)
