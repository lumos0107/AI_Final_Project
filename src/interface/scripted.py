"""바깥(연결한 에이전트)이 낸 답을 차례로 돌려주는 읽기 어댑터.

답이 모자라면 NeedReply를 던져, 그때 보낼 요청(지시문, 입력, 출력 형식)을 바깥에 알린다.
처리 함수(append_message, answer_request)는 그대로 쓰고, 모자란 답은 바깥이 다음 호출에 더해 낸다.
"""

from src.dialogue.db import encode
from src.dialogue.readers import SCHEMA as READ_SCHEMA
from src.dialogue.readers import Reply


class NeedReply(Exception):  # noqa: N818 (오류가 아니라 "답이 더 필요함" 신호)
    """다음 답이 필요하다. request는 그 답을 만들 때 볼 요청이다."""

    def __init__(self, request):
        super().__init__("답이 더 필요합니다")
        self.request = request


def request_data(req):
    """요청을 바깥에 넘길 모양으로 바꾼다. 몇 번째 시도인지와 출력 형식을 함께 준다."""
    return dict(
        attempt=req.attempt,
        messages=req.messages(),
        schema=getattr(req, "schema", READ_SCHEMA),
    )


class ScriptedReader:
    """바깥이 낸 답(JSON 글 또는 객체)을 차례로 돌려준다. 다 쓰면 NeedReply."""

    options = {}

    def __init__(self, replies, model):
        self.replies = list(replies)
        self.model = model
        self.used = 0

    def read(self, req):
        if self.used == len(self.replies):
            raise NeedReply(req)
        reply = self.replies[self.used]
        self.used += 1
        return Reply(reply if isinstance(reply, str) else encode(reply), self.model)
