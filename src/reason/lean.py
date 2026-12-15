"""명제식 나무에서 Lean 코드를 만들고 실행 결과를 읽는다. Lean 식은 여기서만 만든다."""

import json
import shutil
import subprocess
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

from src.formula.tree import Atom, Count, Tree, atom_ids

LEAN_VERSION = "4.36.0"
TOOLCHAIN = f"leanprover/lean4:v{LEAN_VERSION}"
TIMEOUT = 60
MAX_REC_DEPTH = 100000  # 큰 식을 풀 때 Lean의 기본 재귀 한도에 걸리지 않게 한다
FOUND = "The prover found a counterexample"
REDUCED = "The original goal was reduced to False"
END = "checked to the end"


def lean_name(key):
    """원자 ID를 Lean 이름으로 쓴다. 밑줄이 없는 낱말은 Lean 예약어일 수 있어 «»로 감싼다."""
    return key if "_" in key else f"«{key}»"


def lean_expr(tree: Tree, values=None):
    """나무를 Lean의 Bool 식으로 옮긴다. values를 주면 원자 자리에 그 참·거짓을 넣는다."""
    if isinstance(tree, Atom):
        if values is None:
            return lean_name(tree.id)
        return "true" if values[tree.id] else "false"
    args = [lean_expr(arg, values) for arg in tree.args]
    if isinstance(tree, Count):
        # 참인 원자 수를 비트벡터로 더해 k와 견준다. 비트 수는 인원과 k를 모두 담을 만큼.
        width = max(len(args), tree.k, 1).bit_length()
        total = " + ".join(f"(bif {arg} then 1#{width} else 0#{width})" for arg in args)
        total = total or f"0#{width}"
        k = f"{tree.k}#{width}"
        return f"(decide ({k} ≤ {total}))" if tree.cmp == "ge" else f"(decide ({total} ≤ {k}))"
    if tree.op == "not":
        return f"(!{args[0]})"
    if tree.op == "imp":
        return f"(!{args[0]} || {args[1]})"
    if tree.op == "iff":
        return f"({args[0]} == {args[1]})"
    return "(" + {"and": " && ", "or": " || "}[tree.op].join(args) + ")"


@dataclass(frozen=True)
class Claim:
    """Lean에 맡길 확인 하나.

    holds: values 배정에서 premises가 모두 참이다(`decide`).
    follows: premises에서 goal이 따라 나온다(`bv_decide`).
    clash: premises를 모두 지키는 배정이 없다(`bv_decide`).
    """

    name: str
    kind: str
    premises: tuple
    goal: Tree | None = None
    values: dict | None = None
    expect: str = "proved"
    about: str = ""


@dataclass(frozen=True)
class Outcome:
    name: str
    status: str  # proved, counterexample, rejected, refuted, error, timeout
    assignment: dict | None = None
    message: str = ""


def theorem(claim):
    if claim.kind == "holds":
        parts = [lean_expr(tree, claim.values) for tree in claim.premises] or ["true"]
        rows = [f"    {'(' if i == 0 else '&& '}{part}" for i, part in enumerate(parts)]
        rows[-1] += ") = true := by decide"
        return [f"theorem {claim.name} :", *rows]
    trees = list(claim.premises) + ([claim.goal] if claim.goal is not None else [])
    names = []
    for tree in trees:
        names.extend(key for key in atom_ids(tree) if key not in names)
    lines = [f"theorem {claim.name}"]
    if names:
        lines.append(f"    ({' '.join(lean_name(n) for n in names)} : Bool)")
    for i, tree in enumerate(claim.premises, 1):
        lines.append(f"    (H{i} : {lean_expr(tree)} = true)")
    goal = "False" if claim.kind == "clash" else f"{lean_expr(claim.goal)} = true"
    lines.append(f"    : {goal} := by bv_decide")
    return lines


def lean_source(claims):
    """확인 묶음 하나를 Lean 파일 하나로 만든다. 줄 번호로 어느 확인의 결과인지 가린다."""
    lines = ["import Std.Tactic.BVDecide", "", "#eval Lean.versionString", ""]
    spans = []
    for claim in claims:
        if claim.about:
            lines.append(f"-- {claim.about}")
        block = theorem(claim)
        spans.append((len(lines) + 1, len(lines) + len(block), claim.name))
        lines.extend(block + [""])
    lines.append(f'#eval "{END}"')
    return "\n".join(lines), spans


@cache
def lean_command():
    """고정한 판의 lean 실행 파일. elan이 있으면 그 판을 골라 달라고 한다."""
    elan = shutil.which("elan")
    if elan:
        with TemporaryDirectory() as folder:
            Path(folder, "lean-toolchain").write_text(TOOLCHAIN + "\n", encoding="utf-8")
            try:
                found = subprocess.run(
                    [elan, "which", "lean"], cwd=folder, capture_output=True, text=True, timeout=600
                ).stdout.strip()
            except OSError, subprocess.SubprocessError:
                found = ""
        if found and Path(found).exists():
            return found
    return shutil.which("lean")


def run_lean(source, timeout=TIMEOUT):
    """Lean을 실행해 JSON 출력 글을 돌려준다. 시간 초과면 None."""
    command = lean_command()
    if command is None:
        return json.dumps(dict(severity="error", data="lean 명령을 찾지 못했습니다", pos=None))
    with TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        Path(folder, "check.lean").write_text(source, encoding="utf-8")
        log = Path(folder, "out.jsonl")
        with log.open("wb") as out:
            try:
                subprocess.run(
                    [
                        command,
                        "--json",
                        "-DmaxErrors=1000000",
                        f"-DmaxRecDepth={MAX_REC_DEPTH}",
                        "check.lean",
                    ],
                    cwd=folder,
                    stdout=out,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL,
                    timeout=timeout,
                )
            except subprocess.TimeoutExpired:
                return None
        return log.read_text(encoding="utf-8", errors="replace")


def read_assignment(text):
    found = {}
    for line in text.splitlines()[1:]:
        name, sep, value = line.partition(" = ")
        if sep and value.strip() in ("true", "false"):
            found[name.strip().strip("«»")] = value.strip() == "true"
    return found


def read_outcomes(claims, spans, output):
    """Lean 출력을 확인마다 통과, 반례, 오류, 시간 초과로 가른다."""
    if output is None:
        return [Outcome(c.name, "timeout", message="Lean 시간 초과") for c in claims]
    version, problems, stray, ended = None, {}, [], False
    for line in output.splitlines():
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            severity, data, pos = item["severity"], item["data"], item.get("pos")
        except ValueError, KeyError, TypeError:
            stray.append(line.strip())
            continue
        if severity == "information" and data.strip('"') == END:
            ended = True
        elif severity == "information" and version is None:
            version = data.strip('"')
        elif severity == "error":
            row = pos["line"] if pos else 0
            owner = next((name for a, b, name in spans if a <= row <= b), None)
            if owner is None:
                stray.append(data)
            else:
                problems.setdefault(owner, []).append(data)
    trouble = None
    if stray:
        # 오류가 있는지와 보여 줄 첫 줄을 나눈다. 첫 줄이 비어도 오류다.
        shown = [line.strip() for text in stray for line in text.splitlines() if line.strip()]
        trouble = shown[0] if shown else "Lean 출력에 내용 없는 오류가 있습니다"
    elif version != LEAN_VERSION:
        trouble = f"Lean {LEAN_VERSION}이 필요합니다(지금 {version or '알 수 없음'})"
    elif not ended:
        trouble = "Lean이 파일을 끝까지 확인하지 못했습니다"
    if trouble:
        return [Outcome(c.name, "error", message=trouble) for c in claims]
    outcomes = []
    for claim in claims:
        found = problems.get(claim.name)
        if not found:
            outcomes.append(Outcome(claim.name, "proved"))
        elif len(found) == 1 and found[0].startswith(FOUND):
            assignment = read_assignment(found[0])
            if assignment:
                outcomes.append(Outcome(claim.name, "counterexample", assignment))
            else:
                # 배정을 하나도 못 읽으면 보여 줄 반례가 Lean 것이 아니게 되므로 오류로 둔다.
                message = "Lean 반례의 배정을 읽지 못했습니다"
                outcomes.append(Outcome(claim.name, "error", message=message))
        elif len(found) == 1 and REDUCED in found[0]:
            # 식을 줄이다가 목표가 거짓이 되어 배정 없이 물리친 경우.
            outcomes.append(Outcome(claim.name, "rejected", {}))
        elif len(found) == 1 and claim.kind == "holds" and found[0].rstrip().endswith("is false"):
            outcomes.append(Outcome(claim.name, "refuted"))
        else:
            outcomes.append(Outcome(claim.name, "error", message=found[0].splitlines()[0]))
    return outcomes


def check(claims, runner=run_lean):
    """확인 묶음을 Lean 파일 하나로 실행한다. (확인별 결과, Lean 파일 글)을 돌려준다."""
    claims = list(claims)
    source, spans = lean_source(claims)
    return read_outcomes(claims, spans, runner(source)), source
