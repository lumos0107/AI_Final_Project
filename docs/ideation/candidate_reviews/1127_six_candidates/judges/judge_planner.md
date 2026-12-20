# 심사위원: 모바일 플랫폼 제품 기획자 (11/27, #24 후보 블라인드 채점)

카드는 [../input/cards_planner.md](../input/cards_planner.md)에 있습니다. 카드 번호는 이 심사위원이 받은 순서입니다. 1 피드 없는 폰(마), 2 잠깐 멈춤(기준점), 3 그림 카드(바), 4 원격 도움(lgosoup 후보, 기준점), 5 기능 레시피(나).

**[답 원문]**

## 1. 점수표

| 카드 | 독창성 | 이유 한 줄 |
|---|---|---|
| 1. 피드 없는 폰 | 3 | 대화창에서 DM과 영상을 꺼내 쓰는 기능은 이미 여러 제품이 하고 있습니다. Gemini·Siri의 앱 연동, 알림창에서 바로 답장하기, Beeper MCP, DT Digest(MCP 연동, "No scroll")가 그렇습니다. 남는 차이는 "추천·인기·다음 페이지를 도구가 아예 돌려주지 않는다"는 보장 하나뿐입니다. 시스템 프롬프트로 금지하는 것보다 실제로 강하다는 것을 보여 줘야 차이로 인정받습니다. |
| 2. 잠깐 멈춤 버튼 | 2 | PonchoGuard의 Ask my family·Cosign과 구조가 같습니다. 가족에게 묻고, "멈춰/괜찮아" 답을 당사자 화면에 띄웁니다. Double Check도 위험할 때 믿는 가족에게 알립니다. 차이는 대상(경계선 지능인)과 장면(얼굴을 맞댄 명의 요구)뿐입니다. LLM이 맡는 상황 요약과 위험 신호는 범용 채팅에 "이거 위험해?"라고 물어도 거의 같게 나옵니다. |
| 3. 그림 카드로 엮는 기능 | 4 | 가까운 것은 셋입니다. TD Snap은 버튼마다 단축어가 고정돼 있고, AbilityMic는 AAC에 애플 인텔리전스와 홈킷을 붙였지만 말로 조작합니다. 스피치와이즈 특허는 카드 순서로 말 후보를 만드는 데서 끝납니다. "카드 몇 장, 추측, 그림으로 되묻기, 여러 앱 기능 실행, 돈은 보호자 승인"으로 이어지는 것은 이번 검색에서도 없었습니다. 5점이 아닌 이유는 둘입니다. 특허 KR102873586B1이 구성 요소를 거의 다 갖고 있고, 추측 자체는 범용 LLM(카드의 (가) 기준선)으로도 상당 부분 나옵니다. |
| 4. 기능 하나만 빌려주는 원격 도움 | 3 | 조각은 모두 따로 있습니다. SPC Care(기능 단위, 권한 계속 유지), KT 맘편안폰(30분 제한, 화면 전체), 패밀리 링크(아이용, 보호자가 승인 없이 원격 관리), 기업용 시간 제한 권한 승인입니다. 차이는 폰 주인이 요청마다 허락하고 시간이 지나면 끝나는 동의 방식 하나입니다. 새 기술보다는 기존 권한 모델을 가족 사이로 옮긴 것이고, AI가 없습니다. |
| 5. 앱이 달라도 그대로 도는 기능 레시피 | 2 | 기능 뜻으로 저장해 받는 폰의 앱에 다시 묶는 일은 이미 있습니다. 안드로이드 암시적 인텐트, App Intents 분야 규격, Home Assistant 블루프린트가 바로 그 일을 합니다. 에이전트 스킬 표준도 받는 쪽 LLM이 도구를 골라 실행합니다. 남는 차이는 실행 전 칸별 점검표뿐이고, 국내에서는 "카톡 대신 라인" 같은 장면 자체가 드뭅니다. |

## 2. 필요·흥미 표

| 카드 | 필요 | 흥미 | 한 줄 |
|---|---|---|---|
| 1 | 상 | 상 | 과의존 수치가 분명하고, Meta가 DM 안에 AI를 넣는 흐름과 정반대라 발표에서 대비가 선명합니다. 대화창이 새 중독 장치가 될 수 있다는 반론에는 답해야 합니다. |
| 2 | 상 | 중 | 명의 피해는 실제로 큽니다. 하지만 위험을 알아채기 어려운 사람이 스스로 버튼을 눌러야 한다는 전제가 약하고, PonchoGuard를 본 사람에게는 화면이 새롭지 않습니다. |
| 3 | 상 | 상 | 음성 비서를 쓰지 못하는 사람이 분명히 있고, 카드 세 장이 실제 문자 발송으로 이어지는 시연은 "오" 소리가 나옵니다. 반대로 잘못 추측하면 피해가 크고, AAC 기기를 쓰다 버리는 비율도 높습니다. |
| 4 | 상 | 중 | 화면 전체 원격 도움이 사기와 모양이 같다는 문제 제기는 설득력이 있습니다. 시연이 설정값 하나 바뀌는 모습이라 눈길은 덜 끌고, AI 과목인데 AI가 없습니다. |
| 5 | 하 | 중 | 국내는 카톡이 94%라 앱이 달라 레시피가 깨지는 일이 드물고, 단축어 이용 통계도 없습니다. "LLM이 없는 도구를 있다고 하고 진행한다"를 숫자로 보여 주는 부분은 기술 쪽 청중에게 흥미롭습니다. 기본 조건은 흥미 덕분에 겨우 통과합니다. |

## 3. 독창성 순위와 총평

가. 순위는 카드 3(4점), 카드 1(3점), 카드 4(3점), 카드 5(2점), 카드 2(2점)입니다.
1) 카드 1이 카드 4보다 위인 이유: 한 문장으로 말하기가 더 날카롭고, 큰 회사 방향(OpenAI 기기, Meta)과 대비되는 위치가 분명합니다.
2) 카드 5가 카드 2보다 위인 이유: 카드 5의 가장 가까운 것은 운영체제 기본 장치이고, 카드 2는 같은 사용자 흐름을 가진 출시 앱(PonchoGuard)이 있습니다.

나. 총평: 다섯 개 가운데 운영체제나 앱 회사가 아직 손대지 않은 빈자리는 카드 3 하나입니다. 카드 1은 방향이 좋지만 차이가 "도구 규칙" 하나에 걸려 있어 시험으로 증명해야 합니다.

## 4. 점수를 올리려면

가. 카드 1: 같은 LLM으로 두 경우를 비교합니다. (가)는 Beeper·유튜브 MCP에 시스템 프롬프트로 "추천 금지"를 건 경우, (나)는 도구 규칙으로 막은 경우입니다. "더 보여 줘", 역할극, 탈옥 문장 50개를 넣어 추천이 새어 나온 횟수를 셉니다. (가)에서는 새고 (나)에서는 0이면 4점입니다. 대화창 자체에 머문 시간도 함께 재면 반론을 막을 수 있습니다.

나. 카드 2: 지금처럼 사람이 버튼을 눌러야 하는 구조로는 2점을 넘기 어렵습니다. 신분증·통장을 찍거나 메신저로 보내려는 순간을 폰이 알아채 멈추게 하면(카메라나 공유 단계) PonchoGuard와 갈라져 3점이 됩니다.

다. 카드 3: 시나리오 30개를 기준으로 세 가지를 한 장에 보여 주면 5점에 가까워집니다.
1) TD Snap 방식이라면 보호자가 미리 만들어야 할 버튼 수와, 이 방식의 0개
2) 범용 LLM 기준선과의 정답률 차이
3) 그림 되묻기에서 막은 잘못된 실행 수

그리고 KR102873586B1 청구항을 직접 읽고 차이를 한 줄로 적어 둬야 합니다.

라. 카드 4: 자녀가 "엄마 폰 글씨 좀 키워 줘"라고 말하면 LLM이 가장 좁은 권한(기능 하나, 시간)을 골라 요청서를 만들고, 화면 전체를 달라는 요청은 거절하게 합니다. 이렇게 "최소 권한 자동 고르기"를 넣으면 AI가 맡는 몫이 생기고 차이가 하나 늘어 4점입니다.

마. 카드 5: 국내에서 앱이 실제로 갈리는 장면(아이폰과 갤럭시 사이, 지도·결제·교통 앱)으로 좁힙니다. 그다음 받는 쪽 LLM에 그대로 붙여 넣으면 없는 기능을 있다고 하는 비율이 높고, 이 방식에서는 0에 가깝다는 것을 보여 주면 3점입니다.

## 5. 쓴 도구

가. Read 1번: cards_planner.md만 읽었습니다.

나. WebSearch 5번(모두 일반 검색)
1) "Android remote help family member change settings permission parent phone 2026 Google Samsung"
   - 결과: 구글·삼성 공식 기능은 아이용 패밀리 링크와 보호자 관리뿐이었습니다. 부모 폰을 원격으로 돕는 것은 AirDroid·LinkPhone 같은 화면 전체형 외부 앱이었습니다.
   - 점수 영향: 카드 4의 "찾지 못함"을 뒷받침합니다. 조각들이 따로 있어 3점을 유지했습니다.
2) "AAC app AI agent executes actions send message smart home from symbols LLM 2026 TD Snap Grid Proloquo"
   - 결과: 기호 선택을 AI가 앱 실행으로 잇는 AAC 앱은 없었습니다. 가장 가까운 것은 AbilityMic(AAC, 애플 인텔리전스, 홈킷, 말로 조작)이고, 기호만으로 실행되는지는 확인하지 못했습니다. PRC-Saltillo의 2026 AI 기능도 실행 이야기는 없고, SymboTalk은 카드판 만들기용입니다.
   - 점수 영향: 4점을 뒷받침합니다. 카드가 놓친 AbilityMic를 근거에 넣었습니다.
3) "app for people with intellectual disability check with trusted person before giving ID or money scam alert"
   - 결과: 지적장애인 전용 앱은 없었습니다. PonchoGuard가 다시 잡혔고, Double Check(고위험이면 믿는 가족에게 알림), ID Firewall, 영국 Take Five의 쉬운 글 안내("믿는 사람에게 물어보라")가 나왔습니다.
   - 점수 영향: 카드 2를 2점으로 둔 근거입니다.
4) "AI assistant access Instagram YouTube without feed no algorithm MCP digital wellbeing subscriptions only"
   - 결과: 피드 없이 쓰게 해 주는 MCP는 없었고, 있는 인스타 MCP는 분석·마케팅용이었습니다.
   - 점수 영향: 카드 1의 "찾지 못함"을 뒷받침합니다. 다만 3점 근거로 든 Gemini·Siri 앱 연동과 알림창 바로 답장은 제가 아는 내용이고, 이번 검색으로 확인하지는 않았습니다.
5) "Apple Shortcuts shared shortcut missing app replace action alternative app iOS 27 shortcuts sharing"
   - 결과: 공유받은 단축어에서 없는 앱을 다른 앱으로 바꿔 준다는 근거는 없었습니다. iOS 27에서 공유 단축어에도 자동화가 들어갔다는 정도만 나왔습니다.
   - 점수 영향: 없습니다. 카드 5의 2점 근거는 암시적 인텐트와 블루프린트입니다(이 둘은 제 지식 기준).

다. 출처
- https://www.androidauthority.com/i-need-reverse-android-parental-controls-mom-dad-3662353/
- https://blog.google/feed/2025-new-parental-controls-android/
- https://www.airdroid.com/remote-control/samsung-easy-mode/
- https://www.producthunt.com/p/abilitymic
- https://prc-saltillo.com/blog/2026-ai-apps
- https://globalsymbols.com/news/2025-08-28-catching-up-with-news-about-ai-in-aac-apps?locale=en
- https://apps.apple.com/app/id6761861061 (Double Check)
- https://apps.apple.com/app/id6759875019 (Family Identity Firewall)
- https://www.takefive-stopfraud.org.uk/app/uploads/2026/06/How-to-protect-yourself-from-scams.pdf
- https://www.gumloop.com/mcp/instagram
- https://mcpservers.org/servers/mysocial-io-mcp
- https://support.apple.com/en-us/149045

PonchoGuard는 검색 결과 요약에서 다시 확인했지만, 결과 주소 가운데 어느 것이 PonchoGuard인지는 특정하지 못해 출처 목록에서 뺐습니다.
