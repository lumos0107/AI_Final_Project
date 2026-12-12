"""계산 입력에서 판정, 전제 충돌, 근거, 조건 찾기, 전해 들은 말을 넣고 뺀 비교를 계산한다."""

from itertools import combinations

from src.dialogue.db import InputError
from src.formula.tree import Atom, Operation, atom_ids, tree_to_data
from src.reason.tables import Space, atoms_of

ASSUMED = "가정할 상황"


class Frame:
    """한 설정(전해 들은 말을 넣음 / 뺌)의 활성 명제와 그 표."""

    def __init__(self, calc, hearsay, extra=()):
        if hearsay not in ("on", "off"):
            raise InputError("hearsay는 on 또는 off입니다")
        self.calc = calc
        self.premises = [p for p in calc.premises if hearsay == "on" or not p.hearsay]
        known = {a.id for a in calc.atoms}
        used = atoms_of([p.formula for p in self.premises] + list(extra))
        unknown = [key for key in used if key not in known]
        if unknown:
            raise InputError(f"없는 원자입니다: {', '.join(unknown)}")
        self.space = Space(used)
        self.tables = [self.space.table(p.formula) for p in self.premises]
        self.gamma = self.space.conjunction(self.tables)

    def follows(self, goal, kept=None, given=None):
        """남긴 전제(와 덧붙인 조건)에서 goal이 따라 나오는가."""
        tables = self.tables if kept is None else [self.tables[i] for i in kept]
        base = self.space.conjunction(tables)
        if given is not None:
            base &= given
        return (base & ~goal & self.space.full) == 0

    def support(self, goal, given=None):
        """원문 순서로 하나씩 빼 보며, 빼도 goal이 따라 나오면 뺀 채로 둔다(04 문서 11장 마)."""
        kept = list(range(len(self.premises)))
        for i in list(kept):
            trial = [j for j in kept if j != i]
            if self.follows(goal, trial, given):
                kept = trial
        return [self.premises[i] for i in kept]

    def assignment(self, table):
        """모든 원자에 값을 준 배정 하나. 명제에 안 나온 원자는 거짓으로 둔다."""
        found = self.space.witness(table)
        if found is None:
            return None
        return {a.id: found.get(a.id, False) for a in self.calc.atoms}


def messages_of(premises):
    seen = []
    for premise in premises:
        seen.extend(m for m in premise.evidence if m not in seen)
    return sorted(seen, key=lambda m: int(m[1:]))


def decide(frame, goal):
    """goal 식 하나의 판정: 확정 참(True), 확정 거짓(False), 미정(None)."""
    table = frame.space.table(goal)
    for value, wanted in ((True, table), (False, frame.space.full & ~table)):
        if frame.follows(wanted):
            used = frame.support(wanted)
            return dict(value=value, evidence=messages_of(used), premise_ids=[p.id for p in used])
    return dict(
        value=None,
        evidence=[],
        premise_ids=[],
        when_true=frame.assignment(frame.gamma & table),
        when_false=frame.assignment(frame.gamma & ~table),
    )


def literal(key, value):
    atom = Atom(key)
    return atom if value else Operation("not", (atom,))


MAX_CONDITION = 2


def candidates(frame, goal, size):
    """조건 후보: goal에 없는 원자 size개의 참·거짓 묶음. (고른 원자들, 식, 표)를 낸다."""
    inside = set(atom_ids(goal))
    usable = [a for a in frame.calc.atoms if a.id not in inside and a.id in frame.space.column]
    choices = [(a, value) for a in usable for value in (True, False)]
    for picked in combinations(choices, size):
        if len({a.id for a, _ in picked}) < size:
            continue
        parts = [literal(a.id, value) for a, value in picked]
        formula = parts[0] if size == 1 else Operation("and", tuple(parts))
        yield picked, formula, frame.space.table(formula)


def enough(frame, table, given):
    """조건을 더해도 활성 명제를 지킬 수 있고, 그러면 goal이 따라 나오는가."""
    return bool(frame.gamma & given) and frame.follows(table, given=given)


def conditions(frame, goal):
    """미정인 goal을 참으로 확정하는 데 충분한 가장 작은 조건을 모두 찾는다.

    조건 하나짜리 답이 있으면 그것만 돌려주고, 없을 때만 두 조건을 함께 둔 답을 찾는다.
    """
    table = frame.space.table(goal)
    for size in range(1, MAX_CONDITION + 1):
        answers = []
        for picked, formula, given in candidates(frame, goal, size):
            if enough(frame, table, given):
                used = frame.support(table, given)
                answer = dict(
                    formula=tree_to_data(formula),
                    evidence=messages_of(used),
                    premise_ids=[p.id for p in used],
                )
                if any(a.kind == "external" for a, _ in picked):
                    answer["label"] = ASSUMED
                answers.append(answer)
        if answers:
            return answers
    return []


def judge(calc, hearsay="on"):
    """원자마다 판정과 근거를, 전제가 부딪히면 결론 대신 부딪힌 발언 묶음을 돌려준다."""
    frame = Frame(calc, hearsay)
    result = dict(
        hearsay=hearsay, status="normal", active_premise_ids=[p.id for p in frame.premises]
    )
    if not frame.gamma:
        clash = frame.support(0)
        return result | dict(
            status="conflict",
            judgments={},
            conflict=dict(premise_ids=[p.id for p in clash], evidence=messages_of(clash)),
        )
    judgments = {}
    for atom in calc.atoms:
        if atom.id not in frame.space.column:
            base = frame.assignment(frame.gamma)
            answer = dict(
                value=None,
                evidence=[],
                premise_ids=[],
                when_true=base | {atom.id: True},
                when_false=base | {atom.id: False},
            )
            if atom.kind == "target":
                answer["conditions"] = []
        else:
            answer = decide(frame, Atom(atom.id))
            if answer["value"] is None and atom.kind == "target":
                answer["conditions"] = conditions(frame, Atom(atom.id))
        judgments[atom.id] = answer
    return result | dict(judgments=judgments)


def find_conditions(calc, goal, hearsay="on"):
    """ "goal이 참이 되려면?"의 답. 이미 확정이거나 전제가 부딪히면 그 상태를 알린다."""
    return goal_conditions(Frame(calc, hearsay, extra=[goal]), goal)


def goal_conditions(frame, goal):
    if not frame.gamma:
        return dict(status="conflict", conditions=[])
    value = decide(frame, goal)["value"]
    if value is not None:
        return dict(status="already_true" if value else "already_false", conditions=[])
    found = conditions(frame, goal)
    return dict(status="found" if found else "not_found", conditions=found)


def judge_formula(calc, goal, hearsay="on"):
    """요청에서 세운 식 하나를 판정한다."""
    return judge_goal(Frame(calc, hearsay, extra=[goal]), goal)


def judge_goal(frame, goal):
    if not frame.gamma:
        clash = frame.support(0)
        return dict(
            status="conflict",
            conflict=dict(premise_ids=[p.id for p in clash], evidence=messages_of(clash)),
        )
    return dict(status="normal") | decide(frame, goal)


def compare_hearsay(calc):
    """전해 들은 말을 넣은 판정과 뺀 판정을 나란히 두고 바뀐 판정할 대상을 찾는다."""
    on, off = judge(calc, "on"), judge(calc, "off")
    result = dict(on=on, off=off, changed_targets=[], state=None)
    if on["status"] == off["status"] == "normal":
        result["changed_targets"] = [
            a.id
            for a in calc.atoms
            if a.kind == "target"
            and on["judgments"][a.id]["value"] is not off["judgments"][a.id]["value"]
        ]
    else:
        # 한쪽이라도 부딪히면 바뀐 대상을 세지 않고 두 설정의 상태를 알린다.
        result["state"] = dict(on=on["status"], off=off["status"])
    return result
