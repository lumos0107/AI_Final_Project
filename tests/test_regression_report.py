import json
from copy import deepcopy
from types import SimpleNamespace

import pytest

from src.extract.client import ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.regression_forms import observed_forms
from src.extract.regression_report import (
    EXAMPLES,
    coverage_sites,
    form_rows,
    paired_forms,
    render_report,
)
from src.extract.retry import run_slot_filling
from src.extract.slots import parse_slots
from src.extract.snapshot import save_snapshot

CASES = EXAMPLES / "regression"


def fixture(case_id):
    data = json.loads((CASES / f"{case_id}.json").read_text(encoding="utf-8"))
    dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
    return data, dialogue


def test_all_registered_forms_recognized_in_hand_examples():
    sites = coverage_sites(CASES / "coverage.md")
    observed, paired = {}, {}
    for path in CASES.glob("*.json"):
        data, dialogue = fixture(path.stem)
        slots = parse_slots(data["slots"])
        final = SimpleNamespace(final_slots=slots, validation_held_ids=())
        observed[path.stem], paired[path.stem] = paired_forms(
            slots, final, dialogue.messages, data["id_aliases"]
        )
    for label, total, hits, count, *_ in form_rows(sites, observed, paired):
        assert total >= hits == count > 0, label
    # 당사자가 고친 전언은 지금 부딪히는 발언 쌍에서 빠진다.
    assert "전언 켬에서만 충돌" not in observed["d09"]


@pytest.mark.parametrize("mode", ["paired", "wrong_position", "nowhere", "unpaired"])
def test_two_occurrence_columns_follow_comparator_pairs(mode):
    data, dialogue = fixture("d01")
    gold = parse_slots(data["slots"])
    raw = deepcopy(data["slots"])
    first = raw["messages"][2]["items"][0]
    second = raw["messages"][3]["items"][0]
    first["id"] = "m3.s9"
    if mode == "wrong_position":
        first["condition_kind"], second["condition_kind"] = "if", "only_if"
    if mode == "nowhere":
        first["condition_kind"] = "if"
    if mode == "unpaired":
        first["results"][0]["subject"] = "seoyeon"
    final = SimpleNamespace(final_slots=parse_slots(raw), validation_held_ids=())
    found, pairs = paired_forms(gold, final, dialogue.messages, data["id_aliases"])
    (row,) = form_rows({"때만": [("d01", "m3.s1")]}, {"d01": found}, {"d01": pairs})
    assert row[1:4] == (int(mode != "nowhere"), int(mode == "paired"), 1)
    assert (row[-2] == "어디서도 안 나옴") == (mode == "nowhere")
    assert (row[-1] == "정답 자리에서는 안 나옴") == (mode != "paired")
    if mode == "paired":
        assert row[4] == "d01/m3.s9"


def test_validation_hold_does_not_count_as_meaning_or_amount_hold():
    data, _ = fixture("fee")
    slots = parse_slots(data["slots"])
    found = observed_forms(slots, data["id_aliases"], ("m4.s1",))
    assert "뜻 보류" not in found and "금액 기준 불명 보류" not in found


def test_retained_hearsay_and_source_count_even_on_a_held_item():
    data, _ = fixture("fee")
    item = data["slots"]["messages"][3]["items"][0]
    item.update(hearsay=True, source="unknown")
    found = observed_forms(parse_slots(data["slots"]), data["id_aliases"], (item["id"],))
    assert found["출처 미상 전언"] == {item["id"]}
    assert "뜻 보류" not in found


def test_offline_report_includes_failed_denominators_and_unmatched_rows(tmp_path, scripted_client):
    cases = tmp_path / "regression"
    cases.mkdir()
    runs = tmp_path / "regression_runs" / "qwen2_5_7b"
    runs.mkdir(parents=True)
    data, dialogue = fixture("d01")
    (cases / "d01.json").write_text(json.dumps(data), encoding="utf-8")
    (cases / "coverage.md").write_text("| 때만 | d01 | m3.s1 |\n", encoding="utf-8")
    client = scripted_client(ModelCallError("연결 실패"))
    client.model = "qwen2.5:7b"
    failed = run_slot_filling(dialogue, client)
    save_snapshot(
        runs / "d01.json",
        case_id="d01",
        chat_text=data["chat_text"],
        people_data={"people": data["people"]},
        result=failed,
    )
    report = render_report(tmp_path)
    assert "| d01 | processing_failed | 0 | 0 | 0 | 1 | call_failed |" in report
    assert "| d01 | 비교 불가 | 비교 불가 | 비교 불가 | 비교 불가 | 1 |" in report
    assert "| d01 | condition_kind | 0 | 2 |" in report
    assert "| 합계 | condition_kind | 0 | 2 |" in report
    assert "| 때만 | 0 | 0 | 1 | 없음 | 어디서도 안 나옴 | 정답 자리에서는 안 나옴 |" in report
    assert render_report(tmp_path) == report


def test_report_requires_matching_inventory(tmp_path):
    with pytest.raises(ValueError, match="파일 목록"):
        render_report(tmp_path)
