"""기존 칸 채우기 요청을 OpenAI Responses API의 구조화 출력으로 보낸다."""

import json
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path
from time import perf_counter
from urllib import request
from urllib.error import HTTPError

from src.extract.client import InvalidModelCredential, ModelAttempt, ModelCallError

_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"


def _read_api_key(path: Path) -> str:
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):  # fmt: skip
        raise ModelCallError("저장소 루트 .env에서 OPENAI_API_KEY를 읽을 수 없습니다") from None
    values = []
    for line in lines:
        name, sep, value = line.partition("=")
        if sep and name.strip() == "OPENAI_API_KEY":
            value = value.strip()
            if value.startswith(("'", '"')):
                if len(value) < 2 or value[-1] != value[0]:
                    raise ModelCallError(".env의 OPENAI_API_KEY 따옴표는 같은 줄에서 닫아야 합니다")
                value = value[1:-1]
            values.append(value)
    if len(values) != 1 or not values[0] or not all("!" <= c <= "~" for c in values[0]):
        raise ModelCallError("저장소 루트 .env에 비어 있지 않은 OPENAI_API_KEY 한 개가 필요합니다")
    return values[0]


def _check_schema_limits(schema):
    """대화별 인라인 스키마를 JSON 요청에 실리는 횟수대로 센다."""
    properties = enum_count = characters = 0
    pending = [(schema, 0)]
    while pending:
        node, depth = pending.pop()
        types = node.get("type", [])
        types = [types] if isinstance(types, str) else types
        if "object" in types or "array" in types:
            depth += 1
        if depth > 10:
            raise ModelCallError("OpenAI 구조화 출력 중첩 깊이 한도(10)를 넘었습니다")
        fields = node.get("properties", {})
        definitions = node.get("$defs", {})
        properties += len(fields)
        characters += sum(map(len, fields)) + sum(map(len, definitions))
        values = node.get("enum", [])
        enum_count += len(values)
        enum_length = sum(len(value) for value in values if isinstance(value, str))
        if len(values) > 250 and enum_length > 15_000:
            raise ModelCallError("OpenAI 단일 enum 문자열 길이 한도(15000)를 넘었습니다")
        characters += enum_length
        if isinstance(node.get("const"), str):
            characters += len(node["const"])
        if properties > 5000:
            raise ModelCallError("OpenAI 구조화 출력 속성 수 한도(5000)를 넘었습니다")
        if enum_count > 1000:
            raise ModelCallError("OpenAI enum 값 총수 한도(1000)를 넘었습니다")
        if characters > 120_000:
            raise ModelCallError("OpenAI 구조화 출력 문자열 길이 한도(120000)를 넘었습니다")
        pending.extend((child, depth) for child in fields.values())
        pending.extend((child, depth) for child in node.get("anyOf", []))
        pending.extend((child, 0) for child in definitions.values())
        if "items" in node:
            pending.append((node["items"], depth))


def _read_attempt(envelope, elapsed, key):
    if not isinstance(envelope, dict) or envelope.get("status") != "completed":
        raise ModelCallError("OpenAI 응답이 완료되지 않았습니다")
    model = envelope.get("model")
    output = envelope.get("output")
    if not isinstance(model, str) or not model.strip() or not isinstance(output, list):
        raise ModelCallError("OpenAI 응답에 모델 ID와 출력 목록이 필요합니다")
    if any(not isinstance(item, dict) for item in output):
        raise ModelCallError("OpenAI 출력 항목 형식이 잘못되었습니다")
    messages = [
        item for item in output if item.get("type") == "message" and item.get("role") == "assistant"
    ]
    if len(messages) != 1:
        raise ModelCallError("OpenAI 출력 글자를 담은 어시스턴트 메시지는 하나여야 합니다")
    message = messages[0]
    if message.get("status", "completed") != "completed":
        raise ModelCallError("OpenAI 어시스턴트 메시지가 완료되지 않았습니다")
    if not isinstance(message.get("content"), list):
        raise ModelCallError("OpenAI 메시지에 본문 목록이 필요합니다")
    parts = []
    for part in message["content"]:
        if not isinstance(part, dict):
            raise ModelCallError("OpenAI 본문 항목 형식이 잘못되었습니다")
        if part.get("type") == "refusal":
            raise ModelCallError("OpenAI가 구조화 출력을 거절했습니다")
        if part.get("type") != "output_text" or not isinstance(part.get("text"), str):
            raise ModelCallError("OpenAI 본문에는 출력 글자 조각이 필요합니다")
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
        if self.model == key:
            raise InvalidModelCredential("OpenAI 모델 ID에 인증 정보를 사용할 수 없습니다")
        _check_schema_limits(schema)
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
        except (OSError, HTTPException):  # fmt: skip
            raise ModelCallError("OpenAI에 연결하거나 응답을 받을 수 없습니다") from None
        except (ValueError, RecursionError):  # fmt: skip
            raise ModelCallError("OpenAI 응답 JSON을 읽을 수 없습니다") from None
        return _read_attempt(envelope, perf_counter() - start, key)
