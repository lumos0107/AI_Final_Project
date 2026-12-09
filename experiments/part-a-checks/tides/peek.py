import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_chat import load_all
from count_attend import tags
msgs = load_all(sys.argv[1])
for m in msgs: m.append(tags(m[3]))
which = sys.argv[2]
if which == 'H':
    sel = [m for m in msgs if m[4][1] and m[4][3]]
else:
    pool = [m for m in msgs if m[4][1] and m[4][2]]
    random.seed(1203); sel = sorted(random.sample(pool, 40), key=lambda m: (m[0], m[1]))
for i, m in enumerate(sel, 1):
    print(f'{i:02d} T{m[0]} {m[2]}: {m[3].replace(chr(10), " / ")[:150]}')
