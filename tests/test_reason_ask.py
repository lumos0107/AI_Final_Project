"""5단계: 요청을 식으로 세우고, 계산하고, Lean으로 검증해 돌려주는 흐름."""

import json
from contextlib import closing

import pytest
from test_reason_lean import fake_output, needs_lean
from test_reason_rules import atom, calc_of, op
from test_stage_two_demos import demo_input

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import CallFailure
from src.formula.tree import Count, evaluate
from src.reason import lean
from src.reason.ask import (
    RETRIES,
    FakeFormulator,
    FormulationError,
    answer_formula,
    answer_request,
    describe,
    judge_all,
    read_formulation,
)
from src.reason.inputs import build_input

A = {"op": "atom", "id": "a"}
B = {"op": "atom", "id": "b"}


def small():
    """a이면 b(m1), x(m2, 전해 들은 말), x이면 a(m3). 넣으면 b가 참, 빼면 미정."""
    return calc_of(
        [
            (op("imp", atom("a"), atom("b")), ["m1"], False),
            (atom("x"), ["m2"], True),
            (op("imp", atom("x"), atom("a")), ["m3"], False),
        ],
        dict(a="target", b="target", c="target", x="external"),
    )


def judge_b(premises=None):
    return dict(kind="judge", goal=B, premises=premises)


def test_formulation_is_checked_against_the_lists():
    calc = small()
    form = read_formulation(dict(kind="condition", goal=B, premises=["s1", "s3"]), calc)
    assert (form.kind, form.goal, form.premise_ids) == ("condition", atom("b"), ("s1", "s3"))
    assert read_formulation(judge_b(), calc).premise_ids is None
    cases = [
        ([], "객체"),
        (dict(kind="judge", goal=B), "premises: 빠졌습니다"),
        (judge_b() | dict(note=1), "note: 모르는 이름"),
        (dict(kind="ask", goal=B, premises=None), "kind"),
        (dict(kind=[], goal=B, premises=None), "kind"),
        (dict(kind="judge", goal={"op": "atom", "id": "zz"}, premises=None), "없는 원자입니다: zz"),
        (dict(kind="judge", goal={"op": "xor", "args": [A, B]}, premises=None), "goal.op"),
        (dict(kind="judge", goal={"op": "not", "args": [A, B]}, premises=None), "goal.args"),
        (judge_b([]), "비어 있지 않은"),
        (judge_b(["s1", "s9"]), "premises[1]: 활성 명제 목록에 없습니다"),
        (judge_b(["s1", "s1"]), "두 번"),
    ]
    for data, word in cases:
        with pytest.raises(FormulationError) as error:
            read_formulation(data, calc)
        assert word in str(error.value), data
    # 틀린 곳을 한 번에 모두 알린다.
    with pytest.raises(FormulationError) as error:
        read_formulation(dict(kind="x", goal={"op": "atom", "id": "zz"}, premises=["s9"]), calc)
    assert len(error.value.errors) == 3


def test_formula_is_shown_as_an_easy_sentence():
    calc = small()
    assert describe(op("not", atom("a")), calc) == "“a”는 사실이 아니다"
    assert describe(op("imp", op("and", atom("a"), atom("x")), atom("b")), calc) == (
        "만약 (“a” 그리고 “x”)라면 “b”"
    )
    assert describe(op("or", atom("a"), op("iff", atom("b"), atom("c"))), calc) == (
        "“a” 또는 (“b”와 “c”는 참·거짓이 같다)"
    )
    assert (
        describe(Count((atom("a"), atom("b")), "ge", 2), calc)
        == "“a”, “b” 가운데 참인 것이 2개 이상"
    )
    # 그리고·또는 안의 부정은 그 칸 안에만 걸리게 괄호로 묶는다.
    assert describe(op("and", atom("a"), op("not", atom("b"))), calc) == (
        "“a” 그리고 (“b”는 사실이 아니다)"
    )


@needs_lean
def test_request_gives_the_same_result_as_the_formula_entered_directly():
    calc = small()
    model = FakeFormulator([judge_b()])
    asked = answer_request(calc, " b가 맞아? ", model)
    direct = answer_formula(calc, judge_b())
    assert asked["request"] == "b가 맞아?" and asked["status"] == "answered"
    assert {k: v for k, v in asked.items() if k != "request"} == direct
    # 돌려준 식은 그대로 다시 넣을 수 있고, 같은 답이 나온다.
    assert answer_formula(calc, asked["formulation"]) == direct
    (request,) = model.requests
    context = json.loads(request.messages()[1]["content"])
    assert context["request"] == "b가 맞아?"
    assert [a["id"] for a in context["atoms"]] == ["a", "b", "c", "x"]
    assert [p["id"] for p in context["premises"]] == ["s1", "s2", "s3"]
    assert context["premises"][0]["said_by"] == "p1"
    assert request.schema["required"] == ["kind", "goal", "premises"]

    assert asked["formulation_text"] == (
        "“b”: 참인지, 거짓인지, 정해지지 않았는지 판정합니다. 활성 명제를 모두 씁니다."
    )
    on, off = asked["on"], asked["off"]
    assert (on["value"], on["evidence"]) == (True, ["m1", "m2", "m3"])
    assert off["value"] is None and off["active_premise_ids"] == ["s1", "s3"]
    assert asked["changed"] is True and asked["tries"] == []
    assert asked["lean"]["status"] == "passed" and asked["lean"]["version"] == "4.36.0"
    assert {c["got"] for c in asked["lean"]["claims"]} == {"proved", "counterexample"}
    assert asked["lean"]["source"].count("theorem ") == len(asked["lean"]["claims"]) == 6


@needs_lean
def test_wrong_goal_shows_a_counterexample_that_fits_the_original_formulas():
    calc = small()
    result = answer_formula(
        calc, dict(kind="judge", goal={"op": "and", "args": [B, A]}, premises=["s1"])
    )
    assert result["status"] == "answered" and result["on"]["value"] is None
    found = result["on"]["counterexample"]
    model = found["assignment"]
    assert set(model) == {"a", "b", "c", "x"}
    assert evaluate(op("imp", atom("a"), atom("b")), model)
    assert not (model["a"] and model["b"])
    assert found["text"].count(":") == 4 and "a: " in found["text"]
    assert "s1만 씁니다" in result["formulation_text"]
    # 확정 참에는 반례가 없다.
    assert "counterexample" not in answer_formula(calc, judge_b())["on"]


@needs_lean
def test_condition_request_verifies_that_no_one_atom_condition_is_enough():
    calc = calc_of(
        [
            (op("imp", op("and", atom("a"), atom("x")), atom("b")), ["m1"], False),
            (op("imp", atom("c"), atom("a")), ["m2"], False),
        ],
        dict(a="target", b="target", c="target", x="external"),
    )
    result = answer_formula(calc, dict(kind="condition", goal=B, premises=None))
    on = result["on"]
    # 조건은 길이 1이라 a와 x가 함께 있어야 하는 b는 찾지 못함이고,
    # 원자 하나짜리 후보 여섯이 모두 모자라다는 것을 Lean이 확인한다.
    assert on["condition_status"] == "not_found" and on["conditions"] == []
    about = [c["about"] for c in result["lean"]["claims"] if c["name"].startswith("on_")]
    assert about.count("조건을 더하면 목표가 참으로 정해진다") == 0
    assert about.count("이 조건을 더해도 목표가 거짓인 경우가 남는다") == 6
    found = answer_formula(calc, dict(kind="condition", goal=A, premises=None))["on"]
    assert [c["formula"] for c in found["conditions"]] == [{"op": "atom", "id": "c"}]
    assert result["lean"]["status"] == "passed" and result["changed"] is False

    none = answer_formula(
        calc, dict(kind="condition", goal={"op": "atom", "id": "c"}, premises=None)
    )
    assert none["on"]["condition_status"] == "not_found"
    known = answer_formula(small(), dict(kind="condition", goal=B, premises=None))
    assert known["on"]["condition_status"] == "already_true"
    assert known["off"]["condition_status"] == "found" and known["changed"] is True


@needs_lean
def test_bad_formulation_is_sent_back_with_its_errors():
    calc = small()
    bad = dict(kind="judge", goal={"op": "atom", "id": "nobody"}, premises=None)
    model = FakeFormulator([CallFailure("모델 서버 HTTP 500"), "{", bad, judge_b()])
    result = answer_request(calc, "b가 맞아?", FakeFormulator([bad, judge_b()]))
    assert result["status"] == "answered" and result["on"]["value"] is True
    assert result["tries"] == [
        dict(attempt=1, stage="formulation", errors=["goal: 목록에 없는 원자입니다: nobody"])
    ]
    # 옮길 수 없다는 답은 다시 묻지 않는다.
    none = FakeFormulator([dict(kind="none", goal=None, premises=None), judge_b()])
    gave_up = answer_request(calc, "내일 비 와?", none)
    assert gave_up["status"] == "not_formulated" and len(none.requests) == 1
    failed = answer_request(calc, "b가 맞아?", model)
    assert failed["status"] == "formulation_failed" and "on" not in failed
    assert [t["stage"] for t in failed["tries"]] == ["call", "formulation", "formulation"]
    first, second, third = model.requests
    assert len(first.messages()) == 2
    assert len(second.messages()) == 2
    assert third.messages()[2] == {"role": "assistant", "content": "{"}
    assert "JSON으로 읽을 수 없습니다" in third.messages()[3]["content"]


def test_lean_failure_goes_back_to_formulation_then_reports_verification_failure():
    calc = small()
    runs = []

    def timeout(source):
        runs.append(source)
        return None

    model = FakeFormulator([judge_b()] * 5)
    result = answer_request(calc, "b가 맞아?", model, runner=timeout)
    assert result["status"] == "verification_failed" and "on" not in result
    assert len(runs) == len(model.requests) == RETRIES + 1 == 3
    assert [t["stage"] for t in result["tries"]] == ["lean"] * 3
    assert result["tries"][0]["errors"][0].startswith("Lean 시간 초과")
    assert "Lean 시간 초과" in model.requests[1].messages()[3]["content"]

    def broken(source):
        return "error: unknown package 'Std'"

    direct = answer_formula(calc, judge_b(), runner=broken)
    assert direct["status"] == "verification_failed" and len(direct["tries"]) == 3
    assert direct["tries"][0]["errors"] == ["Lean 오류: on_1 error: unknown package 'Std'"]
    whole = judge_all(calc, runner=broken)
    assert whole["status"] == "verification_failed" and len(whole["tries"]) == 3
    assert not {"on", "off", "changed_targets", "lean"} & set(whole)


def test_failure_kind_follows_the_last_attempt_that_reached_a_stage():
    calc = small()
    model = FakeFormulator([judge_b(), "{", CallFailure("끊김")])
    result = answer_request(calc, "b가 맞아?", model, runner=lambda source: None)
    assert [t["stage"] for t in result["tries"]] == ["lean", "formulation", "call"]
    assert result["status"] == "formulation_failed"
    # 호출이 실패해도 앞 답과 그 오류는 다음 시도에 다시 간다.
    model = FakeFormulator(["{", CallFailure("끊김"), judge_b()])
    result = answer_request(calc, "b가 맞아?", model, runner=lambda source: None)
    third = model.requests[2].messages()
    assert third[2]["content"] == "{" and "JSON으로 읽을 수 없습니다" in third[3]["content"]
    assert result["status"] == "verification_failed"
    assert len(judge_all(calc, runner=lambda source: None)["tries"]) == RETRIES + 1


def test_lean_result_that_differs_from_the_calculation_is_a_failure_not_an_answer():
    calc = small()

    def disagrees(source):
        """확정 참이라 계산한 목표에 Lean이 반례를 냈다고 꾸민다."""
        spans = [
            (i, i, line.split()[1])
            for i, line in enumerate(source.splitlines(), 1)
            if line.startswith("theorem ")
        ]
        found = lean.FOUND + ", consider the following assignment:\na = false\n"
        return fake_output(spans, {"on_2": found})

    result = answer_formula(calc, judge_b(), runner=disagrees)
    assert result["status"] == "verification_failed"
    assert result["tries"][0]["errors"] == ["Lean 결과가 계산과 다름: on_2 counterexample"]

    def passes_everything(source):
        """미정이라 계산한 목표를 Lean이 증명했다고 꾸민다. 반례가 없으니 계산과 다르다."""
        return fake_output([], {})

    wrong = answer_formula(calc, judge_b(["s1"]), runner=passes_everything)
    assert wrong["status"] == "verification_failed"
    assert "계산과 다름" in wrong["tries"][0]["errors"][0]

    def invented(source):
        """Lean이 낸 반례가 원래 식에 넣으면 맞지 않는 경우."""
        spans = [
            (i, i, line.split()[1])
            for i, line in enumerate(source.splitlines(), 1)
            if line.startswith("theorem ")
        ]
        found = lean.FOUND + ", consider the following assignment:\na = true\nb = false\n"
        return fake_output(spans, {"on_3": found, "off_6": found})

    assert answer_formula(calc, judge_b(["s1"]), runner=invented)["status"] == "verification_failed"


@needs_lean
@pytest.mark.parametrize(
    ("name", "upto", "statuses"),
    [
        ("mt", None, ("normal", "normal")),
        ("pottery_fee", None, ("normal", "normal")),
        ("table_instruction", 3, ("conflict", "conflict")),
        ("table_instruction", None, ("normal", "normal")),
    ],
)
def test_every_conclusion_of_the_demos_passes_lean(db, name, upto, statuses):
    messages, reader = demo_input(name)
    for message in messages[:upto]:
        append_message(db, **message, reader=reader)
    calc = build_input(db)
    result = judge_all(calc)
    assert result["status"] == "answered" and result["tries"] == []
    assert (result["on"]["status"], result["off"]["status"]) == statuses
    assert all(c["got"] == c["expect"] for c in result["lean"]["claims"])
    for mode in ("on", "off"):
        for key, answer in result[mode]["judgments"].items():
            # 확정 참이 아닌 결론에는 "참이다"의 반례가 붙고, 그 반례는 활성 명제를 지킨다.
            assert ("counterexample" in answer) == (answer["value"] is not True)
            if answer["value"] is not True:
                model = answer["counterexample"]["assignment"]
                assert model[key] is False
                active = [p for p in calc.premises if mode == "on" or not p.hearsay]
                assert all(evaluate(p.formula, model) for p in active)
    if name == "mt":
        assert len(result["changed_targets"]) == 3
        assert "(decide (" not in result["lean"]["source"]


@needs_lean
def test_count_premise_is_verified_by_lean():
    calc = calc_of(
        [
            (
                op("imp", Count((atom("b"), atom("c"), atom("d")), "ge", 2), atom("a")),
                ["m1"],
                False,
            ),
            (atom("b"), ["m2"], False),
            (atom("c"), ["m3"], False),
        ],
        dict(a="target", b="target", c="target", d="target"),
    )
    result = judge_all(calc)
    assert result["status"] == "answered" and result["on"]["judgments"]["a"]["value"] is True
    assert "(decide (2#2 ≤ (bif «b» then 1#2 else 0#2)" in result["lean"]["source"]
    goal = {"op": "count", "args": [A, B, {"op": "atom", "id": "d"}], "cmp": "le", "k": 1}
    asked = answer_formula(calc, dict(kind="judge", goal=goal, premises=None))
    assert asked["status"] == "answered" and asked["on"]["value"] is False
    assert asked["formulation_text"].startswith("“a”, “b”, “d” 가운데 참인 것이 1개 이하")


def mt_db(tmp_path):
    path = tmp_path / "mt.sqlite"
    with closing(create_dialogue(path, "mt")) as db:
        messages, reader = demo_input("mt")
        for message in messages:
            append_message(db, **message, reader=reader)
    return path


def test_command_checks_arguments_without_lean(tmp_path, capsys, monkeypatch):
    from src.reason.__main__ import main

    # Lean이 없는 환경에서도 인수 검사와 계산 입력 출력은 시험한다.
    monkeypatch.setattr(lean, "lean_command", lambda: None)
    path = mt_db(tmp_path)
    assert main([str(path), "--input"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [p["id"] for p in data["premises"]] == ["m2.s1", "m3.s1", "m4.s1", "m5.s1"]
    assert main([str(path), "--ask", "준호 가?"]) == 2
    assert "--responses" in capsys.readouterr().err
    unknown = '{"kind":"judge","goal":{"op":"atom","id":"x"},"premises":null}'
    assert main([str(path), "--formula", unknown]) == 2
    assert "없는 원자" in capsys.readouterr().err
    assert main([str(path), "--ask", "준호 가?", "--input"]) == 2
    assert main([str(tmp_path / "missing.sqlite")]) == 2


@needs_lean
def test_command_answers_a_request_and_a_direct_formula(tmp_path, capsys):
    from src.reason.__main__ import main

    path = mt_db(tmp_path)
    junho = {"op": "atom", "id": "dlg_p4_attend_e1"}
    formula = dict(kind="judge", goal=junho, premises=None)
    replies = tmp_path / "replies.json"
    replies.write_text(json.dumps([formula]), encoding="utf-8")
    lean_file = tmp_path / "check.lean"
    asked_args = [str(path), "--ask", "준호 가?", "--responses", str(replies)]
    assert main([*asked_args, "--lean-file", str(lean_file)]) == 0
    asked = json.loads(capsys.readouterr().out)
    assert asked["formulation_text"].startswith("“준호가 이번 주 금요일 MT에 참석한다”")
    assert (asked["on"]["value"], asked["on"]["evidence"]) == (True, ["m2", "m3", "m4", "m5"])
    assert asked["off"]["value"] is None and "교수가" in asked["off"]["counterexample"]["text"]
    assert asked["lean"]["status"] == "passed" and "source" not in asked["lean"]
    assert lean_file.read_text(encoding="utf-8").startswith("import Std.Tactic.BVDecide")

    assert main([str(path), "--formula", json.dumps(formula)]) == 0
    direct = json.loads(capsys.readouterr().out)
    assert {k: v for k, v in asked.items() if k != "request"} == direct

    assert main([str(path)]) == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["on"]["status"] == "normal" and len(shown["changed_targets"]) == 3
    assert shown["lean"]["status"] == "passed"
    assert main([str(path), "--formula", json.dumps(formula | dict(kind="condition"))]) == 0
    found = json.loads(capsys.readouterr().out)["off"]
    assert found["condition_status"] == "found"
    assert [c.get("label") for c in found["conditions"]] == [None, "가정할 상황"]


def test_empty_dialogue_says_there_is_nothing_to_verify_without_running_lean():
    def not_called(source):
        raise AssertionError("확인할 것이 없으면 Lean을 부르지 않는다")

    result = judge_all(calc_of([], {}), runner=not_called)
    assert result["status"] == "answered"
    assert result["lean"]["status"] == "nothing" and "version" not in result["lean"]
    assert result["lean"]["claims"] == [] and result["tries"] == []


def test_command_refuses_to_write_the_lean_file_over_the_input_db(tmp_path, capsys):
    from src.reason.__main__ import main

    path = tmp_path / "d.sqlite"
    create_dialogue(path, "d").close()
    same = tmp_path / "." / "d.sqlite"
    assert main([str(path), "--lean-file", str(same)]) == 2
    assert "Lean 파일" in capsys.readouterr().err
    assert path.read_bytes().startswith(b"SQLite format 3")
