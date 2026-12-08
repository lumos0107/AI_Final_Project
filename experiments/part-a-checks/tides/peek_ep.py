import re, sys, random
txt = open(sys.argv[1], encoding='utf-8').read()
blocks = [b for b in txt.split('\n##### ') if b.strip()]
random.seed(int(sys.argv[2])); idx = sorted(random.sample(range(len(blocks)), int(sys.argv[3])))
for i in idx:
    lines = blocks[i].split('\n')
    print('#####', lines[0])
    for ln in lines[1:]:
        if ln[:2] != '..' and ln.strip():
            print('  ', ln[:130])
