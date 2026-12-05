"""사람 수를 늘린 사슬 조건으로 린 증명 시간을 잰다.

조건: x0는 간다, x(i)가 가면 x(i+1)도 간다  =>  마지막 사람도 간다
방법: decide, simp_all, bv_decide

실행: python scale.py   (lean 명령이 PATH에 있어야 함)
"""
import subprocess
import tempfile
import time
from pathlib import Path


def decide_src(n):
    vs = " ".join(f"x{i}" for i in range(n))
    hyps = " → ".join(["x0 = true"] + [f"(!x{i} || x{i+1}) = true" for i in range(n - 1)])
    return f"example : ∀ {vs} : Bool, {hyps} → x{n-1} = true := by decide\n"


def simp_src(n):
    args = " ".join(f"(x{i} : Prop)" for i in range(n))
    hs = " ".join(["(h0 : x0)"] + [f"(h{i+1} : x{i} → x{i+1})" for i in range(n - 1)])
    return f"example {args} {hs} : x{n-1} := by simp_all\n"


def bv_src(n):
    args = " ".join(f"(x{i} : Bool)" for i in range(n))
    hs = " ".join(["(h0 : x0 = true)"] + [f"(h{i+1} : (!x{i} || x{i+1}) = true)" for i in range(n - 1)])
    return f"import Std.Tactic.BVDecide\nexample {args} {hs} : x{n-1} = true := by bv_decide\n"


CASES = [
    ("decide", decide_src, [6, 10, 14, 18]),
    ("simp_all", simp_src, [18, 100, 300]),
    ("bv_decide", bv_src, [10, 30, 100, 300]),
]


def main():
    with tempfile.TemporaryDirectory() as d:
        for name, make, sizes in CASES:
            for n in sizes:
                f = Path(d) / f"{name}_{n}.lean"
                f.write_text(make(n), encoding="utf-8")
                t = time.time()
                try:
                    p = subprocess.run(["lean", str(f)], capture_output=True, text=True,
                                       encoding="utf-8", timeout=300)
                    result = "성공" if p.returncode == 0 else "실패: " + (p.stdout + p.stderr).strip().splitlines()[0][-80:]
                except subprocess.TimeoutExpired:
                    result = "시간 초과"
                print(f"{name:10} {n:4}명 {time.time() - t:6.1f}초  {result}")


if __name__ == "__main__":
    main()
