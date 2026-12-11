import json

import pytest

from src.extract import direct_runs
from src.extract.client import OLLAMA_OPTIONS, ModelAttempt
from src.extract.dialogue import read_dialogue
from src.extract.direct_schema import make_direct_schema
from src.extract.openai_client import _check_schema_limits


@pytest.mark.parametrize(
    ("case", "saved"), direct_runs.case_paths(direct_runs.EXAMPLES), ids=lambda p: p.stem
)
def test_saved_direct_inputs_and_replay(case, saved, monkeypatch):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    pair = direct_runs.read_pair(case)
    run = direct_runs.replay_direct(saved, pair)
    schema = make_direct_schema(read_dialogue(pair["chat_text"], {"people": pair["people"]}))
    _check_schema_limits(schema)
    assert run.status in {"ok", "questions_only", "all_validation_held", "processing_failed"}
    assert run.prompt_version == "direct-v2" and 1 <= len(run.attempts) <= 2
    assert run.execution["options"] == OLLAMA_OPTIONS


def test_missing_snapshot_never_calls_without_live(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    case, saved = direct_runs.case_paths(direct_runs.EXAMPLES)[0]
    monkeypatch.setattr(direct_runs, "case_paths", lambda _: [(case, tmp_path / saved.name)])
    assert direct_runs.main([]) == 2
    assert not (tmp_path / saved.name).exists()
    assert "저장본" in capsys.readouterr().err


def test_local_batch_rejects_api_execution_even_with_qwen_id(tmp_path, monkeypatch, capsys):
    case, saved = direct_runs.case_paths(direct_runs.EXAMPLES)[0]
    data = json.loads(saved.read_text(encoding="utf-8"))
    data["execution"] = {"provider": "openai", "digest": None, "options": {}}
    dest = tmp_path / saved.name
    dest.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(direct_runs, "case_paths", lambda _: [(case, dest)])
    assert direct_runs.main([]) == 2
    assert f"{dest.name}.execution.provider" in capsys.readouterr().err


def test_live_uses_only_local_client_and_existing_snapshot_replays(
    tmp_path, monkeypatch, mt_direct
):
    case, saved = direct_runs.case_paths(direct_runs.EXAMPLES)[0]
    dest = tmp_path / saved.name
    monkeypatch.setattr(direct_runs, "case_paths", lambda _: [(case, dest)])
    monkeypatch.setattr(
        direct_runs, "_execution", lambda: dict(digest="0" * 64, options=OLLAMA_OPTIONS)
    )
    calls = []

    def local_call(self, *, messages, schema):
        calls.append(messages)
        return ModelAttempt(json.dumps(mt_direct), self.model, 0, {"prompt_eval_count": 0})

    monkeypatch.setattr(direct_runs.OllamaClient, "call", local_call)
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    assert direct_runs.main(["--live"]) == 0 and len(calls) == 1
    before = dest.read_bytes()
    assert direct_runs.main([]) == direct_runs.main(["--live"]) == 0
    assert dest.read_bytes() == before and len(calls) == 1


def test_live_reads_digest_for_each_new_case(tmp_path, monkeypatch, mt_direct):
    case, _ = direct_runs.case_paths(direct_runs.EXAMPLES)[0]
    paths = [(case, tmp_path / f"run{i}.json") for i in range(2)]
    monkeypatch.setattr(direct_runs, "case_paths", lambda _: paths)
    digests = iter(["a" * 64, "b" * 64])
    monkeypatch.setattr(
        direct_runs, "_execution", lambda: dict(digest=next(digests), options=OLLAMA_OPTIONS)
    )
    monkeypatch.setattr(
        direct_runs.OllamaClient,
        "call",
        lambda self, **kw: ModelAttempt(json.dumps(mt_direct), self.model, 0, {}),
    )
    assert direct_runs.main(["--live"]) == 0
    assert [json.loads(p.read_text(encoding="utf8"))["execution"]["digest"] for _, p in paths] == [
        "a" * 64,
        "b" * 64,
    ]
    assert direct_runs.main([]) == direct_runs.main(["--live"]) == 0
