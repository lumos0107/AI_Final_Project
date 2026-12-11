import builtins
import io
import json
import os
from copy import deepcopy
from pathlib import Path

import pytest

from src.extract.client import ModelAttempt, ModelCallError
from src.extract.dialogue import read_dialogue


@pytest.fixture
def web_guard(tmp_path, monkeypatch):
    """웹의 모든 시험에서 실제 설정 파일과 모델 전송을 차단하고 임시 설정 읽기를 센다."""
    from src.extract import openai_client

    def normalized(path):
        return os.path.normcase(os.path.realpath(os.fsdecode(path)))

    real = normalized(Path(__file__).resolve().parents[1] / ".env")
    temporary = tmp_path / ".env"
    allowed = normalized(temporary)
    reads = []
    monkeypatch.setattr(openai_client, "_ENV_PATH", temporary)

    def forbidden(*args, **kwargs):
        pytest.fail("실제 전송 또는 판정 호출")

    monkeypatch.setattr("urllib.request.urlopen", forbidden)
    monkeypatch.setattr("socket.create_connection", forbidden)
    monkeypatch.setattr("src.demo.judge", forbidden)
    monkeypatch.setattr("src.reason.judge.judge", forbidden)

    def check_path(file, reading):
        if isinstance(file, (str, bytes, os.PathLike)):
            path = normalized(file)
            assert path != real, "실제 설정 파일 접근"
            if reading and path == allowed:
                reads.append(path)

    for module in (io, builtins):
        original = module.open

        def guarded(file, mode="r", *args, _open=original, **kwargs):
            check_path(file, "r" in mode or "+" in mode)
            return _open(file, mode, *args, **kwargs)

        monkeypatch.setattr(module, "open", guarded)
    os_open = os.open

    def guarded_os_open(path, flags, *args, **kwargs):
        check_path(path, not (flags & os.O_WRONLY))
        return os_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", guarded_os_open)
    return reads


class ScriptedClient:
    model = "test-model"

    def __init__(self, *replies):
        self.replies = iter(replies)
        self.calls = []

    def call(self, *, messages, schema):
        self.calls.append((messages, schema))
        reply = next(self.replies)
        if isinstance(reply, ModelCallError):
            raise reply
        raw = reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
        return ModelAttempt(raw, self.model, 0.5, {"eval_count": 12})


@pytest.fixture
def scripted_client():
    return ScriptedClient


@pytest.fixture
def mt_example():
    examples = Path(__file__).resolve().parents[1] / "examples"
    return json.loads((examples / "mt.json").read_text(encoding="utf-8"))


@pytest.fixture
def mt_dialogue():
    examples = Path(__file__).resolve().parents[1] / "examples"
    return read_dialogue(
        (examples / "mt_chat.txt").read_text(encoding="utf-8"),
        json.loads((examples / "mt_people.json").read_text(encoding="utf-8")),
    )


@pytest.fixture
def mt_output(mt_example):
    slots = mt_example["slots"]
    return {
        "origin": "model",
        "events": [
            {**e, "short_name": slots["event_names"][e["id"]]} for e in mt_example["case"]["events"]
        ],
        "predicates": [{"id": key, **value} for key, value in slots["predicates"].items()],
        "amount_names": [
            {"id": key, "name": value} for key, value in slots["amount_names"].items()
        ],
        "target": slots["target"],
        "messages": slots["messages"],
    }


@pytest.fixture
def case_response():
    """회귀 사례를 읽고 가짜 클라이언트에 넘길 독립된 응답을 만든다."""

    def load(case_id):
        folder = Path(__file__).resolve().parents[1] / "examples" / "regression"
        data = json.loads((folder / f"{case_id}.json").read_text(encoding="utf-8"))
        dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
        slots = deepcopy(data["slots"])
        output = {
            "origin": "model",
            "target": slots["target"],
            "messages": slots["messages"],
            "predicates": [dict(id=k, **v) for k, v in slots["predicates"].items()],
            "amount_names": [dict(id=k, name=v) for k, v in slots["amount_names"].items()],
            "events": [dict(**e, short_name=slots["event_names"][e["id"]]) for e in data["events"]],
        }
        return data, dialogue, output

    return load


@pytest.fixture
def mt_direct(mt_dialogue):
    def atom(person):
        return {"op": "atom", "id": f"attend_{person}_mt1"}

    def op(name, *args):
        return {"op": name, "args": list(args)}

    questions = dict(
        message="m1", items=[], empty=dict(reason="question", note=None, merged_into=None)
    )
    rows = [questions]
    atoms = []
    for p in mt_dialogue.people:
        if p.id in ("jihyun", "subin", "junho", "prof"):
            atoms.append(
                dict(
                    id=atom(p.id)["id"],
                    label=f"{p.name}의 MT 참석",
                    kind="fact",
                    predicate="attend",
                    subject=p.id,
                    event="mt1",
                )
            )
    for msg, subject, formula in zip(
        mt_dialogue.messages[1:],
        ("jihyun", "subin", "junho", "prof"),
        (
            op("imp", atom("subin"), atom("jihyun")),
            op("imp", op("not", atom("prof")), atom("subin")),
            op("imp", op("and", atom("jihyun"), atom("subin")), atom("junho")),
            op("not", atom("prof")),
        ),
        strict=True,
    ):
        hearsay = msg.id == "m5"
        item = dict(
            id=f"{msg.id}.s1",
            status="proposition",
            formula=formula,
            targets=[dict(kind="fact", predicate="attend", subject=subject, event="mt1")],
            has_condition=not hearsay,
            evidence=[dict(message=msg.id, fragments=[msg.text])],
            said_by=msg.said_by,
            hearsay=hearsay,
            source="unknown" if hearsay else msg.said_by,
            relation=None,
            hold_reason=None,
            hold_rule=None,
        )
        rows.append(dict(message=msg.id, items=[item], empty=None))
    return dict(
        origin="model",
        events=[dict(id="mt1", name="금요일 MT", short_name="MT")],
        target=dict(predicate="attend", event="mt1", noun="참석"),
        atoms=atoms,
        messages=rows,
    )


@pytest.fixture
def unreadable_http_error(monkeypatch):
    from urllib.error import HTTPError

    marker = "private-stream-detail"

    class BrokenBody(io.BytesIO):
        def read(self, *args):
            raise OSError(marker)

    def fail(req, *, timeout):
        raise HTTPError(req.full_url, 502, marker, {}, BrokenBody())

    monkeypatch.setattr("urllib.request.urlopen", fail)
    return marker
