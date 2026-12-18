"""끝까지 읽은 대화에서 사람이 표시한 변화만 시점별로 반영한다.

저장소 루트에서 uv run python -m experiments.time_change.demo 로 실행한다.
"""

import json
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from src.dialogue.atoms import atom_id
from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_dialogue
from src.dialogue.readers import FakeReader
from src.dialogue.session import load_session
from src.reason.ask import judge_all
from src.reason.inputs import build_input

HERE = Path(__file__).parent
CHANGES = (("m3.s1", "m1.s1"),)  # 사람이 정한 (뒤 문장, 앞 문장)


def example():
    _, messages = load_session(HERE / "broadcast.json")
    reads = json.loads((HERE / "broadcast_reads.json").read_text(encoding="utf-8"))
    return messages, reads


def put(db, messages, reads):
    reader = FakeReader(reads)
    rows = append_dialogue(db, messages, reader=reader)
    reader.finish()
    for row in rows:
        if row["status"] != "processed":
            raise ValueError(row["failure"])


def slices(calc, created, changes):
    """최종 판정 대상은 그대로 두고 각 시점에 유효한 전제만 남긴다."""
    # 보류가 풀린 문장은 근거가 된 원문보다 나중에 만들어질 수 있다.
    starts = {
        p.id: max([created[p.id], *(int(mid[1:]) for mid in p.evidence)]) for p in calc.premises
    }
    ends = {}
    for later, earlier in changes:
        if earlier not in starts or later not in starts:
            raise ValueError("변화 표시는 최종 활성 전제 두 개를 가리켜야 합니다")
        if starts[earlier] >= starts[later] or earlier in ends:
            raise ValueError("시작보다 늦은 끝을 한 번만 표시해야 합니다")
        ends[earlier] = starts[later]
    for t in range(1, calc.last_seq + 1):
        active = tuple(p for p in calc.premises if starts[p.id] <= t < ends.get(p.id, float("inf")))
        yield t, replace(calc, premises=active)


def timeline(db, changes):
    # 끝까지 들은 뒤 build_input이 정정과 대체를 반영한 전제에서 시작한다.
    calc = build_input(db)
    created = dict(db.execute("SELECT id, created_seq FROM sentences"))
    for t, part in slices(calc, created, changes):
        yield t, judge_all(part)


def cell(side, key):
    if side["status"] == "conflict":
        return "전제 충돌 (" + ", ".join(side["conflict"]["evidence"]) + ")"
    answer = side["judgments"][key]
    word = {True: "참", False: "거짓", None: "미정"}[answer["value"]]
    return f"{word} ({', '.join(answer['evidence']) or '근거 없음'})"


def main():
    messages, reads = example()
    for n, msg in enumerate(messages, 1):
        print(f"m{n} {msg['speaker']} | {msg['text']}")
    print("시점은 발언 순번입니다. 변화는 사람이 표시하며 언어 모델이 찾지 않습니다.")
    for later, earlier in CHANGES:
        print(f"변화 표시 ({later}, {earlier})로 {later}부터 {earlier}의 효력이 끝납니다.")
    print("표시가 없으면 계속 유효하다고 가정하며, 정정된 말은 모든 시점에서 뺍니다.")
    print("| 시점 | 소리별 방송 (근거) | 구름콩 녹음 (근거) | Lean |")
    print("| --- | --- | --- | --- |")
    with (
        TemporaryDirectory() as folder,
        closing(create_dialogue(Path(folder) / "d", "broadcast")) as db,
    ):
        put(db, messages, reads)
        for t, result in timeline(db, CHANGES):
            if result["status"] != "answered" or result["lean"]["status"] != "passed":
                raise RuntimeError(f"m{t}에서 Lean 검증에 통과하지 못했습니다")
            live = cell(result["on"], atom_id("p1", "방송", None))
            record = cell(result["on"], atom_id("p2", "녹음", None))
            print(f"| m{t} | {live} | {record} | 통과 |")


if __name__ == "__main__":
    main()
