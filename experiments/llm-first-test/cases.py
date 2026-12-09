"""LLM 첫 시험용 대화 12개와 정답 칸 (12/4, Claude가 씀).

정답은 Claude 혼자 정했다. 03 4장 바 1)대로 두 사람이 따로 다시 정답을 써서 맞춰 봐야 한다.
'해석' 표시가 붙은 항목은 사람마다 다르게 볼 수 있는 것이다.

항목 칸 (03 4장 다, 첫 판 범위로 줄임)
  evidence  : 근거 메시지 번호 목록 (나뉜 메시지는 둘 다)
  said_by   : 말한 사람 ID
  kind      : 질문 | 의향 | 전언 | 가능
  subject   : 누구의 참석에 대한 말인가 (질문은 말한 사람)
  negated   : 불참이면 true
  conditions: [{subject, negated}]  (조건 없으면 빈 목록)
  join      : 모두 | 하나라도
  cond_kind : 면 | 때만 | 양방향
  source    : 원래 출처 ID 또는 "미상" (전언이 아니면 말한 사람)
참석과 관계없는 메시지는 항목을 만들지 않는다.
"""


def I(ev, by, kind, subj=None, neg=False, conds=(), join="모두", ck="면", src=None, note=""):
    return {"evidence": ev if isinstance(ev, list) else [ev], "said_by": by, "kind": kind,
            "subject": subj or by, "negated": neg,
            "conditions": [{"subject": s, "negated": n} for s, n in conds],
            "join": join, "cond_kind": ck, "source": src or by, "note": note}


CASES = [
    {"id": "d01", "test": "갈 때만 / 가면 (방향)", "event": "hike1", "event_ko": "토요일 등산",
     "people": {"hajun": "하준", "seoyeon": "서연", "doyun": "도윤", "jiwoo": "지우"}, "external": {},
     "msgs": [("m1", "hajun", "토요일 등산 갈 사람 손"),
              ("m2", "seoyeon", "나 감"),
              ("m3", "doyun", "서연이 갈 때만 갈래"),
              ("m4", "jiwoo", "도윤이 가면 나도 ㄱㄱ")],
     "gold": [I("m1", "hajun", "질문"),
              I("m2", "seoyeon", "의향"),
              I("m3", "doyun", "의향", conds=[("seoyeon", False)], ck="때만"),
              I("m4", "jiwoo", "의향", conds=[("doyun", False)])]},

    {"id": "d02", "test": "둘 중 하나 / 둘 다, 빠질게", "event": "dinner1", "event_ko": "목요일 회식",
     "people": {"minji": "민지", "seojun": "서준", "yerin": "예린", "taeho": "태호"}, "external": {},
     "msgs": [("m1", "minji", "이번 주 목요일 회식 다들 올 수 있어?"),
              ("m2", "seojun", "난 가"),
              ("m3", "yerin", "서준이나 민지 중에 한 명이라도 오면 나도 갈게"),
              ("m4", "taeho", "예린이랑 서준이 둘 다 오면 나도"),
              ("m5", "minji", "나는 이번엔 빠질게ㅠ")],
     "gold": [I("m1", "minji", "질문"),
              I("m2", "seojun", "의향"),
              I("m3", "yerin", "의향", conds=[("seojun", False), ("minji", False)], join="하나라도"),
              I("m4", "taeho", "의향", conds=[("yerin", False), ("seojun", False)]),
              I("m5", "minji", "의향", neg=True)]},

    {"id": "d03", "test": "안 온다 / 안 온대요 (전언, 출처 있음)", "event": "party1", "event_ko": "세미나 뒤풀이",
     "people": {"eunji": "은지", "hyunwoo": "현우", "sohee": "소희", "ta": "조교"}, "external": {"prof": "교수"},
     "msgs": [("m1", "eunji", "세미나 끝나고 뒤풀이 하는 거 맞죠?"),
              ("m2", "hyunwoo", "교수님 오시면 저는 좀 어려울 것 같아요"),
              ("m3", "sohee", "현우 선배가 그러는데 교수님 이번엔 못 오신대요"),
              ("m4", "ta", "저는 안 갑니다")],
     "gold": [I("m1", "eunji", "질문"),
              I("m2", "hyunwoo", "의향", neg=True, conds=[("prof", False)]),
              I("m3", "sohee", "전언", subj="prof", neg=True, src="hyunwoo"),
              I("m4", "ta", "의향", neg=True)]},

    {"id": "d04", "test": "시간 된다 / 간다, 초성체", "event": "study1", "event_ko": "일요일 스터디",
     "people": {"jiho": "지호", "sua": "수아", "minjae": "민재", "harin": "하린"}, "external": {},
     "msgs": [("m1", "jiho", "일요일 스터디 할 사람?"),
              ("m2", "sua", "나 그날 시간은 돼"),
              ("m3", "minjae", "ㅇㅇ 나 감"),
              ("m4", "harin", "ㄴㄴ 난 못 감"),
              ("m5", "jiho", "그럼 나도 ㄱㄱ")],
     "gold": [I("m1", "jiho", "질문"),
              I("m2", "sua", "가능"),
              I("m3", "minjae", "의향"),
              I("m4", "harin", "의향", neg=True),
              I("m5", "jiho", "의향", note="해석: '그럼'을 조건(민재 참석)으로 볼 수도 있음")]},

    {"id": "d05", "test": "나뉜 메시지, 말 바꿈", "event": "movie1", "event_ko": "금요일 영화",
     "people": {"yuna": "유나", "gunwoo": "건우", "daeun": "다은", "siwoo": "시우"}, "external": {},
     "msgs": [("m1", "yuna", "금요일 저녁에 영화 볼 사람"),
              ("m2", "gunwoo", "나 그날 못 갈 듯"),
              ("m3", "daeun", "혹시 유나 가면"),
              ("m4", "daeun", "나도 갈래"),
              ("m5", "gunwoo", "아 알바 바뀌었다 나 갈 수 있어 갈게"),
              ("m6", "siwoo", "건우 가면 나도")],
     "gold": [I("m1", "yuna", "질문"),
              I("m2", "gunwoo", "의향", neg=True),
              I(["m3", "m4"], "daeun", "의향", conds=[("yuna", False)]),
              I("m5", "gunwoo", "의향"),
              I("m6", "siwoo", "의향", conds=[("gunwoo", False)])]},

    {"id": "d06", "test": "이유만 말한 거절, 생략된 주어, 전언 출처 미상", "event": "meet1", "event_ko": "내일 3시 팀플 회의",
     "people": {"junseo": "준서", "chaewon": "채원", "seungmin": "승민", "nayeon": "나연"}, "external": {"prof": "교수"},
     "msgs": [("m1", "junseo", "내일 3시 팀플 회의 대면으로 하려는데 다들 되세요?"),
              ("m2", "chaewon", "아 저 그 시간에 다른 팀플 회의가ㅠ"),
              ("m3", "seungmin", "넵 참석하겠습니다"),
              ("m4", "nayeon", "저도요"),
              ("m5", "seungmin", "교수님도 오신대요")],
     "gold": [I("m1", "junseo", "질문"),
              I("m2", "chaewon", "의향", neg=True, note="해석: 이유만 말한 거절"),
              I("m3", "seungmin", "의향"),
              I("m4", "nayeon", "의향"),
              I("m5", "seungmin", "전언", subj="prof", src="미상")]},

    {"id": "d07", "test": "다들 가면", "event": "karaoke1", "event_ko": "끝나고 노래방",
     "people": {"taeyoon": "태윤", "jian": "지안", "rowoon": "로운", "seoa": "서아"}, "external": {},
     "msgs": [("m1", "taeyoon", "끝나고 노래방 ㄱ?"),
              ("m2", "jian", "다들 가면 나도 감"),
              ("m3", "rowoon", "난 콜"),
              ("m4", "seoa", "로운 가면 나도"),
              ("m5", "taeyoon", "나도 감")],
     "gold": [I("m1", "taeyoon", "질문"),
              I("m2", "jian", "의향", conds=[("taeyoon", False), ("rowoon", False), ("seoa", False)]),
              I("m3", "rowoon", "의향"),
              I("m4", "seoa", "의향", conds=[("rowoon", False)]),
              I("m5", "taeyoon", "의향")]},

    {"id": "d08", "test": "서로 조건과 한 명 불참 (방향을 가르는 경우)", "event": "mt2", "event_ko": "다음 주 화요일 동아리 MT",
     "people": {"gaeun": "가은", "dohyun": "도현", "yeonwoo": "연우", "sea": "세아"}, "external": {},
     "msgs": [("m1", "gaeun", "다음 주 화요일 동아리 MT 신청받아요"),
              ("m2", "dohyun", "연우 가면 나도 갈게"),
              ("m3", "yeonwoo", "도현이 가면 갈게ㅋㅋ"),
              ("m4", "sea", "저는 연우 갈 때만요"),
              ("m5", "yeonwoo", "아 근데 나 그 주에 시험이라 안 될 것 같아")],
     "gold": [I("m1", "gaeun", "질문"),
              I("m2", "dohyun", "의향", conds=[("yeonwoo", False)]),
              I("m3", "yeonwoo", "의향", conds=[("dohyun", False)]),
              I("m4", "sea", "의향", conds=[("yeonwoo", False)], ck="때만"),
              I("m5", "yeonwoo", "의향", neg=True)]},

    {"id": "d09", "test": "전언 뒤 본인이 고침", "event": "party2", "event_ko": "토요일 하윤 생일파티",
     "people": {"woojin": "우진", "hayoon": "하윤", "sieun": "시은", "dongha": "동하"}, "external": {},
     "msgs": [("m1", "woojin", "토요일 하윤이 생일파티 올 사람~"),
              ("m2", "sieun", "동하 못 온대 아까 동하가 말해줌"),
              ("m3", "dongha", "아냐 나 갈 수 있어! 갈게"),
              ("m4", "hayoon", "고마워 나는 당연히 가지"),
              ("m5", "sieun", "동하 오면 나도 감")],
     "gold": [I("m1", "woojin", "질문"),
              I("m2", "sieun", "전언", subj="dongha", neg=True, src="dongha"),
              I("m3", "dongha", "의향"),
              I("m4", "hayoon", "의향"),
              I("m5", "sieun", "의향", conds=[("dongha", False)])]},

    {"id": "d10", "test": "외부 인물 조건, 사람 부정 조건, 전언 출처 미상", "event": "visit1", "event_ko": "교수님 면담",
     "people": {"eunwoo": "은우", "soyoon": "소윤", "jaemin": "재민"}, "external": {"prof": "교수"},
     "msgs": [("m1", "eunwoo", "교수님 면담 같이 갈 사람 있어요?"),
              ("m2", "soyoon", "교수님이 오후에 계시면 갈게요"),
              ("m3", "jaemin", "소윤이 안 가면 제가 갈게요"),
              ("m4", "eunwoo", "교수님 오후엔 학회 가셔서 안 계신대요")],
     "gold": [I("m1", "eunwoo", "질문"),
              I("m2", "soyoon", "의향", conds=[("prof", False)]),
              I("m3", "jaemin", "의향", conds=[("soyoon", True)]),
              I("m4", "eunwoo", "전언", subj="prof", neg=True, src="미상")]},

    {"id": "d11", "test": "사실처럼 보이는 질문, 갈 듯", "event": "soccer1", "event_ko": "축구",
     "people": {"minjun": "민준", "seoyun": "서윤", "yejun": "예준", "hayul": "하율"}, "external": {},
     "msgs": [("m1", "minjun", "예준이도 오는 거지?"),
              ("m2", "yejun", "응 갈 듯"),
              ("m3", "seoyun", "예준 오면 나도 가지 뭐"),
              ("m4", "hayul", "난 무조건 감")],
     "gold": [I("m1", "minjun", "질문"),
              I("m2", "yejun", "의향"),
              I("m3", "seoyun", "의향", conds=[("yejun", False)]),
              I("m4", "hayul", "의향")]},

    {"id": "d12", "test": "관계없는 말 섞임, 5명", "event": "sea1", "event_ko": "이번 주말 바다",
     "people": {"jihoon": "지훈", "naeun": "나은", "sihyun": "시현", "taemin": "태민", "yujin": "유진"}, "external": {},
     "msgs": [("m1", "jihoon", "이번 주말 바다 갈 사람"),
              ("m2", "naeun", "날씨 어떰?"),
              ("m3", "sihyun", "토요일 맑대"),
              ("m4", "taemin", "나은이 가면 감"),
              ("m5", "naeun", "시현이도 가면 나도 ㄱㄱ"),
              ("m6", "sihyun", "난 이번엔 패스"),
              ("m7", "yujin", "ㅋㅋㅋ 다들 부지런하네")],
     "gold": [I("m1", "jihoon", "질문"),
              I("m4", "taemin", "의향", conds=[("naeun", False)]),
              I("m5", "naeun", "의향", conds=[("sihyun", False)]),
              I("m6", "sihyun", "의향", neg=True)]},
]
