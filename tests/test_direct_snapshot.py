import json
from dataclasses import asdict

import pytest

from src.extract.client import OLLAMA_OPTIONS, ModelCallError
from src.extract.direct_retry import run_direct
from src.extract.direct_snapshot import save_direct_snapshot
from src.extract.snapshot import migrate_snapshot, replay_snapshot
from src.formula.tree import FormatError


@pytest.fixture
def direct_file(mt_dialogue, mt_direct, scripted_client, tmp_path):
    people = []
    for p in mt_dialogue.people:
        row = asdict(p)
        del row["speaker"], row["target_atom_id"]
        row["aliases"] = list(row["aliases"])
        people.append(row)
    pair = dict(case_id="mt", chat_text=mt_dialogue.source_text, people=people)

    def save(*responses, execution=None):
        path = tmp_path / "direct.json"
        run = run_direct(mt_dialogue, scripted_client(*responses))
        if execution is None:
            execution = dict(digest="a" * 64, options=OLLAMA_OPTIONS)
        save_direct_snapshot(path, pair, run, execution)
        return path, run, pair

    return save


def test_api_execution_round_trip(direct_file, mt_direct):
    execution = {"provider": "openai", "digest": None, "options": {}}
    path, run, pair = direct_file(mt_direct, execution=execution)
    saved = json.loads(path.read_text(encoding="utf-8"))
    restored = replay_snapshot(path, expected_input=pair)
    assert saved["version"] == 3
    assert saved["execution"] == restored.execution == execution
    assert restored.attempts == run.attempts and restored.case == run.case


@pytest.mark.parametrize(
    ("execution", "error_path"),
    [
        ({"provider": "openai", "options": {}}, "execution.digest"),
        ({"provider": "openai", "digest": "", "options": {}}, "execution.digest"),
        ({"provider": "openai", "digest": "a" * 64, "options": {}}, "execution.digest"),
        ({"provider": "openai", "digest": None}, "execution.options"),
        ({"provider": "openai", "digest": None, "options": []}, "execution.options"),
        (
            {"provider": "openai", "digest": None, "options": OLLAMA_OPTIONS},
            "execution.options.temperature",
        ),
        ({"provider": "other", "digest": None, "options": {}}, "execution.provider"),
        ({"provider": None, "digest": "a" * 64, "options": OLLAMA_OPTIONS}, "execution.provider"),
        ({"options": OLLAMA_OPTIONS}, "execution.digest"),
        ({"digest": None, "options": OLLAMA_OPTIONS}, "execution.digest"),
        ({"digest": "a" * 63, "options": OLLAMA_OPTIONS}, "execution.digest"),
        ({"digest": "a" * 64, "options": {}}, "execution.options.temperature"),
    ],
)
def test_invalid_execution_on_replay(direct_file, mt_direct, execution, error_path):
    path, _, _ = direct_file(mt_direct)
    saved = json.loads(path.read_text(encoding="utf-8"))
    saved["execution"] = execution
    path.write_text(json.dumps(saved), encoding="utf-8")
    with pytest.raises(FormatError) as error:
        replay_snapshot(path)
    assert error.value.path == error_path


@pytest.mark.parametrize("failed", [False, True])
def test_replay_success_or_failed_without_transport(monkeypatch, direct_file, mt_direct, failed):
    path, live, pair = direct_file("{", ModelCallError("failed") if failed else mt_direct)
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    replayed = replay_snapshot(path, expected_input=pair)
    assert replayed.case == live.case and replayed.failure == live.failure
    assert replayed.counts == live.counts and replayed.status == live.status
    assert replayed.attempts == live.attempts
    assert replayed.requested_model_id == "test-model"
    assert replayed.execution["options"] == OLLAMA_OPTIONS


@pytest.mark.parametrize(
    "key",
    [
        "method",
        "prompt_version",
        "status",
        "case",
        "final_output",
        "counts",
        "events",
        "validation_held_ids",
        "failure",
        "attempt_error",
        "extra_attempt",
    ],
)
def test_derived_values_verified(direct_file, mt_direct, key):
    path, _, _ = direct_file(mt_direct)
    saved = json.loads(path.read_text(encoding="utf8"))
    if key == "attempt_error":
        saved["attempts"][0]["error"] = dict(code="validation", stage="x", reason="x", path="x")
    elif key == "extra_attempt":
        saved["attempts"].append(saved["attempts"][0])
    else:
        saved[key] = "changed"
    path.write_text(json.dumps(saved), encoding="utf8")
    with pytest.raises(FormatError):
        replay_snapshot(path)


@pytest.mark.parametrize("field", ["case_id", "people", "chat_text"])
def test_pair_and_migration(direct_file, mt_direct, field):
    path, _, pair = direct_file(mt_direct)
    pair[field] = pair[field][::-1]
    with pytest.raises(FormatError, match=field):
        replay_snapshot(path, expected_input=pair)
    before = path.read_bytes()
    with pytest.raises(FormatError, match="직접 저장본"):
        migrate_snapshot(path)
    assert path.read_bytes() == before


def test_invalid_model_credential_clears_requested_id(mt_dialogue, scripted_client, tmp_path):
    from src.extract.client import InvalidModelCredential
    from src.extract.direct_runs import EXAMPLES, read_pair

    marker = "credential_fixture"
    client = scripted_client(InvalidModelCredential(marker))
    client.model = marker
    run = run_direct(mt_dialogue, client)
    path = tmp_path / "failed.json"
    save_direct_snapshot(
        path, read_pair(EXAMPLES / "mt.json"), run, dict(digest="a" * 64, options=OLLAMA_OPTIONS)
    )
    assert marker not in path.read_text(encoding="utf8")
    restored = replay_snapshot(path)
    assert restored.requested_model_id is run.requested_model_id is None
    assert restored.failure == run.failure and run.failure.code == "call_failed"


def test_old_prompt_version_names_both_versions(direct_file, mt_direct):
    path, _, _ = direct_file(mt_direct)
    saved = json.loads(path.read_text(encoding="utf8"))
    saved["prompt_version"] = "direct-v1"
    path.write_text(json.dumps(saved), encoding="utf8")
    with pytest.raises(FormatError, match="저장본 판 direct-v1, 지금 direct-v2, 다시 만들어야 함"):
        replay_snapshot(path)
