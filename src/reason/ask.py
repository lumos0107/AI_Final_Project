"""요청 문장을 식으로 세우고, 계산하고, Lean으로 검증해 결과를 돌려준다."""

import hashlib
import json
from dataclasses import dataclass, field, replace
from pathlib import Path

from src.dialogue.db import InputError, encode
from src.dialogue.readers import CallFailure, CompatibleReader, OllamaReader, Reply
from src.formula.tree import Atom, Count, FormatError, Tree, atom_ids, parse_tree, tree_to_data
from src.reason.inputs import build_input
from src.reason.judge import Frame, goal_conditions, judge, judge_goal
from src.reason.lean import LEAN_VERSION, run_lean
from src.reason.tables import TooManyAtoms
from src.reason.verify import NOTHING, Plan, run_plan

ROOT = Path(__file__).parent
SCHEMA = json.loads((ROOT / "ask_v1.schema.json").read_text(encoding="utf-8"))
PROMPT = (ROOT / "prompts" / "ask_v1.txt").read_text(encoding="utf-8").strip()
RETRIES = 2  # 식 세우기나 Lean에서 떨어지면 두 번까지 다시 한다(모두 세 번 시도)
KINDS = {"judge": "판정", "condition": "조건 찾기"}


class FormulationError(InputError):
    """세운 식이 형식이나 목록과 맞지 않는다."""

    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


class NotFormulated(InputError):
    """모델이 요청을 목록의 원자로 옮길 수 없다고 답했다."""

    def __init__(self):
        super().__init__("요청을 지금 대화의 명제로 옮기지 못했습니다")


@dataclass(frozen=True)
class Formulation:
    kind: str
    goal: Tree
    premise_ids: tuple | None  # None이면 활성 명제 전부


def read_formulation(data, calc):
    """세운 식을 검사해 읽는다. 목록에 없는 원자나 명제, 틀린 모양을 모두 모아 알린다."""
    if not isinstance(data, dict):
        raise FormulationError(["식: 객체가 필요합니다"])
    errors = [f"{name}: 빠졌습니다" for name in ("kind", "goal", "premises") if name not in data]
    errors += [
        f"{name}: 모르는 이름입니다" for name in data if name not in ("kind", "goal", "premises")
    ]
    if errors:
        raise FormulationError(errors)
    if data["kind"] == "none" and data["goal"] is None and data["premises"] is None:
        raise NotFormulated
    if not isinstance(data["kind"], str) or data["kind"] not in KINDS:
        errors.append("kind: judge, condition, none 가운데 하나가 필요합니다")
    goal = None
    try:
        goal = parse_tree(data["goal"], "goal")
    except FormatError as error:
        errors.append(str(error))
    if goal is not None:
        known = {a.id for a in calc.atoms}
        errors += [
            f"goal: 목록에 없는 원자입니다: {key}" for key in atom_ids(goal) if key not in known
        ]
    chosen = data["premises"]
    if chosen is not None:
        active = {p.id for p in calc.premises}
        if not isinstance(chosen, list) or not chosen:
            errors.append("premises: null이거나 비어 있지 않은 배열이어야 합니다")
        else:
            for i, key in enumerate(chosen):
                if not isinstance(key, str) or key not in active:
                    errors.append(f"premises[{i}]: 활성 명제 목록에 없습니다: {key!r}")
                elif key in chosen[:i]:
                    errors.append(f"premises[{i}]: 같은 명제를 두 번 골랐습니다: {key}")
    if errors:
        raise FormulationError(errors)
    return Formulation(data["kind"], goal, None if chosen is None else tuple(chosen))


def describe(tree, calc, top=True):
    """식을 쉬운 문장으로 바꾼다. 원자는 그 원자가 뜻하는 문장으로 적는다."""
    if isinstance(tree, Atom):
        return f"“{calc.atom(tree.id).label.rstrip('.')}”"
    parts = [describe(arg, calc, False) for arg in tree.args]
    if isinstance(tree, Count):
        word = "이상" if tree.cmp == "ge" else "이하"
        text = f"{', '.join(parts) or '(셀 것 없음)'} 가운데 참인 것이 {tree.k}개 {word}"
    elif tree.op == "not":
        text = f"{parts[0]}는 사실이 아니다"
    elif tree.op == "imp":
        text = f"만약 {parts[0]}라면 {parts[1]}"
    elif tree.op == "iff":
        text = f"{parts[0]}와 {parts[1]}는 참·거짓이 같다"
    else:
        text = {"and": " 그리고 ", "or": " 또는 "}[tree.op].join(parts)
    return text if top or isinstance(tree, Count) or tree.op == "not" else f"({text})"


def formulation_data(form, calc):
    """다시 넣을 수 있는 식(5-1 형식 그대로). 쉬운 설명은 formulation_text에 따로 둔다."""
    return dict(
        kind=form.kind,
        goal=tree_to_data(form.goal),
        premises=None if form.premise_ids is None else list(form.premise_ids),
    )


def formulation_text(form, calc):
    goal = describe(form.goal, calc)
    if form.kind == "judge":
        text = f"{goal}: 참인지, 거짓인지, 정해지지 않았는지 판정합니다."
    else:
        text = f"{goal}: 참이 되려면 무엇이 더 정해져야 하는지 찾습니다."
    if form.premise_ids is None:
        text += " 활성 명제를 모두 씁니다."
    else:
        text += f" 활성 명제 가운데 {', '.join(form.premise_ids)}만 씁니다."
    return text


def scoped(calc, form):
    if form.premise_ids is None:
        return calc
    return replace(calc, premises=tuple(p for p in calc.premises if p.id in form.premise_ids))


def solve(calc, form, runner=run_lean):
    """세운 식 하나를 전해 들은 말을 넣은 설정과 뺀 설정으로 계산하고 Lean으로 한 번 검증한다."""
    part, plan, results = scoped(calc, form), Plan(), {}
    for mode in ("on", "off"):
        frame = Frame(part, mode, extra=[form.goal])
        result = judge_goal(frame, form.goal)
        result["active_premise_ids"] = [p.id for p in frame.premises]
        plan.add_goal(mode, frame, form.goal, result)
        if form.kind == "condition":
            found = goal_conditions(frame, form.goal)
            result["condition_status"] = found["status"]
            result["conditions"] = found["conditions"]
            if result["status"] == "normal" and result["value"] is None:
                plan.add_conditions(mode, frame, form.goal, found["conditions"])
        results[mode] = result
    lean = run_plan(plan, calc, runner)
    attach_counterexamples(results, lean)
    return results, lean


def attach_counterexamples(results, lean):
    """설정마다 "목표가 참"의 반례를 결과 옆에 붙인다."""
    for name, found in lean["counterexamples"].items():
        results[name.split("_")[0]]["counterexample"] = found


def comparable(result):
    keys = ("status", "value", "condition_status")
    return [result.get(k) for k in keys] + [c["formula"] for c in result.get("conditions", [])]


def answered(calc, form, results, lean, tries):
    return dict(
        status="answered",
        last_seq=calc.last_seq,
        formulation=formulation_data(form, calc),
        formulation_text=formulation_text(form, calc),
        on=results["on"],
        off=results["off"],
        changed=comparable(results["on"]) != comparable(results["off"]),
        lean=lean | dict(version=LEAN_VERSION),
        tries=tries,
    )


def lean_trouble(lean):
    words = dict(timeout="Lean 시간 초과", error="Lean 오류", mismatch="Lean 결과가 계산과 다름")
    bad = [c for c in lean["claims"] if c["got"] != c["expect"]]
    detail = f": {bad[0]['name']} {bad[0].get('message', bad[0]['got'])}" if bad else ""
    return words[lean["reason"]] + detail


@dataclass(frozen=True)
class AskRequest:
    """식 세우기 호출 하나. 다시 시도하면 앞 답과 떨어진 까닭을 함께 보낸다."""

    context: dict
    attempt: int = 1
    previous: str | None = None
    errors: list = field(default_factory=list)
    schema = SCHEMA
    schema_name = "request_formulation"

    def messages(self):
        messages = [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": encode(self.context)},
        ]
        if self.previous is not None:
            messages.append({"role": "assistant", "content": self.previous})
        if self.errors:
            note = {"errors": self.errors, "request": "오류를 고쳐 식 전체를 다시 보내 주세요."}
            messages.append({"role": "user", "content": encode(note)})
        return messages

    def digest(self):
        return hashlib.sha256(encode([self.messages(), SCHEMA]).encode("utf-8")).hexdigest()


def ask_context(text, calc):
    names = dict(calc.names)
    return dict(
        request=text,
        atoms=[dict(id=a.id, label=a.label, kind=a.kind) for a in calc.atoms],
        premises=[
            dict(
                id=p.id,
                sentence=p.sentence,
                said_by=names.get(p.speaker, p.speaker),
                hearsay=p.hearsay,
            )
            for p in calc.premises
        ],
    )


class FakeFormulator:
    """정해 둔 답을 차례로 돌려주는 가짜 모델."""

    model = "fixture"

    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def read(self, req):
        self.requests.append(req)
        try:
            response = next(self.responses)
        except StopIteration:
            raise InputError("가짜 모델의 응답이 부족합니다") from None
        if isinstance(response, CallFailure):
            raise response
        return Reply(response if isinstance(response, str) else encode(response), self.model)


def model_formulator(kind, model, endpoint=None):
    """메시지 읽기와 같은 모델 어댑터를 식 세우기에 쓴다."""
    if kind == "ollama":
        return OllamaReader(model)
    return CompatibleReader(model, endpoint) if endpoint else CompatibleReader(model)


def answer_request(calc, text, formulator, runner=run_lean):
    """요청 문장 하나를 끝까지 처리한다: 식 세우기 → 검사 → 계산 → Lean 검증.

    Lean이 오류나 시간 초과를 내거나 계산과 다르면 식 세우기로 돌아가 다시 한다.
    """
    if not isinstance(text, str) or not text.strip():
        raise InputError("요청 문장이 비었습니다")
    context = ask_context(text.strip(), calc)
    tries, previous, errors = [], None, []
    for attempt in range(1, RETRIES + 2):
        raw = None
        try:
            reply = formulator.read(AskRequest(context, attempt, previous, errors))
            raw = reply.raw
            if reply.truncated:
                raise FormulationError(["응답이 중간에 끊겼습니다"])
            try:
                data = json.loads(raw)
            except ValueError:
                raise FormulationError(["JSON으로 읽을 수 없습니다"]) from None
            form = read_formulation(data, calc)
            results, lean = solve(calc, form, runner)
        except NotFormulated:
            # 옮길 수 없는 요청은 다시 묻지 않는다.
            return dict(
                request=text.strip(), status="not_formulated", last_seq=calc.last_seq, tries=tries
            )
        except CallFailure as error:
            # 앞 답과 그 오류는 그대로 두어 다음 시도에 다시 보낸다.
            tries.append(dict(attempt=attempt, stage="call", errors=[f"모델 호출 실패: {error}"]))
            continue
        except (FormulationError, TooManyAtoms) as error:
            previous = raw
            errors = error.errors if isinstance(error, FormulationError) else [str(error)]
            tries.append(dict(attempt=attempt, stage="formulation", errors=errors))
            continue
        if lean["status"] == "passed":
            return dict(request=text.strip()) | answered(calc, form, results, lean, tries)
        previous, errors = raw, [lean_trouble(lean)]
        tries.append(
            dict(
                attempt=attempt,
                stage="lean",
                errors=errors,
                formulation=formulation_data(form, calc),
                formulation_text=formulation_text(form, calc),
            )
        )
    # 모델 호출 실패를 뺀 마지막 시도가 어디서 떨어졌는지로 가른다.
    stages = [t["stage"] for t in tries if t["stage"] != "call"]
    failed = "verification_failed" if stages[-1:] == ["lean"] else "formulation_failed"
    return dict(request=text.strip(), status=failed, last_seq=calc.last_seq, tries=tries)


def answer_formula(calc, data, runner=run_lean):
    """식을 직접 넣어 같은 계산과 검증을 한다. 식이 틀리면 FormulationError."""
    form = read_formulation(data, calc)
    tries = []
    for attempt in range(1, RETRIES + 2):
        results, lean = solve(calc, form, runner)
        if lean["status"] == "passed":
            return answered(calc, form, results, lean, tries)
        tries.append(dict(attempt=attempt, stage="lean", errors=[lean_trouble(lean)]))
    return dict(
        status="verification_failed",
        last_seq=calc.last_seq,
        formulation=formulation_data(form, calc),
        formulation_text=formulation_text(form, calc),
        tries=tries,
    )


def judge_all(calc, runner=run_lean):
    """요청 없이 모든 원자를 두 설정으로 판정하고, 결론마다 Lean 검증을 붙인다.

    Lean 검증이 끝내 통과하지 못하면 식을 넣었을 때와 같이 판정을 돌려주지 않는다.
    """
    results = dict(on=judge(calc, "on"), off=judge(calc, "off"))
    changed, state = [], None
    if results["on"]["status"] == results["off"]["status"] == "normal":
        changed = [
            a.id
            for a in calc.atoms
            if a.kind == "target"
            and results["on"]["judgments"][a.id]["value"]
            is not results["off"]["judgments"][a.id]["value"]
        ]
    else:
        state = dict(on=results["on"]["status"], off=results["off"]["status"])
    plan = Plan()
    for mode, result in results.items():
        if result["status"] == "conflict":
            plan.add_goal(mode, Frame(calc, mode), None, result)
            continue
        for key, answer in result["judgments"].items():
            goal = Atom(key)
            frame = Frame(calc, mode, extra=[goal])
            plan.add_goal(f"{mode}_{key}", frame, goal, dict(status="normal") | answer)
            if answer["value"] is None and "conditions" in answer:
                plan.add_conditions(f"{mode}_{key}", frame, goal, answer["conditions"])
    tries, lean = [], None
    for attempt in range(1, RETRIES + 2):
        lean = run_plan(plan, calc, runner)
        if lean["status"] in ("passed", NOTHING):
            break
        tries.append(dict(attempt=attempt, stage="lean", errors=[lean_trouble(lean)]))
    else:
        return dict(status="verification_failed", last_seq=calc.last_seq, tries=tries)
    for name, found in lean["counterexamples"].items():
        mode, _, rest = name.partition("_")
        key = rest.rsplit("_", 1)[0]
        results[mode]["judgments"][key]["counterexample"] = found
    return dict(
        status="answered",
        last_seq=calc.last_seq,
        on=results["on"],
        off=results["off"],
        changed_targets=changed,
        state=state,
        lean=lean if lean["status"] == NOTHING else lean | dict(version=LEAN_VERSION),
        tries=tries,
    )


def answer_from_db(db, text, formulator, runner=run_lean):
    return answer_request(build_input(db), text, formulator, runner)
