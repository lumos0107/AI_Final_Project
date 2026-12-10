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


def test_no_events_on_second_call_error(
    tmp_path, mt_inputs, mt_dialogue, mt_output, scripted_client
):
    mt_output["events"].append({"id": "meeting", "name": "준비 회의", "short_name": "회의"})
    mt_output["messages"][1]["items"][0]["join"] = False
    run = run_slot_filling(mt_dialogue, scripted_client(mt_output, ModelCallError("연결 실패")))
    path = tmp_path / "실패.json"
    save_snapshot(path, result=run, **mt_inputs)
    replay = replay_snapshot(path)
    assert replay.events is None
    assert replay.failure == run.failure and replay.failure.path == "attempts[1]"
    assert replay.counts["retry_count"] == replay.counts["first_validation_failed"] == 1


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("version", 3),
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


@pytest.mark.parametrize("success", [True, False])
@pytest.mark.parametrize("field", ["chat_text", "people"])
def test_execution_bound_to_exact_input(
    mt_dialogue, mt_inputs, mt_output, scripted_client, tmp_path, success, field
):
    run = run_slot_filling(
        mt_dialogue, scripted_client(mt_output if success else ModelCallError("실패"))
    )
    if field == "chat_text":
        mt_inputs["chat_text"] += "\n"
    else:
        mt_inputs["people_data"]["people"][0]["aliases"].append("다른 별명")
    with pytest.raises(FormatError) as exc:
        save_snapshot(tmp_path / "other.json", result=run, **mt_inputs)
    assert exc.value.path == field


@pytest.mark.parametrize(
    "field", ["final_slots", "events", "attempts", "counts", "validation_held_ids", "failure"]
)
def test_replay_checks_original_reply(
    tmp_path, mt_inputs, mt_output, mt_dialogue, scripted_client, field
):
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    path = tmp_path / "changed.json"
    save_snapshot(path, result=run, **mt_inputs)
    data = json.loads(path.read_text(encoding="utf-8"))
    if field == "final_slots":
        data[field]["messages"][1]["items"][0]["results"][0].update(negated=True, negation="안")
    elif field == "events":
        data[field][0]["name"] += " 변경"
    elif field == "attempts":
        data[field][0]["error"]["reason"] += " 변경"
    elif field == "counts":
        data[field]["retry_count"] = 0
    elif field == "validation_held_ids":
        data[field].append("m2.s1")
    else:
        data[field] = data["attempts"][0]["error"]
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(FormatError) as exc:
        replay_snapshot(path)
    assert exc.value.path.startswith(field)


def test_migrate_v1_rederives_changed_result(
    tmp_path, mt_inputs, mt_output, mt_dialogue, scripted_client, monkeypatch
):
    from src.extract.snapshot import migrate_snapshot

    def offline(*args, **kwargs):
        pytest.fail("이관 중 네트워크 연결")

    monkeypatch.setattr("urllib.request.urlopen", offline)
    mt_output["messages"][1]["empty"] = {"reason": "question", "merged_into": None, "note": None}
    run = run_slot_filling(mt_dialogue, scripted_client("?", mt_output))
    path = tmp_path / "legacy.json"
    save_snapshot(path, result=run, **mt_inputs)
    legacy = json.loads(path.read_text(encoding="utf-8"))
    legacy.pop("requested_model_id")
    legacy.update(version=1, failure=None, validation_held_ids=["m2.s1"])
    path.write_text(json.dumps(legacy), encoding="utf-8")
    new = migrate_snapshot(path)
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["version"] == 2 and new.requested_model_id is None
    assert new.failure.code == "unmapped" and saved["final_slots"] is None
    assert saved["attempts"] == legacy["attempts"]
    assert replay_snapshot(path).failure == run.failure


def test_snapshot_rejects_duplicate_key(tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"version": 1, "version": 2}', encoding="utf-8")
    with pytest.raises(FormatError, match="중복 JSON 키"):
        replay_snapshot(path)
