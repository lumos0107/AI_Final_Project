# 표본 판정 기록 (12/3)

06 문서 2장 가 5)·다에 쓴 표본 판정입니다. 번호는 아래 명령이 찍는 순번입니다. 채팅 글을 옮기거나 줄여 적은 '내용' 칸은 저장소에 올리지 않아 뺐습니다. 원자료는 TIDES 커밋 558a1a4입니다.

## 1. '참석 말 + 전언 표지' 메시지 38개 (전부)

명령: `python -I -X utf8 peek.py <TIDES_dataset> H`

| 판정 | 순번 |
|---|---|
| 사람의 참석·가능 여부를 전함 | 03, 04, 05, 17, 26 |
| 일부 해당 | 06, 07, 31 |
| 장소의 가능 여부를 전함 | 11, 12, 18 |
| 해당 없음 | 나머지 27개 |

결론: 사람의 참석·가능 여부를 전한 것은 5개, 일부 해당까지 8개.

## 2. '참석 말 + 조건' 메시지 245개 중 40개 (seed 1203)

명령: `python -I -X utf8 peek.py <TIDES_dataset> C`

| 판정 | 순번 |
|---|---|
| 참석·가능에 조건이 붙음 | 24, 25, 31 |
| 일부 해당 | 09, 10 |
| 해당 없음 | 나머지 35개 |

결론: 3개, 일부 해당까지 5개.

## 3. 후보가 아닌 3명 이상 묶음 241개 중 15개 (seed 1203)

명령: `python -I -X utf8 recall.py <TIDES_dataset>`

| 판정 | 묶음 |
|---|---|
| 일정 조율 | 9팀 2025-10-29 16:06 |
| 일정 조율(짧음) | 7팀 2025-11-07 19:48 |
| 해당 없음 | 나머지 13개 |

## 4. 판정표(judge_labels.tsv) 번호

`judge_labels.tsv`(판정만 남기고 메모 칸은 뺌)의 '묶음' 번호는 `count_attend.py`가 쓰는 후보 파일의 `##### 묶음 N` 번호와 같습니다. 같은 커밋의 원자료로 다시 돌리면 같은 번호가 나옵니다.

## 5. 보조 스크립트 사용법

| 스크립트 | 사용법 |
|---|---|
| `count_attend.py` | `python -I -X utf8 count_attend.py <TIDES_dataset> <후보 파일>` |
| `peek.py` | `python -I -X utf8 peek.py <TIDES_dataset> H` 또는 `C` (C는 seed 1203으로 40개) |
| `peek_ep.py` | `python -I -X utf8 peek_ep.py <후보 파일> <seed> <개수>` (처음 20개 표본은 seed 1203, 20개) |
| `dump_rest.py` | `python -I -X utf8 dump_rest.py <후보 파일> <judge_labels.tsv> <시작 번호> <끝 번호>` (판정 안 한 묶음만 보여 줌) |
| `recall.py` | `python -I -X utf8 recall.py <TIDES_dataset>` (seed 1203으로 15개) |
