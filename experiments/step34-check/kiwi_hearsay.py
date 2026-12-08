"""Kiwi(kiwipiepy 0.25.1)가 전언 어미를 어떻게 나누는지 본다 (12/4).
사용: <kiwi가 깔린 python> -I -X utf8 kiwi_hearsay.py
정답(전언인지)은 Claude가 붙인 것이다.
"""
import re
from kiwipiepy import Kiwi

SENTS = [  # (문장, 전언이면 True)
    ("교수님 이번엔 못 오신대요", True),
    ("수빈이 못 간대", True),
    ("민호도 온다더라", True),
    ("지수는 8일 가능하대요", True),
    ("교수님이 오신다고 하셨어요", True),
    ("걔 안 온다던데", True),
    ("조교님이 못 오신다고 함", True),
    ("서연이 간다고 했어", True),
    ("하은이 늦는대ㅋㅋ", True),
    ("교수님 오신다네요", True),
    ("내일 비 온대서 걱정", True),
    ("이거 맞대?", True),
    ("몰라 걔가 하래", True),
    ("엄마가 오지 말래", True),
    ("그 카페 대박이래", True),
    ("나 갈 건데", False),
    ("왜 안 와?", False),
    ("대체 언제 해", False),
    ("나 진짜 간다", False),
    ("아 그래?", False),
    ("그럼 8시에 하는 걸로", False),
    ("내가 대신 할게", False),
    ("나도 갈래", False),
    ("뭐 먹을래?", False),
    ("거기 대학로야", False),
]

# 전언 표지로 볼 형태소: 어말·연결 어미 가운데 '-대/-래/-다더-/-다던-/-다네' 꼴, 또는 인용 '-고' 뒤 '하다'
HEARSAY_E = re.compile(r"^(ᆫ|는|이)?(대|대요|래|래요|대서|래서|대니까|다더라|다던데|다던|라더라|라던데|다네|다네요|더라)$")


def judge(tokens):
    forms = [(t.form, t.tag) for t in tokens]
    for i, (f, tag) in enumerate(forms):
        if tag.startswith("E") and HEARSAY_E.match(f):
            return True, f"{f}/{tag}"
        if tag == "EC" and f in ("다고", "ᆫ다고", "는다고", "라고", "자고", "냐고") and i + 1 < len(forms) \
                and forms[i + 1][0] == "하" and forms[i + 1][1].startswith("V"):
            return True, f"{f}/{tag}+하"
    return False, ""


if __name__ == "__main__":
    kiwi = Kiwi()
    ok = 0
    for s, gold in SENTS:
        toks = kiwi.tokenize(s)
        got, why = judge(toks)
        ok += got == gold
        mark = "맞음" if got == gold else "틀림"
        print(f"{mark}\t정답 {'전언' if gold else '아님'}\t판정 {'전언' if got else '아님'}\t{s}\t{why}\t"
              + " ".join(f"{t.form}/{t.tag}" for t in toks))
    print(f"{ok}/{len(SENTS)}")
