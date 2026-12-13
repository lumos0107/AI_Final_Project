"""5단계: 나무에서 Lean 코드를 만들고, Lean 출력을 통과·반례·오류·시간 초과로 가른다."""

import json
import random

import pytest
from test_reason_rules import atom, op, random_tree

from src.formula.tree import Count, evaluate
from src.reason.lean import (
    END,
    FOUND,
    LEAN_VERSION,
    Claim,
    check,
    lean_command,
    lean_expr,
    lean_source,
    read_outcomes,
    run_lean,
)
from src.reason.tables import Space

needs_lean = pytest.mark.skipif(lean_command() is None, reason="lean 명령이 없습니다")


def test_each_operator_has_one_lean_form():
    a, b, c = atom("a"), atom("b"), atom("c")
    assert lean_expr(op("not", a)) == "(!«a»)"
    assert lean_expr(op("and", a, b, c)) == "(«a» && «b» && «c»)"
    assert lean_expr(op("or", a, b)) == "(«a» || «b»)"
    assert lean_expr(op("imp", a, b)) == "(!«a» || «b»)"
    assert lean_expr(op("iff", a, op("not", b))) == "(«a» == (!«b»))"
    # 인원은 참인 원자 수를 비트벡터로 더한다. 세 명과 k=2를 담는 데 2비트.
    assert lean_expr(Count((a, b, c), "ge", 2)) == (
        "(decide (2#2 ≤ (bif «a» then 1#2 else 0#2) + (bif «b» then 1#2 else 0#2)"
        " + (bif «c» then 1#2 else 0#2)))"
    )
    assert lean_expr(Count((a,), "le", 5)) == "(decide ((bif «a» then 1#3 else 0#3) ≤ 5#3))"
    assert lean_expr(Count((), "ge", 0)) == "(decide (0#1 ≤ 0#1))"
    assert lean_expr(op("imp", a, b), dict(a=True, b=False)) == "(!true || false)"
    assert lean_expr(op("and", atom("at"), atom("dlg_p1"))) == "(«at» && dlg_p1)"


def test_source_keeps_one_file_and_line_ranges_per_claim():
    claims = [
        Claim("c1", "holds", (atom("a"), op("not", atom("b"))), values=dict(a=True, b=False)),
        Claim("c2", "follows", (op("imp", atom("a"), atom("b")), atom("a")), goal=atom("b")),
        Claim("c3", "clash", (atom("a"), op("not", atom("a"))), about="부딪힌다"),
        Claim("c4", "holds", (), values={}),
    ]
    source, spans = lean_source(claims)
    lines = source.splitlines()
    assert lines[0] == "import Std.Tactic.BVDecide" and "#eval Lean.versionString" in lines
    for first, last, name in spans:
        assert lines[first - 1].startswith(f"theorem {name}")
        assert lines[last - 1].endswith(("by decide", "by bv_decide"))
    assert "    («a» «b» : Bool)" in lines and "    (H1 : (!«a» || «b») = true)" in lines
    assert "    (H2 : «a» = true)" in lines and "    : «b» = true := by bv_decide" in lines
    assert "-- 부딪힌다\ntheorem c3\n    («a» : Bool)" in source
    assert "    : False := by bv_decide" in lines
    assert lines[-1] == f'#eval "{END}"'
    assert "theorem c4 :\n    (true) = true := by decide" in source


def fake_output(spans, errors, version=LEAN_VERSION, ended=True):
    rows = [dict(severity="information", data=json.dumps(version), pos=dict(line=3, column=0))]
    for name, data in errors.items():
        last = next(b for _, b, n in spans if n == name)
        rows.append(dict(severity="error", data=data, pos=dict(line=last, column=4)))
    rows.append(dict(severity="information", data=json.dumps(END), pos=dict(line=9, column=0)))
    return "\n".join(json.dumps(row) for row in rows[: None if ended else -1])


def test_outcomes_are_told_apart():
    claims = [
        Claim("ok", "follows", (atom("a"),), goal=atom("a")),
        Claim("cx", "follows", (), goal=op("and", atom("a"), atom("at"))),
        Claim("gone", "follows", (op("not", atom("a")),), goal=atom("a")),
        Claim("bad", "holds", (atom("a"),), values=dict(a=False)),
        Claim("odd", "follows", (), goal=atom("a")),
    ]
    _, spans = lean_source(claims)
    found = FOUND + ", consider the following assignment:\na = true\n«at» = false\n"
    reduced = (
        "None of the hypotheses ...\n3. The original goal was reduced to False and is thus invalid."
    )
    refuted = "Tactic `decide` proved that the proposition\n  false = true\nis false"
    output = fake_output(spans, dict(cx=found, gone=reduced, bad=refuted, odd="unknown tactic"))
    outcomes = {o.name: o for o in read_outcomes(claims, spans, output)}
    assert outcomes["ok"].status == "proved"
    assert (outcomes["cx"].status, outcomes["cx"].assignment) == (
        "counterexample",
        {"a": True, "at": False},
    )
    assert (outcomes["gone"].status, outcomes["gone"].assignment) == ("rejected", {})
    assert outcomes["bad"].status == "refuted"
    assert (outcomes["odd"].status, outcomes["odd"].message) == ("error", "unknown tactic")

    assert {o.status for o in read_outcomes(claims, spans, None)} == {"timeout"}
    old = read_outcomes(claims, spans, fake_output(spans, {}, version="4.30.0"))
    assert {o.status for o in old} == {"error"} and "4.36.0" in old[0].message
    # 오류 없이 중간에 끝난 출력은 통과가 아니다.
    cut = read_outcomes(claims, spans, fake_output(spans, {}, ended=False))
    assert {o.status for o in cut} == {"error"} and "끝까지" in cut[0].message
    broken = read_outcomes(claims, spans, "lean: 파일을 읽지 못했습니다")
    assert {o.status for o in broken} == {"error"}
    outside = (
        fake_output(spans, {})
        + "\n"
        + json.dumps(dict(severity="error", data="unknown package", pos=dict(line=1, column=0)))
    )
    assert {o.message for o in read_outcomes(claims, spans, outside)} == {"unknown package"}


@needs_lean
def test_lean_agrees_with_the_tables_on_random_formulas():
    """인원 조건이 섞인 무작위 식: 배정 하나의 값과 '따라 나온다'가 표 계산과 같다."""
    rng = random.Random(5)
    names = ["a", "b", "c", "d"]
    space = Space(names)
    claims, wanted = [], {}
    for i in range(40):
        tree = random_tree(rng, names, 3)
        values = {n: rng.random() < 0.5 for n in names}
        truth = evaluate(tree, values)
        claims.append(Claim(f"v{i}", "holds", (tree,), values=values))
        wanted[f"v{i}"] = ("proved" if truth else "refuted", None)
    for i in range(40):
        premises = tuple(random_tree(rng, names, 2) for _ in range(rng.randint(0, 3)))
        goal = random_tree(rng, names, 2)
        base = space.conjunction(space.table(p) for p in premises)
        table = space.table(goal)
        if i % 4 == 0:
            claims.append(Claim(f"x{i}", "clash", premises))
            wanted[f"x{i}"] = ("proved" if base == 0 else "counterexample", (premises, None))
        else:
            claims.append(Claim(f"f{i}", "follows", premises, goal=goal))
            proved = (base & ~table & space.full) == 0
            wanted[f"f{i}"] = ("proved" if proved else "counterexample", (premises, goal))
    outcomes, source = check(claims)
    assert source.count("theorem ") == 80
    seen = set()
    for outcome in outcomes:
        status, more = wanted[outcome.name]
        if status == "counterexample" and outcome.status == "rejected":
            seen.add("rejected")
            continue
        assert outcome.status == status, (outcome, source)
        seen.add(status)
        if status == "counterexample":
            # Lean이 낸 배정은 빠진 원자를 어떻게 채워도 전제를 지키고 목표를 어긴다.
            premises, goal = more
            for rest in range(16):
                model = {n: bool(rest >> j & 1) for j, n in enumerate(names)} | outcome.assignment
                assert all(evaluate(p, model) for p in premises)
                assert goal is None or not evaluate(goal, model)
    assert {"proved", "refuted", "counterexample"} <= seen


@needs_lean
def test_real_lean_reports_timeout_and_syntax_error():
    source, spans = lean_source([Claim("c1", "follows", (atom("a"),), goal=atom("a"))])
    assert run_lean(source, timeout=0.001) is None
    claims = [Claim("c1", "follows", (atom("a"),), goal=atom("a"))]
    broken = source.replace("by bv_decide", "by no_such_tactic")
    (outcome,) = read_outcomes(claims, spans, run_lean(broken))
    assert outcome.status == "error" and outcome.message


def test_error_text_outside_claims_is_an_error_even_when_its_first_line_is_blank():
    claims = [Claim("ok", "follows", (atom("a"),), goal=atom("a"))]
    _, spans = lean_source(claims)
    for data in ("\nimport failed", ""):
        stray = json.dumps(dict(severity="error", data=data, pos=None))
        for output in (stray, fake_output(spans, {}) + "\n" + stray):
            (outcome,) = read_outcomes(claims, spans, output)
            assert outcome.status == "error" and outcome.message, (data, output)
    (outcome,) = read_outcomes(claims, spans, fake_output(spans, {}) + "\n" + stray)
    assert outcome.message == "Lean 출력에 내용 없는 오류가 있습니다"


def test_counterexample_without_any_readable_assignment_is_an_error():
    claims = [Claim("cx", "follows", (), goal=atom("a"))]
    _, spans = lean_source(claims)
    found = FOUND + ", consider the following assignment:\n(배정을 읽을 수 없는 줄)\n"
    (outcome,) = read_outcomes(claims, spans, fake_output(spans, dict(cx=found)))
    assert outcome.status == "error" and "반례" in outcome.message
