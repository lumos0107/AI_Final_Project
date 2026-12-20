# AI_Final_Project

인공지능 프로그래밍 기말 프로젝트 저장소입니다. 주제는 **다중 사용자 대화의 수학적 명제 분석**입니다(11/30 회의에서 정함, [이슈 #5](https://github.com/lumos0107/AI_Final_Project/issues/5)).

## 1. 주제

여러 사람이 글로 나눈 한국어 대화(단톡, 문의 등)에서 조건이 붙은 약속·주장과 전해 들은 말을 발언마다 단순 문장과 명제식으로 옮겨 계산하고, "그래서 결국 무엇이 정해졌는지"를 원문 메시지와 Lean 검증까지 이어서 보여 줍니다. 시연은 모임 참석 예로 합니다.

1) 풀려는 문제: 단톡방에서 "수빈이 가면 나도 감", "교수님 안 오시면 ㄱㄱ"처럼 조건이 꼬리를 물고, 그 사이에 "교수님 못 오신대요" 같은 전해 들은 말이 섞이면 결국 무엇이 정해졌는지 사람도 헷갈립니다. LLM에게 물어도 조건이 여러 단계로 엮이거나 "~일 때만"의 방향이 들어가면 틀리기 쉽습니다.
2) 푸는 방법: LLM은 발언을 정해진 칸(JSON)에 옮기는 데까지만 씁니다. 단순 문장, 명제식, 결론은 코드 규칙과 명제 계산이 내고, Lean으로 검증합니다. 같은 칸이면 늘 같은 결론이 나옵니다.
3) 다루는 범위: 참·거짓으로 말할 수 있는 약속과 주장, 그리고 인원·금액 같은 수량 조건입니다. 예: "입금 확인되면 바로 발송할게요", "세 명 이상 모이면 나도 갈게". "모든", "어떤 사람" 같은 1차 논리는 다루지 않습니다.
4) 내세우는 점: 조건부 참석을 논리로 푸는 생각은 특허와 연구에 이미 있습니다. 우리는 실제 한국어 단톡에서 전해 들은 말을 켜고 끈 차이와, 확정에 필요한 조건을 원문과 검증까지 이어 보여 주는 것으로 좁혔습니다.

## 2. 예: MT 참석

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

## 3. 처리 흐름

```mermaid
flowchart LR
    A["단톡 대화"] --> B["칸(JSON)<br>LLM"]
    B --> C["단순 문장<br>명제식<br>코드 규칙"]
    C --> D["판정<br>조건 찾기"]
    D --> E["Lean 검증"]
    D --> F["데스크톱 앱"]
    D --> G["MCP 도구"]
```

1) LLM은 대화를 칸에 옮기는 데까지만 씁니다. 그 뒤는 모두 코드 규칙입니다.
2) 판정은 사람마다 확정 참석, 확정 불참, 미정 가운데 하나이고, 전제가 서로 부딪히면 결론 대신 "전제 충돌"과 부딪힌 발언을 보여 줍니다.
3) 데스크톱 앱과 MCP 도구는 같은 함수와 같은 대화 DB를 씁니다. 앱에서는 내 PC의 Claude Code가, MCP에서는 연결한 AI 앱의 에이전트가 메시지를 칸에 옮깁니다.

## 4. 만드는 것

### 가. 데스크톱 앱

내 PC에서 여는 앱 창입니다. 메시지 읽기와 요청의 식 세우기는 이 PC에 로그인한 Claude Code가 하고, 앱은 API 키나 비밀번호를 다루지 않습니다. 저장한 데모는 Claude Code 없이 열립니다. 핵심 기능은 [PRD 4장](docs/plan/prd.md)에 있습니다.

1) 원문 옆에 문장마다 단순 문장, 명제식, "보류"와 이유, 전해 들은 말 표시
2) 지금 유효한 활성 명제와 근거 메시지, 원자의 한글 대응표
3) 요청을 넣으면 세운 식과 판정, 전해 들은 말을 넣은 결과와 뺀 결과를 나란히
4) "참이 되려면?": 확정에 충분한 조건
5) Lean 검증 결과와 반례

### 나. MCP 도구와 Skill

다른 AI 앱(Claude Code 등)에 MCP 서버를 등록하면 그 앱의 에이전트가 같은 대화 DB에 메시지를 넣고 판정을 받습니다. 서버는 LLM을 부르지 않고, 읽을 거리와 출력 형식을 돌려준 뒤 에이전트가 읽은 결과를 검사해 기록합니다.

| 도구 | 하는 일 |
|---|---|
| `list_dialogues`, `create_dialogue` | 대화 목록 보기, 새 대화 만들기 |
| `add_message`, `get_messages` | 메시지 넣기(읽기는 에이전트가 함), 메시지별 결과 보기 |
| `get_active_premises` | 지금 유효한 명제를 근거 메시지와 함께 꺼내기 |
| `ask`, `judge_dialogue` | 요청 하나의 판정, 판정할 대상 전체의 판정 |
| `check_formula`, `find_condition` | 세운 식 바로 계산하기, "참이 되려면?" |

[skills/dialogue-propositions/](skills/dialogue-propositions/)는 AI 앱이 이 도구를 언제, 어떤 순서로 부를지 적은 Skill입니다. 세션에서 받은 지시를 넣어 두고, 대화가 요약된 뒤에 지금 유효한 지시를 다시 꺼내 씁니다.

### 다. 만들지 않는 것

결론을 LLM이 쓰는 것, 1차 논리("모든", "어떤 사람"), 자유 문장 질문, 카카오톡 연동, 챗봇, 모바일 앱은 첫 판에서 만들지 않습니다. 전체 목록은 [PRD 5장](docs/plan/prd.md)에 있습니다.

## 5. 문서 위치

| 위치 | 내용 |
|---|---|
| [docs/plan/](docs/plan/) | 12/9에 확정한 PRD와 Todo. 먼저 읽을 곳 |
| [docs/plan/history/](docs/plan/history/) | 각자 만든 PRD와 Todo 원본, 두 판을 합친 근거 |
| [docs/design/01_roles.md](docs/design/01_roles.md) | 역할 분담(파트 A, 파트 B) |
| [docs/research/part_a/](docs/research/part_a/) | 파트 A 조사: 대화 → 단순 문장 → 명제식, 3·4단계 시험, LLM 첫 시험 |
| [docs/research/part_b/](docs/research/part_b/) | 파트 B 조사: 요청 수학화와 Lean 검증 |
| [docs/research/uses/](docs/research/uses/) | 활용처 조사: MCP, 서비스, 앱, 새 분야, 비슷한 것과 위험 |
| [docs/ideation/](docs/ideation/) | 주제를 정하기 전의 후보 아이디어와 평가 |
| [docs/collaboration/](docs/collaboration/) | 깃, 디스코드, 작업 보드를 정한 기록 |
| [experiments/](experiments/) | 조사 때 돌린 시험 코드와 결과 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 함께 작업하는 규칙(이슈, 브랜치, 커밋, 리뷰, 일정) |

## 6. 일정과 팀

| 무엇 | 언제 |
|---|---|
| 기능 PR 합치기 | 12/16 |
| 마감(main에 합치기 완료) | 12/20 23:59 |
| 발표 | 12/23 |

1) lumos0107: 파트 A(대화 → 단순 문장 → 명제식)
2) lgosoup: 파트 B(요청 수학화와 Lean 검증)
3) AI와 함께 만들며, AI가 쓴 커밋 표시와 AI가 틀린 곳을 바로잡은 기록은 [CONTRIBUTING.md](CONTRIBUTING.md) 3장과 `ai-mistake` 라벨로 남깁니다.

## 7. 실행 방법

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
