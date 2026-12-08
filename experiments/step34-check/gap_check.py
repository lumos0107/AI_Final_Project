"""TIDES 채팅에서 같은 사람이 이어 보낸 메시지 사이 간격(분)을 센다 (12/4). 카카오톡 내보내기는 분 단위만 있다.
사용: python -I -X utf8 gap_check.py <TIDES_dataset>
"""
import os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "part-a-checks", "tides"))
from parse_chat import load_all

msgs = load_all(sys.argv[1])
gaps, pairs = Counter(), 0
for a, b in zip(msgs, msgs[1:]):
    if a[0] == b[0] and a[2] == b[2]:
        pairs += 1
        g = int((b[1] - a[1]).total_seconds() // 60)
        gaps["0분" if g == 0 else "1분" if g == 1 else "2~4분" if g < 5 else "5분 이상"] += 1
total = len(msgs) - 1
print(f"이웃한 메시지 쌍 {total}개 중 같은 사람이 이어 보낸 쌍 {pairs}개({pairs/total:.1%})")
for k in ["0분", "1분", "2~4분", "5분 이상"]:
    print(f"  {k}: {gaps[k]}개({gaps[k]/pairs:.1%})")
