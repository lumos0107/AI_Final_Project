import json
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

import pytest

from src.extract.client import ModelCallError
from src.extract.retry import run_slot_filling
from src.extract.snapshot import replay_snapshot, save_snapshot
from src.formula.case import case_to_json
from src.formula.tree import FormatError


@pytest.fixture
def mt_inputs():
    folder = Path(__file__).resolve().parents[1] / "examples"
    return dict(
        case_id="mt",
        chat_text=(folder / "mt_chat.txt").read_text(encoding="utf-8"),
        people_data=json.loads((folder / "mt_people.json").read_text(encoding="utf-8")),
    )


@pytest.mark.parametrize("outcome", ["ok", "retry", "held", "invalid", "call_error"])
def test_round_trip(
    tmp_path, mt_inputs, mt_dialogue, mt_output, scripted_client, outcome, monkeypatch
):
    if outcome == "held":
        mt_output["messages"][1]["items"][0]["source"] = "outside"
    replies = {
        "ok": [mt_output],
        "retry": [" \n잘못된 글\t", mt_output],
        "held": ["?", mt_output],
        "invalid": ["??", "[]"],
        "call_error": [ModelCallError("연결 실패")],
    }[outcome]
    live = run_slot_filling(mt_dialogue, scripted_client(*replies))
    path = tmp_path / "모델 결과.json"
    save_snapshot(path, result=live, **mt_inputs)
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["people"] == mt_inputs["people_data"]["people"]
    assert saved["chat_text"] == mt_inputs["chat_text"]
    assert saved["case_id"] == "mt"
    assert "source" not in saved
    assert saved["events"] == (
        [asdict(e) for e in live.events] if live.events is not None else None
    )
    monkeypatch.setattr("socket.socket.connect", lambda *_: pytest.fail("저장본에서 네트워크 연결"))
    replay = replay_snapshot(path)
    assert replay.source_label == "저장한 모델 출력"
    assert replay.status == live.status
    assert replay.attempts == live.attempts
    assert replay.validation_held_ids == live.validation_held_ids
    assert replay.counts == live.counts
    if outcome in {"invalid", "call_error"}:
        assert replay.failure == live.failure
        assert saved["final_slots"] is None and replay.case is None
    else:
        assert case_to_json(replay.case) == case_to_json(live.case)


def test_preserve_known_events_on_second_call_error(
    tmp_path, mt_inputs, mt_dialogue, mt_output, scripted_client
):
    mt_output["events"].append({"id": "meeting", "name": "준비 회의", "short_name": "회의"})
    mt_output["messages"][1]["items"][0]["join"] = False
    run = run_slot_filling(mt_dialogue, scripted_client(mt_output, ModelCallError("연결 실패")))
    path = tmp_path / "실패.json"
    save_snapshot(path, result=run, **mt_inputs)
    replay = replay_snapshot(path)
    assert [e.id for e in replay.events] == ["mt1", "meeting"]
    assert replay.failure == run.failure and replay.failure.path == "attempts[1]"
    assert replay.counts["retry_count"] == replay.counts["first_validation_failed"] == 1


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("version", 2),
        ("counts", {}),
        ("events", None),
        ("attempts", []),
        ("validation_held_ids", ["m2.s1"]),
    ],
)
def test_inconsistent_snapshot_rejected(
    tmp_path, mt_inputs, mt_dialogue, mt_output, scripted_client, key, bad
):
    run = run_slot_filling(mt_dialogue, scripted_client(mt_output))
    path = tmp_path / "test.json"
    save_snapshot(path, result=run, **mt_inputs)
    data = json.loads(path.read_text(encoding="utf-8"))
    data[key] = bad
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(FormatError):
        replay_snapshot(path)


def test_public_mt_replays_offline(monkeypatch):
    monkeypatch.setattr(
        "socket.socket.connect", lambda *_: pytest.fail("공개 저장본에서 네트워크 연결")
    )
    path = Path(__file__).resolve().parents[1] / "examples" / "mt_qwen2_5_7b.json"
    run = replay_snapshot(path)
    assert run.source_label == "저장한 모델 출력"
    assert run.model_id == "qwen2.5:7b" and run.failure is None
    assert run.validation_held_ids == ("m3.s1",)
    digest = sha256(case_to_json(run.case).encode("utf-8")).hexdigest()
    assert digest == "461574320f4f1a45a50990064d5d3d241bf17e088542d8bde5ff0647a16122c5"
