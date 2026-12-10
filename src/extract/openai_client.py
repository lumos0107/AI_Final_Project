"""기존 칸 채우기 요청을 OpenAI Responses API의 구조화 출력으로 보낸다."""

import json
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path
from time import perf_counter
from urllib import request
from urllib.error import HTTPError

from src.extract.client import ModelAttempt, ModelCallError

_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"


def _read_api_key(path: Path) -> str:
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError, UnicodeError:
        raise ModelCallError("저장소 루트 .env에서 OPENAI_API_KEY를 읽을 수 없습니다") from None
    values = []
    for line in lines:
        name, sep, value = line.partition("=")
        if sep and name.strip() == "OPENAI_API_KEY":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            values.append(value)
    if len(values) != 1 or not values[0] or not all("!" <= c <= "~" for c in values[0]):
        raise ModelCallError("저장소 루트 .env에 비어 있지 않은 OPENAI_API_KEY 한 개가 필요합니다")
    return values[0]


def _read_attempt(envelope, elapsed, key):
    if not isinstance(envelope, dict) or envelope.get("status") != "completed":
        raise ModelCallError("OpenAI 응답이 완료되지 않았습니다")
    model = envelope.get("model")
    output = envelope.get("output")
    if not isinstance(model, str) or not model.strip() or not isinstance(output, list):
        raise ModelCallError("OpenAI 응답에 모델 ID와 출력 목록이 필요합니다")
    parts = []
    for item in output:
        if not isinstance(item, dict):
            raise ModelCallError("OpenAI 출력 항목 형식이 잘못되었습니다")
        if item.get("type") != "message" or item.get("role") != "assistant":
            continue
        if not isinstance(item.get("content"), list):
            raise ModelCallError("OpenAI 메시지에 본문 목록이 필요합니다")
        for part in item["content"]:
            if not isinstance(part, dict):
                raise ModelCallError("OpenAI 본문 항목 형식이 잘못되었습니다")
            if part.get("type") == "refusal":
                raise ModelCallError("OpenAI가 구조화 출력을 거절했습니다")
            if part.get("type") == "output_text" and isinstance(part.get("text"), str):
                parts.append(part["text"])
    raw = "".join(parts)
    if not raw.strip():
        raise ModelCallError("OpenAI 응답에 출력 글자가 없습니다")
    if key in raw or key in model:
        raise ModelCallError("OpenAI 응답에 인증 정보가 포함되어 응답을 폐기했습니다")
    usage = {}
    counts = envelope.get("usage")
    if counts is not None:
        if not isinstance(counts, dict):
            raise ModelCallError("OpenAI 사용량 형식이 잘못되었습니다")
        for name in ("input_tokens", "output_tokens"):
            if name in counts:
                value = counts[name]
                if type(value) is not int or value < 0:
                    raise ModelCallError("OpenAI 토큰 수에는 0 이상의 정수가 필요합니다")
                usage[name] = value
    return ModelAttempt(raw, model, elapsed, usage)


@dataclass(frozen=True)
class OpenAIClient:
    model: str

    def call(self, *, messages: list[dict[str, str]], schema: dict) -> ModelAttempt:
        if not isinstance(self.model, str) or not self.model.strip():
            raise ModelCallError("OpenAI 모델 ID를 설정해야 합니다")
        key = _read_api_key(_ENV_PATH)
        body = {
            "model": self.model,
            "input": messages,
            "store": False,
            "text": {
                "format": {"type": "json_schema", "name": "slots", "schema": schema, "strict": True}
            },
        }
        req = request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        req.add_unredirected_header("Authorization", f"Bearer {key}")
        start = perf_counter()
        try:
            with request.urlopen(req, timeout=600) as response:
                envelope = json.loads(response.read())
        except HTTPError as error:
            raise ModelCallError(f"OpenAI HTTP {error.code}") from None
        except OSError, HTTPException:
            raise ModelCallError("OpenAI에 연결하거나 응답을 받을 수 없습니다") from None
        except ValueError, RecursionError:
            raise ModelCallError("OpenAI 응답 JSON을 읽을 수 없습니다") from None
        return _read_attempt(envelope, perf_counter() - start, key)
