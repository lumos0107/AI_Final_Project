import re, sys
txt = open(sys.argv[1], encoding='utf-8').read()
blocks = [b for b in txt.split('\n##### ') if b.strip()]
done = {int(l.split('\t')[0]) for l in open(sys.argv[2], encoding='utf-8').read().splitlines()[1:] if l.strip()}
lo, hi = int(sys.argv[3]), int(sys.argv[4])
EXTRA = re.compile(r'면|대요|래요|다고|라고|ㄱㄴ|ㄱㅊ|ㅇㅋ|콜')
for i, b in enumerate(blocks, 1):
    if i in done or not (lo <= i <= hi):
        continue
    lines = b.split('\n')
    print('#####', lines[0])
    shown = 0
    for ln in lines[1:]:
        if not ln.strip():
            continue
        if ln[:4] != '....' or EXTRA.search(ln):
            if shown < 22:
                print('  ', ln[:115])
            shown += 1
    if shown > 22:
        print(f'   ... (보인 줄 22, 나머지 {shown-22}줄 생략)')
