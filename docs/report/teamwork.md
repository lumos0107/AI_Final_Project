# 협업과 회고

주제를 정하고, 나누고, 함께 만든 과정입니다. 날마다 한 일은 [진행 달력](../collaboration/04_calendar.md)에 있습니다.

## 1. 주제를 정한 과정

| 날짜 | 한 일 | 기록 |
|---|---|---|
| 11/17\~11/24 | 후보 아이디어를 내고 공지 기준으로 블라인드 채점 | [아이디어 문서](../../docs/ideation/), [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) |
| 11/25\~11/29 | 방향을 다시 잡고 후보를 더 냄, 비슷한 사례 조사 | [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) |
| 11/30 | 후보 6개를 다시 평가하고 "너 가면 가지"를 넓혀 주제 확정 | [주제 결정](../../docs/ideation/05_decision.md) |
| 12/1\~12/4 | 단계를 나눠 조사, 3·4단계를 해 봄 | [파트 A 조사](../../docs/research/part_a/), [파트 B 조사](../../docs/research/part_b/), [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) |
| 12/9 | 대화를 저장하고 처리하는 방법을 정함 | [대화 데이터의 형식과 관리 방법](../../docs/design/02_data_model.md) |
| 12/11\~12/12 | 개발을 멈추고 PRD와 Todo를 새로 씀. LLM 세션도 대화로 넣음 | [#79](https://github.com/lumos0107/AI_Final_Project/issues/79), [PRD](../../docs/plan/prd.md), [Todo](../../docs/plan/todo.md) |

## 2. 협업 방식

| 항목 | 한 것 | 문서 |
|---|---|---|
| 그라운드 룰 | 연락은 디스코드, 카카오톡, 전화. 회의는 필요할 때 열고, 지각과 불참은 벌금 1만 원. 리뷰 요청은 24시간 안에 답함 | [CONTRIBUTING.md](../../CONTRIBUTING.md) 4장, 9장 가. |
| 목표와 범위 | MVP 아홉 가지, 만들지 않는 것, 확장 방안 | [PRD](../../docs/plan/prd.md) 4장, 5장, 11장 |
| 역할 분담과 결정 | 1\~3단계 lumos0107, 4\~5단계 lgosoup, 6\~7단계 같이. 두 사람이라 결정권자를 따로 두지 않고, 갈리면 회의에서 목표 기준으로 정함 | [역할 분담](../../docs/design/01_roles.md), [Todo 단계별 담당](../../docs/plan/todo.md#단계별-담당), [CONTRIBUTING.md](../../CONTRIBUTING.md) 9장 나. |
| 코드 컨벤션과 린트 | 이름 규칙, ruff 형식·검사를 CI에서 자동으로 | [CONTRIBUTING.md](../../CONTRIBUTING.md) 9장 마., [check.yml](../../.github/workflows/check.yml), [AGENTS.md](../../AGENTS.md) |
| 브랜치 전략과 PR 규칙 | `종류/이슈번호-설명` 브랜치, `종류: 무엇을 (#이슈)` 커밋, PR 양식, 상대 승인 뒤 merge commit, main 보호 | [CONTRIBUTING.md](../../CONTRIBUTING.md) 1\~4장, [PR 양식](../../.github/pull_request_template.md), [깃 구성](../../docs/collaboration/01_git_setup.md) |
| 태스크 보드 | 11/24까지 GitHub Projects 보드를 쓰고, 그 뒤로는 이슈·PR·마일스톤이 보드 역할. 끝난 뒤 달력으로 정리 | [작업 보드](../../docs/collaboration/03_project_board.md), [진행 달력](../../docs/collaboration/04_calendar.md) |
| 데일리 스탠드업 | 주차별 데일리 스크럼 이슈에 어제 한 일, 오늘 할 일, 막힌 점 | [#22](https://github.com/lumos0107/AI_Final_Project/issues/22), [#25](https://github.com/lumos0107/AI_Final_Project/issues/25), [#34](https://github.com/lumos0107/AI_Final_Project/issues/34), [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) |
| 코드 리뷰 | 기능 PR은 브랜치를 받아 직접 돌려 보고 줄 댓글로 근거를 남김. 승인 없이 합친 PR 9개는 사후에 정리하고 main 보호를 다시 켬 | [CONTRIBUTING.md](../../CONTRIBUTING.md) 4장, [#80 승인 없이 합친 PR](challenges.md#r-7674462116) |
| 도움 요청 | 혼자 1시간 넘게 막히면 바로 요청 | [CONTRIBUTING.md](../../CONTRIBUTING.md) 9장 다. |
| 주간 회고 | KPT(유지, 문제, 시도)로 주마다 정리하고 다음 주에 바꾼 것을 적음 | [#43](https://github.com/lumos0107/AI_Final_Project/issues/43) |
| 의사결정 기록 | 결정은 이슈와 문서에 날짜와 까닭을 남김 | [#5](https://github.com/lumos0107/AI_Final_Project/issues/5), [#79](https://github.com/lumos0107/AI_Final_Project/issues/79), [PRD 9장](../../docs/plan/prd.md#9-결정하거나-조사해야-할-것-열린-질문), [주제 결정](../../docs/ideation/05_decision.md) |

## 3. 일정

| 마일스톤 | 기간 | 한 일 |
|---|---|---|
| 1주차: 주제 확정과 설계 | 11/19\~11/25 | 협업 규칙, 아이디어와 블라인드 채점, 작업 보드 |
| 2주차: 핵심 기능 | 11/26\~12/2 | 주제 확정(11/30), 역할 분담, 파트별 조사 |
| 3주차: 확장과 테스트 | 12/3\~12/9 | 팀 운영 규칙, PRD·Todo, 대화 데이터 설계 |
| 4주차: 측정과 다듬기 | 12/10\~12/16 | PRD·Todo 새로 씀, 1\~6단계 개발, 7단계 점검 시작 |
| 마감 주: 버그만 고침 | 12/17\~12/20 | 7단계 완성 기준, 실제 모델 확인과 고침, Lean 검증 서버, 플러그인 |

## 4. 회고

주마다 KPT(유지할 것, 문제, 시도할 것)로 [#43](https://github.com/lumos0107/AI_Final_Project/issues/43)에 정리했습니다. 전체를 돌아보면 이렇습니다.

| | 내용 |
|---|---|
| 유지할 것 | 리뷰할 때 글만 읽지 않고 브랜치를 받아 돌려 봄. 서로의 PR에서 시험이 놓친 문제를 여러 번 찾음 |
| 유지할 것 | AI가 틀린 것을 그때그때 이슈에 남김. 같은 실수를 hook, Skill, 시험으로 막을 수 있었음 |
| 문제 | 주제가 11/30에 정해지고 설계 문서가 맞춰지기 전에 개발을 시작해, PR 10개를 닫고 다시 만듦. 커밋이 12/12\~12/13에 몰림 |
| 문제 | 실제 모델로 해 본 것이 12/19로 늦음. 시험이 모두 통과해 끝난 줄 알았던 문제가 이때 나옴 |
| 문제 | 12/9\~12/12에 승인 없이 PR 9개를 합침. main 보호를 다시 켜고 12/13부터는 모두 승인을 받음 |
| 다음에 시도할 것 | 서로 주고받을 데이터 모양을 먼저 정하고 나눔. 실제 모델로 작은 대화 하나를 첫 주에 끝까지 돌려 봄 |

주차별 기록:

1) [1주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035195)
2) [2주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035829)
3) [3주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7588899419)
4) [4주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7868833063)
5) [마감 주](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7886723202)
