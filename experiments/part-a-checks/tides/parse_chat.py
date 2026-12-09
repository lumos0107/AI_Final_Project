"""TIDES 한국어 팀 채팅(1,2,6,7,9,10)을 (팀, 시각, 화자, 글) 목록으로 읽는다.
사용: python -I -X utf8 parse_chat.py <TIDES_dataset 경로>  -> 같은 폴더에 쓰지 않고 표준 출력에 요약만
다른 스크립트에서 import 해서 load_all(root)로 쓴다.
"""
import csv, os, re, sys
from datetime import datetime

KOREAN_TEAMS_WITH_CHAT = [1, 2, 6, 7, 9, 10]

def _h(ampm, h):
    h = int(h)
    if ampm in ('오후', 'PM') and h != 12:
        h += 12
    if ampm in ('오전', 'AM') and h == 12:
        h = 0
    return h

# 팀마다 한 줄 메시지 머리 형식
P1_DATE = re.compile(r'^-+ (\d{4})년 (\d{1,2})월 (\d{1,2})일 .*-+$')
P1_MSG = re.compile(r'^\[([^\]]+)\] \[(오전|오후) (\d{1,2}):(\d{2})\] ?(.*)$')
P2_MSG = re.compile(r'^(\d{4})년 (\d{1,2})월 (\d{1,2})일 (오전|오후) (\d{1,2}):(\d{2}), (.+?) : ?(.*)$')
P6_MSG = re.compile(r'^([A-Z][a-z]+) (\d{1,2}), (\d{4}) at (\d{1,2}):(\d{2})[  ](AM|PM), (.+?) : ?(.*)$')
P7_MSG = re.compile(r'^(\d{4})\. (\d{1,2})\. (\d{1,2})\. (\d{1,2}):(\d{2}), (.+?) : ?(.*)$')
P9_MSG = re.compile(r'^(\d{2})-(\d{2})-(\d{4}) (\d{1,2}):(\d{2}), (.+?) : ?(.*)$')
MONTHS = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July',
                                      'August', 'September', 'October', 'November', 'December'], 1)}
# 메시지가 아닌 줄(날짜 구분, 초대 알림 등)
SYS_LINE = re.compile(r'^(\d{4}년 \d{1,2}월 \d{1,2}일( [가-힣]요일)?( 오[전후] \d{1,2}:\d{2})?$|'
                      r'[A-Z][a-z]+ \d{1,2}, \d{4}( at \d{1,2}:\d{2}[  ][AP]M)?$|'
                      r'\d{4}\. \d{1,2}\. \d{1,2}\. \d{1,2}:\d{2}: |'
                      r'\d{4}년 \d{1,2}월 \d{1,2}일 오[전후] \d{1,2}:\d{2}, [^:]*님[이을]|'
                      r'\d{2}-\d{2}-\d{4} \d{1,2}:\d{2}: )')


def parse_txt(team, path):
    msgs = []
    cur_date = None
    with open(path, encoding='utf-8-sig') as f:
        lines = f.read().split('\n')
    for ln in lines[2:]:  # 앞 두 줄은 방 이름, 저장 날짜
        s = ln.rstrip('\r')
        m = None
        if team == 1:
            d = P1_DATE.match(s)
            if d:
                cur_date = (int(d.group(1)), int(d.group(2)), int(d.group(3)))
                continue
            m = P1_MSG.match(s)
            if m and cur_date:
                t = datetime(*cur_date, _h(m.group(2), m.group(3)), int(m.group(4)))
                msgs.append([team, t, m.group(1), m.group(5)])
                continue
        elif team == 2:
            m = P2_MSG.match(s)
            if m:
                t = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), _h(m.group(4), m.group(5)), int(m.group(6)))
                msgs.append([team, t, m.group(7), m.group(8)])
                continue
        elif team == 6:
            m = P6_MSG.match(s)
            if m and m.group(1) in MONTHS:
                t = datetime(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)), _h(m.group(6), m.group(4)), int(m.group(5)))
                msgs.append([team, t, m.group(7), m.group(8)])
                continue
        elif team == 7:
            m = P7_MSG.match(s)
            if m:
                t = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)))
                msgs.append([team, t, m.group(6), m.group(7)])
                continue
        elif team == 9:
            m = P9_MSG.match(s)
            if m:  # 일-월-년 (저장 날짜 12-02-2026 = 2026년 2월 12일로 봄)
                t = datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)), int(m.group(4)), int(m.group(5)))
                msgs.append([team, t, m.group(6), m.group(7)])
                continue
        if not s.strip() or SYS_LINE.match(s):
            continue
        if msgs:  # 여러 줄 메시지의 다음 줄
            msgs[-1][3] += '\n' + s
    return msgs


def parse_csv(team, path):
    msgs = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) < 3:
                continue
            t = datetime.strptime(row[0], '%Y-%m-%d %H:%M:%S')
            msgs.append([team, t, row[1], row[2]])
    return msgs


def load_all(root):
    out = []
    for t in KOREAN_TEAMS_WITH_CHAT:
        d = os.path.join(root, f'Team_{t}', 'chat')
        txt = os.path.join(d, f'Team{t}_chat_anonymized.txt')
        csvp = os.path.join(d, f'Team{t}_chat_anonymized.csv')
        out += parse_txt(t, txt) if os.path.exists(txt) else parse_csv(t, csvp)
    return out


if __name__ == '__main__':
    msgs = load_all(sys.argv[1])
    from collections import Counter
    c = Counter(m[0] for m in msgs)
    for t in KOREAN_TEAMS_WITH_CHAT:
        ms = [m for m in msgs if m[0] == t]
        spk = Counter(m[2] for m in ms)
        print(f'Team {t}: 메시지 {c[t]}개, 기간 {ms[0][1]:%Y-%m-%d} ~ {ms[-1][1]:%Y-%m-%d}, 화자 {dict(spk.most_common(8))}')
    print('합계', len(msgs))
