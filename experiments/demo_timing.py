"""저장한 읽기 결과로 데모 입력과 전체 판정 시간을 밀리초 단위로 잰다."""

import argparse
import json
import tempfile
from pathlib import Path
from time import perf_counter

from src.app.api import DEMOS, Api
from src.dialogue.readers import ROOT, FakeReader
from src.dialogue.session import load_session
from src.interface import core
from src.reason.lean import run_lean
from src.reason.lean_mcp import McpLean
from src.reason.lean_remote import RemoteLean


def unavailable(*args):
    raise RuntimeError("검증 서버 호출에 실패해 로컬 대체 실행을 중단했습니다.")


def measure(folder, demo, runner, limit=None):
    _, messages = load_session(DEMOS / f"{demo}.json")
    messages = messages[:limit]
    reader = FakeReader(
        json.loads((ROOT / "fixtures" / f"{demo}_reads_v1.json").read_text("utf-8"))
    )
    path = Path(folder) / "sample.sqlite"
    core.create(path, "sample")
    times = []
    for message in messages:
        start = perf_counter()
        result = core.add_message(path, **message, reader=reader)
        times.append((perf_counter() - start) * 1000)
        if result.get("status") == "failed":
            raise RuntimeError("메시지 처리 실패")

    verification = []

    def timed(source, *args, **kwargs):
        start = perf_counter()
        result = runner(source, *args, **kwargs)
        verification.append((perf_counter() - start) * 1000)
        return result

    api = Api(folder, lean=timed)
    start = perf_counter()
    answer = api.judge("sample")
    elapsed = (perf_counter() - start) * 1000
    if answer.get("lean", {}).get("status") != "passed" or not verification:
        raise RuntimeError(answer.get("error", "Lean 검증 실패"))
    return dict(demo=demo, count=len(messages), append=times, judge=elapsed, lean=sum(verification))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--mcp", action="store_true", help="앱 기본값인 로컬 MCP 사용")
    group.add_argument("--remote", help="공개 데모의 Lean 파일을 보낼 검증 서버 URL")
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat는 1 이상이어야 합니다.")
    runner = RemoteLean(args.remote, fallback=unavailable) if args.remote else run_lean
    if args.mcp:
        runner = McpLean(fallback=unavailable)
    cases = [("mt", None), ("pottery_fee", None), ("table_instruction", None)]
    if not args.remote:
        cases.extend([("mt", 2), ("mt", 3), ("mt", 4)])
    try:
        for i in range(args.repeat + 1):
            for demo, limit in cases:
                with tempfile.TemporaryDirectory() as folder:
                    row = measure(folder, demo, runner, limit)
                    print(json.dumps(dict(round=i, **row)), flush=True)
    finally:
        if args.mcp:
            runner.close()


if __name__ == "__main__":
    main()
