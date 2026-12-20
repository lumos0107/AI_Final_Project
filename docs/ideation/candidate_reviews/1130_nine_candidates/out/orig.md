# 독창성 심사 결과 (후보 카드 9장)

- 평가일: 2026-11-30
- 보는 기준: 독창성 하나만 본다. 필요성과 창의성은 보지 않았다.
- 조합이라는 이유로는 깎지 않았다. 같은 조합이 이미 있을 때만 낮췄다.
- 찾은 방법: 후보마다 웹 검색 5번. 네 관점(가. 상용 제품·앱, 나. 연구 논문·오픈소스, 다. 빅테크 기능, 라. 특허)을 모두 찾았다.
- 표시: (본문 확인)은 페이지나 PDF를 직접 열어 읽은 것, (검색 요약만)은 검색 결과 요약만 본 것이다. 초록 페이지만 읽은 논문은 (본문 확인, 초록)으로 적었다.

---

## 후보 K. 앱 대신 기능을 내놓는 폰

- 점수: **2**
- 가장 가까운 것
  1. [Mobile-MCP: Implementing the Model Context Protocol via Android's Inter-Application Communication Mechanisms](https://songlh.github.io/paper/mobile_mcp.pdf) (본문 확인, 초록과 서론)
     - 하는 일: 안드로이드 앱이 기능을 MCP 방식으로 잘게 내놓고, LLM 비서가 이를 찾아 인자를 넣어 호출한다. "화면을 흉내 내는 GUI 방식 대신"이라는 문제 제기도 카드와 같다.
     - 카드와 다른 점: 기능별 허락, 엮은 조합 저장, 아이콘 없는 폰은 다루지 않는다.
  2. [Android AppFunctions (Android Developers Blog, 2026-02-25)](https://android-developers.googleblog.com/2026/02/the-intelligent-os-making-ai-agents.html) (본문 확인)
     - 하는 일: 앱이 스스로 설명하는 함수를 내놓고 Gemini가 자연어 요청에 맞는 함수를 골라 실행한다. 구글이 직접 "기기 안에서 도는 MCP"에 견준다. 사진을 찾은 뒤 문자 보내기 같은 후속 요청도 이어진다. S26, Pixel 10에서 베타.
     - 카드와 다른 점: 여러 앱 기능을 한 흐름으로 엮어 저장하는 것, 기능별 허락 화면은 글에 없다.
  3. [Apple App Intents와 Siri (WWDC26 세션 240)](https://developer.apple.com/videos/play/wwdc2026/240/) 및 [ppc.land 보도](https://ppc.land/apple-opens-siri-ai-to-all-developers-but-apps-cant-ship-it-until-spring/) (검색 요약만)
     - 하는 일: 앱이 동작을 App Intents로 내놓고 Siri가 앱을 넘나들며 실행한다. 노출은 동작 하나씩 앱이 고른다. 엮은 동작을 저장해 쓰는 것은 단축어(Shortcuts)가 이미 맡고 있다.
     - 카드와 다른 점: 사용자가 기능마다 허락을 켜고 끄는 화면은 확인하지 못했다.
  4. [Deutsche Telekom 앱 없는 AI 폰 콘셉트 (MWC 2024, Brain.ai)](https://www.telekom.com/en/newsroom/latest-updates/media-information/2024/2/ai-phone-deutsche-telekom-wants-to-free-smartphones-from-apps) (검색 요약만)
     - 하는 일: 앱 아이콘 대신 AI 비서 하나가 일을 처리하는 폰. 카드가 말한 "끝까지 가면" 모습과 같다.
     - 카드와 다른 점: 앱 기능을 MCP로 낱개로 내놓는 구조는 아니다.
- 라. 특허: 찾지 못함 (검색어: patent operating system exposing application functions to language model assistant composing functions user saved workflow instead of app icons). 대신 앱 아이콘 대신 자연어 창을 두자는 AgentOS 논문([arXiv 2603.08938](https://arxiv.org/abs/2603.08938))이 나왔다 (검색 요약만).
- 남는 차이: 기능마다 사용자가 허락을 따로 정하고, 한 번 엮은 조합을 저장해 "나만의 앱"으로 쓰는 세부 규칙 정도만 남는다.
- 범용 AI 채팅으로 되는지: 채팅 창만으로는 안 된다. 다만 폰에 들어간 Gemini와 Siri가 앱 기능을 직접 불러 쓰는 방식으로 이미 같은 일을 하고 있다.

---

## 후보 R. 그림 카드로 엮는 기능

- 점수: **4**
- 가장 가까운 것
  1. [LLM-Based Automatic Sentence Generation for AAC Devices (CSUN 2024, 인하대·SpeechWise)](https://www.csun.edu/cod/conference/sessions/2024/index.php/public/presentations/view/1759.html) (본문 확인)
     - 하는 일: 고른 그림 기호와 주변 대화 맥락을 GPT-4에 넣어 완성된 문장을 만들고 읽어 준다.
     - 카드와 다른 점: 문장을 만들 뿐 다른 앱 기능을 실행하지 않고, 시간·위치를 쓰지 않으며, 되묻기도 없다.
  2. [AACessTalk (CHI 2025, KAIST·NAVER)](https://arxiv.org/abs/2409.09641) (본문 확인, 초록)
     - 하는 일: 말이 적은 자폐 아동에게 AI가 카드를 추천하고 부모에게 대화 안내를 준다.
     - 카드와 다른 점: 대화를 돕는 데 머물고, 앱 실행이 없다.
  3. [TD Snap과 iPadOS 단축어로 문자 보내기 (Tobii Dynavox 도움말)](https://se.tobiidynavox.com/blogs/support-articles/how-can-i-use-ipados-shortcuts-and-td-snap-to-send-a-text-message) (검색 요약만, 본문 열기 실패)
     - 하는 일: 그림 카드 앱의 버튼 하나에 "정해진 번호로 문자 보내기"를 미리 묶어 둔다.
     - 카드와 다른 점: 카드가 문제로 든 "보호자가 버튼마다 동작을 묶어 두는" 방식 그 자체다. LLM 해석이 없다.
  4. 상황 인식 그림 카드 연구 ([IMECS 2018](https://www.iaeng.org/publication/IMECS2018/IMECS2018_pp128-133.pdf), [SCITEPRESS 2012](https://www.scitepress.org/Papers/2012/40824/40824.pdf)) (검색 요약만)
     - 하는 일: 위치·날짜·시간에 따라 보여 줄 어휘를 바꾼다.
     - 카드와 다른 점: 어휘 추천일 뿐 동작 실행이 아니다.
- 함께 본 것: 후보 K의 Android 글에서 Gemini의 UI 자동화는 구매 같은 민감한 일 전에 사용자에게 알린다 (본문 확인). 입력이 그림 카드이거나 그림으로 되묻는 경우는 없다.
- 라. 특허: 찾지 못함 (검색어: patent augmentative communication symbol selection triggers smartphone application action context location time).
- 남는 차이: 그림 카드 몇 장과 시간·위치를 LLM이 풀어 여러 앱 기능 묶음으로 바꾸고, 실행 전에 그림으로 되묻고, 돈이 나가는 일은 보호자 승인으로 넘기는 조합은 찾지 못했다.
- 범용 AI 채팅으로 되는지: 안 된다. 그림 카드 입력과 실제 앱 실행을 잇는 것이 핵심이라 채팅 창 밖의 일이다.

---

## 후보 M. 필요한 기능을 여러 방식으로 재 보는 벤치마크

- 점수: **3**
- 가장 가까운 것
  1. [Arize, "MCP vs. CLI Skills for agents: what our eval found"](https://arize.com/blog/mcp-vs-cli-skills-for-agents-what-our-eval-found-and-which-you-should-use/) (본문 확인)
     - 하는 일: 같은 GitHub 과제 25개를 MCP 서버, 스킬 두 종, 아무것도 없는 기본 모델로 각각 5번씩 돌려 정확도, 품질, 시간, 토큰 비용, 도구 규칙 지키기를 비교했다. 코드와 데이터를 공개했다.
     - 카드와 다른 점: 카드의 2·3단계(종류가 다른 방식을 같은 과제로 실제로 재기)를 한 번짜리 실험으로 했다. 내 코드에 맞춰 시험 틀을 만들어 주지 않고, 경향을 쌓거나 선택 이유를 남기지 않는다.
  2. [MCPBench (ModelScope)](https://cdn.jsdelivr.net/gh/modelscope/MCPBench@main/README.md), 보고서 [arXiv 2504.11094](https://arxiv.org/abs/2504.11094v2) (README 본문 확인)
     - 하는 일: 같은 LLM 조건에서 여러 MCP 서버를 정확도, 지연, 토큰으로 비교하는 공개 틀. 자기 서버와 자기 데이터를 넣을 수 있다.
     - 카드와 다른 점: MCP끼리만 비교하고 스킬, API, 모델에 바로 시키기와는 견주지 않는다.
  3. [Anthropic skill-creator 벤치마크 모드](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills) (검색 요약만)
     - 하는 일: 내 평가 문제로 스킬 있음과 없음을 블라인드로 비교하고 통과율, 시간, 토큰을 기록한다.
     - 카드와 다른 점: 스킬 하나만 다루고 다른 방식과 견주지 않는다.
  4. [ToolMem (arXiv 2510.06664)](https://arxiv.org/abs/2510.06664) (검색 요약만)
     - 하는 일: 에이전트가 지난 도구 사용 결과로 "이 도구는 이런 데 약함" 같은 능력 기억을 쌓아 다음 선택에 쓴다.
     - 카드와 다른 점: 카드 4단계(암묵지 쌓기)와 같은 생각이지만, 내 코드 기준 측정과 선택 근거 기록은 없다.
- 다. 빅테크: 3번(Anthropic)이 해당한다.
- 라. 특허: 찾지 못함 (검색어: patent selecting among candidate tools or plugins for language model by executing test tasks and comparing quality cost recorded rationale). 비용과 성능을 예측해 도구를 고르는 연구([arXiv 2406.12429](https://arxiv.org/html/2406.12429v3))만 나왔다 (검색 요약만).
- 남는 차이: 내 코드에서 필요한 기능을 찾아 종류가 다른 방식 전부를 같은 틀로 재고, 경향을 쌓고, 왜 골랐는지 기준과 수치로 남기는 것을 한 도구로 묶은 점이다. 단계마다 비슷한 것이 따로 있어 차이가 좁다.
- 범용 AI 채팅으로 되는지: 안 된다. 채팅은 카드가 문제로 든 "이름과 설명만 보고 고르기"에 머문다. 코딩 에이전트에 시키면 한 번짜리 비교는 만들 수 있지만 쌓기와 기록은 남지 않는다.

---

## 후보 T. 같은 말, 다른 화면

- 점수: **4**
- 가장 가까운 것
  1. [ClarifyGPT (arXiv 2310.10996)](https://arxiv.org/abs/2310.10996) (본문 확인, 초록)
     - 하는 일: 같은 요구사항으로 만든 코드가 서로 다르게 동작하면 모호하다고 보고, 확인 질문을 만들어 사용자에게 묻는다.
     - 카드와 다른 점: "서로 다르게 만든 결과로 모호함을 드러낸다"는 생각은 같지만, 다른 결과를 만드는 쪽이 LLM이고 팀원끼리 맞추는 용도가 아니다.
  2. [Figr 디자인 비교 기능](https://docs.figr.design/designing/canvas/comparing-designs) (본문 확인)
     - 하는 일: 여러 디자인 안을 나란히·겹쳐 비교하고, 결정 이유를 기록하고, 이긴 요소를 합친 절충안을 만든다.
     - 카드와 다른 점: 안이 같은 요구사항을 팀원이 각자 해석한 것인지는 다루지 않고, 요구사항 문장의 모호함을 찾지 않는다.
  3. [MockFlow 비교 모드](https://mockflow.com/docs/boards/comments/to-compare-suggesstions) (검색 요약만)
     - 하는 일: 두 디자인을 나란히, 겹쳐, 차이 표시로 비교한다.
     - 카드와 다른 점: 원본과 수정 제안을 견주는 용도다.
  4. 요구사항 모호성 찾기 연구 ([arXiv 2607.04436](https://arxiv.org/pdf/2607.04436), [ConRAP arXiv 2403.08053](https://arxiv.org/html/2403.08053v1)) (검색 요약만)
     - 하는 일: 모호한 낱말을 찾아 확인 질문을 만든다.
     - 카드와 다른 점: 카드의 AI 부분과 같고, 화면 비교는 없다.
- 함께 본 것: 팀원이 각자 스케치한 뒤 비교해 해석 차이를 드러내는 것은 교재에 나오는 알려진 방법이다 ([Open University 교재](https://www.open.edu/openlearn/science-maths-technology/an-introduction-interaction-design/content-section-4.2.2), 검색 요약만). 이를 도구로 만든 것은 찾지 못했다.
- 다. 빅테크: 검색 결과에 해당 기능이 나오지 않았다.
- 라. 특허: 찾지 못함 (검색어: patent comparing independently created design mockups from same specification to identify divergent interpretations of requirement).
- 남는 차이: 팀원이 같은 요구사항으로 각자 만든 화면을 겹쳐 선택과 이유를 나란히 보여 주고, 고른 요소로 공동 초안을 만들고, 모호한 표현 질문까지 붙이는 도구는 찾지 못했다.
- 범용 AI 채팅으로 되는지: 모호한 표현 찾기와 확인 질문은 한 문장 지시로 된다. 핵심인 각자 만든 화면 겹쳐 보기와 공동 초안은 안 된다.

---

## 후보 B. 만장일치를 의심하라

- 점수: **3**
- 가장 가까운 것
  1. [MultiAgent Collaboration Attack (arXiv 2406.14711)](https://arxiv.org/abs/2406.14711) (본문 확인, 초록)
     - 하는 일: 토론하는 모델들 사이에 틀린 답을 미는 적대 에이전트를 넣고, 정확도와 동의 정도가 어떻게 바뀌는지 잰다. 프롬프트 방어도 시험한다.
     - 카드와 다른 점: 카드의 "일부러 틀린 단서 주기" 실험과 같다. 도구로 확인하는 조건과 사용자가 만지는 화면은 없다.
  2. ["Who Convinced Whom? Tracing How LLMs Change Their Minds in Multi-Agent Systems" (arXiv 2610.35930)](https://arxiv.org/abs/2610.35930) (본문 확인, 초록)
     - 하는 일: 토론에서 어떤 메시지가 판단을 바꿨는지 메시지 빼기 실험으로 연구한다.
     - 카드와 다른 점: 화면 도구가 아니고, 틀린 단서 넣기와 도구 확인 조건이 없다.
  3. [Multi-Agent Debate Visualizer (Gitee)](https://gitee.com/daoos_admin/multi-agent-debate-visualizer) (검색 요약만)
     - 하는 일: 에이전트 사이 메시지 흐름과 의견 변화를 실시간 그래프로 보여 준다.
     - 카드와 다른 점: 성숙도를 알 수 없고, 틀린 단서 넣기와 조건별 비교가 없다.
  4. [Reasoning in Token Economies (EMNLP 2024, arXiv 2406.06461)](https://arxiv.org/abs/2406.06461) (검색 요약만)
     - 하는 일: 같은 비용에서 토론과 혼자 여러 번 풀기를 비교해, 토론의 이득이 작거나 없다고 보고한다.
     - 카드와 다른 점: 카드의 "혼자 풀기와 토론의 정확도·비용 비교"와 같고, 동의 과정은 보여 주지 않는다.
- 함께 본 것: 동조를 재는 지표(동조율, 독립률)를 낸 연구([arXiv 2501.13381](https://arxiv.org/pdf/2501.13381)), 동조를 이용한 공격([MAD-Spear arXiv 2507.13038](https://arxiv.org/pdf/2507.13038)) (모두 검색 요약만).
- 다. 빅테크: 검색 결과에 해당 기능이 나오지 않았다.
- 라. 특허: 찾지 못함 (검색어: patent multi-agent language model debate detecting conformity or herding among agents injecting adversarial agent measuring independence of consensus).
- 남는 차이: 연구에 따로 있는 실험(틀린 단서 넣기, 누가 누구를 바꿨나, 같은 비용 비교)을 사용자가 직접 돌려 보는 한 화면으로 묶고, 도구로 확인하는 토론 조건을 더한 점이다. 실험 하나하나는 이미 있어 차이가 좁다.
- 범용 AI 채팅으로 되는지: 안 된다. 여러 에이전트를 같은 조건으로 돌리고 기록을 그려야 한다.

---

## 후보 H. "너도 가면 갈게"를 진짜 버튼으로

- 점수: **3**
- 가장 가까운 것
  1. [US 8,019,065 B2, Communication device with capability for handling conditional acceptance of meeting requests (RIM, 2005년 출원)](https://patents.google.com/patent/US8019065B2/en) (본문 확인)
     - 하는 일: 초대받은 사람이 "다른 초대자가 수락하면 수락"처럼 조건부로 답하고, 조건을 불 논리로 묶을 수 있다. 조건이 맞을 때까지 일정은 임시로 두고, 맞으면 수락으로 바뀐다.
     - 카드와 다른 점: 조건이 맞을 때까지 의사를 숨기는 기능이 없고, 가격 조건도 없다.
  2. [US 2013/0263020 A1, System and Method for Confirming Attendance for In-Person Meetings or Events](https://insight.rpxcorp.com/pat/US20130263020A1) (검색 요약만)
     - 하는 일: 조건부 참석 확인을 받아 조건을 지켜보다가, 맞으면 확정 참석으로 바꾼다. 조건에 "참석자 수가 정한 숫자에 이름"이 들어간다.
     - 카드와 다른 점: "세 명 이상이면 갈래"는 같고, 비공개 처리는 확인하지 못했다.
  3. [Catalyst: Triggering Collective Action with Thresholds (Stanford, CSCW 2014)](https://hci.stanford.edu/publications/paper.php?id=271) (본문 확인, 소개 페이지)
     - 하는 일: 충분한 사람이 함께 약속해야만 약속이 효력을 갖는 문턱 방식. 역할별 문턱도 된다.
     - 카드와 다른 점: 특정 사람에 거는 조건과 비공개 여부는 소개에 없다.
  4. [Mutual 앱](https://apps.apple.com/us/app/mutual/id6744620671) (검색 요약만)
     - 하는 일: 서로 고를 때만 누가 골랐는지 드러나는 방식.
     - 카드와 다른 점: 연애·관심 확인용이고 모임 조건 맞추기는 아니다.
- 함께 본 것: 해커톤 작품 [gofor it (Devpost)](https://devpost.com/software/gofor-it) (검색 요약만, 본문 열기 실패)이 "카풀 운전자가 가면 감", "인원 제한 안이면 감" 같은 조건부 참석을 다룬다. [PledgeBank](https://en.wikipedia.org/wiki/Threshold_pledge_system)(2015년 종료)의 "N명이 함께하면 나도 한다"도 같은 계열이다 (검색 요약만).
- 다. 빅테크: 검색 결과에 해당 기능이 나오지 않았다.
- 남는 차이: 사람·인원·가격 조건을 한꺼번에 받고, 조건이 맞을 때까지 의사를 숨겨 두는 점이다. "다른 사람이 가면 간다"는 조건부 수락 자체는 특허와 작은 작품에 이미 있다.
- 범용 AI 채팅으로 되는지: 안 된다. 여러 사람의 비공개 조건을 모아 맞추는 것이 핵심이다.

---

## 후보 W. 단체 사진에서 내 얼굴 공개는 내가 정하기

- 점수: **2**
- 가장 가까운 것
  1. [Face/Off: Preventing Privacy Leakage From Photos in Social Networks (CCS 2015)](https://www.cs.columbia.edu/nsl/papers/2015/faceoff.ccs15.pdf) (본문 확인, 초록과 서론)
     - 하는 일: 사진 단위 대신 얼굴 단위로 접근을 정한다. 다른 사람이 사진을 볼 때 그 사람에게 허락되지 않은 얼굴만 흐리게 보여 준다. 페이스북용 시제품과 사용자 실험까지 했다.
     - 카드와 다른 점: SNS 사진이 대상이고, 카드는 공유 앨범이 대상이다. 얼굴 영역을 손으로 정하는 기능은 없다.
  2. [US 9,830,505 B2, Identifying and obscuring faces of specific individuals in an image (IBM, 2014년 출원)](https://patents.google.com/patent/US9830505B2/en) (본문 확인)
     - 하는 일: 사진 속 사람이 정한 조건과 보는 사람의 권한에 따라 그 얼굴만 모자이크해, 보는 사람마다 다른 사진을 보여 준다.
     - 카드와 다른 점: 거의 같다. 공유 앨범과 공개 스위치라는 화면 정도가 다르다.
  3. [PicSee (Koo 공동창업자의 사진 교환 앱, 2025)](https://techcrunch.com/2025/10/15/co-founder-of-indian-social-network-koo-releases-a-new-photo-sharing-app/) (검색 요약만)
     - 하는 일: 단체 사진을 서로 주고받기 전에 각자 24시간 안에 승인하거나 거둘 수 있다.
     - 카드와 다른 점: 사진 한 장 단위 승인이고, 얼굴 하나만 가리는 것은 아니다.
  4. [Google Photos 추억에서 얼굴 숨기기](https://9to5google.com/2024/05/01/google-photos-hide-face-from-memory/) (검색 요약만)
     - 하는 일: 내가 보기 싫은 얼굴을 내 추억 화면에서 덜 보이게 한다.
     - 카드와 다른 점: 내 화면에만 적용되고, 찍힌 사람이 남의 공유에서 자기 얼굴을 끄는 기능은 아니다.
- 함께 본 것: 위치에 따라 얼굴을 바꿔 끼우는 LAMP, 단체 사진 얼굴별 암호화 연구([Future Internet 2025](https://mdpi.com/1999-5903/17/3/124)) (검색 요약만).
- 남는 차이: 공유 앨범 안에서 공개 스위치로 다루고, 얼굴 영역을 손으로도 정할 수 있게 한 화면과 세부 규칙 정도다.
- 범용 AI 채팅으로 되는지: 안 된다. 사진 한 장에 여러 사람의 설정을 붙여 두는 앨범 구조가 핵심이다. 얼굴 가리기 자체는 AI 채팅의 이미지 편집으로 된다.

---

## 후보 D. 잠깐 멈춤 버튼

- 점수: **4**
- 가장 가까운 것
  1. [강남세움복지관 발달장애인 디지털범죄 예방 교육자료](https://www.gangnam.go.kr/office/gnsewoom/board/gnsewoom_data/66/view.do?mid=gnsewoom_data) (본문 확인)
     - 하는 일: 의심되는 상황에서 혼자 해결하지 말고 멈춘 뒤, 가족·활동지원사·선생님 같은 믿을 수 있는 사람에게 알리도록 그림과 쉬운 글로 가르친다.
     - 카드와 다른 점: 카드가 버튼으로 만들려는 행동과 같지만, 교육 자료일 뿐 앱이나 버튼은 없다.
  2. [FINRA 신뢰 연락인(Trusted Contact)](https://www.finra.org/investors/insights/older-investors-financial-exploitation) (본문 확인)
     - 하는 일: 증권사가 금융 착취가 의심되면 미리 정한 믿는 사람에게 연락하고 거래를 잠시 멈출 수 있다.
     - 카드와 다른 점: 금융회사가 연락하는 구조이고, 믿는 사람이 그 자리에서 "멈춰/괜찮아"로 답하지 않는다.
  3. [Ask Silver (Metro Bank 안내)](https://metrobankonline.co.uk/ways-to-bank/i-want-some-information-about/fraud-and-security/ask-silver/frequently-asked-questions/) (본문 확인)
     - 하는 일: 수상한 문자·메일·사이트 캡처를 올리면 AI가 사기 신호를 판단해 준다.
     - 카드와 다른 점: AI만 판단하고 믿는 사람이 답하지 않으며, 얼굴을 보고 하는 요구는 다루지 않는다.
  4. [Nemo (Project Nemo, 학습장애 성인용 금융 앱 시제품)](https://www.emarketer.com/content/inclusive-financial-app-adults-learning-disabilities) (검색 요약만, 본문 열기 실패)
     - 하는 일: 학습장애 성인이 돈을 스스로 관리하고, 정한 조력자가 보고 격려하되 허락 없이는 손대지 못한다.
     - 카드와 다른 점: 계좌 관리 앱이고, 명의를 요구받는 그 순간에 묻고 답을 받는 기능은 아니다.
- 함께 본 것: 금융당국이 권하는 안심차단·명의도용 방지 서비스([금융위원회](https://fsc.go.kr/po010101/85418?curPage=70), 검색 요약만)는 내 명의로 새 계좌·회선을 못 열게 막는 방식이라 접근이 다르다.
- 라. 특허: 찾지 못함 (검색어: patent vulnerable user button sends situation summary to trusted contact who replies approve or stop displayed on user device before financial or identity decision). 취약 사용자 알림 경로를 다룬 [US 12,469,029 B1](https://patentsgazette.uspto.gov/week45/OG/html/1540-2/US12469029-20251111.html)이 나왔으나 청구항 일부만 보여 같은지 확인하지 못했다 (검색 요약만).
- 남는 차이: 아는 사람이 얼굴을 보며 명의를 요구하는 그 순간에 당사자가 누르면, AI가 상황 요약과 위험 신호를 믿는 사람에게 보내고, 그 답을 당사자 화면에 크게 띄우는 조합은 찾지 못했다.
- 범용 AI 채팅으로 되는지: 안 된다. 두 사람의 폰을 그 자리에서 잇는 것이 핵심이다. 상황 설명을 듣고 위험 신호를 짚는 부분만 AI 채팅으로 된다.

---

## 후보 P. 함께 만든 것의 권리 계산

- 점수: **3**
- 가장 가까운 것
  1. [US 10,192,201 B1, Electronic idea notebook (2016년 출원)](https://patents.google.com/patent/US10192201B1/en) (본문 확인)
     - 하는 일: 발명 노트와 메모, 가져온 메일·문자, 녹음한 회의를 모아 두고, 특허 청구항 글과 노트 글을 맞대어 공동 발명자로 넣어야 할 사람을 짚어 준다.
     - 카드와 다른 점: 발명자 후보를 짚는 데까지만 하고 지분은 계산하지 않는다. 코드 커밋은 쓰지 않는다.
  2. [US 12,008,997 B2, Determination of conference participant contribution (Mitel, 2022년 출원)](https://patents.google.com/patent/US12008997B2/en) (본문 확인)
     - 하는 일: 회의 녹취를 분석해 어떤 생각을 누가 처음 냈는지 정하고, 참가자별 기여를 양과 질로 매긴다. 다른 사람이 공을 가져가면 불일치로 짚는다.
     - 카드와 다른 점: 발명자나 지분 같은 권리와 잇지 않는다.
  3. [Slicing Pie 동적 지분 나누기](https://echai.ventures/startingup/r/slicing-pie-dynamic-equity-split-model-calculator--i-r06)와 이를 구현한 [SliceFair](https://fazier.com/launches/slicefair) (검색 요약만)
     - 하는 일: 실제 기여(시간, 돈, 아이디어 등)를 시장 가치로 환산해 지분을 나눈다.
     - 카드와 다른 점: 기여를 사람이 손으로 적어 넣는다. 작업 기록을 읽어 자동으로 따지지 않는다.
  4. [Contrib-Checker](https://vuillaut.github.io/blog/2025/contrib-checker) (검색 요약만)
     - 하는 일: git 커밋 작성자와 인용 파일의 기여자 목록을 대조한다.
     - 카드와 다른 점: 이름이 빠졌는지만 보고, 누가 어떤 생각을 냈는지나 권리는 다루지 않는다.
- 함께 본 것: 작업 기록만으로는 누가 생각을 냈는지 확실히 가릴 수 없다는 연구([arXiv 2607.26387](https://arxiv.org/pdf/2607.26387), 검색 요약만). 지분 계산기 여러 개(Capbase, Taskade 등)는 모두 직접 점수를 매기는 방식이었다 (검색 요약만).
- 다. 빅테크: 검색 결과에 해당 기능이 나오지 않았다.
- 남는 차이: 회의·대화·문서 이력·커밋을 함께 읽어 생각을 낸 사람과 만든 사람을 나누고, 그 근거로 발명자 여부와 지분까지 잇는 점이다. 앞 단계(기록에서 생각을 낸 사람 찾기, 발명자 후보 짚기)는 특허에 이미 있어 차이가 좁다.
- 범용 AI 채팅으로 되는지: 일부 된다. 기록을 모아 붙여 넣고 "누가 무엇을 했는지 정리하고 발명자와 지분을 판단해 줘"라고 하면 대략적인 결과가 나온다. 여러 기록을 시간순으로 잇고 근거를 끝까지 대는 부분은 약하다.

---

## 요약

| 코드 | 제목 | 독창성 점수 | 가장 가까운 것 | 한 줄 이유 |
|---|---|---|---|---|
| K | 앱 대신 기능을 내놓는 폰 | 2 | [Mobile-MCP 논문](https://songlh.github.io/paper/mobile_mcp.pdf), [Android AppFunctions](https://android-developers.googleblog.com/2026/02/the-intelligent-os-making-ai-agents.html) | 앱 기능을 MCP식으로 내놓고 LLM이 불러 쓰는 구조가 논문과 구글 베타에 이미 있다. 기능별 허락과 조합 저장만 남는다. |
| R | 그림 카드로 엮는 기능 | 4 | [CSUN 2024 LLM 문장 생성 AAC](https://www.csun.edu/cod/conference/sessions/2024/index.php/public/presentations/view/1759.html), [TD Snap 단축어 문자](https://se.tobiidynavox.com/blogs/support-articles/how-can-i-use-ipados-shortcuts-and-td-snap-to-send-a-text-message) | 카드를 문장으로 바꾸기, 버튼에 동작 묶기는 있지만, 카드 순서를 여러 앱 실행으로 풀고 그림으로 되묻는 조합은 없다. |
| M | 필요한 기능을 여러 방식으로 재 보는 벤치마크 | 3 | [Arize MCP vs 스킬 평가](https://arize.com/blog/mcp-vs-cli-skills-for-agents-what-our-eval-found-and-which-you-should-use/), [MCPBench](https://cdn.jsdelivr.net/gh/modelscope/MCPBench@main/README.md) | 종류가 다른 방식을 같은 과제로 재는 실험과 틀이 있다. 내 코드 기준, 암묵지 쌓기, 선택 기록을 묶은 점만 남는다. |
| T | 같은 말, 다른 화면 | 4 | [ClarifyGPT](https://arxiv.org/abs/2310.10996), [Figr 디자인 비교](https://docs.figr.design/designing/canvas/comparing-designs) | 모호성 질문, 디자인 겹쳐 보기는 따로 있지만, 팀원이 각자 만든 화면으로 해석 차이를 드러내는 도구는 없다. |
| B | 만장일치를 의심하라 | 3 | [MultiAgent Collaboration Attack](https://arxiv.org/abs/2406.14711), [Who Convinced Whom?](https://arxiv.org/abs/2610.35930) | 틀린 단서 넣기, 누가 누구를 바꿨나, 같은 비용 비교가 모두 연구에 있다. 사용자가 돌려 보는 한 화면으로 묶은 점만 남는다. |
| H | "너도 가면 갈게"를 진짜 버튼으로 | 3 | [US 8,019,065 조건부 수락 특허](https://patents.google.com/patent/US8019065B2/en), [Catalyst (CSCW 2014)](https://hci.stanford.edu/publications/paper.php?id=271) | 다른 사람 수락·인원에 거는 조건부 참석은 특허와 연구에 있다. 조건이 맞을 때까지 숨기기와 가격 조건이 남는다. |
| W | 단체 사진에서 내 얼굴 공개는 내가 정하기 | 2 | [Face/Off (CCS 2015)](https://www.cs.columbia.edu/nsl/papers/2015/faceoff.ccs15.pdf), [US 9,830,505 (IBM)](https://patents.google.com/patent/US9830505B2/en) | 사진 속 사람마다 자기 얼굴 공개를 정하고 허락 없는 사람에게 흐리게 보이는 것이 시제품과 특허에 있다. 공유 앨범이라는 화면만 다르다. |
| D | 잠깐 멈춤 버튼 | 4 | [강남세움복지관 예방 교육자료](https://www.gangnam.go.kr/office/gnsewoom/board/gnsewoom_data/66/view.do?mid=gnsewoom_data), [FINRA 신뢰 연락인](https://www.finra.org/investors/insights/older-investors-financial-exploitation) | "멈추고 믿는 사람에게 알리기"는 교육으로, 신뢰 연락인은 금융 제도로 있지만, 그 순간 버튼으로 묻고 답을 받는 도구는 없다. |
| P | 함께 만든 것의 권리 계산 | 3 | [US 10,192,201 전자 아이디어 노트](https://patents.google.com/patent/US10192201B1/en), [US 12,008,997 (Mitel)](https://patents.google.com/patent/US12008997B2/en) | 기록에서 생각을 낸 사람과 발명자 후보를 짚는 특허가 있다. 커밋까지 묶어 지분까지 잇는 점이 남고, 범용 AI 채팅으로도 대략 된다. |
