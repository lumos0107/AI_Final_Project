"""MCP 서버를 인터넷에 여는 길(streamable HTTP).

열쇠가 있는 사람만 부르고, 사람마다 대화 폴더를 따로 쓴다. 서버는 LLM을 부르지 않으므로
올려 두어도 API 키가 필요 없다. 연결한 에이전트는 주소와 열쇠만 등록한다.
요청마다 `Authorization: Bearer <열쇠>`를 본다. 열쇠가 없거나 틀리면 MCP에 닿기 전에 401로 끝낸다.
"""

import hmac
import json
import os

from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from src.dialogue.db import InputError
from src.interface.core import DIALOGUE_ID

USERS_ENV = "DIALOGUE_MCP_USERS"
MIN_KEY = 24
PATH = "/mcp"


def read_users(text):
    """`이름=열쇠`를 한 줄에 하나씩 읽는다. 이름은 그 사람의 대화 폴더 이름이 된다."""
    users = {}
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, mark, key = line.partition("=")
        name, key = name.strip(), key.strip()
        if not mark or not DIALOGUE_ID.fullmatch(name):
            raise InputError(
                f"{number}번째 줄: '이름=열쇠' 모양이 아니거나 이름에 쓸 수 없는 글자가 있습니다"
            )
        if len(key) < MIN_KEY:
            raise InputError(f"{number}번째 줄: 열쇠는 {MIN_KEY}자 이상이어야 합니다")
        if name in users or key in users.values():
            raise InputError(f"{number}번째 줄: 이름이나 열쇠가 겹칩니다")
        users[name] = key
    if not users:
        raise InputError("열쇠가 하나도 없습니다")
    return users


def users_from_env():
    text = os.environ.get(USERS_ENV, "")
    if not text.strip():
        raise InputError(f"환경 변수 {USERS_ENV}에 '이름=열쇠'를 한 줄에 하나씩 넣어 주세요")
    return read_users(text)


def user_of(headers, users):
    """요청 머리글의 열쇠가 누구 것인지 찾는다. 없으면 None."""
    given = (headers or {}).get("authorization", "")
    kind, _, key = given.partition(" ")
    if kind.lower() != "bearer" or not key.strip():
        return None
    found = None
    for name, expected in users.items():
        if hmac.compare_digest(key.strip().encode(), expected.encode()):
            found = name
    return found


class KeyGate:
    """열쇠가 맞는 요청만 안쪽 앱으로 넘긴다."""

    def __init__(self, app, users):
        self.app = app
        self.users = users

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        if user_of(headers, self.users) is None:
            body = json.dumps(dict(error="열쇠가 없거나 틀립니다")).encode()
            await send(
                dict(
                    type="http.response.start",
                    status=401,
                    headers=[
                        (b"content-type", b"application/json; charset=utf-8"),
                        (b"www-authenticate", b"Bearer"),
                    ],
                )
            )
            return await send(dict(type="http.response.body", body=body))
        await self.app(scope, receive, send)


def http_app(server):
    """서버를 ASGI 앱으로 만든다. /healthz는 열쇠 없이 살아 있는지만 답한다."""
    # 요청마다 따로 답한다(세션과 흘려보내기 없음). 호스팅 서비스와 터널 뒤에서도 같은 꼴로 돈다.
    # 주소가 무엇이든 열쇠로 막으므로, 로컬 개발용 Host 검사는 끈다.
    inner = server.streamable_http_app(
        streamable_http_path=PATH,
        json_response=True,
        stateless_http=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )

    async def alive(request):
        return JSONResponse(dict(status="ok"))

    return Starlette(
        routes=[Route("/healthz", alive), Mount("/", app=KeyGate(inner, server.users))],
        lifespan=inner.router.lifespan_context,
    )
