# 실행 옵션

기본 실행 방법은 [README 4장](../../README.md#4-실행-방법)에 있습니다. 여기에는 다른 방법으로 실행할 때 필요한 것을 모았습니다.

## 1. 플러그인 없이 직접 등록하기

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

## 2. Lean 검증을 MCP 서버에 맡기기

앱과 MCP 서버는 Lean 파일을 Lean용 MCP 서버 [lean-lsp-mcp](https://github.com/oOo0oOo/lean-lsp-mcp)에 맡겨 그 도구(`lean_run_code`)로 실행합니다. 옵션을 붙이지 않아도 이 길로 돕니다. 명령 끝에 `--lean direct`를 붙이면 `lean` 명령을 직접 실행합니다.

```bash
uv run python -m src.app --dir dialogues
uv run python -m src.mcp_server --dir dialogues --lean direct
```

1) 따로 설치할 것은 없습니다. 처음 쓸 때 `uvx`가 lean-lsp-mcp 0.33.0을 받습니다.
2) 연결을 열어 두고 쓰므로 같은 창에서 검증을 되풀이할 때 Lean을 매번 새로 띄우지 않습니다.
3) 서버를 띄우지 못하거나 도구가 오류를 내면 직접 실행으로 돌아가고, 그 사실을 표준 오류에 한 줄 적습니다. 판정과 반례를 읽는 검사와 Lean의 재귀 한도는 두 길이 같습니다.
4) lean-lsp-mcp의 도구 가운데 질의를 바깥 검색 서버로 보내는 네 개는 끄고 띄웁니다. Lean 검증기는 식을 바깥 검색 서비스에 보내지 않습니다. 이 PC의 환경 변수 가운데 서버에 넘기는 것은 `PATH` 같은 기본 변수와 Lean 설정뿐입니다.

## 3. Lean을 깔지 않고 쓰기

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

## 4. 명령줄과 시험

| 명령 | 하는 일 |
|---|---|
| `uv run python -m src.dialogue --help` | 대화 읽기(2\~3단계) |
| `uv run python -m src.reason --help` | 판정, 요청, Lean 검증(4\~5단계) |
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

## 대화 데이터 관리

앱은 기본적으로 `dialogues` 폴더를 쓰며 `--dir`로 바꿀 수 있습니다. 플러그인은 홈 폴더 아래 `.dialogue-propositions/dialogues`를 사용합니다.

앱과 플러그인 모두 원문과 읽기 기록을 PC의 대화별 `.sqlite` 파일에 저장합니다. 새 대화의 해석에는 앱에서 Claude Code를, 플러그인에서는 연결한 AI를 씁니다. 플러그인의 원격 Lean 서버에는 원자 ID로 만든 검증 파일만 보냅니다. 대화를 지우려면 앱과 해당 MCP 서버를 종료하고, 필요한 기록을 백업한 뒤 해당 대화의 DB 파일만 삭제하세요. AI 서비스에 남은 기록은 별도로 관리해야 합니다.
