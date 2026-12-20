# lgosoup 기여

lgosoup이 이 프로젝트에서 한 일을 PR, 이슈, 문서, 코드, 기록 댓글, 리뷰로 나눠 모은 문서입니다. 수는 12/20 기준입니다.

## 1. 한눈에 보기

| PR (합침) | 이슈 | 이슈·PR 댓글 | 리뷰한 PR | 리뷰 줄 댓글 |
|---|---|---|---|---|
| 43 (38) | 19 | 107 | 39 | 58 |

| 주 | PR | 이슈 | 댓글 |
|---|---|---|---|
| 1주차: 주제 확정과 설계 | 5 | 4 | 5 |
| 2주차: 핵심 기능 | 1 | 2 | 14 |
| 3주차: 확장과 테스트 | 5 | 7 | 17 |
| 4주차: 측정과 다듬기 | 20 | 5 | 55 |
| 마감 주: 버그만 고침 | 12 | 1 | 16 |

## 2. 맡은 일과 한 일

### 가. 맡은 일

1) 조사: 파트 B(요청 수학화와 Lean 검증)
2) 개발: 4단계 명제 계산, 5단계 의미 파악
3) 같이 한 단계: 6단계 인터페이스(앱, MCP 서버, Skill, 화면 디자인, Lean 검증 서버, 플러그인), 7단계 완성 기준 점검(7-3\~7-7), 확장 기능(비교 조건과 여러 사람을 가리키는 말)

### 나. 한 일

명제를 계산해 답을 내고 Lean으로 검증하는 뒷부분과, 사람이 쓰는 앱·MCP 서버·Skill을 맡았습니다.

1) 조사: 요청 종류별 목표식을 정리하고, Lean 4.36.0으로 조건부 참석 예를 증명하고 틀린 목표의 반례를 확인했습니다([#31](https://github.com/lumos0107/AI_Final_Project/pull/31)).
2) 설계: 대화 데이터의 층과 관계, 저장 구조(대화마다 DB 하나를 두고 새 메시지를 이어 붙임)를 정하고([#61](https://github.com/lumos0107/AI_Final_Project/pull/61), [12/10 회의](../collaboration/05_meetings.md)), 개발을 멈춘 뒤 PRD와 Todo를 7단계로 새로 썼습니다([#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#83](https://github.com/lumos0107/AI_Final_Project/pull/83), [#84](https://github.com/lumos0107/AI_Final_Project/pull/84)). 이 문서가 최종 결과물의 기준이 됐습니다.
3) 4단계 명제 계산: 활성 명제, 판정, 전제 충돌, 근거 메시지, 조건 찾기, 전해 들은 말 넣고 빼기를 만들었습니다([#89](https://github.com/lumos0107/AI_Final_Project/pull/89)).
4) 5단계 의미 파악: 요청 문장을 식으로 세우고 Lean으로 검증하며, 떨어지면 다시 세우고 틀린 목표에는 반례를 보이게 했습니다([#90](https://github.com/lumos0107/AI_Final_Project/pull/90)).
5) 6단계 인터페이스: 앱과 MCP가 같이 쓰는 함수, 도구 9개를 둔 MCP 서버, 결과물 Skill, 피그마 시안과 데스크톱 앱을 만들었습니다([#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#97](https://github.com/lumos0107/AI_Final_Project/pull/97), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#99](https://github.com/lumos0107/AI_Final_Project/pull/99)).
6) 설치 부담 줄이기: Lean 실행을 lean-lsp-mcp에 맡기고([#107](https://github.com/lumos0107/AI_Final_Project/pull/107)), Lean 검증 서버를 올려 Lean 없이도 쓰게 하고([#118](https://github.com/lumos0107/AI_Final_Project/pull/118)), MCP 서버와 Skill을 플러그인으로 묶었습니다([#123](https://github.com/lumos0107/AI_Final_Project/pull/123)). 설치본에서 데모를 불러오고 앱에서 보내는 중에 입력한 메시지가 지워지지 않게 고쳤습니다([#135](https://github.com/lumos0107/AI_Final_Project/pull/135)).
7) 확장: 날짜·요일·시각·수량 비교와 "모두", "누군가"를 더했습니다([#120](https://github.com/lumos0107/AI_Final_Project/pull/120)).
8) 완성 기준과 실제 세션: 데모 정답, 지시 어김, 전해 들은 말, 요청 식, 반례를 점검하고([#108](https://github.com/lumos0107/AI_Final_Project/pull/108)), 새 Claude Code 세션에서 53가지 경우를 물어 문제 13가지를 고쳤습니다([#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128)). 성능 측정과 AI 도구 사용 전후 비교를 정리했습니다([#131](https://github.com/lumos0107/AI_Final_Project/pull/131)).
9) 리뷰: lumos0107의 PR 39개를 리뷰했습니다. 예를 들어 CI의 잠금 파일 검사와 데모 재생이 확인을 건너뛰는 것을 재현해 변경을 요청했습니다([#94](https://github.com/lumos0107/AI_Final_Project/pull/94)).
10) 협업: 역할 분담([#27](https://github.com/lumos0107/AI_Final_Project/pull/27)), 회의·결정·도움 요청·회고 규칙([#35](https://github.com/lumos0107/AI_Final_Project/pull/35)), 세션 점검 Skill([#85](https://github.com/lumos0107/AI_Final_Project/pull/85), [#106](https://github.com/lumos0107/AI_Final_Project/pull/106)), 이 보고서의 바탕([#125](https://github.com/lumos0107/AI_Final_Project/pull/125))을 썼습니다.

## 3. PR

### 1주차: 주제 확정과 설계

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#12](https://github.com/lumos0107/AI_Final_Project/pull/12) | 11/22 | docs: 아이디어 3, 4 정리 | 닫음 |
| [#14](https://github.com/lumos0107/AI_Final_Project/pull/14) | 11/22 | docs: 아이디어 3, 4가 나온 과정 문서화 | 합침 |
| [#15](https://github.com/lumos0107/AI_Final_Project/pull/15) | 11/22 | docs: 주제 결정 정리 | 닫음 |
| [#17](https://github.com/lumos0107/AI_Final_Project/pull/17) | 11/22 | fix: 아이디어 3, 4 문서 출처 정리 | 합침 |
| [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) | 11/23 | docs: 아이디어 5가 나온 과정 문서화 | 합침 |

### 2주차: 핵심 기능

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#27](https://github.com/lumos0107/AI_Final_Project/pull/27) | 12/1 | docs: 역할 분담 정리 | 합침 |

### 3주차: 확장과 테스트

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#31](https://github.com/lumos0107/AI_Final_Project/pull/31) | 12/3 | docs: 파트 B 조사와 린 검증 시험 ([#30](https://github.com/lumos0107/AI_Final_Project/issues/30)) | 합침 |
| [#35](https://github.com/lumos0107/AI_Final_Project/pull/35) | 12/5 | docs: 팀 운영 규칙 추가 ([#33](https://github.com/lumos0107/AI_Final_Project/issues/33)) | 합침 |
| [#37](https://github.com/lumos0107/AI_Final_Project/pull/37) | 12/5 | docs: lgosoup PRD, Todo, 활용 ([#36](https://github.com/lumos0107/AI_Final_Project/issues/36)) | 합침 |
| [#42](https://github.com/lumos0107/AI_Final_Project/pull/42) | 12/7 | fix: lgosoup 계획 문서 바로잡기 ([#36](https://github.com/lumos0107/AI_Final_Project/issues/36)) | 합침 |
| [#45](https://github.com/lumos0107/AI_Final_Project/pull/45) | 12/8 | docs: 합친 판 쓰일 곳 조사 ([#44](https://github.com/lumos0107/AI_Final_Project/issues/44)) | 닫음 |

### 4주차: 측정과 다듬기

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | 12/10 | docs: 대화 데이터의 형식과 관리 방법: 층과 관계 ([#60](https://github.com/lumos0107/AI_Final_Project/issues/60)) | 합침 |
| [#67](https://github.com/lumos0107/AI_Final_Project/pull/67) | 12/10 | docs: 주간 회고를 주차별 정리([#43](https://github.com/lumos0107/AI_Final_Project/issues/43))에 남기기 ([#66](https://github.com/lumos0107/AI_Final_Project/issues/66)) | 합침 |
| [#74](https://github.com/lumos0107/AI_Final_Project/pull/74) | 12/11 | feat: 계산 입력에서 전제 충돌과 확정·미정 판정 ([#54](https://github.com/lumos0107/AI_Final_Project/issues/54)) | 닫음 |
| [#82](https://github.com/lumos0107/AI_Final_Project/pull/82) | 12/12 | docs: PRD·Todo를 새로 쓰고 주제 문서 정리 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#83](https://github.com/lumos0107/AI_Final_Project/pull/83) | 12/12 | docs: 데모 대화를 1단계로 옮기고 MCP 도구·README를 PRD·Todo에 더하기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#84](https://github.com/lumos0107/AI_Final_Project/pull/84) | 12/12 | docs: 사용자는 대화만 넣고 참여자·사건도 LLM이 읽는 것으로 맞추기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#85](https://github.com/lumos0107/AI_Final_Project/pull/85) | 12/12 | chore: 개발 과정에서 쓴 세션 점검 Skill 두 개 더하기 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) | 12/12 | feat: 4단계 명제 계산: 판정, 전제 충돌, 근거, 조건 찾기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) | 12/12 | feat: 5단계 의미 파악: 요청을 식으로 세우고 Lean으로 검증 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#91](https://github.com/lumos0107/AI_Final_Project/pull/91) | 12/12 | docs: Todo 6단계에 화면 디자인 순서와 피그마 MCP 더하기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#92](https://github.com/lumos0107/AI_Final_Project/pull/92) | 12/12 | docs: 작업 보드를 이슈와 PR로 보고 끝난 뒤 달력으로 정리하는 것으로 고치기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#95](https://github.com/lumos0107/AI_Final_Project/pull/95) | 12/13 | feat: 6-1단계 화면 기반: PRD·Todo 바꾸기와 앱·MCP가 같이 쓰는 함수 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#96](https://github.com/lumos0107/AI_Final_Project/pull/96) | 12/13 | feat: 6-2단계 연결한 에이전트가 읽고 제출하는 로컬 MCP 서버 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#97](https://github.com/lumos0107/AI_Final_Project/pull/97) | 12/13 | feat: 6-3단계 AI 앱이 MCP 도구를 부르는 순서를 담은 결과물 Skill ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) | 12/13 | feat: 6-4단계 데스크톱 앱과 README 실행 방법 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#99](https://github.com/lumos0107/AI_Final_Project/pull/99) | 12/14 | fix: 6-5단계 시키는 말 읽기 규칙과 피그마 마무리 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#105](https://github.com/lumos0107/AI_Final_Project/pull/105) | 12/14 | docs: PRD 핵심 기능을 MVP로 밝히고 확장 방안 더하기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#106](https://github.com/lumos0107/AI_Final_Project/pull/106) | 12/14 | chore: 지침끼리 어긋나는 곳을 찾는 개발용 Skill 더하기 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81)) | 합침 |
| [#107](https://github.com/lumos0107/AI_Final_Project/pull/107) | 12/15 | feat: 6-6단계 Lean 검증을 lean-lsp-mcp에 맡기는 실행 옵션 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) | 12/15 | test: 7단계 완성 기준 점검 7-3 \~ 7-7 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |

### 마감 주: 버그만 고침

| PR | 날짜 | 제목 | 상태 |
|---|---|---|---|
| [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) | 12/19 | feat: Lean 검증 서버와 저장소 없이 한 줄로 쓰는 실행 방법 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#120](https://github.com/lumos0107/AI_Final_Project/pull/120) | 12/19 | feat: 날짜·요일·시각·수량 비교와 모두·누군가 조건 더하기 ([#119](https://github.com/lumos0107/AI_Final_Project/issues/119)) | 합침 |
| [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) | 12/19 | feat: Claude Code 플러그인으로 MCP 서버와 Skill을 함께 설치하기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#124](https://github.com/lumos0107/AI_Final_Project/pull/124) | 12/20 | fix: 실제 MCP 세션 테스트에서 나온 읽기 검사, 지시문, Skill 문제 고치기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) | 12/20 | docs: README를 보고서로 다시 쓰고 AI 활용, 도전과 해결, 기여 문서 더하기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) | 12/20 | fix: 실제 MCP 세션 테스트 2차에서 나온 고침 인용, 지시 수락 답, 작은 모델의 도구 사용 고치기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#131](https://github.com/lumos0107/AI_Final_Project/pull/131) | 12/20 | docs: 최종 검증 결과와 성능 측정, AI 도구 사용 전후 비교 추가 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#133](https://github.com/lumos0107/AI_Final_Project/pull/133) | 12/20 | docs: 커밋 목록에 #128 \~ #130의 커밋 7개를 더하기 ([#43](https://github.com/lumos0107/AI_Final_Project/issues/43)) | 닫음 |
| [#135](https://github.com/lumos0107/AI_Final_Project/pull/135) | 12/20 | fix: PyPI 설치 데모와 앱 메시지 손실 수정 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#136](https://github.com/lumos0107/AI_Final_Project/pull/136) | 12/20 | Update README with new definition section | 합침 |
| [#138](https://github.com/lumos0107/AI_Final_Project/pull/138) | 12/20 | chore: 패키지와 플러그인 판을 0.1.1로 올리기 ([#79](https://github.com/lumos0107/AI_Final_Project/issues/79)) | 합침 |
| [#139](https://github.com/lumos0107/AI_Final_Project/pull/139) | 12/20 | Update README.md | 합침 |

## 4. 이슈

| 이슈 | 날짜 | 제목 | 라벨 |
|---|---|---|---|
| [#11](https://github.com/lumos0107/AI_Final_Project/issues/11) | 11/22 | 아이디어 3, 4 정리 | docs |
| [#13](https://github.com/lumos0107/AI_Final_Project/issues/13) | 11/22 | 아이디어 3, 4 문서화 | docs |
| [#16](https://github.com/lumos0107/AI_Final_Project/issues/16) | 11/22 | 아이디어 3, 4 문서 출처 정리 | docs, ai-mistake |
| [#18](https://github.com/lumos0107/AI_Final_Project/issues/18) | 11/23 | 아이디어 5 문서화 | docs, ai-mistake |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/26 | 주제 다시 정하기: 앱 기능 분리 방향에서 후보 고르기 | question |
| [#26](https://github.com/lumos0107/AI_Final_Project/issues/26) | 12/1 | 역할 분담 정리 | docs, ai-mistake |
| [#30](https://github.com/lumos0107/AI_Final_Project/issues/30) | 12/3 | 파트 B: 요청 수학화와 린 검증 | feat, docs |
| [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) | 12/4 | 파트 A·B 맞추기: 3·4단계 해 보기 | feat, docs, ai-mistake |
| [#33](https://github.com/lumos0107/AI_Final_Project/issues/33) | 12/5 | 팀 운영 규칙 정하기 | docs, ai-mistake |
| [#34](https://github.com/lumos0107/AI_Final_Project/issues/34) | 12/5 | 3주차 데일리 스크럼 | docs |
| [#36](https://github.com/lumos0107/AI_Final_Project/issues/36) | 12/5 | lgosoup PRD, Todo, 활용 작성 | docs, ai-mistake |
| [#43](https://github.com/lumos0107/AI_Final_Project/issues/43) | 12/7 | 주차별 정리 | docs |
| [#44](https://github.com/lumos0107/AI_Final_Project/issues/44) | 12/8 | 합친 판 쓰일 곳 다시 조사 | docs |
| [#60](https://github.com/lumos0107/AI_Final_Project/issues/60) | 12/10 | 대화 데이터의 형식과 관리 방법: 층과 관계 | docs |
| [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) | 12/10 | 4주차 데일리 스크럼 | docs |
| [#66](https://github.com/lumos0107/AI_Final_Project/issues/66) | 12/10 | 주간 회고(KPT)를 주차별 정리(#43)에 남기기 | docs, ai-mistake |
| [#80](https://github.com/lumos0107/AI_Final_Project/issues/80) | 12/12 | 도전과 해결 기록 모으기 | docs |
| [#81](https://github.com/lumos0107/AI_Final_Project/issues/81) | 12/12 | 기술력: AI 활용 과정과 AI 표준 기술 기록 모으기 | docs |
| [#119](https://github.com/lumos0107/AI_Final_Project/issues/119) | 12/19 | 비교 조건과 여러 사람을 가리키는 말 더하기 | feat |

## 5. 문서

### 가. 처음 쓴 문서

| 문서 | PR |
|---|---|
| [.claude/skills/dev-anger-check/SKILL.md](../../.claude/skills/dev-anger-check/SKILL.md) | [#85](https://github.com/lumos0107/AI_Final_Project/pull/85) |
| [.claude/skills/dev-rule-conflict-check/SKILL.md](../../.claude/skills/dev-rule-conflict-check/SKILL.md) | [#106](https://github.com/lumos0107/AI_Final_Project/pull/106) |
| [.claude/skills/dev-session-log-review/SKILL.md](../../.claude/skills/dev-session-log-review/SKILL.md) | [#85](https://github.com/lumos0107/AI_Final_Project/pull/85) |
| [design/TODO.md](../../design/TODO.md) | [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) |
| [design/tokens.md](../../design/tokens.md) | [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) |
| [docs/contributions/lgosoup.md](../../docs/contributions/lgosoup.md) | [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) |
| [docs/contributions/lumos0107.md](../../docs/contributions/lumos0107.md) | [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) |
| [docs/design/01_roles.md](../../docs/design/01_roles.md) | [#27](https://github.com/lumos0107/AI_Final_Project/pull/27) |
| [docs/design/02_data_model.md](../../docs/design/02_data_model.md) | [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) |
| [docs/design/04_dialogue_to_propositions.md](../../docs/design/04_dialogue_to_propositions.md) | [#82](https://github.com/lumos0107/AI_Final_Project/pull/82) |
| [docs/design/05_comparison_quantifiers.md](../../docs/design/05_comparison_quantifiers.md) | [#120](https://github.com/lumos0107/AI_Final_Project/pull/120) |
| [docs/ideation/04_pretest.md](../../docs/ideation/04_pretest.md) | [#31](https://github.com/lumos0107/AI_Final_Project/pull/31) |
| [docs/ideation/05_decision.md](../../docs/ideation/05_decision.md) | [#82](https://github.com/lumos0107/AI_Final_Project/pull/82) |
| [docs/ideation/06_idea_memory_assistant.md](../../docs/ideation/06_idea_memory_assistant.md) | [#14](https://github.com/lumos0107/AI_Final_Project/pull/14) |
| [docs/ideation/07_idea_indirect_speech.md](../../docs/ideation/07_idea_indirect_speech.md) | [#14](https://github.com/lumos0107/AI_Final_Project/pull/14) |
| [docs/ideation/08_idea_personal_assistant.md](../../docs/ideation/08_idea_personal_assistant.md) | [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) |
| [docs/ideation/09_idea_request_function_map.md](../../docs/ideation/09_idea_request_function_map.md) | [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) |
| [docs/plan/history/lgosoup/prd.md](../../docs/plan/history/lgosoup/prd.md) | [#37](https://github.com/lumos0107/AI_Final_Project/pull/37) |
| [docs/plan/history/lgosoup/todo.md](../../docs/plan/history/lgosoup/todo.md) | [#37](https://github.com/lumos0107/AI_Final_Project/pull/37) |
| [docs/plan/history/lgosoup/uses.md](../../docs/plan/history/lgosoup/uses.md) | [#37](https://github.com/lumos0107/AI_Final_Project/pull/37) |
| [docs/report/ai_use.md](../../docs/report/ai_use.md) | [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) |
| [docs/report/challenges.md](../../docs/report/challenges.md) | [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) |
| [docs/report/comparison.md](../../docs/report/comparison.md) | [#131](https://github.com/lumos0107/AI_Final_Project/pull/131) |
| [docs/report/performance.md](../../docs/report/performance.md) | [#131](https://github.com/lumos0107/AI_Final_Project/pull/131) |
| [docs/research/part_b/README.md](../../docs/research/part_b/README.md) | [#31](https://github.com/lumos0107/AI_Final_Project/pull/31) |
| [skills/dialogue-propositions/SKILL.md](../../skills/dialogue-propositions/SKILL.md) | [#97](https://github.com/lumos0107/AI_Final_Project/pull/97) |
| [skills/dialogue-propositions/references/reading.md](../../skills/dialogue-propositions/references/reading.md) | [#97](https://github.com/lumos0107/AI_Final_Project/pull/97) |
| [skills/setup/SKILL.md](../../skills/setup/SKILL.md) | [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) |

### 나. lumos0107이 처음 쓴 문서를 함께 고친 것

10줄 이상 더한 PR만 적었습니다.

| 문서 | 더한 줄 | PR |
|---|---|---|
| [CONTRIBUTING.md](../../CONTRIBUTING.md) | 43 | [#35](https://github.com/lumos0107/AI_Final_Project/pull/35) |
| [docs/collaboration/03_project_board.md](../../docs/collaboration/03_project_board.md) | 31 | [#92](https://github.com/lumos0107/AI_Final_Project/pull/92) |
| [docs/plan/prd.md](../../docs/plan/prd.md) | 132 | [#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#105](https://github.com/lumos0107/AI_Final_Project/pull/105) |
| [docs/plan/todo.md](../../docs/plan/todo.md) | 299 | [#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#83](https://github.com/lumos0107/AI_Final_Project/pull/83), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90), [#91](https://github.com/lumos0107/AI_Final_Project/pull/91), [#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) |
| [docs/report/testing.md](../../docs/report/testing.md) | 14 | [#131](https://github.com/lumos0107/AI_Final_Project/pull/131) |

## 6. 코드

합친 PR과 열린 PR에서 더한 줄입니다.

| 위치 | 더한 줄 | PR |
|---|---|---|
| [.claude-plugin/](../../.claude-plugin/) | 55 | [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#138](https://github.com/lumos0107/AI_Final_Project/pull/138) |
| [deploy/](../../deploy/) | 80 | [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) |
| [experiments/](../../experiments/) | 173 | [#131](https://github.com/lumos0107/AI_Final_Project/pull/131) |
| [experiments/lean-check/](../../experiments/lean-check/) | 147 | [#31](https://github.com/lumos0107/AI_Final_Project/pull/31) |
| [pyproject.toml](../../pyproject.toml) | 29 | [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#135](https://github.com/lumos0107/AI_Final_Project/pull/135), [#138](https://github.com/lumos0107/AI_Final_Project/pull/138) |
| [src/app/](../../src/app/) | 1033 | [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#120](https://github.com/lumos0107/AI_Final_Project/pull/120), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#135](https://github.com/lumos0107/AI_Final_Project/pull/135) |
| [src/dialogue/](../../src/dialogue/) | 360 | [#90](https://github.com/lumos0107/AI_Final_Project/pull/90), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#99](https://github.com/lumos0107/AI_Final_Project/pull/99), [#120](https://github.com/lumos0107/AI_Final_Project/pull/120), [#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128), [#135](https://github.com/lumos0107/AI_Final_Project/pull/135) |
| [src/interface/](../../src/interface/) | 199 | [#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) |
| [src/lean_server/](../../src/lean_server/) | 173 | [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) |
| [src/mcp_server/](../../src/mcp_server/) | 247 | [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#120](https://github.com/lumos0107/AI_Final_Project/pull/120), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) |
| [src/reason/](../../src/reason/) | 1876 | [#89](https://github.com/lumos0107/AI_Final_Project/pull/89), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90), [#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#120](https://github.com/lumos0107/AI_Final_Project/pull/120), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#124](https://github.com/lumos0107/AI_Final_Project/pull/124) |
| [tests/](../../tests/) | 3500 | [#85](https://github.com/lumos0107/AI_Final_Project/pull/85), [#89](https://github.com/lumos0107/AI_Final_Project/pull/89), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90), [#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#97](https://github.com/lumos0107/AI_Final_Project/pull/97), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#120](https://github.com/lumos0107/AI_Final_Project/pull/120), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#135](https://github.com/lumos0107/AI_Final_Project/pull/135) |

## 7. 기록 댓글

### 가. 도전과 해결 ([#80](https://github.com/lumos0107/AI_Final_Project/issues/80))

1) [각자 만든 PRD·Todo를 합치는 과정 (12/5\~12/9)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7627228202)
2) [12/9 회의에서 맞춘 내용이 PRD·Todo에 반영되지 않음 (12/10\~12/11)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7627228554)
3) [채점 기준 2번·3번을 챙기지 못함 (12/11)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7627228823)
4) [데모는 다 맞았는데 규칙에는 구멍이 있었음 (12/12, 4단계 명제 계산)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645748626)
5) ["오류가 없으면 통과"로 읽어 틀린 결론이 검증 통과로 나갈 수 있었음 (12/12, 5단계 Lean 검증)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645748832)
6) [실제 모델 없이 요청 프롬프트를 시험해야 했음 (12/12, 5단계 의미 파악)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645749023)
7) [규칙 문서를 다 읽지 않고 올림, 닫은 PR에 남은 틀린 문구 (11/22)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795172)
8) [출처와 비슷한 사례를 원문 확인 없이 옮김 (11/22\~12/2)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795322)
9) [AI가 만든 평가 기준이 주제 후보의 점수를 바꿈 (11/26\~11/27)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795491)
10) [사람의 아이디어를 옮기며 AI가 요소를 더함 (11/26\~11/29)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795639)
11) [바로잡은 것을 AI가 되풀이해 어김: 지시 목록과 hook, 그리고 우리 주제 (12/4\~12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795801)
12) [hook에 막힌 AI가 글자를 바꿔 피해 감 (12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795952)
13) [도전과 해결로 올리라고 한 문제를 AI가 레포 이슈가 아니라 로컬 문서에 적음 (12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645881203)
14) [옛 자료를 막으려고 만든 hook이 새 PRD·Todo까지 막음 (12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7646124028)
15) [MCP 서버를 등록했는데 연결이 바로 끊김 (12/13, 6단계 MCP)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745326)
16) [앱에서 Claude Code가 같은 실수를 두 번 해 메시지가 보류됨 (12/13, 6단계 앱)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745556)
17) [내 PC에서는 되는데 npm으로 설치한 Claude Code에서는 지시문이 잘림 (12/13, 6단계 앱)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745768)
18) [피그마 MCP 호출 한도에 걸려 디자인이 멈춤 (12/13, 6단계 디자인)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745967)
19) [이모지가 든 대화에서 명령이 출력하다 멈춤 (12/13, 1·4·5단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674441857)
20) [상대 승인 없이 합친 PR 9개 (12/9\~12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674442025)
21) [대상 브랜치를 묻지 않고 AI가 새 브랜치와 PR을 만듦 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7700908737)
22) [AI가 옮겨 쓴 지침 두 개가 서로 달라 한쪽만 따름 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7701164619)
23) [AI가 커밋 본문 규칙을 한 문서만 보고 씀 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7704611198)
24) [시간 초과로 버린 연결에 다음 검증을 넣어 90초 멈춤 (12/14, 6단계 Lean MCP)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7705291322)
25) [AI가 시험 통과로 끝났다고 본 코드에서 리뷰가 결함을 찾음 (12/15, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7734421656)
26) [점검하다 서버를 인터넷에 올리는 쪽으로 계획을 고침 (12/15, 6·7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7735650437)
27) [윈도우에서 묶은 코드의 줄바꿈 때문에 서버 설치 스크립트가 멈춤 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7844571807)
28) [올린 서버가 대화 DB를 서버에 저장하게 만듦 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7846916118)
29) [「다 가면」을 몇 명 이상으로 저장할지 정할 수 없음 (12/19, 확장 기능)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7848194070)
30) [비교할 말을 늘리다가 금액 보류 안내 두 곳이 바뀜 (12/19, 확장 기능)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7848194382)
31) [시험은 다 통과했는데 실제 Claude Code에서는 조건이 빠진 판정이 나옴 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092449)
32) [코드를 고쳤는데 고치기 전 프로그램이 계속 돎 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092587)

### 나. AI 활용 과정과 AI 표준 기술 ([#81](https://github.com/lumos0107/AI_Final_Project/issues/81))

1) [Agent Skill](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7631885960) (12/12)
2) [서브에이전트 (Claude Code의 Agent 도구)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215136) (12/12)
3) [LLM 구조화 출력 (JSON Schema)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215399) (12/12)
4) [Claude Code hook](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215852) (12/12)
5) [Lean 4 (LLM이 세운 식과 계산 결론의 검증)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215647) (12/12)
6) [Claude Code CLI를 앱의 LLM으로 (`claude -p`, 구조화 출력)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674440859) (12/13)
7) [피그마 MCP (Figma 공식 MCP 서버)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674441105) (12/13)
8) [MCP (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674441299) (12/13)
9) [Agent Skill (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7701164944) (12/14)
10) [Claude Code 플러그인](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284404) (12/20)
11) [MCP (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284576) (12/20)
12) [Agent Skill (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284736) (12/20)

### 다. 주간 회고 ([#43](https://github.com/lumos0107/AI_Final_Project/issues/43))

1) [1주차 (11/24\~11/29, 데일리 #22)](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035195)
2) [2주차 (11/30\~12/4, 데일리 #25)](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035829)
3) [3주차 (12/5\~12/9, 데일리 #34)](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7588899419)

### 라. 데일리 스크럼

| 이슈 | 날짜 |
|---|---|
| [#22](https://github.com/lumos0107/AI_Final_Project/issues/22) | [11/24](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7124755271), [11/25](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7182462364), [11/26](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7195406464), [11/27](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7220375755), [11/28](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7243812230), [11/29](https://github.com/lumos0107/AI_Final_Project/issues/22#issuecomment-7255985763) |
| [#25](https://github.com/lumos0107/AI_Final_Project/issues/25) | [11/30](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7281407118), [12/1](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7313751604), [12/2](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7360991913), [12/3](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7384877387), [12/3](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7385114078), [12/4](https://github.com/lumos0107/AI_Final_Project/issues/25#issuecomment-7414373148) |
| [#34](https://github.com/lumos0107/AI_Final_Project/issues/34) | [12/5](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7439543019), [12/6](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7457538966), [12/7](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7480907903), [12/8](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7517629297), [12/9](https://github.com/lumos0107/AI_Final_Project/issues/34#issuecomment-7554624260) |
| [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) | [12/10](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7588977129), [12/11](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7631917616), [12/12](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7646174268), [12/13](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7673929127), [12/14](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7705369212), [12/15](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7739966473), [12/16](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7773850307), [12/17](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7807012066), [12/18](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7848309651), [12/19](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7870125797), [12/20](https://github.com/lumos0107/AI_Final_Project/issues/65#issuecomment-7887636490) |

### 마. 논의와 결정 댓글

300자가 넘는 댓글입니다.

| 이슈·PR | 날짜 | 내용 |
|---|---|---|
| [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) | 11/24 | [23일 회의에서 이야기한 아이디어 5(누구나 쓰는 개인화 AI 비서, #19)를 바탕으로 같은 방식(AI 심…](https://github.com/lumos0107/AI_Final_Project/issues/5#issuecomment-7106687885) |
| [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) | 11/24 | [재리뷰 반영했어. 출처 다시 열어서 확인했고 네 말 다 맞았어.](https://github.com/lumos0107/AI_Final_Project/pull/19#issuecomment-7125813434) |
| [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) | 11/24 | [말한 대로 PR 본문 고쳤어.](https://github.com/lumos0107/AI_Final_Project/pull/19#issuecomment-7125955575) |
| [#23](https://github.com/lumos0107/AI_Final_Project/issues/23) | 11/25 | [세 가지에 대해 생각해 봤어요.](https://github.com/lumos0107/AI_Final_Project/issues/23#issuecomment-7137067751) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/26 | [앱 기능 분리 방향에서 후보 6개를 만들고, 비슷한 사례를 네 관점(처음 조사, 상용 제품·스타트업, 연구·…](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7195377184) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/27 | [앱 기능 분리 방향에서 후보를 하나 더 냈어요. 비슷한 사례를 같은 네 관점(처음 조사, 상용 제품·스타트업…](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7198996885) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/27 | [11/27 회의 정리](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7220238571) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/29 | [벤치마크 후보 다시 정리](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7243785657) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/29 | [찾은 사례들을 원문과 공식 문서로 하나씩 확인했어요. 결론부터 쓰고, 근거는 아래에 붙였어요.](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7255910939) |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | 11/30 | [11/30에 후보 6개를 다시 모아 평가하고, 그중 "너 가면 가지"를 넓혀 지금 주제로 정한 과정을 정리했…](https://github.com/lumos0107/AI_Final_Project/issues/24#issuecomment-7281239706) |
| [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) | 12/4 | [파트 B 제안: 요청의 종류와 맞출 것 (12/4)](https://github.com/lumos0107/AI_Final_Project/issues/32#issuecomment-7414372765) |
| [#51](https://github.com/lumos0107/AI_Final_Project/pull/51) | 12/9 | [확인했습니다. 옮긴 문서는 링크만 바뀌고 내용은 같고, 확정과 MCP 변경도 본문에 적힌 대로입니다. MT …](https://github.com/lumos0107/AI_Final_Project/pull/51#issuecomment-7546101808) |
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | 12/10 | [저장과 관리 방법 제안: JSON + 실행할 때 메모리 SQLite](https://github.com/lumos0107/AI_Final_Project/pull/61#issuecomment-7580752005) |
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | 12/10 | [남겨 준 의견에 답합니다. 문서는 12/10 대면 회의에서 정한 구조(대화마다 DB에 저장하고 이어 붙이기)…](https://github.com/lumos0107/AI_Final_Project/pull/61#issuecomment-7587986529) |
| [#85](https://github.com/lumos0107/AI_Final_Project/pull/85) | 12/13 | [꼼꼼하게 돌려 보고 남겨 주셔서 고마워요! 말씀해 주신 것 하나씩 커밋으로 나눠서 고쳤어요. 모두 가짜 홈과…](https://github.com/lumos0107/AI_Final_Project/pull/85#issuecomment-7670529607) |
| [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) | 12/13 | [꼼꼼하게 돌려 봐 줘서 고마워요! 하나씩 커밋으로 나눠서 고쳤고, 고치기 전에 시험이 실패하는 걸 먼저 본 …](https://github.com/lumos0107/AI_Final_Project/pull/89#issuecomment-7670530878) |
| [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) | 12/13 | [리뷰 고마워요! 고친 4단계를 먼저 합치고(`3a323ad`), 말씀해 준 것 여섯 개를 하나씩 고쳤어요. …](https://github.com/lumos0107/AI_Final_Project/pull/90#issuecomment-7670531893) |
| [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) | 12/20 | [README 최종본 읽어봤습니다. 9장과 12장은 상세 기록을 접어 둬서 필요한 근거만 찾아보기 좋았습니다.…](https://github.com/lumos0107/AI_Final_Project/pull/129#issuecomment-7886264271) |
| [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) | 12/20 | [리뷰에서 적어 준 네 가지를 고쳤습니다.](https://github.com/lumos0107/AI_Final_Project/pull/128#issuecomment-7886419047) |

## 8. 리뷰

| PR | 쓴 사람 | 결과 | 줄 댓글 |
|---|---|---|---|
| [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) | lumos0107 | 승인 | 0 |
| [#4](https://github.com/lumos0107/AI_Final_Project/pull/4) | lumos0107 | 승인 | 0 |
| [#8](https://github.com/lumos0107/AI_Final_Project/pull/8) | lumos0107 | 승인 | 0 |
| [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) | lumos0107 | 승인 | 0 |
| [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) | lumos0107 | 승인 | 5 |
| [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) | lumos0107 | 의견 | 4 |
| [#41](https://github.com/lumos0107/AI_Final_Project/pull/41) | lumos0107 | 의견 | 8 |
| [#51](https://github.com/lumos0107/AI_Final_Project/pull/51) | lumos0107 | 승인 | 0 |
| [#53](https://github.com/lumos0107/AI_Final_Project/pull/53) | lumos0107 | 승인 | 2 |
| [#62](https://github.com/lumos0107/AI_Final_Project/pull/62) | lumos0107 | 의견, 승인 | 2 |
| [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) | lumos0107 | 의견, 승인 | 1 |
| [#64](https://github.com/lumos0107/AI_Final_Project/pull/64) | lumos0107 | 의견, 승인 | 6 |
| [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) | lumos0107 | 변경 요청, 승인 | 7 |
| [#87](https://github.com/lumos0107/AI_Final_Project/pull/87) | lumos0107 | 변경 요청, 승인 | 6 |
| [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) | lumos0107 | 변경 요청, 승인 | 5 |
| [#93](https://github.com/lumos0107/AI_Final_Project/pull/93) | lumos0107 | 승인 | 7 |
| [#94](https://github.com/lumos0107/AI_Final_Project/pull/94) | lumos0107 | 변경 요청, 승인 | 5 |
| [#100](https://github.com/lumos0107/AI_Final_Project/pull/100) | lumos0107 | 승인 | 0 |
| [#101](https://github.com/lumos0107/AI_Final_Project/pull/101) | lumos0107 | 승인 | 0 |
| [#102](https://github.com/lumos0107/AI_Final_Project/pull/102) | lumos0107 | 승인 | 0 |
| [#103](https://github.com/lumos0107/AI_Final_Project/pull/103) | lumos0107 | 승인 | 0 |
| [#104](https://github.com/lumos0107/AI_Final_Project/pull/104) | lumos0107 | 승인 | 0 |
| [#109](https://github.com/lumos0107/AI_Final_Project/pull/109) | lumos0107 | 의견, 승인 | 0 |
| [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) | lumos0107 | 승인 | 0 |
| [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) | lumos0107 | 승인 | 0 |
| [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) | lumos0107 | 승인 | 0 |
| [#113](https://github.com/lumos0107/AI_Final_Project/pull/113) | lumos0107 | 승인 | 0 |
| [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) | lumos0107 | 승인 | 0 |
| [#115](https://github.com/lumos0107/AI_Final_Project/pull/115) | lumos0107 | 승인 | 0 |
| [#116](https://github.com/lumos0107/AI_Final_Project/pull/116) | lumos0107 | 승인 | 0 |
| [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) | lumos0107 | 승인 | 0 |
| [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) | lumos0107 | 승인 | 0 |
| [#122](https://github.com/lumos0107/AI_Final_Project/pull/122) | lumos0107 | 승인 | 0 |
| [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) | lumos0107 | 승인 | 0 |
| [#127](https://github.com/lumos0107/AI_Final_Project/pull/127) | lumos0107 | 승인 | 0 |
| [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) | lumos0107 | 승인 | 0 |
| [#130](https://github.com/lumos0107/AI_Final_Project/pull/130) | lumos0107 | 승인 | 0 |
| [#132](https://github.com/lumos0107/AI_Final_Project/pull/132) | lumos0107 | 승인 | 0 |
| [#134](https://github.com/lumos0107/AI_Final_Project/pull/134) | lumos0107 | 승인 | 0 |
