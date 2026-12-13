---
name: dev-anger-check
description: (개발 과정용) 사용자 메시지에 욕이 늘어날 때, 사용자가 왜 화났는지와 AI가 무엇을 잘못했는지를 SwearBench로 판정해 짧게 보고한다. "[anger-check]" 알림이 붙었거나 사용자가 연달아 욕을 할 때, 지금 하던 일을 멈추지 않고 백그라운드 서브에이전트로 돌린다.
---

# 분노 점검 (개발 과정용)

이 프로젝트를 개발하는 동안 AI가 같은 잘못을 되풀이하는지 알아차리려고 만든 Skill입니다. 결과물(웹 화면, MCP 서버)에는 들어가지 않습니다.

## 왜 욕인가

사용자가 따로 설명하지 않아도 기분이 드러나는 가장 분명한 지표가 욕이다. 욕으로 분노를 재는 공개 벤치마크(SwearBench)도 있다. 그래서 같은 문제가 계속 나올 때 AI가 "지금 문제가 생겼다"는 것을 알아차리는 신호로 욕을 쓴다. 이 Skill은 세션 로그 점검(`dev-session-log-review`, 세션 하나만 떼어 정리)과 SwearBench 판정을 묶어 자동으로 돌리는 판이다.

## 1. 언제, 어떻게 돌리나

- `scripts/anger_signal.py`(UserPromptSubmit hook)가 욕이 늘어난 메시지에 "[anger-check]" 알림을 붙인다. 조건은 한 메시지에 욕 2개 이상, 또는 최근 3개 메시지 가운데 2개 이상에 욕. 한 번 알린 뒤 5개 메시지 동안은 다시 알리지 않는다. 메시지 원문은 저장하지 않는다.
- 알림이 없어도 사용자가 연달아 욕을 하면 돌린다.
- 메인 작업은 그대로 한다. 이 Skill은 Agent 도구로 백그라운드 서브에이전트(`run_in_background: true`)에 맡긴다.
- 판정 요청은 사용자 메시지를 이 PC의 `claude -p`로 보낸다. 이미 판정한 메시지는 캐시에 있어 다시 보내지 않는다. 처음 쓰기 전에 사용자에게 자동 실행을 허락받는다.

서브에이전트에게 줄 지시(경로를 채워서):

```
1) python "<이 폴더>/scripts/run_check.py" --transcript "<세션 로그 경로>" 를 실행한다.
2) 출력된 report(angry.md)를 읽는다. 최근 메시지부터 본다.
3) 분노 메시지마다: 사용자가 무엇 때문에 화났는지, 바로 앞에서 AI가 무엇을 했는지(지시 무시, 같은 말 반복시킴, 범위 넓힘, 지어냄, 덜 함 등)를 한두 줄로 쓴다.
4) 도전과 해결 기록에서 같은 잘못이 이미 있는지 찾아 "N번 반복"인지 적는다.
5) 10줄 안의 한국어로 돌려준다. 사용자 메시지를 길게 인용하지 않는다.
```

## 2. 보고

- 서브에이전트 결과가 오면, 메인은 지금 답의 끝에 "분노 점검" 한 단락으로 짧게 붙인다. 하던 일을 끊지 않는다.
- 쓰는 것: 사용자가 화난 이유, AI가 한 잘못, 같은 잘못이 반복인지, 바로 고칠 것 하나.
- 변명하지 않는다. 잘못이 맞으면 도전과 해결 기록에 적는다(반복이면 "N번 반복").
- `report/angry.md`에는 사용자 메시지가 그대로 들어 있으므로 레포에 올리지 않는다.

## 3. 설치

1) SwearBench: 아래 한 줄로 `<LOCALAPPDATA>/anger-check/venv`를 만들고 `swearbench==0.2.1`을 설치한다. `<LOCALAPPDATA>`는 `LOCALAPPDATA` 환경 변수가 가리키는 폴더다. 환경 변수는 Python이 읽으므로 PowerShell, Git Bash, cmd에서 똑같이 쓴다.

```
python -c "import os, subprocess, venv; d = os.path.join(os.environ['LOCALAPPDATA'], 'anger-check', 'venv'); venv.create(d, with_pip=True); subprocess.run([os.path.join(d, 'Scripts', 'python.exe'), '-m', 'pip', 'install', 'swearbench==0.2.1'], check=True)"
```

2) hook 등록: 프로젝트의 `.claude/settings.local.json`(레포에 올리지 않음)에 아래를 더한다. 훅 파일이 없는 브랜치(예: main)로 바꿔도 입력이 막히지 않도록, 파일이 있을 때만 실행한다.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "python -c \"import os, runpy; p = os.path.join(os.environ.get('CLAUDE_PROJECT_DIR', '.'), '.claude', 'skills', 'dev-anger-check', 'scripts', 'anger_signal.py'); os.path.isfile(p) and runpy.run_path(p, run_name='__main__')\"", "timeout": 10 } ] }
    ]
  }
}
```

3) 판정 캐시는 `<LOCALAPPDATA>/anger-check/home/.cache`에 쌓인다. 실행마다 `<LOCALAPPDATA>/anger-check/runs/<시각>-<무작위>/`가 새로 생기고, 그 안에 가짜 홈과 결과(`report/angry.md`)가 있다.
4) 판정기 `scripts/judge_cmd.py`는 진짜 홈의 `claude -p`로 넘긴다. Windows는 `PYTHONUTF8=1`이 필요하고, `run_check.py`가 넣는다.
