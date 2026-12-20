"""시점마다 DB의 활성 식(원자 이름은 뜻으로 손정답 이름에 맞춤)과 손정답의 판정을 작은 JSON으로 묶는다."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from src.dialogue.__main__ import new_output, load_session, FakeReader, append_message

def mapping(db, gold, seq):
    by = {(a["subject"], a["predicate"], a["event"]): k for k, a in gold.items() if a["first_seq"] <= seq}
    rows = db.execute("""SELECT a.id,coalesce(p.name,x.name),a.predicate,e.name FROM atoms a
        LEFT JOIN participants p ON p.id=a.subject_id LEFT JOIN external_facts x ON x.id=a.subject_id
        LEFT JOIN events e ON e.id=a.event_id""").fetchall()
    return {r[0]: by[(r[1], r[2], r[3])] for r in rows}

def rename(t, m):
    return dict(t, id=m[t["id"]]) if t["op"] == "atom" else dict(t, args=[rename(a, m) for a in t["args"]])

cases = []
tmp = Path(tempfile.mkdtemp())
for d in ("mt", "pottery_fee", "table_instruction"):
    key, messages = load_session(Path(f"examples/demo/{d}.json"))
    reader = FakeReader(json.loads(Path(f"src/dialogue/fixtures/{d}_reads_v1.json").read_text(encoding="utf-8-sig")))
    gold = json.loads(Path(f"examples/demo/{d}_expected.json").read_text(encoding="utf-8"))
    cps = {c["last_seq"]: c for c in gold["checkpoints"]}
    with new_output(tmp / f"{d}.sqlite", key) as db:
        for seq, msg in enumerate(messages, 1):
            append_message(db, **msg, reader=reader)
            if seq not in cps:
                continue
            m = mapping(db, gold["atoms"], seq)
            allrows = {r[0]: r for r in db.execute("SELECT id,status,hearsay,formula,parent_id FROM sentences ORDER BY rowid")}
            corrected = {r[0] for r in db.execute("SELECT earlier_sentence_id FROM corrections")}
            replaced = {r[0] for r in db.execute("SELECT replaced_id FROM sentences WHERE replaced_id IS NOT NULL")}
            sources = {}
            own = dict(db.execute("SELECT id,replaced_id FROM sentences WHERE replaced_id IS NOT NULL"))
            for mid, src in db.execute("SELECT merged_id,source_sentence_id FROM merge_sources"):
                if own.get(mid) != src:  # 알려진 문서 충돌 8: 자기가 대체한 출처에는 기대지 않는 것으로 봄(손정답·코드 쪽 해석)
                    sources.setdefault(mid, []).append(src)
            def leaned(sid):  # 04 11장 가: 부모와 묶음 출처, 이어서 따라감(채움은 넣지 않음)
                out, todo = [], [x for x in [allrows[sid][4]] + sources.get(sid, []) if x]
                while todo:
                    x = todo.pop()
                    if x not in out:
                        out.append(x)
                        todo += [y for y in [allrows[x][4]] + sources.get(x, []) if y]
                return out
            def dropped(sid, mode):  # 04 11장 나 1)~4)
                if sid in corrected or sid in replaced or allrows[sid][1] == "replaced":
                    return True
                deps = leaned(sid)
                if any(dropped(x, mode) for x in deps):
                    return True
                return mode == "off" and any(allrows[x][2] for x in [sid] + deps)
            rows = [r for r in allrows.values() if r[1] == "proposition"]
            for mode in ("on", "off"):
                exp = cps[seq][mode]
                active = [rename(json.loads(r[3]), m) for r in rows if not dropped(r[0], mode)]
                cases.append({
                    "demo": d, "seq": seq, "hearsay": mode, "atoms": sorted(set(m.values())),
                    "db_active": active,
                    "expected_status": exp["status"],
                    "expected_values": {a: j["value"] for a, j in exp.get("judgments", {}).items()},
                    "witness": {a: [gold["assignments"].get(j.get("when_true")), gold["assignments"].get(j.get("when_false"))]
                                for a, j in exp.get("judgments", {}).items() if j["value"] is None},
                })
        reader.finish()
Path(sys.argv[1]).write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")
print(len(cases), "cases")
