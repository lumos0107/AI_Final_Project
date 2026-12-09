"""GPT 검토(docs/research/part_a/gpt_review/07_try_steps_3_4_answer_0141.md 1장)의 216개 조합 검산을 따로 해 본다 (12/4).

세 사람 a, b, c가 각자 다른 두 사람에 대한 단조 조건 C_i를 하나씩 가짐.
C_i 후보 6개: 참, 거짓, x, y, x∧y, x∨y (x, y는 다른 두 사람) -> 6^3 = 216 조합.
확인할 것
  1) B안(x_i → C_i)의 최대 인원 값은 하나뿐이고 최대 고정점(gfp)과 같다
  2) A안(C_i → x_i)의 확정 참석 = 최소 고정점(lfp), 확정 불참은 없음
  3) 완성안(x_i ↔ C_i)의 확정 참석 = lfp, 확정 불참 = gfp 밖
  4) 완성안 확정 참석 = A안 확정 참석, 완성안 확정 불참 = B안 확정 불참
사용: python -I fixpoint_216.py
"""
import itertools

P = ["a", "b", "c"]
OPS = ["T", "F", "x", "y", "and", "or"]


def cond(op, i, v):
    x, y = [p for p in P if p != i]
    return {"T": True, "F": False, "x": v[x], "y": v[y],
            "and": v[x] and v[y], "or": v[x] or v[y]}[op]


def run():
    vals = [dict(zip(P, bits)) for bits in itertools.product([False, True], repeat=3)]
    bad = 0
    for ops in itertools.product(OPS, repeat=3):
        C = dict(zip(P, ops))
        F = lambda v: {i: cond(C[i], i, v) for i in P}
        lo, hi = {i: False for i in P}, {i: True for i in P}
        for _ in range(4):
            lo, hi = F(lo), F(hi)
        lfp = {i for i in P if lo[i]}
        gfp = {i for i in P if hi[i]}
        A = [v for v in vals if all((not cond(C[i], i, v)) or v[i] for i in P)]
        B = [v for v in vals if all((not v[i]) or cond(C[i], i, v) for i in P)]
        Cm = [v for v in vals if all(v[i] == cond(C[i], i, v) for i in P)]
        t = lambda ms: {i for i in P if all(m[i] for m in ms)}
        f = lambda ms: {i for i in P if not any(m[i] for m in ms)}
        best = max(sum(m.values()) for m in B)
        tops = [m for m in B if sum(m.values()) == best]
        ok = (len(tops) == 1 and {i for i in P if tops[0][i]} == gfp
              and t(A) == lfp and f(A) == set()
              and t(Cm) == lfp and f(Cm) == set(P) - gfp
              and t(Cm) == t(A) and f(Cm) == f(B))
        if not ok:
            bad += 1
            print("어긋남", C)
    print(f"조합 216개 중 어긋남 {bad}개")


if __name__ == "__main__":
    run()
