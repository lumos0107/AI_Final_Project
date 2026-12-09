"""완성안(↔)의 확실한 결론이 A안(→)의 '감'과 B안(←)의 '안 감'으로 나뉘는지 본다 (12/4).
사용: python -I -X utf8 split_check.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logic34 import CASES, run_case

for name, c in CASES.items():
    for hs in ([True, False] if any(u["kind"] == "전언" for u in c["utts"]) else [True]):
        r = {m: run_case(name, c, m, hs) for m in "ABC"}
        tag = name + ("" if hs else " (전언 끔)")
        if r["C"]["entail"] is None:
            print(f"- {tag}: 완성안 전제 충돌, A안 감={[r['A']['ko'][p] for p,v in r['A']['entail'].items() if v=='감']}, B안 안 감={[r['B']['ko'][p] for p,v in r['B']['entail'].items() if v=='안 감']}")
            continue
        ppl = set(r["C"]["people"])
        cT = {p for p, v in r["C"]["entail"].items() if v == "감" and p in ppl}
        cF = {p for p, v in r["C"]["entail"].items() if v == "안 감" and p in ppl}
        aT = {p for p, v in r["A"]["entail"].items() if v == "감" and p in ppl}
        bF = {p for p, v in r["B"]["entail"].items() if v == "안 감" and p in ppl}
        ko = r["C"]["ko"]
        same = cT == aT and cF == bF
        print(f"- {tag}: {'같음' if same else '다름'} | 완성안 감 {sorted(ko[p] for p in cT)} / A안 감 {sorted(ko[p] for p in aT)} | 완성안 안 감 {sorted(ko[p] for p in cF)} / B안 안 감 {sorted(ko[p] for p in bF)}")
