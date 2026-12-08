"""ten_readings.json을 만든 방법(12/3). 조건문 4개를 분석 10개까지 받는다.
LTDB 웹 시연은 분석 개수를 1, 2, 5, 10 중에서만 받는다(100을 보내면 400 BAD REQUEST).
사용: python -I -X utf8 krg_ten.py <출력 json 경로>
"""
import json, sys, time, urllib.parse, urllib.request

URL = 'https://compling.upol.cz/ltdb/parse'
GRM = 'KRG_2011.06.29.db'
SENTS = [('B2', '미아가 가면 순이가 간다'), ('B3', '선생님이 안 오면 미아가 간다'),
         ('B5', '미아와 순이가 모두 가면 철수가 간다'), ('D5', '미아가 가면 나도 감')]


def parse_n(text, n):
    data = urllib.parse.urlencode({'input': text, 'grm': GRM, 'results': str(n), 'derivation': 'null',
                                   'mrs': 'json', 'dmrs': 'null', 'analyze': 'off'}, encoding='utf-8').encode('ascii')
    req = urllib.request.Request(URL, data=data, headers={
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'User-Agent': 'krg-probe (class research script)'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode('utf-8'))


if __name__ == '__main__':
    out = {}
    for i, (k, s) in enumerate(SENTS):
        if i:
            time.sleep(3)
        out[k] = parse_n(s, 10)
        print(k, s, 'readings', out[k].get('readings'))
    json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
