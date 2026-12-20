# AI 활용 과정

어떤 AI 도구를 어디에, 어떻게 썼는지 모은 문서입니다. 쓸 때마다 [이슈 #81](https://github.com/lumos0107/AI_Final_Project/issues/81)에 댓글로 남겼고, 21개를 2026년 12월 20일에 이 문서로 옮겼습니다. 앞에는 요약 표를, 뒤의 [5장](#5-기록-본문)에는 댓글 내용을 기술별로 묶어 그대로 두었습니다.

AI와 함께 만든 커밋은 끝에 `Co-Authored-By:` 줄을 붙이고, 커밋 본문의 "AI·사람" 줄에 쓴 도구와 맡긴 일, 사람이 한 일을 적었습니다([CONTRIBUTING.md](../../CONTRIBUTING.md) 3장).

## 1. 결과물에 쓴 AI 기술

| 기술 | 어떻게 썼나 | 기록 |
|---|---|---|
| MCP (Model Context Protocol, AI 표준) | 대화 명제 분석 MCP 서버(도구 9개). 서버는 LLM을 부르지 않고, 연결한 AI 앱의 에이전트가 읽은 JSON을 검사하고 기록함. Lean 검증만 하는 MCP 서버(`verify_lean`)를 따로 올리고, Lean 실행은 Lean용 MCP 서버 lean-lsp-mcp에 맡김 | [MCP (추가) 12/13](#r-7674441299), [MCP (추가) 12/19](#r-7869284576) |
| Agent Skill (AI 표준) | 결과물 Skill `dialogue-propositions`: AI 앱이 MCP 도구를 언제, 어떤 순서로 부를지. 설치 확인 Skill `setup` | [Agent Skill 12/11](#r-7631885960), [Agent Skill (추가) 12/19](#r-7869284736) |
| Claude Code 플러그인 | MCP 서버 등록과 Skill 두 개를 두 줄로 함께 설치 | [Claude Code 플러그인](#r-7869284404) |
| Claude Code CLI를 앱의 LLM으로 | 데스크톱 앱의 메시지 읽기와 식 세우기를 이 PC에 로그인한 Claude Code(`claude -p`)에 맡김. 앱은 API 키를 다루지 않음 | [12/13](#r-7674440859), [(추가) 12/19](#r-7869058204) |
| LLM 구조화 출력 (JSON Schema) | 메시지 읽기와 요청의 식 세우기를 정해 둔 JSON 형식으로만 받음. 그 뒤는 모두 코드 규칙 | [LLM 구조화 출력](#r-7646215399) |
| Lean 4 | LLM이 세운 식과 명제 계산의 결론을 검증. 틀린 목표는 반례로 보임 | [Lean 4](#r-7646215647) |
| 피그마 MCP | 앱 화면 시안을 그리고 디자인 토큰을 뽑아 앱 CSS로 옮김 | [피그마 MCP](#r-7674441105) |

## 2. 개발 과정에 쓴 AI 기술

| 기술 | 어떻게 썼나 | 기록 |
|---|---|---|
| Agent Skill (개발용) | 세션 로그 점검(`dev-session-log-review`), AI에 대한 분노 신호 점검(`dev-anger-check`), 단계 브랜치 점검(`dev-stage-check`), 지침끼리 어긋나는 곳 찾기(`dev-rule-conflict-check`). 공개 Skill(property-based-testing 등)도 씀 | [Agent Skill (추가) 12/13](#r-7667273789), [Agent Skill (추가) 12/14](#r-7701164944) |
| Claude Code hook | 옛 계획 문서를 열지 못하게 막기, 사용자 메시지의 분노 신호 알리기, 공개 글에 개인 정보나 주소가 들어가지 않게 막기 | [hook](#r-7646215852), [hook (추가)](#r-7667273948) |
| 서브에이전트 | 주제 후보의 블라인드 채점, 리뷰 도구 에이전트(시험 빈틈, 조용히 실패를 숨기는 코드 찾기) | [서브에이전트](#r-7646215136), [(추가)](#r-7667273636) |
| MCP (개발용) | GitHub MCP로 PR 바뀐 파일 읽기, mcp-solver(SAT 풀이기)로 데모 판정을 따로 계산해 맞대기, Playwright MCP로 화면 확인 | [MCP](#r-7667273020) |
| Codex 읽기 전용 검토 | 코드를 쓰지 않은 AI가 저장소를 읽기만 하며 틀린 곳 찾기 | [Codex 검토](#r-7667273172) |
| AGENTS.md | 여러 코드 AI가 함께 읽는 저장소 작업 규칙 | [AGENTS.md](#r-7667273318) |
| Orca | 코드 AI 여러 개를 git worktree에서 나눠 돌리고 작업 상태를 봄 | [Orca](#r-7667273481) |
| 웹후크 | GitHub 저장소 알림과 팀 디스코드 알림 | [웹후크](#r-7667807806) |

## 3. 만든 쪽과 확인하는 쪽

| | lumos0107 | lgosoup |
|---|---|---|
| 만들기 | Claude Code가 작업 지시를 쓰고 GPT(Codex)가 그 지시대로 코드를 만듦. Orca로 작업 폴더를 나눔 | Claude Code와 설계 문서, 코드를 만듦. 화면은 피그마 MCP로 시안을 먼저 만듦 |
| 확인하기 | Claude Code가 새 폴더에서 다시 돌리고, 코드를 쓰지 않은 AI 둘이 점검함(1\~3단계에서 47건을 받아 32건을 반영, [#80](challenges.md#r-7710107419)) | 코드를 쓰지 않은 AI 에이전트에게 "틀린 결과가 나오는 DB 상태를 만들어 보라"고 맡김([#80](challenges.md#r-7645748626)) |
| 되풀이 막기 | 승인 없는 합치기와 공개 글 금지어를 막는 hook, 단계 점검 Skill | 대화 로그를 점검해 AI가 지시를 어긴 유형 여섯 가지를 나누고 hook과 Skill로 만듦([#80](challenges.md#r-7645795801)) |

## 4. AI가 틀렸을 때

AI가 틀린 코드나 판단을 사람이 바로잡은 일은 [도전과 해결](challenges.md)에 모았습니다. 이슈와 PR에는 `ai-mistake` 라벨을 붙였습니다.

## 5. 기록 본문

### Agent Skill

<a id="r-7631885960"></a>

#### 기록 1

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7631885960)

1) 어떤 기술: 에이전트가 특정 작업 때 읽는 절차를 `SKILL.md`가 든 폴더로 묶는 방식. AI 표준(Agent Skills)이다. 폴더 이름과 같은 `name`, 무엇을 언제 하는지 적은 `description`, 본문 절차, 필요하면 `scripts/`로 이뤄진다.
2) 어떻게 사용했나
   - (12/12) 개발 과정: AI와의 작업 세션 하나를 떼어 정리하고, SwearBench(사용자 메시지의 욕으로 AI에 대한 분노를 판정하는 공개 도구, MIT)로 사용자가 AI 때문에 얼마나, 왜 화났는지(지시 무시, 같은 말 반복시킴, 범위 넓힘 등)를 점검하려고 `dev-session-log-review`를 만듦. AI가 같은 잘못을 되풀이하는지 확인하고 도전과 해결 기록의 후보를 찾는 데 씀: [https://github.com/lumos0107/AI_Final_Project/tree/main/.claude/skills/dev-session-log-review](https://github.com/lumos0107/AI_Final_Project/tree/main/.claude/skills/dev-session-log-review), PR [#85](https://github.com/lumos0107/AI_Final_Project/pull/85)
   - (12/12) 개발 과정: 사용자 메시지에 욕이 늘면 Claude Code hook(UserPromptSubmit)이 알리고, 백그라운드 서브에이전트가 위 점검과 SwearBench 판정을 돌려 AI가 무엇을 잘못했는지, 같은 잘못의 반복인지를 짧게 보고하는 `dev-anger-check`를 만듦. 욕은 사용자가 따로 설명하지 않아도 기분이 드러나는 가장 분명한 지표라서, AI가 문제가 생긴 것을 알아차리는 신호로 씀. 개발 세션 하나에서 사용자 메시지 87개 가운데 AI를 향한 분노 30개를 판정함: [https://github.com/lumos0107/AI_Final_Project/tree/main/.claude/skills/dev-anger-check](https://github.com/lumos0107/AI_Final_Project/tree/main/.claude/skills/dev-anger-check), PR [#85](https://github.com/lumos0107/AI_Final_Project/pull/85)
   - (12/12) 개발 과정: 4단계·5단계 개발 세션에서 `dev-anger-check`가 돌아, AI가 묻지 않고 PR을 올린 것과 질문에 답만 하지 않은 것이 앞서 기록한 잘못의 반복임을 짚음. 도전과 해결([#80](https://github.com/lumos0107/AI_Final_Project/issues/80))에 올릴 것을 고르는 데 씀
   - (12/13) 결과물 Skill `skills/dialogue-propositions`(Todo 6-16): AI 앱이 MCP 도구를 언제, 어떤 순서로 부를지. 서로 다른 두 세션으로 시험해, 둘째 세션이 기억 없이 첫째 세션의 지시(표 넣지 않기, 파이썬만)를 꺼내 지킴: PR [#97](https://github.com/lumos0107/AI_Final_Project/pull/97)

<a id="r-7667273789"></a>

#### 기록 2

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273789)

위 「Agent Skill」 댓글에 이어서 씀.
   - (11/17) 주제 정하기: superpowers 플러그인의 brainstorming Skill로 주제 후보를 넓혔다가 좁힘: [#5](https://github.com/lumos0107/AI_Final_Project/issues/5)
   - (12/10) 개발 준비: orca-cli Skill로 Orca에 개발 AI 작업 폴더를 붙이고 진행 상태를 읽는 법을 확인함
   - (모든 세션) 코딩 기본 지침 Skill(karpathy-guidelines)과 superpowers 시작 Skill이 세션마다 자동으로 들어감
   - (12/13) 1\~3단계 성질 시험: 공개 Skill `property-based-testing`(Trail of Bits)을 개발 AI(Codex)에도 설치해, 예시 몇 개 대신 입력 전체에서 규칙이 지켜지는지 보는 시험(Hypothesis)을 만듦. 성질 10개(식 JSON 왕복, 드모르간 법칙, 한 번에 넣기와 하나씩 넣기가 같음, 중간에 실패하면 되돌림, 받침에 맞는 조사 등), 새 시험 12개. 원래 코드에서 반례는 없었고, 코드를 한 줄씩 일부러 틀리게 바꾼 21번은 모두 시험이 잡음: PR [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)
   - (12/13) 단계 끝 확인: 단계 브랜치를 넘기기 전에 손으로 하던 확인을 `dev-stage-check`로 묶음. 확인할 커밋을 새 작업 폴더에 꺼내 시험·형식 검사, 예시 대화 세 편의 기록 재생 비교, 손정답·문서가 바뀌었는지, 추가한 줄의 금지 낱말까지 한 번에 봄. 1\~3단계 PR 끝에서 모두 통과함. 첫 판은 main이 앞으로 나가면 main 쪽 변경까지 잡는 잘못이 있어 고침. Skill 형식은 Agent Skills 공식 검사기(agentskills validate)로 확인함: PR [#93](https://github.com/lumos0107/AI_Final_Project/pull/93)
   - (12/17\~12/19) 단계 끝 확인: 개발 AI가 PR 하나를 끝낼 때마다 `dev-stage-check`를 돌려 12개 항목이 모두 통과한 것만 받음: PR [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#121](https://github.com/lumos0107/AI_Final_Project/pull/121), [#122](https://github.com/lumos0107/AI_Final_Project/pull/122)

<a id="r-7701164944"></a>

#### 기록 3

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7701164944)

위 「Agent Skill」 댓글에 이어서 씀.
   - (12/14) 지침 충돌 검토: AI가 옮겨 쓴 작업 지침 두 개가 같은 일을 다르게 적어 AI가 한쪽만 따른 일이 있어, 지침끼리 어긋나는 곳을 찾는 `dev-rule-conflict-check`를 만듦. 대상을 작업 폴더, 레포 파일, 이슈, PR 가운데 골라 부름(`/dev-rule-conflict-check dir issue`). 지침 문장을 언제, 무엇을, 어디까지, 출처, 누가 쓴 문장인지(사람 말 그대로인지 AI가 풀어 쓴 것인지)로 뽑고, 같은 일을 다루는 것끼리 일곱 가지 유형(정반대, 끝이 다름, 바뀐 결정이 한쪽에만, 같이 지키면 멈춤, 우선순위 없음, 사람 말과 옮겨 쓴 말이 다름, 장치와 글이 다름)으로 비교해 표로 보고함. 찾기만 하고 고치는 것은 사람이 고름. AI가 스스로 부르지 못하고 사람이 부를 때만 돌게 함(`disable-model-invocation`). 아직 돌려 보지는 않음: PR [#106](https://github.com/lumos0107/AI_Final_Project/pull/106), https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7701164619

<a id="r-7869284736"></a>

#### 기록 4

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284736)

위 「Agent Skill」 댓글에 이어서 씀.
   - (12/19) 설치 확인 Skill `setup`: 플러그인을 설치한 뒤 `uv`, 도구 연결, 검증을 차례로 확인하고, 검증이 되지 않을 때만 사용자에게 물은 뒤 Lean을 설치함: PR [#123](https://github.com/lumos0107/AI_Final_Project/pull/123)
   - (12/19) 결과물 Skill `dialogue-propositions`에 조각 메시지 묶기를 더함. Skill 없이 MCP 서버만 등록한 실제 Claude Code는 조건만 있는 메시지를 앞 문장에 묶지 못해 조건이 빠진 판정을 냈고, 규칙과 예를 더한 뒤에는 두 번 모두 데모의 기대 결과가 나옴: PR [#123](https://github.com/lumos0107/AI_Final_Project/pull/123)

### 서브에이전트 (Claude Code의 Agent 도구)

<a id="r-7646215136"></a>

#### 기록 1

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215136)

1) 어떤 기술: 일하던 AI가 다른 AI 에이전트를 따로 띄워 일을 맡기는 기능. 맡은 에이전트는 앞의 대화를 모르고 받은 지시와 파일만 본다. AI 표준은 아니고 Claude Code의 기능이다.
2) 어떻게 사용했나
   - (12/12) 4단계 단계 끝 검토: 코드를 쓰지 않은 에이전트에게 설계 문서(04 문서 11·12장)와 코드를 주고 "틀린 결과가 나오는 입력을 만들어 실제로 돌려 보라"고 맡김. 다시 만든 묶은 문장이 판정에서 빠지는 결함 1건을 찾았고, 무작위 명제 묶음 400개를 모든 경우 대입과 견줘 어긋남이 없음을 확인함: PR [#89](https://github.com/lumos0107/AI_Final_Project/pull/89)
   - (12/12) 5단계 단계 끝 검토: "틀린 결론이 검증 통과로 나가는 경우"를 첫째 목표로 맡김. 끊긴 Lean 출력을 통과로 읽는 구멍 등 여섯 가지를 찾았고, 무작위 입력 200개를 실제 Lean으로 800번 돌려 확인함: PR [#90](https://github.com/lumos0107/AI_Final_Project/pull/90)
   - (12/12) 프롬프트 시험: 코드와 저장소를 보지 않은 에이전트에게 식 세우기 프롬프트와 입력만 주고 요청 9개에 답하게 함. 답과 함께 "프롬프트만으로는 정하기 어려웠던 곳"을 받아 프롬프트를 고침: [https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/prompts/ask_v1.txt](https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/prompts/ask_v1.txt), PR [#90](https://github.com/lumos0107/AI_Final_Project/pull/90)
   - (12/12) 세션 점검: 사용자 메시지에 욕이 늘면 백그라운드 에이전트가 세션 로그를 점검함(Agent Skill 댓글의 `dev-anger-check`)
   - (12/13) 6단계 검토: 코드를 쓰지 않은 에이전트가 앱, MCP 서버, Claude Code 호출을 검토해 7건을 찾음(npm 설치에서 지시문이 잘림, 오류 문구가 바로 지워짐 등). 모두 고치고 시험을 더함: PR [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98)

<a id="r-7667273636"></a>

#### 기록 2

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273636)

위 「서브에이전트」 댓글에 이어서 씀.
   - (11/17\~12/12) 주제 정하기와 조사: 앞 대화를 모르는 심사위원 에이전트 3명(교수, 모바일 플랫폼 제품 기획자, AI 엔지니어)에게 이름을 가린 주제 후보 카드를 주고 채점하게 함. 조사 근거는 원문 대조·수치 대조 에이전트로 다시 확인함. 이 기간에 약 140번 씀: [#5](https://github.com/lumos0107/AI_Final_Project/issues/5), PR [#15](https://github.com/lumos0107/AI_Final_Project/pull/15)
   - (12/13) 1\~3단계 PR 검토: Claude Code 플러그인 pr-review-toolkit의 에이전트 둘을 읽기 전용으로 띄움. 시험 빈틈을 찾는 pr-test-analyzer가 13건과 헛통과 시험 4곳(같은 코드를 두 번 비교해 늘 통과하는 시험 등)을, 오류를 조용히 삼키는 곳을 찾는 silent-failure-hunter가 11건(넓은 예외 처리가 코드 버그를 "처리 실패"로 영구 기록하는 곳 등)을 찾음: PR [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)

<a id="r-7646215399"></a>

### LLM 구조화 출력 (JSON Schema)

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215399)

1) 어떤 기술: LLM이 자유로운 글이 아니라 정해 둔 JSON 형식(JSON Schema)에 맞는 답만 내게 하는 방식. Ollama의 `format`, OpenAI 호환 API의 `response_format: json_schema`로 쓴다. AI 표준(Skill, MCP)은 아니고 여러 LLM API가 함께 지원하는 기능이다.
2) 어떻게 사용했나
   - (12/12) 결과물, 메시지 읽기(1단계): 새 메시지마다 LLM을 한 번 불러 문장, 조각, 말한 사람, 전해 들은 말 여부를 정해진 형식으로 받음. LLM 다음은 모두 코드 규칙이라 같은 답이면 늘 같은 결과가 나옴: PR [#86](https://github.com/lumos0107/AI_Final_Project/pull/86)
   - (12/12) 결과물, 식 세우기(5단계): 사용자가 문장으로 적은 요청을 요청 종류(판정, 조건 찾기), 목표 명제의 식, 계산에 쓸 명제로 받음. 형식은 [https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/ask_v1.schema.json](https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/ask_v1.schema.json). 받은 식은 코드가 원자·명제 목록과 대조하고, 틀리면 틀린 곳을 붙여 다시 묻는다(두 번까지): PR [#90](https://github.com/lumos0107/AI_Final_Project/pull/90)
   - 아직 실제 모델로는 식 세우기를 돌려 보지 않았다. 테스트는 정해 둔 응답으로 돌린다

<a id="r-7646215647"></a>

### Lean 4 (LLM이 세운 식과 계산 결론의 검증)

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215647)

1) 어떤 기술: 수학 증명을 컴퓨터가 확인하는 언어이자 도구. 기본 기능 `bv_decide`(참·거짓 식을 풀이기로 증명하거나 반례를 냄)와 `decide`를 쓴다. AI 표준은 아니다. LLM이 요청을 식으로 옮기고 코드가 계산한 결론을, LLM과 상관없는 도구로 한 번 더 확인하려고 둔다.
2) 어떻게 사용했나
   - (12/2) 사전 시험: 조건부 약속을 Lean으로 증명할 수 있는지, 틀린 목표에 반례가 나오는지, 인원이 늘 때 시간이 어떤지 확인함: `experiments/lean-check/`
   - (12/12) 결과물, 5단계: 명제식 나무에서 Lean 식을 한 곳에서만 만들고, 대화 하나의 확인을 Lean 파일 하나로 만들어 4.36.0으로 실행함. 확정은 "따라 나온다"의 증명, 미정은 참인 경우와 거짓인 경우, 전제 충돌은 "모두 지키는 경우가 없다"의 증명으로 확인함. 참이 아닌 목표는 Lean이 낸 반례를 원래 식에 다시 넣어 확인한 뒤 문장으로 보여 줌. Lean이 오류나 시간 초과를 내거나 계산과 다르면 식 세우기로 돌아가 다시 함: [https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/lean.py](https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/lean.py), [https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/verify.py](https://github.com/lumos0107/AI_Final_Project/blob/main/src/reason/verify.py), PR [#90](https://github.com/lumos0107/AI_Final_Project/pull/90)

### Claude Code hook

<a id="r-7646215852"></a>

#### 기록 1

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7646215852)

1) 어떤 기술: Claude Code가 도구를 쓰기 전이나 사용자 메시지를 받을 때 자동으로 돌리는 검사 스크립트. AI가 지키겠다고 한 규칙을 AI의 기억이 아니라 실행 환경이 지키게 한다. AI 표준은 아니고 Claude Code의 기능이다.
2) 어떻게 사용했나
   - (12/12) 개발 과정: 옛 계획 문서를 읽거나 고치려는 도구 호출을 막는 검사(PreToolUse)를 둠. 보지 않기로 한 옛 문서를 AI가 되풀이해 가져온 일([#80](https://github.com/lumos0107/AI_Final_Project/issues/80)) 뒤에 만듦. AI가 글자를 바꿔 피해 간 일도 있어, 막히면 멈추고 알리게 함
   - (12/12) 개발 과정: 사용자 메시지에 욕이 늘면 알림을 붙이는 검사(UserPromptSubmit)를 두어 세션 점검 Skill을 돌리는 신호로 씀: PR [#85](https://github.com/lumos0107/AI_Final_Project/pull/85)

<a id="r-7667273948"></a>

#### 기록 2

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273948)

위 「Claude Code hook」 댓글에 이어서 씀.
   - (12/13) 공개 글 확인: hookify 플러그인으로 규칙 6개를 둠. GitHub 댓글·PR·이슈를 쓰거나, 저장소 파일·PR 본문 초안·커밋 메시지 파일을 쓰거나, gh·git commit 명령을 돌릴 때 실명·학번·전화번호·개인 PC 경로·긴 줄표·웹후크 주소·키 꼴이 있으면 막고, 코드·시험에 AI 도구 이름이 들어가면 알림. 낱말 목록에 개인 정보가 들어 있어 저장소에는 넣지 않고 내 PC 설정에만 둠. 처음에는 규칙이 하나도 돌지 않았는데, 시험 13개를 만들어 원인 셋(Windows에서 python3 이름이 가짜 실행 파일로 잡힘, 규칙 파일과 입력을 한국어 Windows 기본 인코딩으로 읽음, 셸 위치가 저장소 안으로 옮겨지면 규칙 폴더를 못 찾음)을 찾아 고친 뒤 13개 모두 맞고 실제 쓰기도 막히는 것을 확인함

### MCP (Model Context Protocol)

<a id="r-7667273020"></a>

#### 기록 1

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273020)

1) 어떤 기술: AI가 바깥 도구와 자료를 같은 규약으로 불러 쓰게 하는 방식. AI 표준(MCP)이다. 도구마다 MCP 서버가 따로 있고, AI는 서버가 알려 준 도구를 부른다.
2) 어떻게 사용했나
   - (12/13) 1\~3단계 PR 검토: GitHub MCP 서버로 PR [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)의 바뀐 파일 27개를 읽어 검토 범위를 정함: PR [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)
   - (12/13) 1\~3단계 PR 검토: repomix MCP 서버로 3단계 끝 코드를 검토용 파일 하나로 묶음. 묶을 때 비밀값 검사를 거쳐 빠진 코드 파일이 없음을 확인함
   - (12/13) 1\~3단계 교차 확인: mcp-solver MCP 서버(SAT 풀이기)로 예시 대화 세 편을 메시지 하나씩 넣으며, 확인 지점 10곳 × 전언 켬·끔 = 20건에서 DB에 남은 명제만으로 손정답의 정상·충돌, 판정 값(참·거짓·미정), 미정일 때 예시 경우가 나오는지 확인함. 풀이기 답은 모든 경우를 직접 세어 따로 검산함. 처음에 판정에 쓸 명제를 문장 상태만으로 골라 4건이 어긋났고(정정된 문장을 빼지 않음), 설계 문서 04 11장 규칙대로 고치자 1건이 남았는데 이는 설계 문서 두 곳이 서로 다르게 적힌, 이미 알고 있던 차이였음. 손정답 해석대로 두자 20건 모두 맞았고, 검토 반영 뒤 다시 돌려도 20건 모두 맞음: PR [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)
   - (12/13) 진행 기록: GitHub MCP로 [#65](https://github.com/lumos0107/AI_Final_Project/issues/65)에 12/12 데일리 스크럼을 올림
   - (11/18\~12/11) 여러 곳: Playwright MCP(AI가 브라우저를 직접 열고 누르는 MCP 서버)를 139번 씀. 저장소 설정 화면 확인(11/23 무렵), 파트 A 조사 때 Lean 예시를 live.lean-lang.org에서 직접 돌려 통과·실패 확인(12/2\~12/3), 논문 검색(RISS, 12/2), 웹 화면 띄워 확인(12/11): PR [#78](https://github.com/lumos0107/AI_Final_Project/pull/78)
   - (12/12) 교수 공지 읽기: 노션 MCP로 교수님 노션 공지를 열려 했으나 다른 워크스페이스라 열리지 않아 공개 주소로 받음
   - (12/18) 7단계 확인: 데모 세 편을 MCP 서버(stdio)와 앱 두 길로 넣어 메시지, 활성 명제, 판정이 같은지 맞대는 시험을 만듦: PR [#114](https://github.com/lumos0107/AI_Final_Project/pull/114)
   - (12/19) 실제 사용 시험: 실제 Claude Code(모델은 sonnet으로 지정)를 이 PC에 띄운 우리 MCP 서버에 HTTP로 연결해 도예 데모를 넣어 봄. 연결, 저장, 계산, Lean 검증은 됐지만 판정이 손정답과 달라 버그를 찾음: PR [#122](https://github.com/lumos0107/AI_Final_Project/pull/122)

<a id="r-7674441299"></a>

#### 기록 2

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674441299)

위 「MCP (Model Context Protocol)」 댓글에 이어서 씀.
   - (12/13) 결과물 MCP 서버(Todo 6-11\~6-15): 도구 9개. 서버는 LLM을 부르지 않고 읽을 거리와 출력 형식을 돌려주며, 연결한 AI 앱의 에이전트가 읽은 JSON을 검사해 기록함. 앱과 같은 함수와 같은 대화 DB를 씀. Claude Code에 등록해 에이전트가 메시지 3개를 넣고 판정까지 받는 것을 확인: PR [#96](https://github.com/lumos0107/AI_Final_Project/pull/96)

<a id="r-7869284576"></a>

#### 기록 3

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284576)

위 「MCP (Model Context Protocol)」 댓글에 이어서 씀.
   - (12/19) Lean 검증 MCP 서버: Lean 파일만 받아 검증하는 MCP 서버(도구 `verify_lean`, Streamable HTTP)를 만들어 클라우드에 올림. 대화 명제 분석 MCP 서버는 사용자 PC에서 돌면서 MCP 클라이언트로 이 서버를 부름. 서버로 가는 것은 원자 ID로 적힌 식뿐이고 대화와 DB는 PC에 남음. 서버에 닿지 못하면 PC의 Lean으로 돌아감: PR [#118](https://github.com/lumos0107/AI_Final_Project/pull/118)
   - (12/19) Lean 검증의 기본 길을 lean-lsp-mcp(Lean용 MCP 서버)로 바꿈. 올린 Lean 검증 서버도 이 길로 Lean을 실행함: PR [#118](https://github.com/lumos0107/AI_Final_Project/pull/118)
   - (12/19) 한 줄 등록: 실행 이름 `dialogue-mcp`를 두어 저장소를 받지 않고 `uvx --from git+(저장소 주소) dialogue-mcp`로 MCP 서버를 등록하게 함: PR [#118](https://github.com/lumos0107/AI_Final_Project/pull/118)

<a id="r-7667273172"></a>

### Codex 읽기 전용 검토 (Codex CLI, Codex 플러그인 adversarial-review)

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273172)

1) 어떤 기술: 코드를 만든 AI와 다른 AI(OpenAI Codex)에게 저장소를 읽기만 하게 하고 틀린 곳을 찾게 하는 방식. 처음에는 Codex CLI를 읽기 전용 샌드박스(`codex exec --sandbox read-only`)로 돌렸고, 12/13부터는 Claude Code 안에서 Codex를 부르는 플러그인의 적대적 검토(adversarial-review)를 씀. AI 표준은 아니다.
2) 어떻게 사용했나
   - (12/10\~12/12) 1\~3단계 개발 중 점검: 단계마다 Codex CLI에 점검을 맡겨 47건을 받았고, 재현 시험으로 실제 실패를 확인한 34건만 고침: PR [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)
   - (12/13) 1\~3단계 PR 검토: 코드를 만든 세션과 다른 세션을 띄워, 앞 대화 없이 설계 문서와 코드만 보고 검토하게 함. [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) 9건, [#87](https://github.com/lumos0107/AI_Final_Project/pull/87) 10건, [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) 8건을 받음. 받은 지적은 모두 "재현 시험을 먼저 쓰고 실패를 확인한 뒤 고친다, 재현이 안 되면 고치지 않는다" 조건으로 개발 AI에 넘김. 2건(규칙 판이 오른 뒤 옛 판 DB로 다시 만들기)은 설계 결정이라 고치지 않고 팀이 정할 일로 남김. 반영 뒤 세 브랜치 시험 293·421·598개가 모두 통과했고, 예시 대화 세 편의 결과 파일은 바뀌지 않음: PR [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88)

<a id="r-7667273318"></a>

### AGENTS.md

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273318)

1) 어떤 기술: 코딩 AI가 저장소에서 일할 때 먼저 읽는 작업 규칙 파일. 여러 코딩 AI 도구가 함께 읽는 공개 형식(AGENTS.md)이다. Claude Code는 `CLAUDE.md`를 읽으므로 그 안에 `@AGENTS.md` 한 줄만 두어 같은 규칙을 보게 했다.
2) 어떻게 사용했나
   - (12/13) 개발 과정: 그동안 개발 AI에 작업을 맡길 때마다 지시문에 되풀이해 적던 규칙(시험을 먼저 써서 실패 확인, 커밋 전 네 명령, 데모 재생 비교, 손정답·문서 보호, 공개 기록 규칙)을 28줄로 모음. 팀 문서에 이미 있는 것은 옮기지 않고 링크만 둠: PR [#93](https://github.com/lumos0107/AI_Final_Project/pull/93)

<a id="r-7667273481"></a>

### Orca (AI 코딩 에이전트 작업 관리)

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273481)

1) 어떤 기술: 코딩 AI 여러 개를 git worktree마다 띄우고, 지시를 보내고, 진행 상태를 읽는 프로그램. AI 표준은 아니다.
2) 어떻게 사용했나
   - (12/10\~12/13) 1\~3단계 개발: 계획과 확인은 Claude Code가 하고, 코드는 Orca로 띄운 Codex가 따로 된 worktree에서 지시문 파일을 받아 만듦. Claude Code는 끝날 때마다 새 폴더에 꺼내 시험·형식 검사·예시 대화 재생을 다시 돌려 확인함: PR [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#93](https://github.com/lumos0107/AI_Final_Project/pull/93)
   - (12/13) CI: PR마다 리눅스·윈도우에서 시험과 예시 대화 재생 비교를 돌리는 GitHub Actions 워크플로를 Codex가 공식 배포판 확인부터 시험까지 맡음. 일부러 틀린 가짜 응답을 넣으면 실패하는 것까지 확인함: PR [#94](https://github.com/lumos0107/AI_Final_Project/pull/94)
   - (12/17\~12/19) 7단계 시험과 버그 고침: Orca로 띄운 Codex(GPT Astra 6.3)에게 작업 지시 파일을 주고 맡김. Claude Code는 끝날 때마다 새 폴더에서 전체 시험과 데모 재생을 다시 돌리고, 일부러 틀리게 바꾼 사본으로 새 시험이 헛통과가 아닌지 확인함: PR [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117), [#121](https://github.com/lumos0107/AI_Final_Project/pull/121), [#122](https://github.com/lumos0107/AI_Final_Project/pull/122)
   - (12/19) 확장 방안 「시간에 따라 바뀌는 명제」: Claude Code와 Codex가 main 코드에 넣을지 두 번 의견을 주고받아, 사전 시험으로만 하기로 정함: PR [#121](https://github.com/lumos0107/AI_Final_Project/pull/121)

<a id="r-7667807806"></a>

### 웹후크 (GitHub 저장소 알림, 팀 디스코드 알림)

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667807806)

1) 어떤 기술: 어떤 일이 생기면 정해 둔 주소로 글을 자동으로 보내는 방식. 디스코드는 채널마다 주소가 하나씩 있어서 그 주소로 보내면 그 채널에 글이 올라간다. AI 표준은 아니다. 여기서는 AI(Claude Code)가 저장소 웹후크를 설정하고, 팀 알림을 직접 써서 보내는 데 썼다.
2) 어떻게 사용했나
   - (11/23) 협업 준비: Claude Code가 GitHub API로 저장소 웹후크를 만들어 #깃허브-알림 채널에 연결함(push, PR, PR 리뷰, 이슈, 이슈 댓글). 연결 확인 신호와 시험 push가 모두 들어오는 것을 확인함. 같은 날 #협업-디스코드-사용설명에 채널 사용법 글을 웹후크로 올림: [#20](https://github.com/lumos0107/AI_Final_Project/issues/20)
   - (12/4) 조사 공유: [#32](https://github.com/lumos0107/AI_Final_Project/issues/32)에 올린 파트 A 조사 요약을 #논의에도 목록 꼴로 보냄: [#32](https://github.com/lumos0107/AI_Final_Project/issues/32), PR [#29](https://github.com/lumos0107/AI_Final_Project/pull/29)
   - (12/6\~12/13) PR 알림: PR을 열거나 리뷰·합치기를 할 때마다 #리뷰-요청에 PR 링크와 봐 줄 점을 보냄. 확인된 것만 19번: PR [#39](https://github.com/lumos0107/AI_Final_Project/pull/39), [#41](https://github.com/lumos0107/AI_Final_Project/pull/41), [#51](https://github.com/lumos0107/AI_Final_Project/pull/51), [#53](https://github.com/lumos0107/AI_Final_Project/pull/53), [#62](https://github.com/lumos0107/AI_Final_Project/pull/62)\~[#64](https://github.com/lumos0107/AI_Final_Project/pull/64), [#68](https://github.com/lumos0107/AI_Final_Project/pull/68)\~[#78](https://github.com/lumos0107/AI_Final_Project/pull/78), [#86](https://github.com/lumos0107/AI_Final_Project/pull/86)\~[#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#93](https://github.com/lumos0107/AI_Final_Project/pull/93), [#94](https://github.com/lumos0107/AI_Final_Project/pull/94), 리뷰 [#85](https://github.com/lumos0107/AI_Final_Project/pull/85), [#89](https://github.com/lumos0107/AI_Final_Project/pull/89), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90)
   - (12/6\~12/11) 자료와 논의: #자료-링크에 계획 문서·조사 링크 9개를 모아 보냄(12/6). #논의에 합친 계획 초안 확인 부탁(12/6, 12/7)과 12/11 진행 정리(정할 일 4개)를 보냄: PR [#41](https://github.com/lumos0107/AI_Final_Project/pull/41), [#79](https://github.com/lumos0107/AI_Final_Project/issues/79)
   - 지킨 규칙: 웹후크 주소는 저장소·글·화면 어디에도 쓰지 않음. 보낸 이름은 "파트 A (lumos0107)"로 두고 멘션과 링크 미리보기를 끔. 이미 GitHub에 올린 글의 알림만 바로 보내고, 새 의견이나 결정 제안은 lumos0107이 먼저 읽고 허락한 뒤 보냄. 공개 글에 웹후크 주소가 들어가면 hookify 규칙이 막음(「Claude Code hook (추가)」 댓글)
   - AI가 틀린 곳: 12/4에 한 번 보낸 뒤 PR [#39](https://github.com/lumos0107/AI_Final_Project/pull/39)를 올릴 때는 알리지 않아 lumos0107이 지적함(12/6). 그 뒤 보내는 스크립트를 만들고 PR·리뷰마다 알리도록 바꿈

### Claude Code CLI를 앱의 LLM으로 (`claude -p`, 구조화 출력)

<a id="r-7674440859"></a>

#### 기록 1

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674440859)

1) 어떤 기술: Claude Code를 명령줄에서 한 번씩 부르는 방식(`claude -p`)과, 출력 형식을 JSON Schema로 고정하는 기능(`--json-schema`). 로그인은 Claude Code가 브라우저의 승인 페이지로 하고(`claude auth login`), 앱은 API 키, 비밀번호, 토큰을 다루지 않습니다. AI 표준(Skill, MCP)은 아니고 AI 도구를 우리 프로그램의 부품으로 쓴 것입니다.
2) 어떻게 사용했나
   - (12/13) 데스크톱 앱의 메시지 읽기와 요청의 식 세우기: 다른 어댑터와 같은 검사와 LLM 기록을 거칩니다. 빈 임시 폴더에서 도구를 끄고 돌려 이 PC의 다른 설정을 읽지 않게 했습니다. 실제 메시지 한 개 읽기에 약 14초: PR [#98](https://github.com/lumos0107/AI_Final_Project/pull/98)
   - (12/13) 앱을 켤 때 설치와 로그인을 확인(`claude auth status`)하고, 필요하면 로그인 창을 띄움: PR [#98](https://github.com/lumos0107/AI_Final_Project/pull/98)

<a id="r-7869058204"></a>

#### 기록 2

lumos0107, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869058204)

위 「Claude Code CLI를 앱의 LLM으로」 댓글에 이어서 씀.
   - (12/19) 버그 고침 확인: 고친 안내가 실제 모델에 통하는지 보려고, 틀렸던 응답은 저장해 둔 그대로 재생하고 다시 묻는 한 번만 앱의 읽기 방식(`claude -p`, `--model sonnet`)으로 실제 모델에 보냄. 두 번 보냈고 두 번 다 다른 까닭으로 틀려 고침을 두 번 더 함. 마지막 고침은 받은 응답을 그대로 재생해 확인하고 더 부르지 않음: PR [#122](https://github.com/lumos0107/AI_Final_Project/pull/122)

<a id="r-7674441105"></a>

### 피그마 MCP (Figma 공식 MCP 서버)

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7674441105)

1) 어떤 기술: 피그마 파일을 AI가 읽고 그릴 수 있게 하는 MCP 서버. AI 표준(MCP)입니다.
2) 어떻게 사용했나
   - (12/13) 앱 화면 시안 한 장(원문 옆에 문장, 단순 문장, 명제식)을 그리고 화면을 찍어 확인. 시안의 값으로 디자인 토큰(`design/tokens.md`)과 `tokens.css`를 만듦. Starter 요금제 호출 한도에 걸려 변수 등록과 부품은 남음([#80](https://github.com/lumos0107/AI_Final_Project/issues/80)): PR [#98](https://github.com/lumos0107/AI_Final_Project/pull/98)

<a id="r-7869284404"></a>

### Claude Code 플러그인

lgosoup, [원래 댓글](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7869284404)

1) 어떤 기술: MCP 서버 등록과 Skill을 한 묶음으로 설치하게 하는 Claude Code의 배포 형식. AI 표준인 MCP와 Skill을 함께 담는다. 저장소의 `.claude-plugin/` 설정이 무엇을 설치할지 정한다.
2) 어떻게 사용했나
   - (12/19) 결과물 배포: 두 줄(`claude plugin marketplace add`, `claude plugin install`)로 MCP 서버 `dialogue-propositions`와 Skill 두 개가 함께 설치되게 함. MCP 서버는 설치된 플러그인 폴더의 코드로 `uvx`가 이 PC에서 띄우고, 대화 DB는 홈 폴더에 둠. `claude plugin validate`로 검사하고, 플러그인만 설치한 빈 폴더에서 실제 Claude Code로 도예 수업 대화의 판정을 받아 확인함: PR [#123](https://github.com/lumos0107/AI_Final_Project/pull/123)
