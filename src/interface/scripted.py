"""바깥(연결한 에이전트)이 낸 답을 차례로 돌려주는 읽기 어댑터.

답이 모자라면 NeedReply를 던져, 그때 보낼 요청(지시문, 입력, 출력 형식)을 바깥에 알린다.
처리 함수(append_message, answer_request)는 그대로 쓰고, 모자란 답은 바깥이 다음 호출에 더해 낸다.

바깥이 답을 만드는 사이에 대화가 바뀔 수 있다. 그래서 요청마다 지문(request_id)을 주고,
답을 낼 때 그 지문을 돌려받아 지금 요청과 같을 때만 답을 쓴다.
"""

import hashlib

from src.dialogue.db import encode
from src.dialogue.readers import SCHEMA as READ_SCHEMA
from src.dialogue.readers import Reply


class NeedReply(Exception):  # noqa: N818 (오류가 아니라 "답이 더 필요함" 신호)
    """다음 답이 필요하다. request는 그 답을 만들 때 볼 요청이다."""

    def __init__(self, request, stale=False):
        super().__init__("답이 더 필요합니다")
        self.request = request
        self.stale = stale  # 낸 답이 지금 요청에 대한 것이 아니라서 쓰지 않았다


def request_id(req, attempt=None):
    """요청의 지문. 읽을 대상(지시문과 입력)이 같고 몇 번째 시도인지가 같으면 같다."""
    system, context, *_ = req.messages()
    digest = hashlib.sha256(encode([system, context]).encode("utf-8")).hexdigest()[:16]
    return f"{digest}-{req.attempt if attempt is None else attempt}"


def request_data(req):
    """요청을 바깥에 넘길 모양으로 바꾼다. 지문, 몇 번째 시도인지, 출력 형식을 함께 준다."""
    return dict(
        request_id=request_id(req),
        attempt=req.attempt,
        messages=req.messages(),
        schema=getattr(req, "schema", READ_SCHEMA),
    )


class ScriptedReader:
    """바깥이 낸 답(JSON 글 또는 객체)을 차례로 돌려준다. 다 쓰면 NeedReply.

    answering은 바깥이 마지막으로 받은 요청의 지문이다. 지금 요청과 읽을 대상이 다르거나
    낸 답의 수가 그 요청의 시도 번호와 다르면, 답을 하나도 쓰지 않고 새 요청을 돌려준다.
    """

    options = {}

    def __init__(self, replies, model, answering=None):
        self.replies = list(replies)
        self.model = model
        self.answering = answering
        self.used = 0

    def read(self, req):
        if self.replies and self.answering != request_id(req, len(self.replies)):
            raise NeedReply(req, stale=True)
        if self.used == len(self.replies):
            raise NeedReply(req)
        reply = self.replies[self.used]
        self.used += 1
        return Reply(reply if isinstance(reply, str) else encode(reply), self.model)
