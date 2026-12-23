# 다중 사용자 대화의 수학적 명제 분석(팀: 원조 예절 맛집 팀장: 강현규, 팀원: 강승준)

> 단톡방의 "네가 가면 나도 가"를 계산해 누가 가는지 답하고, 그 답을 수학 증명 도구로 확인합니다.

![전해 들은 말을 넣은 결과와 뺀 결과를 나란히 보인 앱 화면](docs/report/images/app_2_judgment.png)

단톡방 대화나 AI와의 작업 대화를 넣으면, 말을 한 줄씩 명제로 바꿔 **무엇이 정해졌는지** 계산하고 **어느 말이 근거인지** 함께 보여 주는 프로그램입니다. 계산한 결론은 수학 증명 도구인 Lean으로 한 번 더 확인합니다.

## 왜 필요한가

LLM은 다음에 올 말을 **확률로 골라** 글을 만듭니다. 그래서 대화 요약을 맡기면 두 가지 문제가 생깁니다.

1) **환각:** 대화에 없던 말을 지어내거나, "교수님 안 오시면 감"을 "감"으로 바꿔 놓기도 합니다.
2) **매번 다른 요약:** 같은 대화를 넣어도 요약할 때마다 내용이 달라질 수 있습니다. 어제는 있던 조건이 오늘은 빠질 수 있습니다.

이 프로그램은 결론을 확률이 아니라 **계산**으로 냅니다.

| | LLM 요약 | 이 프로그램 |
|---|---|---|
| 결론을 내는 방법 | 확률 | 명제 계산 |
| 같은 내용을 다시 물으면 | 달라질 수 있음 | 같은 명제면 항상 같은 결론 |
| 없는 내용 | 지어낼 수 있음 | 저장된 명제로만 계산하고, 모자라면 "미정" |
| 확인 | 원문을 다시 읽어야 함 | 근거 메시지와 Lean 검증 |

말을 읽어 명제로 옮기는 일에는 LLM을 씁니다. 대신 정해진 칸만 채우게 하고, 그 결과를 원문과 함께 저장해 사람이 확인할 수 있게 했습니다.

---

인공지능 프로그래밍 기말 프로젝트 · 강승준([lumos0107](docs/contributions/lumos0107.md)), 강현규([lgosoup](docs/contributions/lgosoup.md)) · 2026.11.18 ~ 12.20 · **[발표 자료(PPT)](docs/presentation/%EB%8B%A4%EC%A4%91%20%EC%82%AC%EC%9A%A9%EC%9E%90%20%EB%8C%80%ED%99%94%EC%9D%98%20%EC%88%98%ED%95%99%EC%A0%81%20%EB%AA%85%EC%A0%9C%20%EB%B6%84%EC%84%9D_%EC%B5%9C%EC%A2%85.pptx)**

| 만든 것 | 만든 과정 | 돌아보기 |
|---|---|---|
| [1. 주제](#1-주제)<br>[2. 동작 예와 시연](#2-동작-예와-시연)<br>[3. 기술 구조](#3-기술-구조)<br>[4. 실행 방법](#4-실행-방법) | [5. 테스트 방법과 결과](#5-테스트-방법과-결과)<br>[6. AI 활용 과정](#6-ai-활용-과정)<br>[7. 도전과 해결](#7-도전과-해결)<br>[8. 시작부터 마감까지](#8-시작부터-마감까지) | [9. 역할 분담](#9-역할-분담)<br>[10. 협업 규칙](#10-협업-규칙)<br>[11. 한계와 회고](#11-한계와-회고)<br>[12. 모든 기록](#12-모든-기록)<br>[13. 발표 자료](#13-발표-자료) |

## 1. 주제

### 가. 본 적 없는 것

**한 문장 정의**

> 사람끼리의 대화와 AI와의 작업 세션을 메시지마다 명제로 바꿔 쌓아 두고, 무엇이 정해졌는지, 원하는 결과가 되려면 무엇이 필요한지, 지켜야 할 지시를 AI가 어겼는지를 LLM이 아니라 명제 계산이 답하고 Lean이 검증한다.

이미 있는 것과는 이렇게 다릅니다.

1) **서비스:** 회의 요약 서비스 9개와 카카오톡 카나나의 공개 설명을 찾아보니 요약과 할 일 정리까지였습니다. 사람들이 서로 건 조건을 계산해 결론을 내는 기능은 확인하지 못했습니다.
2) **연구:** 대화를 논리식으로 바꿔 푸는 연구는 찾아본 범위에서 모두 한 사람의 대화를 다뤘습니다. 우리는 여러 사람의 조건, 전해 들은 말, 번복이 섞인 대화를 다룹니다.
3) **특허:** "네가 가면 나도 감"을 따지는 생각은 2005년 미국 특허에 이미 있습니다. 평소 말투의 단체 대화를 읽는 일부터 증명 도구로 확인하는 일까지 이은 것은 찾지 못했습니다.

찾아본 목록과 못 본 곳, 주제를 고른 까닭은 [주제 결정](docs/ideation/05_decision.md)에 있습니다.

### 나. 풀려는 문제

1) 여럿이 나눈 대화에는 "네가 가면 나도 가", "교수님 못 오신대", "아니다, 갈게" 같은 말이 섞입니다. 읽고 나서도 결국 누가 가는지 헷갈립니다.
2) AI와 오래 작업하면 앞부분이 요약되면서 앞에서 한 지시가 빠집니다. AI가 지시를 어겨도 알아채기 어렵습니다.
3) LLM에게 결론까지 물으면 조건이 여러 단계로 엮일 때 틀리기 쉽습니다. 그래서 LLM에게는 말을 읽는 일만 맡기고, 결론은 계산으로 냅니다.

### 다. 정의와 기능

| 정의한 말 | 만든 기능 |
|---|---|
| 무엇이 정해졌는지 | 참, 거짓, 미정과 근거 메시지. 전해 들은 말을 넣은 결과와 뺀 결과를 나란히 보임 |
| 원하는 결과가 되려면 무엇이 필요한지 | "참이 되려면?"을 누르면 더 필요한 조건을 찾음 |
| 지시를 AI가 어겼는지 | 지시와 어긋난 AI 답변을 전제 충돌로 보임 |
| LLM이 아니라 명제 계산과 Lean | LLM은 말을 읽고 물음을 식으로 옮기기만 함. 결론마다 Lean 확인 결과가 붙음 |

## 2. 동작 예와 시연

### 가. MT에 누가 가나

| 번호 | 말한 사람 | 메시지 |
|---|---|---|
| m1 | 민수 | 이번 주 금요일 MT 갈 사람? |
| m2 | 지현 | 수빈이 가면 나도 감 |
| m3 | 수빈 | ㅇㅇ 교수님 안 오시면 ㄱㄱ |
| m4 | 준호 | 지현이랑 수빈이 둘 다 가면 나도 |
| m5 | 조교 | 교수님 이번엔 못 오신대요 |

조교가 전한 말(m5)을 믿으면 세 사람이 확정되고, 믿지 않으면 아무도 확정되지 않습니다. 괄호 안이 근거 메시지입니다.

| 전언 m5 | 확정 참석 | 미정 |
|---|---|---|
| 켬 | 수빈(m3·m5), 지현(m2·m3·m5), 준호(m2·m3·m4·m5) | 민수 |
| 끔 | 없음 | 수빈, 지현, 준호, 민수 |

맨 위의 화면이 이 대화를 앱에 넣은 결과입니다.

### 나. 시연

[실행 영상 보기(7분 20초)](docs/report/video/run.mp4) · 설치, 명령줄 실행, 앱, Claude Code에 MCP 서버를 붙여 단톡방 대화 묻기, AI 세션 지시 추적 순서입니다.

![도예 수업 참가비 대화를 앱에서 판정하고 "참이 되려면?"으로 조건을 찾는 장면](docs/report/images/demo_app.gif)

전해 들은 말을 뺀 결과에서 준호의 "참이 되려면?"을 눌러 보세요. 수빈의 참석만 확인해도 충분합니다. 수빈이 가면 지현도 가고(m2), 둘이 가면 준호도 가기 때문입니다(m4). 교수님이 안 오시는 것이 확인돼도 됩니다(m3).

![준호의 참석이 참이 되려면 필요한 조건 두 가지를 찾은 화면](docs/report/images/app_3_condition.png)

앱에서 바로 열어 볼 수 있는 대화는 세 편입니다.

| 대화 | 볼 것 |
|---|---|
| [MT](examples/demo/mt.json) | 이어지는 조건, 전해 들은 말, "참이 되려면?" |
| [도예 수업 참가비](examples/demo/pottery_fee.json) | 나눠 보낸 조건 묶기, 금액 비교, 모르는 것은 보류했다가 뒤에 풀기 |
| [표 지시](examples/demo/table_instruction.json) | AI가 지시를 어긴 것 찾기, 앞부분이 요약된 뒤에도 지시 꺼내기 |

### 다. 요약 뒤에도 지시가 남을까?

[표 지시 대화](examples/demo/table_instruction.json)에서 수아는 “답변에 표를 넣지 마”라고 합니다(m1). AI가 “표를 넣겠습니다”라고 답한 순간(m2)에는 **전제 충돌**이 뜹니다. 수아가 지시를 다시 확인하고(m3) AI가 자기 말을 취소하면(m4) 충돌이 풀립니다.

앞부분이 요약된 뒤에도 저장해 둔 대화에서 유효한 지시를 조회하면 **표를 넣지 않는다**는 판정과 근거 m3가 남습니다. 데모를 한 번에 불러오면 마지막 상태가 보입니다. [시점별 정답](examples/demo/table_instruction_expected.json) · [검증 코드](tests/test_stage_seven_criteria.py#L99-L131) · [앱 화면 네 장](docs/report/screens.md)

Claude Code에서도 같은 일을 할 수 있습니다. 대화를 붙여 넣고 물으면 지켜야 할 지시와 근거 메시지가 나오고, 수아가 표 금지를 취소하면 그 지시가 빠집니다.

![Claude Code에서 AI 세션 대화의 지켜야 할 지시를 묻고, 표 금지를 취소한 뒤 다시 묻는 장면](docs/report/images/demo_ai_session.gif)

## 3. 기술 구조

### 가. 처리 흐름

```mermaid
flowchart LR
    A["메시지"] --> B["읽기<br>LLM"]
    B --> C["검사와 명제 만들기<br>코드"]
    C --> D[("대화 DB<br>SQLite")]
    Q["물음"] --> F["식으로 옮기기<br>LLM"]
    D --> E["명제 계산<br>코드"]
    F --> E
    E --> L["확인<br>Lean"]
    L --> O["앱, MCP 도구"]
```

LLM은 두 곳에서만 쓰고, 정해 둔 JSON 형식으로만 받습니다. 형식이 틀리면 한 번 다시 시키고, 또 틀리면 그 말만 보류합니다. 자세한 규칙은 [대화 → 명제 전체 구조](docs/design/04_dialogue_to_propositions.md)와 [대화 데이터](docs/design/02_data_model.md)에 있습니다.

**Lean은** 수학 증명이 맞는지 컴퓨터로 검사하는 도구입니다. "수빈은 교수님이 안 오시면 간다"와 "교수님은 못 오신다"에서 "수빈은 간다"가 정말 나오는지를 식으로 적어 넣으면, 맞을 때만 통과시키고 틀리면 어긋나는 경우(반례)를 보여 줍니다. 다만 Lean은 계산이 맞는지만 봅니다. AI가 말을 잘못 읽었는지는 알 수 없어서, 화면에 원문과 읽은 결과를 나란히 보입니다.

### 나. 쓴 기술과 까닭

| 기술 | 쓴 까닭 | 코드 |
|---|---|---|
| LLM 구조화 출력 | "ㄱㄱ", "나도" 같은 단톡 말투는 규칙만으로 읽기 어려움 | [src/dialogue](src/dialogue/) |
| 명제 계산 | 같은 읽기에서는 늘 같은 답이 나오고, 어느 말이 근거인지 계산할 수 있음 | [src/formula](src/formula/), [src/reason](src/reason/) |
| Lean 4 | 우리 계산 코드가 틀릴 수도 있어 다른 도구로 다시 확인함. 틀린 결론은 반례가 나옴 | [src/reason](src/reason/) |
| SQLite | 대화마다 파일 하나. LLM 답도 저장해, LLM을 다시 부르지 않고 같은 결과를 만들 수 있음 | [src/dialogue](src/dialogue/) |
| 데스크톱 앱 | 내려받아 바로 쓰고, 대화 파일을 쓰는 사람의 PC에 저장함 | [src/app](src/app/), [design](design/) |
| MCP 서버와 Skill | 지시를 잊는 일은 AI 앱 안에서 생기므로, 쓰던 AI 앱에 그대로 붙임 | [src/mcp_server](src/mcp_server/), [skills](skills/) |
| Lean 검증 서버 | Lean을 설치하지 않아도 쓸 수 있게 함. 대화 원문은 보내지 않음 | [src/lean_server](src/lean_server/), [deploy](deploy/) |

앱과 MCP 서버는 [같은 함수](src/interface/)를 써서 결과가 같습니다.

## 4. 실행 방법

### 가. 설치

실행에는 Git, uv, elan, Claude Code가 필요합니다. Windows와 Ubuntu에서 시험했고, macOS에서는 확인하지 못했습니다.

1) [uv](https://docs.astral.sh/uv/getting-started/installation/)를 설치합니다. Python 3.14는 uv가 받습니다.
2) [elan](https://github.com/leanprover/elan)을 설치합니다. Lean 4.36.0은 처음 확인할 때 받습니다.
3) [Claude Code](https://docs.claude.com/en/docs/claude-code/setup)를 설치하고 로그인합니다.
4) 터미널을 새로 열고 저장소를 받습니다.

```bash
git clone https://github.com/lumos0107/AI_Final_Project.git
cd AI_Final_Project
uv sync
```

앱에서 "lean 명령을 찾지 못했습니다"가 나오면 elan 폴더(macOS와 Linux는 `~/.elan/bin`, Windows는 `%USERPROFILE%\.elan\bin`)를 `PATH`에 더합니다.

### 나. 앱

```bash
uv run python -m src.app --dir dialogues
```

1) 왼쪽 아래에서 Claude에 로그인합니다.
2) "새 대화"에 한 줄에 하나씩 `화자: 메시지`로 적습니다. AI의 말은 `화자(LLM): 메시지`, 도구 출력은 `화자(도구): 메시지`로 적습니다.
3) "묻기" 탭에서 "결국 누가 가?"처럼 묻거나 "전체 판정"을 누릅니다. 결과 옆의 "참이 되려면?"을 누르면 더 필요한 조건을 찾습니다.
4) 대화는 `dialogues` 폴더에 파일로 저장되고 git에는 올라가지 않습니다.
5) 프로그램을 새 판으로 바꾼 뒤 앞서 만든 대화가 목록에 보이지 않으면, 읽기 규칙의 판이 바뀐 것입니다. 기존 대화를 보존하려면 `uv run python -m src.app --dir dialogues-new`로 새 폴더를 지정합니다.

### 다. MCP 서버와 Skill

Claude Code에 플러그인으로 설치합니다. 저장소를 받지 않아도 됩니다.

```bash
claude plugin marketplace add lumos0107/AI_Final_Project
claude plugin install dialogue-propositions@dialogue-propositions
```

1) Claude Code를 다시 열고 `/dialogue-propositions:setup`을 실행하면 연결과 검증이 되는지 확인해 줍니다.
2) 그 뒤로는 대화를 붙여 넣고 "결국 누가 가?"처럼 물으면 됩니다.
3) 대화는 홈 폴더의 `.dialogue-propositions/dialogues`에 저장됩니다.

**대화 데이터 관리** · 원문과 읽기 기록은 PC에 저장됩니다. 새 메시지를 읽을 때 연결한 AI를 사용하며 원격 Lean 서버에는 검증용 파일만 보냅니다. [저장 위치와 삭제 방법](docs/report/run_options.md#대화-데이터-관리)

![Claude Code의 /mcp 화면에서 도구 9개를 확인하고 단톡방 대화로 "누가 와?"를 묻는 장면](docs/report/images/demo_mcp.gif)

플러그인 없이 등록하기, Lean 없이 쓰기, 명령줄은 [실행 옵션](docs/report/run_options.md)에 있습니다.

## 5. 테스트 방법과 결과

### 가. 확인한 것과 결과

**시험 전체와 완성 기준**

| 확인한 것 | 결과 |
|---|---|
| `uv run pytest`로 시험 전체 | 976개 통과, 6개 건너뜀(main [d3c1cba](https://github.com/lumos0107/AI_Final_Project/commit/d3c1cba), [CI 기록](https://github.com/lumos0107/AI_Final_Project/actions/runs/50624705220)). 실제 Claude Code를 부르는 시험 4개(`CLAUDE_CODE_LIVE=1`)와 Lean MCP를 띄우는 시험 2개(`LEAN_MCP_LIVE=1`)는 기본 실행에서 뺌 |
| PR마다 Ubuntu와 Windows에서 자동 검사 | 시험 전체, Lean 검증, 데모 세 편을 저장한 기록으로 다시 돌린 출력 비교([CI 설정](.github/workflows/check.yml)) |
| 미리 정한 완성 기준 열 가지 | 모두 통과([기준별 결과](docs/report/testing.md#3-완성-기준)) |
| 앱에서 세 데모의 전체 판정 시간 측정 | 로컬 MCP 연결 후 중앙값은 MT 176ms, 도예 58ms, 표 지시 52ms. 첫 MT 판정은 서버 시작을 포함해 5.25초. [측정 조건과 원자료](docs/report/performance.md) |
| README만 보고 새 폴더에 설치하고 실행 | 2장 표와 같은 판정, Lean 62개 모두 통과([#115](https://github.com/lumos0107/AI_Final_Project/pull/115), [#116](https://github.com/lumos0107/AI_Final_Project/pull/116)) |

**판정이 맞는지**

| 확인한 것 | 결과 |
|---|---|
| 데모 세 편의 판정을 사람이 쓴 정답과 비교 | 시점 10곳의 판정, 근거, 충돌, 조건 찾기가 모두 같음([#89](https://github.com/lumos0107/AI_Final_Project/pull/89)) |
| 데모의 판정을 SAT 풀이기로 따로 계산해 비교 | 20곳 모두 같음([코드와 결과](experiments/sat-check/)) |
| 새로 만든 대화 48개의 판정을 모든 경우를 따진 답과 비교 | 모두 같음([#112](https://github.com/lumos0107/AI_Final_Project/pull/112)) |
| 무작위 명제 묶음 400개를 모든 경우를 따진 답과 비교 | 어긋난 것 0건([#89](https://github.com/lumos0107/AI_Final_Project/pull/89)) |
| 무작위 식 80개의 계산을 Lean과 비교, 무작위 입력 200개로 판정과 식 확인 800번 | 모두 같고 Lean 통과([#90](https://github.com/lumos0107/AI_Final_Project/pull/90)) |
| 보통 말로 쓴 요청을 AI가 식으로 옮기기 | 프롬프트만 본 AI가 9개, 실제 Claude Code가 3개를 옮겨 모두 Lean 통과([#90](https://github.com/lumos0107/AI_Final_Project/pull/90), [#108](https://github.com/lumos0107/AI_Final_Project/pull/108)) |

**대화를 제대로 저장하고 다루는지**

| 확인한 것 | 결과 |
|---|---|
| 대화를 한 번에 넣기와 나눠 넣기 | 대화 네 개를 나누는 48가지 방법에서 DB가 모두 같음. 앱과 MCP가 쓰는 함수로 넣어도 22곳 모두 같음([#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117)) |
| 원문과 LLM 기록만 남기고 DB 다시 만들기 | 대화 네 개 모두 원래 DB와 같음([#110](https://github.com/lumos0107/AI_Final_Project/pull/110)) |
| 잘못된 입력 | 시험 113개. 까닭을 알리고 거절함. 1\~3단계 코드에서 시험이 지나가는 비율이 93%에서 99%로 오름([#111](https://github.com/lumos0107/AI_Final_Project/pull/111)) |
| MCP 도구와 앱의 결과 비교 | 데모 세 편에서 같음([#114](https://github.com/lumos0107/AI_Final_Project/pull/114)) |
| Lean 검증 서버에 위험한 파일 보내기 | 명령 낱말을 끼운 파일 762개를 모두 거절하고, 바른 파일 129개는 모두 받음([#126](https://github.com/lumos0107/AI_Final_Project/pull/126)) |

**시험이 틀린 코드를 잡아내는지**

| 확인한 것 | 결과 |
|---|---|
| 코드를 일부러 틀리게 바꾸기 | 1\~3단계에서 21번 모두 잡아냄. 7단계 시험을 더할 때도 같은 방법으로 확인해, 있던 시험이 놓치던 것을 새 시험이 잡음([#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117)) |
| 버그를 고칠 때마다 앞뒤 확인 | 문제를 먼저 재현하고, 고친 뒤 같은 입력과 시험 전체를 다시 돌림. 무엇을 고치고 어떻게 확인했는지는 [고칠 때마다 확인한 것](docs/report/testing.md#5-고칠-때마다-확인한-것)에 모음 |

**실제 AI로 써 보기**

| 확인한 것 | 결과 |
|---|---|
| 앱과 MCP 서버에서 실제 Claude Code로 묻기 | "답변에 표를 넣어도 돼?"에 거짓으로 답하고 Lean 통과([#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98)) |
| 실제 Claude Code로 도예 수업 데모 넣기 | 처음에는 조건이 빠져 틀림. 고친 뒤 정답과 같아짐([받은 응답 원본](experiments/real-read-check/)). 작은 모델 Haiku는 금액을 잘못 읽어 미정으로 남음([#122](https://github.com/lumos0107/AI_Final_Project/pull/122), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123)) |
| 새 Claude Code 세션에 붙여 물어보기 | 53가지 가운데 46가지가 처음부터 맞음. 시험이 놓친 문제 13가지를 찾음. 1차의 10가지는 [#124](https://github.com/lumos0107/AI_Final_Project/pull/124)에 반영했고, 2차의 3가지는 [#128](https://github.com/lumos0107/AI_Final_Project/pull/128)에 반영함 |

MT 사례에서 Haiku는 도구를 건너뛰고 준호의 참석을 “확정 아님”으로 답했습니다. 도구 사용 지침을 고친 뒤에는 전언을 넣으면 참, 빼면 미정으로 구분했습니다. [도구 사용 전후와 남은 오류](docs/report/comparison.md)

### 나. 실험해 보고 정한 것

| 실험 | 결과 | 정한 것 |
|---|---|---|
| [LLM으로 단순 문장 만들기](experiments/llm-first-test/) | 항목 55개 가운데 qwen2.5 7B는 42개, GPT는 55개가 모두 맞음 | LLM은 정해진 칸만 채우고 문장은 코드가 만듦 |
| [한국어 문법 분석기](experiments/part-a-checks/) | 단톡 말투 10문장 가운데 9문장을 분석하지 못함 | 읽는 일은 LLM에게 맡김 |
| [단순 문장을 식으로 옮겨 계산하기](experiments/step34-check/) | 대화 4개를 손으로 해 봄 | "X 가면 감"은 `X → 나`로 두고, 확정과 미정만 답함 |
| [Lean으로 조건부 참석 증명](experiments/lean-check/) | 틀린 결론에는 반례가 나오고, 300명도 2초 안에 끝남 | 결론을 Lean으로 확인함 |
| LLM이 칸만 채우기와 식을 바로 쓰기 비교([#77](https://github.com/lumos0107/AI_Final_Project/pull/77)) | 대화 15개를 qwen2.5 7B로 돌림. 정답 식 47개 가운데 칸 방식은 26개, 바로 쓰기는 21개가 같음 | 대화가 적어 어느 쪽이 나은지 가르지 못함. 새 계획에서는 이 비교를 빼고 데모로 확인함 |
| [시간에 따라 바뀌는 명제](experiments/time_change/) | 사람이 바뀐 때를 표시하면 시점 네 곳에서 그때의 답이 나오고 Lean도 통과함([#121](https://github.com/lumos0107/AI_Final_Project/pull/121)) | 결과물에는 넣지 않음 |

첫 실험은 대화와 정답을 같은 AI가 써서 정확도로 보지 않고, 어떻게 틀리는지 찾는 데만 썼습니다. 완성 기준 표와 자세한 방법은 [테스트](docs/report/testing.md)에 있습니다.

## 6. AI 활용 과정

### 가. 만든 AI 기술

| 기술 | 한 것 | 기록 |
|---|---|---|
| MCP (AI 표준) | 도구 9개를 가진 대화 분석 서버와 Lean 검증 서버 | [만든 것](docs/report/ai_use.md#r-7674441299), [추가](docs/report/ai_use.md#r-7869284576) |
| Agent Skill (AI 표준) | AI가 도구를 언제, 어떤 순서로 부를지 적은 Skill과 설치 확인 Skill | [Skill](docs/report/ai_use.md#r-7869284736) |
| Claude Code 플러그인 | MCP 서버와 Skill을 명령 두 줄로 설치 | [플러그인](docs/report/ai_use.md#r-7869284404) |
| Claude Code CLI | 앱이 메시지를 읽을 때 부름. 앱은 API 키를 다루지 않음 | [CLI](docs/report/ai_use.md#r-7674440859) |

### 나. 개발에 쓴 AI

| 도구 | 쓴 곳 | 기록 |
|---|---|---|
| Claude Code, GPT(Codex) | 코드와 문서를 만듦. 만든 AI와 확인하는 AI를 나눔 | [Codex 검토](docs/report/ai_use.md#r-7667273172) |
| Orca, AGENTS.md | AI마다 작업 폴더를 나누고, 같은 규칙을 읽게 함 | [Orca](docs/report/ai_use.md#r-7667273481), [AGENTS.md](AGENTS.md) |
| 서브에이전트 | 주제 후보 채점, 시험의 빈틈 찾기 | [서브에이전트](docs/report/ai_use.md#r-7646215136) |
| hook, 개발용 Skill 네 개 | AI가 규칙을 어기지 않게 막고, 어긴 곳을 찾음 | [hook](docs/report/ai_use.md#r-7667273948), [Skill](docs/report/ai_use.md#r-7667273789) |
| 개발용 MCP | GitHub, mcp-solver, Playwright, 피그마 | [MCP](docs/report/ai_use.md#r-7667273020), [피그마](docs/report/ai_use.md#r-7674441105) |

두 사람이 AI를 쓴 방식과 기록 21개의 내용은 [AI 활용 과정](docs/report/ai_use.md)에 모두 있습니다.

## 7. 도전과 해결

### 가. 가장 어려웠던 문제

1) **시험은 다 통과했는데 실제 AI를 붙이니 틀렸습니다.** 참가비 조건을 나눠 말한 대화에서, 전해 들은 말을 빼면 미정이어야 할 신청이 확정으로 나왔습니다. 시험에는 미리 써 둔 정답 읽기만 넣어서 드러나지 않았습니다.
   - 첫 번째 고침: AI가 조건을 빠뜨리면 한 번 다시 묻게 했습니다. 시험 901개를 통과했지만 실제 AI로는 그대로 틀렸습니다.
   - 두 번째 고침: 다시 물을 때의 안내에 한 줄을 더했습니다. 이번에는 다른 칸을 비워 보내 또 틀렸습니다.
   - 세 번째 고침: 안내를 더 늘리지 않고, 비운 칸의 값이 앞말에 있으면 받도록 검사 규칙을 바꿨습니다. 받아 둔 실제 답을 다시 넣어 정답과 같아진 것을 확인했습니다([#122](https://github.com/lumos0107/AI_Final_Project/pull/122)).
   - 그 뒤: Skill에도 규칙을 더하고([#123](https://github.com/lumos0107/AI_Final_Project/pull/123)), 새 세션에서 53가지를 실제로 물어 문제 13가지를 더 찾았습니다. 10가지는 [#124](https://github.com/lumos0107/AI_Final_Project/pull/124)에, 3가지는 [#128](https://github.com/lumos0107/AI_Final_Project/pull/128)에 반영했습니다.
   - 기록: [lumos0107](docs/report/challenges.md#r-7869056569), [lgosoup](docs/report/challenges.md#r-7869092449)
2) **만든 PR 10개를 버리고 다시 만들었습니다.** 회의에서 정한 것이 계획 문서에 들어가기 전에 개발을 시작한 탓입니다. 개발을 멈추고 계획부터 새로 쓴 뒤([#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#83](https://github.com/lumos0107/AI_Final_Project/pull/83), [#84](https://github.com/lumos0107/AI_Final_Project/pull/84)) 다시 만들었습니다([#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#89](https://github.com/lumos0107/AI_Final_Project/pull/89), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90)). [기록 1](docs/report/challenges.md#r-7710090067), [기록 2](docs/report/challenges.md#r-7627228554)
3) **통과해도 아무것도 확인하지 못하는 시험이 있었습니다.** 부정을 빼도 통과했습니다. 정답을 다른 방법으로 만들고, 코드를 일부러 틀리게 바꿔 시험이 실패하는지부터 봤습니다([#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112)). [기록](docs/report/challenges.md#r-7710127829)
4) **Lean이 중간에 멈춰도 "검증 통과"로 읽혔습니다.** 파일 끝에 끝 표시를 두고, 표시가 없으면 실패로 보게 고쳤습니다([#90](https://github.com/lumos0107/AI_Final_Project/pull/90)). [기록](docs/report/challenges.md#r-7645748832)

### 나. AI가 틀렸을 때

| AI가 틀린 것 | 알아챈 방법 | 바로잡은 방법 |
|---|---|---|
| 작업 지시를 틀리게 써서 다른 AI도 따라 틀림 | 결과를 새 폴더에서 다시 돌림 | 지시를 보내기 전에 다른 AI에게 먼저 검토시킴([기록](docs/report/challenges.md#r-7710094700)) |
| 바로잡아 준 것을 나중에 또 어김 | 대화 로그 전체를 점검 | 지시 목록과 hook을 둠([기록](docs/report/challenges.md#r-7645795801)) |
| 서버가 모든 사람의 대화를 저장하게 만듦 | 사람이 설계를 보고 되물음 | 서버는 Lean 파일만 받게 바꿈([기록](docs/report/challenges.md#r-7846916118), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118)) |
| CI가 Lean 시험 12개를 건너뛰고도 통과 | 건너뛴 개수를 확인 | CI에 Lean을 설치하고, 없으면 실패하게 함([기록](docs/report/challenges.md#r-7710125620), [#100](https://github.com/lumos0107/AI_Final_Project/pull/100)) |

문제와 해결 기록 60개의 내용은 [도전과 해결](docs/report/challenges.md)에 모두 있습니다.

## 8. 시작부터 마감까지

```mermaid
flowchart LR
    A["규칙과 주제 찾기<br>11/18 ~ 11/30"] --> B["조사와 계획<br>12/1 ~ 12/9"]
    B --> C["첫 개발과 계획 다시 쓰기<br>12/10 ~ 12/12"]
    C --> D["핵심 개발<br>12/12 ~ 12/18"]
    D --> E["점검과 고침<br>12/15 ~ 12/20"]
```

| 때 | 한 일 | 기록 |
|---|---|---|
| 11/18 ~ 11/24 | 협업 규칙, PR 양식, 작업 보드, 디스코드를 마련. 깃 설계를 AI 네 역할에 두 번 검토받음 | [#4](https://github.com/lumos0107/AI_Final_Project/pull/4), [#8](https://github.com/lumos0107/AI_Final_Project/pull/8), [#21](https://github.com/lumos0107/AI_Final_Project/pull/21), [검토 원문](docs/collaboration/git_review/) |
| 11/19 ~ 11/30 | 주제 후보를 내고 채점해 주제를 확정 | [#3](https://github.com/lumos0107/AI_Final_Project/pull/3), [#14](https://github.com/lumos0107/AI_Final_Project/pull/14), [#17](https://github.com/lumos0107/AI_Final_Project/pull/17), [#19](https://github.com/lumos0107/AI_Final_Project/pull/19), 고쳐 쓰려고 닫은 [#12](https://github.com/lumos0107/AI_Final_Project/pull/12), [#15](https://github.com/lumos0107/AI_Final_Project/pull/15), [후보 채점 원문](docs/ideation/candidate_reviews/), [주제 결정](docs/ideation/05_decision.md), [회의 사진과 화이트보드](docs/collaboration/05_meetings.md) |
| 12/1 ~ 12/4 | 둘로 나눠 조사 | [#27](https://github.com/lumos0107/AI_Final_Project/pull/27), [#29](https://github.com/lumos0107/AI_Final_Project/pull/29), [#31](https://github.com/lumos0107/AI_Final_Project/pull/31), [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| 12/5 ~ 12/9 | 계획을 각자 써서 합치고, 데이터 구조를 설계 | [#35](https://github.com/lumos0107/AI_Final_Project/pull/35), [#37](https://github.com/lumos0107/AI_Final_Project/pull/37), [#39](https://github.com/lumos0107/AI_Final_Project/pull/39), [#41](https://github.com/lumos0107/AI_Final_Project/pull/41), [#42](https://github.com/lumos0107/AI_Final_Project/pull/42), [#48](https://github.com/lumos0107/AI_Final_Project/pull/48), [#51](https://github.com/lumos0107/AI_Final_Project/pull/51), [#53](https://github.com/lumos0107/AI_Final_Project/pull/53), [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) |
| 12/10 ~ 12/11 | 첫 개발: 칸을 채워 식으로 옮기는 방식으로 판정과 웹 화면까지 만듦. 뼈대와 식 구조만 남김 | 합침 [#62](https://github.com/lumos0107/AI_Final_Project/pull/62), [#63](https://github.com/lumos0107/AI_Final_Project/pull/63), [#64](https://github.com/lumos0107/AI_Final_Project/pull/64)<br>닫음 [#68](https://github.com/lumos0107/AI_Final_Project/pull/68), [#69](https://github.com/lumos0107/AI_Final_Project/pull/69), [#70](https://github.com/lumos0107/AI_Final_Project/pull/70), [#71](https://github.com/lumos0107/AI_Final_Project/pull/71), [#72](https://github.com/lumos0107/AI_Final_Project/pull/72), [#73](https://github.com/lumos0107/AI_Final_Project/pull/73), [#74](https://github.com/lumos0107/AI_Final_Project/pull/74), [#75](https://github.com/lumos0107/AI_Final_Project/pull/75), [#76](https://github.com/lumos0107/AI_Final_Project/pull/76), [#77](https://github.com/lumos0107/AI_Final_Project/pull/77), [#78](https://github.com/lumos0107/AI_Final_Project/pull/78) |
| 12/11 ~ 12/12 | 첫 개발을 멈추고 계획을 새로 씀 | [#79](https://github.com/lumos0107/AI_Final_Project/issues/79), [#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#83](https://github.com/lumos0107/AI_Final_Project/pull/83), [#84](https://github.com/lumos0107/AI_Final_Project/pull/84) |
| 12/12 ~ 12/13 | 대화를 읽어 명제로 만들고 계산하기(1\~5단계) | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#89](https://github.com/lumos0107/AI_Final_Project/pull/89), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) |
| 12/12 ~ 12/15 | CI와 개발용 Skill을 두고, 규칙과 계획을 다듬음 | [#67](https://github.com/lumos0107/AI_Final_Project/pull/67), [#85](https://github.com/lumos0107/AI_Final_Project/pull/85), [#91](https://github.com/lumos0107/AI_Final_Project/pull/91), [#92](https://github.com/lumos0107/AI_Final_Project/pull/92), [#93](https://github.com/lumos0107/AI_Final_Project/pull/93), [#94](https://github.com/lumos0107/AI_Final_Project/pull/94), [#100](https://github.com/lumos0107/AI_Final_Project/pull/100), [#101](https://github.com/lumos0107/AI_Final_Project/pull/101), [#102](https://github.com/lumos0107/AI_Final_Project/pull/102), [#103](https://github.com/lumos0107/AI_Final_Project/pull/103), [#104](https://github.com/lumos0107/AI_Final_Project/pull/104), [#105](https://github.com/lumos0107/AI_Final_Project/pull/105), [#106](https://github.com/lumos0107/AI_Final_Project/pull/106) |
| 12/13 ~ 12/18 | 앱, MCP 서버, Skill(6단계) | [#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#97](https://github.com/lumos0107/AI_Final_Project/pull/97), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#99](https://github.com/lumos0107/AI_Final_Project/pull/99), [#107](https://github.com/lumos0107/AI_Final_Project/pull/107) |
| 12/15 ~ 12/19 | 완성 기준 점검(7단계) | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108), [#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#113](https://github.com/lumos0107/AI_Final_Project/pull/113), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#115](https://github.com/lumos0107/AI_Final_Project/pull/115), [#116](https://github.com/lumos0107/AI_Final_Project/pull/116), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) |
| 12/18 ~ 12/20 | Lean 검증 서버, 비교 조건, 플러그인, 실제 모델로 확인하고 고침 | [#118](https://github.com/lumos0107/AI_Final_Project/pull/118), [#120](https://github.com/lumos0107/AI_Final_Project/pull/120), [#121](https://github.com/lumos0107/AI_Final_Project/pull/121), [#122](https://github.com/lumos0107/AI_Final_Project/pull/122), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123), [#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#126](https://github.com/lumos0107/AI_Final_Project/pull/126), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) |
| 12/20 | 보고서, 진행 달력, 기록 정리 | [#125](https://github.com/lumos0107/AI_Final_Project/pull/125), [#127](https://github.com/lumos0107/AI_Final_Project/pull/127) |

날마다 누가 무엇을 했는지는 [진행 달력](docs/collaboration/04_calendar.md)에 있습니다.

## 9. 역할 분담

### 가. 한눈에 보기

대화를 읽어 명제로 만드는 앞부분은 lumos0107이, 명제를 계산해 답하고 화면으로 보이는 뒷부분은 lgosoup이 맡았습니다.

| | lumos0107 | lgosoup |
|---|---|---|
| 주제 찾기 | 아이디어 1, 2와 대상별 아이디어 여섯 갈래, 블라인드 채점([#3](https://github.com/lumos0107/AI_Final_Project/pull/3)) | 아이디어 3 ~ 5([#14](https://github.com/lumos0107/AI_Final_Project/pull/14), [#17](https://github.com/lumos0107/AI_Final_Project/pull/17), [#19](https://github.com/lumos0107/AI_Final_Project/pull/19)), [주제 결정](docs/ideation/05_decision.md) 문서 |
| 조사 | 대화를 단순 문장과 명제식으로 바꾸는 방법, 쓰일 곳([#29](https://github.com/lumos0107/AI_Final_Project/pull/29), [#48](https://github.com/lumos0107/AI_Final_Project/pull/48), [#49](https://github.com/lumos0107/AI_Final_Project/pull/49)) | 물음을 식으로 옮기는 방법, Lean 검증([#31](https://github.com/lumos0107/AI_Final_Project/pull/31)) |
| 계획과 설계 | 자기 계획([#39](https://github.com/lumos0107/AI_Final_Project/pull/39)), 두 사람의 계획을 합친 첫 판([#41](https://github.com/lumos0107/AI_Final_Project/pull/41), [#51](https://github.com/lumos0107/AI_Final_Project/pull/51)), 범위 넓히기([#53](https://github.com/lumos0107/AI_Final_Project/pull/53)) | 자기 계획([#37](https://github.com/lumos0107/AI_Final_Project/pull/37), [#42](https://github.com/lumos0107/AI_Final_Project/pull/42)), 대화 데이터 구조([#61](https://github.com/lumos0107/AI_Final_Project/pull/61)), 최종 기준이 된 PRD와 Todo([#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#83](https://github.com/lumos0107/AI_Final_Project/pull/83), [#84](https://github.com/lumos0107/AI_Final_Project/pull/84), [#91](https://github.com/lumos0107/AI_Final_Project/pull/91), [#105](https://github.com/lumos0107/AI_Final_Project/pull/105)) |
| 첫 개발(12/10 ~ 12/11) | 뼈대와 식 구조([#63](https://github.com/lumos0107/AI_Final_Project/pull/63), [#64](https://github.com/lumos0107/AI_Final_Project/pull/64)), 대화 읽기부터 웹 화면까지([#68](https://github.com/lumos0107/AI_Final_Project/pull/68), [#69](https://github.com/lumos0107/AI_Final_Project/pull/69), [#70](https://github.com/lumos0107/AI_Final_Project/pull/70), [#71](https://github.com/lumos0107/AI_Final_Project/pull/71), [#72](https://github.com/lumos0107/AI_Final_Project/pull/72), [#73](https://github.com/lumos0107/AI_Final_Project/pull/73), [#75](https://github.com/lumos0107/AI_Final_Project/pull/75), [#76](https://github.com/lumos0107/AI_Final_Project/pull/76), [#77](https://github.com/lumos0107/AI_Final_Project/pull/77), [#78](https://github.com/lumos0107/AI_Final_Project/pull/78), 새로 만들며 닫음) | 판정([#74](https://github.com/lumos0107/AI_Final_Project/pull/74), 새로 만들며 닫음) |
| 핵심 개발 | 1단계 대화 저장과 기록 재생([#86](https://github.com/lumos0107/AI_Final_Project/pull/86))<br>2단계 단순 문장, 정정, 묶기([#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#104](https://github.com/lumos0107/AI_Final_Project/pull/104))<br>3단계 명제식, 처리 끝 검사 18가지([#64](https://github.com/lumos0107/AI_Final_Project/pull/64), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#101](https://github.com/lumos0107/AI_Final_Project/pull/101)) | 4단계 판정, 전제 충돌, 근거, 조건 찾기([#89](https://github.com/lumos0107/AI_Final_Project/pull/89))<br>5단계 식 세우기와 Lean 검증([#90](https://github.com/lumos0107/AI_Final_Project/pull/90))<br>6단계 앱, MCP 서버, Skill([#95](https://github.com/lumos0107/AI_Final_Project/pull/95), [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#97](https://github.com/lumos0107/AI_Final_Project/pull/97), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#99](https://github.com/lumos0107/AI_Final_Project/pull/99)) |
| 더한 것 | CI([#94](https://github.com/lumos0107/AI_Final_Project/pull/94), [#100](https://github.com/lumos0107/AI_Final_Project/pull/100))<br>시간에 따라 바뀌는 명제 시험([#121](https://github.com/lumos0107/AI_Final_Project/pull/121)) | 날짜·수량 비교와 "모두·누군가"([#120](https://github.com/lumos0107/AI_Final_Project/pull/120))<br>Lean 검증 서버([#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118)), 플러그인([#123](https://github.com/lumos0107/AI_Final_Project/pull/123)) |
| 점검 | 완성 기준 7-1, 7-2, 7-8 ~ 7-10([#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#111](https://github.com/lumos0107/AI_Final_Project/pull/111), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#115](https://github.com/lumos0107/AI_Final_Project/pull/115), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117)), main 시험 고침과 끝 표시([#113](https://github.com/lumos0107/AI_Final_Project/pull/113), [#116](https://github.com/lumos0107/AI_Final_Project/pull/116)) | 완성 기준 7-3 ~ 7-7([#108](https://github.com/lumos0107/AI_Final_Project/pull/108)) |
| 실제 모델로 고침 | 빠진 조건 다시 읽기([#122](https://github.com/lumos0107/AI_Final_Project/pull/122)), 검증 서버의 명령 막기([#126](https://github.com/lumos0107/AI_Final_Project/pull/126)) | 실제 세션 53가지 확인([#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128)) |
| 리뷰 | lgosoup의 PR 37개 | lumos0107의 PR 39개 |
| 협업 | 이슈·브랜치·커밋·리뷰 규칙, PR 양식([#4](https://github.com/lumos0107/AI_Final_Project/pull/4), [#8](https://github.com/lumos0107/AI_Final_Project/pull/8), [#102](https://github.com/lumos0107/AI_Final_Project/pull/102)), 깃·디스코드·작업 보드([#21](https://github.com/lumos0107/AI_Final_Project/pull/21)), AI 작업 규칙과 단계 점검 Skill([#93](https://github.com/lumos0107/AI_Final_Project/pull/93), [#103](https://github.com/lumos0107/AI_Final_Project/pull/103)), 달력([#127](https://github.com/lumos0107/AI_Final_Project/pull/127)) | 역할 분담([#27](https://github.com/lumos0107/AI_Final_Project/pull/27)), 회의·결정·회고 규칙([#35](https://github.com/lumos0107/AI_Final_Project/pull/35), [#67](https://github.com/lumos0107/AI_Final_Project/pull/67)), 작업 보드 정리([#92](https://github.com/lumos0107/AI_Final_Project/pull/92)), 세션 점검 Skill([#85](https://github.com/lumos0107/AI_Final_Project/pull/85), [#106](https://github.com/lumos0107/AI_Final_Project/pull/106)), 보고서([#125](https://github.com/lumos0107/AI_Final_Project/pull/125)) |

### 나. 하나하나 맡은 일

줄을 누르면 펼쳐집니다.

<details>
<summary>주제 (6가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| 아이디어 1(용어 정리집), 2(세금 도우미) 정리 | lumos0107 | [1](docs/ideation/01_idea_glossary.md), [2](docs/ideation/02_idea_tax.md) |
| 대상별 아이디어 여섯 갈래 조사 | lumos0107 | [대상별](docs/ideation/social_targets/) |
| 앞선 후보와 AI 블라인드 채점 정리 | lumos0107 | [앞선 후보](docs/ideation/earlier_rounds/) |
| 11/25 ~ 11/30 후보 조사와 채점(세 번) | lumos0107 | [채점 원문](docs/ideation/candidate_reviews/) |
| 아이디어 3(기억 비서), 4(간접 발화), 5(개인화 비서와 기능 분류표) 정리 | lgosoup | [3](docs/ideation/06_idea_memory_assistant.md), [4](docs/ideation/07_idea_indirect_speech.md), [5](docs/ideation/08_idea_personal_assistant.md), [5 이어짐](docs/ideation/09_idea_request_function_map.md) |
| 주제를 확정한 과정 정리 | lgosoup | [주제 결정](docs/ideation/05_decision.md) |

</details>

<details>
<summary>협업 준비 (7가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| 깃 규칙, PR 양식, `.gitignore` | lumos0107 | [#4](https://github.com/lumos0107/AI_Final_Project/pull/4), [#8](https://github.com/lumos0107/AI_Final_Project/pull/8) |
| 깃 설계 검토와 이유 정리 | lumos0107 | [깃 구성](docs/collaboration/01_git_setup.md) |
| 디스코드 채널 설계와 깃허브 알림 연결 | lumos0107 | [디스코드](docs/collaboration/02_discord.md) |
| 작업 보드 만들기 | lumos0107 | [작업 보드](docs/collaboration/03_project_board.md) |
| 역할 분담 문서 | lgosoup | [역할 분담](docs/design/01_roles.md) |
| 회의, 결정, 도움 요청, 회고 규칙 | lgosoup | [#35](https://github.com/lumos0107/AI_Final_Project/pull/35), [#67](https://github.com/lumos0107/AI_Final_Project/pull/67) |
| 커밋 본문 네 줄 규칙 | lumos0107 | [#102](https://github.com/lumos0107/AI_Final_Project/pull/102) |

</details>

<details>
<summary>조사와 실험 (6가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| 대화를 단순 문장과 명제식으로 바꾸는 방법 조사 | lumos0107 | [조사 A](docs/research/part_a/) |
| 물음을 식으로 옮기는 방법과 Lean 조사 | lgosoup | [조사 B](docs/research/part_b/) |
| 쓰일 곳 조사 | lumos0107 | [쓰일 곳](docs/research/uses/) |
| LLM 첫 시험, 3·4단계 손으로 해 보기, 문법 분석기 확인 | lumos0107 | [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) |
| Lean 첫 시험 | lgosoup | [lean-check](experiments/lean-check/) |
| 시간에 따라 바뀌는 명제 시험 | lumos0107 | [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) |

</details>

<details>
<summary>설계 (7가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| PRD와 Todo를 각자 씀 | 둘 다 | [#37](https://github.com/lumos0107/AI_Final_Project/pull/37), [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) |
| 두 계획을 합침 | lumos0107 | [#41](https://github.com/lumos0107/AI_Final_Project/pull/41), [#51](https://github.com/lumos0107/AI_Final_Project/pull/51) |
| PRD와 Todo를 새로 씀(지금 기준) | lgosoup | [#82](https://github.com/lumos0107/AI_Final_Project/pull/82), [#83](https://github.com/lumos0107/AI_Final_Project/pull/83), [#84](https://github.com/lumos0107/AI_Final_Project/pull/84) |
| 대화 데이터 구조, 대화에서 명제까지의 전체 구조 | lgosoup | [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) |
| 논리식과 계산 입력의 형식 | lumos0107 | [형식](docs/design/03_formats.md) |
| 비교 조건 설계 | lgosoup | [비교 조건](docs/design/05_comparison_quantifiers.md) |
| 화면 디자인(피그마 시안, 색과 글자 규칙, 부품) | lgosoup | [design](design/) |

</details>

<details>
<summary>개발 (16가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| 대화 DB, 메시지 읽기, 읽기 검사, 한 번 다시 묻기 | lumos0107 | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| LLM 답을 저장해 다시 재생하기 | lumos0107 | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) |
| 데모 대화 세 편과 손정답 | lumos0107 | [examples](examples/demo/) |
| 단순 문장, 정정과 철회, 묶기, 보류 풀기 | lumos0107 | [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#104](https://github.com/lumos0107/AI_Final_Project/pull/104) |
| 명제식, 인원·금액 조건, 처리 끝 검사 18가지 | lumos0107 | [#64](https://github.com/lumos0107/AI_Final_Project/pull/64), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#101](https://github.com/lumos0107/AI_Final_Project/pull/101) |
| 판정, 전제 충돌, 근거 메시지, 조건 찾기 | lgosoup | [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) |
| 물음을 식으로 세우기, Lean 파일 만들기, 반례 | lgosoup | [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) |
| 앱과 MCP가 같이 쓰는 함수 | lgosoup | [#95](https://github.com/lumos0107/AI_Final_Project/pull/95) |
| MCP 서버(도구 9개) | lgosoup | [#96](https://github.com/lumos0107/AI_Final_Project/pull/96) |
| 대화 분석 Skill, 설치 확인 Skill | lgosoup | [#97](https://github.com/lumos0107/AI_Final_Project/pull/97), [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) |
| 데스크톱 앱 화면과 Claude Code 연결 | lgosoup | [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) |
| 시키는 말을 읽는 규칙 | lgosoup | [#99](https://github.com/lumos0107/AI_Final_Project/pull/99) |
| Lean 검증 서버와 서버 올리기 | lgosoup | [#107](https://github.com/lumos0107/AI_Final_Project/pull/107), [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) |
| 검증 서버에 끼워 넣은 명령 막기 | lumos0107 | [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) |
| 날짜·시각·수량 비교, "모두·누군가" | lgosoup | [#120](https://github.com/lumos0107/AI_Final_Project/pull/120) |
| 플러그인으로 묶기 | lgosoup | [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) |

</details>

<details>
<summary>시험과 점검 (10가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| CI(Ubuntu, Windows, Lean 포함) | lumos0107 | [#94](https://github.com/lumos0107/AI_Final_Project/pull/94), [#100](https://github.com/lumos0107/AI_Final_Project/pull/100) |
| 입력을 무작위로 만드는 시험, 새 대화 시험 | lumos0107 | [#86](https://github.com/lumos0107/AI_Final_Project/pull/86), [#87](https://github.com/lumos0107/AI_Final_Project/pull/87), [#88](https://github.com/lumos0107/AI_Final_Project/pull/88), [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) |
| 잘못된 입력을 거절하는 시험 | lumos0107 | [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) |
| 앱, MCP, Lean 시험 | lgosoup | [#96](https://github.com/lumos0107/AI_Final_Project/pull/96), [#98](https://github.com/lumos0107/AI_Final_Project/pull/98), [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) |
| 완성 기준 7-1, 7-2, 7-8, 7-9, 7-10 | lumos0107 | [#109](https://github.com/lumos0107/AI_Final_Project/pull/109), [#110](https://github.com/lumos0107/AI_Final_Project/pull/110), [#114](https://github.com/lumos0107/AI_Final_Project/pull/114), [#115](https://github.com/lumos0107/AI_Final_Project/pull/115), [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) |
| 완성 기준 7-3 ~ 7-7 | lgosoup | [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) |
| 실제 모델에서 빠진 조건 찾아 고침 | lumos0107 | [#122](https://github.com/lumos0107/AI_Final_Project/pull/122) |
| 새 세션에서 53가지 물어보고 고침 | lgosoup | [#124](https://github.com/lumos0107/AI_Final_Project/pull/124), [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) |
| 개발용 Skill: 단계 점검 | lumos0107 | [#93](https://github.com/lumos0107/AI_Final_Project/pull/93), [#103](https://github.com/lumos0107/AI_Final_Project/pull/103) |
| 개발용 Skill: 세션 로그, 분노 신호, 지침 충돌 점검 | lgosoup | [#85](https://github.com/lumos0107/AI_Final_Project/pull/85), [#106](https://github.com/lumos0107/AI_Final_Project/pull/106) |

</details>

<details>
<summary>기록과 보고 (8가지)</summary>

| 한 일 | 맡은 사람 | 기록 |
|---|---|---|
| 데일리 | 둘 다 | [#22](https://github.com/lumos0107/AI_Final_Project/issues/22), [#25](https://github.com/lumos0107/AI_Final_Project/issues/25), [#34](https://github.com/lumos0107/AI_Final_Project/issues/34), [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) |
| 주차별 정리와 회고 | 1\~3주차 lgosoup, 4주차와 마감 주 lumos0107 | [#43](https://github.com/lumos0107/AI_Final_Project/issues/43) |
| 도전과 해결 기록 60개 | lgosoup 32개, lumos0107 28개 | [도전과 해결](docs/report/challenges.md) |
| AI 활용 기록 21개 | lgosoup 12개, lumos0107 9개 | [AI 활용 과정](docs/report/ai_use.md) |
| 진행 달력 | lumos0107 | [#127](https://github.com/lumos0107/AI_Final_Project/pull/127) |
| 회의 기록과 화이트보드 정리 | lumos0107 | [회의 기록](docs/collaboration/05_meetings.md) |
| README를 보고서로 바꾼 첫 판과 기여 문서 | lgosoup | [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) |
| 지금 README와 기록 모음 문서 | lumos0107 | [보고 문서](docs/report/) |

</details>

더 자세한 목록:

- 사람별 PR, 이슈, 리뷰, 문서, 댓글: [lumos0107](docs/contributions/lumos0107.md), [lgosoup](docs/contributions/lgosoup.md)
- 날짜별 커밋 전체: [커밋 목록](docs/contributions/commits.md)

## 10. 협업 규칙

### 가. 소통 도구를 나눈 방법

어디에 무엇을 남길지 먼저 정하고 시작했습니다.

| 도구 | 쓰기로 한 곳 | 까닭과 문서 |
|---|---|---|
| 깃허브 이슈, PR | 할 일, 결정, 리뷰, 작업 기록 | 나중에 봐도 누가 왜 정했는지 남음. [깃 구성](docs/collaboration/01_git_setup.md) |
| 디스코드 | 이야기, 질문, 리뷰 요청, 자료 | 주제별로 채널을 나눌 수 있어 깃허브 Discussions 대신 고름. [디스코드 설계](docs/collaboration/02_discord.md) |
| 디스코드 깃허브 알림 | push, PR, 리뷰, 이슈를 한 채널에 자동으로 모음 | 서로 올린 것을 놓치지 않으려고. [웹후크](docs/report/ai_use.md#r-7667807806) |
| 카카오톡, 전화 | 막혀서 바로 도움이 필요할 때 | 가장 빨리 닿음. 정리한 내용은 깃허브에 남김. [도움 요청](CONTRIBUTING.md#다-도움-요청) |
| 대면 회의 | 만나야 풀리는 것만 | 필요할 때만 엶. [회의 규칙](CONTRIBUTING.md#가-회의), [회의 기록](docs/collaboration/05_meetings.md) |

디스코드에서 정하고 깃허브에 옮기지 않은 것이 다섯 가지 있어, [까닭과 함께 정리](docs/report/challenges.md#r-7885761254)했습니다.

### 나. 정한 규칙

| 항목 | 정한 것 | 문서와 기록 |
|---|---|---|
| 승인 | 상대가 승인해야 main에 합침. 확인한 내용을 적고 승인함. 24시간 안에 답함. AI는 합치지 않음 | [PR과 리뷰](CONTRIBUTING.md#4-pr과-리뷰) |
| 코드 리뷰 | 기능 PR은 브랜치를 받아 직접 돌려 봄 | [PR과 리뷰](CONTRIBUTING.md#4-pr과-리뷰), [승인 없이 합친 PR 9개를 정리한 기록](docs/report/challenges.md#r-7674462116) |
| 브랜치와 커밋 | 이슈마다 브랜치 하나. 커밋에 왜, 바꾼 것, 확인, AI와 사람이 한 일을 적음 | [브랜치](CONTRIBUTING.md#2-브랜치), [커밋](CONTRIBUTING.md#3-커밋), [PR 양식](.github/pull_request_template.md) |
| 그라운드 룰 | 연락은 디스코드, 카카오톡, 전화. 회의에 늦거나 빠지면 벌금 1만 원 | [팀 운영](CONTRIBUTING.md#9-팀-운영), [디스코드](docs/collaboration/02_discord.md) |
| 결정 | 두 사람이라 결정권자를 따로 두지 않음. 갈리면 회의에서 목표에 더 맞는 쪽으로 정함 | [결정](CONTRIBUTING.md#나-결정), [주제 결정](docs/ideation/05_decision.md), [정하거나 조사할 것](docs/plan/prd.md#9-결정하거나-조사해야-할-것-열린-질문) |
| 도움 요청 | 혼자 1시간 넘게 막히면 바로 요청 | [도움 요청](CONTRIBUTING.md#다-도움-요청) |
| 목표와 범위 | 꼭 만들 것 아홉 가지, 만들지 않을 것, 나중에 할 것 | [PRD](docs/plan/prd.md), [Todo](docs/plan/todo.md) |
| 코드 규칙 | 이름과 폴더 규칙. ruff가 PR마다 자동으로 검사 | [코드](CONTRIBUTING.md#마-코드) |
| 작업 보드 | 11/24까지 GitHub Projects, 그 뒤로는 이슈와 PR. 달력으로 정리 | [작업 보드](docs/collaboration/03_project_board.md), [진행 달력](docs/collaboration/04_calendar.md) |
| 데일리 | 어제 한 일, 오늘 할 일, 막힌 점 | [1주차](https://github.com/lumos0107/AI_Final_Project/issues/22), [2주차](https://github.com/lumos0107/AI_Final_Project/issues/25), [3주차](https://github.com/lumos0107/AI_Final_Project/issues/34), [4주차부터](https://github.com/lumos0107/AI_Final_Project/issues/65) |
| 주간 회고 | 유지할 것, 문제, 시도할 것(KPT) | [1주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035195), [2주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7481035829), [3주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7588899419), [4주차](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7868833063), [마감 주](https://github.com/lumos0107/AI_Final_Project/issues/43#issuecomment-7886723202) |

### 다. 회의에서 정한 것

| 날짜 | 정한 것 |
|---|---|
| 11/20, 11/23, 11/25, 11/27 | 주제 후보를 이야기하고, 독창성 기준으로 다시 고르기로 함 |
| 11/30 | 주제 확정. 대화 → 단순 문장 → 명제식 → 계산 → Lean의 다섯 칸을 그림 |
| 12/1 | 앞쪽과 뒤쪽으로 역할을 나눔 |
| 12/10 | 대화마다 DB 하나를 두고 새 메시지를 이어 붙이기로 함 |

| 11/30 회의 | 그날 화이트보드 |
|---|---|
| <img src="docs/collaboration/images/1130_meeting.jpg" width="380" alt="화이트보드 앞의 두 사람"> | <img src="docs/collaboration/images/1130_whiteboard_final.jpg" width="460" alt="대화에서 단순 문장, 명제식, 명제 계산, 의미 파악으로 이어지는 흐름"> |

날짜별 사진과 화이트보드 글자를 옮긴 정리는 [회의 기록](docs/collaboration/05_meetings.md)에 있습니다.

## 11. 한계와 회고

### 가. 한계

1) LLM이 말을 잘못 읽으면 결론도 틀립니다. 근거 메시지를 보여 주어 사람이 확인할 수 있게 했지만, 실제 대화를 모아 정확도를 재지는 못했습니다.
2) 시간이 지나 참이 바뀌는 말은 다루지 못하고 충돌로 나옵니다. 시점마다 판정하는 시험만 해 봤습니다([#121](https://github.com/lumos0107/AI_Final_Project/pull/121)).
3) 비용 때문에 실제 LLM으로는 많이 돌려 보지 못했습니다.
4) Lean 검증 서버는 무료 서버라 멈춰 있을 수 있습니다. 그때는 이 PC의 Lean으로 바꾸느라 판정마다 20초쯤 걸립니다.
5) 여러 대화 잇기, 여럿이 함께 쓰기, 대화를 자동으로 받기는 [확장 방안](docs/plan/prd.md#11-확장-방안-mvp-다음)으로 남겼습니다.

### 나. 회고

| | 내용 |
|---|---|
| 좋았던 점 | 서로의 PR을 직접 돌려 보며 리뷰해, 시험이 놓친 문제를 여러 번 찾음 |
| 좋았던 점 | AI가 틀린 것을 그때그때 적어 두어, 같은 실수를 hook과 시험으로 막음 |
| 아쉬운 점 | 계획이 맞춰지기 전에 개발을 시작해 PR 10개를 다시 만듦. 커밋이 12/12 ~ 12/13에 몰림 |
| 아쉬운 점 | 실제 모델로 해 본 것이 12/19로 늦음 |
| 아쉬운 점 | 초반에 승인 없이 PR 9개를 합침. 12/13부터는 모두 승인을 받음 |
| 다음에는 | 주고받을 데이터 모양을 먼저 정하고, 첫 주에 실제 모델로 작은 대화 하나를 끝까지 돌려 봄 |

## 12. 모든 기록

### 가. 문서

| 묶음 | 문서 |
|---|---|
| 주제 | [주제 찾은 과정](docs/ideation/), [대상별 아이디어](docs/ideation/social_targets/), [블라인드 채점](docs/ideation/earlier_rounds/), [후보 채점 원문](docs/ideation/candidate_reviews/), [AI가 틀린 곳](docs/ideation/03_ai_corrections.md), [사전 시험](docs/ideation/04_pretest.md), [주제 결정](docs/ideation/05_decision.md) |
| 조사 | [대화 → 명제식](docs/research/part_a/), [물음 → 식과 Lean](docs/research/part_b/), [쓰일 곳](docs/research/uses/) |
| 계획 | [PRD](docs/plan/prd.md), [Todo](docs/plan/todo.md), [각자 쓴 원본과 합친 근거](docs/plan/history/) |
| 설계 | [역할 분담](docs/design/01_roles.md), [대화 데이터](docs/design/02_data_model.md), [형식](docs/design/03_formats.md), [대화 → 명제](docs/design/04_dialogue_to_propositions.md), [비교 조건](docs/design/05_comparison_quantifiers.md), [화면 디자인](design/) |
| 실험 | [LLM 첫 시험](experiments/llm-first-test/)([결과](docs/research/part_a/08_llm_first_test.md)), [손으로 해 보기](experiments/step34-check/), [문법 분석기](experiments/part-a-checks/), [Lean](experiments/lean-check/), [시간에 따라 바뀌는 명제](experiments/time_change/), [SAT로 다시 계산](experiments/sat-check/), [실제 모델 응답 다시 넣기](experiments/real-read-check/) |
| 협업 | [진행 달력](docs/collaboration/04_calendar.md), [회의 기록](docs/collaboration/05_meetings.md), [깃 구성](docs/collaboration/01_git_setup.md)([검토 원문](docs/collaboration/git_review/)), [디스코드](docs/collaboration/02_discord.md), [작업 보드](docs/collaboration/03_project_board.md), [협업 규칙](CONTRIBUTING.md), [AI 작업 규칙](AGENTS.md) |
| 보고 | [앱 화면](docs/report/screens.md), [실행 옵션](docs/report/run_options.md), [테스트](docs/report/testing.md), [AI 활용 과정](docs/report/ai_use.md), [도전과 해결](docs/report/challenges.md), [협업과 회고](docs/report/teamwork.md), [발표 자료(PPT)](docs/presentation/%EB%8B%A4%EC%A4%91%20%EC%82%AC%EC%9A%A9%EC%9E%90%20%EB%8C%80%ED%99%94%EC%9D%98%20%EC%88%98%ED%95%99%EC%A0%81%20%EB%AA%85%EC%A0%9C%20%EB%B6%84%EC%84%9D_%EC%B5%9C%EC%A2%85.pptx) |
| 코드 | [프로그램](src/), [시험](tests/), [데모 대화](examples/), [CI](.github/workflows/check.yml), [플러그인 설정](.claude-plugin/) |
| Skill | [대화 분석](skills/dialogue-propositions/SKILL.md), [설치 확인](skills/setup/SKILL.md), [개발용 네 개](.claude/skills/) |

### 나. PR과 이슈

[d3c1cba](https://github.com/lumos0107/AI_Final_Project/commit/d3c1cba) 기준 PR 85개(합침 71개, 닫음 14개)와 이슈 44개입니다. 목록을 갱신한 #130부터는 집계에서 제외했습니다. 줄을 누르면 펼쳐집니다.

<details>
<summary>PR 9개: 준비와 주제 (11/18~11/30)</summary>

| PR | 누가 | 제목 | 상태 |
|---|---|---|---|
| [#3](https://github.com/lumos0107/AI_Final_Project/pull/3) | lumos0107 | docs: 주제 도출 과정 문서화 | 합침 |
| [#4](https://github.com/lumos0107/AI_Final_Project/pull/4) | lumos0107 | docs: 협업 규칙 문서 추가 | 합침 |
| [#8](https://github.com/lumos0107/AI_Final_Project/pull/8) | lumos0107 | chore: PR 양식과 .gitignore 추가 | 합침 |
| [#12](https://github.com/lumos0107/AI_Final_Project/pull/12) | lgosoup | docs: 아이디어 3, 4 정리 | 닫음 |
| [#14](https://github.com/lumos0107/AI_Final_Project/pull/14) | lgosoup | docs: 아이디어 3, 4가 나온 과정 문서화 | 합침 |
| [#15](https://github.com/lumos0107/AI_Final_Project/pull/15) | lgosoup | docs: 주제 결정 정리 | 닫음 |
| [#17](https://github.com/lumos0107/AI_Final_Project/pull/17) | lgosoup | fix: 아이디어 3, 4 문서 출처 정리 | 합침 |
| [#19](https://github.com/lumos0107/AI_Final_Project/pull/19) | lgosoup | docs: 아이디어 5가 나온 과정 문서화 | 합침 |
| [#21](https://github.com/lumos0107/AI_Final_Project/pull/21) | lumos0107 | docs: 협업 도구 설계 정리와 작업 보드 | 합침 |

</details>

<details>
<summary>PR 18개: 조사, 계획, 첫 뼈대 (12/1~12/10)</summary>

| PR | 누가 | 제목 | 상태 |
|---|---|---|---|
| [#27](https://github.com/lumos0107/AI_Final_Project/pull/27) | lgosoup | docs: 역할 분담 정리 | 합침 |
| [#29](https://github.com/lumos0107/AI_Final_Project/pull/29) | lumos0107 | docs: 파트 A 조사 결과 (#28) | 합침 |
| [#31](https://github.com/lumos0107/AI_Final_Project/pull/31) | lgosoup | docs: 파트 B 조사와 린 검증 시험 (#30) | 합침 |
| [#35](https://github.com/lumos0107/AI_Final_Project/pull/35) | lgosoup | docs: 팀 운영 규칙 추가 (#33) | 합침 |
| [#37](https://github.com/lumos0107/AI_Final_Project/pull/37) | lgosoup | docs: lgosoup PRD, Todo, 활용 (#36) | 합침 |
| [#39](https://github.com/lumos0107/AI_Final_Project/pull/39) | lumos0107 | docs: lumos0107 PRD, Todo, 활용 (#38) | 합침 |
| [#41](https://github.com/lumos0107/AI_Final_Project/pull/41) | lumos0107 | docs: 두 판 합친 PRD, Todo 초안 (#40) | 합침 |
| [#42](https://github.com/lumos0107/AI_Final_Project/pull/42) | lgosoup | fix: lgosoup 계획 문서 바로잡기 (#36) | 합침 |
| [#45](https://github.com/lumos0107/AI_Final_Project/pull/45) | lgosoup | docs: 합친 판 쓰일 곳 조사 (#44) | 닫음 |
| [#48](https://github.com/lumos0107/AI_Final_Project/pull/48) | lumos0107 | docs: 활용처 조사: MCP, 서비스, 앱 (#46) | 합침 |
| [#49](https://github.com/lumos0107/AI_Final_Project/pull/49) | lumos0107 | docs: 파트 A 12/3\~4 조사·시험 기록 06\~08 (#47) | 합침 |
| [#51](https://github.com/lumos0107/AI_Final_Project/pull/51) | lumos0107 | docs: 개발 전 문서 확정: README, PRD·Todo 확정판, MCP 목표 (#50) | 합침 |
| [#53](https://github.com/lumos0107/AI_Final_Project/pull/53) | lumos0107 | docs: 범위를 약속·주장 전반과 수량 조건으로 넓히고 Todo 날짜 빼기 (#52) | 합침 |
| [#61](https://github.com/lumos0107/AI_Final_Project/pull/61) | lgosoup | docs: 대화 데이터의 형식과 관리 방법: 층과 관계 (#60) | 합침 |
| [#62](https://github.com/lumos0107/AI_Final_Project/pull/62) | lumos0107 | docs: 칸 지시문 전후 비교와 이웃 대화 분리를 Todo에 더하기 (#56) | 합침 |
| [#63](https://github.com/lumos0107/AI_Final_Project/pull/63) | lumos0107 | chore: 프로젝트 뼈대와 파이썬 3.14 설정 (#54) | 합침 |
| [#64](https://github.com/lumos0107/AI_Final_Project/pull/64) | lumos0107 | feat: 논리식 나무와 계산 입력 형식 초안 (#54) | 합침 |
| [#67](https://github.com/lumos0107/AI_Final_Project/pull/67) | lgosoup | docs: 주간 회고를 주차별 정리(#43)에 남기기 (#66) | 합침 |

</details>

<details>
<summary>PR 11개: 첫 개발, 설계를 바꿔 닫음 (12/10~12/11)</summary>

| PR | 누가 | 제목 | 상태 |
|---|---|---|---|
| [#68](https://github.com/lumos0107/AI_Final_Project/pull/68) | lumos0107 | feat: 칸 형식과 MT 손 칸 (#54) | 닫음 |
| [#69](https://github.com/lumos0107/AI_Final_Project/pull/69) | lumos0107 | feat: 칸에서 단순 문장과 명제식 만들기 (#54) | 닫음 |
| [#70](https://github.com/lumos0107/AI_Final_Project/pull/70) | lumos0107 | feat: 대화 텍스트 읽기와 LLM 칸 채우기 (#56) | 닫음 |
| [#71](https://github.com/lumos0107/AI_Final_Project/pull/71) | lumos0107 | feat: 모델 출력 검사, 한 번 다시 시키기, 보류와 저장본 (#56) | 닫음 |
| [#72](https://github.com/lumos0107/AI_Final_Project/pull/72) | lumos0107 | feat: 회귀 대화 손정답과 칸 비교 도구 (#56) | 닫음 |
| [#73](https://github.com/lumos0107/AI_Final_Project/pull/73) | lumos0107 | feat: 회귀 대화 qwen 저장본, 칸 비교표, OpenAI 어댑터 (#56) | 닫음 |
| [#74](https://github.com/lumos0107/AI_Final_Project/pull/74) | lgosoup | feat: 계산 입력에서 전제 충돌과 확정·미정 판정 (#54) | 닫음 |
| [#75](https://github.com/lumos0107/AI_Final_Project/pull/75) | lumos0107 | feat: 손 칸에서 판정까지 한 명령으로 (#54) | 닫음 |
| [#76](https://github.com/lumos0107/AI_Final_Project/pull/76) | lumos0107 | feat: 저장한 모델 출력의 판정 대조와 3단계 마무리 (#56) | 닫음 |
| [#77](https://github.com/lumos0107/AI_Final_Project/pull/77) | lumos0107 | feat: 직접 방식 식 추출과 두 방식 비교, 3-1 API 확인 (#57, #56) | 닫음 |
| [#78](https://github.com/lumos0107/AI_Final_Project/pull/78) | lumos0107 | feat: 대화를 입력하고 해석을 읽는 웹 화면 (#58) | 닫음 |

</details>

<details>
<summary>PR 13개: 새 PRD와 1~5단계, CI (12/12~12/14)</summary>

| PR | 누가 | 제목 | 상태 |
|---|---|---|---|
| [#82](https://github.com/lumos0107/AI_Final_Project/pull/82) | lgosoup | docs: PRD·Todo를 새로 쓰고 주제 문서 정리 (#79) | 합침 |
| [#83](https://github.com/lumos0107/AI_Final_Project/pull/83) | lgosoup | docs: 데모 대화를 1단계로 옮기고 MCP 도구·README를 PRD·Todo에 더하기 (#79) | 합침 |
| [#84](https://github.com/lumos0107/AI_Final_Project/pull/84) | lgosoup | docs: 사용자는 대화만 넣고 참여자·사건도 LLM이 읽는 것으로 맞추기 (#79) | 합침 |
| [#85](https://github.com/lumos0107/AI_Final_Project/pull/85) | lgosoup | chore: 개발 과정에서 쓴 세션 점검 Skill 두 개 더하기 (#81) | 합침 |
| [#86](https://github.com/lumos0107/AI_Final_Project/pull/86) | lumos0107 | feat: 1단계 대화 DB와 메시지 읽기, 기록 재생, 데모 세 편 (#79) | 합침 |
| [#87](https://github.com/lumos0107/AI_Final_Project/pull/87) | lumos0107 | feat: 2단계 단순 문장과 정정, 묶기, 다시 처리 (#79) | 합침 |
| [#88](https://github.com/lumos0107/AI_Final_Project/pull/88) | lumos0107 | feat: 3단계 명제식과 원자, 처리 끝 18가지 검사 (#79) | 합침 |
| [#89](https://github.com/lumos0107/AI_Final_Project/pull/89) | lgosoup | feat: 4단계 명제 계산: 판정, 전제 충돌, 근거, 조건 찾기 (#79) | 합침 |
| [#90](https://github.com/lumos0107/AI_Final_Project/pull/90) | lgosoup | feat: 5단계 의미 파악: 요청을 식으로 세우고 Lean으로 검증 (#79) | 합침 |
| [#91](https://github.com/lumos0107/AI_Final_Project/pull/91) | lgosoup | docs: Todo 6단계에 화면 디자인 순서와 피그마 MCP 더하기 (#79) | 합침 |
| [#92](https://github.com/lumos0107/AI_Final_Project/pull/92) | lgosoup | docs: 작업 보드를 이슈와 PR로 보고 끝난 뒤 달력으로 정리하는 것으로 고치기 (#79) | 합침 |
| [#93](https://github.com/lumos0107/AI_Final_Project/pull/93) | lumos0107 | chore: 공통 작업 규칙 AGENTS.md와 단계 점검 Skill 더하기 (#81) | 합침 |
| [#94](https://github.com/lumos0107/AI_Final_Project/pull/94) | lumos0107 | chore: PR과 main에서 시험과 데모 재생을 돌리는 CI 더하기 (#81) | 합침 |

</details>

<details>
<summary>PR 23개: 6단계와 7단계 (12/13~12/18)</summary>

| PR | 누가 | 제목 | 상태 |
|---|---|---|---|
| [#95](https://github.com/lumos0107/AI_Final_Project/pull/95) | lgosoup | feat: 6-1단계 화면 기반: PRD·Todo 바꾸기와 앱·MCP가 같이 쓰는 함수 (#79) | 합침 |
| [#96](https://github.com/lumos0107/AI_Final_Project/pull/96) | lgosoup | feat: 6-2단계 연결한 에이전트가 읽고 제출하는 로컬 MCP 서버 (#79) | 합침 |
| [#97](https://github.com/lumos0107/AI_Final_Project/pull/97) | lgosoup | feat: 6-3단계 AI 앱이 MCP 도구를 부르는 순서를 담은 결과물 Skill (#79) | 합침 |
| [#98](https://github.com/lumos0107/AI_Final_Project/pull/98) | lgosoup | feat: 6-4단계 데스크톱 앱과 README 실행 방법 (#79) | 합침 |
| [#99](https://github.com/lumos0107/AI_Final_Project/pull/99) | lgosoup | fix: 6-5단계 시키는 말 읽기 규칙과 피그마 마무리 (#79) | 합침 |
| [#100](https://github.com/lumos0107/AI_Final_Project/pull/100) | lumos0107 | fix: Ubuntu와 Windows CI에서 Lean 검증 시험 실행 (#81) | 합침 |
| [#101](https://github.com/lumos0107/AI_Final_Project/pull/101) | lumos0107 | fix: 마감 검사에서 문장의 생성 순번과 출처를 대조 (#79) | 합침 |
| [#102](https://github.com/lumos0107/AI_Final_Project/pull/102) | lumos0107 | docs: 커밋 본문 네 줄과 사람 단독 작업의 예 추가 (#81) | 합침 |
| [#103](https://github.com/lumos0107/AI_Final_Project/pull/103) | lumos0107 | chore: 단계 점검에서 데모를 찾고 Linux 홈 경로를 검사 (#81) | 합침 |
| [#104](https://github.com/lumos0107/AI_Final_Project/pull/104) | lumos0107 | fix: 같은 약속을 안 간다고 고친 말도 정정에 반영 (#79) | 합침 |
| [#105](https://github.com/lumos0107/AI_Final_Project/pull/105) | lgosoup | docs: PRD 핵심 기능을 MVP로 밝히고 확장 방안 더하기 (#79) | 합침 |
| [#106](https://github.com/lumos0107/AI_Final_Project/pull/106) | lgosoup | chore: 지침끼리 어긋나는 곳을 찾는 개발용 Skill 더하기 (#81) | 합침 |
| [#107](https://github.com/lumos0107/AI_Final_Project/pull/107) | lgosoup | feat: 6-6단계 Lean 검증을 lean-lsp-mcp에 맡기는 실행 옵션 (#79) | 합침 |
| [#108](https://github.com/lumos0107/AI_Final_Project/pull/108) | lgosoup | test: 7단계 완성 기준 점검 7-3 ~ 7-7 (#79) | 합침 |
| [#109](https://github.com/lumos0107/AI_Final_Project/pull/109) | lumos0107 | test: 대화를 한 번에 넣은 DB와 나눠 넣은 DB 전체 비교 (#59) | 합침 |
| [#110](https://github.com/lumos0107/AI_Final_Project/pull/110) | lumos0107 | test: 원문과 LLM 기록, 사용자 고침만 남긴 DB에서 대화 DB 다시 만들기 (#59) | 합침 |
| [#111](https://github.com/lumos0107/AI_Final_Project/pull/111) | lumos0107 | test: 잘못된 대화 입력의 거절 사유와 DB에 남는 내용 확인 (#59) | 합침 |
| [#112](https://github.com/lumos0107/AI_Final_Project/pull/112) | lumos0107 | test: 새 대화의 기록 재생과 전수 계산으로 판정 결과 확인 (#59) | 합침 |
| [#113](https://github.com/lumos0107/AI_Final_Project/pull/113) | lumos0107 | test: 바뀐 묶음 안내 문구에 맞춰 거절 사유 시험 고치기 (#59) | 합침 |
| [#114](https://github.com/lumos0107/AI_Final_Project/pull/114) | lumos0107 | test: MCP 도구와 앱의 데모 판정과 전제 충돌 결과 비교 (#59) | 합침 |
| [#115](https://github.com/lumos0107/AI_Final_Project/pull/115) | lumos0107 | docs: 대화 DB 무시와 README 실행 안내 보완 (#59) | 합침 |
| [#116](https://github.com/lumos0107/AI_Final_Project/pull/116) | lumos0107 | docs: 7단계 완성 기준 점검 끝 표시와 PRD 10장 문구 고치기 (#59) | 합침 |
| [#117](https://github.com/lumos0107/AI_Final_Project/pull/117) | lumos0107 | test: 앱과 MCP가 쓰는 함수로 넣은 DB도 한 번에 넣은 DB와 비교 (#59) | 합침 |

</details>

<details>
<summary>PR 11개: 서버, 확장, 실제 모델 확인, 마감 (12/18~12/20)</summary>

| PR | 누가 | 제목 | 상태 |
|---|---|---|---|
| [#118](https://github.com/lumos0107/AI_Final_Project/pull/118) | lgosoup | feat: Lean 검증 서버와 저장소 없이 한 줄로 쓰는 실행 방법 (#79) | 합침 |
| [#120](https://github.com/lumos0107/AI_Final_Project/pull/120) | lgosoup | feat: 날짜·요일·시각·수량 비교와 모두·누군가 조건 더하기 (#119) | 합침 |
| [#121](https://github.com/lumos0107/AI_Final_Project/pull/121) | lumos0107 | spike: 시간에 따라 바뀌는 명제를 시점마다 판정해 보기 (#55) | 합침 |
| [#122](https://github.com/lumos0107/AI_Final_Project/pull/122) | lumos0107 | fix: 묶기에서 현재 메시지의 조건이나 결과 조각이 빠지면 한 번 다시 읽기 (#59) | 합침 |
| [#123](https://github.com/lumos0107/AI_Final_Project/pull/123) | lgosoup | feat: Claude Code 플러그인으로 MCP 서버와 Skill을 함께 설치하기 (#79) | 합침 |
| [#124](https://github.com/lumos0107/AI_Final_Project/pull/124) | lgosoup | fix: 실제 MCP 세션 테스트에서 나온 읽기 검사, 지시문, Skill 문제 고치기 (#79) | 합침 |
| [#125](https://github.com/lumos0107/AI_Final_Project/pull/125) | lgosoup | docs: README를 보고서로 다시 쓰고 AI 활용, 도전과 해결, 기여 문서 더하기 (#79) | 합침 |
| [#126](https://github.com/lumos0107/AI_Final_Project/pull/126) | lumos0107 | fix: Lean 검증 서버가 선언 줄과 정리 이름 줄의 명령 낱말을 거절하기 (#79) | 합침 |
| [#127](https://github.com/lumos0107/AI_Final_Project/pull/127) | lumos0107 | docs: 진행 달력을 더하고 폴더 표를 실제 폴더와 맞추기 (#43) | 합침 |
| [#128](https://github.com/lumos0107/AI_Final_Project/pull/128) | lgosoup | fix: 실제 MCP 세션 테스트 2차에서 나온 고침 인용, 지시 수락 답, 작은 모델의 도구 사용 고치기 (#79) | 합침 |
| [#129](https://github.com/lumos0107/AI_Final_Project/pull/129) | lumos0107 | docs: README를 보고서로 다시 쓰고 기록과 회의 사진을 문서로 모으기 (#80, #81) | 합침 |

</details>

<details>
<summary>이슈 44개</summary>

| 이슈 | 누가 | 제목 |
|---|---|---|
| [#1](https://github.com/lumos0107/AI_Final_Project/issues/1) | lumos0107 | 주제 도출 과정 문서화 |
| [#2](https://github.com/lumos0107/AI_Final_Project/issues/2) | lumos0107 | 협업 규칙 정리 (CONTRIBUTING.md) |
| [#5](https://github.com/lumos0107/AI_Final_Project/issues/5) | lumos0107 | 주제 결정 |
| [#6](https://github.com/lumos0107/AI_Final_Project/issues/6) | lumos0107 | AI가 커밋 이메일 설정이 맞다고 잘못 안내함 |
| [#7](https://github.com/lumos0107/AI_Final_Project/issues/7) | lumos0107 | PR 양식과 .gitignore 추가 |
| [#9](https://github.com/lumos0107/AI_Final_Project/issues/9) | lumos0107 | 사전 시험: 막연한 말에서 AI가 알맞은 모션 용어 후보를 고르는가 |
| [#10](https://github.com/lumos0107/AI_Final_Project/issues/10) | lumos0107 | 사전 시험: 외국인 세금 질문에 AI 답이 국세청 안내와 맞는가 |
| [#11](https://github.com/lumos0107/AI_Final_Project/issues/11) | lgosoup | 아이디어 3, 4 정리 |
| [#13](https://github.com/lumos0107/AI_Final_Project/issues/13) | lgosoup | 아이디어 3, 4 문서화 |
| [#16](https://github.com/lumos0107/AI_Final_Project/issues/16) | lgosoup | 아이디어 3, 4 문서 출처 정리 |
| [#18](https://github.com/lumos0107/AI_Final_Project/issues/18) | lgosoup | 아이디어 5 문서화 |
| [#20](https://github.com/lumos0107/AI_Final_Project/issues/20) | lumos0107 | 협업 도구 설계 정리와 작업 보드 만들기 |
| [#22](https://github.com/lumos0107/AI_Final_Project/issues/22) | lumos0107 | 1주차 데일리 스크럼 |
| [#23](https://github.com/lumos0107/AI_Final_Project/issues/23) | lumos0107 | 아이디어 6: 앱 없는 운영체제와 기능 블록 개발 환경 |
| [#24](https://github.com/lumos0107/AI_Final_Project/issues/24) | lgosoup | 주제 다시 정하기: 앱 기능 분리 방향에서 후보 고르기 |
| [#25](https://github.com/lumos0107/AI_Final_Project/issues/25) | lumos0107 | 2주차 데일리 스크럼 |
| [#26](https://github.com/lumos0107/AI_Final_Project/issues/26) | lgosoup | 역할 분담 정리 |
| [#28](https://github.com/lumos0107/AI_Final_Project/issues/28) | lumos0107 | 파트 A 조사 결과 정리 (대화 → 단순 문장 → 명제식) |
| [#30](https://github.com/lumos0107/AI_Final_Project/issues/30) | lgosoup | 파트 B: 요청 수학화와 린 검증 |
| [#32](https://github.com/lumos0107/AI_Final_Project/issues/32) | lgosoup | 파트 A·B 맞추기: 3·4단계 해 보기 |
| [#33](https://github.com/lumos0107/AI_Final_Project/issues/33) | lgosoup | 팀 운영 규칙 정하기 |
| [#34](https://github.com/lumos0107/AI_Final_Project/issues/34) | lgosoup | 3주차 데일리 스크럼 |
| [#36](https://github.com/lumos0107/AI_Final_Project/issues/36) | lgosoup | lgosoup PRD, Todo, 활용 작성 |
| [#38](https://github.com/lumos0107/AI_Final_Project/issues/38) | lumos0107 | lumos0107 PRD, Todo, 활용 작성 |
| [#40](https://github.com/lumos0107/AI_Final_Project/issues/40) | lumos0107 | 두 판 합친 PRD, Todo 초안 |
| [#43](https://github.com/lumos0107/AI_Final_Project/issues/43) | lgosoup | 주차별 정리 |
| [#44](https://github.com/lumos0107/AI_Final_Project/issues/44) | lgosoup | 합친 판 쓰일 곳 다시 조사 |
| [#46](https://github.com/lumos0107/AI_Final_Project/issues/46) | lumos0107 | 활용처 조사: MCP, 서비스, 앱 |
| [#47](https://github.com/lumos0107/AI_Final_Project/issues/47) | lumos0107 | 파트 A 12/3\~4 조사·시험 기록 올리기(06\~08) |
| [#50](https://github.com/lumos0107/AI_Final_Project/issues/50) | lumos0107 | 개발 전 문서 확정: README, PRD·Todo 확정판, MCP 목표 |
| [#52](https://github.com/lumos0107/AI_Final_Project/issues/52) | lumos0107 | 범위 넓히기: 약속·주장 전반, 수량 조건, 명제식 꼴 전부, Todo 날짜 빼기 |
| [#54](https://github.com/lumos0107/AI_Final_Project/issues/54) | lumos0107 | 개발 1단계: 공개 MT 예 하나로 끝까지 |
| [#55](https://github.com/lumos0107/AI_Final_Project/issues/55) | lumos0107 | 개발 2단계: 명제 계산과 Lean 완성 |
| [#56](https://github.com/lumos0107/AI_Final_Project/issues/56) | lumos0107 | 개발 3단계: LLM으로 칸 채우기 |
| [#57](https://github.com/lumos0107/AI_Final_Project/issues/57) | lumos0107 | 개발 4단계: 비교 실험 |
| [#58](https://github.com/lumos0107/AI_Final_Project/issues/58) | lumos0107 | 개발 5단계: 웹 화면, MCP, README |
| [#59](https://github.com/lumos0107/AI_Final_Project/issues/59) | lumos0107 | 개발 6단계: 마무리 점검 (완성 기준 체크) |
| [#60](https://github.com/lumos0107/AI_Final_Project/issues/60) | lgosoup | 대화 데이터의 형식과 관리 방법: 층과 관계 |
| [#65](https://github.com/lumos0107/AI_Final_Project/issues/65) | lgosoup | 4주차 데일리 스크럼 |
| [#66](https://github.com/lumos0107/AI_Final_Project/issues/66) | lgosoup | 주간 회고(KPT)를 주차별 정리(#43)에 남기기 |
| [#79](https://github.com/lumos0107/AI_Final_Project/issues/79) | lumos0107 | 12/11 진행상황 정리 |
| [#80](https://github.com/lumos0107/AI_Final_Project/issues/80) | lgosoup | 도전과 해결 기록 모으기 |
| [#81](https://github.com/lumos0107/AI_Final_Project/issues/81) | lgosoup | 기술력: AI 활용 과정과 AI 표준 기술 기록 모으기 |
| [#119](https://github.com/lumos0107/AI_Final_Project/issues/119) | lgosoup | 비교 조건과 여러 사람을 가리키는 말 더하기 |

</details>

## 13. 발표 자료

**[최종 발표 PPT 내려받기](docs/presentation/%EB%8B%A4%EC%A4%91%20%EC%82%AC%EC%9A%A9%EC%9E%90%20%EB%8C%80%ED%99%94%EC%9D%98%20%EC%88%98%ED%95%99%EC%A0%81%20%EB%AA%85%EC%A0%9C%20%EB%B6%84%EC%84%9D_%EC%B5%9C%EC%A2%85.pptx)** (40장, 시연 영상 포함)

| 슬라이드 | 내용 |
|---|---|
| 1 ~ 5 | 문제 인식, 주제 해석, 독창성 검토 |
| 6 ~ 20 | 시스템 설계 및 구현: 구조, 시연, 판정, 근거 탐색, 충분조건 탐색, AI 연동 |
| 21 ~ 28 | 도전과 해결: 대화 해석 오류, 요청 해석 오류, 정량적 검증 |
| 29 ~ 35 | AI 활용 및 프로젝트 완성도, 유용성 |
| 36 ~ 40 | 기술적 한계 및 회고 |
