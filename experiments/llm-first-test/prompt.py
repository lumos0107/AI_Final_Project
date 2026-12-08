"""LLM에 줄 지시문과 JSON 스키마 (12/4). 03 4장 다를 첫 판 범위로 줄인 것."""
import json

SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["items"],
    "properties": {"items": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["evidence", "said_by", "kind", "subject", "negated", "conditions", "join", "cond_kind", "source"],
        "properties": {
            "evidence": {"type": "array", "items": {"type": "string"}},
            "said_by": {"type": "string"},
            "kind": {"type": "string", "enum": ["질문", "의향", "전언", "가능"]},
            "subject": {"type": "string"},
            "negated": {"type": "boolean"},
            "conditions": {"type": "array", "items": {
                "type": "object", "additionalProperties": False, "required": ["subject", "negated"],
                "properties": {"subject": {"type": "string"}, "negated": {"type": "boolean"}}}},
            "join": {"type": "string", "enum": ["모두", "하나라도"]},
            "cond_kind": {"type": "string", "enum": ["면", "때만", "양방향"]},
            "source": {"type": "string"}}}}}}

RULES = """너는 한국어 단톡방 대화에서 행사 참석에 관한 말을 정해진 JSON 칸에 옮긴다.

규칙
1. 원문에 있는 것만 옮긴다. 누가 결국 가는지 같은 결론은 쓰지 않는다.
2. 참석과 관계없는 메시지는 항목을 만들지 않는다.
3. kind
   - 질문: 참석을 묻거나 사람을 모음. 질문에서 사실을 만들지 않는다.
   - 의향: 말한 사람 자신이 가겠다거나 안 가겠다는 뜻. 이유만 말하며 거절하는 것도 불참 의향이다.
   - 전언: 다른 사람의 참석·불참을 전해 들은 대로 전함(-대요, -래, -다더라, 누가 그러는데).
   - 가능: "시간은 돼"처럼 가능성만 밝히고 가겠다고는 하지 않음.
4. subject: 누구의 참석에 대한 말인지 ID. "나도", "저도"처럼 빠진 주어를 채운다. 질문은 말한 사람 ID.
5. negated: 불참이면 true.
6. conditions: 참석 조건이 된 사람들. 그 사람이 오면 조건이면 negated=false, 안 오면 조건이면 negated=true. 조건을 따로 사실로 만들지 않는다. 조건이 없으면 빈 목록.
7. join: 조건이 여럿이면 "모두"(둘 다, 다들) 또는 "하나라도"(~나 ~ 중 한 명이라도). 조건이 하나 이하면 "모두".
8. cond_kind: "~면"은 "면", "~때만", "~여야"는 "때만", 두 방향을 모두 말했으면 "양방향". 조건이 없으면 "면".
9. said_by: 메시지를 보낸 사람 ID. source: 전언이면 원래 출처 ID, 원문에 없으면 "미상". 전언이 아니면 said_by와 같게.
10. evidence: 근거 메시지 번호. 같은 사람이 한 문장을 메시지 여러 개로 나눠 보냈으면 번호를 모두 적고 항목은 하나만 만든다.
11. 같은 사람이 말을 바꾸면 앞 말과 뒤 말을 각각 항목으로 남긴다.
12. ID는 ID 목록에 있는 것만 쓴다. "다들"은 말한 사람을 뺀 참여자 모두로 푼다."""

EXAMPLES = [
    ({"people": {"minsu": "민수", "jihyun": "지현", "subin": "수빈", "junho": "준호", "ta": "조교"},
      "external": {"prof": "교수"}, "event_ko": "금요일 MT",
      "msgs": [("m1", "minsu", "이번 주 금요일 MT 갈 사람?"),
               ("m2", "jihyun", "수빈이 가면 나도 감"),
               ("m3", "subin", "ㅇㅇ 교수님 안 오시면 ㄱㄱ"),
               ("m4", "junho", "지현이랑 수빈이 둘 다 가면 나도"),
               ("m5", "ta", "교수님 이번엔 못 오신대요")]},
     {"items": [
         {"evidence": ["m1"], "said_by": "minsu", "kind": "질문", "subject": "minsu", "negated": False, "conditions": [], "join": "모두", "cond_kind": "면", "source": "minsu"},
         {"evidence": ["m2"], "said_by": "jihyun", "kind": "의향", "subject": "jihyun", "negated": False, "conditions": [{"subject": "subin", "negated": False}], "join": "모두", "cond_kind": "면", "source": "jihyun"},
         {"evidence": ["m3"], "said_by": "subin", "kind": "의향", "subject": "subin", "negated": False, "conditions": [{"subject": "prof", "negated": True}], "join": "모두", "cond_kind": "면", "source": "subin"},
         {"evidence": ["m4"], "said_by": "junho", "kind": "의향", "subject": "junho", "negated": False, "conditions": [{"subject": "jihyun", "negated": False}, {"subject": "subin", "negated": False}], "join": "모두", "cond_kind": "면", "source": "junho"},
         {"evidence": ["m5"], "said_by": "ta", "kind": "전언", "subject": "prof", "negated": True, "conditions": [], "join": "모두", "cond_kind": "면", "source": "미상"}]}),
    ({"people": {"arin": "아린", "boram": "보람", "chanhee": "찬희", "dahyun": "다현"},
      "external": {}, "event_ko": "오늘 저녁 식사",
      "msgs": [("m1", "arin", "저녁 먹을 사람?"),
               ("m2", "boram", "나 시간은 됨"),
               ("m3", "chanhee", "아린이 갈 때만 갈게"),
               ("m4", "boram", "찬희가 그러는데 다현이는 못 온대"),
               ("m5", "dahyun", "배고프다")]},
     {"items": [
         {"evidence": ["m1"], "said_by": "arin", "kind": "질문", "subject": "arin", "negated": False, "conditions": [], "join": "모두", "cond_kind": "면", "source": "arin"},
         {"evidence": ["m2"], "said_by": "boram", "kind": "가능", "subject": "boram", "negated": False, "conditions": [], "join": "모두", "cond_kind": "면", "source": "boram"},
         {"evidence": ["m3"], "said_by": "chanhee", "kind": "의향", "subject": "chanhee", "negated": False, "conditions": [{"subject": "arin", "negated": False}], "join": "모두", "cond_kind": "때만", "source": "chanhee"},
         {"evidence": ["m4"], "said_by": "boram", "kind": "전언", "subject": "dahyun", "negated": True, "conditions": [], "join": "모두", "cond_kind": "면", "source": "chanhee"}]}),
]


def ids_block(c):
    ppl = ", ".join(f"{k}={v}" for k, v in c["people"].items())
    ext = ", ".join(f"{k}={v}" for k, v in c["external"].items()) or "없음"
    return f"참여자: {ppl}\n외부 인물: {ext}\n행사: {c['event_ko']}"


def dialog_block(c):
    return "\n".join(f"{mid} [{by}] {c['people'].get(by, by)}: {txt}" for mid, by, txt in c["msgs"])


def build(c):
    parts = [RULES, ""]
    for i, (ex, out) in enumerate(EXAMPLES, 1):
        parts += [f"예시 {i}", ids_block(ex), "대화", dialog_block(ex), "답",
                  json.dumps(out, ensure_ascii=False), ""]
    parts += ["이제 아래 대화를 옮겨라. 답은 JSON 하나만 쓴다.", ids_block(c), "대화", dialog_block(c)]
    return "\n".join(parts)


if __name__ == "__main__":
    import sys
    from cases import CASES
    json.dump(SCHEMA, open("schema.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(build(CASES[0]))
