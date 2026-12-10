import json
from dataclasses import asdict
from pathlib import Path

import pytest

from src.extract.client import ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.retry import run_slot_filling
from src.extract.snapshot import replay_snapshot
from src.formula.case import case_to_json

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
CASES = EXAMPLES / "regression"
RUNS = EXAMPLES / "regression_runs" / "qwen2_5_7b"


def test_case_and_run_file_sets_match():
    cases = {p.name for p in CASES.glob("*.json")}
    assert len(cases) == 14 and cases == {p.name for p in RUNS.glob("*.json")}


@pytest.mark.parametrize("path", sorted(CASES.glob("*.json")), ids=lambda p: p.stem)
def test_saved_attempts_reproduce_the_final_result(path, monkeypatch, scripted_client):
    def offline(*args, **kwargs):
        pytest.fail("저장본 재현 중 외부 연결 시도")

    monkeypatch.setattr("urllib.request.urlopen", offline)
    monkeypatch.setattr("socket.socket.connect", offline)
    case = json.loads(path.read_text(encoding="utf-8"))
    saved_path = RUNS / path.name
    saved = json.loads(saved_path.read_text(encoding="utf-8"))
    assert saved["case_id"] == case["case_id"] == path.stem
    assert saved["chat_text"] == case["chat_text"] and saved["people"] == case["people"]
    assert saved["model_id"] == "qwen2.5:7b"
    dialogue = read_dialogue(case["chat_text"], {"people": case["people"]})
    replay = replay_snapshot(saved_path)
    client = scripted_client(
        *[
            ModelCallError(a["error"]["reason"]) if a["raw_text"] is None else a["raw_text"]
            for a in saved["attempts"]
        ]
    )
    reconstructed = run_slot_filling(dialogue, client)
    assert len(client.calls) == len(saved["attempts"])
    assert replay.source == "saved" and reconstructed.status == replay.status
    assert [a.error for a in reconstructed.attempts] == [a.error for a in replay.attempts]
    assert reconstructed.counts == replay.counts == saved["counts"]
    assert reconstructed.validation_held_ids == replay.validation_held_ids
    assert reconstructed.events == replay.events and reconstructed.final_slots == replay.final_slots
    assert reconstructed.failure == replay.failure
    if replay.failure:
        assert asdict(replay.failure) == saved["failure"]
        assert reconstructed.case is replay.case is None
    else:
        assert case_to_json(reconstructed.case) == case_to_json(replay.case)
