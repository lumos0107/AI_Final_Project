"""앱 화면이 부르는 함수(src/app/api.py)를 Claude Code 없이 확인한다."""

import pytest
from test_reason_lean import needs_lean

from src.app.api import Api, parse_lines
from src.dialogue.db import InputError
from src.interface.scripted import NeedReply


class NoReader:
    """읽기를 부르면 실패한다. 데모 불러오기가 Claude Code를 부르지 않는지 본다."""

    def __call__(self):
        raise AssertionError("Claude Code를 부르면 안 됩니다")


def test_parse_lines_reads_speaker_role_and_text():
    rows = parse_lines("수아: 표는 넣지 마.\n\nAI 도우미(LLM): 넣겠습니다.\n검색(도구)：결과 3건")
    assert rows == [
        dict(speaker="수아", role="human", text="표는 넣지 마."),
        dict(speaker="AI 도우미", role="llm", text="넣겠습니다."),
        dict(speaker="검색", role="tool", text="결과 3건"),
    ]
    with pytest.raises(InputError, match="2번째 줄"):
        parse_lines("수아: 하나\n콜론 없는 줄")


def test_demo_loads_without_claude_and_shows_results(tmp_path):
    api = Api(tmp_path, reader_factory=NoReader())
    assert "pottery_fee" in api.demos()
    assert api.load_demo("pottery_fee") == dict(name="demo-pottery-fee", created=True)
    assert api.load_demo("pottery_fee")["created"] is False
    assert [d["name"] for d in api.dialogues()] == ["demo-pottery-fee"]

    view = api.view("demo-pottery-fee")
    assert view["summary"]["last_seq"] == 4
    assert [p["id"] for p in view["active"]["premises"]] == ["m2.s1", "m3.s2"]

    judged = api.judge("demo-pottery-fee")
    assert "source" not in judged["lean"]
    target = next(a["id"] for a in view["active"]["atoms"] if a["kind"] == "target")
    assert judged["on"]["judgments"][target]["value"] is True
    assert judged["off"]["judgments"][target]["value"] is None


@needs_lean
def test_demo_judgment_is_verified_and_its_condition_is_found(tmp_path):
    api = Api(tmp_path, reader_factory=NoReader())
    api.load_demo("pottery_fee")
    atoms = api.view("demo-pottery-fee")["active"]["atoms"]
    target = next(a["id"] for a in atoms if a["kind"] == "target")
    judged = api.judge("demo-pottery-fee")
    assert judged["status"] == "answered" and judged["lean"]["status"] == "passed"
    found = api.condition("demo-pottery-fee", target)
    assert found["on"]["condition_status"] == "already_true"
    assert found["off"]["condition_status"] == "found"


def test_only_functions_are_open_to_the_screen(tmp_path):
    api = Api(tmp_path, reader_factory=NoReader())
    assert [name for name in vars(api) if not name.startswith("_")] == []


def test_errors_come_back_as_messages(tmp_path):
    api = Api(tmp_path, reader_factory=NoReader())
    assert "error" in api.create("../밖")
    assert "error" in api.view("없는대화")
    assert "error" in api.load_demo("없는데모")
    assert api.create("d1")["dialogue_id"] == "d1"
    assert "error" in api.create("d1")
    assert "error" in api.add_message("d1", "수아", "관리자", "안녕")
    assert "error" in api.formula("d1", "{식 아님")


def test_add_message_uses_the_reader_from_the_factory(tmp_path):
    made = []

    def factory():
        made.append(1)

        class Stop:
            options = {}

            def read(self, request):
                raise NeedReply(request)

        return Stop()

    api = Api(tmp_path, reader_factory=factory)
    api.create("d1")
    with pytest.raises(NeedReply):
        api.add_message("d1", "수아", "human", "표는 넣지 마.")
    assert made == [1]
    assert api.view("d1")["summary"]["last_seq"] == 0


def test_login_starts_the_command(tmp_path):
    started = []
    api = Api(tmp_path, login=lambda: started.append(True))
    assert api.login() == dict(started=True)
    assert started == [True]


def test_failed_demo_is_not_published_and_can_be_retried(tmp_path, monkeypatch):
    from src.dialogue.readers import CallFailure, FakeReader

    api = Api(tmp_path, reader_factory=NoReader())
    original = FakeReader.read

    def fail_second(reader, request):
        if len(reader.requests) == 1:
            raise CallFailure("두 번째 응답 없음")
        return original(reader, request)

    with monkeypatch.context() as patch:
        patch.setattr(FakeReader, "read", fail_second)
        result = api.load_demo("mt")
        assert "두 번째 응답 없음" in result["error"]
        assert api.dialogues() == []
    assert api.load_demo("mt")["created"]
    assert api.view("demo-mt")["summary"]["processed"] == 5


def test_demo_name_collision_does_not_open_unrelated_dialogue(tmp_path):
    api = Api(tmp_path)
    api.create("demo-mt")
    assert "error" in api.load_demo("mt")
    assert api.view("demo-mt")["summary"]["last_seq"] == 0
