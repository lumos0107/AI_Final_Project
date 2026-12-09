"""TIDES 한국어 채팅 전체에 kiwi_hearsay.judge를 돌려 전언 표지가 잡힌 메시지를 센다 (12/4).
사용: <kiwi가 깔린 python> -I -X utf8 kiwi_tides.py <TIDES_dataset> <표본 출력 파일(채팅 원문이 들어가므로 저장소 밖에)>
표본: 잡힌 것 40개, '대/래/다고/다더/다던/다네'가 글에 있지만 안 잡힌 것 40개 (seed 1204).
"""
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "part-a-checks", "tides")]
from parse_chat import load_all  # noqa: E402
from kiwipiepy import Kiwi  # noqa: E402
from kiwi_hearsay import judge  # noqa: E402

SURFACE = re.compile(r"대요|대\b|대[?.!ㅋㅎ ]|래요|래\b|래[?.!ㅋㅎ ]|다고|다더|다던|다네|대서|래서")


def main(root, out):
    msgs = load_all(root)
    kiwi = Kiwi()
    hit, miss = [], []
    for m in msgs:
        team, ts, who, text = m[0], m[1], m[2], m[3]
        if not text.strip():
            continue
        got, why = judge(kiwi.tokenize(text))
        if got:
            hit.append((team, ts, why, text))
        elif SURFACE.search(text):
            miss.append((team, ts, "", text))
    rnd = random.Random(1204)
    hs = rnd.sample(hit, min(40, len(hit)))
    ms = rnd.sample(miss, min(40, len(miss)))
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"메시지 {len(msgs)}개, 전언 표지 잡힘 {len(hit)}개, 표면 글자는 있으나 안 잡힘 {len(miss)}개\n\n")
        f.write("## 잡힌 것 표본 40\n")
        for i, (t, ts, why, x) in enumerate(hs, 1):
            f.write(f"H{i:02d}\t{t}팀\t{why}\t{x[:120]}\n")
        f.write("\n## 안 잡힌 것 표본 40\n")
        for i, (t, ts, why, x) in enumerate(ms, 1):
            f.write(f"M{i:02d}\t{t}팀\t{x[:120]}\n")
    print(f"메시지 {len(msgs)}개, 잡힘 {len(hit)}개, 표면 글자만 {len(miss)}개 -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
