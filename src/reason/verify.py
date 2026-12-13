"""명제 계산의 결론을 Lean 확인 묶음으로 바꾸고, Lean 결과를 계산 결과와 견준다."""

from src.formula.tree import Operation, evaluate, parse_tree
from src.reason.judge import MAX_CONDITION, candidates, enough
from src.reason.lean import Claim, check, run_lean

FALSE_GOAL = "counterexample"  # 목표가 따라 나오지 않을 때 기대하는 Lean 결과
NOTHING = "nothing"  # 검증 대상 없음


def negate(tree):
    return Operation("not", (tree,))


class Plan:
    """확인 묶음과, 반례를 되짚을 때 쓸 자리(어느 설정의 어느 목표인지)."""

    def __init__(self):
        self.claims = []
        self.goals = {}

    def add(self, prefix, kind, premises, about, **more):
        name = f"{prefix}_{len(self.claims) + 1}"
        self.claims.append(Claim(name, kind, tuple(premises), about=about, **more))
        return name

    def add_goal(self, prefix, frame, goal, result):
        """판정 하나의 확인. 확정은 증인과 따라 나옴, 미정은 두 증인, 충돌은 부딪힌 묶음."""
        gamma = [p.formula for p in frame.premises]
        by_id = {p.id: p.formula for p in frame.premises}
        if result["status"] == "conflict":
            core = [by_id[key] for key in result["conflict"]["premise_ids"]]
            self.add(prefix, "clash", core, "부딪힌 발언 묶음을 모두 지키는 경우가 없다")
            return
        value = result["value"]
        if value is None:
            self.add(
                prefix,
                "holds",
                gamma + [goal],
                "활성 명제를 지키면서 목표가 참인 경우가 있다",
                values=result["when_true"],
            )
            self.add(
                prefix,
                "holds",
                gamma + [negate(goal)],
                "활성 명제를 지키면서 목표가 거짓인 경우가 있다",
                values=result["when_false"],
            )
        else:
            wanted = goal if value else negate(goal)
            word = "참" if value else "거짓"
            used = [by_id[key] for key in result["premise_ids"]]
            self.add(
                prefix,
                "holds",
                gamma,
                "활성 명제를 모두 지키는 경우가 있다",
                values=frame.assignment(frame.gamma),
            )
            self.add(
                prefix, "follows", gamma, f"활성 명제에서 목표가 {word}으로 정해진다", goal=wanted
            )
            self.add(
                prefix, "follows", used, f"근거만으로도 목표가 {word}으로 정해진다", goal=wanted
            )
        if value is not True:
            name = self.add(
                prefix,
                "follows",
                gamma,
                "목표가 참이라는 주장은 증명되지 않고 반례가 나온다",
                goal=goal,
                expect=FALSE_GOAL,
            )
            self.goals[name] = frame, goal

    def add_conditions(self, prefix, frame, goal, found):
        """조건 찾기 답의 확인. 더 작은 후보를 답으로 삼지 않은 까닭도 확인한다."""
        gamma = [p.formula for p in frame.premises]
        by_id = {p.id: p.formula for p in frame.premises}
        table = frame.space.table(goal)
        for answer in found:
            psi = parse_tree(answer["formula"])
            model = frame.assignment(frame.gamma & frame.space.table(psi))
            used = [by_id[key] for key in answer["premise_ids"]]
            self.add(
                prefix,
                "holds",
                gamma + [psi],
                "조건을 더해도 활성 명제를 지키는 경우가 있다",
                values=model,
            )
            self.add(
                prefix, "follows", gamma + [psi], "조건을 더하면 목표가 참으로 정해진다", goal=goal
            )
            self.add(
                prefix, "follows", used + [psi], "근거와 조건만으로도 목표가 참이다", goal=goal
            )
        largest = (len(candidate_atoms(found[0])) - 1) if found else MAX_CONDITION
        for size in range(1, largest + 1):
            for _, psi, given in candidates(frame, goal, size):
                if enough(frame, table, given):
                    continue
                if not frame.gamma & given:
                    self.add(prefix, "clash", gamma + [psi], "이 조건은 활성 명제와 부딪힌다")
                else:
                    self.add(
                        prefix,
                        "holds",
                        gamma + [psi, negate(goal)],
                        "이 조건을 더해도 목표가 거짓인 경우가 남는다",
                        values=frame.assignment(frame.gamma & given & ~table),
                    )


def candidate_atoms(answer):
    tree = parse_tree(answer["formula"])
    return tree.args if isinstance(tree, Operation) and tree.op == "and" else (tree,)


def complete(frame, goal, partial):
    """Lean이 낸 반례를 모든 원자의 배정으로 채워, 원래 식에 넣어 확인한다."""
    space = frame.space
    table = frame.gamma & ~space.table(goal)
    for key, value in partial.items():
        if key in space.column:
            table &= space.column[key] if value else ~space.column[key]
    model = frame.assignment(table)
    if model is None:
        return None
    model |= {key: value for key, value in partial.items() if key not in space.column}
    kept = all(evaluate(p.formula, model) for p in frame.premises)
    return model if kept and not evaluate(goal, model) else None


def assignment_text(calc, model):
    """배정을 "…: 참, …: 거짓" 문장으로 보여 준다."""
    words = []
    for atom in calc.atoms:
        if atom.id in model:
            words.append(f"{atom.label.rstrip('.')}: {'참' if model[atom.id] else '거짓'}")
    return ", ".join(words)


def run_plan(plan, calc, runner=run_lean):
    """확인 묶음을 Lean 파일 하나로 실행하고 계산 결과와 같은지 본다."""
    if not plan.claims:
        # 원자가 없는 빈 대화처럼 확인할 결론이 없으면 Lean을 부르지 않고 따로 알린다.
        return dict(status=NOTHING, reason=None, claims=[], counterexamples={}, source=None)
    outcomes, source = check(plan.claims, runner)
    rows, counterexamples, reason = [], {}, None
    for claim, outcome in zip(plan.claims, outcomes, strict=True):
        got = outcome.status
        fine = got == claim.expect
        if claim.expect == FALSE_GOAL and got in ("counterexample", "rejected"):
            frame, goal = plan.goals[claim.name]
            model = complete(frame, goal, outcome.assignment)
            fine = model is not None
            if fine:
                counterexamples[claim.name] = dict(
                    assignment=model,
                    text=assignment_text(calc, model),
                    from_lean=sorted(outcome.assignment),
                )
        row = dict(name=claim.name, about=claim.about, expect=claim.expect, got=got)
        if outcome.message:
            row["message"] = outcome.message
        rows.append(row)
        if not fine and reason != "timeout":
            reason = got if got in ("timeout", "error") else reason or "mismatch"
    return dict(
        status="failed" if reason else "passed",
        reason=reason,
        claims=rows,
        counterexamples=counterexamples,
        source=source,
    )
