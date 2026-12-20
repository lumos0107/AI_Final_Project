"""3단계 DB 활성 식(데모 세 편, 시점·전언 켬/끔 20건)만으로 손정답의 충돌 여부, 판정 값, 예시 배정이 나오는지 SAT로 확인한다."""
import itertools
import json
import sys
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Glucose3

CASES = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))


def encode(t, pool, cnf):
    op = t["op"]
    if op == "atom":
        return pool.id(("atom", t["id"]))
    kids = [encode(a, pool, cnf) for a in t.get("args", [])]
    g = pool.id(("gate", json.dumps(t, sort_keys=True)))
    if op == "not":
        cnf.extend([[-g, -kids[0]], [g, kids[0]]])
    elif op == "and":
        cnf.extend([[-g, k] for k in kids] + [[g] + [-k for k in kids]])
    elif op == "or":
        cnf.extend([[g, -k] for k in kids] + [[-g] + kids])
    elif op == "imp":
        a, b = kids
        cnf.extend([[-g, -a, b], [g, a], [g, -b]])
    elif op == "iff":
        a, b = kids
        cnf.extend([[-g, -a, b], [-g, a, -b], [g, a, b], [g, -a, -b]])
    elif op == "count":
        k, cmp = t["k"], t["cmp"]
        lo = {"ge": k, "gt": k + 1, "eq": k, "le": 0, "lt": 0}[cmp]
        hi = {"ge": len(kids), "gt": len(kids), "eq": k, "le": k, "lt": k - 1}[cmp]
        at_least = pool.id(("ge", g)); at_most = pool.id(("le", g))
        for lits, bound, fn, flag in ((kids, lo, CardEnc.atleast, at_least), (kids, hi, CardEnc.atmost, at_most)):
            enc = fn(lits=lits, bound=max(bound, 0), vpool=pool, encoding=EncType.seqcounter) if 0 <= bound <= len(kids) else None
            if enc is None or bound < 0:
                cnf.append([-flag])
            else:
                for c in enc.clauses:
                    cnf.append([-flag] + c)
        cnf.extend([[-g, at_least], [-g, at_most]])
    else:
        raise ValueError(op)
    return g


def solve():
    out = []
    for c in CASES:
        pool, cnf = IDPool(), CNF()
        for t in c["db_active"]:
            cnf.append([encode(t, pool, cnf)])
        atom = {a: pool.id(("atom", a)) for a in c["atoms"]}
        with Glucose3(bootstrap_with=cnf.clauses) as s:
            status = "normal" if s.solve() else "conflict"
            values = {}
            for a in c["expected_values"]:
                can_t, can_f = s.solve(assumptions=[atom[a]]), s.solve(assumptions=[-atom[a]])
                values[a] = None if can_t and can_f else (True if can_t else (False if can_f else "conflict"))
            witness = {}
            for a, (wt, wf) in c["witness"].items():
                ok = []
                for w, want in ((wt, True), (wf, False)):
                    lits = [atom[x] if v else -atom[x] for x, v in (w or {}).items() if x in atom]
                    ok.append(bool(w) and w.get(a) is want and s.solve(assumptions=lits))
                witness[a] = ok
        out.append({"case": f"{c['demo']}@{c['seq']}/{c['hearsay']}", "status": status, "expected_status": c["expected_status"],
                    "values": values, "expected_values": c["expected_values"], "witness_ok": witness})
    mism = [o["case"] for o in out if o["status"] != o["expected_status"] or o["values"] != o["expected_values"]
            or not all(all(v) for v in o["witness_ok"].values())]
    return {"cases": len(out), "mismatches": mism, "results": out}


def ev(t, val):
    op = t["op"]
    if op == "atom":
        return val[t["id"]]
    r = [ev(a, val) for a in t.get("args", [])]
    if op == "not": return not r[0]
    if op == "and": return all(r)
    if op == "or": return any(r)
    if op == "imp": return (not r[0]) or r[1]
    if op == "iff": return r[0] == r[1]
    n = sum(r); k = t["k"]
    return {"ge": n >= k, "gt": n > k, "eq": n == k, "le": n <= k, "lt": n < k}[t["cmp"]]


def verify(solution):
    assert solution["cases"] == len(CASES) == 20
    for c, o in zip(CASES, solution["results"]):
        models = []
        for bits in itertools.product((False, True), repeat=len(c["atoms"])):
            val = dict(zip(c["atoms"], bits))
            if all(ev(t, val) for t in c["db_active"]):
                models.append(val)
        assert o["status"] == ("normal" if models else "conflict"), o["case"]
        for a, v in o["values"].items():
            seen = {m[a] for m in models}
            assert v == (None if seen == {True, False} else (True if seen == {True} else (False if seen == {False} else "conflict"))), (o["case"], a)


def main(check=False):
    solution = solve()
    if check:
        verify(solution)
    print(json.dumps(solution, ensure_ascii=False))


if __name__ == "__main__":
    main()
