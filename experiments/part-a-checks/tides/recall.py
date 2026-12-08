import os, re, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_chat import load_all
from count_attend import tags, episodes
msgs = load_all(sys.argv[1])
for m in msgs: m.append(tags(m[3]))
eps = episodes(msgs)
def is_cand(e):
    return any(m[4][0] for m in e) and len({m[2] for m in e if m[4][1]}) >= 2
rest = [e for e in eps if len({m[2] for m in e}) >= 3 and not is_cand(e)]
print('3명 이상 묶음 중 후보 아닌 것', len(rest))
LOOSE = re.compile(r'가능|괜찮|ㄱㄴ|ㄱㅊ|시간|언제|몇 ?시|회의|미팅|만나|모이|줌|늦|못 ?(가|와|오|갈|올)|참석|일정|\d시|욜|요일|오늘|내일|낼')
random.seed(1203)
for e in random.sample(rest, 15):
    hit = [m for m in e if LOOSE.search(m[3])]
    print(f'##### Team {e[0][0]} {e[0][1]:%Y-%m-%d %H:%M} 메시지 {len(e)} 화자 {len({m[2] for m in e})} 일정 낱말 줄 {len(hit)}')
    for m in hit[:8]:
        print('   ', f'{m[1]:%H:%M} {m[2]}: {m[3].replace(chr(10)," / ")[:110]}')
