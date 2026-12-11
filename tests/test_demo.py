import json
import os
import shutil
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from src.demo import analyze, main, render
from src.reason.judge import Judgment

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
REGRESSION = EXAMPLES / "regression"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def command(path):
    return subprocess.run(
        [sys.executable, "-m", "src.demo", str(path), "--offline"],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


@pytest.fixture
def mt_files(tmp_path):
    for name in ("mt.json", "mt_chat.txt", "mt_people.json"):
        shutil.copyfile(EXAMPLES / name, tmp_path / name)
    return tmp_path / "mt.json"


ON = """전언 켬 · 정상 | 활성 전제 m2.s1, m3.s1, m4.s1, m5.s1
  민수 미정
  지현 확정 참석
  수빈 확정 참석
  준호 확정 참석
  외부 사실: 교수 확정 불참"""
OFF = """전언 끔 · 정상 | 활성 전제 m2.s1, m3.s1, m4.s1
  민수 미정
  지현 미정
  수빈 미정
  준호 미정
  외부 사실: 교수 미정"""


def test_mt_command_from_hand_slots():
    run = command(EXAMPLES / "mt.json")
    assert run.returncode == 0, run.stderr
    assert run.stdout.startswith(
        "입력: 손으로 쓴 칸\n파일: mt.json\n사건 표: 사례 파일 case.events\n"
    )
    assert "m1 민수: 이번 주 금요일 MT 갈 사람?\n  질문\n" in run.stdout
    expected = [
        ("수빈이 MT에 가면 지현이 MT에 간다", "(수빈의 MT 참석 → 지현의 MT 참석)"),
        ("교수가 MT에 안 가면 수빈이 MT에 간다", "(아님(교수의 MT 참석) → 수빈의 MT 참석)"),
        (
            "지현과 수빈이 둘 다 MT에 가면 준호가 MT에 간다",
            "((지현의 MT 참석 ∧ 수빈의 MT 참석) → 준호의 MT 참석)",
        ),
        ("교수가 MT에 못 간다", "아님(교수의 MT 참석)"),
    ]
    for i, (sentence, formula) in enumerate(expected, 2):
        header, premise = run.stdout.split(f"\nm{i} ", 1)[1].splitlines()[:2]
        assert header
        hearsay = "전언" if i == 5 else "전언 아님"
        assert premise == f"  m{i}.s1 | 근거 m{i} | {sentence} | {formula} | {hearsay}"
    assert run.stdout.endswith(f"{ON}\n{OFF}\n바뀐 사람: 지현, 수빈, 준호\n대조: 일치\n")


@pytest.mark.parametrize("path", sorted(REGRESSION.glob("*.json")), ids=lambda path: path.stem)
def test_regression_command(path):
    run = command(path)
    assert run.returncode == 0, run.stdout + run.stderr
    assert "사건 표: 사례 파일 events\n" in run.stdout
    assert run.stdout.endswith("대조: 일치\n")


def test_grouped_lines_and_replaces(capsys):
    assert main([str(REGRESSION / "d05.json"), "--offline"]) == 0
    out = capsys.readouterr().out
    assert "m1 유나: 금요일 저녁에 영화 볼 사람\n  질문" in out
    assert (
        "m3 다은: 혹시 유나 가면\n  합친 곳: m4.s1\nm4 다은: 나도 갈래\n  m4.s1 | 근거 m3, m4"
        in out
    )
    assert out.count("  m4.s1 |") == 1
    assert "replaces=m2.s1" in out.split("  m5.s1 |", 1)[1].splitlines()[0]


@pytest.mark.parametrize(
    ("case_id", "summary"),
    [
        ("direct_conflict", "켬 충돌·끔 충돌"),
        ("hearsay_conflict", "켬 충돌·끔 정상"),
    ],
)
def test_conflict_shows_states(case_id, summary, capsys):
    assert main([str(REGRESSION / f"{case_id}.json"), "--offline"]) == 0
    out = capsys.readouterr().out
    assert "전언 켬 · 전제 충돌 | 활성 전제 m2.s1, m3.s1" in out
    assert out.endswith(f"{summary}\n대조: 일치\n") and "바뀐 사람:" not in out


@pytest.mark.parametrize(
    ("case_id", "fragment"),
    [
        ("shipping", "판매자의 17번 주문 발송 확정 참"),
        ("d06", "m2 채원: 아 저 그 시간에 다른 팀플 회의가ㅠ\n  보류: 같은 시간에 다른 회의"),
        (
            "count",
            "참인 수(소리의 별 관측 모임 참석, 산의 별 관측 모임 참석, "
            "해의 별 관측 모임 참석)가 3명 이상",
        ),
    ],
)
def test_non_attendance_held_and_count_text(case_id, fragment, capsys):
    assert main([str(REGRESSION / f"{case_id}.json"), "--offline"]) == 0
    assert fragment in capsys.readouterr().out


def test_changed_saved_m5_cannot_drive_judgment(mt_files):
    data = read(mt_files)
    m5 = data["case"]["premises"][3]
    assert m5["id"] == "m5.s1"
    m5["formula"] = {"op": "atom", "id": "attend_prof_mt1"}
    run = command(write(mt_files, data))
    assert run.returncode == 1
    assert ON in run.stdout and OFF in run.stdout
    assert "대조: 불일치" in run.stdout and "case.premises[3].formula.op" in run.stdout
    assert "expected.on." not in run.stdout


def test_changed_expected_value_reports_exact_path(mt_files):
    data = read(mt_files)
    data["expected"]["on"]["people"]["subin"]["value"] = False
    run = command(write(mt_files, data))
    assert run.returncode == 1
    assert ON in run.stdout
    assert run.stdout.endswith("  expected.on.people.subin.value | 기대 false | 계산 true\n")


@pytest.mark.parametrize(("table", "key"), [("people", "minsu"), ("external", "attend_prof_mt1")])
def test_normal_id_sets_diagnose_missing_and_extra(mt_files, table, key, capsys):
    data = read(mt_files)
    rows = data["expected"]["off"][table]
    rows["extra"] = rows.pop(key)
    assert main([str(write(mt_files, data)), "--offline"]) == 1
    out = capsys.readouterr().out
    assert f"expected.off.{table}.extra" in out and f"expected.off.{table}.{key}" in out


def test_expected_order_and_optional_fields(mt_files, capsys):
    data = read(mt_files)
    expected = data["expected"]
    expected["changed_people"].reverse()
    del expected["on"]["external"]
    expected["on"]["people"]["subin"]["evidence"] = ["대조 밖"]
    assert main([str(write(mt_files, data)), "--offline"]) == 0
    expected["off"]["active_premise_ids"].reverse()
    expected["changed_people"].remove("subin")
    assert main([str(write(mt_files, data)), "--offline"]) == 1
    out = capsys.readouterr().out
    assert "expected.off.active_premise_ids[0]" in out and "expected.changed_people" in out


def test_conflict_compares_status_and_ordered_active_ids_only(tmp_path, capsys):
    data = read(REGRESSION / "direct_conflict.json")
    on = data["expected"]["on"]
    on.update(conflict_premise_ids=[], evidence=[], people={"irrelevant": None}, external={})
    data["expected"]["changed_people"] = ["irrelevant"]
    path = write(tmp_path / "대화.json", data)
    assert main([str(path), "--offline"]) == 0
    on["active_premise_ids"].reverse()
    assert main([str(write(path, data)), "--offline"]) == 1
    assert "expected.on.active_premise_ids[0]" in capsys.readouterr().out


def test_no_option_or_file(tmp_path, capsys):
    path = str(tmp_path / "없는 사례.json")
    assert main([path]) == 2
    assert capsys.readouterr().err.strip() == "지금은 --offline만 됩니다"
    assert main([path, "--offline"]) == 2
    assert path in capsys.readouterr().err


def test_conflict_answer_against_normal_actual_compares_no_values(mt_files, capsys):
    data = read(mt_files)
    answer = data["expected"]["on"]
    data["expected"]["on"] = {
        "status": "conflict",
        "active_premise_ids": answer["active_premise_ids"],
    }
    data["expected"]["changed_people"] = []
    assert main([str(write(mt_files, data)), "--offline"]) == 1
    differences = capsys.readouterr().out.split("대조: 불일치\n")[1].splitlines()
    assert differences == ['  expected.on.status | 기대 "conflict" | 계산 "normal"']


@pytest.mark.parametrize("contents", [b"{", b"\xff"])
def test_unreadable_case_has_file_diagnostic(tmp_path, capsys, contents):
    path = tmp_path / "대화.json"
    path.write_bytes(contents)
    assert main([str(path), "--offline"]) == 2
    assert str(path) in capsys.readouterr().err


def test_invalid_top_level_events_do_not_fall_back(mt_files, capsys):
    data = read(mt_files)
    data["events"] = None
    assert main([str(write(mt_files, data)), "--offline"]) == 2
    assert "events: 사건 배열" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["mt_chat.txt", "mt_people.json"])
def test_missing_sidecar(mt_files, name, capsys):
    mt_files.with_name(name).unlink()
    assert main([str(mt_files), "--offline"]) == 2
    assert name in capsys.readouterr().err


@pytest.mark.parametrize("missing", ["people", "chat_text"])
def test_partial_inline_input_never_takes_sidecar(mt_files, missing, capsys):
    data = read(mt_files)
    data.update(chat_text="민수: 갈게", people=[])
    del data[missing]
    assert main([str(write(mt_files, data)), "--offline"]) == 2
    assert missing in capsys.readouterr().err


@pytest.mark.parametrize("missing", ["status", "active_premise_ids", "people"])
def test_missing_required_expected_field_precedes_mismatch(mt_files, missing, capsys):
    data = read(mt_files)
    data["expected"]["on"]["status"] = "conflict"
    del data["expected"]["off"][missing]
    assert main([str(write(mt_files, data)), "--offline"]) == 2
    assert f"expected.off.{missing}" in capsys.readouterr().err


def test_no_answers_with_top_level_events(mt_files, capsys):
    data = read(mt_files)
    data["events"] = data.pop("case")["events"]
    del data["expected"]
    assert main([str(write(mt_files, data)), "--offline"]) == 0
    assert capsys.readouterr().out.endswith("대조: 기대값 없음\n")
    del data["events"]
    assert main([str(write(mt_files, data)), "--offline"]) == 2
    assert "case.events" in capsys.readouterr().err


def test_inline_events_take_priority_and_preserve_order():
    data = read(EXAMPLES / "mt.json")
    args = {
        "file_name": "대화.json",
        "input_source": "manual",
        "chat_text": (EXAMPLES / "mt_chat.txt").read_text(encoding="utf-8"),
        "people_data": read(EXAMPLES / "mt_people.json"),
    }
    result = analyze(data, **args)
    assert result["event_source"] == "case.events"
    assert result["case"]["events"] == [{"id": "mt1", "name": "이번 주 금요일 MT"}]
    data["events"] = [{"id": "extra", "name": "다른 행사"}, {"id": "mt1", "name": "금요일 모임"}]
    result = analyze(data, **args)
    assert result["event_source"] == "events" and result["case"]["events"] == data["events"]
    assert result["comparison"]["status"] == "mismatch"


def test_only_hand_reader_requires_manual_origin(tmp_path, capsys):
    data = read(REGRESSION / "d05.json")
    data["slots"]["origin"] = "model"
    path = write(tmp_path / "사례.json", data)
    assert main([str(path), "--offline"]) == 2
    assert "slots.origin" in capsys.readouterr().err
    result = analyze(
        data,
        chat_text=data["chat_text"],
        people_data={"people": data["people"]},
        file_name=path.name,
        input_source="시험 출처",
    )
    assert result["input_source"] == "시험 출처"
    assert result["comparison"] == {"status": "match", "differences": []}
    assert render(json.loads(json.dumps(result))).startswith("입력: 시험 출처\n")


def test_message_items_display_in_numeric_order(tmp_path, capsys):
    data = read(REGRESSION / "direct_conflict.json")
    del data["expected"]
    items = data["slots"]["messages"][1]["items"]
    first = items[0]
    second = deepcopy(first)
    fragment = first["evidence"][0]["fragments"][0]
    before, after = fragment.split(". ", 1)
    first["id"], second["id"] = "m2.s2", "m2.s10"
    first["evidence"][0]["fragments"] = [before]
    second["evidence"][0]["fragments"] = [after]
    items[:] = [second, first]
    assert main([str(write(tmp_path / "순서.json", data)), "--offline"]) == 0
    out = capsys.readouterr().out
    assert out.index("  m2.s2 |") < out.index("  m2.s10 |") < out.index("\nm3 ")


@pytest.mark.parametrize(
    "expected", [{}, {"sources": [], "conditions": {}, "wrong_goal": {}}, {"changed_people": ["a"]}]
)
def test_empty_expected_sections(tmp_path, expected, capsys):
    data = read(REGRESSION / "d05.json")
    data["expected"] = expected
    assert main([str(write(tmp_path / "case.json", data)), "--offline"]) == 0
    assert "대조: 기대값 없음" in capsys.readouterr().out


@pytest.mark.parametrize(
    "invalid,path",
    [
        ({"onn": {}}, "expected.onn"),
        ({"changed_people": 42}, "expected.changed_people"),
        ({"changed_people": ["?"]}, "expected.changed_people[0]"),
    ],
)
def test_expected_header_before_conflict(tmp_path, invalid, path, capsys):
    data = read(REGRESSION / "direct_conflict.json")
    data["expected"].update(invalid)
    assert main([str(write(tmp_path / "case.json", data)), "--offline"]) == 2
    assert path in capsys.readouterr().err


def test_option_requires_full_name():
    with pytest.raises(SystemExit) as error:
        main([str(EXAMPLES / "mt.json"), "--off"])
    assert error.value.code == 2


def test_hand_values_allow_judgment_evidence_and_bom(mt_files, monkeypatch, capsys):
    chat = mt_files.with_name("mt_chat.txt")
    chat.write_text(chat.read_text(encoding="utf-8-sig"), encoding="utf-8-sig")
    original = Judgment.to_data

    def with_evidence(self):
        data = original(self)
        for row in (*data["people"].values(), *data["external"].values()):
            row["evidence"] = ["m2"]
        return data

    monkeypatch.setattr(Judgment, "to_data", with_evidence)
    assert main([str(mt_files), "--offline"]) == 0
    assert "대조: 일치" in capsys.readouterr().out


def test_render_empty_formula_labels_falls_back_to_case_atoms():
    data = read(EXAMPLES / "mt.json")
    result = analyze(
        data,
        file_name="mt.json",
        input_source="manual",
        chat_text=(EXAMPLES / "mt_chat.txt").read_text(encoding="utf-8"),
        people_data=read(EXAMPLES / "mt_people.json"),
    )
    expected = render(result)
    assert "(수빈의 MT 참석 → 지현의 MT 참석)" in expected
    assert render({**result, "formula_labels": {}}) == expected
