import pytest

from src.demo import read_analysis
from src.extract.direct_runs import EXAMPLES, read_pair
from src.extract.snapshot import replay_snapshot
from src.formula.tree import FormatError

MT = EXAMPLES / "mt.json"
API_RUNS = EXAMPLES / "api_runs"


@pytest.mark.parametrize(
    ("filename", "prompt", "seconds", "input_tokens", "output_tokens"),
    [
        ("mt_slots_gpt.json", "v1", 21.6, 4523, 1119),
        ("mt_direct_gpt.json", "direct-v2", 16.13762970000971, 5276, 1110),
    ],
)
def test_api_snapshot_replays_recorded_attempt(
    filename, prompt, seconds, input_tokens, output_tokens, monkeypatch
):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("네트워크 연결"))
    path = API_RUNS / filename
    run = replay_snapshot(path, expected_input=read_pair(MT))
    (attempt,) = run.attempts
    assert run.requested_model_id == run.model_id == attempt.model_id == "gpt-6.2-astra"
    assert run.prompt_version == prompt and run.counts["retry_count"] == 0
    assert attempt.elapsed_seconds == seconds and attempt.error is None
    assert attempt.usage == {"input_tokens": input_tokens, "output_tokens": output_tokens}
    if prompt == "direct-v2":
        assert run.execution == {"provider": "openai", "digest": None, "options": {}}
        assert attempt.raw_text.count("\n") == 99 and "\r" not in attempt.raw_text
    result = read_analysis(MT, snapshot_path=path)
    assert result["on"] is not None and result["off"] is not None


@pytest.mark.parametrize("filename", ["mt_slots_gpt.json", "mt_direct_gpt.json"])
@pytest.mark.parametrize("field", ["case_id", "chat_text", "people"])
def test_api_snapshot_rejects_mismatched_pair(filename, field):
    pair = read_pair(MT)
    pair[field] = pair[field][::-1]
    with pytest.raises(FormatError) as error:
        replay_snapshot(API_RUNS / filename, expected_input=pair)
    assert error.value.path == f"snapshot.{field}"
