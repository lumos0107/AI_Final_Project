# AI 활용 과정

어떤 AI 도구를 어디에, 어떻게 썼는지 모은 문서입니다. 기술 하나는 [이슈 #81](https://github.com/lumos0107/AI_Final_Project/issues/81)의 댓글 하나이고, 같은 기술을 나중에 더 쓴 것은 "(추가)" 댓글로 이어 적었습니다. 댓글마다 어떤 기술인지, 어떻게 썼는지, 관련 PR을 적었습니다.

AI와 함께 만든 커밋은 끝에 `Co-Authored-By:` 줄을 붙이고, 커밋 본문의 "AI·사람" 줄에 쓴 도구와 맡긴 일, 사람이 한 일을 적었습니다([CONTRIBUTING.md](../../CONTRIBUTING.md) 3장).

## 1. 결과물에 쓴 AI 기술

| 기술 | 어떻게 썼나 | 기록 |
|---|---|---|
| MCP (Model Context Protocol, AI 표준) | 대화 명제 분석 MCP 서버(도구 9개). 서버는 LLM을 부르지 않고, 연결한 AI 앱의 에이전트가 읽은 JSON을 검사하고 기록함. Lean 검증만 하는 MCP 서버(`verify_lean`)를 따로 올리고, Lean 실행은 Lean용 MCP 서버 lean-lsp-mcp에 맡김 | [MCP (추가) 12/13](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674441299), [MCP (추가) 12/19](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284576) |
| Agent Skill (AI 표준) | 결과물 Skill `dialogue-propositions`: AI 앱이 MCP 도구를 언제, 어떤 순서로 부를지. 설치 확인 Skill `setup` | [Agent Skill 12/11](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7631885960), [Agent Skill (추가) 12/19](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284736) |
| Claude Code 플러그인 | MCP 서버 등록과 Skill 두 개를 두 줄로 함께 설치 | [Claude Code 플러그인](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284404) |
| Claude Code CLI를 앱의 LLM으로 | 데스크톱 앱의 메시지 읽기와 식 세우기를 이 PC에 로그인한 Claude Code(`claude -p`)에 맡김. 앱은 API 키를 다루지 않음 | [12/13](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674440859), [(추가) 12/19](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869058204) |
| LLM 구조화 출력 (JSON Schema) | 메시지 읽기와 요청의 식 세우기를 정해 둔 JSON 형식으로만 받음. 그 뒤는 모두 코드 규칙 | [LLM 구조화 출력](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215399) |
| Lean 4 | LLM이 세운 식과 명제 계산의 결론을 검증. 틀린 목표는 반례로 보임 | [Lean 4](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215647) |
| 피그마 MCP | 앱 화면 시안을 그리고 디자인 토큰을 뽑아 앱 CSS로 옮김 | [피그마 MCP](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674441105) |

## 2. 개발 과정에 쓴 AI 기술

| 기술 | 어떻게 썼나 | 기록 |
|---|---|---|
| Agent Skill (개발용) | 세션 로그 점검(`dev-session-log-review`), AI에 대한 분노 신호 점검(`dev-anger-check`), 단계 브랜치 점검(`dev-stage-check`), 지침끼리 어긋나는 곳 찾기(`dev-rule-conflict-check`). 공개 Skill(property-based-testing 등)도 씀 | [Agent Skill (추가) 12/13](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273789), [Agent Skill (추가) 12/14](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7701164944) |
| Claude Code hook | 옛 계획 문서를 열지 못하게 막기, 사용자 메시지의 분노 신호 알리기, 공개 글에 개인 정보나 주소가 들어가지 않게 막기 | [hook](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215852), [hook (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273948) |
| 서브에이전트 | 주제 후보의 블라인드 채점, 리뷰 도구 에이전트(시험 빈틈, 조용히 실패를 숨기는 코드 찾기) | [서브에이전트](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215136), [(추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273636) |
| MCP (개발용) | GitHub MCP로 PR 바뀐 파일 읽기, mcp-solver(SAT 풀이기)로 데모 판정을 따로 계산해 맞대기, Playwright MCP로 화면 확인 | [MCP](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273020) |
| Codex 읽기 전용 검토 | 코드를 쓰지 않은 AI가 저장소를 읽기만 하며 틀린 곳 찾기 | [Codex 검토](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273172) |
| AGENTS.md | 여러 코드 AI가 함께 읽는 저장소 작업 규칙 | [AGENTS.md](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273318) |
| Orca | 코드 AI 여러 개를 git worktree에서 나눠 돌리고 작업 상태를 봄 | [Orca](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273481) |
| 웹후크 | GitHub 저장소 알림과 팀 디스코드 알림 | [웹후크](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667807806) |

## 3. AI가 틀렸을 때

AI가 틀린 코드나 판단을 사람이 바로잡은 일은 [도전과 해결](challenges.md)에 모았습니다. 이슈와 PR에는 `ai-mistake` 라벨을 붙였습니다.
