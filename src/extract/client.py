"""칸 채우기 모델 한 번의 응답을 원래 글자 그대로 받는다."""

import json
from dataclasses import dataclass
from http.client import HTTPException
from time import perf_counter
from typing import Protocol
from urllib import request
from urllib.error import HTTPError


@dataclass(frozen=True)
class ModelAttempt:
    raw_text: str
    model_id: str
    elapsed_seconds: float
    usage: dict[str, int]

    def __post_init__(self):
        if not isinstance(self.model_id, str) or not self.model_id.strip():
            raise ModelCallError("응답에 비어 있지 않은 모델 ID가 필요합니다")
        if not isinstance(self.usage, dict) or any(
            type(value) is not int or value < 0 for value in self.usage.values()
        ):
            raise ModelCallError("사용량에는 0 이상의 정수가 필요합니다")


class ModelCallError(RuntimeError):
    """검사에 넘길 모델 응답을 받지 못했다."""


class InvalidModelCredential(ModelCallError):
    """모델 ID에 인증 정보가 들어 있어 요청 기록에서도 제거해야 한다."""


class SlotClient(Protocol):
    def call(self, *, messages: list[dict[str, str]], schema: dict) -> ModelAttempt: ...


OLLAMA_OPTIONS = {"temperature": 0, "num_ctx": 16384, "num_predict": 6144}


@dataclass(frozen=True)
class OllamaClient:
    model: str = "qwen2.5:7b"

    def call(self, *, messages: list[dict[str, str]], schema: dict) -> ModelAttempt:
        body = {
            "model": self.model,
            "messages": messages,
            "format": schema,
            "stream": False,
            "options": dict(OLLAMA_OPTIONS),
        }
        req = request.Request(
            "http://localhost:11434/api/chat",
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        start = perf_counter()
        try:
            with request.urlopen(req, timeout=600) as response:
                envelope = json.loads(response.read())
        except HTTPError as error:
            try:
                detail = error.read(1024).decode("utf-8", errors="replace")
            except OSError, HTTPException:
                raise ModelCallError(
                    f"Ollama HTTP {error.code}: 오류 본문을 읽지 못했습니다"
                ) from None
            raise ModelCallError(f"Ollama HTTP {error.code}: {detail}") from error
        except (OSError, HTTPException, ValueError) as error:
            raise ModelCallError(f"Ollama 응답을 읽지 못했습니다: {error}") from error
        elapsed = perf_counter() - start
        if not isinstance(envelope, dict):
            raise ModelCallError("Ollama 응답에 객체가 필요합니다")
        message = envelope.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise ModelCallError(f"Ollama 응답에 모델 글자가 없습니다: {envelope.get('error', '')}")
        usage = {k: envelope[k] for k in ("prompt_eval_count", "eval_count") if k in envelope}
        return ModelAttempt(message["content"], envelope.get("model"), elapsed, usage)
