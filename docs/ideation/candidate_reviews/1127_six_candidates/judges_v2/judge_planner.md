# 새 기준 심사위원: 모바일 플랫폼 제품 기획자 (11/27, 카드 6장 블라인드)

기준은 공지 문장(세상에 없던 서비스, 익숙한 것들의 본 적 없는 조합, 흔한 문제를 본 적 없는 방식을 모두 독창성으로 봄, 같은 조합이 있을 때만 낮춤)입니다. 카드는 [../input/cards2_planner.md](../input/cards2_planner.md). 받은 순서: 1 기능 레시피(나), 2 그림 카드(바), 3 벤치마크(lgosoup), 4 잠깐 멈춤(기준점), 5 피드 없는 폰(마), 6 원격 도움(lgosoup).

**[답 원문]**

## 1. 점수표

| 카드 | 독창성 | 이유 한 줄 (같은 조합이 있는지, 남는 차이) |
|---|---|---|
| 1. 앱이 달라도 그대로 도는 기능 레시피 | 3 | 작업을 뜻으로 저장해 두고 새 환경에서 다시 엮는 방식은 Aura, Task Computing, EUPont 같은 IoT 연구에 이미 있습니다. 폰에서도 iOS 27 단축어가 말로 설명하면 받는 사람의 앱으로 새로 만들어 주므로 결과가 비슷합니다. 남는 차이는 칸마다 앱을 다시 연결하고, 없는 기능은 실행 전에 점검표로 알려 주는 것 하나입니다. |
| 2. 그림 카드로 엮는 기능 | 4 | TD Snap은 버튼마다 정해 둔 명령만 돌립니다. 스피치와이즈 특허는 카드 순서를 LLM이 추측하지만 말을 만드는 데서 끝나고, AbilityMic은 홈킷 자동화까지만 합니다. 카드 조합을 추측해 여러 앱 기능을 실행하고, 그림 되묻기와 위험 등급으로 막는 것은 찾지 못했습니다. 다만 KR102873586B1이 구성 요소를 많이 겹쳐서 5점은 주지 않았습니다. |
| 3. 필요한 기능을 여러 방식으로 재 보는 벤치마크 | 3 | 같은 과제로 MCP, Skill, CLI를 비교한 실험은 Arize, GitLab 실험, DEV 글 등 한 번짜리로 여럿 있습니다. 코딩 에이전트에게 한두 문장으로 시켜도 비슷한 비교표가 나옵니다. 남는 차이는 잰 결과를 기능별 경향으로 쌓아 다음 비교를 바꾸는 순환 하나입니다. ToolRoute는 직접 돌리지 않고 숫자 점수만 쌓습니다. |
| 4. 잠깐 멈춤 버튼 | 2 | PonchoGuard의 "Ask my family"와 "Cosign"이 같은 방식입니다. 당사자가 가족에게 묻고, 가족의 "멈춰/괜찮아"가 당사자 화면에 뜹니다. Cosign은 돈이 움직이는 것까지 막아서 오히려 한 단계 더 나갑니다. 남는 차이는 경계선 지능인이라는 대상과 아는 사람이 대면으로 명의를 요구하는 장면뿐입니다. |
| 5. 피드 없는 폰 | 3 | 대화창에서 DM 쓰기(Beeper MCP), 구독한 것만 스크롤 없이 받아 보기(DT Digest, Noscroll), 추천 숨기기(Unhook)가 각각 있습니다. 이 가운데 둘을 Claude에 붙이면 경험이 꽤 비슷해집니다. 남는 차이는 피드 금지를 프롬프트가 아니라 도구가 돌려주는 값 자체에 넣어 "더 보여 줘"가 구조적으로 안 되게 한 것 하나입니다. 이 차이는 분명하고 시연하기 좋습니다. |
| 6. 기능 하나만 빌려주는 원격 도움 | 4 | SPC Care는 기능 단위지만 권한이 계속 남습니다. KT 맘편안폰은 30분 제한이지만 화면 전체를 넘기고, FaceTime과 AirDroid도 화면 전체입니다. 기능 하나, 시간 제한, 요청마다 폰 주인의 허락, 되돌리기를 묶은 가족용 제품은 검색에서도 나오지 않았습니다. 기업용 MCP 게이트웨이의 "필요할 때만 좁게, 잠깐 주는 권한"을 가족 폰으로 옮긴 것이라 5점은 아닙니다. |

## 2. 필요·흥미 표

| 카드 | 필요 | 흥미 | 한 줄 |
|---|---|---|---|
| 1 | 하 | 중 | 국내 메신저는 카카오톡이 약 94%이고 단축어를 공유받아 쓰는 사람 수도 확인되지 않습니다. 받는 사람이 말로 새로 만드는 편이 더 쉬울 수 있습니다. 지도 앱처럼 실제로 쓰는 앱이 갈리는 곳에서만 필요가 섭니다. |
| 2 | 상 | 상 | 의사소통이 거의 안 되는 발달장애인이 약 4만 6천 명이고 음성 비서는 이들의 말을 잘 알아듣지 못합니다. 카드 세 장으로 버스 조회와 엄마에게 보내는 문자가 함께 되는 장면은 바로 "오"가 나옵니다. 다만 추측이 틀리면 피해가 큽니다. |
| 3 | 중 | 하 | MCP와 Skill 사이 선택 고민은 실제로 있지만 대부분 하나를 골라 쓰고 맙니다. 결과물이 비교표라서 발표장에서 "오"가 나오기 어렵습니다. |
| 4 | 상 | 중 | 명의를 넘기는 피해가 실제로 보도됐고 지원은 교육과 미리 걸어 두는 차단뿐입니다. 하지만 화면이 단순하고 비슷한 앱이 있어 놀라움은 덜합니다. |
| 5 | 중 | 상 | 청소년 과의존이 43%라 공감은 큽니다. 그러나 사람들은 피드를 원하기도 하고 기존 차단 도구도 효과가 있습니다. "더 보여 줘"가 막히는 장면은 학생 청중에게 바로 통합니다. |
| 6 | 상 | 중 | 고령층의 정보화 적응 어려움, 혼자 사는 부모 증가, 원격제어 사기 경보까지 근거가 탄탄합니다. 그러나 바꾸는 것이 글자 크기 같은 설정이라 시연은 밋밋할 수 있습니다. |

## 3. 독창성 순위와 총평

가. 순위는 2 > 6 > 5 > 1 > 3 > 4입니다. 2와 6은 둘 다 4점이고, 같은 분야의 가장 가까운 제품과 더 멀리 떨어진 2를 앞에 두었습니다. 5, 1, 3은 3점끼리 남는 차이가 분명한 순서로 놓았습니다.

나. 카드별 총평

1) 카드 2: 한 문장("그림 카드 몇 장으로 폰 앱 여러 개를 부린다")이 날카롭고, 같은 분야의 가장 가까운 제품(TD Snap, 스피치와이즈)과 차이가 둘 이상입니다.

2) 카드 6: "화면이 아니라 기능 하나를 30분만 빌려준다"가 원격제어 사기와 정반대 모양이라 기획 문장으로 강합니다. 운영체제의 "이번만 허용" 권한과 비슷한 결이지만 가족 원격 도움으로 낸 회사는 없습니다.

3) 카드 5: 결과(피드 없이 받아 보기)는 여러 곳에 있고 방식(도구 규칙으로 막기)만 새롭습니다. Meta가 AI를 DM 안에 넣는 방향과 정반대라 이야기 거리는 좋습니다.

4) 카드 1: 플랫폼 쪽에서는 App Intents와 AppFunctions가 이미 이 방향으로 가고 있어, 애플이나 구글이 단축어 공유에 앱 바꿔 끼우기를 붙이면 바로 겹칩니다.

5) 카드 3: 한 번짜리 비교는 흔하고 쌓는 순환만 남습니다. 정의 문장이 네 단계로 퍼져 있어서 날카로움이 약합니다.

6) 카드 4: 같은 방식의 출시 앱(PonchoGuard)이 있습니다.

다. 독창성 점수와 별개로 짚을 점이 있습니다. 카드 6은 지금 설명에 AI가 들어가는 자리가 없습니다. 과목 이름이 "인공지능 프로그래밍"이라는 점은 따로 확인이 필요합니다.

## 4. 점수를 올리려면

가. 카드 1: iOS 27 단축어의 "말로 만들기"와 맞붙는 시험을 핵심으로 두세요. 같은 레시피를 받는 쪽 LLM에 붙여 넣으면 없는 기능을 있다고 하고 진행하지만, 이 방식은 실행 전에 막는다는 것을 숫자로 보여 주면 됩니다. 예시는 카톡과 라인보다 네이버지도와 카카오맵처럼 실제로 앱이 갈리는 곳으로 바꾸는 편이 낫습니다.

나. 카드 2: KR102873586B1, 스피치와이즈 특허, AbilityMic과의 차이를 한 장짜리 비교표로 못 박으세요. 특수교사나 보호자 한두 명에게 시나리오가 그럴듯한지 확인받으면 정의 문장이 더 단단해집니다.

다. 카드 3: 범위를 한 기능군(예: 주소 처리나 계산)으로 좁히세요. 그다음 처음 비교와, 쌓인 경향을 쓴 두 번째 비교가 무엇을 다르게 골랐는지를 보여 주세요. 코딩 에이전트에게 한 번 시킨 결과를 기준선으로 두면 남는 차이가 드러납니다.

라. 카드 4: PonchoGuard와 겹치는 "가족에게 묻기"를 핵심에서 빼고, 대면 명의 요구 장면에만 있는 것을 중심에 두세요. 예를 들면 상대 앞에서 자연스럽게 시간을 버는 화면(핑계 대본)이나, 신분증·통장·개통 요구를 상황 말에서 골라내는 위험 신호 분류입니다.

마. 카드 5: 같은 "더 보여 줘" 요청에 대해 프롬프트로 막은 쪽은 뚫리고 도구 규칙으로 막은 쪽은 안 뚫린다는 것을 자동 시험으로 증명하세요. 규칙을 "피드 없는 도구 규약" 하나로 정리해 공개하면 DT Digest나 Beeper와의 차이가 한 문장으로 섭니다.

바. 카드 6: 사기범이 같은 요청을 보냈을 때 화면 전체 원격과 비교해 무엇까지만 할 수 있는지를 나란히 시연하면 차이가 분명해집니다. 자녀가 "엄마 폰 글씨 좀 키워 줘"라고 말하면 기능 하나와 시간 범위로 바꿔 주고 쉬운 말 기록을 만드는 부분에 LLM을 넣으면, 과목 성격과도 맞습니다.

## 5. 쓴 도구

가. Read 1번: 카드 파일 `cards2_planner.md`만 읽었습니다. 다른 파일은 열지 않았습니다.

나. WebSearch 5번 (검색 결과 요약만 봤고 페이지 본문은 열지 않았습니다)

1) "remote help elderly parent phone change one setting approval time limit undo app"
   - 결과: 기능 하나, 시간 제한, 되돌리기를 갖춘 앱은 없었습니다. "부모용 거꾸로 된 자녀 보호 기능이 필요하다"는 바람을 담은 글, AirDroid 화면 원격, 스크린 타임 승인 관련 글만 나왔습니다.
   - 점수 영향: 카드 6의 4점 근거입니다.

2) "AAC symbols LLM agent execute phone actions send message bus app 2026"
   - 결과: AbilityMic(AAC에 Apple Intelligence와 홈킷 자동화), PRC-Saltillo의 2026 AI 기능(문장 편집, 번역, 그림 생성), SPICA(IUI '26, AAC용 대화 에이전트, 앱 실행 여부는 확인 못 함), Ner Chat, SymChat이 나왔습니다. 카드 조합으로 여러 앱 기능을 실행하는 것은 없었습니다.
   - 점수 영향: AAC에서 동작을 실행하는 흐름이 생기고 있어서 5점 대신 4점을 줬습니다.

3) "benchmark compare MCP server vs Agent Skill vs API same task harness eval tool 2026"
   - 결과: Arize 실험, GitLab에서 MCP와 CLI+Skill을 48회 비교한 실험, DEV의 여섯 방식 비교 글, SkillSeek 논문이 나왔습니다. 모두 사람이 설계한 한 번짜리 비교였습니다.
   - 점수 영향: 한 번짜리 비교는 흔하다는 것을 확인했고 3점을 유지했습니다.

4) "AI assistant social media without feed MCP digital wellbeing no infinite scroll DMs only"
   - 결과: Bond(2026.4 출시한 피드 없는 SNS), Noscroll(AI가 대신 훑어보고 문자로 요약), Threads DM 안의 Meta AI가 나왔습니다. 도구 규칙으로 피드를 막는 방식은 없었습니다.
   - 점수 영향: 피드 없이 받아 보는 결과는 여러 곳에 있어 3점을 줬습니다.

5) "shortcut automation sharing portable recipe remap to installed apps LLM capability abstraction"
   - 결과: 같은 제품은 없었습니다. 제조와 로봇 분야에서 기능 뜻과 실제 구현을 나누는 논문만 나왔습니다.
   - 점수 영향: 개념이 다른 분야에 이미 있다는 카드의 조사와 맞아서 3점을 유지했습니다.

다. 카드 4는 따로 검색하지 않았습니다. 카드에 적힌 PonchoGuard 설명(앱 스토어 기준)을 그대로 믿고 판단했습니다.

라. 출처
- https://www.androidauthority.com/i-need-reverse-android-parental-controls-mom-dad-3662353/
- https://www.airdroid.com/remote-control/iphone-senior-mode/
- https://discussions-kr-prz.apple.com/thread/256105626
- https://www.producthunt.com/p/abilitymic
- https://prc-saltillo.com/blog/2026-ai-apps
- https://cse.buffalo.edu/tech-reports/2026-27.pdf
- https://www.vanderbilt.edu/the-wondry/2024/09/05/ner-chat-pioneers-accessibility-revolution-with-two-way-aac-messaging-integration-on-ios
- https://arize.com/blog/mcp-vs-cli-skills-for-agents-what-our-eval-found-and-which-you-should-use/
- https://it.linkedin.com/in/dana-ongarova
- https://dev.to/tobrun/i-benchmarked-how-claude-code-consumes-apis-mcp-won-and-it-wasnt-close-4k1
- https://techcrunch.com/2026/04/21/bond-social-media-platform-ai-memories-kick-doomscrolling-habit/
- https://techcrunch.com/2026/04/23/meet-noscroll-an-ai-bot-that-does-your-doomscrolling-for-you/
- https://9to5mac.com/2026/07/27/threads-adds-private-meta-ai-chats-without-cluttering-your-feed/
- https://arxiv.org/pdf/2506.11180
- https://arxiv.org/pdf/2508.05298
