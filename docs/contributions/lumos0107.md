# lumos0107 기여

lumos0107이 이 프로젝트에서 한 일을 PR, 이슈, 문서, 코드, 기록 댓글, 리뷰로 나눠 모은 문서입니다. 수는 12/20 기준입니다.

## 1. 한눈에 보기

| PR (합침) | 이슈 | 이슈·PR 댓글 | 리뷰한 PR | 리뷰 줄 댓글 |
|---|---|---|---|---|
| 51 (41) | 25 | 118 | 37 | 28 |

| 주 | PR | 이슈 | 댓글 |
|---|---|---|---|
| 1주차: 주제 확정과 설계 | 4 | 10 | 4 |
| 2주차: 핵심 기능 | 0 | 1 | 17 |
| 3주차: 확장과 테스트 | 7 | 13 | 12 |
| 4주차: 측정과 다듬기 | 24 | 1 | 64 |
| 마감 주: 버그만 고침 | 16 | 0 | 21 |

## 2. 맡은 일과 한 일

### 가. 맡은 일

1) 조사: 파트 A(대화 → 단순 문장 → 명제식)
2) 개발: 1단계 대화, 2단계 단순 문장, 3단계 수학 명제식
3) 같이 한 단계: 공통 작업 규칙과 CI, 7단계 완성 기준 점검(7-1, 7-2, 7-8, 7-9, 7-10)

### 나. 한 일

대화를 받아 명제식으로 바꾸고 저장하는 앞부분과, 결과를 믿을 수 있는지 확인하는 시험과 CI를 맡았습니다.

1) 조사: 같은 질문을 AI 셋에 맡겨 답을 대조하고, 인용된 논문 16편이 실제로 있는지와 근거 18곳을 원문으로 확인해 7곳을 고쳤습니다([#29](https://github.com/lumos0107/AI_Final_Project/pull/29)). 대화 예로 3·4단계와 LLM 첫 시험을 해 보고([#49](https://github.com/lumos0107/AI_Final_Project/pull/49)), 쓰일 곳을 조사했습니다([#48](https://github.com/lumos0107/AI_Final_Project/pull/48)).
2) 1단계 대화: 대화마다 SQLite DB 하나를 두고, LLM 응답을 저장해 그 기록만으로 DB를 다시 만드는 재생 방식을 만들었습니다. 실제 LLM을 거의 부르지 못하는 상황에서도 같은 결과를 되풀이해 확인할 수 있게 한 부분입니다. 데모 대화 세 편과 정답도 만들었습니다([#86](https://github.com/lumos0107/AI_Final_Project/pull/86)).
3) 2단계 단순 문장: 정정, 철회, 나눠 보낸 말 묶기, 보류가 풀리면 다시 처리하기를 만들었습니다([#87](https://github.com/lumos0107/AI_Final_Project/pull/87)). "안 간다"로 고친 말이 띄어쓰기에 따라 빠지던 것도 고쳤습니다([#104](https://github.com/lumos0107/AI_Final_Project/pull/104)).
4) 3단계 수학 명제식: 명제식 나무, 원자, 인원·금액 조건을 만들고, 메시지 하나를 처리할 때마다 18가지를 검사해 걸리면 통째로 되돌리게 했습니다([#64](https://github.com/lumos0107/AI_Final_Project/pull/64), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#101](https://github.com/lumos0107/AI_Final_Project/pull/101)).
5) 시험과 CI: Ubuntu와 Windows에서 시험 전체, Lean 검증, 데모 재생 비교를 PR마다 돌립니다([#94](https://github.com/lumos0107/AI_Final_Project/pull/94), [#100](https://github.com/lumos0107/AI_Final_Project/pull/100)). 2\~6명이 나누는 대화를 무작위로 만들어 판정을 전수 계산과 맞대는 시험, 원문과 LLM 기록만 남기고 DB를 다시 만드는 시험, 잘못된 입력의 거절 사유 시험을 더했습니다([#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117)).
6) 앱과 MCP의 결과가 같은지([#114](https://github.com/lumos0107/AI_Final_Project/pull/114)), README만 보고 실행되는지([#115](https://github.com/lumos0107/AI_Final_Project/pull/115)) 확인했습니다.
7) 실제 모델 확인: 실제 Claude Code를 MCP 서버에 붙여 조건이 빠진 판정을 찾아 고쳤습니다([#122](https://github.com/lumos0107/AI_Final_Project/pull/122)).
8) 리뷰: lgosoup의 PR 37개를 리뷰했습니다. 예를 들어 Lean 검증 서버가 정해진 꼴이 아닌 명령을 통과시키는 것을 재현해 변경을 요청하고([#118](https://github.com/lumos0107/AI_Final_Project/pull/118)), 고친 뒤 남은 틈은 직접 막았습니다([#126](https://github.com/lumos0107/AI_Final_Project/pull/126)).
9) 확장 시험: 시간이 지나 참이 바뀌는 명제를 시점마다 판정해 보는 시험을 했습니다([#121](https://github.com/lumos0107/AI_Final_Project/pull/121)).
10) 협업: 이슈·브랜치·커밋·리뷰 규칙과 PR 양식([#4](https://github.com/lumos0107/AI_Final_Project/pull/4), [#8](https://github.com/lumos0107/AI_Final_Project/pull/8)), 여러 코드 AI가 함께 읽는 작업 규칙과 단계 점검 Skill([#93](https://github.com/lumos0107/AI_Final_Project/pull/93)), 진행 달력([#127](https://github.com/lumos0107/AI_Final_Project/pull/127))을 만들었습니다.
11) 기록 정리: README를 보고서로 다시 쓰고 디스코드에만 있던 기록, 회의 사진, 후보 평가 원문을 문서로 모았습니다([#129](https://github.com/lumos0107/AI_Final_Project/pull/129), [#130](https://github.com/lumos0107/AI_Final_Project/pull/130)). PR마다 한 검증을 모으고([#132](https://github.com/lumos0107/AI_Final_Project/pull/132)), SAT로 다시 계산한 코드와 실제 모델 응답 원본을 넣었습니다([#134](https://github.com/lumos0107/AI_Final_Project/pull/134)).

## 3. PR

### 1주차: 주제 확정과 설계

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) | 11/19 | docs: 주제 도출 과정 문서화 | 합침 |
| [#4](https://github.com/lumos0107/AI_Final_Project/pull/4) | 11/19 | docs: 협업 규칙 문서 추가 | 합침 |
| [#8](https://github.com/lumos0107/AI_Final_Project/pull/8) | 11/19 | chore: PR 양식과 .gitignore 추가 | 합침 |
| [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) | 11/24 | docs: 협업 도구 설계 정리와 작업 보드 | 합침 |

### 3주차: 확장과 테스트

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) | 12/3 | docs: 파트 A 조사 결과 ([#28](https://github.com/lumos0107/AI_Final_Project/issues/28)) | 합침 |
| [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) | 12/6 | docs: lumos0107 PRD, Todo, 활용 ([#38](https://github.com/lumos0107/AI_Final_Project/issues/38)) | 합침 |
| [#41](https://github.com/lumos0107/AI_Final_Project/pull/41) | 12/6 | docs: 두 판 합친 PRD, Todo 초안 ([#40](https://github.com/lumos0107/AI_Final_Project/issues/40)) | 합침 |
| [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) | 12/9 | docs: 활용처 조사: MCP, 서비스, 앱 ([#46](https://github.com/lumos0107/AI_Final_Project/issues/46)) | 합침 |
| [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) | 12/9 | docs: 파트 A 12/3\~4 조사·시험 기록 06\~08 ([#47](https://github.com/lumos0107/AI_Final_Project/issues/47)) | 합침 |
| [#51](https://github.com/lumos0107/AI_Final_Project/pull/51) | 12/9 | docs: 개발 전 문서 확정: README, PRD·Todo 확정판, MCP 목표 ([#50](https://github.com/lumos0107/AI_Final_Project/issues/50)) | 합침 |
| [#53](https://github.com/lumos0107/AI_Final_Project/pull/53) | 12/9 | docs: 범위를 약속·주장 전반과 수량 조건으로 넓히고 Todo 날짜 빼기 ([#52](https://github.com/lumos0107/AI_Final_Project/issues/52)) | 합침 |

### 4주차: 측정과 다듬기

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#62](https://github.com/lumos0107/AI_Final_Project/pull/62) | 12/10 | docs: 칸 지시문 전후 비교와 이웃 대화 분리를 Todo에 더하기 ([#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 합침 |
| [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) | 12/10 | chore: 프로젝트 뼈대와 파이썬 3.14 설정 ([#54](https://github.com/lumos0107/AI_Final_Project/issues/54)) | 합침 |
| [#64](https://github.com/lumos0107/AI_Final_Project/pull/64) | 12/10 | feat: 논리식 나무와 계산 입력 형식 초안 ([#54](https://github.com/lumos0107/AI_Final_Project/issues/54)) | 합침 |
| [#68](https://github.com/lumos0107/AI_Final_Project/pull/68) | 12/11 | feat: 칸 형식과 MT 손 칸 ([#54](https://github.com/lumos0107/AI_Final_Project/issues/54)) | 닫음 |
| [#69](https://github.com/lumos0107/AI_Final_Project/pull/69) | 12/11 | feat: 칸에서 단순 문장과 명제식 만들기 ([#54](https://github.com/lumos0107/AI_Final_Project/issues/54)) | 닫음 |
| [#70](https://github.com/lumos0107/AI_Final_Project/pull/70) | 12/11 | feat: 대화 텍스트 읽기와 LLM 칸 채우기 ([#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 닫음 |
| [#71](https://github.com/lumos0107/AI_Final_Project/pull/71) | 12/11 | feat: 모델 출력 검사, 한 번 다시 시키기, 보류와 저장본 ([#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 닫음 |
| [#72](https://github.com/lumos0107/AI_Final_Project/pull/72) | 12/11 | feat: 회귀 대화 손정답과 칸 비교 도구 ([#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 닫음 |
| [#73](https://github.com/lumos0107/AI_Final_Project/pull/73) | 12/11 | feat: 회귀 대화 qwen 저장본, 칸 비교표, OpenAI 어댑터 ([#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 닫음 |
| [#75](https://github.com/lumos0107/AI_Final_Project/pull/75) | 12/11 | feat: 손 칸에서 판정까지 한 명령으로 ([#54](https://github.com/lumos0107/AI_Final_Project/issues/54)) | 닫음 |
| [#76](https://github.com/lumos0107/AI_Final_Project/pull/76) | 12/11 | feat: 저장한 모델 출력의 판정 대조와 3단계 마무리 ([#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 닫음 |
| [#77](https://github.com/lumos0107/AI_Final_Project/pull/77) | 12/11 | feat: 직접 방식 식 추출과 두 방식 비교, 3-1 API 확인 ([#57](https://github.com/lumos0107/AI_Final_Project/issues/57), [#56](https://github.com/lumos0107/AI_Final_Project/issues/56)) | 닫음 |
| [#78](https://github.com/lumos0107/AI_Final_Project/pull/78) | 12/11 | feat: 대화를 입력하고 해석을 읽는 웹 화면 ([#58](https://github.com/lumos0107/AI_Final_Project/issues/58)) | 닫음 |
| [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) | 12/12 | feat: 1단계 대화 DB와 메시지 읽기, 기록 재생, 데모 세 편 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#87](https://github.com/lumos0107/AI_Final_Project/pull/87) | 12/12 | feat: 2단계 단순 문장과 정정, 묶기, 다시 처리 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) | 12/12 | feat: 3단계 명제식과 원자, 처리 끝 18가지 검사 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#93](https://github.com/lumos0107/AI_Final_Project/pull/93) | 12/13 | chore: 공통 작업 규칙 AGENTS.md와 단계 점검 Skill 더하기 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#94](https://github.com/lumos0107/AI_Final_Project/pull/94) | 12/13 | chore: PR과 main에서 시험과 데모 재생을 돌리는 CI 더하기 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#100](https://github.com/lumos0107/AI_Final_Project/pull/100) | 12/14 | fix: Ubuntu와 Windows CI에서 Lean 검증 시험 실행 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#101](https://github.com/lumos0107/AI_Final_Project/pull/101) | 12/14 | fix: 마감 검사에서 문장의 생성 순번과 출처를 대조 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#102](https://github.com/lumos0107/AI_Final_Project/pull/102) | 12/14 | docs: 커밋 본문 네 줄과 사람 단독 작업의 예 추가 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#103](https://github.com/lumos0107/AI_Final_Project/pull/103) | 12/14 | chore: 단계 점검에서 데모를 찾고 Linux 홈 경로를 검사 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#104](https://github.com/lumos0107/AI_Final_Project/pull/104) | 12/14 | fix: 같은 약속을 안 간다고 고친 말도 정정에 반영 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#109](https://github.com/lumos0107/AI_Final_Project/pull/109) | 12/16 | test: 대화를 한 번에 넣은 DB와 나눠 넣은 DB 전체 비교 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |

### 마감 주: 버그만 고침

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) | 12/18 | test: 원문과 LLM 기록, 사용자 고침만 남긴 DB에서 대화 DB 다시 만들기 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) | 12/18 | test: 잘못된 대화 입력의 거절 사유와 DB에 남는 내용 확인 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) | 12/18 | test: 새 대화의 기록 재생과 전수 계산으로 판정 결과 확인 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#113](https://github.com/lumos0107/AI_Final_Project/pull/113) | 12/18 | test: 바뀐 묶음 안내 문구에 맞춰 거절 사유 시험 고치기 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) | 12/18 | test: MCP 도구와 앱의 데모 판정과 전제 충돌 결과 비교 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#115](https://github.com/lumos0107/AI_Final_Project/pull/115) | 12/19 | docs: 대화 DB 무시와 README 실행 안내 보완 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#116](https://github.com/lumos0107/AI_Final_Project/pull/116) | 12/19 | docs: 7단계 완성 기준 점검 끝 표시와 PRD 10장 문구 고치기 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) | 12/19 | test: 앱과 MCP가 쓰는 함수로 넣은 DB도 한 번에 넣은 DB와 비교 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) | 12/19 | spike: 시간에 따라 바뀌는 명제를 시점마다 판정해 보기 ([#55](https://github.com/lumos0107/AI_Final_Project/issues/55)) | 합침 |
| [#122](https://github.com/lumos0107/AI_Final_Project/pull/122) | 12/19 | fix: 묶기에서 현재 메시지의 조건이나 결과 조각이 빠지면 한 번 다시 읽기 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) | 12/20 | fix: Lean 검증 서버가 선언 줄과 정리 이름 줄의 명령 낱말을 거절하기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#127](https://github.com/lumos0107/AI_Final_Project/pull/127) | 12/20 | docs: 진행 달력을 더하고 폴더 표를 실제 폴더와 맞추기 ([#43](https://github.com/lumos0107/AI_Final_Project/issues/43)) | 합침 |
| [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) | 12/20 | docs: README를 보고서로 다시 쓰고 기록과 회의 사진을 문서로 모으기 (#80, #81) | 합침 |
| [#130](https://github.com/lumos0107/AI_Final_Project/pull/130) | 12/20 | docs: 마지막 PR이 합쳐진 상태에 맞춰 README와 Todo 1-7 고치기 ([#43](https://github.com/lumos0107/AI_Final_Project/issues/43)) | 합침 |
| [#132](https://github.com/lumos0107/AI_Final_Project/pull/132) | 12/20 | docs: PR마다 확인한 검증과 고칠 때마다의 앞뒤 결과를 README에 모으기 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |
| [#134](https://github.com/lumos0107/AI_Final_Project/pull/134) | 12/20 | test: SAT로 다시 계산한 코드와 실제 모델 응답 원본을 실험 폴더에 넣기 ([#59](https://github.com/lumos0107/AI_Final_Project/issues/59)) | 합침 |

## 4. 이슈

| 이슈 | 날짜 | 제목 | 라벨 |
|---|---|---|---|
| [#1](https://github.com/lumos0107/AI_Final_Project/issues/1) | 11/19 | 주제 도출 과정 문서화 | docs |
| [#2](https://github.com/lumos0107/AI_Final_Project/issues/2) | 11/19 | 협업 규칙 정리 (CONTRIBUTING.md) | docs |
| [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) | 11/19 | 주제 결정 | docs, ai-mistake |
| [#6](https://github.com/lumos0107/AI_Final_Project/issues/6) | 11/19 | AI가 커밋 이메일 설정이 맞다고 잘못 안내함 | ai-mistake |
| [#7](https://github.com/lumos0107/AI_Final_Project/issues/7) | 11/19 | PR 양식과 .gitignore 추가 |  |
| [#9](https://github.com/lumos0107/AI_Final_Project/issues/9) | 11/20 | 사전 시험: 막연한 말에서 AI가 알맞은 모션 용어 후보를 고르는가 | test |
| [#10](https://github.com/lumos0107/AI_Final_Project/issues/10) | 11/20 | 사전 시험: 외국인 세금 질문에 AI 답이 국세청 안내와 맞는가 | test |
| [#20](https://github.com/lumos0107/AI_Final_Project/issues/20) | 11/23 | 협업 도구 설계 정리와 작업 보드 만들기 | docs |
| [#22](https://github.com/lumos0107/AI_Final_Project/issues/22) | 11/24 | 1주차 데일리 스크럼 | docs |
| [#23](https://github.com/lumos0107/AI_Final_Project/issues/23) | 11/24 | 아이디어 6: 앱 없는 운영체제와 기능 블록 개발 환경 | question |
| [#25](https://github.com/lumos0107/AI_Final_Project/issues/25) | 11/30 | 2주차 데일리 스크럼 | docs |
| [#28](https://github.com/lumos0107/AI_Final_Project/issues/28) | 12/3 | 파트 A 조사 결과 정리 (대화 → 단순 문장 → 명제식) | docs, ai-mistake |
| [#38](https://github.com/lumos0107/AI_Final_Project/issues/38) | 12/6 | lumos0107 PRD, Todo, 활용 작성 | docs, ai-mistake |
| [#40](https://github.com/lumos0107/AI_Final_Project/issues/40) | 12/6 | 두 판 합친 PRD, Todo 초안 | docs, ai-mistake |
| [#46](https://github.com/lumos0107/AI_Final_Project/issues/46) | 12/9 | 활용처 조사: MCP, 서비스, 앱 | docs, ai-mistake |
| [#47](https://github.com/lumos0107/AI_Final_Project/issues/47) | 12/9 | 파트 A 12/3\~4 조사·시험 기록 올리기(06\~08) | docs, ai-mistake |
| [#50](https://github.com/lumos0107/AI_Final_Project/issues/50) | 12/9 | 개발 전 문서 확정: README, PRD·Todo 확정판, MCP 목표 | docs |
| [#52](https://github.com/lumos0107/AI_Final_Project/issues/52) | 12/9 | 범위 넓히기: 약속·주장 전반, 수량 조건, 명제식 꼴 전부, Todo 날짜 빼기 | docs |
| [#54](https://github.com/lumos0107/AI_Final_Project/issues/54) | 12/9 | 개발 1단계: 공개 MT 예 하나로 끝까지 | feat |
| [#55](https://github.com/lumos0107/AI_Final_Project/issues/55) | 12/9 | 개발 2단계: 명제 계산과 Lean 완성 | feat |
| [#56](https://github.com/lumos0107/AI_Final_Project/issues/56) | 12/9 | 개발 3단계: LLM으로 칸 채우기 | feat |
| [#57](https://github.com/lumos0107/AI_Final_Project/issues/57) | 12/9 | 개발 4단계: 비교 실험 | test |
| [#58](https://github.com/lumos0107/AI_Final_Project/issues/58) | 12/9 | 개발 5단계: 웹 화면, MCP, README | feat |
| [#59](https://github.com/lumos0107/AI_Final_Project/issues/59) | 12/9 | 개발 6단계: 마무리 점검 (완성 기준 체크) | test |
| [#79](https://github.com/lumos0107/AI_Final_Project/issues/79) | 12/11 | 12/11 진행상황 정리 | question, ai-mistake |

## 5. 문서

### 가. 처음 쓴 문서

| 문서 | PR |
|---|---|
| [.claude/skills/dev-stage-check/SKILL.md](../../.claude/skills/dev-stage-check/SKILL.md) | [#93](https://github.com/lumos0107/AI_Final_Project/pull/93) |
| [.github/pull_request_template.md](../../.github/pull_request_template.md) | [#8](https://github.com/lumos0107/AI_Final_Project/pull/8) |
| [AGENTS.md](../../AGENTS.md) | [#93](https://github.com/lumos0107/AI_Final_Project/pull/93) |
| [CONTRIBUTING.md](../../CONTRIBUTING.md) | [#4](https://github.com/lumos0107/AI_Final_Project/pull/4) |
| [docs/collaboration/01_git_setup.md](../../docs/collaboration/01_git_setup.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/02_discord.md](../../docs/collaboration/02_discord.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/03_project_board.md](../../docs/collaboration/03_project_board.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/README.md](../../docs/collaboration/README.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/README.md](../../docs/collaboration/git_review/README.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round1_engineer.md](../../docs/collaboration/git_review/round1_engineer.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round1_gpt.md](../../docs/collaboration/git_review/round1_gpt.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round1_professor.md](../../docs/collaboration/git_review/round1_professor.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round1_teammate.md](../../docs/collaboration/git_review/round1_teammate.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round2_engineer.md](../../docs/collaboration/git_review/round2_engineer.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round2_gpt.md](../../docs/collaboration/git_review/round2_gpt.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round2_instructions.md](../../docs/collaboration/git_review/round2_instructions.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round2_professor.md](../../docs/collaboration/git_review/round2_professor.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/collaboration/git_review/round2_teammate.md](../../docs/collaboration/git_review/round2_teammate.md) | [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) |
| [docs/design/03_formats.md](../../docs/design/03_formats.md) | [#64](https://github.com/lumos0107/AI_Final_Project/pull/64) |
| [docs/ideation/01_idea_glossary.md](../../docs/ideation/01_idea_glossary.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/02_idea_tax.md](../../docs/ideation/02_idea_tax.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/03_ai_corrections.md](../../docs/ideation/03_ai_corrections.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/README.md](../../docs/ideation/README.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/earlier_rounds/01_criteria.md](../../docs/ideation/earlier_rounds/01_criteria.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/earlier_rounds/02_rounds.md](../../docs/ideation/earlier_rounds/02_rounds.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/earlier_rounds/03_blind_review.md](../../docs/ideation/earlier_rounds/03_blind_review.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/earlier_rounds/blind_review/judge_ai_engineer.md](../../docs/ideation/earlier_rounds/blind_review/judge_ai_engineer.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/earlier_rounds/blind_review/judge_investor.md](../../docs/ideation/earlier_rounds/blind_review/judge_investor.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/earlier_rounds/blind_review/judge_professor.md](../../docs/ideation/earlier_rounds/blind_review/judge_professor.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/1_foreign_residents.md](../../docs/ideation/social_targets/1_foreign_residents.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/2_students_living_alone.md](../../docs/ideation/social_targets/2_students_living_alone.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/3_borderline_developmental.md](../../docs/ideation/social_targets/3_borderline_developmental.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/4_youth_leaving_care.md](../../docs/ideation/social_targets/4_youth_leaving_care.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/5_young_carers.md](../../docs/ideation/social_targets/5_young_carers.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/6_multicultural_parents.md](../../docs/ideation/social_targets/6_multicultural_parents.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/ideation/social_targets/README.md](../../docs/ideation/social_targets/README.md) | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) |
| [docs/plan/README.md](../../docs/plan/README.md) | [#51](https://github.com/lumos0107/AI_Final_Project/pull/51) |
| [docs/plan/history/lumos0107/README.md](../../docs/plan/history/lumos0107/README.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/01_review_v1.md](../../docs/plan/history/lumos0107/gpt_review/01_review_v1.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/02_part_b_gaps.md](../../docs/plan/history/lumos0107/gpt_review/02_part_b_gaps.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/README.md](../../docs/plan/history/lumos0107/gpt_review/README.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/r1a_accuracy.md](../../docs/plan/history/lumos0107/gpt_review/r1a_accuracy.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/r1b_perspectives.md](../../docs/plan/history/lumos0107/gpt_review/r1b_perspectives.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/r2a_accuracy.md](../../docs/plan/history/lumos0107/gpt_review/r2a_accuracy.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/gpt_review/r2b_feasibility.md](../../docs/plan/history/lumos0107/gpt_review/r2b_feasibility.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/merge_points.md](../../docs/plan/history/lumos0107/merge_points.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/plan_detail.md](../../docs/plan/history/lumos0107/plan_detail.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/prd.md](../../docs/plan/history/lumos0107/prd.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/todo.md](../../docs/plan/history/lumos0107/todo.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/lumos0107/uses.md](../../docs/plan/history/lumos0107/uses.md) | [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| [docs/plan/history/merge_notes.md](../../docs/plan/history/merge_notes.md) | [#41](https://github.com/lumos0107/AI_Final_Project/pull/41) |
| [docs/plan/prd.md](../../docs/plan/prd.md) | [#41](https://github.com/lumos0107/AI_Final_Project/pull/41) |
| [docs/plan/todo.md](../../docs/plan/todo.md) | [#41](https://github.com/lumos0107/AI_Final_Project/pull/41) |
| [docs/research/part_a/00_research_prompt.md](../../docs/research/part_a/00_research_prompt.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/01_claude_synthesis.md](../../docs/research/part_a/01_claude_synthesis.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/02_three_way_comparison.md](../../docs/research/part_a/02_three_way_comparison.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/03_part_a_summary.md](../../docs/research/part_a/03_part_a_summary.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/04_evidence_check.md](../../docs/research/part_a/04_evidence_check.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/05_counterexamples.md](../../docs/research/part_a/05_counterexamples.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/06_remaining_checks.md](../../docs/research/part_a/06_remaining_checks.md) | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [docs/research/part_a/07_try_steps_3_4.md](../../docs/research/part_a/07_try_steps_3_4.md) | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [docs/research/part_a/08_llm_first_test.md](../../docs/research/part_a/08_llm_first_test.md) | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [docs/research/part_a/09_dialogue_to_sentence.md](../../docs/research/part_a/09_dialogue_to_sentence.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/10_sentence_to_formula.md](../../docs/research/part_a/10_sentence_to_formula.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/11_feasibility_and_plan.md](../../docs/research/part_a/11_feasibility_and_plan.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/README.md](../../docs/research/part_a/README.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/01_counterexample_answer.md](../../docs/research/part_a/gpt_review/01_counterexample_answer.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/01_counterexample_request.md](../../docs/research/part_a/gpt_review/01_counterexample_request.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/02_review_answer.md](../../docs/research/part_a/gpt_review/02_review_answer.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/02_review_request.md](../../docs/research/part_a/gpt_review/02_review_request.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/03_rereview_answer.md](../../docs/research/part_a/gpt_review/03_rereview_answer.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/03_rereview_request.md](../../docs/research/part_a/gpt_review/03_rereview_request.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/07_try_steps_3_4_answer_0139.md](../../docs/research/part_a/gpt_review/07_try_steps_3_4_answer_0139.md) | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [docs/research/part_a/gpt_review/07_try_steps_3_4_answer_0141.md](../../docs/research/part_a/gpt_review/07_try_steps_3_4_answer_0141.md) | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [docs/research/part_a/gpt_review/07_try_steps_3_4_request.md](../../docs/research/part_a/gpt_review/07_try_steps_3_4_request.md) | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [docs/research/part_a/gpt_review/09_dialogue_to_sentence_answer.md](../../docs/research/part_a/gpt_review/09_dialogue_to_sentence_answer.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/09_dialogue_to_sentence_request.md](../../docs/research/part_a/gpt_review/09_dialogue_to_sentence_request.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/10_sentence_to_formula_answer.md](../../docs/research/part_a/gpt_review/10_sentence_to_formula_answer.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/10_sentence_to_formula_request.md](../../docs/research/part_a/gpt_review/10_sentence_to_formula_request.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/11_feasibility_answer.md](../../docs/research/part_a/gpt_review/11_feasibility_answer.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/gpt_review/11_feasibility_request.md](../../docs/research/part_a/gpt_review/11_feasibility_request.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/aside_attachments/mt-example.json](../../docs/research/part_a/sources/aside_attachments/mt-example.json) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/aside_gpt_number_check.md](../../docs/research/part_a/sources/aside_gpt_number_check.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/aside_result.md](../../docs/research/part_a/sources/aside_result.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/claude_number_check.md](../../docs/research/part_a/sources/claude_number_check.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/claude_step1.md](../../docs/research/part_a/sources/claude_step1.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/claude_step2.md](../../docs/research/part_a/sources/claude_step2.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/claude_step3.md](../../docs/research/part_a/sources/claude_step3.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/part_a/sources/gpt_result.md](../../docs/research/part_a/sources/gpt_result.md) | [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) |
| [docs/research/uses/01_forms.md](../../docs/research/uses/01_forms.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/02_fields.md](../../docs/research/uses/02_fields.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/03_similar_and_risks.md](../../docs/research/uses/03_similar_and_risks.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/README.md](../../docs/research/uses/README.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/checks/01_forms_check.md](../../docs/research/uses/checks/01_forms_check.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/checks/02_fields_check.md](../../docs/research/uses/checks/02_fields_check.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/checks/03a_products_patents_check.md](../../docs/research/uses/checks/03a_products_patents_check.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/checks/03b_law_research_check.md](../../docs/research/uses/checks/03b_law_research_check.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/gpt_review/01_forms_answer.md](../../docs/research/uses/gpt_review/01_forms_answer.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/gpt_review/01_forms_request.md](../../docs/research/uses/gpt_review/01_forms_request.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/gpt_review/02_fields_answer.md](../../docs/research/uses/gpt_review/02_fields_answer.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/gpt_review/02_fields_request.md](../../docs/research/uses/gpt_review/02_fields_request.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/gpt_review/03_similar_and_risks_answer.md](../../docs/research/uses/gpt_review/03_similar_and_risks_answer.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [docs/research/uses/gpt_review/03_similar_and_risks_request.md](../../docs/research/uses/gpt_review/03_similar_and_risks_request.md) | [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) |
| [examples/demo/mt.json](../../examples/demo/mt.json) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [examples/demo/mt_expected.json](../../examples/demo/mt_expected.json) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [examples/demo/pottery_fee.json](../../examples/demo/pottery_fee.json) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [examples/demo/pottery_fee_expected.json](../../examples/demo/pottery_fee_expected.json) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [examples/demo/table_instruction.json](../../examples/demo/table_instruction.json) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [examples/demo/table_instruction_expected.json](../../examples/demo/table_instruction_expected.json) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [examples/mt.json](../../examples/mt.json) | [#64](https://github.com/lumos0107/AI_Final_Project/pull/64) |
| [docs/collaboration/04_calendar.md](../../docs/collaboration/04_calendar.md) | [#127](https://github.com/lumos0107/AI_Final_Project/pull/127) |
| [docs/collaboration/05_meetings.md](../../docs/collaboration/05_meetings.md)(회의 사진 6장 포함) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/contributions/commits.md](../../docs/contributions/commits.md) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/ideation/candidate_reviews/](../../docs/ideation/candidate_reviews/)(후보 평가 원문 40개) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/report/run_options.md](../../docs/report/run_options.md) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/report/screens.md](../../docs/report/screens.md)(앱 화면 4장 포함) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/report/teamwork.md](../../docs/report/teamwork.md) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/report/testing.md](../../docs/report/testing.md) | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [experiments/real-read-check/README.md](../../experiments/real-read-check/README.md) | [#134](https://github.com/lumos0107/AI_Final_Project/pull/134) |
| [experiments/sat-check/README.md](../../experiments/sat-check/README.md) | [#134](https://github.com/lumos0107/AI_Final_Project/pull/134) |

### 나. lgosoup이 처음 쓴 문서를 함께 고친 것

10줄 이상 더한 PR만 적었습니다.

| 문서 | 더한 줄 | PR |
|---|---|---|
| [docs/ideation/04_pretest.md](../../docs/ideation/04_pretest.md) | 55 | [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) |
| [docs/report/ai_use.md](../../docs/report/ai_use.md) | 276 | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |
| [docs/report/challenges.md](../../docs/report/challenges.md) | 1034 | [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) |

## 6. 코드

합친 PR과 열린 PR에서 더한 줄입니다.

| 위치 | 더한 줄 | PR |
|---|---|---|
| [.github/](../../.github/) | 118 | [#94](https://github.com/lumos0107/AI_Final_Project/pull/94), [#100](https://github.com/lumos0107/AI_Final_Project/pull/100) |
| [experiments/llm-first-test/](../../experiments/llm-first-test/) | 2088 | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [experiments/part-a-checks/](../../experiments/part-a-checks/) | 10949 | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [experiments/step34-check/](../../experiments/step34-check/) | 996 | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| [experiments/real-read-check/](../../experiments/real-read-check/) | 997 | [#134](https://github.com/lumos0107/AI_Final_Project/pull/134) |
| [experiments/sat-check/](../../experiments/sat-check/) | 539 | [#134](https://github.com/lumos0107/AI_Final_Project/pull/134) |
| [experiments/time_change/](../../experiments/time_change/) | 264 | [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) |
| [pyproject.toml](../../pyproject.toml) | 29 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63), [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| [src/](../../src/) | 1 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) |
| [src/dialogue/](../../src/dialogue/) | 4808 | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#101](https://github.com/lumos0107/AI_Final_Project/pull/101), [#104](https://github.com/lumos0107/AI_Final_Project/pull/104), [#122](https://github.com/lumos0107/AI_Final_Project/pull/122) |
| [src/extract/](../../src/extract/) | 1 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) |
| [src/formula/](../../src/formula/) | 520 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63), [#64](https://github.com/lumos0107/AI_Final_Project/pull/64), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) |
| [src/lean/](../../src/lean/) | 1 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) |
| [src/lean_server/](../../src/lean_server/) | 16 | [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) |
| [src/reason/](../../src/reason/) | 1 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) |
| [tests/](../../tests/) | 8597 | [#63](https://github.com/lumos0107/AI_Final_Project/pull/63), [#64](https://github.com/lumos0107/AI_Final_Project/pull/64), [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#93](https://github.com/lumos0107/AI_Final_Project/pull/93), [#101](https://github.com/lumos0107/AI_Final_Project/pull/101), [#103](https://github.com/lumos0107/AI_Final_Project/pull/103), [#104](https://github.com/lumos0107/AI_Final_Project/pull/104), [#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#113](https://github.com/lumos0107/AI_Final_Project/pull/113), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117), [#122](https://github.com/lumos0107/AI_Final_Project/pull/122), [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) |

## 7. 기록 댓글

### 가. 도전과 해결 ([#80](https://github.com/lumos0107/AI_Final_Project/issues/80))

1) [승인 없이 합친 PR 9개, 그중 4개는 AI가 관리자 권한으로 합침 (12/9\~12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674462116)
2) [옛 설계로 쌓은 PR 10개를 닫고 처음부터 다시 만듦 (12/10\~12/15)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710090067)
3) [비용 때문에 실제 LLM을 거의 부르지 못함 (12/10\~12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710092336)
4) [AI가 쓴 작업 지시가 결과를 틀리게 만듦 (12/10\~12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710094700)
5) [AI에게 보낸 작업 지시가 중간에 잘리거나 두 번 들어감 (12/11)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710096892)
6) [점검하는 AI가 저장소를 직접 읽지 못해 자료를 묶어 보냄 (12/13 전까지)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710098961)
7) [작은 로컬 모델이 형식을 자주 어겨, 두 방식 중 어느 쪽이 나은지 가르지 못함 (12/11, 옛 설계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710101168)
8) [Windows 줄바꿈 때문에 모델 응답 원문이 바뀜 (12/11, 옛 설계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710103178)
9) [AI의 판정이 점검 지적을 잘못 물리쳤다가 반론으로 뒤집힘 (12/11, 옛 설계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710105343)
10) [다시 시킨 LLM 답이 발언 하나를 빼먹으면 그 발언이 조용히 사라짐 (12/12, 1단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710107419)
11) [인원 조건이 엉뚱한 행동을 셈 (12/12\~12/13, 3단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710109328)
12) [철회와 정정을 낱말로 읽다 넘치거나 모자람 (12/12\~12/14, 2단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710111470)
13) [LLM 세션 데모가 우리 정정 규칙으로는 「바로잡음」이 되지 않음 (12/12, 1단계 데모)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710113623)
14) [층층이 쌓은 PR이 서로 막고 CI도 안 돎 (12/12\~12/15)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710115945)
15) [데모 정답과 코드가 같이 틀릴 수 있음: 다른 방법으로 다시 계산해 대조 (12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710117959)
16) [공개 글 금지어 hook이 실제로는 안 막고 있었음 (12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710119845)
17) [단계 점검 Skill 첫 판이 늘 실패함 (12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710121815)
18) [AI 리뷰가 틀린 고치는 법을 알려 줌 (12/13, #89)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710123735)
19) [CI가 확인을 건너뛰고도 초록불이었음: 잠금 파일, 데모 재생, Lean 시험 (12/13\~12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710125620)
20) [늘 통과해서 아무것도 확인하지 못하던 시험 (12/13, 1\~3단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710127829)
21) [넓은 예외 처리가 코드 버그를 「처리 실패」로 덮음 (12/13, 1단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710130151)
22) [AI가 같이 쓰는 이슈·PR을 상대 동의 없이 닫으려 함 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710132210)
23) [완성 기준 7-1을 직접 맞대는 시험이 없음 (12/14, 7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710134134)
24) [실제 모델을 MCP 서버에 붙여 보니 조건이 빠진 판정이 나옴 (12/19, 1단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869056569)
25) [새 대화 시험 첫 판이 저장된 식을 정답으로 써서 부정이 빠져도 통과함 (12/18, 7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869056766)
26) [합치기를 기다리던 PR 위에서 돌려 보지 않아 main CI 시험 2개가 실패함 (12/18, 7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869056961)
27) [AI가 커밋의 「AI·사람」 줄에 기준을 사람이 정했다고 적음 (12/18)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869057143)
28) [디스코드에서만 주고받고 이슈나 PR에 남기지 않은 것 (12/14\~12/20)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7885761254) (12/20)

### 나. AI 활용 과정과 AI 표준 기술 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81))

1) [MCP (Model Context Protocol)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273020) (12/13)
2) [Codex 읽기 전용 검토 (Codex CLI, Codex 플러그인 adversarial-review)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273172) (12/13)
3) [AGENTS.md](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273318) (12/13)
4) [Orca (AI 코딩 에이전트 작업 관리)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273481) (12/13)
5) [서브에이전트 (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273636) (12/13)
6) [Agent Skill (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273789) (12/13)
7) [Claude Code hook (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273948) (12/13)
8) [웹후크 (GitHub 저장소 알림, 팀 디스코드 알림)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667807806) (12/13)
9) [Claude Code CLI를 앱의 LLM으로 (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869058204) (12/19)

### 다. 주간 회고 ([#43](https://github.com/lumos0107/AI_Final_Project/issues/43))

1) [4주차 (12/10\~12/16, 데일리 #65)](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7868833063)
2) [마감 주 (12/17\~12/20, 데일리 #65)](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7886723202)

### 라. 데일리 스크럼

| 이슈 | 날짜 |
|---|---|
| [#22](https://github.com/lumos0107/AI_Final_Project/issues/22) | [11/24](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7124779359), [11/25](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7166443797), [11/26](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7203080576), [11/27](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7215819295), [11/28](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7253745012), [11/29](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7254430472), [1주차 스크럼은 여기까…](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7281133012) |
| [#25](https://github.com/lumos0107/AI_Final_Project/issues/25) | [11/30](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7283908980), [12/1](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7336997120), [12/2](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7349660622), [12/3 학회참가로 인…](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7388669794), [12/4](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7388673357), [2주차 스크럼은 여기까…](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7478756794) |
| [#34](https://github.com/lumos0107/AI_Final_Project/issues/34) | [12/5](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7440943219), [12/6](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7459375388), [12/7](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7480938676), [12/8](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7522389771), [12/9](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7546831906) |
| [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) | [12/10](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7589180109), [12/11](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7619962732), [12/12](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7658316478), [12/13](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7705642298), [12/14](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7705643221), [12/15](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7774065128), [12/16](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7774065752), [12/17](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7824309823), [12/18](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7846562676), [12/19](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7868619868), [12/20](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7883042405) |

### 마. 논의와 결정 댓글

300자가 넘는 댓글입니다.

| 이슈·PR | 날짜 | 내용 |
|---|---|---|
| [#23](https://github.com/lumos0107/AI_Final_Project/issues/23) | 11/25 | [의견 고마워. 세 가지 다 동의해.](https://github.com/lumos0107/AI_Final_Project/issues/23#issuecomment-7137487907) |
| [#23](https://github.com/lumos0107/AI_Final_Project/issues/23) | 11/25 | [카드 만들어서 같은 심사위원 3명한테 채점받았어. 사회공헌은 공지에 없는 우리 기준이라 빼기로 했으니까 독창…](https://github.com/lumos0107/AI_Final_Project/issues/23#issuecomment-7138250630) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/27 | [아이디어 6을 다시 정리했어. 처음 본문보다 내가 하고 싶은 게 뭔지, 지금 방식이 왜 별로인지를 더 분명하…](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7215757271) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/29 | [네가 다시 정리한 벤치마크 후보 읽었어. 회의 때 걸렸던 것 중에 "비슷한 게 이미 있지 않나"를 네 안의 …](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7254425961) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/30 | [지금까지 나온 아이디어를 최종 후보로 한 번에 정리했어. 앱 기능 분리 쪽 3개, 새로 생각한 것 4개, 비…](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7270609184) |
| [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) | 12/1 | [11/30 회의에서 정한 주제를 짧게 정리합니다. 후보를 고른 과정은 #24 마지막 댓글에 있고, 자세한 정…](https://github.com/lumos0107/AI_Final_Project/issues/5#issuecomment-7283926457) |
| [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) | 12/1 | [11/30 회의 화이트보드 정리](https://github.com/lumos0107/AI_Final_Project/issues/5#issuecomment-7283995529) |
| [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) | 12/4 | [파트 A 추가 조사 요약 (12/4)](https://github.com/lumos0107/AI_Final_Project/issues/32#issuecomment-7388498920) |
| [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) | 12/9 | [정리하고 닫습니다](https://github.com/lumos0107/AI_Final_Project/issues/32#issuecomment-7545368012) |
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | 12/10 | [DB 이야기 관련해서 의견 남겨요.](https://github.com/lumos0107/AI_Final_Project/pull/61#issuecomment-7580661250) |
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | 12/10 | [문서 읽고 의견 남겨요. MT 켬·끔 결과와 근거, 5장 마의 정정 예(m6)는 직접 계산해 보니 맞아요. …](https://github.com/lumos0107/AI_Final_Project/pull/61#issuecomment-7580707754) |
| [#64](https://github.com/lumos0107/AI_Final_Project/pull/64) | 12/11 | [점검 고침 커밋 b51ceeb를 더했습니다. 1-1\~1-3 전체를 따로 점검해 나온 지적 가운데 이 PR의 …](https://github.com/lumos0107/AI_Final_Project/pull/64#issuecomment-7592271362) |
| [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) | 12/13 | [꼼꼼하게 돌려 봐 줘서 고마워요! 하나씩 커밋으로 나눠 고쳤고, 고치기 전에 재현 시험이 실패하는 걸 먼저 …](https://github.com/lumos0107/AI_Final_Project/pull/86#issuecomment-7673530277) |
| [#87](https://github.com/lumos0107/AI_Final_Project/pull/87) | 12/13 | [꼼꼼하게 돌려 봐 줘서 고마워요! 지금 끝(`c4e8017`)에서 네 검사 모두 통과하고 `pytest`는 …](https://github.com/lumos0107/AI_Final_Project/pull/87#issuecomment-7673530500) |
| [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) | 12/13 | [꼼꼼하게 돌려 봐 줘서 고마워요! 지금 끝(`26528bb`)에서 네 검사 모두 통과하고 `pytest`는 …](https://github.com/lumos0107/AI_Final_Project/pull/88#issuecomment-7673530679) |
| [#94](https://github.com/lumos0107/AI_Final_Project/pull/94) | 12/13 | [꼼꼼하게 봐 줘서 고마워요! 하나씩 커밋으로 나눠 고쳤고, 고치기 전에 같은 입력으로 문제를 먼저 재현했어요…](https://github.com/lumos0107/AI_Final_Project/pull/94#issuecomment-7673530857) |
| [#93](https://github.com/lumos0107/AI_Final_Project/pull/93) | 12/13 | [승인 고마워요! 고치면 좋은 것 1)만 먼저 고쳤어요.](https://github.com/lumos0107/AI_Final_Project/pull/93#issuecomment-7673531031) |
| [#79](https://github.com/lumos0107/AI_Final_Project/issues/79) | 12/13 | [승인 없이 합친 PR 정리](https://github.com/lumos0107/AI_Final_Project/issues/79#issuecomment-7674458375) |
| [#59](https://github.com/lumos0107/AI_Final_Project/issues/59) | 12/20 | [7단계를 나눈 것 (12/14에 디스코드에서 제안, 12/20에 옮김)](https://github.com/lumos0107/AI_Final_Project/issues/59#issuecomment-7885891837) |

## 8. 리뷰

| PR | 쓴 사람 | 결과 | 줄 댓글 |
|---|---|---|---|
| [#14](https://github.com/lumos0107/AI_Final_Project/pull/14) | lgosoup | 변경 요청, 승인 | 0 |
| [#17](https://github.com/lumos0107/AI_Final_Project/pull/17) | lgosoup | 승인 | 0 |
| [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) | lgosoup | 변경 요청, 의견, 승인 | 0 |
| [#27](https://github.com/lumos0107/AI_Final_Project/pull/27) | lgosoup | 승인 | 4 |
| [#31](https://github.com/lumos0107/AI_Final_Project/pull/31) | lgosoup | 승인 | 0 |
| [#35](https://github.com/lumos0107/AI_Final_Project/pull/35) | lgosoup | 승인 | 0 |
| [#37](https://github.com/lumos0107/AI_Final_Project/pull/37) | lgosoup | 승인 | 0 |
| [#42](https://github.com/lumos0107/AI_Final_Project/pull/42) | lgosoup | 승인 | 0 |
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | lgosoup | 승인 | 0 |
| [#67](https://github.com/lumos0107/AI_Final_Project/pull/67) | lgosoup | 승인 | 0 |
| [#74](https://github.com/lumos0107/AI_Final_Project/pull/74) | lgosoup | 승인 | 0 |
| [#85](https://github.com/lumos0107/AI_Final_Project/pull/85) | lgosoup | 변경 요청, 승인 | 2 |
| [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) | lgosoup | 변경 요청, 승인 | 4 |
| [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) | lgosoup | 변경 요청, 승인 | 3 |
| [#95](https://github.com/lumos0107/AI_Final_Project/pull/95) | lgosoup | 의견, 승인 | 1 |
| [#96](https://github.com/lumos0107/AI_Final_Project/pull/96) | lgosoup | 의견, 승인 | 1 |
| [#97](https://github.com/lumos0107/AI_Final_Project/pull/97) | lgosoup | 의견, 승인 | 3 |
| [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) | lgosoup | 변경 요청, 승인 | 6 |
| [#99](https://github.com/lumos0107/AI_Final_Project/pull/99) | lgosoup | 의견, 승인 | 1 |
| [#105](https://github.com/lumos0107/AI_Final_Project/pull/105) | lgosoup | 승인 | 0 |
| [#106](https://github.com/lumos0107/AI_Final_Project/pull/106) | lgosoup | 승인 | 0 |
| [#107](https://github.com/lumos0107/AI_Final_Project/pull/107) | lgosoup | 의견, 승인 | 2 |
| [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) | lgosoup | 승인 | 0 |
| [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) | lgosoup | 변경 요청, 승인 | 0 |
| [#120](https://github.com/lumos0107/AI_Final_Project/pull/120) | lgosoup | 승인 | 0 |
| [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) | lgosoup | 변경 요청, 승인 | 0 |
| [#124](https://github.com/lumos0107/AI_Final_Project/pull/124) | lgosoup | 승인 | 0 |
| [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) | lgosoup | 변경 요청, 승인 | 0 |
| [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) | lgosoup | 변경 요청, 승인 | 0 |
| [#131](https://github.com/lumos0107/AI_Final_Project/pull/131) | lgosoup | 승인 | 0 |
| [#135](https://github.com/lumos0107/AI_Final_Project/pull/135) | lgosoup | 승인 | 0 |
| [#136](https://github.com/lumos0107/AI_Final_Project/pull/136) | lgosoup | 승인 | 1 |
| [#138](https://github.com/lumos0107/AI_Final_Project/pull/138) | lgosoup | 승인 | 0 |
| [#139](https://github.com/lumos0107/AI_Final_Project/pull/139) | lgosoup | 승인 | 0 |
| [#140](https://github.com/lumos0107/AI_Final_Project/pull/140) | lgosoup | 승인 | 0 |
| [#141](https://github.com/lumos0107/AI_Final_Project/pull/141) | lgosoup | 승인 | 0 |
| [#143](https://github.com/lumos0107/AI_Final_Project/pull/143) | lgosoup | 승인 | 0 |
