"""대화 입력을 검사하고 화면에 필요한 실행 정보와 메시지 행을 만든다."""

import json
import re
from dataclasses import dataclass
from threading import Lock

from src.demo import _events
from src.extract import openai_client
from src.extract.client import OllamaClient
from src.extract.dialogue import read_dialogue
from src.extract.direct_prompt import PROMPT_VERSION as DIRECT_VERSION
from src.extract.direct_retry import DirectRun
from src.extract.direct_runs import EXAMPLES, MODEL, read_pair
from src.extract.json_input import read_json
from src.extract.prompt import PROMPT_VERSION
from src.extract.retry import run_slot_filling
from src.extract.slots import parse_slots
from src.extract.snapshot import replay_snapshot
from src.formula.build import build_case
from src.formula.case import Case
from src.formula.tree import FormatError
from src.message_rows import build_message_rows

API_MODEL = "gpt-6.2-astra"
SNAPSHOTS = {
    "mt_qwen2_5_7b.json": ("칸", MODEL, PROMPT_VERSION),
    "mt_direct_qwen2_5_7b.json": ("직접", MODEL, DIRECT_VERSION),
    "api_runs/mt_slots_gpt.json": ("칸", API_MODEL, PROMPT_VERSION),
    "api_runs/mt_direct_gpt.json": ("직접", API_MODEL, DIRECT_VERSION),
}


@dataclass
class InputView:
    case: Case | None
    rows: list
    header: dict
    error: str | None = None


class LiveRuns:
    """겹칠 수 있는 스크립트 실행 사이에서 한 번의 제출과 결과를 함께 관리한다."""

    def __init__(self):
        self._entries = {}
        self._lock = Lock()

    def get(self, key):
        with self._lock:
            return self._entries.get(key, {})

    def begin(self, key, retry):
        with self._lock:
            previous = self._entries.get(key, {}).get("status")
            if previous not in (("failed", "interrupted") if retry else (None,)):
                return None
            token = {"status": "running"}
            self._entries[key] = token
            return token

    def finish(self, key, token, result):
        with self._lock:
            if self._entries.get(key) is not token:
                return False
            self._entries[key] = result
            return True

    def interrupt_running(self):
        with self._lock:
            for key, entry in self._entries.items():
                if entry["status"] == "running":
                    self._entries[key] = {"status": "interrupted"}


def mt_input():
    pair = read_pair(EXAMPLES / "mt.json")
    read_dialogue(pair["chat_text"], {"people": pair["people"]})
    return pair


def editor_rows(people):
    return [{**p, "aliases": json.dumps(p["aliases"], ensure_ascii=False)} for p in people]


def _editor_people(rows):
    people = []
    indices = []
    for i, row in enumerate(rows):
        text = row.get("aliases")
        try:
            aliases = (
                []
                if text is None or isinstance(text, str) and not text.strip()
                else json.loads(text)
            )
        except TypeError, ValueError, RecursionError:
            raise FormatError(
                f"people[{i}].aliases", "별명을 JSON 문자열 배열로 적어 주세요"
            ) from None
        if not isinstance(aliases, list):
            raise FormatError(f"people[{i}].aliases", "별명 배열이 필요합니다")
        for j, alias in enumerate(aliases):
            if not isinstance(alias, str):
                raise FormatError(f"people[{i}].aliases[{j}]", "별명은 문자열이어야 합니다")
        if (
            all(
                value is None or isinstance(value, str) and not value.strip()
                for value in (row.get("id"), row.get("name"))
            )
            and not aliases
            and not row.get("target")
            and not row.get("external")
        ):
            continue
        indices.append(i)
        people.append({**row, "aliases": aliases})
    return {"people": people}, indices


def people_from_editor(rows):
    return _editor_people(rows)[0]


def read_editor_dialogue(text, rows):
    people, indices = _editor_people(rows)
    try:
        dialogue = read_dialogue(text, people)
    except FormatError as error:
        match = re.match(r"people\[(\d+)\]", error.path)
        if match:
            original = indices[int(match[1])]
            path = f"people[{original}]" + error.path[match.end() :]
            raise FormatError(path, str(error).removeprefix(error.path + ": ")) from None
        raise
    return dialogue, people["people"]


def input_key(source, method, model, prompt, text, rows, snapshot_id=None):
    return (
        source,
        method,
        model,
        prompt,
        text,
        json.dumps(rows, ensure_ascii=False, sort_keys=True),
        snapshot_id,
    )


def api_available():
    return openai_client._ENV_PATH.is_file()


def make_client(source):
    if source == "local":
        return OllamaClient(MODEL)
    if source == "openai":
        return openai_client.OpenAIClient(API_MODEL)
    raise ValueError("모델 실행 출처를 선택해 주세요")


def _model_label(value):
    if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}", value):
        return value
    return "알 수 없는 모델 ID"


def run_header(source, run=None, snapshot_id=None):
    if source == "manual":
        return dict(
            source="손으로 쓴 칸",
            method="칸",
            requested="해당 없음",
            response="해당 없음",
            prompt="해당 없음",
            status=None,
            attempts=[],
        )
    attempts = []
    for attempt in run.attempts:
        usage = attempt.usage or {}
        attempts.append(
            dict(
                response=_model_label(attempt.model_id) if attempt.raw_text is not None else None,
                failed=attempt.error is not None,
                seconds=attempt.elapsed_seconds,
                input=usage.get("input_tokens", usage.get("prompt_eval_count")),
                output=usage.get("output_tokens", usage.get("eval_count")),
            )
        )
    return dict(
        source={"saved": "저장한 모델 출력", "local": "로컬 Ollama", "openai": "OpenAI"}[source],
        filename=snapshot_id,
        method="직접" if isinstance(run, DirectRun) else "칸",
        requested=_model_label(run.requested_model_id) if run.requested_model_id else "기록 없음",
        response=_model_label(run.model_id) if run.model_id is not None else "응답 전 실패",
        prompt=run.prompt_version,
        status=run.status,
        attempts=attempts,
    )


def _failure_text(issue, source):
    if not issue:
        return None
    # 전송 예외에는 서버의 본문이 들어갈 수 있어 분류별 안내만 사용한다.
    reasons = {
        "call_failed": "OpenAI 설정과 연결을 확인해 주세요"
        if source == "openai"
        else "모델 연결과 설정을 확인해 주세요",
        "invalid_json": "응답을 JSON으로 읽을 수 없습니다",
        "invalid_header": "응답 머리의 형식이 맞지 않습니다",
        "unmapped": "오류를 특정 항목에 연결할 수 없습니다",
        "correction_would_be_lost": "보류하면 앞 전제를 고친 관계가 사라집니다",
        "pure_cancellation": "새 주장 없는 취소를 처리할 수 없습니다",
    }
    path = (
        issue.path if re.fullmatch(r"[A-Za-z_]+(?:\[\d+\]|\.[a-z_]+)*", issue.path) else "모델 출력"
    )
    return f"{path} · {reasons.get(issue.code, '응답을 처리할 수 없습니다')}"


def _run_view(source, run, snapshot_id=None):
    extracted = run.output if isinstance(run, DirectRun) else run.final_slots
    return InputView(
        run.case,
        build_message_rows(run.dialogue, run.case, extracted, run.validation_held_ids),
        run_header(source, run, snapshot_id),
        _failure_text(run.failure, source),
    )


def load_mt_view(pair, snapshot_id=None):
    if snapshot_id is not None:
        if snapshot_id not in SNAPSHOTS:
            raise FormatError("snapshot", "목록에 있는 저장본을 골라 주세요")
        run = replay_snapshot(EXAMPLES / snapshot_id, expected_input=pair)
        return _run_view("saved", run, snapshot_id)
    dialogue = read_dialogue(pair["chat_text"], {"people": pair["people"]})
    data = read_json((EXAMPLES / "mt.json").read_text(encoding="utf-8-sig"), "mt.json")
    slots = parse_slots(data["slots"])
    if slots.origin != "manual":
        raise FormatError("slots.origin", "손 칸 파일에는 manual이 필요합니다")
    case = build_case(slots, dialogue.messages, dialogue.people, _events(data)[1])
    return InputView(case, build_message_rows(dialogue, case, slots), run_header("manual"))


def run_pasted(dialogue, client, source):
    return _run_view(source, run_slot_filling(dialogue, client))
