"""메시지 읽기 요청과 모델 어댑터. 호출은 DB 연결을 사용하지 않는다."""

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from http.client import HTTPException
from ipaddress import ip_address
from pathlib import Path
from urllib import request
from urllib.error import HTTPError
from urllib.parse import urlsplit

from src.dialogue.db import InputError, encode

ROOT = Path(__file__).parent
SCHEMA = json.loads((ROOT / "read_v1.schema.json").read_text(encoding="utf-8"))
PROMPT = (ROOT / "prompts" / "read_v1.txt").read_text(encoding="utf-8").strip()


class CallFailure(Exception):
    """호출에 해당하는 응답 글을 받지 못한 경우."""


def context_ids(context):
    ids = {kind: [r["id"] for r in rows] for kind, rows in context["entities"].items()}
    ids["sentences"] = [r["id"] for r in context["sentences"]]
    ids["predicates"] = context["known_predicates"]
    return ids


@dataclass(frozen=True)
class Request:
    context: dict
    attempt: int = 1
    previous: str | None = None
    errors: list = field(default_factory=list)

    def messages(self):
        messages = [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": encode(self.context)},
        ]
        if self.attempt == 2:
            messages.extend(
                [
                    {"role": "assistant", "content": self.previous},
                    {
                        "role": "user",
                        "content": encode(
                            {
                                "errors": self.errors,
                                "request": "현재 메시지의 칸 전체를 고쳐 주세요.",
                            }
                        ),
                    },
                ]
            )
        return messages

    def digest(self):
        return hashlib.sha256(encode([self.messages(), SCHEMA]).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Reply:
    raw: str
    model: str
    truncated: bool = False


class FakeReader:
    model = "fixture"
    options = {}

    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def read(self, req):
        self.requests.append(req)
        try:
            response = next(self.responses)
        except StopIteration:
            raise InputError("가짜 모델의 응답이 부족합니다") from None
        if isinstance(response, CallFailure):
            raise response
        return Reply(response if isinstance(response, str) else encode(response), self.model)

    def finish(self):
        if next(self.responses, self) is not self:
            raise InputError("사용하지 않은 가짜 응답이 남았습니다")


def http_excerpt(error, headers):
    try:
        with error:
            body = error.read(2048).decode("utf-8", errors="replace")
    except OSError, HTTPException:
        return ""
    try:
        obj = json.loads(body)
    except ValueError:
        if body.lstrip().startswith(("{", "[")):
            return ""
        obj = None
    if isinstance(obj, dict):
        detail = obj.get("error", obj)
        body = detail.get("message", "") if isinstance(detail, dict) else detail
        if not isinstance(body, str):
            return ""
    elif isinstance(obj, list):
        return ""
    for value in headers.values():
        for secret in (value, value.removeprefix("Bearer ")):
            if secret:
                body = body.replace(secret, "[가림]")
    body = re.sub(r"(?i)\b(?:bearer|basic)\s+[^\s,;\"}]+", "[가림]", body)
    body = re.sub(r"\bsk-[A-Za-z0-9_-]+", "[가림]", body)
    body = re.sub(
        r"""(?ix)(["']?(?:api[_-]?key|[\w-]*token|password|secret|authorization|cookie)["']?\s*[:=]\s*)"""
        r"""(?:"[^"]*(?:"|$)|'[^']*(?:'|$)|[^\s,;}]+)""",
        r"\1[가림]",
        body,
    )
    return " ".join(body.split())[:240]


def post_json(url, payload, headers):
    message = request.Request(
        url, data=encode(payload).encode("utf-8"), headers={"Content-Type": "application/json"}
    )
    for key, value in headers.items():
        message.add_unredirected_header(key, value)
    try:
        with request.urlopen(message, timeout=120) as response:
            return json.load(response)
    except HTTPError as error:
        detail = http_excerpt(error, headers)
        raise CallFailure(f"{type(error).__name__} HTTP {error.code} {detail}".rstrip()) from None
    except (OSError, HTTPException, ValueError) as error:
        raise CallFailure(f"모델 서버 응답을 읽을 수 없습니다 ({type(error).__name__})") from None


@dataclass
class OllamaReader:
    model: str
    options: dict = field(default_factory=dict)
    transport: object = post_json

    def read(self, req):
        envelope = send(
            self.transport,
            "http://localhost:11434/api/chat",
            {
                "model": self.model,
                "messages": req.messages(),
                "format": getattr(req, "schema", SCHEMA),
                "stream": False,
                "options": self.options,
            },
            {},
        )
        try:
            raw, model = envelope["message"]["content"], envelope["model"]
        except KeyError, TypeError:
            raise CallFailure("모델 응답 형식이 맞지 않습니다") from None
        return checked_reply(raw, model, truncated=envelope.get("done_reason") == "length")


def send(transport, url, payload, headers):
    try:
        return transport(url, payload, headers)
    except CallFailure:
        raise
    except Exception as error:
        raise CallFailure(f"모델 서버 전송이 실패했습니다 ({type(error).__name__})") from None


def checked_reply(raw, model, *, truncated=False):
    if not isinstance(raw, str) or not isinstance(model, str) or not model.strip():
        raise CallFailure("응답 원문과 모델 ID가 필요합니다")
    return Reply(raw, model, truncated)


@dataclass
class CompatibleReader:
    model: str
    endpoint: str = "https://api.openai.com/v1/chat/completions"
    options: dict = field(default_factory=dict)
    transport: object = post_json

    def credentials(self):
        try:
            address = urlsplit(self.endpoint)
            if not address.hostname or address.port == 0 or any(c.isspace() for c in self.endpoint):
                raise ValueError
        except ValueError as error:
            raise InputError("모델 주소의 호스트와 포트를 확인해 주세요") from error
        if address.scheme != "https":
            host = address.hostname
            local = host == "localhost"
            if host and not local:
                try:
                    local = ip_address(host).is_loopback
                except ValueError:
                    pass
            if address.scheme != "http" or not local:
                raise InputError("원격 모델 주소에는 HTTPS가 필요합니다")
        key = os.environ.get("OPENAI_API_KEY")
        if not key or not key.strip():
            raise InputError("API 인증 환경 변수가 비었습니다")
        return key

    def read(self, req):
        key = self.credentials()
        payload = {
            **self.options,
            "model": self.model,
            "messages": req.messages(),
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": getattr(req, "schema_name", "message_read"),
                    "schema": getattr(req, "schema", SCHEMA),
                    "strict": True,
                },
            },
        }
        envelope = send(self.transport, self.endpoint, payload, {"Authorization": "Bearer " + key})
        try:
            (choice,) = envelope["choices"]
            if choice["finish_reason"] not in ("stop", "length") or choice["message"].get(
                "refusal"
            ):
                raise CallFailure("모델이 완성한 응답을 반환하지 않았습니다")
            return checked_reply(
                choice["message"]["content"],
                envelope["model"],
                truncated=choice["finish_reason"] == "length",
            )
        except ValueError, KeyError, TypeError, AttributeError:
            raise CallFailure("모델 응답 형식이 맞지 않습니다") from None
