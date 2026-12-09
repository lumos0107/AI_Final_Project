"""LTDB 웹(compling.upol.cz/ltdb)의 KRG 분석기에 직접 만든 문장을 넣어 본다.
사용: python -I -X utf8 krg_probe.py <결과 폴더> [first]
- first: 첫 문장 하나만 보내고 응답 전체를 보여 줌
요청 사이는 3초 띄운다(학교 서버).
"""
import json, os, sys, time, urllib.parse, urllib.request

URL = 'https://compling.upol.cz/ltdb/parse'
GRM = 'KRG_2011.06.29.db'

SENTS = [
    # A. 작동 확인 (KRG gold 자료 문장과 같은 꼴)
    ('A1', '저 그림이 예쁘다'),
    ('A2', '미아가 학교에 가다'),
    # B. 우리 꼴 문장 (보통 맞춤법, 문법이 아는 이름 미아·순이·철수)
    ('B1', '미아가 모임에 간다'),
    ('B2', '미아가 가면 순이가 간다'),
    ('B3', '선생님이 안 오면 미아가 간다'),
    ('B4', '순이가 미아가 간다고 말했다'),
    ('B5', '미아와 순이가 모두 가면 철수가 간다'),
    ('B6', '미아가 가지 않는다'),
    # B'. 같은 꼴, 우리 예시 이름(사전에 없을 수 있음)
    ('N1', '수빈이 가면 지현이 간다'),
    ('N2', '존이 가면 메리가 간다'),
    # D. 단톡 말투 (직접 만든 예)
    ('D1', '저녁 전이면 괜찮습니다'),
    ('D2', '전 ㄱㅊ아요'),
    ('D3', '낼 저녁 어떠세요'),
    ('D4', '9시 이후면 가능해요'),
    ('D5', '미아가 가면 나도 감'),
    ('D6', 'ㅇㅇ 선생님 안 오시면 ㄱㄱ'),
    ('D7', '미아가 못 온대요'),
    ('D8', '다른 회의가 있어서요'),
    ('D9', '혹시 대면이면'),
    ('D10', '미아가 가면 나도 갈게요'),
]


def parse(text):
    data = urllib.parse.urlencode({
        'input': text, 'grm': GRM, 'results': '3', 'derivation': 'json',
        'mrs': 'json', 'dmrs': 'null', 'analyze': 'off'}, encoding='utf-8').encode('ascii')
    req = urllib.request.Request(URL, data=data, headers={
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'User-Agent': 'krg-probe (class research script)'})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read().decode('utf-8')
    return json.loads(body), time.time() - t0


def main(out_dir, first=False):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for i, (k, s) in enumerate(SENTS[:1] if first else SENTS):
        if i:
            time.sleep(3)
        try:
            d, sec = parse(s)
        except Exception as e:  # 연결 실패도 기록
            d, sec = {'error': repr(e)}, 0
        with open(os.path.join(out_dir, f'{k}.json'), 'w', encoding='utf-8') as f:
            json.dump({'id': k, 'sentence': s, 'response': d}, f, ensure_ascii=False, indent=1)
        if first:
            print(json.dumps(d, ensure_ascii=False)[:3000])
        n = d.get('readings')
        err = d.get('errors') or d.get('error') or ''
        rows.append((k, s, n, f'{sec:.1f}s', str(err)[:120]))
        print(k, s, '| 분석 수', n, '|', f'{sec:.1f}s', '|', str(err)[:120], flush=True)


if __name__ == '__main__':
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == 'first')
