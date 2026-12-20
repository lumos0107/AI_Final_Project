# 2라운드: 외부 AI 엔지니어 (반론 뒤 독창성 재채점, 11/25)

반론은 [input/round2_rebuttal.md](input/round2_rebuttal.md)에 있습니다.

**[답 원문]**

## 1) 반론에 대한 판단

**반론 1 (카드 21)**

1. 이 운영체제를 실제로 만든 곳이 없다는 주장
   - 맞는 점: 1라운드에서 든 것 가운데 Nothing Essential OS는 발표만 했고 2027년 상반기가 목표다. 이걸 "이미 있는 것"처럼 센 것은 지나쳤다. 구글과 애플이 자기 기기와 자기 형식(AppFunctions, App Intents) 안에 머문다는 지적도 맞다.
   - 맞지 않는 점: "출시된 운영체제는 없다"가 "본 적 없다"를 뜻하지는 않는다. 검색해 보니 Thumbless OS(marmelab, 2025.7)는 LLM을 핵심에 두고 MCP 서버로 기능을 넓히는 모바일 운영체제 시제품이고, 코드도 공개돼 있다. AppLess(앱도 홈 화면 아이콘도 없이 요청하면 화면이 생김)와 MCP-OS(프로그램 대신 LLM이 논리와 화면을 맡는 개념 저장소) 같은 공개 실험도 더 있다. 기준이 "본 적 있는가"라면 시제품과 실험도 본 것에 들어간다.
2. "같은 방향을 발표했다"와 "본 적 있다"는 다르다는 주장
   - 맞는 점: 원칙으로는 맞다. 발표만 한 것(Essential OS)은 빼고 다시 봤다.
   - 맞지 않는 점: 빼고 나서도 "LLM 대화창 하나 + MCP 기능 + 말로 화면 만들기"는 Thumbless OS와 AppLess에 이미 있다. 그래서 발표만 한 것을 빼도 결론은 크게 바뀌지 않는다.
3. 아무도 만들지 않은 것은 "공개 표준 블록 + 환경 전체 + 저장해 계속 쓰기"라는 주장
   - 맞는 점: 한 문장 정의가 1라운드 카드보다 선명해졌다. 따로 놓고 보면 남과 다른 점도 맞다. 구글·애플·Nothing과는 공개 표준이라는 점이 다르고, Thumbless OS·AppLess와는 만든 것을 저장해 다시 쓴다는 점이 다르다. 조사한 범위에서 셋을 다 갖춘 것은 찾지 못했다.
   - 맞지 않는 점: 셋 하나하나는 어딘가에 이미 있고, 새로운 것은 묶은 방식이다. 또 "환경 전체"가 "위젯 여러 개를 말로 만들어 홈 화면에 둔 것"과 무엇이 다른지 정의에도 4주 결과물에도 없다. 알림과 기능 묶음이 더해진다는 정도다.
4. 대화창 안에서 한 번 나오는 결과와 저장된 기본 화면은 다르다는 주장
   - 맞지 않는 점: 이 반론이 가장 약하다. Nothing Essential Apps와 구글 Create My Widget이 만든 위젯은 홈 화면에 저장돼 계속 쓰인다. 카드 22가 직접 적은 Claude 아티팩트도 MCP로 실제 서비스와 연결되고, 저장 기능이 있어서 다시 열어 쓸 수 있다. "아침마다 오늘 일정·날씨·엄마 메시지만 보여 줘"를 아티팩트로 만들어 저장해 두는 것은 지금도 한두 문장이면 된다. 결국 남는 차이는 "켜자마자 그 화면이 나오는가(운영체제 기본 화면인가)"뿐이다. 그런데 4주 결과물은 웹으로 만든 가짜 폰 화면이라서, 이 차이를 결과물로 보여 주지 못한다.
   - 맞는 점: 한 번의 응답과 계속 쓰는 환경이 다르다는 원칙 자체는 맞다. 다만 비교 대상이 "한 번의 응답"이 아니라 "저장되는 아티팩트·위젯"이어야 한다.

**반론 2 (카드 22)**

1. Lovable, Replit의 커넥터는 도구 회사가 고른 연동이고, 검증된 블록을 먼저 쓰게 하는 환경을 전면에 내세운 곳은 없다는 주장
   - 맞지 않는 점: 검색해 보니 Base44가 바로 그렇게 한다. Base44는 "Everything's already built in"을 앞세우는 비전공자용 앱 빌더다. 로그인·세션, 데이터베이스, SendEmail, UploadFile·UploadPrivateFile, 파일에서 데이터 뽑기, InvokeLLM을 플랫폼이 운영하는 내장 기능으로 제공한다. 사용자가 "이 요청 페이지에 UploadFile로 PDF 올리는 칸 넣어 줘"처럼 말하면, AI가 그 기능을 새로 짜지 않고 내장 블록을 쓴다. Lovable도 로그인과 데이터베이스는 Supabase 연동을 기본으로 쓴다.
   - 맞는 점: "도구 회사가 고른 연동"이라는 지적은 맞다. Base44의 블록은 그 회사 SDK에 묶여 있고 공개 표준(MCP, 에이전트 스킬)이 아니다. 하지만 이건 블록의 형식이 다른 것이지, "검증된 블록을 먼저 쓴다"는 핵심 생각이 다른 것은 아니다.
2. Composio, Pipedream, Zapier는 비전공자용 앱 개발 환경이 아니라는 주장
   - 맞는 점: 맞다. 셋은 에이전트와 자동화를 위한 기능 모음이고, 비전공자가 앱을 만드는 환경과는 대상이 다르다. 1라운드에서도 겹치는 근거로 크게 치지는 않았다.
   - 맞지 않는 점: 셋을 빼도 독창성 판단의 중심은 Base44, Lovable, Replit, Claude 아티팩트 쪽이다. 그래서 점수는 바뀌지 않는다.

## 2) 독창성 점수

| 카드 | 1라운드 | 2라운드 | 바뀐 이유 또는 그대로 둔 이유 |
|---|---|---|---|
| 21. 앱 없는 운영체제 | 2 | 2 | 반론 1~3은 일부 맞다. 발표만 한 Essential OS를 빼고, 정의가 "공개 표준 블록 + 환경 전체 + 저장"으로 선명해졌다. 이것만 보면 "비슷한 것은 있지만 분명한 차이 하나"(3점)에 가까워진다. 하지만 기준에는 "범용 AI 채팅에 한두 문장 지시로 같은 결과가 나오면 낮춤"이 있다. 4주 결과물(웹 가짜 폰 + MCP 블록 + 저장된 아침 화면)은 MCP를 연결한 Claude 아티팩트를 저장해 두는 것으로 거의 그대로 나온다. 반론 4가 이 점을 넘지 못해서 한 칸을 다시 내렸다. 결과적으로 2점을 유지한다. |
| 22. 기능 블록 개발 환경 | 2 | 2 | 반론 2-2(Composio 등은 앱 개발 환경이 아님)는 받아들였다. 그런데 반론 2-1의 "전면에 내세운 곳이 없다"는 Base44 때문에 맞지 않았다. 비전공자용 앱 빌더가 검증된 내장 기능(로그인, DB, 메일, 파일 올리기, LLM 부르기)을 AI가 먼저 쓰게 하는 것을 핵심 장점으로 앞세우고 있다. 남는 차이는 "블록이 한 회사 SDK가 아니라 공개 표준(MCP, 스킬)이라 옮겨 쓸 수 있다" 하나다. 이 차이가 비전공자에게 무엇을 바꾸는지 카드에 없어서 3점으로 올리기에 모자란다. |

## 3) 점수를 더 올리려면 반론에 무엇이 더 필요한가

- **카드 21**
  - 비교 대상을 바꿔야 한다. "대화창의 한 번 응답"이 아니라 "MCP를 연결한 Claude 아티팩트·Nothing 위젯을 저장해 쓰는 것"과 비교해서, 이 안에서만 되는 일을 하나 보여 줘야 한다.
  - 후보는 "환경 전체"라야만 생기는 기능이다. 예를 들면 여러 블록을 묶은 알림 규칙이 기기 전체에 걸려서 아티팩트를 열지 않아도 작동하는 것, 또는 한 사용자가 만든 조합을 다른 회사 기기와 다른 LLM에서 그대로 불러 쓰는 것(공개 표준의 장점을 직접 보여 줌)이다.
  - 그 차이를 4주 결과물과 실험 항목(예: 같은 조합을 서로 다른 LLM 두 개에서 다시 실행해 성공한 수)으로 재면, 3점으로 볼 근거가 된다.
- **카드 22**
  - Base44와 무엇이 다른지 한 줄이 필요하다. 이를테면 "블록이 공개 표준이라 Lovable, Claude, Cursor 어디서든 같은 검증 블록을 쓴다", 또는 "LLM이 블록을 두고 같은 기능을 새로 짜려 하면 막고, 블록마다 보안 시험 묶음을 붙여 통과한 것만 쓰게 한다" 같은 것이다.
  - 실험의 (가)를 "일반 바이브 코딩"이 아니라 "Base44 내장 기능" 또는 "Lovable + Supabase"로 두고, 보안 문제 수에서 차이가 나는지 재야 한다.
  - 그 한 줄과 측정이 있으면 3점으로 올릴 수 있다.

## 4) 쓴 도구

- Read: round2_rebuttal.md (1라운드에 읽은 cards.md, cards_idea5.md, judge_ai_engineer.md, cards_idea6.md를 기준으로 씀, 고치지 않음)
- WebSearch 2회 (허용 3회 가운데)
  - "Base44 built-in integrations auth database send email upload file AI app builder non-developers instead of writing code"
    - 결과: Base44가 로그인, NoSQL DB, SendEmail, UploadFile·UploadPrivateFile, 파일에서 데이터 뽑기, InvokeLLM을 플랫폼이 운영하는 내장 기능으로 제공하는 것을 확인했다. API 키나 따로 설정할 것이 필요 없고, 문서에 말로 내장 기능을 붙이는 예시 프롬프트가 있다. 기능 소개 페이지 제목도 "Everything's already built in"이다.
    - 영향: 반론 2-1("전면에 내세운 곳이 없다")이 맞지 않는다고 판단해, 카드 22를 2점으로 유지했다.
  - "open source LLM launcher MCP phone home screen generated from natural language saved persistent "generative OS" 2026"
    - 결과: Thumbless OS(LLM 핵심 + MCP 확장 모바일 운영체제 시제품, 공개 코드), AppLess(요청할 때마다 화면 생성, 스스로 "앱을 대신하는 것은 아니다"라고 밝힘), MCP-OS(개념 저장소), nanoMuse(MCP·스킬을 쓰는 개인 에이전트), taOS(MCP 플러그인 관리와 위젯 중심 홈 화면, 배치는 고정)가 나왔다. "LLM 런처 + MCP + 저장해 계속 쓰는 생성 화면"을 다 갖춘 것은 찾지 못했다.
    - 영향: "셋을 다 갖춘 것은 없다"는 반론 1-3을 일부 인정했다. 하지만 LLM 핵심 + MCP 운영체제 시제품이 이미 있어서, "본 적 없다"는 반론 1-1은 받아들이지 않았다. 3점 쪽으로 올라갈 근거는 생겼지만, Claude 아티팩트로 같은 결과가 나온다는 감점 때문에 2점을 유지했다.
- 출처
  - [Base44 built-in integrations](https://docs.base44.com/Integrations/built-in-integrations)
  - [Base44 Using integrations](https://docs.base44.com/Integrations/Using-integrations)
  - [Base44 features](https://base44.com/features)
  - [Thumbless OS (marmelab)](https://marmelab.com/blog/2025/07/21/thumbless-os-what-if-ai-was-the-heart-of-the-system)
  - [AppLess wiki](https://github.com/thesysdev/appless/wiki)
  - [MCP-OS](https://github.com/zuber-techdev/MCP-OS)
  - [nanoMuse](https://github.com/nano-muse/nanoMuse/wiki)
  - [taOS](https://github.com/jaylfc/taOS)
