# 활용 형태: MCP, Skill, 메신저 봇, 웹, 앱

우리 도구(대화 → 칸 → 명제식 → 계산과 Lean 검증)를 사람이나 다른 AI가 실제로 쓰게 하려면 어떤 형태가 가능한지 조사했습니다. GPT-6.2-Astra(max, 웹 검색)에게 조사를 맡기고, 답에 나온 출처 23곳을 원문과 다시 대조했습니다(맞음 21, 부분 2, 틀림 0). 부분 2곳은 이 문서에서 고쳐 적었습니다. 확인 기준일은 2026-12-08이고, 플랫폼 정책은 바뀔 수 있습니다. GPT 답 원문은 [gpt_review/01_forms_answer.md](gpt_review/01_forms_answer.md)에 있습니다.

## 1. 한눈에 보기

```mermaid
flowchart LR
    A["판정기<br>judge"] --> B["웹 화면<br>첫 판"]
    A --> C["MCP<br>도구"]
    C --> D["Skill<br>절차"]
    A --> E["HTTP<br>API"]
    A --> F["답 검증<br>가드레일"]
```

1) 모든 형태가 같은 판정 함수 하나를 부르게 합니다. 형태마다 계산을 따로 만들면 결과가 갈릴 수 있습니다.
2) 발표 시연은 지금 계획한 웹 화면에 로컬 MCP 도구 `judge_case` 하나와 작은 Skill을 더하는 것이 가장 현실적입니다(4장 가).
3) 발표 뒤 일반 사용자에게는 붙여 넣기 웹, 그다음 카카오톡 대화 내보내기 파일, 그다음 모바일 공유 순서가 맞습니다. 단체방에 봇을 넣는 길은 카카오 제휴가 필요해 학생 팀이 12/20 전에 기대기 어렵습니다.
4) 고르는 기준은 "봇을 넣을 수 있나"보다 "판정에 필요한 발언을 빠짐없이 얻을 수 있나"입니다. 조건 하나가 빠지면 판정이 바뀝니다.

## 2. 형태별 비교

"12/20까지"는 2인이 핵심 기능을 먼저 끝내고 그 형태 하나만 더한다고 가정한 짐작입니다.

### 가. AI 쪽 형태

| 형태 | 쓰는 흐름 | 대화를 얻는 길 | 12/20까지 | 걱정 |
|---|---|---|---|---|
| 로컬 MCP(stdio) | Claude Code 같은 AI 앱에 대화를 붙이면 AI가 칸을 채워 내 PC의 판정기를 부름 | AI 앱이 호출 인자에 넣은 것만 받음. MCP 연결 자체에는 채팅 기록을 읽는 권한이 없음 | 높음 | 원문은 클라우드 AI에도 감 |
| 원격 MCP(HTTP) | 다른 AI나 다른 PC가 같은 주소로 부름 | 호출한 쪽이 넘긴 것만 받음 | 중간(공개 예만) | 서버 로그에 원문이 남을 수 있음, 인증 필요 |
| MCP Apps, OpenAI Apps SDK | AI 답 아래에 결과 표를 띄우고 전언을 켜고 끔 | 일반 MCP와 같음 | 중간~낮음 | 웹 화면과 두 벌로 만들어야 함 |
| Agent Skill | `/attendance` 같은 절차를 AI가 따라 칸을 채우고 MCP를 부름 | 지금 대화와 사용자가 준 파일 | 높음 | AI가 절차를 다 지키는지는 매번 다름 |

### 나. 카카오

| 형태 | 확인한 것 | 우리에게 뜻하는 것 |
|---|---|---|
| 카카오톡 봇 API | 제휴 신청 뒤 쓸 수 있고, 일반·오픈·팀 채팅방에 봇을 초대할 수 있음. 카카오는 제휴 제안에 30일 안에 회신함[1]. 문서에 나온 메시지 이벤트는 사용자가 봇에게 보낸 메시지뿐임[2] | 방의 일반 발언 전체나 지난 기록을 읽는 기능은 문서에 나오지 않음. 12/20 전 제휴 승인도 어려움 |
| 카카오톡 ChatGPT 챗봇 | 2026-06-16 출시, 단체방과 1:1 방에서 씀[3] | 단체방 안 AI는 이미 있음. 우리와 비교할 대상 |
| 카나나 | 카카오톡 안 카나나는 대화 맥락으로 일정·장소를 제안함. 따로 있던 카나나 앱과 PC 서비스는 2026-10-15에 끝남[4] | 외부 팀이 판정기를 넣는 공개 인터페이스는 못 찾음. 발표의 비교 사례로 씀 |
| PlayMCP | 원격 MCP 서버(Streamable HTTP)만 받음. 엔드포인트 입력 → 정보 불러오기 → 임시 등록 → AI 채팅 시험, 공개는 심사[5] | 우리 서버를 인터넷에 띄우면 카카오 쪽 AI에서 시험할 수 있음. 로컬 stdio는 안 됨 |
| PlayMCP 공모전 | 2026 "AGENTIC PLAYER 10", 예선 통과 20개 서비스를 카카오톡 안 카카오툴즈로 공개[6] | 외부 MCP 도구가 카카오톡 사용자에게 간 선례. 단체방 원문을 읽게 해 준 선례는 아님 |
| 대화 내보내기 | Windows와 Mac은 TXT로 저장. Windows는 채팅방 메뉴 → 대화 내용 → 대화 내보내기 또는 Ctrl+S. Android와 iOS는 메뉴 이름이 서로 다름[7] | 사용자가 직접 내보낸 파일은 권한 문제가 가장 적음. 여러 줄 메시지를 하나로 묶은 뒤 m1, m2 번호를 붙여야 근거 번호가 맞음 |

### 다. 다른 메신저 봇

| 메신저 | 일반 메시지를 읽는 조건 | 확인한 바뀐 점 |
|---|---|---|
| Discord | 메시지 본문은 Message Content 권한이 필요함. 봇 멘션, 봇과의 DM 등은 예외 | 2026-06-10부터 앱을 쓸 수 있는 사용자가 10,000명 이상이면 권한 심사, 심사는 매년 다시 받음(예전 기준은 서버 100개)[8] |
| Slack | 채널 종류마다 `channels:history` 같은 권한이 필요 | 2025-05-29부터 Marketplace 밖에서 상업 배포하는 새 앱은 기록 읽기가 분당 1회, 한 번에 15개로 줄어듦. 조직 내부용 앱은 해당 없음[9] |
| Telegram | 기본은 privacy mode라 명령과 답장만 받음. 관리자 봇이나 privacy mode를 끈 봇은 모든 새 메시지를 받음[10] | 지난 기록 가져오기와는 다른 기능 |
| LINE | 그룹 참여 설정은 기본 꺼짐. 한 그룹에 공식 계정은 한 번에 하나[11] | |
| 네이버 밴드 | 공개 API는 글과 댓글만, 채팅 API는 목록에 없음. 2025-09-15부터 새 서비스는 사전 심사[12] | |

1) 시험해 보기 가장 쉬운 것은 우리 팀 디스코드처럼 동의한 사람만 있는 채널입니다.
2) 실제 친구 단톡방(카카오톡)에 바로 붙이는 길은 이번 조사에서 찾지 못했습니다.

### 라. 웹, 앱, 확장, 검증기

| 형태 | 쓰는 흐름 | 12/20까지 | 걱정 |
|---|---|---|---|
| 웹(붙여 넣기) | 필요한 발언만 복사해 붙이고 사람과 질문을 고름 | 가장 높음(첫 판 범위) | 복사하지 않은 조건은 계산에 못 들어감 |
| 웹(내보낸 파일 선택) | 카카오톡 TXT를 고르고 분석할 구간을 자름 | Windows TXT 한 형식은 높음 | 몇 달 치 사담과 이름이 섞임. 구간 자르기를 전송보다 먼저 |
| 공개 HTTP API | 다른 서비스가 칸과 질문을 보내 JSON을 받음 | 중간 | 인증, 요청 제한 |
| 모바일 공유 | 내보낸 파일을 "공유 → 우리 앱"으로 보냄 | Android 한 기기는 중간 | 임시 파일에 원문이 남음 |
| Android 알림 읽기 | 새 알림에서 문장을 뽑음 | 판정용으로는 낮음 | 무음 방, 잘린 알림, 지난 발언이 빠져 대화가 불완전함 |
| 브라우저 확장 | 웹 메신저 화면에서 고른 글을 보냄 | 중간 | 디스코드처럼 화면 긁기를 금지한 곳이 있음 |
| 답 검증기(가드레일) | 다른 LLM이 쓴 "누가 오나" 답을 우리 판정과 대조해 일치, 반대, 근거 부족으로 돌려줌 | 구조화된 답 비교는 높음 | 두 쪽이 같은 잘못된 칸을 쓰면 못 잡음 |

## 3. MCP로 열 때

### 가. 사양 판

1) 2026-12-08 기준 MCP 현재 판은 2026-07-28이고, 상태를 들고 있는 양방향 프로토콜에서 요청·응답 중심의 무상태 프로토콜로 바뀌었습니다[13].
2) 2025-06-18 판에서 구조화된 도구 출력, elicitation(사용자에게 되묻기), 도구 결과 안의 리소스 링크가 들어왔고, 2025-11-25 판에서 URL 방식 elicitation과 JSON Schema 2020-12 기본 방언이 들어왔습니다[14].
3) 시연 PC에서는 실제로 쓰는 AI 앱과 SDK가 함께 지원하는 판에 맞춰 고정합니다.

| MCP 기능 | 우리 쓰임 |
|---|---|
| Tools와 `outputSchema` | `judge_case`가 판정, 근거 메시지, Lean 상태를 구조화된 JSON으로 돌려줌 |
| Resources | "~면", "~때만", 전언, 미정의 뜻을 읽기 전용 규칙 문서로 제공. 실제 단톡 원문은 두지 않음 |
| Prompts | "칸 확인 → 사람 고르기 → 판정 → 근거 보기" 절차 틀 |
| Elicitation | "여기서 '나'는 지현인가요?"처럼 해석이 갈리는 곳을 사용자에게 되물음. 지원하는 앱에서만 |

### 나. 도구 설계

| 도구 | 언제 부르나 | 받는 것 | 돌려주는 것 |
|---|---|---|---|
| `judge_case` | 주어진 발언만으로 누구의 참석이 확정되는지 물을 때 | 칸(case JSON), 목표 | 전언 켬과 끔 각각의 판정(반드시 참, 반드시 거짓, 미정, 전제 충돌), 근거 메시지, Lean 상태 |
| `find_condition` | 무엇이 더 정해지면 확정되는지 물을 때 | 칸, 목표, 전언 사용 여부, 가정해도 되는 후보 | 이미 확정, 찾음, 없음, 전제 충돌 가운데 하나와 가장 짧은 조건들, 조건별 근거 |
| `explain_premises` | 어떤 발언을 어떤 문장과 식으로 옮겼는지 볼 때 | 칸, 메시지 번호 | 말한 사람, 원래 출처, 전언 여부, 코드가 만든 문장과 식 |

1) 원문에서 한 번 뽑은 칸을 고정하고 세 도구가 같은 칸을 받게 합니다. 설명할 때 원문을 다시 해석하면 근거가 처음 계산과 달라질 수 있습니다.
2) GPT 답에는 JSON Schema 초안이 있지만 사람 ID를 `p1`처럼 새로 지었습니다. 실제로는 우리 칸 형식과 Lean 이름 규칙(영어 원자 ID, 합친 PRD 7장)을 그대로 씁니다. Todo 5-8의 `judge_case(case_id, hearsay)`가 첫 판입니다.
3) GPT가 MT 예를 진리표로 다시 계산한 결과는 합친 PRD 10장의 정답과 같습니다(전언 켬 준호 확정 참석, 끔 미정, 끔에서 준호의 조건 {수빈 참석}, 교수를 후보에 넣으면 {교수 불참}도 답).

### 다. 이미 있는 논리·증명 MCP 서버

| 서버 | 하는 일 | 마지막 갱신 | 우리와 다른 점 |
|---|---|---|---|
| z3smt-mcp[15] | Z3/SMT 풀이기로 제약의 만족 가능성 검사 | 2026-01-24 | 문제 식은 부르는 쪽이 만듦. 한국어 발언, 전언, 근거 번호는 다루지 않음 |
| MCP Solver(Stefan Szeider)[16] | v4는 PySAT, MaxSAT, Z3, CPMpy(제약 프로그래밍), clingo(ASP), DIDP 백엔드. LLM이 백엔드용 프로그램을 씀 | 2026-11-22 | 범용 제약 풀이. 우리는 LLM이 정해진 칸만 채우고 식은 코드가 만듦 |
| lean-lsp-mcp[17] | Lean 언어 서버로 목표 상태, 오류, 정리 검색 | 0.33.0, 2026-11-03 | Lean 증명 작업용. 참석 판정, 최단 조건, 전언 비교는 없음 |
| PrologMCP[18] | stdio로 SWI-Prolog에 질의 | 2026-06-19 | Prolog 질의 실패를 곧 "반드시 불참"으로 읽을 수 없음. 우리는 참과 거짓이 각각 가능한지 따로 검사 |
| Imandra Universe[19] | 추론 엔진별 원격 MCP 서버들(Streamable HTTP, OAuth). 2025-06-04 출시 | 서버 배포일 미공개 | AI가 형식 추론기를 부르는 상용 서비스가 이미 있음. 우리 차이는 한국어 단톡의 어느 발언이 결론을 내는지 보여 주는 것 |

1) 논리 풀이기를 MCP로 여는 것 자체는 새롭지 않습니다. 우리 MCP의 차이는 입력이 한국어 단톡 발언이고, 결과가 사람별 참석 판정, 전언 켬·끔, 확정에 필요한 조건, 근거 메시지라는 점입니다.

### 라. 붙일 수 있는 AI 앱

| AI 앱 | 로컬(stdio) | 원격(HTTP) | 메모 |
|---|---|---|---|
| Claude Desktop, Claude Code | 됨 | 됨 | 시연에 가장 쉬움. `claude mcp add`로 등록 |
| ChatGPT | 직접은 안 됨 | 공개 HTTPS 주소나 OpenAI 터널 | 사용자 MCP 전체 기능은 Business, Enterprise/Edu. Pro는 읽기·가져오기 권한만[20] |
| Grok Build(옛 Cursor) | 됨 | 됨 | 2026-11-30부터 Cursor가 Grok Build 데스크톱 앱이 됨[21] |
| VS Code(Copilot) | 됨 | 됨 | MCP Apps는 실험 기능 |
| 카카오 PlayMCP | 안 됨 | 됨 | 3장 나 표 참고 |

### 마. AI가 도구를 부르게 할 때의 이점과 위험

| 쟁점 | 근거 | 우리 설계 |
|---|---|---|
| 추론을 계산기에 맡기면 나아짐 | Logic-LM, GPT-4, FOLIO 시험 204문제(영어): 그냥 묻기 69.11%, 사고 과정 70.58%, Logic-LM 78.92%(표 2)[22] | 한국어 단톡 정확도는 우리 비교 실험으로 따로 잼 |
| AI가 도구를 안 부를 수 있음 | 자동 선택(auto)이면 도구를 하나도 안 부를 수도 있음[25] | 웹의 "판정" 단추는 코드가 판정기를 직접 부름. MCP 시연은 실제 호출 기록을 보여 주고, 호출 없이 나온 답에는 검증 표시를 붙이지 않음 |
| 도구 설명 문장에 따라 선택이 바뀜 | Li·Qiao·Gao 2026: 모델 5개, 과제 5개, 과제당 질의 50개. 설명 효과 추정 30개 중 21개가 0을 벗어났고 모두 양의 방향[23] | `judge_case`와 `find_condition` 설명을 분명히 나누고, 바꾸기 전후 올바른 호출 수를 셈 |
| 설명을 늘려도 늘 좋아지지는 않음 | Hasan 외 2026: MCP-Universe 231과제에서 설명 보강 뒤 과제 성공률 중앙값 +5.85%p, 16.67%의 경우는 떨어짐[24] | 길게 쓰기보다 두 도구가 갈리는 한국어 예로 시험 |
| 칸을 잘못 채워도 Lean은 통과함 | 스키마는 자료형만, Lean은 받은 식의 증명만 검사함 | 원문 번호 → 칸 → 문장 → 식을 한 줄로 보여 주고, 평가도 칸 정확도와 판정 정확도를 나눠 셈 |

## 4. 권하는 것

### 가. 12/23 발표 시연

1) 웹에 공개 MT 예 m1~m5를 붙이고, m2의 `수빈 → 지현`과 m5의 "말한 사람 조교, 원래 출처 모름"을 펼쳐 보입니다.
2) 준호를 누르면 전언 켬은 확정 참석, 끔은 미정입니다. 미정이면 참과 거짓이 되는 경우를 하나씩 보여 줍니다.
3) 전언을 끈 상태에서 "확정되려면?"을 눌러 {수빈 참석}과 근거 m2·m4를 보입니다.
4) Claude Code에서 Skill을 실행해 같은 칸으로 `judge_case`를 부른 기록과 결과가 웹과 같음을 보입니다. Skill은 절차를 다시 쓰는 것, MCP는 다른 AI가 우리 계산기를 쓰는 것으로 설명합니다.
5) 시간이 남으면 "m6 수빈: 나는 이번엔 안 가"를 더해, 전언을 켠 상태의 전제 충돌(m3·m5·m6)을 보입니다.

채점 항목 "Skill·MCP 사용"의 근거로는 Skill 파일, 도구 호출 기록, 계산과 Lean 결과가 하나씩 있으면 됩니다.

### 나. 발표 뒤

| 누가 | 형태 | 이유 |
|---|---|---|
| 일반 단톡 참여자 | 붙여 넣기 웹 → 카카오톡 TXT 파일 → 모바일 공유 | 봇 초대나 모든 사람의 앱 설치가 필요 없고, 분석 구간을 사용자가 정함 |
| 다른 AI와 개발자 | 원격 MCP와 HTTP API(같은 판정 규칙) | MCP를 쓰는 AI 앱과 일반 서비스 모두 부를 수 있음 |
| 팀, 동아리 | 동의한 디스코드 채널이나 슬랙 내부 앱 | 채널과 스레드로 범위를 좁힐 수 있음 |
| LLM 서비스 운영자 | 답 검증 API | 판정이 "미정"인데 LLM 답이 "확정"이면 근거 부족으로 알려 줌 |

### 다. 우리 계획과의 관계

1) 합친 PRD 5장은 카카오톡 연동, 챗봇, 모바일 앱을 첫 판에서 뺐습니다. 이번 조사도 같은 결론입니다(제휴, 심사, 권한 문제).
2) 합친 PRD 9장의 열린 질문 "판정기를 MCP 도구로 열지"에는 로컬 `judge_case` 하나를 권합니다. 같은 판정 함수를 감싸기만 하면 되고, 채점 항목과 바로 이어집니다. 회의에서 정합니다.

## 5. 확인 못 한 것

1) 카카오 단체방의 멘션 없는 일반 메시지를 받는 방법, 설치 전 기록 조회, 학생 팀 제휴 가능성
2) PlayMCP 로그인 뒤 심사 화면, 카나나 앱 종료 공지 원문(보도로만 확인)
3) OS와 앱 판별 실제 내보내기 파일(인코딩, 여러 줄 메시지, 시스템 메시지). 우리 시험방 파일로 확인해야 함
4) 팀 계정의 ChatGPT 요금제 권한, 각 AI 앱의 MCP 판과 elicitation 지원 실측
5) 한국어 단톡에서의 칸 정확도, 도구 호출률, 응답 시간(아직 우리 측정값 없음)

## 출처

확인일은 모두 2026-12-08입니다. "(대조 안 함)"을 붙인 출처는 GPT 답에 있던 것으로, 이번 원문 대조 범위에 넣지 않았습니다.

1. 카카오 디벨로퍼스, 카카오톡 봇 이해하기: https://developers.kakao.com/docs/ko/bot/common
2. 카카오 디벨로퍼스, 채팅방 이벤트 웹훅: https://developers.kakao.com/docs/ko/bot/webhook
3. 카카오, 카카오톡 채팅방 ChatGPT 챗봇 출시(2026-06-16): https://www.kakaocorp.com/page/detail/12056
4. ZDNet Korea, 카카오 카나나 앱·PC 서비스 10월 15일 종료(2026-09-15): https://zdnet.co.kr/view/?no=20260915141629
5. 카카오 기술 블로그, PlayMCP 개발·인증·등록(2025-09-08): https://tech.kakao.com/posts/734
6. 카카오, AGENTIC PLAYER 10 개최(2026-06-17): https://www.kakaocorp.com/page/detail/12059
7. 카카오 고객센터, 대화 내용 저장: https://cs.kakao.com/helps_html/1073209354?locale=ko
8. Discord, Updated requirements to how apps access data in servers(2026-06-10): https://discord.com/blog/updated-requirements-to-how-apps-access-data-in-servers
9. Slack, Rate limit changes for non-Marketplace apps(2025-05-29): https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps/
10. Telegram, Bot Features: https://core.telegram.org/bots/features
11. LINE Developers, Group chats: https://developers.line.biz/en/docs/messaging-api/group-chats/
12. BAND Developers, API 목록과 신규 앱 심사 공지(2025-08-12): https://developers.band.us/develop/guide/api, https://developers.band.us/develop/policy/notice
13. MCP Versioning, 2026-07-28 릴리스 글: https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning, https://blog.modelcontextprotocol.io/posts/2026-07-28/
14. MCP 변경 기록 2025-06-18, 2025-11-25: https://modelcontextprotocol.io/specification/2025-06-18/changelog, https://modelcontextprotocol.io/specification/2025-11-25/changelog
15. z3smt-mcp: https://github.com/NewJerseyStyle/z3smt-mcp
16. MCP Solver: https://github.com/szeider/mcp-solver
17. lean-lsp-mcp: https://github.com/oOo0oOo/lean-lsp-mcp
18. PrologMCP: https://github.com/dicelab-rhul/PrologMCP
19. Imandra Universe MCP: https://docs.imandra.ai/universe/mcp/, 출시 글: https://www.imandra.ai/articles/imandra-universe-launch
20. OpenAI, Connecting custom MCP servers in ChatGPT: https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
21. Grok, Cursor is now Grok Build(2026-11-30): https://grok.com/news/cursor-is-now-grok-build
22. Pan 외, Logic-LM, EMNLP 2023 Findings: https://aclanthology.org/2023.findings-emnlp.248.pdf
23. Li·Qiao·Gao, Which Metadata Matters for LLM Tool Selection in MCP?(2026): https://arxiv.org/html/2610.14334v1
24. Hasan 외, MCP Tool Descriptions Are Smelly!(2026): https://arxiv.org/html/2602.14878v3
25. (대조 안 함) OpenAI, Function calling(tool choice): https://developers.openai.com/api/docs/guides/function-calling
