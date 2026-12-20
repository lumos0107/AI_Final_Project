# 진행 달력

[03_project_board.md](03_project_board.md) 1장 나.에 적은 대로, 이슈·PR·데일리 스크럼 기록을 날짜별로 모았습니다. 날짜는 한국 시간입니다.

> [!NOTE]
> **읽는 법**
> 1. 1장 그림에서 전체 흐름을 봅니다.
> 2. 2장 달력에서 날짜를 누르면 3장의 그 주 기록으로 갑니다. 굵은 글씨는 중요한 날입니다.
> 3. 3장 표에서 번호를 누르면 그 이슈·PR로, 「원문」을 누르면 그날 쓴 데일리 스크럼으로 갑니다.
> 4. 데일리를 쓰기 전(11/23까지)은 이슈·PR·커밋 기록으로 채웠습니다.

## 1. 한눈에 보기

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %m/%d
    tickInterval 1week
    todayMarker off
    section 준비와 주제
    협업 규칙과 주제 후보     :done, 2026-11-18, 6d
    아이디어 회의와 후보 조사 :done, 2026-11-24, 7d
    주제 확정                  :milestone, 2026-11-30, 0d
    section 설계
    역할 나눔과 파트 A·B 조사 :done, 2026-12-01, 4d
    PRD·Todo 쓰고 합치기       :done, 2026-12-05, 5d
    개발 전 문서 확정          :milestone, 2026-12-09, 0d
    section 개발
    첫 판과 DB 구조           :done, 2026-12-10, 2d
    새 PRD로 1~5단계           :done, 2026-12-12, 2d
    1~5단계 합침               :milestone, 2026-12-13, 0d
    6단계 앱·MCP·Skill         :done, 2026-12-13, 4d
    section 점검과 마감
    7단계 완성 기준 점검       :done, 2026-12-15, 5d
    6·7단계 합침               :milestone, 2026-12-18, 0d
    버그 고침                  :done, 2026-12-19, 2d
    코드 마감                  :crit, milestone, 2026-12-20, 0d
    section 발표
    발표 자료와 발표(12/23)    :crit, 2026-12-21, 3d
```

## 2. 달력

| 월 | 화 | 수 | 목 | 금 | 토 | 일 |
|---|---|---|---|---|---|---|
| [**11/16**][p0]<br>기말 프로젝트 공지 | [11/17][p0] | [**11/18**][p0]<br>저장소 만듦 | [**11/19**][p0]<br>협업 규칙, 주제 문서 | [**11/20**][p0]<br>주제 후보 정리 | [**11/21**][p0]<br>대상별 아이디어 | [**11/22**][p0]<br>첫 PR 합침 |
| [**11/23**][p0]<br>작업 보드 | [**11/24**][p1]<br>데일리 시작 | [**11/25**][p1]<br>1주차 정리 | [**11/26**][p1]<br>앱 기능 분리 후보 | [**11/27**][p1]<br>후보 조사와 채점 | [**11/28**][p1]<br>벤치마크 후보 | [**11/29**][p1]<br>비슷한 사례 정리 |
| [**11/30**][p2]<br>**주제 확정** | [**12/1**][p2]<br>**역할 나눔(파트 A·B)** | [**12/2**][p2]<br>파트 A·B 조사 | [**12/3**][p2]<br>3·4단계 시험 | [**12/4**][p2]<br>A·B 맞추기 | [**12/5**][p3]<br>팀 운영 규칙, 각자 PRD | [**12/6**][p3]<br>PRD 합친 초안 |
| [**12/7**][p3]<br>PR 리뷰와 합치기 | [**12/8**][p3]<br>쓰일 곳 조사 | [**12/9**][p3]<br>**개발 전 문서 확정** | [**12/10**][p4]<br>**개발 시작, DB 구조** | [**12/11**][p4]<br>새 PRD로 다시 하기로 | [**12/12**][p4]<br>새 PRD로 1\~5단계 | [**12/13**][p4]<br>**리뷰, CI, 1\~5단계 합침** |
| [**12/14**][p4]<br>6단계 리뷰, CI에 Lean | [**12/15**][p4]<br>6단계 고침, 7-1 시험 | [**12/16**][p4]<br>팀 기능 마감 | [**12/17**][p5]<br>서버 연결 확인 | [**12/18**][p5]<br>**6·7단계 합침** | [**12/19**][p5]<br>**7단계 끝, 실제 모델 시험** | [**12/20**][p5]<br>**코드 마감** |
| [**12/21**][p6]<br>README와 발표 자료 | [**12/22**][p6]<br>README와 발표 자료 | [**12/23**][p6]<br>**발표** |  |  |  |  |

## 3. 날짜별 기록

### 가. 준비 (11/16\~11/23)

**협업 규칙과 깃·디스코드를 정하고, 주제 후보와 아이디어 3·4·5를 문서로 정리함**

<sub>데일리 전, 이슈·PR·커밋 기록 · PR 8개 열림, 5개 합침 · 이슈 12개 열림, 7개 닫힘 · 커밋 lumos0107 31, lgosoup 5</sub>

| 날짜 | lumos0107 | lgosoup | 이슈·PR |
|---|---|---|---|
| 11/18(수) | 저장소 만듦 |  |  |
| 11/19(목) | 협업 규칙(CONTRIBUTING), PR 양식, 주제 도출 문서 |  | PR 열림 [#3] [#4] [#8]<br>이슈 열림 [#1] [#2] [#5]\~[#7] |
| 11/20(금) | 주제 후보 정리(용어 정리집, 세금 도우미), 사전 시험 이슈 |  | 이슈 열림 [#9] [#10] |
| 11/21(토) | 사회 문제 대상별 아이디어 평가 |  |  |
| 11/22(일) | 협업 규칙, PR 양식, 주제 문서 PR 합침 | 아이디어 3·4 문서화 | PR 열림 [#12] [#14] [#15] [#17]<br>PR 합침 [#3] [#4] [#8] [#14] [#17]<br>PR 닫음 [#12]<br>이슈 열림 [#11] [#13] [#16]<br>이슈 닫힘 [#1] [#2] [#6] [#7] [#11] [#13] [#16] |
| 11/23(월) | 깃·디스코드 설계 정리, 작업 보드 | 아이디어 5(개인 AI 비서) 문서화 | PR 열림 [#19]<br>이슈 열림 [#18] [#20] |

### 나. 1주차 (11/24\~11/29)

**앱 기능 분리 방향으로 후보를 만들고 비슷한 사례를 조사해 채점함**

<sub>데일리 [#22] · PR 1개 열림, 2개 합침 · 이슈 2개 열림, 2개 닫힘 · 커밋 lumos0107 3, lgosoup 6</sub>

| 날짜 | lumos0107 | lgosoup | 이슈·PR |
|---|---|---|---|
| 11/24(화) | [#19] 다시 리뷰, 주제 의견([#5]), [#15] 리뷰 [원⁠문][1124-lumos0107] | 앱 기능 분리 방향 회의, [#19] 리뷰 반영 [원⁠문][1124-lgosoup] | PR 열림 [#21]<br>PR 합침 [#19] [#21]<br>이슈 열림 [#23]<br>이슈 닫힘 [#18] [#20] |
| 11/25(수) | 주제 의견([#5]), [#15] 리뷰, 1주차 정리 [원⁠문][1125-lumos0107] | 독창성 한 문장 다듬기, 결정 문서 기준 고침 [원⁠문][1125-lgosoup] |  |
| 11/26(목) | 앱 기능 분리 후보와 비슷한 사례 조사 [원⁠문][1126-lumos0107] | [#24] 열고 앱 기능 분리 후보 6개 조사·채점 [원⁠문][1126-lgosoup] | 이슈 열림 [#24] |
| 11/27(금) | 아이디어 6 큰 그림 다시 정리([#24]) [원⁠문][1127-lumos0107] | 벤치마크 후보 조사와 채점 [원⁠문][1127-lgosoup] |  |
| 11/28(토) | *학과 전시회로 진행 못 함* [원⁠문][1128-lumos0107] | 회의 의문 3개 정리, 벤치마크 후보 구체화 [원⁠문][1128-lgosoup] |  |
| 11/29(일) | 벤치마크와 비슷한 것 단계별 조사([#24]) [원⁠문][1129-lumos0107] | 비슷한 사례 원문 대조, 질문 답 정리 [원⁠문][1129-lgosoup] |  |

### 다. 2주차 (11/30\~12/4)

**11/30 주제를 정하고 파트 A·B로 나눠 조사, 3·4단계를 미리 시험함**

<sub>데일리 [#25] · PR 3개 열림, 1개 합침 · 이슈 4개 열림, 7개 닫힘 · 커밋 lumos0107 11, lgosoup 6</sub>

| 날짜 | lumos0107 | lgosoup | 이슈·PR |
|---|---|---|---|
| 11/30(월) | 후보 9개 다시 평가, 대면 회의에서 주제 확정 [원⁠문][1130-lumos0107] | 후보 정리·평가, 후보 1 깊이 조사, [#24] 닫음 [원⁠문][1130-lgosoup] | 이슈 닫힘 [#9] [#10] [#23] [#24] |
| 12/1(화) | 파트 A 맡음([#26], PR [#27]), 파트 A 조사 시작 [원⁠문][1201-lumos0107] | 파트 B 맡음, 파트 B 조사 시작 [원⁠문][1201-lgosoup] | PR 열림 [#27]<br>이슈 열림 [#26]<br>이슈 닫힘 [#5] |
| 12/2(수) | 파트 A 조사 결과 대조, 논문 근거 검증 [원⁠문][1202-lumos0107] | 요청 수학화 목표식, Lean 4.36.0 시험 [원⁠문][1202-lgosoup] | PR 합침 [#27]<br>이슈 닫힘 [#26] |
| 12/3(목) | *학회 참가로 참여 못 함* [원⁠문][1203-lumos0107] | 파트 A·B 맞추기 회의, 3·4단계 먼저 해 보기로 [원⁠문][1203-lgosoup] | PR 열림 [#29] [#31]<br>이슈 열림 [#28] [#30] |
| 12/4(금) | 결론의 뜻·넘기는 형식 정하기([#32]), JSON 칸 고치기 [원⁠문][1204-lumos0107] | 요청을 판정·조건 찾기 둘로 정리, 필수 진행항목 점검 [원⁠문][1204-lgosoup] | 이슈 열림 [#32]<br>이슈 닫힘 [#30] |

### 라. 3주차 (12/5\~12/9)

**각자 PRD·Todo를 쓰고 하나로 합쳐 12/9 개발 전 문서를 확정함**

<sub>데일리 [#34] · PR 10개 열림, 10개 합침 · 이슈 16개 열림, 10개 닫힘 · 커밋 lumos0107 29, lgosoup 9</sub>

| 날짜 | lumos0107 | lgosoup | 이슈·PR |
|---|---|---|---|
| 12/5(토) | lumos0107 판 PRD·Todo(PR [#39]) [원⁠문][1205-lumos0107] | 팀 운영 규칙(PR [#35]), lgosoup 판 PRD·Todo(PR [#37]) [원⁠문][1205-lgosoup] | PR 열림 [#35] [#37]<br>이슈 열림 [#33] [#36] |
| 12/6(일) | 두 판을 합친 PRD·Todo 초안(PR [#41]) [원⁠문][1206-lumos0107] | PR [#29] 리뷰, 파트 B 조사 문서 옮김(PR [#31]) [원⁠문][1206-lgosoup] | PR 열림 [#39] [#41]<br>이슈 열림 [#38] [#40] |
| 12/7(월) | PR [#29]·[#31]·[#35]·[#37] 리뷰와 합침, [#41] 리뷰 반영 [원⁠문][1207-lumos0107] | 합친 초안 대조, 계획 문서 고침(PR [#42]), [#39]·[#41] 리뷰 [원⁠문][1207-lgosoup] | PR 열림 [#42]<br>PR 합침 [#29] [#31] [#35] [#37] [#42]<br>이슈 열림 [#43]<br>이슈 닫힘 [#28] [#33] [#36] |
| 12/8(화) | 쓰일 곳 추가 조사(PR [#48]), 파트 A 기록(PR [#49]) [원⁠문][1208-lumos0107] | 합친 PRD 기준 쓰일 곳 다시 조사(PR [#45]) [원⁠문][1208-lgosoup] | PR 열림 [#45]<br>이슈 열림 [#44] |
| 12/9(수) | PR 넷 합침, 개발 전 문서 확정(PR [#51]), 개발 이슈 [#54]\~[#59] [원⁠문][1209-lumos0107] | PR [#51]·[#53] 리뷰, [#15]·[#45] 정리 [원⁠문][1209-lgosoup] | PR 열림 [#48] [#49] [#51] [#53]<br>PR 합침 [#39] [#41] [#48] [#49] [#51]<br>PR 닫음 [#15] [#45]<br>이슈 열림 [#46] [#47] [#50] [#52] [#54]\~[#59]<br>이슈 닫힘 [#32] [#38] [#40] [#44] [#46] [#47] [#50] |

### 마. 4주차 (12/10\~12/16)

**개발을 시작했다가 새 PRD로 다시 짜서 1\~6단계를 만들고 1\~5단계를 합침**

<sub>데일리 [#65] · PR 44개 열림, 23개 합침 · 이슈 5개 열림, 6개 닫힘 · 커밋 lumos0107 93, lgosoup 90</sub>

| 날짜 | lumos0107 | lgosoup | 이슈·PR |
|---|---|---|---|
| 12/10(목) | 개발 시작: 뼈대(PR [#63]), 논리식 형식(PR [#64]) [원⁠문][1210-lumos0107] | 대면 회의: 대화마다 DB 하나, 데이터 구조(PR [#61]) [원⁠문][1210-lgosoup] | PR 열림 [#61]\~[#64] [#67]<br>PR 합침 [#53]<br>이슈 열림 [#60] [#66]<br>이슈 닫힘 [#52] |
| 12/11(금) | 3단계 칸 채우기(PR [#70]\~[#73]), 웹 화면 첫 판 [원⁠문][1211-lumos0107] | 개발을 멈추고 PRD·Todo 새로 쓰기로 합의([#79]), [#80]·[#81] [원⁠문][1211-lgosoup] | PR 열림 [#68]\~[#78]<br>PR 합침 [#62]\~[#64]<br>PR 닫음 [#74]<br>이슈 열림 [#79] |
| 12/12(토) | 새 Todo로 1\~3단계(PR [#86]\~[#88]) [원⁠문][1212-lumos0107] | 새 PRD·Todo([#82]\~[#84]), 4·5단계(PR [#89]·[#90]) [원⁠문][1212-lgosoup] | PR 열림 [#82]\~[#92]<br>PR 합침 [#61] [#82]\~[#84] [#91] [#92]<br>이슈 열림 [#80] [#81]<br>이슈 닫힘 [#60] |
| 12/13(일) | 1\~3단계 다시 점검, CI(PR [#94]), 자정 무렵 1\~5단계 합침 [원⁠문][1213-lumos0107] | 1\~3단계 리뷰, 6단계 방식 정함, 6단계 PR [원⁠문][1213-lgosoup] | PR 열림 [#93]\~[#98]<br>PR 합침 [#86] [#87] [#93] [#94] |
| 12/14(월) | 6단계 PR 리뷰, CI에 Lean(PR [#100]), 고침 PR [#101]\~[#104] [원⁠문][1214-lumos0107] | MVP와 확장 방안(PR [#105]), Lean MCP 옵션(PR [#107]) [원⁠문][1214-lgosoup] | PR 열림 [#99]\~[#106]<br>PR 합침 [#85] [#88]\~[#90] |
| 12/15(화) | 옛 이슈·PR 정리, 7-1 시험, 6단계 다시 리뷰·승인 [원⁠문][1215-lumos0107] | 6단계 리뷰 반영, 7-3\~7-7 시험(PR [#108]) [원⁠문][1215-lgosoup] | PR 열림 [#107] [#108]<br>PR 합침 [#100]\~[#104]<br>PR 닫음 [#68]\~[#73] [#75]\~[#78]<br>이슈 닫힘 [#54]\~[#57] |
| 12/16(수) | 7-1 시험 빈틈 채움(PR [#109]), 교수 공지 점검 [원⁠문][1216-lumos0107] | Lean 실패 때 답 맞춤, 서버 만들기 시도 [원⁠문][1216-lgosoup] | PR 열림 [#109] |

### 바. 마감 주 (12/17\~12/20)

**6·7단계와 Lean 검증 서버, 플러그인을 합치고 완성 기준 점검을 끝냄, 실제 모델로 찾은 버그를 고침**

<sub>데일리 [#65] · [#137]을 합친 때 기준 PR 32개 열림, 42개 합침 · 이슈 2개 열림, 9개 닫힘 · 커밋 lumos0107 25, lgosoup 37</sub>

| 날짜 | lumos0107 | lgosoup | 이슈·PR |
|---|---|---|---|
| 12/17(목) | *진행 없음* [원⁠문][1217-lumos0107] | PR [#109] 확인, 터널로 서버 붙는 것 확인 [원⁠문][1217-lgosoup] |  |
| 12/18(금) | 7단계 시험 PR 4개, main CI 고침([#113]) [원⁠문][1218-lumos0107] | Lean 검증 서버 올림(PR [#118]), 확장 두 가지(PR [#120]), 밤에 PR 14개 합침 [원⁠문][1218-lgosoup] | PR 열림 [#110]\~[#114]<br>PR 합침 [#67] [#95]\~[#99] [#105]\~[#113]<br>이슈 닫힘 [#58] [#66] [#79] |
| 12/19(토) | 7단계 끝, 실제 모델로 찾은 버그 고침(PR [#122]), 시간 변화 사전 시험(PR [#121]) [원⁠문][1219-lumos0107] | 실제 Claude Code에 등록해 써 봄, 플러그인(PR [#123]), Skill에 조각 묶기 규칙 더함 [원⁠문][1219-lgosoup] | PR 열림 [#115]\~[#118] [#120]\~[#123]<br>PR 합침 [#114]\~[#117] [#121]<br>이슈 열림 [#119]<br>이슈 닫힘 [#59] |
| 12/20(일) | PR [#118]·[#123] 다시 시험하고 승인, PR [#118]·[#122]·[#123] 합침, Lean 서버 검사 틈 고침(PR [#126]), 진행 달력(PR [#127]), README를 보고서로 다시 쓰고 검증 기록을 모음(PR [#129]·[#132]·[#134]) [원⁠문][1220-lumos0107] | 새 Claude Code 세션으로 53가지를 물어보고 나온 문제 고침(PR [#124]·[#128]), README를 보고서로 다시 씀(PR [#125]), 성능 측정(PR [#131]), 설치 데모와 앱 고침(PR [#135]), 판 0.1.1(PR [#138]), [시연 영상](../report/video/demo.mp4)과 gif(PR [#143]) [원⁠문][1220-lgosoup] | PR 열림 [#124]\~[#141] [#143]<br>PR 합침 [#118] [#120] [#122]\~[#132] [#134]\~[#141] [#143]<br>PR 닫음 [#133]<br>이슈 열림 [#142]<br>이슈 닫힘 [#43] [#65] [#80] [#81] [#119] [#142]<br>22:00 버그 고침 PR 합치기, 23:00 v1.0 태그, 23:59 코드 마감 |

### 사. 발표 (12/21\~12/23)

**README와 발표 자료를 고치고 12/23에 발표함**

<sub>계획</sub>

| 날짜 | 할 일 |
|---|---|
| 12/21(월) | README와 발표 자료만 고침 |
| 12/22(화) | README와 발표 자료만 고침 |
| 12/23(수) | 발표 |

## 4. 주차별 숫자

| 기간 | 날짜 | PR 열림 | PR 합침 | 이슈 열림 | 이슈 닫힘 | 커밋 lumos0107 | 커밋 lgosoup |
|---|---|--:|--:|--:|--:|--:|--:|
| 준비 | 11/16\~11/23 | 8 | 5 | 12 | 7 | 31 | 5 |
| 1주차 | 11/24\~11/29 | 1 | 2 | 2 | 2 | 3 | 6 |
| 2주차 | 11/30\~12/4 | 3 | 1 | 4 | 7 | 11 | 6 |
| 3주차 | 12/5\~12/9 | 10 | 10 | 16 | 10 | 29 | 9 |
| 4주차 | 12/10\~12/16 | 44 | 23 | 5 | 6 | 93 | 90 |
| 마감 주 | 12/17\~12/20 | 32 | 42 | 2 | 9 | 25 | 37 |
| **합계** | | **98** | **83** | **41** | **41** | **192** | **153** |

## 5. 만든 방법

1. 데일리 스크럼 이슈 [#22], [#25], [#34], [#65]의 댓글에서 날짜마다 「오늘 할 일」을 한 줄로 줄였습니다. 데일리 날짜는 댓글 첫 줄에 적힌 날짜입니다.
2. 이슈·PR이 열리고 합쳐지고 닫힌 날, main 커밋 수는 GitHub 기록의 시각을 한국 시간으로 바꿔 셌습니다. 커밋은 PR 합침 커밋을 뺀 수입니다. 데일리 이슈 넷은 이슈 수에서 뺐습니다.
3. 12/20 밤, [#143]과 [#137]을 차례로 합친 때를 기준으로 한 기록입니다. 그 뒤에 합친 것은 숫자에 들어 있지 않습니다.

<!-- 아래는 링크 주소 모음입니다. GitHub 화면에는 보이지 않습니다. -->

[#1]: https://github.com/lumos0107/AI_Final_Project/issues/1
[#2]: https://github.com/lumos0107/AI_Final_Project/issues/2
[#3]: https://github.com/lumos0107/AI_Final_Project/pull/3
[#4]: https://github.com/lumos0107/AI_Final_Project/pull/4
[#5]: https://github.com/lumos0107/AI_Final_Project/issues/5
[#6]: https://github.com/lumos0107/AI_Final_Project/issues/6
[#7]: https://github.com/lumos0107/AI_Final_Project/issues/7
[#8]: https://github.com/lumos0107/AI_Final_Project/pull/8
[#9]: https://github.com/lumos0107/AI_Final_Project/issues/9
[#10]: https://github.com/lumos0107/AI_Final_Project/issues/10
[#11]: https://github.com/lumos0107/AI_Final_Project/issues/11
[#12]: https://github.com/lumos0107/AI_Final_Project/pull/12
[#13]: https://github.com/lumos0107/AI_Final_Project/issues/13
[#14]: https://github.com/lumos0107/AI_Final_Project/pull/14
[#15]: https://github.com/lumos0107/AI_Final_Project/pull/15
[#16]: https://github.com/lumos0107/AI_Final_Project/issues/16
[#17]: https://github.com/lumos0107/AI_Final_Project/pull/17
[#18]: https://github.com/lumos0107/AI_Final_Project/issues/18
[#19]: https://github.com/lumos0107/AI_Final_Project/pull/19
[#20]: https://github.com/lumos0107/AI_Final_Project/issues/20
[#21]: https://github.com/lumos0107/AI_Final_Project/pull/21
[#22]: https://github.com/lumos0107/AI_Final_Project/issues/22
[#23]: https://github.com/lumos0107/AI_Final_Project/issues/23
[#24]: https://github.com/lumos0107/AI_Final_Project/issues/24
[#25]: https://github.com/lumos0107/AI_Final_Project/issues/25
[#26]: https://github.com/lumos0107/AI_Final_Project/issues/26
[#27]: https://github.com/lumos0107/AI_Final_Project/pull/27
[#28]: https://github.com/lumos0107/AI_Final_Project/issues/28
[#29]: https://github.com/lumos0107/AI_Final_Project/pull/29
[#30]: https://github.com/lumos0107/AI_Final_Project/issues/30
[#31]: https://github.com/lumos0107/AI_Final_Project/pull/31
[#32]: https://github.com/lumos0107/AI_Final_Project/issues/32
[#33]: https://github.com/lumos0107/AI_Final_Project/issues/33
[#34]: https://github.com/lumos0107/AI_Final_Project/issues/34
[#35]: https://github.com/lumos0107/AI_Final_Project/pull/35
[#36]: https://github.com/lumos0107/AI_Final_Project/issues/36
[#37]: https://github.com/lumos0107/AI_Final_Project/pull/37
[#38]: https://github.com/lumos0107/AI_Final_Project/issues/38
[#39]: https://github.com/lumos0107/AI_Final_Project/pull/39
[#40]: https://github.com/lumos0107/AI_Final_Project/issues/40
[#41]: https://github.com/lumos0107/AI_Final_Project/pull/41
[#42]: https://github.com/lumos0107/AI_Final_Project/pull/42
[#43]: https://github.com/lumos0107/AI_Final_Project/issues/43
[#44]: https://github.com/lumos0107/AI_Final_Project/issues/44
[#45]: https://github.com/lumos0107/AI_Final_Project/pull/45
[#46]: https://github.com/lumos0107/AI_Final_Project/issues/46
[#47]: https://github.com/lumos0107/AI_Final_Project/issues/47
[#48]: https://github.com/lumos0107/AI_Final_Project/pull/48
[#49]: https://github.com/lumos0107/AI_Final_Project/pull/49
[#50]: https://github.com/lumos0107/AI_Final_Project/issues/50
[#51]: https://github.com/lumos0107/AI_Final_Project/pull/51
[#52]: https://github.com/lumos0107/AI_Final_Project/issues/52
[#53]: https://github.com/lumos0107/AI_Final_Project/pull/53
[#54]: https://github.com/lumos0107/AI_Final_Project/issues/54
[#57]: https://github.com/lumos0107/AI_Final_Project/issues/57
[#58]: https://github.com/lumos0107/AI_Final_Project/issues/58
[#59]: https://github.com/lumos0107/AI_Final_Project/issues/59
[#60]: https://github.com/lumos0107/AI_Final_Project/issues/60
[#61]: https://github.com/lumos0107/AI_Final_Project/pull/61
[#62]: https://github.com/lumos0107/AI_Final_Project/pull/62
[#63]: https://github.com/lumos0107/AI_Final_Project/pull/63
[#64]: https://github.com/lumos0107/AI_Final_Project/pull/64
[#65]: https://github.com/lumos0107/AI_Final_Project/issues/65
[#66]: https://github.com/lumos0107/AI_Final_Project/issues/66
[#67]: https://github.com/lumos0107/AI_Final_Project/pull/67
[#68]: https://github.com/lumos0107/AI_Final_Project/pull/68
[#70]: https://github.com/lumos0107/AI_Final_Project/pull/70
[#73]: https://github.com/lumos0107/AI_Final_Project/pull/73
[#74]: https://github.com/lumos0107/AI_Final_Project/pull/74
[#75]: https://github.com/lumos0107/AI_Final_Project/pull/75
[#78]: https://github.com/lumos0107/AI_Final_Project/pull/78
[#79]: https://github.com/lumos0107/AI_Final_Project/issues/79
[#80]: https://github.com/lumos0107/AI_Final_Project/issues/80
[#81]: https://github.com/lumos0107/AI_Final_Project/issues/81
[#82]: https://github.com/lumos0107/AI_Final_Project/pull/82
[#84]: https://github.com/lumos0107/AI_Final_Project/pull/84
[#85]: https://github.com/lumos0107/AI_Final_Project/pull/85
[#86]: https://github.com/lumos0107/AI_Final_Project/pull/86
[#87]: https://github.com/lumos0107/AI_Final_Project/pull/87
[#88]: https://github.com/lumos0107/AI_Final_Project/pull/88
[#89]: https://github.com/lumos0107/AI_Final_Project/pull/89
[#90]: https://github.com/lumos0107/AI_Final_Project/pull/90
[#91]: https://github.com/lumos0107/AI_Final_Project/pull/91
[#92]: https://github.com/lumos0107/AI_Final_Project/pull/92
[#93]: https://github.com/lumos0107/AI_Final_Project/pull/93
[#94]: https://github.com/lumos0107/AI_Final_Project/pull/94
[#95]: https://github.com/lumos0107/AI_Final_Project/pull/95
[#98]: https://github.com/lumos0107/AI_Final_Project/pull/98
[#99]: https://github.com/lumos0107/AI_Final_Project/pull/99
[#100]: https://github.com/lumos0107/AI_Final_Project/pull/100
[#101]: https://github.com/lumos0107/AI_Final_Project/pull/101
[#104]: https://github.com/lumos0107/AI_Final_Project/pull/104
[#105]: https://github.com/lumos0107/AI_Final_Project/pull/105
[#106]: https://github.com/lumos0107/AI_Final_Project/pull/106
[#107]: https://github.com/lumos0107/AI_Final_Project/pull/107
[#108]: https://github.com/lumos0107/AI_Final_Project/pull/108
[#109]: https://github.com/lumos0107/AI_Final_Project/pull/109
[#110]: https://github.com/lumos0107/AI_Final_Project/pull/110
[#113]: https://github.com/lumos0107/AI_Final_Project/pull/113
[#114]: https://github.com/lumos0107/AI_Final_Project/pull/114
[#115]: https://github.com/lumos0107/AI_Final_Project/pull/115
[#117]: https://github.com/lumos0107/AI_Final_Project/pull/117
[#118]: https://github.com/lumos0107/AI_Final_Project/pull/118
[#119]: https://github.com/lumos0107/AI_Final_Project/issues/119
[#120]: https://github.com/lumos0107/AI_Final_Project/pull/120
[#121]: https://github.com/lumos0107/AI_Final_Project/pull/121
[#122]: https://github.com/lumos0107/AI_Final_Project/pull/122
[#123]: https://github.com/lumos0107/AI_Final_Project/pull/123
[#124]: https://github.com/lumos0107/AI_Final_Project/pull/124
[#125]: https://github.com/lumos0107/AI_Final_Project/pull/125
[#126]: https://github.com/lumos0107/AI_Final_Project/pull/126
[#127]: https://github.com/lumos0107/AI_Final_Project/pull/127
[#128]: https://github.com/lumos0107/AI_Final_Project/pull/128
[#129]: https://github.com/lumos0107/AI_Final_Project/pull/129
[#131]: https://github.com/lumos0107/AI_Final_Project/pull/131
[#132]: https://github.com/lumos0107/AI_Final_Project/pull/132
[#133]: https://github.com/lumos0107/AI_Final_Project/pull/133
[#134]: https://github.com/lumos0107/AI_Final_Project/pull/134
[#135]: https://github.com/lumos0107/AI_Final_Project/pull/135
[#137]: https://github.com/lumos0107/AI_Final_Project/pull/137
[#138]: https://github.com/lumos0107/AI_Final_Project/pull/138
[#141]: https://github.com/lumos0107/AI_Final_Project/pull/141
[#142]: https://github.com/lumos0107/AI_Final_Project/issues/142
[#143]: https://github.com/lumos0107/AI_Final_Project/pull/143
[p0]: #가-준비-11161123
[p1]: #나-1주차-11241129
[p2]: #다-2주차-1130124
[p3]: #라-3주차-125129
[p4]: #마-4주차-12101216
[p5]: #바-마감-주-12171220
[p6]: #사-발표-12211223
[1124-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7124755271
[1124-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7124779359
[1125-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7182462364
[1125-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7166443797
[1126-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7195406464
[1126-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7203080576
[1127-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7220375755
[1127-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7215819295
[1128-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7243812230
[1128-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7253745012
[1129-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7255985763
[1129-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7254430472
[1130-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7281407118
[1130-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7283908980
[1201-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7313751604
[1201-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7336997120
[1202-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7360991913
[1202-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7349660622
[1203-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7385114078
[1203-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7388669794
[1204-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7414373148
[1204-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7388673357
[1205-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7439543019
[1205-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7440943219
[1206-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7457538966
[1206-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7459375388
[1207-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7480907903
[1207-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7480938676
[1208-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7517629297
[1208-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7522389771
[1209-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7554624260
[1209-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7546831906
[1210-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7588977129
[1210-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7589180109
[1211-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7631917616
[1211-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7619962732
[1212-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7646174268
[1212-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7658316478
[1213-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7673929127
[1213-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7705642298
[1214-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7705369212
[1214-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7705643221
[1215-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7739966473
[1215-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7774065128
[1216-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7773850307
[1216-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7774065752
[1217-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7807012066
[1217-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7824309823
[1218-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7848309651
[1218-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7846562676
[1219-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7870125797
[1219-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7868619868
[1220-lgosoup]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7887636490
[1220-lumos0107]: https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7883042405
