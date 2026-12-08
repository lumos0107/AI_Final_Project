# LLM 첫 시험 (12/4)

[08 LLM 첫 시험](../../docs/research/part_a/08_llm_first_test.md)의 코드와 출력입니다. LLM이 대화를 JSON 칸으로 옮기고, 단순 문장은 코드가 만드는 방식(03 4장의 방식 C)만 시험했습니다.

## 1. 파일

| 파일 | 내용 |
|---|---|
| `cases.py` | 대화 12개와 정답 항목 55개(Claude 작성, '해석' 표시 2개) |
| `prompt.py`, `schema.json` | 지시문, 예시 2개, JSON 스키마 |
| `run_models.py` | qwen(Ollama), GPT(Codex CLI) 실행 |
| `evaluate.py` | 짝짓기, 칸별 채점, 사람별 결론, 단순 문장 만들기 |
| `out/<모델>/dXX.json`, `_time.json` | 모델 출력과 걸린 시간 |
| `results_qwen2.5-7b.md`, `results_gpt-6.2-astra-max.md` | 대화마다 원문, 단순 문장, 맞음 여부 |

## 2. 실행

```bash
cd experiments/llm-first-test
python -I -X utf8 run_models.py qwen        # 로컬 Ollama에 qwen2.5:7b가 있어야 함
python -I -X utf8 run_models.py gpt max     # Codex CLI 로그인이 되어 있어야 함
python -I -X utf8 evaluate.py qwen2.5-7b gpt-6.2-astra-max
```

`run_models.py gpt`는 `prompts/`에 지시문을, `out/<모델>/`에 실행 로그(`dXX_log.txt`)를 함께 씁니다. 이 두 가지는 올리지 않습니다.

## 3. 올리지 않은 것

1) GPT 실행 로그(`out/gpt-6.2-astra-max/dXX_log.txt`): 실행한 PC의 경로와 세션 정보가 들어 있습니다.
2) `prompts/dXX.txt`: `cases.py`와 `prompt.py`로 `run_models.py`가 다시 만드는 파일입니다.
