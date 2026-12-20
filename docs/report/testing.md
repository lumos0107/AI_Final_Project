# 테스트 방법과 결과

무엇을 어떻게 확인했는지와 결과입니다.

## 1. 방법

| 무엇 | 어떻게 |
|---|---|
| 시험 | `uv run pytest`. 모델이 필요한 시험은 가짜 응답과 저장한 LLM 기록의 재생으로만 돌림 |
| 데모 정답 대조 | 데모 대화마다 판정, 근거 메시지, 전해 들은 말을 넣은 결과와 뺀 결과, 조건 찾기 답을 따로 쓴 정답과 비교 |
| 데모 재생 비교 | 데모를 가짜 응답으로 처리한 출력과, 그 DB의 LLM 기록을 재생한 출력이 바이트 단위로 같은지 비교 |
| 다른 방법으로 다시 계산 | SAT 풀이기(mcp-solver)로 데모 시점의 판정을 따로 계산해 맞댐 |
| 성질 시험과 일부러 틀리게 바꾸기 | 입력 전체에 대해 지켜야 할 규칙을 무작위 입력으로 확인(Hypothesis). 코드를 일부러 틀리게 바꾸면 시험이 실패하는지 확인 |
| 실제 세션 확인 | 맥락 없는 새 Claude Code 세션에 MCP 서버와 Skill만 붙여, 데모 대화와 [비교 조건 문서](../../docs/design/05_comparison_quantifiers.md)의 예문으로 53가지 경우(조건 모양, 날짜·시각·수량·금액 비교, "모두·누군가", 여러 번 이어진 정정, 전해 들은 말, 나눠 넣기와 새 세션에서 이어 넣기, 요약 뒤 지시 꺼내기, 도구 출력이 섞인 AI 세션, 영어 대화, Opus·Sonnet·Haiku 세 모델, 플러그인 설치)를 실제 MCP 호출로 물어봄 |
| CI | PR과 main마다 Ubuntu와 Windows에서 잠금 파일 검사, 코드 모양 검사(ruff), Lean 설치, 시험 전체, 데모 재생 비교([check.yml](../../.github/workflows/check.yml)) |

## 2. 결과

1) `uv run pytest`: 976 passed, 6 skipped(12/20, main [d3c1cba](https://github.com/lumos0107/AI_Final_Project/commit/d3c1cba), [CI 기록](https://github.com/lumos0107/AI_Final_Project/actions/runs/50624705220)). 건너뛴 6개는 실제 Claude Code를 부르는 시험 4개(`CLAUDE_CODE_LIVE=1`)와 실제 lean-lsp-mcp를 띄우는 시험 2개(`LEAN_MCP_LIVE=1`)입니다. 괄호의 환경 변수를 설정하면 실행됩니다([실행 옵션](../../docs/report/run_options.md#4-명령줄과-시험)).
2) SAT 풀이기로 따로 계산한 데모 시점 20곳이 모두 판정과 같았습니다. 코드를 일부러 틀리게 바꾼 21번은 모두 시험이 실패했습니다([#81 Agent Skill (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273789), [#81 MCP](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273020)).
3) 실제 세션 확인은 두 번 했습니다. 처음 24가지 가운데 20가지, 다음 29가지 가운데 26가지가 처음부터 사람이 읽은 답과 같았고, 결론이 나온 곳은 모두 Lean 검증을 통과했습니다. 시험이 잡지 못한 문제(첫 메시지 보류, "누구 한 명이라도"가 계산에서 빠짐, 연도 없는 날짜 보류, 조건 찾기를 부르지 않음, 고침 인용에서 거두는 말을 뺌, 작은 모델이 도구를 부르지 않음 등 13가지)를 찾았고, 10가지는 #124, 3가지는 #128에서 고쳤습니다([PR #124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128), [#80](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092449)).

## 3. 완성 기준

[PRD 10장](../../docs/plan/prd.md#10-완성-기준-이러면-성공)의 완성 기준을 [Todo 7단계](../../docs/plan/todo.md#7단계-완성-기준-점검)에서 하나씩 점검했습니다.

| 번호 | 기준 | 결과 | PR |
|---|---|---|---|
| 7-1 | 한 번에 넣은 DB와 하나씩 넣은 DB가 같음 | 통과 | [#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) |
| 7-2 | 원문, LLM 기록, 사용자 고침만으로 다시 만든 DB가 같음 | 통과 | [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) |
| 7-3 | 데모 대화마다 판정이 따로 쓴 정답과 같음 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) |
| 7-4 | 요약 뒤에도 유효한 지시가 나오고, 어긋난 AI 답변은 전제 충돌 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-5 | 전해 들은 말을 넣은 결과와 뺀 결과가 나란히 보임 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-6 | 요청 문장으로 세운 식의 결과가 같은 식을 직접 넣은 결과와 같음 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-7 | 모든 결론에 Lean 결과, 틀린 목표는 반례 | 통과 | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 7-8 | 처리 끝 검사에 걸리면 그 메시지 처리를 통째로 되돌림 | 통과 | [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) |
| 7-9 | MCP 도구의 결과가 앱과 같음 | 통과 | [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) |
| 7-10 | README만 보고 설치하고 실행할 수 있음 | 통과 | [#115](https://github.com/lumos0107/AI_Final_Project/pull/115) |

## 4. 만들기 전에 해 본 실험

| 실험 | 결과 | 기록 |
|---|---|---|
| 대화 → 단순 문장: LLM은 칸만 채우고 문장은 코드가 만듦(대화 12개, 항목 55개) | 항목이 모두 맞은 것 qwen2.5 7B 42개, GPT-6.2-Astra 55개. 대화와 정답을 같은 AI가 써서 정확도로 쓰지 않고, 틀리는 꼴을 찾는 데 씀 | [LLM 첫 시험](../../docs/research/part_a/08_llm_first_test.md), [코드와 출력](../../experiments/llm-first-test/) |
| 단순 문장 → 명제식 → 계산(대화 4개) | "X 가면 감"을 `X → 나`로 두고 확정과 미정만 답하기로 함 | [3·4단계 해 보기](../../docs/research/part_a/07_try_steps_3_4.md), [코드](../../experiments/step34-check/) |
| 한국어 문법 분석기로 단톡 말투 읽기(10문장) | 9개가 분석되지 않아 LLM으로 읽기로 함 | [남은 확인](../../docs/research/part_a/06_remaining_checks.md), [코드](../../experiments/part-a-checks/) |
| Lean으로 조건부 참석 증명 | 틀린 목표는 반례가 나오고, `bv_decide`는 300명도 2초 안 | [파트 B 조사](../../docs/research/part_b/), [코드](../../experiments/lean-check/) |
| 시간이 지나 참이 바뀌는 명제 | 시점마다 판정하는 시험만 함. 결과물에는 넣지 않음 | [코드](../../experiments/time_change/), [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) |

## 최종 설치와 재생 확인

[d3c1cba의 CI](https://github.com/lumos0107/AI_Final_Project/actions/runs/50624705220)는 Windows와 Ubuntu 모두 통과했습니다. Windows의 새 작업 폴더에서도 `uv sync --locked`로 설치하고 확인했습니다.

- 전체 기본 시험은 976개 통과, 6개 건너뜀입니다. 별도로 `LEAN_MCP_LIVE=1`을 설정하고 README 예시, 완성 기준, Lean MCP 관련 네 파일을 실행해 92개가 통과했습니다. 여기에는 실제 로컬 Lean MCP와 직접 실행을 비교한 두 시험이 포함됩니다. Claude Code 호출 세 건은 건너뛰었습니다. 두 실행의 시험은 서로 겹칩니다.
- 데모별로 미리 준비한 응답을 넣은 실행과 저장된 기록을 재생한 실행의 표준 출력을 비교했습니다. MT 8,077바이트, 도예 수업 7,237바이트, 표 지시 6,632바이트가 각각 일치했습니다. [재생 절차](../../.github/workflows/check.yml)

## 도구 사용 전후

[실제 세션 2차 기록의 M 사례](https://github.com/lumos0107/AI_Final_Project/pull/128)에서 Haiku는 도구가 연결돼 있어도 MT 질문에 직접 답했습니다. “확정이야?” 같은 질문에도 도구를 쓰도록 Skill과 서버 안내를 고쳐 다시 확인했습니다.

| 확인한 내용 | 도구 호출 전 | 지침을 고친 뒤 |
|---|---|---|
| MT에서 준호가 참석하는가 | “확정 아님”으로 답해 전언을 포함한 경우를 놓침 | 전언 포함 시 참, 제외 시 미정. 수빈 참석과 교수 불참이라는 두 가지 충분조건도 찾음 |
| 도예 수업에서 유진이 신청하는가 | 도구 미호출. 직접 답변의 판정은 비교에서 제외 | 금액을 읽는 단계에서 보류해 미정. 전언 포함 시 참인 [정답](../../examples/demo/pottery_fee_expected.json)과 차이가 남음 |

조건 계산이 정확해도 입력에서 금액이 빠지면 정답을 도출할 수 없습니다. 위 표는 같은 모델의 실제 실패를 추적한 사례입니다. 지침과 도구 사용 여부가 함께 바뀌어 도구만의 효과를 분리할 수 없습니다. 46/53도 서로 다른 모델과 문제를 포함한 최초 일치 건수입니다. 새 모델 호출 없이 기존 기록을 인용했고, 이번 실행에서는 저장된 읽기 결과로 세 데모의 [판정과 근거 대조](../../tests/test_stage_seven_criteria.py#L67-L90)를 재확인했습니다.

## 처리 시간

2026년 12월 20일 Windows, Python 3.14.10, Lean 4.36.0에서 [d3c1cba](https://github.com/lumos0107/AI_Final_Project/commit/d3c1cba)의 앱 API를 실행했습니다. 세 데모 모두 매회 새 DB를 만들고 저장된 읽기 결과를 한 메시지씩 넣었습니다. 화면 표시와 실제 모델 응답 대기 시간은 제외했습니다.

| 데모 | 메시지 수 | 한 메시지 처리 평균 | 전체 판정 중앙값 | 그중 Lean 호출 중앙값 | Lean 직접 실행 시 전체 판정 | 원격 검증 시 전체 판정 |
|---|---:|---:|---:|---:|---:|---:|
| MT | 5 | 9.0ms | 175.8ms | 172.0ms | 977.7ms | 919.1ms |
| 도예 수업 | 4 | 8.4ms | 58.1ms | 55.4ms | 848.5ms | 267.4ms |
| 표 지시 | 5 | 7.8ms | 51.5ms | 49.7ms | 851.0ms | 221.4ms |

- 기본값은 로컬 MCP입니다. 메시지 처리는 검사와 DB 저장을 포함합니다. 전체 판정에는 전언 포함·제외 계산과 검증이 들어갑니다. Lean 호출은 서버 통신까지 포함해 따로 쟀습니다.
- 각 경로에서 첫 회차를 제외하고 5회씩 집계했습니다. 최초 MT 판정은 로컬 MCP 5.25초, 직접 실행 1.07초, 원격 4.28초였습니다. 로컬 MCP는 같은 연결을 재사용합니다. 원격 서버의 부하와 네트워크 상태에 따라 결과는 달라집니다.
- MT 앞부분을 2, 3, 4, 5개 메시지까지 넣었을 때 로컬 MCP의 전체 판정 중앙값은 차례로 90.8, 130.9, 191.5, 175.8ms였습니다. 마지막 전언이 추가되면 미정인 항목도 줄어듭니다. 이 네 점으로 장문 대화의 처리 속도를 예측할 수는 없습니다.

Windows에서 로컬 MCP 측정을 마친 뒤 Python이 하위 프로세스를 정리하면서 `I/O operation on closed pipe` 경고가 나왔습니다. 판정과 검증은 모두 끝났고, 로컬 MCP 측정 36건이 기록됐습니다.

[측정 코드](../../experiments/demo_timing.py) · [회차별 원자료](../../experiments/demo_timing.csv)

저장소 루트에서 실행합니다. CSV의 `round=0`은 첫 회차입니다. 원격 호출은 선택 사항이며 공개 데모에서 생성한 Lean 파일을 지정한 서버에 보냅니다. 검증 실패나 로컬 대체 실행이 발생하면 측정을 중단합니다.

```bash
uv run python -m experiments.demo_timing --mcp
uv run python -m experiments.demo_timing
uv run python -m experiments.demo_timing --remote "https://서버주소/mcp"
```
