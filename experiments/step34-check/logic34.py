"""3·4단계 시험 (12/4, #32): 발화 JSON -> 명제식 -> 결론.

같은 발화 JSON을 세 가지로 옮기고(옮기는 식), 결론을 내는 방법별로 비교한다.
  A안   : "X 가면 감" -> X -> 나,  결론은 확실한 것만(함의)
  B안   : "X 가면 감" -> 나 -> X,  결론은 참인 사람 원자가 가장 많은 값(최대)
  완성안: "X 가면 감" -> 나 <-> X, 결론은 확실한 것만 + 최대 둘 다

사람이 적으므로 모든 값을 넣어 본다(전수 조사). 외부 원자(교수)는 사람 수에 넣지 않는다.
사용: python -I -X utf8 logic34.py [결과 md 경로]
"""
import itertools
import json
import sys

# ---------- 논리식 나무 (JSON으로 넘길 모양) ----------
T = {"op": "true"}


def atom(n): return {"op": "atom", "name": n}
def neg(a): return {"op": "not", "arg": a}
def conj(xs): return xs[0] if len(xs) == 1 else {"op": "and", "args": xs}
def disj(xs): return xs[0] if len(xs) == 1 else {"op": "or", "args": xs}
def imp(a, b): return {"op": "imp", "l": a, "r": b}
def iff(a, b): return {"op": "iff", "l": a, "r": b}


def ev(f, v):
    o = f["op"]
    if o == "true": return True
    if o == "atom": return v[f["name"]]
    if o == "not": return not ev(f["arg"], v)
    if o == "and": return all(ev(x, v) for x in f["args"])
    if o == "or": return any(ev(x, v) for x in f["args"])
    if o == "imp": return (not ev(f["l"], v)) or ev(f["r"], v)
    if o == "iff": return ev(f["l"], v) == ev(f["r"], v)
    raise ValueError(o)


def atoms_of(f, acc):
    o = f["op"]
    if o == "atom": acc.add(f["name"])
    elif o == "not": atoms_of(f["arg"], acc)
    elif o in ("and", "or"):
        for x in f["args"]: atoms_of(x, acc)
    elif o in ("imp", "iff"):
        atoms_of(f["l"], acc); atoms_of(f["r"], acc)
    return acc


def show(f, ko):
    o = f["op"]
    if o == "true": return "참"
    if o == "atom": return ko.get(f["name"], f["name"])
    if o == "not": return "¬" + show(f["arg"], ko)
    if o == "and": return "(" + " ∧ ".join(show(x, ko) for x in f["args"]) + ")"
    if o == "or": return "(" + " ∨ ".join(show(x, ko) for x in f["args"]) + ")"
    if o == "imp": return show(f["l"], ko) + " → " + show(f["r"], ko)
    if o == "iff": return show(f["l"], ko) + " ↔ " + show(f["r"], ko)


def lean(f):
    """Bool 꼴 Lean 식 (파트 B Test3와 같은 꼴)."""
    o = f["op"]
    if o == "true": return "true"
    if o == "atom": return f["name"]
    if o == "not": return "(!" + lean(f["arg"]) + ")"
    if o == "and": return "(" + " && ".join(lean(x) for x in f["args"]) + ")"
    if o == "or": return "(" + " || ".join(lean(x) for x in f["args"]) + ")"
    if o == "imp": return "(!" + lean(f["l"]) + " || " + lean(f["r"]) + ")"
    if o == "iff": return "(" + lean(f["l"]) + " == " + lean(f["r"]) + ")"


# ---------- 3단계: 발화 JSON -> 전제 ----------
def att(pid, ev_id): return f"attend_{pid}_{ev_id}"


def literal(c, event):
    a = atom(att(c["subject"], event))
    return neg(a) if c.get("negated") else a


def translate(utts, mode, hearsay=True):
    """mode: 'A' | 'B' | 'C'(완성). 같은 사람의 참석에 대한 말은 나중 것만 남긴다(03 4장 라 3)."""
    used = [u for u in utts if u["kind"] != "질문" and (hearsay or u["kind"] != "전언")]
    latest = {}
    for u in used:  # 메시지 순서대로 들어 있다고 둔다
        latest[(u["subject"], u["event"])] = u
    replaced = [u["id"] for u in used if latest[(u["subject"], u["event"])] is not u]
    prem = []
    for i, u in enumerate([u for u in used if latest[(u["subject"], u["event"])] is u], 1):
        L = literal(u, u["event"])
        conds = [literal(c, u["event"]) for c in u.get("conditions", [])]
        if not conds:
            f = L
        else:
            C = conj(conds) if u.get("join", "모두") == "모두" else disj(conds)
            k = u.get("cond_kind", "면")
            if k == "양방향" or mode == "C":
                f = iff(L, C)
            elif k == "때만" or mode == "B":
                f = imp(L, C)
            else:
                f = imp(C, L)
        prem.append({"id": f"p{i}", "utt": u["id"], "said_by": u["said_by"], "source": u.get("source"),
                     "kind": u["kind"], "evidence": u.get("evidence", [u["id"]]), "formula": f})
    return prem, replaced


# ---------- 4단계: 결론 ----------
def models(prem, names):
    out = []
    for bits in itertools.product([False, True], repeat=len(names)):
        v = dict(zip(names, bits))
        if all(ev(p["formula"], v) for p in prem):
            out.append(v)
    return out


def entail(ms, names):
    if not ms:
        return None
    r = {}
    for n in names:
        vals = {m[n] for m in ms}
        r[n] = "감" if vals == {True} else "안 감" if vals == {False} else "미정"
    return r


def maximum(ms, people):
    if not ms:
        return None, []
    best = max(sum(m[p] for p in people) for m in ms)
    tops = [m for m in ms if sum(m[p] for p in people) == best]
    return best, tops


def maximum_fixed(ms, spoken, ext):
    """고친 최대: 참석에 대해 말한 사람만 세고, 외부 원자(교수) 값은 고르지 않고 값마다 따로 낸다."""
    groups = {}
    for m in ms:
        groups.setdefault(tuple(m[e] for e in ext), []).append(m)
    return {k: maximum(g, spoken) for k, g in sorted(groups.items())}


def max_fixed(ms, speakers, externals, ko):
    """고친 최대: 외부 원자 값마다 따로, 참석 말을 한 사람만 센다."""
    if not ms:
        return "모형 없음"
    out = []
    for ext in itertools.product([False, True], repeat=len(externals)):
        grp = [m for m in ms if all(m[e] == v for e, v in zip(externals, ext))]
        tag = ", ".join(f"{ko[e]} {'옴' if v else '안 옴'}" for e, v in zip(externals, ext)) or "외부 원자 없음"
        if not grp:
            out.append(f"{tag}: 모형 없음")
            continue
        best = max(sum(m[p] for p in speakers) for m in grp)
        tops = {",".join(ko[p] for p in speakers if m[p]) or "아무도" for m in grp
                if sum(m[p] for p in speakers) == best}
        out.append(f"{tag}: {best}명 " + " / ".join(sorted(tops)))
    return "; ".join(out)


def mus(prem, names):
    """지우기 방식 최소 모순 집합: 하나씩 빼 보고 그래도 모순이면 뺀 채로 둔다."""
    core = list(prem)
    for p in list(core):
        rest = [q for q in core if q is not p]
        if not models(rest, names):
            core = rest
    return core


# ---------- 시험 대화 ----------
def U(i, by, kind, subj, ev="mt1", neg=False, conds=(), join="모두", ck="면", src=None):
    return {"id": i, "said_by": by, "kind": kind, "subject": subj, "event": ev, "negated": neg,
            "conditions": [{"subject": s, "negated": n} for s, n in conds], "join": join,
            "cond_kind": ck, "source": src or by}


CASES = {
    "MT(03 예)": {
        "ko": {"jihyun": "지현", "subin": "수빈", "junho": "준호", "prof": "교수", "minsu": "민수"},
        "people": ["jihyun", "subin", "junho", "minsu"], "external": ["prof"],
        "utts": [U("m1", "minsu", "질문", "minsu"),
                 U("m2", "jihyun", "의향", "jihyun", conds=[("subin", False)]),
                 U("m3", "subin", "의향", "subin", conds=[("prof", True)]),
                 U("m4", "junho", "의향", "junho", conds=[("jihyun", False), ("subin", False)]),
                 U("m5", "ta", "전언", "prof", neg=True, src="미상")],
    },
    "서로 조건": {
        "ko": {"jisu": "지수", "minho": "민호"},
        "people": ["jisu", "minho"], "external": [],
        "utts": [U("m1", "jisu", "의향", "jisu", conds=[("minho", False)]),
                 U("m2", "minho", "의향", "minho", conds=[("jisu", False)])],
    },
    "파트 B 4명+교수(교수 옴)": {
        "ko": {"jisu": "지수", "minho": "민호", "seoyeon": "서연", "haeun": "하은", "prof": "교수"},
        "people": ["jisu", "minho", "seoyeon", "haeun"], "external": ["prof"],
        "utts": [U("m1", "jisu", "의향", "jisu", conds=[("minho", False)]),
                 U("m2", "minho", "의향", "minho", conds=[("jisu", False)]),
                 U("m3", "seoyeon", "의향", "seoyeon", conds=[("prof", True)]),
                 U("m4", "haeun", "의향", "haeun", conds=[("seoyeon", False), ("minho", False)]),
                 U("m5", "ta", "전언", "prof", src="미상")],
    },
    "부정 조건(철수·영희)": {
        "ko": {"cheolsu": "철수", "younghee": "영희"},
        "people": ["cheolsu", "younghee"], "external": [],
        "utts": [U("m1", "cheolsu", "의향", "cheolsu", conds=[("younghee", True)]),
                 U("m2", "younghee", "의향", "younghee", conds=[("cheolsu", False)])],
    },
}


def run_case(name, c, mode, hearsay=True):
    prem, replaced = translate(c["utts"], mode, hearsay)
    names = sorted(set().union(*[atoms_of(p["formula"], set()) for p in prem]) |
                   {att(p, "mt1") for p in c["people"]})
    ko = {att(k, "mt1"): v for k, v in c["ko"].items()}
    ms = models(prem, names)
    ppl = [att(p, "mt1") for p in c["people"]]
    ext = [att(e, "mt1") for e in c["external"] if att(e, "mt1") in names]
    said = {att(u["subject"], u["event"]) for u in c["utts"]
            if u["kind"] != "질문" and (hearsay or u["kind"] != "전언")}
    spoken = [p for p in ppl if p in said]
    return {"prem": prem, "replaced": replaced, "names": names, "ko": ko, "models": ms,
            "entail": entail(ms, names), "max": maximum(ms, ppl), "people": ppl,
            "ext": ext, "spoken": spoken, "maxfix": maximum_fixed(ms, spoken, ext),
            "mus": mus(prem, names) if not ms else []}


def fixed_cell(r, p):
    if not r["models"]:
        return "전제 충돌"
    if p in r["ext"]:
        return "-"
    if p not in r["spoken"]:
        return "말 안 함"
    parts = []
    for k, (best, tops) in r["maxfix"].items():
        vals = {t[p] for t in tops}
        v = "감" if vals == {True} else "안 감" if vals == {False} else "갈림"
        tag = ",".join(r["ko"][e] + ("○" if b else "×") for e, b in zip(r["ext"], k))
        parts.append((tag + " " if tag else "") + v)
    return " / ".join(parts)


def fmt_max(r):
    best, tops = r["max"]
    if best is None:
        return "모형 없음"
    ws = [",".join(r["ko"][p] for p in r["people"] if m[p]) or "아무도" for m in tops]
    return f"{best}명: " + " / ".join(ws)


def main(out_path=None):
    lines = ["# 3·4단계 시험 결과 (logic34.py 출력)", ""]
    for name, c in CASES.items():
        hs_opts = [True, False] if any(u["kind"] == "전언" for u in c["utts"]) else [True]
        for hs in hs_opts:
            lines.append(f"## {name}" + ("" if len(hs_opts) == 1 else (" — 전언 켬" if hs else " — 전언 끔")))
            lines.append("")
            res = {m: run_case(name, c, m, hs) for m in "ABC"}
            for m, lab in (("A", "A안(→)"), ("B", "B안(←)"), ("C", "완성안(↔)")):
                lines.append(f"- {lab} 전제: " + "; ".join(show(p["formula"], res[m]["ko"]) for p in res[m]["prem"])
                             + f" — 모형 {len(res[m]['models'])}개")
            lines.append("")
            ppl = res["A"]["people"]
            ko = res["A"]["ko"]
            lines.append("| 사람 | A안 확실한 것 | B안 최대 | 완성안 확실한 것 | 완성안 최대 | 완성안 고친 최대 |")
            lines.append("|---|---|---|---|---|---|")
            for p in ppl + [a for a in res["A"]["names"] if a not in ppl]:
                cells = []
                for m, kind in (("A", "e"), ("B", "x"), ("C", "e"), ("C", "x")):
                    r = res[m]
                    if kind == "e":
                        cells.append("전제 충돌" if r["entail"] is None else r["entail"].get(p, "-"))
                    else:
                        best, tops = r["max"]
                        if best is None:
                            cells.append("전제 충돌")
                        else:
                            vals = {t[p] for t in tops}
                            cells.append("감" if vals == {True} else "안 감" if vals == {False} else "갈림")
                cells.append(fixed_cell(res["C"], p))
                lines.append(f"| {ko.get(p, p)} | " + " | ".join(cells) + " |")
            lines.append("")
            lines.append(f"- 최대: B안 {fmt_max(res['B'])}, 완성안 {fmt_max(res['C'])}")
            spk = [att(s, "mt1") for s in c["people"]
                   if any(u["subject"] == s and u["kind"] != "질문" for u in c["utts"])]
            ext = [att(e, "mt1") for e in c["external"]
                   if att(e, "mt1") in res["B"]["names"]]
            for m, lab in (("B", "B안"), ("C", "완성안")):
                lines.append(f"- 고친 최대({lab}, 외부 원자 경우별, 참석 말을 한 사람만 셈): "
                             + max_fixed(res[m]["models"], spk, ext, res[m]["ko"]))
            for m in "ABC":
                if res[m]["mus"]:
                    lines.append(f"- {m}안 부딪힌 전제: " + "; ".join(
                        f"{p['id']}({p['utt']}) {show(p['formula'], res[m]['ko'])}" for p in res[m]["mus"]))
            lines.append("")
    lines += ["## 가설 확인 (완성안 = 최소·최대 고정점)", "", fixpoint_check(), ""]
    txt = "\n".join(lines)
    print(txt)
    if out_path:
        open(out_path, "w", encoding="utf-8").write(txt + "\n")


def fixpoint_check():
    """가설 확인: 사람 원자의 부정이 조건에 없으면(단조), 외부 값마다
    완성안 '감' = 최소 고정점(lfp), 완성안 '안 감' = 최대 고정점(gfp) 밖, 고친 최대 = gfp."""
    out = []
    for name, c in CASES.items():
        for hs in ([True, False] if any(u["kind"] == "전언" for u in c["utts"]) else [True]):
            used = [u for u in c["utts"] if u["kind"] != "질문" and (hs or u["kind"] != "전언")]
            ext_ids = set(c["external"])
            mono = all(not (cd["negated"] and cd["subject"] not in ext_ids)
                       for u in used for cd in u["conditions"]) and \
                all(not (u["negated"] and u["conditions"]) for u in used)
            r = run_case(name, c, "C", hs)
            if not mono:
                out.append(f"- {name}{'' if hs else ' (전언 끔)'}: 단조 아님(사람 원자의 부정), 확인 대상 아님")
                continue
            heads = {}
            for u in used:
                heads[att(u["subject"], u["event"])] = u  # 나중 것
            ok = True
            for k, (best, tops) in r["maxfix"].items():
                extv = dict(zip(r["ext"], k))
                # 외부 원자가 전제로 정해진 경우는 그 값만 남아 있다
                def F(x):
                    y = {}
                    for p in r["spoken"]:
                        u = heads[p]
                        if u["negated"] and not u["conditions"]:
                            y[p] = False
                            continue
                        vals = [(extv[att(cd["subject"], u["event"])] if att(cd["subject"], u["event"]) in extv
                                 else x[att(cd["subject"], u["event"])]) != cd["negated"] for cd in u["conditions"]]
                        y[p] = (all(vals) if u.get("join", "모두") == "모두" else any(vals)) if vals else True
                    return y
                lo = {p: False for p in r["spoken"]}
                hi = {p: True for p in r["spoken"]}
                for _ in range(len(r["spoken"]) + 1):
                    lo, hi = F(lo), F(hi)
                grp = [m for m in r["models"] if tuple(m[e] for e in r["ext"]) == k]
                cert_t = {p for p in r["spoken"] if all(m[p] for m in grp)}
                cert_f = {p for p in r["spoken"] if not any(m[p] for m in grp)}
                top = {p for p in r["spoken"] if all(t[p] for t in tops)}
                ok &= cert_t == {p for p in lo if lo[p]} and cert_f == {p for p in hi if not hi[p]} \
                    and top == {p for p in hi if hi[p]} \
                    and len({tuple(t[p] for p in r["spoken"]) for t in tops}) == 1
            out.append(f"- {name}{'' if hs else ' (전언 끔)'}: {'맞음' if ok else '어긋남'}")
    return "\n".join(out)


def lean_file(case="MT(03 예)", mode="A"):
    """전제 + 결론을 Lean(Bool, bv_decide) 파일로 찍는다. 미정은 두 값을 예로 보인다."""
    c = CASES[case]
    r = run_case(case, c, mode, True)
    vs = " ".join(r["names"])
    hyps = " ".join(f"(h_{p['id']} : ({lean(p['formula'])}) = true)" for p in r["prem"])
    rule = " && ".join(lean(p["formula"]) for p in r["prem"])
    out = ["import Std.Tactic.BVDecide", "",
           "-- " + "; ".join(f"{p['id']}={p['utt']}" for p in r["prem"]),
           f"def rule ({vs} : Bool) : Bool :=", f"  {rule}", ""]
    for n, val in r["entail"].items():
        if val == "감":
            out.append(f"theorem goes_{n} ({vs} : Bool) {hyps} : {n} = true := by bv_decide")
        elif val == "안 감":
            out.append(f"theorem not_{n} ({vs} : Bool) {hyps} : {n} = false := by bv_decide")
        else:
            w1 = next(m for m in r["models"] if m[n])
            w0 = next(m for m in r["models"] if not m[n])
            for tag, w in (("yes", w1), ("no", w0)):
                args = " ".join("true" if w[k] else "false" for k in r["names"])
                out.append(f"example : rule {args} = true := by decide  -- 미정 {n}: {tag}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "lean":
        open(sys.argv[2], "w", encoding="utf-8").write(lean_file(mode=sys.argv[3] if len(sys.argv) > 3 else "A"))
        print("lean written")
    elif len(sys.argv) > 2 and sys.argv[1] == "json":
        prem, _ = translate(CASES["MT(03 예)"]["utts"], "A")
        json.dump(prem, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("json written")
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else None)
