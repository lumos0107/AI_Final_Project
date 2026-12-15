---
name: dev-session-log-review
description: (개발 과정용) Claude Code 세션 하나의 대화 로그를 떼어 내 정리하고, SwearBench로 사용자가 AI 때문에 얼마나 화났고 왜 화났는지(지시 무시, 같은 말 반복시킴, 요청 범위 넓힘 등) 점검한다. 작업 중 AI가 같은 잘못을 되풀이한다고 느낄 때, 또는 도전과 해결 기록에 AI가 틀린 일을 정리할 때 쓴다.
---

# 세션 로그 점검 (개발 과정용)

이 프로젝트를 개발하는 동안 AI와의 작업 세션을 점검하려고 만든 Skill입니다. 결과물(웹 화면, MCP 서버)에는 들어가지 않습니다.

## 1. 세션 하나만 떼어 내기

```
python scripts/extract_session.py --out <점검용 폴더> --session <세션 ID 또는 jsonl 경로>
```

- `--session`은 꼭 준다. 빼면 다른 프로젝트 대화를 고르지 않도록 멈춘다.
- 점검용 폴더는 저장소 밖에, 없거나 비어 있는 새 폴더로 준다. 이미 무언가 든 폴더면 지우지 않고 멈춘다.
- 점검용 폴더는 가짜 홈이다. 안에 `.claude/projects/<폴더>/<세션>.jsonl` 하나만 있다.
- `messages.md`에 사용자가 직접 친 메시지와 바로 앞 AI 답이 정리된다. 먼저 이 파일을 열어 메시지 수와 내용을 확인한다.

## 2. SwearBench 실행

SwearBench(`pip install swearbench==0.2.1`)는 홈의 `.claude/projects` 전체를 읽는다. 홈을 점검용 폴더로 바꿔 실행하면 이 세션만 본다.

1) 먼저 아무것도 보내지 않는 확인:
```
HOME=<점검용 폴더> USERPROFILE=<점검용 폴더> swearbench --dry-run
```
2) 판정 AI에 메시지를 보내기 전에 사용자에게 몇 개를 보내는지 알리고 허락을 받는다.
3) 실행. 판정은 `scripts/judge_cmd.py`가 진짜 홈의 `claude -p`로 넘긴다:
```
SWB_REAL_HOME=<진짜 홈> HOME=<점검용 폴더> USERPROFILE=<점검용 폴더> swearbench --judge command --judge-cmd "python <이 폴더>/scripts/judge_cmd.py" --out <점검용 폴더>/swearbench-out
```
   - Windows에서는 앞에 `PYTHONUTF8=1`을 붙인다. 없으면 한글 판정 요청과 보고서 쓰기가 cp949 인코딩 오류로 실패한다.
4) 결과는 `<점검용 폴더>/swearbench-out/`(report.md, results.json)에 나온다. `--out`을 빼면 지금 폴더의 `swearbench-out/`에 생기므로 꼭 준다. 한 모델에 반응이 40개 미만이면 순위는 나오지 않지만 메시지별 판정은 results.json과 report.md에 있다.

## 3. 결과 정리

- 메시지마다 분노(0~4), 누구를 향했는지(AI / 바깥 일), 화난 방식을 표로 옮긴다.
- 화난 방식은 SwearBench 분류를 그대로 쓴다: 지어냄, 범위 넓힘, 포기, 되돌림, 지시 무시, 같은 말 반복시킴, 덜 함, 모욕, 욕, 소리침, 비꼼, 느림·장황, 취향.
- AI를 향한 분노가 2 이상인 메시지는 도전과 해결 기록의 "AI가 틀린 일"에 들어갈 후보로 따로 적는다.
- `report.md`에는 사용자의 메시지가 그대로 인용된다. 공개 레포에 올리기 전에 사용자에게 보여 주고 확인받는다.
