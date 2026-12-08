"""TIDES 한국어 팀 채팅에서 일정·참석 대화를 센다.
사용: python -I -X utf8 count_attend.py <TIDES_dataset 경로> <후보 묶음을 쓸 파일>
"""
import os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_chat import load_all, KOREAN_TEAMS_WITH_CHAT

# 1) 일정·만남 낱말: 모임 자체나 시간 정하기
SCHED = re.compile(r'회의|미팅|모임|모이|만나|만날|만남|줌|zoom|Zoom|대면|일정|스케줄|언제|몇 ?시|when2meet|웬투밋|'
                   r'시간 ?(되|괜찮|가능|맞|어때)|가능한 ?(시간|날|요일)|[월화수목금토일](요일|욜)|주말|오전|오후|저녁|\d{1,2}시')
# 2) 참석·가능 여부를 밝히는 말
ATTEND = re.compile(r'참석|불참|참여 ?(가능|못|어렵)|못 ?(가|갈|와|올|오|참|나가|들어가|들어갈|맞추)|늦(을|게|어|었|는|겠)|지각|'
                    r'빠지|빠질|먼저 ?(가|나가|들어가)|갈게|갈 ?수|올 ?수|갈 ?듯|갈 ?것|(불)?가능(합|해|하|요|할|함|이요|입니다|하신|하세|한가|할까|$)|'
                    r'안 ?(돼|될|되)|어려울|어렵습니다|어려워|힘들 ?(것|듯|거)|힘들어요|괜찮(아요|습니다|을|으세|으신)|'
                    r'(될|됩|돼|되) ?(것 ?같|듯|거 ?같|요|니다)|ㄱㄴ|ㅂㄱㄴ|ㄱㄱ|콜')
# 3) 조건 표지(앞에 한글 받침 낱말이 오는 '-면' 꼴, 대면·화면 등 명사 제외)
COND = re.compile(r'(?<!대)(?<!화)(?<!측)(?<!방)(?<!전)(?<!이)(?<!라)(?<!양)[가-힣](으면|다면|라면|거면|면)(?=[\s.,!?~ㅎㅋㅠ)]|$)|경우(에|엔|는)|때만|아니면|면은')
# 4) 전한 말 표지
HEAR = re.compile(r'(대|래)(요|여|용|욤)(?=[\s.,!?~ㅎㅋㅠ)]|$)|댑니다|랍니다|다고 ?(하|했|그러|말|전|들)|라고 ?(하|했|그러|말|전|들)|다던|라던|다더|라더|'
                  r'(?<=[가-힣])대(?=[\s.!?~]|$)|(?<=[가-힣])래(?=[\s.!?~]|$)|(님|씨)이? ?(그러|말씀)')
# '-면' 오탐이 잦은 명사(앞 글자 제외로 못 거른 것)
COND_STOP = re.compile(r'대면|화면|측면|방면|전면|이면|라면|양면|면접|면담|면제|정면|반면|표면|지면|평면|단면|분면|외면|장면')

GAP_MIN = 60


def episodes(msgs):
    """같은 팀에서 앞 메시지와 60분 안쪽이면 같은 묶음."""
    eps = []
    for t in KOREAN_TEAMS_WITH_CHAT:
        cur = []
        for m in (x for x in msgs if x[0] == t):
            if cur and (m[1] - cur[-1][1]).total_seconds() > GAP_MIN * 60:
                eps.append(cur)
                cur = []
            cur.append(m)
        if cur:
            eps.append(cur)
    return eps


def tags(text):
    t = text.replace('\n', ' ')
    s = bool(SCHED.search(t))
    a = bool(ATTEND.search(t))
    c = bool(COND.search(COND_STOP.sub('', t)))
    h = bool(HEAR.search(t))
    return s, a, c, h


def main(root, out_path):
    msgs = load_all(root)
    for m in msgs:
        m.append(tags(m[3]))
    n = len(msgs)
    cnt = Counter()
    for m in msgs:
        s, a, c, h = m[4]
        cnt['일정 낱말'] += s
        cnt['참석·가능 말'] += a
        cnt['일정+참석'] += s and a
        cnt['참석+조건'] += a and c
        cnt['참석+전언'] += a and h
    print(f'메시지 {n}개')
    for k, v in cnt.items():
        print(f'  {k}: {v} ({v / n:.1%})')

    eps = episodes(msgs)
    print(f'묶음(60분 간격) {len(eps)}개, 3명 이상 말한 묶음 {sum(1 for e in eps if len({m[2] for m in e}) >= 3)}개')
    # 참석 조율 후보: 일정 낱말이 있고, 서로 다른 2명 이상이 참석·가능 말을 함
    cand = []
    for e in eps:
        if not any(m[4][0] for m in e):
            continue
        att_spk = {m[2] for m in e if m[4][1]}
        if len(att_spk) < 2:
            continue
        cand.append(e)
    by_team = Counter(e[0][0] for e in cand)
    c3 = [e for e in cand if len({m[2] for m in e}) >= 3]
    cc = [e for e in c3 if any(m[4][1] and m[4][2] for m in e)]
    ch = [e for e in c3 if any(m[4][3] for m in e)]
    cch = [e for e in c3 if any(m[4][1] and m[4][2] for m in e) and any(m[4][3] for m in e)]
    print(f'참석 조율 후보 묶음(일정 낱말 + 2명 이상 참석·가능 말): {len(cand)}개, 팀별 {dict(sorted(by_team.items()))}')
    print(f'  그중 3명 이상 말함: {len(c3)}개')
    print(f'  3명 이상 + 조건 붙은 참석 말: {len(cc)}개')
    print(f'  3명 이상 + 전언 표지: {len(ch)}개')
    print(f'  3명 이상 + 조건 + 전언: {len(cch)}개')
    print(f'  후보 묶음 메시지 수 중앙값: {sorted(len(e) for e in c3)[len(c3) // 2] if c3 else 0}')

    with open(out_path, 'w', encoding='utf-8') as f:
        for i, e in enumerate(c3, 1):
            spk = sorted({m[2] for m in e})
            flag = ('C' if e in cc else '-') + ('H' if e in ch else '-')
            f.write(f'\n##### 묶음 {i} [{flag}] Team {e[0][0]} {e[0][1]:%Y-%m-%d %H:%M} 메시지 {len(e)} 화자 {len(spk)}\n')
            for m in e:
                s, a, c, h = m[4]
                mark = ('S' if s else '.') + ('A' if a else '.') + ('C' if c else '.') + ('H' if h else '.')
                txt = m[3].replace('\n', ' / ')
                f.write(f'{mark} {m[1]:%H:%M} {m[2]}: {txt[:200]}\n')
    print('후보 묶음을 씀:', out_path)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
