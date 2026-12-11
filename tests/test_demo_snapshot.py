import json
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import pytest

from src import demo
from src.extract.client import ModelCallError
from src.extract.dialogue import read_dialogue
from src.extract.retry import run_slot_filling
from src.extract.snapshot import replay_snapshot, save_snapshot
from src.formula.tree import FormatError

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
MT = EXAMPLES / "mt.json"
SAVED = EXAMPLES / "mt_qwen2_5_7b.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def cli(case, saved):
    return demo.main([str(case), "--offline", "--snapshot", str(saved)])


@pytest.fixture
def make_snapshot(tmp_path, mt_example, mt_dialogue, mt_output, scripted_client):
    mt_example = deepcopy(mt_example)
    people = load(EXAMPLES / "mt_people.json")

    def make(status):
        replies = [mt_output]
        if status == "processing_failed":
            replies = [ModelCallError("시험용 연결 실패")]
        elif status == "questions_only":
            for row in mt_output["messages"]:
                row.update(
                    items=[], empty={"reason": "question", "note": None, "merged_into": None}
                )
        elif status in ("all_validation_held", "meaning_held"):
            for row in mt_output["messages"][1:]:
                item = row["items"][0]
                item.update(results=[], conditions=[], condition_kind=None, join=None)
                if status == "meaning_held":
                    item.update(status="held", hold_reason="뜻이 불분명함")
            if status == "all_validation_held":
                replies.insert(0, "?")
        run = run_slot_filling(mt_dialogue, scripted_client(*replies))
        assert run.status == ("ok" if status == "meaning_held" else status)
        saved = tmp_path / "saved.json"
        save_snapshot(
            saved, case_id="mt", chat_text=mt_dialogue.source_text, people_data=people, result=run
        )
        data = dict(mt_example, chat_text=mt_dialogue.source_text, people=people["people"])
        return write(tmp_path / "mt.json", data), saved

    return make


@pytest.mark.parametrize(
    "status", ["ok", "processing_failed", "all_validation_held", "questions_only", "meaning_held"]
)
def test_snapshot_status_controls_judge(status, make_snapshot, capsys, monkeypatch):
    case, saved = make_snapshot(status)
    monkeypatch.setattr("socket.socket.connect", lambda *_: pytest.fail("저장본에서 연결"))
    run = replay_snapshot(saved)
    with (
        patch.object(demo, "replay_snapshot", return_value=run),
        patch.object(demo, "judge", wraps=demo.judge) as judge,
    ):
        code = cli(case, saved)
    out = capsys.readouterr().out
    assert out.startswith("입력: 저장한 모델 출력\n파일: mt.json\n요청 모델 ID: test-model\n")
    assert "지시문 판: v1" in out
    if status in ("processing_failed", "all_validation_held"):
        judge.assert_not_called()
        assert code == 3 and "전언 켬" not in out and "미정" not in out
        if status == "processing_failed":
            assert "처리 실패: attempts[0] | 시험용 연결 실패" in out
            assert "응답 모델 ID: 응답 전 실패" in out and "전제 수: 산출 불가" in out
        else:
            assert "모든 항목이 검사에서 보류됨" in out and "전제 수: 0" in out
            assert run.counts["processing_failed"] == 0
    else:
        assert [call.args[1].hearsay for call in judge.call_args_list] == ["on", "off"]
        assert all(call.args[0] is run.case for call in judge.call_args_list)
        assert "응답 모델 ID: test-model" in out and "사건 표: 저장본 run.events" in out
        assert code == (0 if status == "ok" else 1)
        if status != "ok":
            assert "전제 수: 0" in out and "미정" in out


@pytest.mark.parametrize(
    "change,path",
    [
        ("case_id", "snapshot.case_id"),
        ("chat_text", "snapshot.chat_text"),
        ("people", "snapshot.people"),
        ("alias", "snapshot.people"),
        ("raw", "attempts"),
        ("final", "final_slots"),
        ("broken", "snapshot"),
        ("absent", "saved.json"),
    ],
)
def test_snapshot_errors_before_judgment(make_snapshot, change, path, capsys):
    case, saved = make_snapshot("ok")
    data = load(saved)
    if change == "case_id":
        data["case_id"] += "x"
    elif change == "chat_text":
        data["chat_text"] += "\n"
    elif change == "people":
        data["people"].reverse()
    elif change == "alias":
        data["people"][0]["aliases"].append("새 별칭")
    elif change == "raw":
        data["attempts"][0]["raw_text"] = "?"
    elif change == "final":
        data["final_slots"]["origin"] = "manual"
    write(saved, data)
    if change == "absent":
        saved.unlink()
    if change == "broken":
        saved.write_text("{", encoding="utf-8")
    assert cli(case, saved) == 2
    assert path in capsys.readouterr().err


@pytest.mark.parametrize("status", ["processing_failed", "all_validation_held"])
@pytest.mark.parametrize("change", ["pair", "counts", "expected"])
def test_input_errors_precede_skipping(status, change, make_snapshot, capsys):
    case, saved = make_snapshot(status)
    if change == "expected":
        data = load(case)
        del data["expected"]["off"]["people"]
        write(case, data)
    else:
        data = load(saved)
        if change == "pair":
            data["case_id"] = "other"
        else:
            data["counts"]["retry_count"] += 1
        write(saved, data)
    assert cli(case, saved) == 2
    assert "입력 오류" in capsys.readouterr().err


def test_snapshot_uses_model_case_and_events(make_snapshot):
    case, saved = make_snapshot("ok")
    data = load(case)
    data["case"]["events"][0]["name"] = "다른 사건 이름"
    data["case"]["premises"].clear()
    write(case, data)
    result = demo.read_analysis(case, snapshot_path=saved)
    assert result["events"] == result["case"]["events"] != data["case"]["events"]
    assert result["on"]["active_premise_ids"] == data["expected"]["on"]["active_premise_ids"]
    assert result["comparison"]["status"] == "mismatch"


def test_other_case_and_snapshot_without_offline(capsys):
    assert cli(EXAMPLES / "regression" / "d05.json", SAVED) == 2
    assert "snapshot.case_id" in capsys.readouterr().err
    assert demo.main([str(MT), "--snapshot", str(SAVED)]) == 2


@pytest.mark.parametrize("status", ["ok", "processing_failed"])
@pytest.mark.parametrize(
    ("key", "reason"),
    [
        ("case_id", "사례 파일과 다른 사례의 저장본입니다"),
        ("chat_text", "사례 파일의 원문과 다릅니다"),
        ("people", "사례 파일의 사람 목록과 다릅니다"),
        ("aliases", "사례 파일의 사람 목록과 다릅니다"),
    ],
)
def test_snapshot_pair_diagnostics_in_file_and_analyze(make_snapshot, status, key, reason, capsys):
    case, saved = make_snapshot(status)
    run = replay_snapshot(saved)
    data = load(case)
    if key == "people":
        data["people"].reverse()
    elif key == "aliases":
        data["people"][0]["aliases"].append("다른 별명")
    else:
        data[key] += " "
    field = "people" if key == "aliases" else key
    write(case, data)
    assert cli(case, saved) == 2
    assert f"snapshot.{field}: {reason}" in capsys.readouterr().err
    with pytest.raises(FormatError) as error:
        demo.analyze(
            data,
            chat_text=data["chat_text"],
            people_data={"people": data["people"]},
            file_name=case.name,
            input_source="saved",
            run=run,
        )
    assert str(error.value) == f"snapshot.{field}: {reason}"


def test_bom_external_chat_pairs_with_saved_output(
    tmp_path, mt_example, mt_output, scripted_client
):
    case = write(tmp_path / "mt.json", mt_example)
    chat = tmp_path / "mt_chat.txt"
    chat.write_text(
        (EXAMPLES / "mt_chat.txt").read_text(encoding="utf-8-sig"), encoding="utf-8-sig"
    )
    people = load(EXAMPLES / "mt_people.json")
    write(tmp_path / "mt_people.json", people)
    source = chat.read_text(encoding="utf-8-sig")
    run = run_slot_filling(read_dialogue(source, people), scripted_client(mt_output))
    saved = tmp_path / "saved.json"
    save_snapshot(saved, case_id="mt", chat_text=source, people_data=people, result=run)
    assert cli(case, saved) == 0


def test_snapshot_only_stored_case_is_compared(make_snapshot, capsys):
    case, saved = make_snapshot("ok")
    data = load(case)
    del data["expected"]
    assert cli(write(case, data), saved) == 0
    assert "대조: 일치" in capsys.readouterr().out
    data["case"]["premises"].clear()
    assert cli(write(case, data), saved) == 1
    assert "case.premises" in capsys.readouterr().out


@pytest.mark.parametrize("status", ["ok", "all_validation_held"])
def test_snapshot_reference_requires_manual_origin(make_snapshot, status, capsys):
    case, saved = make_snapshot(status)
    data = load(case)
    data["slots"]["origin"] = "model"
    write(case, data)
    assert cli(case, saved) == 2
    assert "slots.origin" in capsys.readouterr().err


@pytest.mark.parametrize("expected", [{"onn": {}}, {"changed_people": ["?"]}])
def test_invalid_expected_precedes_validation_hold(make_snapshot, expected, capsys):
    case, saved = make_snapshot("all_validation_held")
    data = load(case)
    data["expected"].update(expected)
    assert cli(write(case, data), saved) == 2
    assert "expected." in capsys.readouterr().err


def test_snapshot_option_requires_full_name():
    with pytest.raises(SystemExit) as error:
        demo.main([str(MT), "--offline", "--snap", str(SAVED)])
    assert error.value.code == 2
