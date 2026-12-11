import json
import shutil
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace

import pytest

from src.demo import read_analysis, render
from src.extract import judgment_report as report
from src.extract.dialogue import read_dialogue
from src.extract.judgment_compare import judgment_alignment, judgment_references, score_mode
from src.extract.retry import run_slot_filling
from src.extract.slots import parse_slots
from src.extract.snapshot import save_snapshot
from src.formula.build import build_case
from src.formula.case import Event
from src.formula.tree import FormatError


def answers():
    return {
        "status": "normal",
        "active_premise_ids": ["m2.s1", "m3.s1"],
        "people": {"a": {"value": None}, "b": {"value": False}},
        "external": {"visits_prof_event": {"value": True}},
    }


def aligned():
    return {
        "same_target": True,
        "expected_target": ["attend", "event"],
        "model_target": ["go", "event"],
        "items": {"m2.s7": "m2.s1", "m3.s1": "m3.s1"},
        "ambiguous_atoms": {},
        "atoms": {"go_prof_event": "visits_prof_event"},
    }


def model():
    return dict(
        answers(),
        active_premise_ids=["m3.s1", "m2.s7"],
        external={"go_prof_event": {"value": True}},
    )


def test_known_scores_normalize_ids_and_ignore_active_order():
    scores, diffs = score_mode(answers(), model(), aligned(), "on")
    assert scores == {"status": [1, 1], "active": [1, 1], "people": [2, 2], "external": [1, 1]}
    assert not diffs
    actual = model()
    actual["active_premise_ids"] = ["m2.s1", "m3.s1"]
    actual["people"].pop("a")
    scores, diffs = score_mode(answers(), actual, aligned(), "on")
    assert scores["active"] == [0, 1] and scores["people"] == [1, 2]
    assert "짝 없음(m2.s1)" in diffs[0]["actual"]
    assert {"path": "on.people.a.value", "expected": None} in diffs


def test_status_target_and_optional_denominators():
    gold, actual, align = answers(), model(), aligned()
    conflict = dict(status="conflict", active_premise_ids=[], people={}, external={})
    scores, _ = score_mode(gold, conflict, align, "off")
    assert scores == dict(status=[0, 1], active=[0, 1], people=[0, 2], external=[0, 1])
    scores, _ = score_mode(conflict, actual, align, "off")
    assert scores["people"] is None and scores["external"] is None
    del gold["external"]
    align["same_target"] = False
    scores, diffs = score_mode(gold, actual, align, "off")
    assert scores["people"] == [0, 2] and scores["external"] is None
    assert "판정 대상 다름" in diffs[-1]["path"]


@pytest.mark.parametrize("change", ["missing", "extra", "unmapped", "value", "duplicate", "empty"])
def test_external_requires_full_correspondence(change):
    gold, actual, align = answers(), model(), aligned()
    if change == "missing":
        actual["external"] = {}
    if change in ("extra", "duplicate"):
        actual["external"]["other"] = {"value": True}
        if change == "duplicate":
            align["atoms"]["other"] = "visits_prof_event"
    if change == "unmapped":
        align["atoms"].clear()
        actual["external"] = deepcopy(gold["external"])
    if change == "value":
        actual["external"]["go_prof_event"]["value"] = False
    if change == "empty":
        gold["external"] = actual["external"] = {}
    scores, diffs = score_mode(gold, actual, align, "off")
    assert scores["external"] == [int(change == "empty"), 1]
    assert bool(diffs) == (change != "empty")


@pytest.mark.parametrize("alias", ["declared", "undeclared", "collision"])
def test_atom_alignment_uses_predicate_person_and_event_with_underscores(
    mt_example, mt_dialogue, alias
):
    raw = mt_example["slots"]

    def renamed(pred, event, person):
        data = json.loads(
            json.dumps(raw)
            .replace('"attend"', json.dumps(pred))
            .replace('"mt1"', json.dumps(event))
            .replace('"prof"', json.dumps(person))
        )
        slots = parse_slots(data)

        people = [replace(p, id=person) if p.id == "prof" else p for p in mt_dialogue.people]
        case = build_case(slots, mt_dialogue.messages, people, [Event(event, "MT")])
        return slots, case

    gold, gold_case = renamed("will_attend", "group_mt", "the_prof")
    slots, case = renamed("will_go", "spring_mt", "the_prof")
    if alias == "collision":
        slots.predicates["will_attend"] = slots.predicates["will_go"]
    run = SimpleNamespace(final_slots=slots, case=case, events=case.events)
    aliases = (
        {"predicates": {"will_go": "will_attend"}, "events": {"spring_mt": "group_mt"}}
        if alias != "undeclared"
        else {"predicates": {}, "events": {}}
    )
    align = judgment_alignment(gold, gold_case, run, aliases)
    assert align["same_target"] == (alias != "collision")
    assert align["atoms"].get("will_go_the_prof_spring_mt") == (
        "will_attend_the_prof_group_mt" if alias != "collision" else None
    )
    if alias == "collision":
        assert (
            align["ambiguous_atoms"]["will_go_the_prof_spring_mt"]
            == "will_attend_the_prof_group_mt"
        )
        actual = model()
        actual["external"] = {"will_go_the_prof_spring_mt": {"value": True}}
        scores, diffs = score_mode(answers(), actual, align, "off")
        assert scores["external"] == [0, 1]
        assert any(d.get("target") == "will_attend_the_prof_group_mt" for d in diffs)


def test_totals_and_exclusions_keep_two_failure_reasons():
    scores = {"status": [1, 1], "active": [0, 1], "people": [0, 2], "external": None}
    success = {
        "case_id": "a",
        "automatic": [],
        "snapshot_status": "ok",
        "premise_count": 1,
        "comparison": {"status": "mismatch"},
        "same_target": False,
        "scores": {"on": scores, "off": dict(scores, people=None)},
    }
    failed = {
        "case_id": "b",
        "automatic": None,
        "snapshot_status": "processing_failed",
        "premise_count": None,
        "comparison": {"status": "skipped"},
        "expected_people": {"on": 2, "off": 0},
    }
    held = dict(
        failed,
        case_id="c",
        snapshot_status="all_validation_held",
        premise_count=0,
        expected_people={"on": 3, "off": 1},
    )
    out = report.summarize([success, failed, held])
    for line in (
        "판정 대상 다름 0/2",
        "| b | processing_failed | 산출 불가 | 생략",
        "| c | all_validation_held | 0 | 생략",
        "| 합계 |  |  | 1/1 | 0/1 | 0/2 | 0/0 | 1/1 | 0/1 | 0/0 | 0/0 |",
        "전체 3건, 판정 1건, 처리 실패로 생략 1건, 모든 항목 검사 보류로 생략 1건",
        "켬에서 빠진 설정 2개, 빠진 기대 사람값 5개",
        "끔에서 빠진 설정 2개, 빠진 기대 사람값 1개",
    ):
        assert line in out


def test_report_prints_all_cases_and_uses_single_case_scores(capsys, monkeypatch):
    monkeypatch.setattr("socket.socket.connect", lambda *_: pytest.fail("저장본에서 연결"))
    assert report.main([]) == 0
    out = capsys.readouterr().out
    for case, saved in report.case_paths(report.EXAMPLES):
        result = read_analysis(case, snapshot_path=saved)
        row = next(line for line in out.splitlines() if line.startswith(f"| {case.stem} |"))
        assert row == report.summarize([result]).splitlines()[4]
    assert "전체 15건" in out


def test_invalid_report_input_is_error(tmp_path, monkeypatch, capsys):
    with pytest.raises(FormatError, match="14쌍"):
        report.render_report(tmp_path)

    case, saved = report.case_paths(report.EXAMPLES)[0]
    for name in ("mt_chat.txt", "mt_people.json"):
        shutil.copy(report.EXAMPLES / name, tmp_path / name)
    data = json.loads(case.read_text(encoding="utf-8"))
    del data["expected"]["off"]
    local = tmp_path / case.name
    local.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(report, "case_paths", lambda _: [(local, saved)])
    assert report.main([]) == 2
    assert "mt.json.expected.off" in capsys.readouterr().err


@pytest.mark.parametrize(("gold_count", "model_count"), [(1, 2), (2, 1), (2, 2), (1, 1)])
def test_automatic_only_for_single_event_and_target(gold_count, model_count):
    gold = SimpleNamespace(target=SimpleNamespace(predicate="attend"))
    model = SimpleNamespace(target=SimpleNamespace(predicate="go"), predicates={"go": 1, "read": 2})
    gold_events = [Event("movie1", "영화"), Event("other", "모임")][:gold_count]
    model_events = [Event("movie", "영화"), Event("later", "모임")][:model_count]
    aliases = {"predicates": {}, "events": {}}
    refs = judgment_references(gold, gold_events, model, model_events, aliases)
    preds, events, auto = refs.predicates, refs.events, refs.automatic
    single = gold_count == model_count == 1
    assert (preds["go"], events["movie"]) == (("attend", "movie1") if single else ("go", "movie"))
    assert preds["read"] == "read" and len(auto) == 2 * single
    aliases["predicates"] = {"go": "watch", "read": "study"}
    refs = judgment_references(gold, gold_events, model, model_events, aliases)
    assert refs.predicates == {"go": "watch", "read": "study"}
    assert all(a["kind"] != "서술" for a in refs.automatic)


def test_extra_person_and_unmapped_external_display_key():
    gold, actual, align = answers(), model(), aligned()
    actual["people"]["extra"] = {"value": False}
    gold["external"] = {"대응 불가(extra)": {"value": True}}
    actual["external"] = {"extra": {"value": True}}
    scores, diffs = score_mode(gold, actual, align, "on")
    assert scores["people"] == [2, 2] and scores["external"] == [0, 1]
    assert {"path": "on.people.extra.value", "actual": False} in diffs
    assert any(d.get("unmapped_atom") == "extra" for d in diffs)


def test_mapping_notes_and_canonical_attendance_in_demo_and_report():
    pairs = {p.stem: (p, s) for p, s in report.case_paths(report.EXAMPLES)}
    results = {}
    for key in ("d05", "mt", "hearsay_conflict", "shipping"):
        p, s = pairs[key]
        results[key] = read_analysis(p, snapshot_path=s)
    d05 = "사건 movie → movie1(정답·모델 사건 하나), 서술 go → attend(판정 대상 서술)"
    assert f"자동 대응: {d05}" in render(results["d05"])
    display = deepcopy(results["d05"])
    display["on"]["people"]["gunwoo"]["value"] = True
    assert "건우 확정 참석" in render(display)
    display = deepcopy(results["mt"])
    display["on"]["external"]["attend_prof_mt"]["value"] = False
    assert "외부 사실: 교수 확정 불참" in render(display)
    out = report.summarize(results.values())
    assert f"d05: {d05}" in out and "hearsay_conflict: 없음" in out
    assert "mt: 사건 mt → mt1(정답·모델 사건 하나)" in out
    assert "shipping: 사건 shipping → order_17(정답·모델 사건 하나) · 판정 생략" in out


@pytest.mark.parametrize("change", ["requested_model_id", "response_model_id", "origin"])
def test_report_checks_requested_model_and_gold_file(tmp_path, monkeypatch, change, capsys):
    case, saved = report.case_paths(report.EXAMPLES)[1]
    data = json.loads(case.read_text(encoding="utf-8"))
    recording = json.loads(saved.read_text(encoding="utf-8"))
    if change == "origin":
        data["slots"]["origin"] = "model"
    elif change == "requested_model_id":
        recording["requested_model_id"] = "other-model"
    else:
        recording["model_id"] = "other-model"
        for attempt in recording["attempts"]:
            attempt["model_id"] = "other-model"
    local = tmp_path / case.name
    stored = tmp_path / "saved.json"
    local.write_text(json.dumps(data), encoding="utf-8")
    stored.write_text(json.dumps(recording), encoding="utf-8")
    monkeypatch.setattr(report, "case_paths", lambda _: [(local, stored)])
    assert report.main([]) == (0 if change == "response_model_id" else 2)
    out = capsys.readouterr()
    if change == "response_model_id":
        assert report.MODEL in out.out
    else:
        assert ("slots.origin" if change == "origin" else "requested_model_id") in out.err


def test_two_success_rows_sum_raw_fractions():
    def row(case_id, matched, denominator):
        scores = dict(status=[1, 1], active=[1, 1], people=[matched, denominator], external=None)
        return dict(
            case_id=case_id,
            snapshot_status="ok",
            premise_count=1,
            comparison={"status": "match" if matched == denominator else "mismatch"},
            same_target=True,
            automatic=[],
            scores={"on": scores, "off": scores},
        )

    out = report.summarize([row("first", 1, 2), row("second", 1, 1)])
    assert "| 합계 |  |  | 2/2 | 2/2 | 2/3 | 0/0 | 2/2 | 2/2 | 2/3 | 0/0 |" in out


def test_renumbered_item_from_saved_response_to_report(
    case_response, scripted_client, tmp_path, monkeypatch
):
    data, _, output = case_response("hearsay_conflict")
    data["chat_text"] = "\n".join(data["chat_text"].splitlines()[:2])
    data["slots"]["messages"] = data["slots"]["messages"][:2]
    for mode in ("on", "off"):
        data["expected"][mode] = {
            "status": "normal",
            "active_premise_ids": ["m2.s1"],
            "people": {"garam": {"value": True}, "yun": {"value": None}, "bom": {"value": None}},
        }
    output["messages"] = output["messages"][:2]
    output["messages"][1]["items"][0]["id"] = "m2.s7"
    dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
    client = scripted_client(output)
    client.model = report.MODEL
    run = run_slot_filling(dialogue, client)
    assert [p.id for p in run.case.premises] == ["m2.s7"]
    saved = tmp_path / "saved.json"
    save_snapshot(
        saved,
        case_id=data["case_id"],
        chat_text=data["chat_text"],
        people_data={"people": data["people"]},
        result=run,
    )
    case = tmp_path / (data["case_id"] + ".json")
    case.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(report, "case_paths", lambda _: [(case, saved)])
    assert (
        "| hearsay_conflict | ok | 1 | 1/1 | 1/1 | 3/3 | 해당 없음 | 1/1 | 1/1 | 3/3 | 해당 없음 |"
        in report.render_report()
    )
