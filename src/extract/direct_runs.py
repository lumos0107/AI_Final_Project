"""공개 MT와 회귀 대화의 직접 저장본을 재생하거나 로컬에서 생성한다."""

import argparse
import json
import sys
from pathlib import Path
from urllib import request

from src.extract.client import OLLAMA_OPTIONS, OllamaClient
from src.extract.dialogue import read_dialogue
from src.extract.direct_retry import DirectRun, run_direct
from src.extract.direct_snapshot import save_direct_snapshot
from src.extract.json_input import read_json
from src.extract.snapshot import replay_snapshot
from src.formula.tree import FormatError

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
MODEL = "qwen2.5:7b"


def case_paths(examples):
    folder = examples / "direct_runs" / "qwen2_5_7b"
    cases = sorted((examples / "regression").glob("*.json"))
    if len(cases) != 14 or {p.name for p in folder.glob("*.json")} - {p.name for p in cases}:
        raise FormatError(str(folder), "회귀 사례 14개와 같은 이름의 저장본이 필요합니다")
    return [
        (examples / "mt.json", examples / "mt_direct_qwen2_5_7b.json"),
        *((p, folder / p.name) for p in cases),
    ]


def read_pair(path):
    data = read_json(path.read_text(encoding="utf-8-sig"), str(path))
    if data.get("case_id") != path.stem:
        raise FormatError("case_id", "사례 ID가 파일 이름과 다릅니다")
    if path.stem == "mt":
        chat = path.with_name("mt_chat.txt").read_text(encoding="utf-8-sig")
        people = read_json(
            path.with_name("mt_people.json").read_text(encoding="utf-8-sig"), "people"
        )["people"]
    else:
        chat, people = data["chat_text"], data["people"]
    return {"case_id": path.stem, "chat_text": chat, "people": people}


def _execution():
    with request.urlopen("http://localhost:11434/api/tags", timeout=10) as response:
        tags = json.load(response)
    for model in tags["models"]:
        if model["name"] == MODEL:
            return {"digest": model["digest"], "options": dict(OLLAMA_OPTIONS)}
    raise FormatError("model", "로컬 모델 목록에 요청 모델이 없습니다")


def replay_direct(path, pair):
    run = replay_snapshot(path, expected_input=pair)
    if not isinstance(run, DirectRun):
        raise FormatError(str(path), "직접 저장본이 필요합니다")
    if "provider" in run.execution:
        raise FormatError(f"{path.name}.execution.provider", "로컬 Ollama 저장본이 필요합니다")
    if run.requested_model_id != MODEL:
        raise FormatError(f"{path.name}.requested_model_id", f"요청 모델은 {MODEL}이어야 합니다")
    return run


def main(argv=None, *, examples=EXAMPLES):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--live", action="store_true", help="저장본이 없는 사례를 로컬 모델로 실행합니다"
    )
    args = parser.parse_args(argv)
    try:
        for case, saved in case_paths(examples):
            pair = read_pair(case)
            if args.live and not saved.exists():
                execution = _execution()
                run = run_direct(
                    read_dialogue(pair["chat_text"], {"people": pair["people"]}),
                    OllamaClient(MODEL),
                )
                saved.parent.mkdir(parents=True, exist_ok=True)
                save_direct_snapshot(saved, pair, run, execution)
                if run.failure and run.failure.code == "call_failed":
                    print(f"{case.stem}: {run.failure.reason}", file=sys.stderr)
                    return 2
            else:
                run = replay_direct(saved, pair)
            print(f"{case.stem} {run.status} · 시도 {len(run.attempts)}회", flush=True)
    except (OSError, ValueError) as error:
        print(f"입력 또는 실행 오류: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
