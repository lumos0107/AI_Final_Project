"""LLM 출력 채점 (12/4). 03 4장 바의 2단계 지표와 전체 지표 일부.

사용: python -I -X utf8 evaluate.py <모델 폴더 이름> [<모델 폴더 이름> ...]
출력: results_<모델>.md, 표준 출력에 요약
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cases import CASES  # noqa: E402

FIELDS = ["kind", "negated", "conditions", "join", "cond_kind", "said_by", "source", "evidence"]


# ---------- 맞춰 보기 ----------
def cond_set(it):
    return frozenset((c["subject"], bool(c["negated"])) for c in it.get("conditions", []))


def graded(g):
    """정답 항목마다 채점할 칸."""
    if g["kind"] == "질문":
        return ["kind", "said_by"]
    f = ["kind", "negated", "conditions", "said_by", "source", "evidence"]
    if len(g["conditions"]) >= 2:
        f.append("join")
    if g["conditions"]:
        f.append("cond_kind")
    return f


def same(field, g, p):
    if field == "conditions":
        return cond_set(g) == cond_set(p)
    if field == "evidence":
        return set(g["evidence"]) == set(p.get("evidence", []))
    return g.get(field) == p.get(field)


def match(gold, pred):
    used, pairs = set(), []
    for g in gold:
        best, bscore = None, -1
        for j, p in enumerate(pred):
            if j in used or not set(g["evidence"]) & set(p.get("evidence", [])):
                continue
            if g["kind"] == "질문":
                ok = p.get("kind") == "질문" and p.get("said_by") == g["said_by"]
            else:
                ok = p.get("subject") == g["subject"]
            if not ok:
                continue
            score = sum(same(f, g, p) for f in graded(g))
            if score > bscore:
                best, bscore = j, score
        if best is not None:
            used.add(best)
        pairs.append((g, pred[best] if best is not None else None))
    extra = [p for j, p in enumerate(pred) if j not in used]
    return pairs, extra


def bad_ids(c, pred):
    ppl, ext, msgs = set(c["people"]), set(c["external"]), {m[0] for m in c["msgs"]}
    bad = 0
    for p in pred:
        names = [p.get("said_by")] + [p.get("subject")] + [x["subject"] for x in p.get("conditions", [])]
        bad += (p.get("said_by") not in ppl) + sum(n not in ppl | ext for n in names[1:]) + \
            (p.get("source") not in ppl | ext | {"미상"}) + sum(e not in msgs for e in p.get("evidence", []))
    return bad


# ---------- 결론 (A안 방향 + 확실한 것만, 같은 사람 말은 나중 것) ----------
def lit(subj, neg, v):
    return (not v[subj]) if neg else v[subj]


def conclusions(c, items, hearsay=True):
    order = {m[0]: i for i, m in enumerate(c["msgs"])}
    use = [it for it in items if it.get("kind") in ("의향", "전언") and (hearsay or it.get("kind") != "전언")]
    latest = {}
    for it in sorted(use, key=lambda it: max([order.get(e, -1) for e in it.get("evidence", [])] or [-1])):
        latest[it.get("subject")] = it
    prem = list(latest.values())
    atoms = sorted(set(c["people"]) | set(c["external"]) |
                   {it.get("subject") for it in prem} | {x["subject"] for it in prem for x in it.get("conditions", [])})

    def holds(it, v):
        L = lit(it["subject"], it.get("negated", False), v)
        cs = [lit(x["subject"], x["negated"], v) for x in it.get("conditions", [])]
        if not cs:
            return L
        C = all(cs) if it.get("join", "모두") == "모두" else any(cs)
        k = it.get("cond_kind", "면")
        return (L == C) if k == "양방향" else ((not L) or C) if k == "때만" else ((not C) or L)

    models = []
    for bits in itertools.product([False, True], repeat=len(atoms)):
        v = dict(zip(atoms, bits))
        if all(holds(it, v) for it in prem):
            models.append(v)
    if not models:
        return {p: "전제 충돌" for p in c["people"]}
    out = {}
    for p in list(c["people"]) + list(c["external"]):
        vals = {m[p] for m in models}
        out[p] = "감" if vals == {True} else "안 감" if vals == {False} else "미정"
    return out


# ---------- 단순 문장 (코드가 칸에서 만듦) ----------
def has_final(word):
    ch = word[-1]
    return "가" <= ch <= "힣" and (ord(ch) - 0xAC00) % 28 != 0


def josa(word, a, b):
    return word + (a if has_final(word) else b)


def sentence(c, it):
    name = {**c["people"], **c["external"]}
    n = lambda i: name.get(i, i)
    ev = c["event_ko"]
    S = n(it.get("subject", "?"))
    act = "참석하지 않는다" if it.get("negated") else "참석한다"
    k = it.get("kind")
    if k == "질문":
        return f"(질문) {josa(n(it.get('said_by')), '이', '가')} {ev} 참석을 묻는다. 명제를 만들지 않는다."
    if k == "가능":
        return f"{josa(S, '은', '는')} {ev}에 참석할 수 있다고 말한다. 참석 의사로 보지 않는다."
    conds = [josa(n(x["subject"]), "이", "가") + (" 참석하지 않고" if x["negated"] else " 참석하고") for x in it.get("conditions", [])]
    body = ""
    if conds:
        last = conds[-1].rsplit(" ", 1)
        if it.get("join") == "하나라도" and len(conds) > 1:
            names = ", ".join(n(x["subject"]) for x in it["conditions"])
            core = f"{names} 가운데 한 명이라도 참석"
        elif len(conds) > 1:
            names = ", ".join(n(x["subject"]) for x in it["conditions"])
            neg_all = all(x["negated"] for x in it["conditions"])
            core = f"{names}{'이 모두 참석하지 않' if neg_all else '이 모두 참석'}"
        else:
            core = last[0] + (" 참석하지 않" if it["conditions"][0]["negated"] else " 참석")
        tail = {"면": "하면", "때만": "할 때만", "양방향": "하면, 그리고 그때만"}[it.get("cond_kind", "면")]
        if core.endswith("않"):
            tail = {"면": "으면", "때만": "을 때만", "양방향": "으면, 그리고 그때만"}[it.get("cond_kind", "면")]
        body = core + tail + " "
    s = f"{body}{josa(S, '은', '는')} {ev}에 {act}."
    if k == "전언":
        src = "미상" if it.get("source") == "미상" else n(it.get("source"))
        s = f"{josa(n(it.get('said_by')), '은', '는')} '{s[:-1]}'고 전한다. (원래 출처: {src})"
    return s


# ---------- 채점 ----------
def load_pred(model, cid):
    f = os.path.join(HERE, "out", model, cid + ".json")
    try:
        return json.load(open(f, encoding="utf-8"))["items"], None
    except Exception as e:  # 형식 오류도 결과로 남긴다
        return [], f"형식 오류: {e}"


def evaluate(model):
    tot = {"gold": 0, "exact": 0, "miss": 0, "extra": 0, "badid": 0, "fmt": 0}
    fc = {f: [0, 0] for f in FIELDS}
    concl = {"on": [0, 0], "off": [0, 0], "decided": [0, 0]}
    lines = [f"# {model} 채점 결과", ""]
    fails = []
    for c in CASES:
        pred, err = load_pred(model, c["id"])
        tot["fmt"] += bool(err)
        pairs, extra = match(c["gold"], pred)
        tot["gold"] += len(c["gold"])
        tot["extra"] += len(extra)
        tot["badid"] += bad_ids(c, pred)
        lines += [f"## {c['id']} {c['test']}", ""]
        if err:
            lines += [f"- {err}", ""]
        lines += ["| 메시지 | 원문 | 단순 문장(LLM 칸 → 코드) | 맞음 |", "|---|---|---|---|"]
        text = {m[0]: m[2] for m in c["msgs"]}
        for g, p in pairs:
            raw = " / ".join(text[e] for e in g["evidence"])
            if p is None:
                tot["miss"] += 1
                lines.append(f"| {','.join(g['evidence'])} | {raw} | (빠뜨림) | ✗ |")
                fails.append(f"{c['id']} {','.join(g['evidence'])} 빠뜨림 ({raw})")
                continue
            wrong = [f for f in graded(g) if not same(f, g, p)]
            for f in graded(g):
                fc[f][1] += 1
                fc[f][0] += f not in wrong
            tot["exact"] += not wrong
            mark = "✓" if not wrong else "✗ " + ",".join(wrong)
            lines.append(f"| {','.join(g['evidence'])} | {raw} | {sentence(c, p)} | {mark} |")
            if wrong:
                fails.append(f"{c['id']} {','.join(g['evidence'])} '{raw}': " + "; ".join(
                    f"{f} 정답 {json.dumps(g.get(f) if f != 'conditions' else sorted(cond_set(g)), ensure_ascii=False)} "
                    f"/ LLM {json.dumps(p.get(f) if f != 'conditions' else sorted(cond_set(p)), ensure_ascii=False)}"
                    for f in wrong) + (f" [{g['note']}]" if g.get("note") else ""))
        for p in extra:
            lines.append(f"| {','.join(p.get('evidence', []))} | (정답에 없음) | {sentence(c, p)} | ✗ 지어냄 |")
            fails.append(f"{c['id']} 지어냄: {json.dumps(p, ensure_ascii=False)}")
        lines.append("")
        for key, hs in (("on", True), ("off", False)):
            gc, pc = conclusions(c, c["gold"], hs), conclusions(c, pred, hs)
            ppl = list(c["people"])
            concl[key][0] += sum(gc[p] == pc.get(p) for p in ppl)
            concl[key][1] += len(ppl)
            if key == "on":
                dec = [p for p in ppl if gc[p] in ("감", "안 감")]
                concl["decided"][0] += sum(gc[p] == pc.get(p) for p in dec)
                concl["decided"][1] += len(dec)
                diff = [f"{c['people'][p]} 정답 {gc[p]} / LLM {pc.get(p)}" for p in ppl if gc[p] != pc.get(p)]
                lines.append("- 사람별 결론(전언 켬): " + (", ".join(f"{c['people'][p]} {gc[p]}" for p in ppl))
                             + ("" if not diff else " — 틀림: " + "; ".join(diff)))
        lines.append("")
    summ = {
        "항목 수(정답)": tot["gold"],
        "항목 완전 정답": f"{tot['exact']}/{tot['gold']} ({100*tot['exact']/tot['gold']:.1f}%)",
        "빠뜨림": tot["miss"], "지어냄": tot["extra"], "ID 목록 밖 값": tot["badid"], "형식 오류": tot["fmt"],
        **{f"칸 {f}": f"{fc[f][0]}/{fc[f][1]}" for f in FIELDS if fc[f][1]},
        "사람별 결론(전언 켬)": f"{concl['on'][0]}/{concl['on'][1]} ({100*concl['on'][0]/concl['on'][1]:.1f}%)",
        "사람별 결론(전언 끔)": f"{concl['off'][0]}/{concl['off'][1]} ({100*concl['off'][0]/concl['off'][1]:.1f}%)",
        "정답이 감·안 감인 사람만(전언 켬)": f"{concl['decided'][0]}/{concl['decided'][1]} ({100*concl['decided'][0]/concl['decided'][1]:.1f}%)",
    }
    head = ["| 지표 | 값 |", "|---|---|"] + [f"| {k} | {v} |" for k, v in summ.items()] + ["", "## 틀린 것", ""] + \
        [f"- {x}" for x in fails] + [""]
    lines[2:2] = head
    open(os.path.join(HERE, f"results_{model}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return summ, fails


if __name__ == "__main__":
    for m in sys.argv[1:]:
        s, f = evaluate(m)
        print("==", m)
        for k, v in s.items():
            print(f"  {k}: {v}")
        print("  틀린 것:")
        for x in f:
            print("   -", x)
