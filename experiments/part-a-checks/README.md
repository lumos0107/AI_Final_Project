# 파트 A 남은 확인 (12/3)

[06 남은 확인 4가지](../../docs/research/part_a/06_remaining_checks.md)의 2장(TIDES 채팅)과 3장(KRG 문법 파서) 근거 코드와 판정입니다.

## 1. 파일

| 파일 | 내용 |
|---|---|
| `tides/parse_chat.py` | TIDES 한국어 6팀 채팅을 (팀, 시각, 말한 사람, 글)로 읽기 |
| `tides/count_attend.py` | 60분 간격 묶음 나누기, 키워드 세기, 후보 묶음 뽑기 |
| `tides/peek.py`, `peek_ep.py`, `dump_rest.py`, `recall.py` | 표본 읽기, 후보에서 빠진 묶음 확인 |
| `tides/judge_labels.tsv` | 후보 102개 판정(묶음 번호, 팀, 조율, 조건, 전언) |
| `tides/sample_judgments.md` | 표본 판정 번호와 개수, 보조 스크립트 사용법 |
| `krg/krg_probe.py` | LTDB 웹 KRG 분석에 문장 20개 보내기(분석 3개까지) |
| `krg/krg_ten.py` | 조건문 4개를 분석 10개까지 받기 |
| `krg/A1.json` ~ `krg/N2.json` | 문장별 응답 20개(분석, 의미 표상, 유도 나무) |
| `krg/ten_readings.json` | 조건문 4개의 분석 10개 |
| `krg/sanity_check/` | curl 한글 인코딩 실패 응답, '비가 오았다' 응답 |

## 2. 실행

1) TIDES
   - [TIDES_dataset](https://github.com/cstl-kaist/TIDES_dataset)을 받아 커밋 `558a1a4`로 맞춥니다.
   - `python -I -X utf8 tides/count_attend.py <TIDES_dataset> <후보 파일>`
   - 표본 읽기 명령은 `tides/sample_judgments.md` 5장에 있습니다.
2) KRG(인터넷 필요, 요청 사이 3초)
   - `python -I -X utf8 krg/krg_probe.py <결과 폴더> [first]`
   - `python -I -X utf8 krg/krg_ten.py <출력 json 경로>`

## 3. 올리지 않은 것

1) TIDES 원자료와 후보 묶음 원문(`count_attend.py`가 쓰는 후보 파일): 채팅 원문이고, TIDES README가 간접 식별 정보가 남아 있을 수 있다고 경고합니다. 위 명령으로 다시 만들 수 있습니다.
2) 판정표의 메모 칸과 표본 판정의 내용 칸: 채팅 내용을 옮기거나 줄여 적은 것이라 뺐습니다.
3) LTDB 웹 쪽을 저장한 파일 2개와 KRG 시험 문장 설명 파일: 남의 자료입니다.
4) 김군오 2022와 한국어 통제 언어 논문 네 편에서 뽑은 글: 저작권 때문에 뺐습니다.
