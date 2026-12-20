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
2) SAT 풀이기로 따로 계산한 데모 시점 20곳이 모두 판정과 같았습니다([코드와 결과](../../experiments/sat-check/)). 코드를 일부러 틀리게 바꾼 21번은 모두 시험이 실패했습니다([#81 Agent Skill (추가)](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273789), [#81 MCP](https://github.com/lumos0107/AI_Final_Project/issues/81#issuecomment-7667273020)).
3) 실제 세션 확인은 두 번 했습니다. 처음 24가지 가운데 20가지, 다음 29가지 가운데 26가지가 처음부터 사람이 읽은 답과 같았고, 결론이 나온 곳은 모두 Lean 검증을 통과했습니다. 시험이 잡지 못한 문제(첫 메시지 보류, "누구 한 명이라도"가 계산에서 빠짐, 연도 없는 날짜 보류, 조건 찾기를 부르지 않음, 고침 인용에서 거두는 말을 뺌, 작은 모델이 도구를 부르지 않음 등 13가지)를 찾았고, 10가지는 #124, 3가지는 #128에서 고쳤습니다([PR #124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128), [#80](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092449)).
4) 그 밖에 PR마다 따로 확인한 것은 아래와 같습니다. 자세한 방법은 각 PR의 「어떻게 확인했나」에 있습니다.

| 무엇 | 어떻게, 얼마나 | 결과 | PR |
|---|---|---|---|
| 나눠 넣기 | 대화 네 개를 나누는 모든 경우 48가지(16, 8, 16, 8)에서 DB의 구조와 모든 표를 비교 | 모두 같음 | [#109](https://github.com/lumos0107/AI_Final_Project/pull/109) |
| 앱·MCP가 쓰는 함수로 넣기 | 네 대화의 22곳에서 한 번에 넣은 DB와 비교 | 모두 같음 | [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) |
| 다시 만들기 | 원문, LLM 기록, 사용자 고침만 남긴 DB에서 다시 만듦(대화 네 개) | 원래 DB와 같음 | [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) |
| 잘못된 입력 | 거절하는 까닭과 DB에 남는 내용을 보는 시험 113개 | 1\~3단계 커버리지 93% → 99%. 시험이 지나가지 않던 줄 122개 → 26개 | [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) |
| 새 대화 | 무작위 40개와 고정 8개. 기대하는 식을 따로 만들고 모든 참·거짓 배정을 따져 판정, 근거, 조건 찾기, 충돌 묶음과 비교 | 모두 같음 | [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) |
| 데모 정답 | 명제 10개를 사람이 쓴 정답과 비교. 시점 10곳의 판정, 근거, 충돌, 조건 찾기도 비교 | 모두 같음 | [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) |
| 무작위 계산 | 명제 묶음 400개를 모든 경우를 따진 답과 비교 | 어긋남 0건 | [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) |
| 계산과 Lean | 무작위 식 80개를 비교. 무작위 입력 200개로 전체 판정과 식 넣기를 800번 실행 | 모두 같고 Lean 통과 | [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) |
| 요청을 식으로 | 코드를 보지 않고 프롬프트만 본 AI에게 요청 9개, 실제 Claude Code에 요청 3개 | 12개 모두 Lean 통과 | [#90](https://github.com/lumos0107/AI_Final_Project/pull/90), [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| MCP와 앱 | 데모 세 편에서 메시지, 활성 명제, 판정을 비교 | 같음 | [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) |
| Lean 검증 서버 | 데모의 Lean 파일과 무작위로 바꾼 300개, 명령 낱말을 여섯 꼴로 끼운 762개, 바르게 쓴 129개 | 바른 것은 모두 받고 끼운 것은 모두 거절 | [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) |
| 서버 시간 | 올린 서버로 전체 판정 | 처음 한 번 35초, 그다음 5초 안쪽 | [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) |
| 실제 Claude Code로 앱과 MCP 쓰기 | 새 대화를 넣고 "답변에 표를 넣어도 돼?"를 물음 | 거짓, Lean 통과(앱은 8/8) | [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) |
| 실제 Claude Code로 도예 수업 데모 | 고치기 전과 뒤를 비교. 플러그인으로도 앞뒤 두 번씩 | 고치기 전에는 모두 조건이 빠짐. 고친 뒤에는 정답과 같음 | [#122](https://github.com/lumos0107/AI_Final_Project/pull/122), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) |
| README만 보고 실행 | 새 폴더에서 설치하고 데모 판정 | README 2장 표와 같음, Lean 62/62 | [#115](https://github.com/lumos0107/AI_Final_Project/pull/115), [#116](https://github.com/lumos0107/AI_Final_Project/pull/116) |

코드를 일부러 틀리게 바꿔 시험이 실패하는지도 새 시험을 더할 때마다 봤습니다. 있던 시험은 통과했지만 새 시험은 잡아낸 것들입니다.

| 일부러 넣은 버그 | 잡아낸 PR |
|---|---|
| 판정이 미정을 참으로 냄, 「k명 이상」을 「k명 초과」로 계산, 조건 찾기가 빈 목록을 냄, 전해 들은 말 표시를 지움 | [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) |
| 다시 만든 DB에 원래 DB의 문장, 원자 이름, 단순 문장 글을 베껴 넣음 | [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) |
| 거절하는 줄 다섯 곳을 지움 | [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) |
| MCP 판정에서 근거나 Lean 확인 목록을 지움, 전해 들은 말을 뺀 결과를 넣은 자리에 둠 | [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) |
| 원문 앞뒤 공백을 다듬음, 읽기에 실패한 메시지를 DB에서 지움 | [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) |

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

## 4. 해 본 실험

| 실험 | 결과 | 기록 |
|---|---|---|
| 대화 → 단순 문장: LLM은 칸만 채우고 문장은 코드가 만듦(대화 12개, 항목 55개) | 항목이 모두 맞은 것 qwen2.5 7B 42개, GPT-6.2-Astra 55개. 대화와 정답을 같은 AI가 써서 정확도로 쓰지 않고, 틀리는 꼴을 찾는 데 씀 | [LLM 첫 시험](../../docs/research/part_a/08_llm_first_test.md), [코드와 출력](../../experiments/llm-first-test/) |
| 단순 문장 → 명제식 → 계산(대화 4개) | "X 가면 감"을 `X → 나`로 두고 확정과 미정만 답하기로 함 | [3·4단계 해 보기](../../docs/research/part_a/07_try_steps_3_4.md), [코드](../../experiments/step34-check/) |
| 한국어 문법 분석기로 단톡 말투 읽기(10문장) | 9개가 분석되지 않아 LLM으로 읽기로 함 | [남은 확인](../../docs/research/part_a/06_remaining_checks.md), [코드](../../experiments/part-a-checks/) |
| Lean으로 조건부 참석 증명 | 틀린 목표는 반례가 나오고, `bv_decide`는 300명도 2초 안 | [파트 B 조사](../../docs/research/part_b/), [코드](../../experiments/lean-check/) |
| LLM이 칸만 채우기와 식을 바로 쓰기 비교(대화 15개, qwen2.5 7B) | 정답 식 47개 가운데 칸 방식 26개, 바로 쓰기 21개가 같음. 검사에 걸려 보류한 것은 8개와 5개, 처리 실패는 0개와 2개. 대화가 적고 정답도 사람이 확인하기 전이라 우열로 보지 않음. 옛 계획의 실험이라 코드는 main에 없음 | [#77](https://github.com/lumos0107/AI_Final_Project/pull/77) |
| 같은 비교를 GPT-6.2-Astra API로 MT 대화에 한 번씩 | 둘 다 첫 검사를 통과. 칸 방식 21.6초, 바로 쓰기 16.1초 | [#77](https://github.com/lumos0107/AI_Final_Project/pull/77) |
| 시간이 지나 참이 바뀌는 명제 | 사람이 바뀐 때를 표시하면 시점 네 곳에서 그때의 답이 나오고 Lean도 통과함. 결과물에는 넣지 않음 | [코드](../../experiments/time_change/), [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) |

## 5. 고칠 때마다 확인한 것

버그를 고칠 때는 문제가 나는 입력이나 시험을 먼저 만들고, 고친 뒤 같은 것과 시험 전체를 다시 돌렸습니다.

| 고친 것 | 고치기 전 | 고친 뒤 | PR |
|---|---|---|---|
| 1\~3단계를 코드를 쓰지 않은 AI가 점검한 지적 47건 | 받아들인 것을 시험으로 재현 | 재현한 시험이 모두 통과. 성질 시험 10개를 더함 | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) |
| CI가 Lean 시험을 건너뛰고도 통과로 나옴 | Lean이 없으면 12개를 건너뜀 | Lean이 없으면 실패로 끝남. 두 운영체제에서 모두 실행 | [#100](https://github.com/lumos0107/AI_Final_Project/pull/100) |
| 문장의 생성 순번이 틀려도 처리 끝 검사를 통과 | 틀린 순번 세 가지를 넣어도 통과 | 세 가지 모두 걸리고 그 메시지 처리를 되돌림 | [#101](https://github.com/lumos0107/AI_Final_Project/pull/101) |
| 단계 점검이 데모와 Linux 경로를 놓침 | 새 시험 5개 실패 | 모두 통과 | [#103](https://github.com/lumos0107/AI_Final_Project/pull/103) |
| 「안 가」라고 다시 말해도 앞 약속이 남음 | 새 시험 3개 실패 | 모두 통과 | [#104](https://github.com/lumos0107/AI_Final_Project/pull/104) |
| 6단계 앱과 MCP에서 리뷰가 찾은 결함(대화를 바꿔도 옛 답을 씀, 시간 제한이 지나도 끝나지 않음 등) | 시험은 통과했지만 결함을 재현. 제한 2초인데 15초 걸림 | 늦게 온 답을 거르고 2.1초에 끝남 | [#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#97](https://github.com/lumos0107/AI_Final_Project/pull/97), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#99](https://github.com/lumos0107/AI_Final_Project/pull/99) |
| Lean MCP 연결이 시간 초과 뒤 90초 멈춤 | 시험용 서버로 재현 | 같은 시험이 3.5초에 통과 | [#107](https://github.com/lumos0107/AI_Final_Project/pull/107) |
| 안내 문구가 바뀌어 main CI 실패 | 두 운영체제에서 2개 실패 | 885개 통과 | [#113](https://github.com/lumos0107/AI_Final_Project/pull/113) |
| 묶을 조건이 빠진 채 판정 | 실제 모델의 답이 정답과 다름 | 같은 응답으로 정답과 같음. 일부러 틀리게 바꾼 7가지를 모두 잡음 | [#122](https://github.com/lumos0107/AI_Final_Project/pull/122), [받은 응답 원본](../../experiments/real-read-check/) |
| Skill에 묶기 규칙이 없어 조건이 빠짐 | 실제 Claude Code로 2번 모두 틀림 | 2번 모두 정답과 같음 | [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) |
| 실제 세션 1차에서 찾은 10가지 | 24가지 가운데 20가지 맞음 | 문제가 났던 6가지를 다시 돌려 확인 | [#124](https://github.com/lumos0107/AI_Final_Project/pull/124) |
| Lean 검증 서버가 끼워 넣은 명령을 받음 | 새 시험 4개 실패 | 762개 모두 거절, 바른 129개는 받음 | [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) |
| 실제 세션 2차에서 찾은 3가지 | 29가지 가운데 26가지 맞음 | 새 세션에서 다시 돌려 확인 | [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) |
| 「맡아 줄래?」에 「내가 맡을게」로 답한 약속이 사라짐(리뷰에서 찾음) | 활성 명제 0개 | 같은 대화에서 약속이 남음 | [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) |

PR을 올리기 전에는 새 폴더에 꺼내 잠금 파일, 코드 모양, 시험 전체, 데모 재생, 정답 파일 변경 같은 12가지를 단계 점검 Skill로 다시 봤습니다([#93](https://github.com/lumos0107/AI_Final_Project/pull/93)). 통과한 시험은 12/14 697개, 12/18 885개, 12/20 976개로 늘었습니다.

## 최종 설치와 재생 확인

[d3c1cba의 CI](https://github.com/lumos0107/AI_Final_Project/actions/runs/50624705220)는 Windows와 Ubuntu 모두 통과했습니다. Windows의 새 작업 폴더에서도 `uv sync --locked`로 설치하고 확인했습니다.

- 전체 기본 시험은 976개 통과, 6개 건너뜀입니다. 별도로 `LEAN_MCP_LIVE=1`을 설정하고 README 예시, 완성 기준, Lean MCP 관련 네 파일을 실행해 92개가 통과했습니다. 여기에는 실제 로컬 Lean MCP와 직접 실행을 비교한 두 시험이 포함됩니다. Claude Code 호출 세 건은 건너뛰었습니다. 두 실행의 시험은 서로 겹칩니다.
- 데모별로 미리 준비한 응답을 넣은 실행과 저장된 기록을 재생한 실행의 표준 출력을 비교했습니다. MT 8,077바이트, 도예 수업 7,237바이트, 표 지시 6,632바이트가 각각 일치했습니다. [재생 절차](../../.github/workflows/check.yml)

## 추가 분석

- [처리 시간 측정](performance.md)에서 세 데모의 첫 실행과 반복 실행을 비교하고, 검증 경로별 통계와 재현 명령을 제공합니다.
- [AI의 도구 사용 전후](comparison.md)에서 MT와 도예 수업의 실제 응답을 정답과 비교하고 오류가 발생한 단계를 짚었습니다.
