# SAT 풀이기로 판정 다시 계산하기 (12/13)

데모 대화 세 편의 판정을 Lean이나 우리 계산 코드가 아닌 다른 도구(SAT 풀이기 Glucose3)로 따로 계산해, 사람이 만든 정답과 맞대 본 기록입니다. 확인 지점 10곳에서 전언을 넣을 때와 뺄 때를 각각 보아 모두 20건입니다.

## 1. 결과

20건 모두 정답과 같았습니다(`mismatches`가 빈 목록). 충돌인지, 참·거짓·미정 가운데 무엇인지, 미정일 때 정답에 적은 두 배정이 실제로 가능한지를 함께 봅니다.

12/20에 main(`a70774d`)에서 다시 돌렸을 때도 사례와 결과가 12/13 파일과 같았습니다.

## 2. 파일

| 파일 | 내용 |
|---|---|
| `build_cases.py` | 데모를 메시지 하나씩 넣고, 확인 지점마다 DB에 남은 식과 정답을 JSON으로 묶음 |
| `cases.json` | 위 코드가 만든 사례 20건 |
| `sat_check.py` | 사례마다 충돌과 판정을 SAT로 계산해 정답과 비교 |
| `sat_result.json` | 위 코드의 출력 |

12/13에는 MCP 서버 mcp-solver에서 돌렸습니다. 여기에는 사례를 코드 안에 적는 대신 파일에서 읽도록 바꿔 넣었습니다.

## 3. 실행

저장소 맨 위 폴더에서 돌립니다. LLM은 부르지 않습니다.

```bash
uv run python -X utf8 experiments/sat-check/build_cases.py cases_new.json
uv run --with python-sat python -X utf8 experiments/sat-check/sat_check.py experiments/sat-check/cases.json
```
