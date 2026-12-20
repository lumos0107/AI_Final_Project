# 다중 사용자 대화의 수학적 명제 분석

인공지능 프로그래밍 기말 프로젝트입니다. 사람끼리의 대화도, 사람과 AI가 주고받는 작업 세션도 대화입니다. 대화를 메시지가 올 때마다 단순 문장과 수학적 명제로 바꿔 대화마다 저장하고, 명제 계산과 Lean 검증으로 답을 근거 메시지와 함께 알려 줍니다.

1) 지금까지 무엇이 정해졌는지
2) 원하는 결과가 되려면 무엇이 더 정해져야 하는지
3) AI 작업 세션에서 지금 지켜야 할 지시가 무엇인지, AI의 답변이 지시와 어긋나는지(세션 앞부분이 요약된 뒤에도)

내 PC의 데스크톱 앱으로 쓰거나, Claude Code 같은 AI 앱에 MCP 서버와 Skill로 붙여 씁니다.

## 1. 주제

### 가. 본 적 없는 것

> 사람끼리의 대화와 AI와의 작업 세션을 메시지마다 명제로 바꿔 쌓아 두고, 무엇이 정해졌는지, 원하는 결과가 되려면 무엇이 필요한지, 지켜야 할 지시를 AI가 어겼는지를 LLM이 아니라 명제 계산이 답하고 Lean이 검증한다.

1) 풀려는 문제: AI와 긴 작업 세션을 하다 앞부분이 요약(compact)되면 앞에서 정한 지시와 바로잡은 것이 빠지거나 뒤바뀌고, AI가 지시와 어긋나게 답해도 바로 알아채기 어렵습니다. 사람끼리의 대화도 조건이 붙은 말, 전해 들은 말, 앞말을 고친 말이 섞이면 결국 무엇이 정해졌는지, 무엇이 더 있어야 정해지는지, 그 결론이 어느 말에 기대는지 헷갈립니다. 지켜야 할 지시와 약속을 명제로 적어 두면 어김과 결론을 계산으로 가릴 수 있습니다.
2) 기존 방식: 회의 요약 서비스와 카카오톡 카나나는 LLM이 대화를 읽고 결론까지 바로 씁니다. LLM은 조건이 여러 단계로 엮이거나 "~일 때만"의 방향, 부정이 붙는 자리가 들어가면 틀리기 쉽습니다.
3) 우리 방식: LLM은 뜻을 읽어 정해진 형식에 옮기는 일과 요청을 식으로 세우는 일에만 쓰고, 결론은 명제 계산이 내고 Lean으로 검증합니다. 같은 읽기에서는 늘 같은 결론이 나오고, 결론마다 근거 메시지와 검증 결과가 붙습니다.
4) 비슷한 연구와 서비스: 대화를 논리로 바꿔 푸는 기존 연구는 한 사람 대화를 다루고, LLM과 Lean을 함께 쓰는 연구는 수학·코드·단일 지문을 다룹니다. 여러 사람이 섞인 대화를 명제로 바꿔 풀고 검증하는 것은 검색한 범위에서 찾지 못했습니다([주제 결정](docs/ideation/05_decision.md) 2장 라.).

### 나. 무엇을 하나

1) 대화는 주고받은 말 전체입니다. 사람끼리의 대화도, 사람과 LLM이 주고받는 세션(질문, LLM 답변, 도구 출력)도 대화이고, 끝나지 않고 계속 이어 붙습니다.
2) 메시지가 올 때마다 LLM이 누가, 무엇을, 어떤 조건에서 말했는지 읽습니다. 부정인지, 전해 들은 말인지, 앞말을 고친 것인지도 함께 읽습니다.
3) 읽은 것으로 단순 문장과 명제식을 만드는 것, 정정과 나눠 보낸 말 묶기, 판정, "참이 되려면?" 조건 찾기는 모두 코드 규칙과 명제 계산입니다. 판정이 미정이면 확정에 더 필요한 가장 작은 조건을 찾아 줍니다.
4) 결론은 Lean으로 검증합니다. Lean에서 떨어지면 식 세우기로 돌아가 다시 시도하고, 틀린 목표에는 반례를 보여 줍니다.
5) LLM 세션도 명제로 저장되므로, 세션이 요약된 뒤에도 지금 유효한 지시를 근거 메시지와 함께 다시 꺼낼 수 있고, 지시와 어긋난 AI 답변은 전제 충돌로 드러납니다.

### 다. 주제를 정한 과정

| 날짜 | 한 일 | 기록 |
|---|---|---|
| 11/17~11/24 | 후보 아이디어를 내고 공지 기준으로 블라인드 채점 | [아이디어 문서](docs/ideation/), [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) |
| 11/25~11/29 | 방향을 다시 잡고 후보를 더 냄, 비슷한 사례 조사 | [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) |
| 11/30 | 후보 6개를 다시 평가하고 "너 가면 가지"를 넓혀 주제 확정 | [주제 결정](docs/ideation/05_decision.md) |
| 12/1~12/4 | 단계를 나눠 조사, 3·4단계를 해 봄 | [파트 A 조사](docs/research/part_a/), [파트 B 조사](docs/research/part_b/), [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) |
| 12/9 | 대화를 저장하고 처리하는 방법을 정함 | [대화 데이터의 형식과 관리 방법](docs/design/02_data_model.md) |
| 12/11~12/12 | 개발을 멈추고 PRD와 Todo를 새로 씀. LLM 세션도 대화로 넣음 | [#79](https://github.com/lumos0107/AI_Final_Project/issues/79), [PRD](docs/plan/prd.md), [Todo](docs/plan/todo.md) |

## 2. 만든 것

### 가. 세 가지 쓰는 길

| 무엇 | 누가 메시지를 읽나 | 쓰는 법 |
|---|---|---|
| 데스크톱 앱 | 이 PC에 로그인한 Claude Code(`claude -p`) | [4장 나.](#나-앱) |
| MCP 서버와 Skill (Claude Code 플러그인) | 연결한 AI 앱의 에이전트. 서버는 LLM을 부르지 않고 제출받은 것을 검사하고 기록함 | [4장 다.](#다-mcp-서버와-skill) |
| Lean 검증 서버 | 읽지 않음. 원자 ID로 적힌 Lean 파일만 받아 검증 | [4장 마.](#마-lean을-깔지-않고-쓰기) |

앱과 MCP 서버는 같은 대화 DB와 같은 함수를 쓰므로 결과가 같습니다. 대화 DB는 쓰는 사람의 PC에 남습니다.

### 나. 핵심 기능 (MVP)

[PRD 4장](docs/plan/prd.md#4-꼭-있어야-하는-기능-핵심-기능-mvp)의 아홉 가지입니다.

1) 대화를 넣고 새 메시지를 이어 붙이기. 하나씩 넣은 결과와 한 번에 넣은 결과가 같음
2) 원문 옆에 문장, 조각, 단순 문장, 명제식, 앞 메시지에서 빌려 온 뜻, "보류"와 이유, "명제 없음"
3) 정정, 나눠 보낸 말 묶음, 뒤에 풀린 보류가 반영된 활성 명제와 근거 메시지
4) 요청을 문장으로 적으면 LLM이 식을 세우고 쉬운 문장으로 보여 줌
5) 확정 참, 확정 거짓, 미정과 근거 메시지. 전제가 부딪히면 "전제 충돌"과 부딪힌 발언
6) 전해 들은 말을 넣은 결과와 뺀 결과를 나란히
7) "참이 되려면?": 확정에 충분한 가장 작은 조건
8) 모든 결론의 Lean 검증 결과와 반례
9) AI 앱에서 MCP 도구로 같은 일을 함

MVP 다음으로 날짜·요일·시각·수량 비교와 "모두", "누군가"처럼 여러 사람을 가리키는 말도 더했습니다([비교 조건과 여러 사람을 가리키는 말](docs/design/05_comparison_quantifiers.md), [PR #120](https://github.com/lumos0107/AI_Final_Project/pull/120)).

### 다. 데모 대화

보여 줄 뜻, 맥락, 상황을 먼저 정하고 만든 대화입니다. 정답(명제 목록, 판정, 근거 메시지)은 코드로 만들지 않고 사람이 따로 썼습니다.

| 데모 | 보여 주는 것 | 파일 |
|---|---|---|
| 표 지시 (LLM 세션) | 사용자가 지시 → AI가 어김 → 바로잡음 → 앞부분 요약. 요약 뒤에도 지금 유효한 지시가 근거 메시지와 함께 나오고, 어긋난 AI 답변은 전제 충돌로 드러남 | [table_instruction.json](examples/demo/table_instruction.json), [정답](examples/demo/table_instruction_expected.json) |
| 도예 수업 참가비 | 같은 사람이 나눠 보낸 조건 묶기, 금액 비교, 1인당인지 모르는 금액의 보류와 뒤에 풀림, 전해 들은 말을 넣으면 확정 참, 빼면 미정 | [pottery_fee.json](examples/demo/pottery_fee.json), [정답](examples/demo/pottery_fee_expected.json) |
| MT | 조건이 이어진 약속, 전해 들은 말, "확정되려면?" 조건 찾기 | [mt.json](examples/demo/mt.json), [정답](examples/demo/mt_expected.json) |

### 라. 예: MT 참석

| 번호 | 말한 사람 | 메시지 |
|---|---|---|
| m1 | 민수 | 이번 주 금요일 MT 갈 사람? |
| m2 | 지현 | 수빈이 가면 나도 감 |
| m3 | 수빈 | ㅇㅇ 교수님 안 오시면 ㄱㄱ |
| m4 | 준호 | 지현이랑 수빈이 둘 다 가면 나도 |
| m5 | 조교 | 교수님 이번엔 못 오신대요 |

m5는 조교가 교수님 불참을 전한 말(전언)입니다. 이 말을 전제에 넣을 때와 뺄 때 결론이 달라집니다.

| 전언 m5 | 확정 참석 | 미정 |
|---|---|---|
| 켬 | 수빈(m3·m5), 지현(m2·m3·m5), 준호(m2·m3·m4·m5) | 민수 |
| 끔 | 없음 | 수빈, 지현, 준호, 민수 |

1) 괄호는 그 결론의 근거 메시지입니다.
2) 전언을 끈 상태에서 "준호가 확정되려면?"을 물으면 {수빈 참석}(근거 m2·m4)이 나옵니다.

### 마. 시연 장면

시연 영상과 화면 gif가 들어갈 자리입니다. 앱 화면 시안은 [design/screens/](design/screens/)에 있습니다.

### 바. 만들지 않은 것

결론을 LLM이 쓰는 것, 말하지 않은 뜻을 짐작해 더하는 것, 시간이 지나 참이 바뀌는 명제, 실제 대화를 모아 정확도를 재는 비교 실험은 첫 판에서 뺐습니다([PRD 5장](docs/plan/prd.md#5-만들지-않는-것-범위-제외)).

## 3. 기술 구조

### 가. 처리 흐름

```mermaid
flowchart LR
    A["대화<br>메시지 하나"] --> B["메시지 읽기<br>LLM, JSON"]
    B --> C["검사<br>코드"]
    C --> D["문장, 단순 문장<br>명제식, 정정<br>코드 규칙"]
    D --> E[("대화 DB<br>SQLite")]
    R["요청 문장"] --> F["식 세우기<br>LLM, JSON"]
    E --> G["명제 계산<br>판정, 조건 찾기"]
    F --> G
    G --> H["Lean 검증"]
    H -- "떨어지면" --> F
    H --> I["앱 화면<br>MCP 도구"]
```

1) LLM은 메시지 읽기와 식 세우기 두 곳에서만 씁니다. 둘 다 정해진 JSON 형식(구조화 출력)으로 받고, 코드가 검사합니다. 틀리면 한 번 다시 시키고, 또 틀리면 그 말만 보류합니다.
2) 메시지 하나의 처리는 전부 되거나 전부 안 됩니다. 처리 끝 검사 18가지에 걸리면 통째로 되돌립니다.
3) 대화 하나가 SQLite 파일 하나입니다. LLM 호출마다 입력과 출력을 기록하므로, 원문과 LLM 기록만으로 DB를 다시 만들 수 있습니다.
4) 명제식은 7연산자(원자, 아님, 그리고, 또는, 이면, 서로 이면, 인원 k명 이상·이하)의 JSON 나무이고, Lean 코드는 이 나무에서 한 곳에서만 만듭니다. Lean 4.36.0의 기본 기능(`bv_decide`, `decide`)을 씁니다.

자세한 규칙은 [대화 데이터의 형식과 관리 방법](docs/design/02_data_model.md), [대화 → 명제 전체 구조](docs/design/04_dialogue_to_propositions.md), [형식](docs/design/03_formats.md)에 있습니다.

### 나. 코드 위치

| 위치 | 단계 | 하는 일 |
|---|---|---|
| [src/dialogue/](src/dialogue/) | 1~3 | 대화 DB, 메시지 읽기와 검사, 문장·단순 문장·명제식, 정정·묶기·다시 처리, 처리 끝 검사, 기록 재생 |
| [src/formula/](src/formula/) | 3 | 명제식 나무 |
| [src/reason/](src/reason/) | 4~5 | 활성 명제, 판정, 전제 충돌, 근거, 조건 찾기, 전해 들은 말 넣고 빼기, 요청의 식 세우기, Lean 코드 만들기와 검증 |
| [src/interface/](src/interface/) | 6 | 앱과 MCP 서버가 같이 쓰는 함수 |
| [src/app/](src/app/) | 6 | 데스크톱 앱(pywebview, 화면은 HTML/CSS), Claude Code 연결 |
| [src/mcp_server/](src/mcp_server/) | 6 | 대화 명제 분석 MCP 서버 |
| [src/lean_server/](src/lean_server/), [deploy/](deploy/) | 6 | Lean 검증 MCP 서버와 리눅스 서버 설치 스크립트 |
| [skills/](skills/), [.claude-plugin/](.claude-plugin/) | 6 | 결과물 Skill 두 개와 Claude Code 플러그인 설정 |
| [design/](design/) | 6 | 화면 디자인 규칙(토큰)과 시안 |
| [tests/](tests/) | 1~7 | 시험 |
| [examples/demo/](examples/demo/) | 1 | 데모 대화와 사람이 쓴 정답 |

### 다. AI 표준 기술

| 기술 | 결과물에서 하는 일 |
|---|---|
| MCP | 대화 명제 분석 MCP 서버(도구 9개: `list_dialogues`, `create_dialogue`, `add_message`, `get_messages`, `get_active_premises`, `ask`, `judge_dialogue`, `check_formula`, `find_condition`). Lean 검증 MCP 서버(`verify_lean`). Lean 실행은 Lean용 MCP 서버 [lean-lsp-mcp](https://github.com/oOo0oOo/lean-lsp-mcp)에 맡김 |
| Agent Skill | [dialogue-propositions](skills/dialogue-propositions/SKILL.md): AI 앱이 도구를 언제, 어떤 순서로 부를지. 세션의 지시를 넣고, 요약 뒤에 지금 유효한 지시를 다시 꺼내는 순서 포함. [setup](skills/setup/SKILL.md): 설치 확인 |
| Claude Code 플러그인 | MCP 서버 등록과 Skill 두 개를 두 줄로 함께 설치 |

## 4. 실행 방법

### 가. 설치

| 무엇 | 어떻게 | 왜 |
|---|---|---|
| Python 3.14와 uv | [uv 설치 안내](https://docs.astral.sh/uv/getting-started/installation/)대로 설치하면 uv가 Python도 받음 | 실행과 의존성 |
| Lean 4.36.0 | [elan](https://github.com/leanprover/elan)을 설치하면 처음 검증할 때 이 판을 받음 | 결론 검증 |
| Claude Code | [설치 안내](https://docs.claude.com/en/docs/claude-code/setup)대로 설치 | 앱의 메시지 읽기, MCP를 붙일 AI 앱 |

```bash
git clone https://github.com/lumos0107/AI_Final_Project.git
cd AI_Final_Project
uv sync
```

설치한 뒤 터미널을 새로 열고 `uv --version`, `elan --version`, `claude --version`이 모두 나오는지 봅니다. `elan`을 찾지 못하면 앱은 열리지만 판정이 "lean 명령을 찾지 못했습니다"로 끝납니다. 이때는 elan이 설치된 폴더(macOS와 Linux는 `~/.elan/bin`, Windows는 `%USERPROFILE%\.elan\bin`)를 `PATH`에 더합니다.

### 나. 앱

```bash
uv run python -m src.app --dir dialogues
```

1) 왼쪽 아래에 Claude Code 상태가 보입니다. 로그인이 필요하면 "Claude로 로그인"을 누르고, 열린 브라우저에서 승인합니다.
2) "데모 불러오기"로 저장한 대화를 열거나, "새 대화"에 한 줄에 하나씩 `화자: 메시지`를 적어 넣습니다. LLM 답변은 `화자(LLM): 메시지`, 도구 출력은 `화자(도구): 메시지`로 적습니다.
3) "묻기" 탭에서 요청을 넣거나 "전체 판정"을 누릅니다.

대화는 `--dir` 폴더에 대화마다 `이름.sqlite` 파일로 저장됩니다. 대화 원문이 그대로 들어 있어서 `dialogues/` 폴더와 `.sqlite` 파일은 git에 올라가지 않게 해 두었습니다.

Claude Code가 없거나 로그인하지 않아도 "데모 불러오기", "전체 판정", 식을 직접 넣는 확인, 조건 찾기는 됩니다. 새 메시지를 넣는 것과 요청 문장으로 묻는 것만 Claude Code를 씁니다.

읽기 지시문의 판이 바뀌면 앞 판으로 만든 대화는 열 수 없어 목록에 보이지 않습니다. 데모는 `--dir` 폴더의 `demo-`로 시작하는 파일을 지우고 다시 불러옵니다.

### 다. MCP 서버와 Skill

Claude Code에는 플러그인으로 설치합니다. MCP 서버 등록과 Skill 두 개(`dialogue-propositions`, `setup`)가 함께 들어옵니다.

```bash
claude plugin marketplace add lumos0107/AI_Final_Project
claude plugin install dialogue-propositions@dialogue-propositions
```

1) 설치한 뒤 Claude Code를 다시 열고 `/dialogue-propositions:setup`을 실행합니다. `uv`가 있는지, 도구가 연결됐는지, 검증이 되는지 확인합니다.
2) MCP 서버는 이 PC에서 `uvx`로 뜹니다. 저장소를 따로 받지 않습니다.
3) Lean 검증은 올려 둔 Lean 검증 서버에 먼저 맡깁니다("마." 참고). 서버에 닿지 않으면 이 PC의 Lean을 쓰고, 이 PC에 Lean이 없으면 `setup` Skill이 물어본 뒤 Lean 4.36.0을 설치합니다.
4) 대화 DB는 홈 폴더의 `.dialogue-propositions/dialogues`에 저장됩니다.
5) 그 뒤로는 대화를 주고 "결국 어떻게 돼?"처럼 물으면 됩니다. 도구를 부르는 순서는 Skill이 안내합니다.

플러그인을 쓰지 않고 저장소를 받아 직접 등록하는 예입니다. `(레포 폴더)`와 `(대화 폴더)`는 내 PC의 절대 경로로 바꿉니다. 등록 설정의 작업 폴더는 쓰이지 않으므로 레포 위치를 `--directory`로 넘깁니다.

```bash
claude mcp add dialogue-propositions -- uv run --directory "(레포 폴더)" python -m src.mcp_server --dir "(대화 폴더)"
```

Skill은 `skills/dialogue-propositions` 폴더를 통째로, MCP 도구를 쓸 프로젝트의 `.claude/skills/` 아래에 복사합니다. 레포 폴더에서 실행하고, `(쓸 프로젝트)`는 그 프로젝트의 절대 경로로 바꿉니다.

```bash
# macOS, Linux, Git Bash
mkdir -p "(쓸 프로젝트)/.claude/skills"
cp -r skills/dialogue-propositions "(쓸 프로젝트)/.claude/skills/"
```

```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force "(쓸 프로젝트)\.claude\skills"
Copy-Item -Recurse skills\dialogue-propositions "(쓸 프로젝트)\.claude\skills\"
```

### 라. Lean 검증을 MCP 서버에 맡기기

앱과 MCP 서버는 Lean 파일을 Lean용 MCP 서버 [lean-lsp-mcp](https://github.com/oOo0oOo/lean-lsp-mcp)에 맡겨 그 도구(`lean_run_code`)로 실행합니다. 옵션을 붙이지 않아도 이 길로 돕니다. 명령 끝에 `--lean direct`를 붙이면 `lean` 명령을 직접 실행합니다.

```bash
uv run python -m src.app --dir dialogues
uv run python -m src.mcp_server --dir dialogues --lean direct
```

1) 따로 설치할 것은 없습니다. 처음 쓸 때 `uvx`가 lean-lsp-mcp 0.33.0을 받습니다.
2) 연결을 열어 두고 쓰므로 같은 창에서 검증을 되풀이할 때 Lean을 매번 새로 띄우지 않습니다.
3) 서버를 띄우지 못하거나 도구가 오류를 내면 직접 실행으로 돌아가고, 그 사실을 표준 오류에 한 줄 적습니다. 판정과 반례를 읽는 검사와 Lean의 재귀 한도는 두 길이 같습니다.
4) lean-lsp-mcp의 도구 가운데 질의를 바깥 검색 서버로 보내는 네 개는 끄고 띄웁니다. Lean 검증기는 식을 바깥 검색 서비스에 보내지 않습니다. 이 PC의 환경 변수 가운데 서버에 넘기는 것은 `PATH` 같은 기본 변수와 Lean 설정뿐입니다.

### 마. Lean을 깔지 않고 쓰기

Lean 검증만 해 주는 MCP 서버를 한 대에 올려 두면, 쓰는 사람은 저장소도 Lean도 받지 않습니다. 대화 명제 분석 MCP 서버는 그대로 쓰는 사람의 PC에서 돌고 대화 DB도 그 PC의 `(대화 폴더)`에 남습니다. 올려 둔 서버로 가는 것은 원자 ID로 적힌 Lean 파일뿐이고, 대화 원문은 가지 않습니다.

쓰는 사람은 한 줄로 등록합니다. `uv`만 있으면 됩니다.

```bash
claude mcp add dialogue-propositions -- uvx --from git+https://github.com/lumos0107/AI_Final_Project dialogue-mcp --dir "(대화 폴더)" --lean https://(Lean 검증 서버 주소)/mcp
```

Claude Code에 "이 MCP 서버를 등록해 줘"라고 하고 위 줄을 주어도 됩니다. `uv`가 없으면 Claude Code가 설치부터 합니다. 등록한 뒤 Claude Code를 다시 열면 도구가 보입니다.

1) `--lean`에 주소를 주면 Lean 파일을 그 서버에 맡깁니다. 서버는 lean-lsp-mcp로 실행하고, 안 되면 서버의 `lean` 명령으로 실행합니다.
2) 서버에 닿지 못하면 이 PC의 Lean으로 돌아가고(lean-lsp-mcp, 안 되면 `lean` 명령), 그 사실을 표준 오류에 한 줄 적습니다. 이 PC에 Lean이 없으면 그때는 검증 실패로 답합니다.
3) 앱도 같은 옵션을 받습니다(`uv run python -m src.app --lean https://(Lean 검증 서버 주소)/mcp`).
4) 서버 주소가 응답하지 않으면 판정마다 20초쯤 기다린 뒤 이 PC의 Lean으로 돌아갑니다.
5) 클라이언트는 서버가 돌려준 Lean 출력을 그대로 믿습니다. 올려 둔 서버를 내리면 플러그인 설정(`.claude-plugin/plugin.json`)의 `--lean` 주소도 함께 빼고 새 판을 냅니다. 내린 서버의 IP가 다른 사람에게 넘어가면 같은 주소로 검증 결과를 꾸밀 수 있기 때문입니다.

Lean 검증 서버를 올리는 사람:

1) 이 PC에서 먼저 띄워 볼 수 있습니다.

   ```bash
   uv run python -m src.lean_server --port 8000
   ```

2) 리눅스 서버(Debian, Ubuntu)에는 저장소를 받은 뒤 `deploy/setup.sh`를 한 번 실행합니다. uv, Lean, 서비스 등록, HTTPS 인증서(Caddy)를 차례로 깝니다.

   ```bash
   sudo bash deploy/setup.sh (서버의 공인 IP)
   ```

이 서버가 하는 일과 하지 않는 일:

- 도구는 `verify_lean` 하나입니다. 대화, 열쇠, 사용자 정보를 받지도 저장하지도 않습니다.
- 대화 명제 분석 서버가 만드는 꼴의 Lean 파일만 받습니다. 다른 Lean 코드(`#eval`, `import`, 정의 등)가 섞인 파일은 실행하지 않고 돌려보냅니다.
- 한 번에 하나씩 실행하고, 파일 하나는 60초 안에 끝나야 합니다.

### 바. 명령줄과 시험

| 명령 | 하는 일 |
|---|---|
| `uv run python -m src.dialogue --help` | 대화 읽기(2~3단계) |
| `uv run python -m src.reason --help` | 판정, 요청, Lean 검증(4~5단계) |
| `uv run pytest` | 시험 전체 |
| 환경 변수 `LEAN_MCP_LIVE=1`을 주고 `uv run pytest tests/test_reason_lean_mcp.py` | 실제 lean-lsp-mcp를 띄워 직접 실행과 결과가 같은지 확인 |
| `uv run ruff format --check .`, `uv run ruff check .` | 코드 모양 검사 |

환경 변수는 이렇게 줍니다.

```bash
# macOS, Linux, Git Bash
LEAN_MCP_LIVE=1 uv run pytest tests/test_reason_lean_mcp.py
```

```powershell
# Windows PowerShell
$env:LEAN_MCP_LIVE = "1"
uv run pytest tests/test_reason_lean_mcp.py
Remove-Item Env:LEAN_MCP_LIVE
```

## 5. 테스트 방법과 결과

### 가. 방법

| 무엇 | 어떻게 |
|---|---|
| 시험 | `uv run pytest`. 모델이 필요한 시험은 가짜 응답과 저장한 LLM 기록의 재생으로만 돌림 |
| 데모 정답 대조 | 데모 대화마다 판정, 근거 메시지, 전해 들은 말을 넣은 결과와 뺀 결과, 조건 찾기 답을 사람이 쓴 정답과 비교 |
| 데모 재생 비교 | 데모를 가짜 응답으로 처리한 출력과, 그 DB의 LLM 기록을 재생한 출력이 바이트 단위로 같은지 비교 |
| 다른 방법으로 다시 계산 | SAT 풀이기(mcp-solver)로 데모 시점의 판정을 따로 계산해 맞댐 |
| 성질 시험과 일부러 틀리게 바꾸기 | 입력 전체에 대해 지켜야 할 규칙을 무작위 입력으로 확인(Hypothesis). 코드를 일부러 틀리게 바꾸면 시험이 실패하는지 확인 |
| 실제 세션 확인 | 맥락 없는 새 Claude Code 세션에 MCP 서버와 Skill만 붙여, 데모 대화와 [비교 조건 문서](docs/design/05_comparison_quantifiers.md)의 예문으로 53가지 경우(조건 모양, 날짜·시각·수량·금액 비교, "모두·누군가", 여러 번 이어진 정정, 전해 들은 말, 나눠 넣기와 새 세션에서 이어 넣기, 요약 뒤 지시 꺼내기, 도구 출력이 섞인 AI 세션, 영어 대화, Opus·Sonnet·Haiku 세 모델, 플러그인 설치)를 실제 MCP 호출로 물어봄 |
| CI | PR과 main마다 Ubuntu와 Windows에서 잠금 파일 검사, 코드 모양 검사(ruff), Lean 설치, 시험 전체, 데모 재생 비교([check.yml](.github/workflows/check.yml)) |

### 나. 결과

1) `uv run pytest`: 972 passed, 6 skipped([PR #124](https://github.com/lumos0107/AI_Final_Project/pull/124) 기준). 건너뛴 6개는 실제 lean-lsp-mcp나 Lean 검증 서버를 띄워야 도는 시험이고, 환경 변수를 주면 돕니다([4장 바.](#바-명령줄과-시험)).
2) SAT 풀이기로 따로 계산한 데모 시점 20곳이 모두 판정과 같았습니다. 코드를 일부러 틀리게 바꾼 21번은 모두 시험이 실패했습니다([#81 Agent Skill (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273789), [#81 MCP](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273020)).
3) 실제 세션 확인은 두 번 했습니다. 처음 24가지 가운데 20가지, 다음 29가지 가운데 26가지가 처음부터 사람이 읽은 답과 같았고, 결론이 나온 곳은 모두 Lean 검증을 통과했습니다. 시험이 잡지 못한 문제(첫 메시지 보류, "누구 한 명이라도"가 계산에서 빠짐, 연도 없는 날짜 보류, 조건 찾기를 부르지 않음, 고침 인용에서 거두는 말을 뺌, 작은 모델이 도구를 부르지 않음 등 13가지)를 찾아 고쳤습니다([PR #122](https://github.com/lumos0107/AI_Final_Project/pull/122), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128), [#80](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092449)).

### 다. 완성 기준

[PRD 10장](docs/plan/prd.md#10-완성-기준-이러면-성공)의 완성 기준을 [Todo 7단계](docs/plan/todo.md#7단계-완성-기준-점검)에서 하나씩 점검했습니다.

| 번호 | 기준 | 결과 | PR |
|---|---|---|---|
| 7-1 | 한 번에 넣은 DB와 하나씩 넣은 DB가 같음 | 통과 | [#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) |
| 7-2 | 원문, LLM 기록, 사용자 고침만으로 다시 만든 DB가 같음 | 통과 | [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) |
| 7-3 | 데모 대화마다 판정이 사람이 쓴 정답과 같음 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) |
| 7-4 | 요약 뒤에도 유효한 지시가 나오고, 어긋난 AI 답변은 전제 충돌 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-5 | 전해 들은 말을 넣은 결과와 뺀 결과가 나란히 보임 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-6 | 요청 문장으로 세운 식의 결과가 같은 식을 직접 넣은 결과와 같음 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-7 | 모든 결론에 Lean 결과, 틀린 목표는 반례 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-8 | 처리 끝 검사에 걸리면 그 메시지 처리를 통째로 되돌림 | 통과 | [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) |
| 7-9 | MCP 도구의 결과가 앱과 같음 | 통과 | [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) |
| 7-10 | README만 보고 설치하고 실행할 수 있음 | 통과 | [#115](https://github.com/lumos0107/AI_Final_Project/pull/115) |

## 6. AI 활용 과정

1) 결과물에 쓴 AI 기술: MCP, Agent Skill, Claude Code 플러그인, Claude Code CLI(`claude -p`), LLM 구조화 출력(JSON Schema), Lean 4, 피그마 MCP
2) 개발 과정에 쓴 AI 기술: 개발용 Skill 4개([.claude/skills/](.claude/skills/)), Claude Code hook, 서브에이전트, GitHub MCP·mcp-solver·Playwright MCP, Codex 읽기 전용 검토, [AGENTS.md](AGENTS.md), Orca, 웹후크
3) AI와 함께 만든 커밋은 `Co-Authored-By:` 줄과 커밋 본문의 "AI·사람" 줄로 표시했습니다([CONTRIBUTING.md](CONTRIBUTING.md) 3장).

기술마다 어디에 어떻게 썼는지는 [AI 활용 과정](docs/report/ai_use.md)에 모았습니다.

## 7. 도전과 해결

작업 중 만난 문제 59개를 [이슈 #80](https://github.com/lumos0107/AI_Final_Project/issues/80)에 문제 하나에 댓글 하나로 남겼습니다. 댓글마다 어떤 상황에서 어떤 문제를 만났는지, 어떻게 해결했는지, AI가 틀린 경우 누가 어떻게 알아챘는지를 적었습니다. AI가 틀린 코드나 판단을 사람이 바로잡은 이슈 15개와 PR 28개에는 `ai-mistake` 라벨을 붙였습니다([라벨로 모아 보기](https://github.com/lumos0107/AI_Final_Project/issues?q=label%3Aai-mistake)).

59개 전체는 [도전과 해결](docs/report/challenges.md)에 묶음별로 모았습니다.

## 8. 협업 방식

| 항목 | 한 것 | 문서 |
|---|---|---|
| 그라운드 룰 | 연락은 디스코드, 카카오톡, 전화. 회의는 필요할 때 열고, 지각과 불참은 벌금 1만 원. 리뷰 요청은 24시간 안에 답함 | [CONTRIBUTING.md](CONTRIBUTING.md) 4장, 9장 가. |
| 목표와 범위 | MVP 아홉 가지, 만들지 않는 것, 확장 방안 | [PRD](docs/plan/prd.md) 4장, 5장, 11장 |
| 역할 분담과 결정 | 1~3단계 lumos0107, 4~5단계 lgosoup, 6~7단계 같이. 두 사람이라 결정권자를 따로 두지 않고, 갈리면 회의에서 목표 기준으로 정함 | [역할 분담](docs/design/01_roles.md), [Todo 단계별 담당](docs/plan/todo.md#단계별-담당), [CONTRIBUTING.md](CONTRIBUTING.md) 9장 나. |
| 코드 컨벤션과 린트 | 이름 규칙, ruff 형식·검사를 CI에서 자동으로 | [CONTRIBUTING.md](CONTRIBUTING.md) 9장 마., [check.yml](.github/workflows/check.yml), [AGENTS.md](AGENTS.md) |
| 브랜치 전략과 PR 규칙 | `종류/이슈번호-설명` 브랜치, `종류: 무엇을 (#이슈)` 커밋, PR 양식, 상대 승인 뒤 merge commit, main 보호 | [CONTRIBUTING.md](CONTRIBUTING.md) 1~4장, [PR 양식](.github/pull_request_template.md), [깃 구성](docs/collaboration/01_git_setup.md) |
| 태스크 보드 | 11/24까지 GitHub Projects 보드를 쓰고, 그 뒤로는 이슈·PR·마일스톤이 보드 역할. 끝난 뒤 달력으로 정리 | [작업 보드](docs/collaboration/03_project_board.md), [진행 달력](docs/collaboration/04_calendar.md) |
| 데일리 스탠드업 | 주차별 데일리 스크럼 이슈에 어제 한 일, 오늘 할 일, 막힌 점 | [#22](https://github.com/lumos0107/AI_Final_Project/issues/22), [#25](https://github.com/lumos0107/AI_Final_Project/issues/25), [#34](https://github.com/lumos0107/AI_Final_Project/issues/34), [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) |
| 코드 리뷰 | 기능 PR은 브랜치를 받아 직접 돌려 보고 줄 댓글로 근거를 남김. 승인 없이 합친 PR 9개는 사후에 정리하고 main 보호를 다시 켬 | [CONTRIBUTING.md](CONTRIBUTING.md) 4장, [#80 승인 없이 합친 PR](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674462116) |
| 도움 요청 | 혼자 1시간 넘게 막히면 바로 요청 | [CONTRIBUTING.md](CONTRIBUTING.md) 9장 다. |
| 주간 회고 | KPT(유지, 문제, 시도)로 주마다 정리하고 다음 주에 바꾼 것을 적음 | [#43](https://github.com/lumos0107/AI_Final_Project/issues/43) |
| 의사결정 기록 | 결정은 이슈와 문서에 날짜와 까닭을 남김 | [#5](https://github.com/lumos0107/AI_Final_Project/issues/5), [#79](https://github.com/lumos0107/AI_Final_Project/issues/79), [PRD 9장](docs/plan/prd.md#9-결정하거나-조사해야-할-것-열린-질문), [주제 결정](docs/ideation/05_decision.md) |

## 9. 역할 분담과 기여

| 단계 | 담당 |
|---|---|
| 조사 | 파트 A(대화 → 명제식) lumos0107, 파트 B(요청 수학화와 Lean 검증) lgosoup |
| 1. 대화, 2. 단순 문장, 3. 수학 명제식 | lumos0107 |
| 4. 명제 계산, 5. 의미 파악 | lgosoup |
| 6. 인터페이스, 7. 완성 기준 점검 | 같이 (할 일마다 나눔) |

1) [lumos0107 기여](docs/contributions/lumos0107.md)
2) [lgosoup 기여](docs/contributions/lgosoup.md)

## 10. 일정과 달력

| 마일스톤 | 기간 | 한 일 |
|---|---|---|
| 1주차: 주제 확정과 설계 | 11/19~11/25 | 협업 규칙, 아이디어와 블라인드 채점, 작업 보드 |
| 2주차: 핵심 기능 | 11/26~12/2 | 주제 확정(11/30), 역할 분담, 파트별 조사 |
| 3주차: 확장과 테스트 | 12/3~12/9 | 팀 운영 규칙, PRD·Todo, 대화 데이터 설계 |
| 4주차: 측정과 다듬기 | 12/10~12/16 | PRD·Todo 새로 씀, 1~6단계 개발, 7단계 점검 시작 |
| 마감 주: 버그만 고침 | 12/17~12/20 | 7단계 완성 기준, 실제 모델 확인과 고침, Lean 검증 서버, 플러그인 |

날마다 무엇을 했는지 이슈, PR, 데일리 기록을 날짜별로 모은 [진행 달력](docs/collaboration/04_calendar.md)에 있습니다.

## 11. 한계와 회고

### 가. 한계

1) 시간이 지나 참이 바뀌는 명제는 다루지 않습니다. 이런 말은 전제 충돌로 드러납니다. 시점마다 판정해 보는 시험만 해 봤습니다([PR #121](https://github.com/lumos0107/AI_Final_Project/pull/121)).
2) 메시지 읽기와 식 세우기는 LLM에 기대므로, 읽기가 틀리면 결론도 틀립니다. 검사와 다시 읽기로 막고 근거 메시지를 보여 주지만, 실제 대화를 모아 정확도를 재는 실험은 하지 않았습니다.
3) 비용 때문에 실제 LLM으로는 많이 돌려 보지 못했고, 시험은 대부분 가짜 응답과 기록 재생으로 돌렸습니다([#80](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710092336)).
4) 앱과 MCP가 같은 DB에 동시에 쓰는 경우, 답장 인용, 중간에 끼워 넣은 메시지는 정하지 않았습니다([PRD 9장 나.](docs/plan/prd.md#나-개발하며-정할-것)).
5) Lean 검증 서버는 무료 서버라 서버가 잡혀 있을 때만 쓸 수 있습니다. 서버가 응답하지 않으면 이 PC의 Lean으로 돌아가기 전까지 판정마다 20초쯤 기다립니다.
6) 여러 대화 잇기, 참여자가 같이 쓰기, 대화 자동으로 받기는 확장 방안으로 남겼습니다([PRD 11장](docs/plan/prd.md#11-확장-방안-mvp-다음)).

### 나. 회고

주마다 KPT(유지할 것, 문제, 시도할 것)로 [#43](https://github.com/lumos0107/AI_Final_Project/issues/43)에 정리했습니다.

1) [1주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035195)
2) [2주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035829)
3) [3주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7588899419)
4) [4주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7868833063)

## 12. 문서 위치

| 위치 | 내용 |
|---|---|
| [docs/plan/](docs/plan/) | PRD와 Todo. 먼저 읽을 곳 |
| [docs/design/](docs/design/) | 역할 분담, 대화 데이터 형식, 대화 → 명제 전체 구조, 비교 조건 |
| [docs/report/](docs/report/) | AI 활용 과정, 도전과 해결 |
| [docs/contributions/](docs/contributions/) | 사람별 기여 |
| [docs/ideation/](docs/ideation/) | 주제를 정하기 전의 후보 아이디어, 평가, 주제 결정 |
| [docs/research/](docs/research/) | 파트 A·B 조사, 쓰일 곳 조사 |
| [docs/collaboration/](docs/collaboration/) | 깃, 디스코드, 작업 보드를 정한 기록, 진행 달력 |
| [docs/plan/history/](docs/plan/history/) | 각자 만든 PRD·Todo 원본과 두 판을 합친 근거 |
| [experiments/](experiments/) | 조사와 확장 시험 코드 |
| [design/](design/) | 화면 디자인 규칙과 시안 |
| [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) | 함께 작업하는 규칙, 코드 AI가 읽는 작업 규칙 |
