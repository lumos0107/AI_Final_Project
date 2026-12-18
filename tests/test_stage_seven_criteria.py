"""완성 기준(PRD 10장) 가운데 판정, LLM 세션, 전해 들은 말, 요청, Lean 검증을 맞댄다.

Todo 7-3 ~ 7-7. 아래 단계의 시험이 계산 함수를 따로 보는 것과 달리, 여기서는 사용자가 보는 결과
(src.interface.core가 돌려주는 값, 앱 화면이 그리는 것)를 데모 대화와 사람이 쓴 정답에 맞댄다.
"""

import json
import os
import shutil
import subprocess
from contextlib import closing
from pathlib import Path

import pytest
from test_interface_core import build
from test_reason_lean import needs_lean
from test_stage_three_demos import match_atoms
from test_stage_two_demos import DEMOS, demo_input

from src.app.api import Api
from src.dialogue.db import open_dialogue
from src.dialogue.readers import Reply
from src.formula.tree import evaluate, parse_tree
from src.interface import core

NAMES = ["mt", "pottery_fee", "table_instruction"]
ROOT = Path(__file__).parents[1]
RENDER = Path(__file__).parent / "data" / "app_render_check.js"
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node 명령이 없습니다")
live = pytest.mark.skipif(os.environ.get("CLAUDE_CODE_LIVE") != "1", reason="실제 호출")


def gold(name):
    return json.loads((DEMOS / f"{name}_expected.json").read_text(encoding="utf-8"))


def gold_names(path, name, seq):
    """우리 원자 ID를 사람이 쓴 정답의 원자 이름으로 바꾸는 표."""
    with closing(open_dialogue(path, readonly=True)) as db:
        return match_atoms(db, gold(name)["atoms"], seq)


def targets(path):
    return [a["id"] for a in core.active(path)["atoms"] if a["kind"] == "target"]


def judge_goal(atom, negated=False):
    goal = dict(op="atom", id=atom)
    return dict(kind="judge", goal=dict(op="not", args=[goal]) if negated else goal, premises=None)


class Formulator:
    """정해 둔 식을 돌려주는 식 세우기. 요청 문장이 무엇이든 같은 식을 낸다."""

    options = {}

    def __init__(self, formulation):
        self.formulation = formulation

    def read(self, req):
        return Reply(json.dumps(self.formulation), "fixture")


# 7-3 ---------------------------------------------------------------------


@needs_lean
@pytest.mark.parametrize("name", NAMES)
def test_7_3_judgments_shown_to_the_user_match_the_answers_written_by_hand(tmp_path, name):
    """데모 대화마다 판정(값, 근거 메시지, 바뀐 것)이 사람이 쓴 정답과 같고 Lean 검증을 통과한다."""
    path = build(tmp_path, name)
    judged = core.judge(path)
    want = gold(name)["checkpoints"][-1]
    names = gold_names(path, name, judged["last_seq"])
    assert judged["last_seq"] == want["last_seq"]
    assert (judged["status"], judged["lean"]["status"]) == ("answered", "passed")
    for mode in ("on", "off"):
        assert judged[mode]["status"] == want[mode]["status"] == "normal"
        got = {
            names[atom]: (j["value"], j["evidence"])
            for atom, j in judged[mode]["judgments"].items()
        }
        assert got == {
            atom: (j["value"], j["evidence"]) for atom, j in want[mode]["judgments"].items()
        }
    assert sorted(names[a] for a in judged["changed_targets"]) == sorted(want["changed_targets"])


def test_7_3_demos_cover_every_form_the_criterion_names():
    """정정, 전해 들은 말, 나눠 보낸 말, 뒤에 풀리는 보류, 사건을 말하지 않은 대화, LLM 세션."""
    found = {feature for name in NAMES for feature in gold(name)["features"]}
    assert found >= {"correction", "hearsay", "merge", "release_hold", "no_event", "llm_session"}


# 7-4 ---------------------------------------------------------------------


@needs_lean
def test_7_4_llm_session_keeps_the_valid_instruction_after_compact_and_shows_the_clash(tmp_path):
    """어긋난 LLM 답변은 전제 충돌로 드러나고, 요약 뒤에도 유효한 지시가 근거와 함께 나온다."""
    name = "table_instruction"
    messages, reader = demo_input(name)
    compact_after = gold(name)["compact_after_seq"]
    path = tmp_path / "session.sqlite"
    core.create(path, name)
    seen = {}
    for seq, message in enumerate(messages, 1):
        assert core.add_message(path, **message, reader=reader)["status"] == "processed"
        seen[seq] = core.judge(path)
    roles = [m["role"] for m in messages]
    assert roles[:2] == ["human", "llm"] and len(messages) > compact_after

    # 지시와 어긋난 LLM 답변이 들어오면 결론을 내지 않고, 부딪힌 발언의 메시지를 보여 준다.
    clash = seen[2]
    assert clash["on"]["status"] == clash["off"]["status"] == "conflict"
    assert clash["on"]["judgments"] == {} and clash["on"]["conflict"]["evidence"] == ["m1", "m2"]
    assert (clash["status"], clash["lean"]["status"]) == ("answered", "passed")

    # 요약 뒤(마지막 메시지)에도 지금 유효한 지시가 근거 메시지와 함께 나온다.
    after = core.active(path)
    assert after["last_seq"] == len(messages) > compact_after
    (atom,) = [a for a in after["atoms"] if a["kind"] == "target"]
    kept = [(p["said_by"], p["evidence"], p["formula"]["op"]) for p in after["premises"]]
    speaker = messages[0]["speaker"]
    assert kept == [(speaker, ["m1"], "not"), (kept[1][0], ["m3"], "not")]
    assert [d["reason"] for d in after["dropped"]] == ["corrected"]  # 어긋난 답변은 거둬졌다
    final = seen[len(messages)]
    answer = final["on"]["judgments"][atom["id"]]
    assert (answer["value"], answer["evidence"]) == (False, ["m3"])
    assert (final["status"], final["lean"]["status"]) == ("answered", "passed")


# 7-5 ---------------------------------------------------------------------


@needs_lean
def test_7_5_results_with_and_without_hearsay_differ_where_marked(tmp_path):
    """넣은 결과와 뺀 결과가 함께 오고, 값이 갈린 대상만 바뀐 것으로 표시된다."""
    for name in ("mt", "pottery_fee"):
        path = build(tmp_path / name, name) if (tmp_path / name).mkdir() is None else None
        judged = core.judge(path)
        differs = [
            atom
            for atom in targets(path)
            if judged["on"]["judgments"][atom]["value"] != judged["off"]["judgments"][atom]["value"]
        ]
        assert differs and judged["changed_targets"] == differs
        one = core.formula(path, judge_goal(differs[0]))
        assert one["changed"] is True and one["on"]["value"] != one["off"]["value"]
        same = [a for a in targets(path) if a not in differs]
        if same:
            assert core.formula(path, judge_goal(same[0]))["changed"] is False


@needs_lean
@needs_node
def test_7_5_screen_draws_both_results_side_by_side_and_marks_what_changed(tmp_path):
    """앱 화면 스크립트에 실제 판정 결과를 넣어, 두 결과와 바뀜 표시가 그려지는지 센다."""
    api = Api(tmp_path, reader_factory=lambda: None)
    api.load_demo("mt")
    name = "demo-mt"
    judged = api.judge(name)
    changed = judged["changed_targets"]
    one = api.formula(name, json.dumps(judge_goal(changed[0])))
    given = tmp_path / "given.json"
    given.write_text(json.dumps(dict(view=api.view(name), all=judged, one=one)), encoding="utf-8")
    done = subprocess.run(
        [shutil.which("node"), str(RENDER), str(ROOT / "src/app/web/app.js"), str(given)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    drawn = json.loads(done.stdout)
    for part in ("all", "one"):
        assert (drawn[part]["with_hearsay"], drawn[part]["without_hearsay"]) == (1, 1)
        assert drawn[part]["lean_passed"] == 1 and drawn[part]["lean_failed"] == 0
    # 바뀐 대상마다 두 쪽에 하나씩 표시가 붙고, 바뀌지 않은 대상에는 붙지 않는다.
    assert len(changed) < len(targets(tmp_path / f"{name}.sqlite"))
    assert drawn["all"]["changed_marks"] == 2 * len(changed)
    assert drawn["one"]["changed_marks"] == 2 and drawn["one"]["formulation_text_shown"]


# 7-6 ---------------------------------------------------------------------


@needs_lean
@pytest.mark.parametrize("name", NAMES)
def test_7_6_request_shows_the_formula_as_a_sentence_and_agrees_with_the_direct_formula(
    tmp_path, name
):
    """요청을 문장으로 적으면 세운 식이 쉬운 문장으로 보이고, 같은 식을 직접 넣은 결과와 같다."""
    path = build(tmp_path, name)
    labels = {a["id"]: a["label"] for a in core.active(path)["atoms"]}
    for atom in targets(path):
        for formulation in (judge_goal(atom), judge_goal(atom) | dict(kind="condition")):
            asked = core.ask(path, "결국 어떻게 돼?", formulator=Formulator(formulation))
            direct = core.formula(path, formulation)
            assert asked["status"] == direct["status"] == "answered"
            assert labels[atom].rstrip(".") in asked["formulation_text"]
            for key in ("formulation", "formulation_text", "on", "off", "changed"):
                assert asked[key] == direct[key], (atom, formulation["kind"], key)
            assert asked["lean"]["status"] == "passed"


@live
@needs_lean
@pytest.mark.parametrize(
    ("name", "request_text"),
    [
        ("mt", "결국 준호는 MT에 가?"),
        ("pottery_fee", "유진은 도예 수업을 신청해?"),
        ("table_instruction", "답변에 표를 넣어도 돼?"),
    ],
)
def test_7_6_live_request_in_a_sentence_agrees_with_its_own_formula(tmp_path, name, request_text):
    """실제 LLM이 세운 식으로도 같다. 세운 식을 그대로 직접 넣어 결과를 맞댄다."""
    from src.app.claude_code import ClaudeCodeReader

    path = build(tmp_path, name)
    asked = core.ask(path, request_text, formulator=ClaudeCodeReader())
    assert asked["status"] == "answered" and asked["formulation_text"]
    direct = core.formula(path, asked["formulation"])
    for key in ("formulation_text", "on", "off", "changed"):
        assert asked[key] == direct[key]


# 7-7 ---------------------------------------------------------------------


def all_claims_as_expected(lean):
    return lean["status"] == "passed" and all(c["got"] == c["expect"] for c in lean["claims"])


@needs_lean
@pytest.mark.parametrize("name", NAMES)
def test_7_7_every_conclusion_carries_a_lean_result(tmp_path, name):
    """전체 판정, 식 확인, 조건 찾기, 요청 네 길 모두 결론에 Lean 검증 결과가 붙는다."""
    path = build(tmp_path, name)
    judged = core.judge(path)
    assert all_claims_as_expected(judged["lean"]) and judged["lean"]["claims"]
    # 판정 하나마다 Lean 확인이 하나 이상 있다.
    decided = [m for m in ("on", "off") for j in judged[m]["judgments"].values() if j]
    assert len(judged["lean"]["claims"]) >= len(decided)
    for atom in targets(path):
        results = [
            core.formula(path, judge_goal(atom)),
            core.condition(path, atom),
            core.ask(path, "어떻게 돼?", formulator=Formulator(judge_goal(atom))),
        ]
        for result in results:
            assert result["status"] == "answered" and all_claims_as_expected(result["lean"])
            assert result["lean"]["version"] and result["lean"]["claims"]


@needs_lean
@pytest.mark.parametrize("name", NAMES)
def test_7_7_wrong_goal_is_shown_with_a_counterexample_from_lean(tmp_path, name):
    """판정과 반대인 목표를 넣으면, 활성 명제를 지키면서 그 목표를 거짓으로 만드는 반례가 보인다."""
    path = build(tmp_path, name)
    judged = core.judge(path)
    premises = {p["id"]: parse_tree(p["formula"]) for p in core.active(path)["premises"]}
    checked = 0
    for atom in targets(path):
        value = judged["on"]["judgments"][atom]["value"]
        if value is None:
            continue
        wrong = core.formula(path, judge_goal(atom, negated=value))
        assert wrong["status"] == "answered" and wrong["lean"]["status"] == "passed"
        assert wrong["on"]["value"] is False
        found = wrong["on"]["counterexample"]
        assert found["text"] and found["from_lean"]
        assert found["assignment"][atom] is value  # 틀린 목표를 거짓으로 만든다
        assert all(
            evaluate(premises[key], found["assignment"])
            for key in wrong["on"]["active_premise_ids"]
        )
        checked += 1
    assert checked


def test_7_7_without_a_lean_result_no_conclusion_is_given(tmp_path):
    """Lean이 답하지 못하면 전체 판정, 식, 조건 찾기, 요청 모두 결론을 내지 않는다."""
    path = build(tmp_path, "pottery_fee")
    (atom,) = targets(path)

    def no_answer(source, timeout=None):
        return None

    for result in (
        core.judge(path, no_answer),
        core.formula(path, judge_goal(atom), no_answer),
        core.condition(path, atom, no_answer),
        core.ask(path, "어떻게 돼?", formulator=Formulator(judge_goal(atom)), runner=no_answer),
    ):
        assert result["status"] == "verification_failed"
        assert "on" not in result and "off" not in result and result["tries"]


@needs_node
def test_7_7_screen_shows_no_judgment_when_lean_gave_no_result(tmp_path):
    """검증에 실패한 전체 판정을 화면 스크립트에 넣으면 판정 없이 검증 실패만 그린다."""
    api = Api(tmp_path, reader_factory=lambda: None, lean=lambda source, timeout=None: None)
    api.load_demo("mt")
    name = "demo-mt"
    failed = api.judge(name)
    assert failed["status"] == "verification_failed"
    given = tmp_path / "given.json"
    given.write_text(
        json.dumps(dict(view=api.view(name), all=failed, one=failed)), encoding="utf-8"
    )
    done = subprocess.run(
        [shutil.which("node"), str(RENDER), str(ROOT / "src/app/web/app.js"), str(given)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    drawn = json.loads(done.stdout)["all"]
    assert drawn["lean_failed"] == 1 and drawn["lean_passed"] == 0
    assert (drawn["with_hearsay"], drawn["without_hearsay"]) == (0, 0)
    assert (drawn["true_marks"], drawn["open_marks"], drawn["changed_marks"]) == (0, 0, 0)
