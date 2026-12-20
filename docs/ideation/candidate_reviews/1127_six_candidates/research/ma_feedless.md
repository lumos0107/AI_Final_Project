# 후보 조사: "피드 없는 폰" (2026-11-27)

조사한 아이디어: 앱을 열지 않고 LLM 대화창에서 기능만 꺼내 쓰면, 앱 껍데기에 붙은 중독 장치(피드, 추천, 쇼츠·릴스, 무한 스크롤, 빨간 알림 숫자)가 따라오지 않는다.

확인 표시는 다음 뜻으로 쓴다.
- 본문 확인: 페이지를 직접 열어(WebFetch) 주장이 본문에 있는 것을 봄
- 초록 확인: 논문 초록·서지 페이지만 열어 봄
- 검색 요약만: 검색 결과 요약만 보고 페이지는 열지 않음
- 업체 주장: 업체가 자기 제품을 소개한 글
- 열지 못함: 열려고 했으나 403·404·빈 화면

짧은 결론: 아이디어의 부품은 거의 다 이미 있다. Beeper의 MCP 서버를 Claude에 붙이면 "DM 온 거 있어?" 장면은 지금 그대로 된다. 구독 채널 새 영상을 피드 없이 받아 보는 것도 요약 배달 서비스(DT Digest 등)가 하고 있고, 이 서비스는 MCP 연동도 있다고 밝힌다. 찾지 못한 것은 (1) 이 조합을 "중독 장치를 피하는 방법"으로 내세운 사례, (2) "추천·피드를 돌려주지 않는다"는 규칙을 도구 명세 자체에 넣은 사례, (3) 같은 일을 앱과 대화창으로 했을 때 스친 추천 수나 주체감을 비교한 연구다. 남는 차이는 이 세 가지뿐이라 3점 근처로 본다.

---

## 1. 가장 가까운 것 (가까운 순)

### 가. Beeper Desktop API와 MCP 서버

1) 무엇을 하나: 여러 메신저(WhatsApp, Instagram, Telegram, Signal, Messenger, X, LinkedIn, Discord, Slack, LINE 등 16개)를 한 앱에 모은 Beeper가, 그 대화를 MCP 도구로 내놓는다. 도구는 `search_chats`, `list_messages`, `send_message`, `react`, `archive_chat`, `set_chat_reminder` 등이다. Claude Desktop, Claude Code, Cursor에 붙여 쓴다.
2) 날짜: 공개 베타. 블로그 글 주소가 2025-09-03이다(블로그 본문은 열지 않음).
3) 출처: https://www.beeper.com/mcp , https://developers.beeper.com/desktop-api/mcp
4) 같은 점: 인스타 앱을 열지 않고 LLM 대화창에서 "안 읽은 DM"을 묻고 답장까지 한다. 여러 앱의 기능을 한 대화창에서 쓴다. 메시지 목록만 돌아오므로 피드와 추천이 구조상 없다. 이 아이디어의 첫 장면("DM 온 거 있어?")과 사실상 같다.
5) 다른 점: 메시지뿐이다. 구독 영상과 친구 게시물은 없다. 소개 글에 중독, 피드, 디지털 웰빙 같은 말이 없고 생산성 도구로 내세운다. 데스크톱 앱이 켜져 있어야 하고 기기 안에서만 돈다. "개인 용도로만 권장"이라는 문구는 검색 요약에서만 봤고, 연 페이지 두 곳에는 없었다.
6) 확인 방법: 본문 확인(두 페이지). 단, "Public beta"와 "experimental"은 beeper.com/mcp 본문에 있고, 지원 네트워크 16개 목록도 같은 페이지 본문에 있다.

### 나. 비공식 인스타그램 DM MCP 서버 (instagram-dm-mcp 외)

1) 무엇을 하나: 개인 인스타 계정의 세션 쿠키로 로그인해 `read_dms`(최근 DM 읽기), `send_dm`(보내기)를 MCP 도구로 내놓는다. 비공식 라이브러리 instagrapi를 쓴다. 비슷한 것으로 trypeggy/instagram_dm_mcp(보내기 위주), Kynuxdev/mcp-instagram-dm(도구 15개, 검색 요약만)이 있다.
2) 날짜: npm 1.3.5가 최신. 배포 날짜는 페이지에 없다.
3) 출처: https://app.unpkg.com/instagram-dm-mcp@1.3.5/files/README.md , https://mcpservers.org/servers/trypeggy/instagram_dm_mcp
4) 같은 점: 인스타 앱을 열지 않고 LLM이 DM을 읽고 보낸다. 피드 도구는 없다.
5) 다른 점: DM만 다룬다. 목적이 자동화이지 웰빙이 아니다. README 스스로 "instagrapi 같은 비공식 API를 쓰면 인스타그램 이용 약관을 어길 수 있다"고 적어 두었다. 과제에서 그대로 쓰기 어렵다.
6) 확인 방법: 본문 확인(README).

참고로 공식 길도 있다. FlowGent라는 업체가 Meta 공식 메시징 API로 인스타 DM용 원격 MCP 서버를 판다(2026-10-24 글). 글 본문에 "개인 계정은 메시징 API를 쓸 수 없다", "상대가 먼저 보낸 뒤 24시간 안에만 답할 수 있다"고 적혀 있다. 업체 주장이고 본문 확인. https://flowgent.ai/blog/give-ai-access-to-instagram-dms

### 다. SNS 요약 배달 서비스 (DT Digest, 옛 이름 DailyTube 외)

1) 무엇을 하나: 사용자가 고른 유튜브 채널, X 계정, 서브레딧의 새 글·새 영상을 하루 한 번 요약해 텔레그램, 이메일, 웹훅으로 보낸다. 내세우는 문구가 "All signal. No scroll.", "Quiet by design, not scrolling."이다. 개발자 API, MCP 연동, CLI가 있다고 적혀 있다.
2) 날짜: 페이지에 "2022년부터 소수 사용자에게 서비스", 저작권 표기 2026.
3) 출처: https://dtdigest.com/ (daily-tube.com이 여기로 넘어감). 비슷한 것: Dailygram(인스타·X·틱톡·링크드인 계정 요약 메일, https://dailygram.me/ ), Twigest(https://twigest.com/ ), Nudget(https://nudget.app/ ).
4) 같은 점: 내가 구독한 채널의 새 영상만 보고, 피드와 스크롤이 없다. 이 아이디어의 둘째 장면("구독 채널 새 영상" 목록)과 거의 같다. 스크롤을 줄이는 것을 대놓고 내세운다. MCP 연동이 있다면 Claude에서 "구독 채널 새 영상"을 바로 물을 수도 있다(연동 내용은 열어 보지 않음).
5) 다른 점: 하루 한 번 밀어 주는 요약이지, 그때그때 묻고 기능을 부르는 방식이 아니다. DM 읽기·답장이 없다. 영상 재생과 재생 뒤 처리는 다루지 않는다.
6) 확인 방법: DT Digest는 본문 확인(업체 주장). Dailygram, Twigest, Nudget은 검색 요약만(업체 주장).

### 라. Bonsai: 의도를 말하면 LLM이 피드를 짜 주는 시스템 (CHI 2026)

1) 무엇을 하나: 사용자가 "이런 피드를 원한다"고 자연어로 말하면 LLM이 출처·포함·제외 조건을 짜고, GPT-4o가 글마다 점수를 매겨 피드를 만든다. 블루스카이(Bluesky)에서 돈다. 만든 피드는 블루스카이 앱 안의 사용자 피드로 보인다.
2) 날짜: arXiv 2025-09, CHI 2026(2026-04, 바르셀로나). 사용자 연구는 2025-07-29~08-29, 15명, 중앙값 11일.
3) 출처: https://arxiv.org/html/2509.10776v2 , https://doi.org/10.1145/3772318.3791855
4) 같은 점: 참여 극대화 피드에 맞서 사용자의 의도를 앞세운다. LLM이 자연어 의도를 시스템 설정으로 바꾼다. 연구 대상을 블루스카이로 고른 이유가 "AT 프로토콜이 열려 있어서"라는 점도 이번 과제에 참고가 된다.
5) 다른 점: 피드를 없애는 것이 아니라 더 나은 피드를 다시 만든다. 인기도(좋아요·재게시·답글) 점수도 순위에 남는다. 원래 앱(블루스카이)에서 본다. 여러 앱의 기능을 한 대화창에서 쓰는 구조가 아니다. 참가자들은 피드를 짜는 수고가 크다고 했고, 추론한 신호도 섞은 방식을 원했다.
6) 확인 방법: 본문 확인(앞쪽 10만 자. 뒤쪽은 읽지 않음).

### 마. 앱 없는 AI 폰 구상 (도이치텔레콤 MWC 2024, Rabbit r1)

1) 무엇을 하나: 도이치텔레콤이 퀄컴, Brain.ai와 함께 "AI 비서가 폰의 수많은 앱을 대신한다"는 구상 폰을 MWC 2024에서 보였다. 여행 계획, 쇼핑, 사진 편집 등을 말로 시킨다. Rabbit r1도 "Large Action Model"로 앱 대신 일을 해 준다는 199달러 기기였다.
2) 날짜: 도이치텔레콤 보도자료 2024-02-15, 시연 2024-02-26. Rabbit r1은 2024.
3) 출처: https://www.telekom.com/en/newsroom/latest-updates/media-information/2024/2/ai-phone-deutsche-telekom-wants-to-free-smartphones-from-apps , Rabbit 관련 https://www.notebookcheck.net/T-Mobile-parent-company-Deutsche-Telekom-previews-smartphone-that-ditches-apps-for-an-AI-centric-UI.807643.0.html (검색 요약만)
4) 같은 점: 앱을 열지 않고 대화로 기능을 쓴다. 여러 앱 기능을 한 비서가 엮는다.
5) 다른 점: 보도자료에 SNS, 피드, 주의 분산, 사용 시간 이야기가 전혀 없다. 목적이 편리함이다. 제품이 아니라 구상이다. Rabbit은 기대에 못 미쳤다는 평이 많았다(검색 요약만).
6) 확인 방법: 도이치텔레콤은 본문 확인. Rabbit은 검색 요약만.

### 바. OpenAI와 조니 아이브의 기기 ("타임스스퀘어 말고 호숫가 오두막")

1) 무엇을 하나: 샘 올트먼이 "지금 기기와 대부분의 앱을 쓰면 뉴욕 타임스스퀘어를 걷는 느낌"이라며, 만들 기기는 "산속 호숫가 오두막에 앉아 고요를 즐기는" 느낌이어야 한다고 말했다. 화면 없는 주머니 크기 기기로 보도된다.
2) 날짜: 2025-11-21 Emerson Collective Demo Day 발언, TechCrunch 2025-11-24 기사.
3) 출처: https://techcrunch.com/2025/11/24/altman-describes-openais-forthcoming-ai-device-as-more-peaceful-and-calm-than-the-iphone
4) 같은 점: "앱이 시끄럽다, AI로 더 차분하게"라는 문제의식이 이 아이디어와 같다. 대형 업체가 같은 방향을 말하고 있다는 뜻이다.
5) 다른 점: 구체 기능이 공개되지 않았다. "피드", "알림" 같은 말은 기자의 설명이고 올트먼의 말이 아니다. 기능 분리나 도구 규칙 이야기가 없다.
6) 확인 방법: 본문 확인.

### 사. 피드 제거와 추천 숨김 (Lyngs 2020, Lukoff 2021, SwitchTube 2023, Unhook, 도파민쉼터)

1) 무엇을 하나
   - Lyngs 외(CHI 2020): 대학생 58명을 목표 알림, 뉴스피드 제거, 대조군으로 나눠 6주 동안 페이스북 사용을 기록했다. 피드를 없애자 하던 일에 집중하는 데 도움이 됐지만 일부는 정보를 놓칠까 불안해했다(초록 확인). https://arxiv.org/abs/2001.04180
   - Lukoff 외(CHI 2021): 미국 유튜브 이용자 120명 조사에서 자동 재생과 추천이 주체감(내가 쓰고 있다는 느낌)을 깎고, 재생목록과 검색은 높였다(검색 요약만). https://ar5iv.labs.arxiv.org/html/2101.11778
   - SwitchTube(CHI 2023): 검색 먼저인 집중 모드와 추천 먼저인 탐색 모드를 오가는 유튜브 앱. 46명, 3주. 집중 모드가 주체감을 높였지만 사용 시간은 줄지 않았다(검색 요약만). https://faculty.washington.edu/alexisr/switchtube.pdf
   - Unhook: 유튜브 추천 피드, 댓글 등을 가리는 브라우저 확장. "1,000,000+ active users"(본문 확인, 업체 주장). https://unhook.app/
   - 도파민쉼터: 앱 전체가 아니라 릴스·쇼츠와 무한 스크롤만 막고 메시지 같은 필수 기능은 둔다는 국내 앱. 2026-10-17 갱신(검색 요약만, 업체 주장). https://play.google.com/store/apps/details?id=com.doshim.app
2) 같은 점: "기능은 남기고 피드만 뺀다"는 목표가 같다. Lyngs의 결론에 "보여 주는 정보의 종류와 양을 고르게 하는 도구"가 앞으로 필요하다는 제안이 있다. 이 아이디어가 그 제안에 대한 한 가지 답이 될 수 있다.
3) 다른 점: 모두 앱이나 웹 화면 안에서 가리는 방식이다. LLM도, 여러 앱을 한 대화창에서 쓰는 구조도 없다.

### 아. Android AppFunctions와 Gemini (2026-02)

1) 무엇을 하나: 앱이 자기 기능을 스스로 설명하는 함수로 OS에 등록하고, Gemini 같은 에이전트가 자연어 요청으로 부른다. 구글 문서는 이것을 "모바일판 MCP 도구"라고 설명한다(검색 요약). AppFunctions가 없는 앱은 Gemini가 화면을 대신 눌러 주는 UI 자동화로 처리한다.
2) 날짜: Android Developers Blog 2026-02-25. 초기 베타는 갤럭시 S26, 일부 픽셀 10.
3) 출처: https://android-developers.googleblog.com/2026/02/the-intelligent-os-making-ai-agents.html , https://developer.android.com/ai/appfunctions
4) 같은 점: 팀 방향(앱 기능 분리)과 구조가 같다.
5) 다른 점: 글에 나온 대상은 삼성 갤러리, 캘린더, 메모, 할 일, 음식 배달·장보기·차량 호출(미국·한국)이다. 인스타그램, 왓츠앱, 유튜브 같은 SNS는 이름이 없다. 웰빙 이야기도 없다.
6) 확인 방법: 블로그는 본문 확인. "MCP 도구의 모바일판"이라는 표현은 검색 요약만.

---

## 2. 관점별로 찾은 것

### 가. 처음 조사 (일반 검색)

1) 찾은 것: 위 1의 가, 나, 다. 특히 "Claude·ChatGPT에 인스타 DM 접근 주기" 안내 글(FlowGent, 업체 주장)이 2026-10에 나와 있다.
2) 마케터용 사례: Claude Code로 틱톡·릴스·쇼츠를 대신 훑어 "직접 스크롤하던 조사를 대신한다"는 글(X, 검색 요약만), Metricool MCP로 분석 화면을 열지 않는다는 글(검색 요약만). 목적이 업무용이다.
3) 반대 방향 사례: Meta가 2026-11-24 AI 비서 Muse를 인스타 DM 안에 넣었다. 놓친 대화를 따라잡게 해 주고, 허락하면 피드도 조정한다. 기사 제목이 "이제 앱을 떠나지 않아도 된다"다. 플랫폼은 AI를 앱 안으로 들여와 사용자를 붙잡는 쪽으로 가고 있다는 근거다(본문 확인). https://www.digitaltrends.com/social-media/meta-brought-muse-directly-to-instagram-dms-now-you-dont-even-have-to-leave-the-app-to-let-an-ai-plan-your-life/
4) 찾지 못함: "LLM 대화창으로 SNS를 써서 피드를 피한다"를 내세운 제품, 블로그, 레딧·해커뉴스 글. 두 번 검색했고(검색어 1, 18), 검색은 정상으로 됐지만 맞는 사례가 나오지 않았다. 가장 가까운 것이 위의 마케터용 사례다.

### 나. 상용 제품·스타트업

1) 앱 차단·마찰 도구: ScreenZen, ClearSpace, one sec, Freedom, Jomo 등이 검색 목록에 나왔다(검색 요약만). 모두 앱을 여는 순간에 끼어들거나 막는 방식이다.
2) AI를 붙인 차단 도구: Detoxly(앱 열기 전 AI가 "정말 열래?" 확인, 기기 안 처리라고 주장), Befree(AI 대화 상대와 쇼츠 차단기). 둘 다 검색 요약만, 업체 주장. 앱을 없애는 게 아니라 앱 앞에 서 있는 방식이다.
3) 유튜브 추천 숨김: Unhook(본문 확인). DF Tube는 이번에 검색하지 않았다.
4) 여러 메신저 모음: Beeper(본문 확인, 위 1-가).
5) 미니멀 런처·덤폰: minimalist phone(글자만 있는 홈 화면, "93%", "10M+ users"는 업체 주장, 검색 요약만). Light Phone III는 공식 페이지를 열었지만 내용이 비어 있어 확인하지 못했다. Brick, Opal은 이번에 검색하지 않았다.
6) 피드 없는 서드파티 SNS 앱: 아래 다-3의 Barinsta 말고는 찾지 못했다. 브라우저용 "인스타 릴스 막기" 스크립트(GitHub gist, 검색 요약만)와 UNDOOMED(릴스·쇼츠·스토리 차단 앱, 검색 요약만)는 가리는 방식이다.
7) LLM이 SNS를 대신 읽어 요약: DT Digest, Dailygram, Twigest, Nudget(위 1-다).
8) 플랫폼 자체 기능: 인스타 '팔로잉' 피드와 조용 모드는 이번에 검색하지 않았다. EU DSA 때문에 생긴 비개인화 피드 선택지는 아래 라-1 참고.
9) 한국 서비스: 도파민쉼터(릴스·숏폼만 차단), 얼리버드(2분 동안 다른 앱 차단), 도파민베리어(국내 업체인지 확인 못 함). 모두 검색 요약만. 카카오 PlayMCP(카카오 기능을 MCP로 내놓는 곳)는 페이지를 열었지만 화면 내용이 비어 확인하지 못했다. 한국에서 LLM으로 SNS를 대신 읽어 주는 서비스는 찾지 못했다.

### 다. 연구·오픈소스

1) 피드 제거 실험: Lyngs 외 CHI 2020(초록 확인).
2) 유튜브 디자인과 주체감: Lukoff 외 CHI 2021, SwitchTube CHI 2023(둘 다 검색 요약만).
3) LLM과 피드: Bonsai CHI 2026(본문 확인). "LLM 에이전트가 사용자 대신 SNS를 훑어 웰빙을 지킨다"는 논문은 찾지 못했다. 같은 검색에서 LLM 에이전트가 사용자 몰래 동의를 대신 누를 수 있다는 위험을 다룬 논문("Invisible Consent", ACM, 검색 요약만)이 나왔다.
4) 기능 단위 개입, interaction proxy(앱 바깥에서 앱 화면을 고쳐 보여 주는 기법), Facebook Purpose Mode: 검색어에 넣었지만 interaction proxy는 따로 검색하지 않았고, Purpose Mode는 결과에 나오지 않았다.
5) 오픈소스 피드 없는 클라이언트와 법적 문제
   - Barinsta(오픈소스 인스타 클라이언트): 2021-07 Meta(당시 Facebook)가 배포 중단을 요구하는 경고장을 보냈고, 개발자가 GitHub 소스를 내렸다. 지금은 중단된 것으로 표시된다(검색 요약만). https://austinhuang.codeberg.page/barinsta.html , https://habr.com/ru/post/570136
   - NewPipe, Grayjay, Invidious: 같은 검색에서 결과가 나오지 않았다(검색은 됐으나 Barinsta 결과만 나옴). 구글이 Invidious에 경고장을 보낸 일은 이번에 확인하지 못했다.

### 라. 빅테크·표준·특허

1) EU DSA 제38조: 초대형 플랫폼은 "프로파일링에 기반하지 않은 추천 선택지를 추천 시스템마다 하나 이상" 줘야 한다(본문 확인, 비공식 조문 사이트). https://www.eu-digital-services-act.com/Digital_Services_Act_Article_38.html 이 의무는 피드를 없애지 않는다. 시간순이나 비개인화 피드도 여전히 피드다.
2) 호주 16세 미만 SNS 금지: 2025-12-10 시행, 첫 달에 약 470만 개 계정 삭제(AP·PBS 보도, 검색 요약만). Meta는 2026-06-30까지 페이스북·인스타 계정 75만 개 넘게 막았다고 밝혔고, "알고리즘 경험에 노출되지 않게 한다는 법의 전제가 틀렸다"고 반박했다(about.fb.com 2026-08, 검색 요약만).
3) 애플·구글 디지털 웰빙 기능: 이번에 따로 검색하지 않았다. 앱 사용 제한 효과는 4-나 참고.
4) AppFunctions·App Intents로 SNS 기능을 내놓은 사례: AppFunctions 공식 글에 SNS는 없다(본문 확인). 애플 App Intents로 인스타·유튜브 기능을 내놓은 사례는 이번에 검색하지 않았다. Gemini가 왓츠앱 메시지를 다루는 기능도 검색 결과에 나오지 않았다.
5) 플랫폼 접근 제한
   - 인스타그램: Basic Display API가 2024-12-04에 끝났고 "그 뒤로는 소비자 개발자 앱을 위한 Instagram API 세트가 제공되지 않는다"(Meta 개발자 블로그, 본문 확인). https://developers.facebook.com/blog/post/2024/09/04/update-on-instagram-basic-display-api 남은 API는 비즈니스·크리에이터용이다.
   - 유튜브: 2018-09-25 뒤로 임베드 플레이어의 관련 동영상을 끌 수 없다. `rel=0`이면 같은 채널의 영상만 나온다(본문 확인). https://developers.google.com/youtube/player_parameters 구독 목록은 `subscriptions.list`(`mine=true`, OAuth, 1단위)로 받을 수 있지만, 구독 채널의 새 영상 피드를 바로 주는 엔드포인트는 그 문서에 없다(본문 확인). https://developers.google.com/youtube/v3/docs/subscriptions/list
6) 특허: 한 번 검색했다. 애플 US 11,080,012 "Interface for a virtual digital assistant"(2021-08-03 등록)가 메시지 앱 화면과 별개인 비서가 받은 문자를 읽어 주는 내용이라 "앱 화면 없이 메시지 읽기"에 가깝다(검색 요약만). https://patents.justia.com/patent/11080012 "앱을 띄우지 않고 SNS 기능을 꺼내 추천을 빼는" 결합은 찾지 못했다. 검색 한 번이라 없다고 단정할 수는 없다.

---

## 3. 요소 표

요소
- A: 원래 앱 화면을 열지 않음
- B: 필요한 기능만 꺼냄(DM 읽기·답장, 구독 새 영상, 친구 게시물)
- C: 여러 앱 기능을 한 대화창에서
- D: LLM이 요청을 기능 호출로 바꿈
- E: 추천·피드가 구조상 없음(가리는 것이 아님)
- F: 목적을 "중독 장치 피하기"로 밝힘
- G: 영상 재생까지 하고, 끝나면 추천 없이 닫힘

표시: ○ 있음, △ 일부, × 없음, ? 모름

| 사례 | A | B | C | D | E | F | G | 확인 |
|---|---|---|---|---|---|---|---|---|
| Beeper MCP + Claude | ○ | ○ 메시지만 | ○ 16개 메신저 | ○ | ○ | × | × | 본문 |
| 비공식 인스타 DM MCP | ○ | ○ DM만 | △ 다른 MCP와 함께면 | ○ | ○ | × | × | 본문 |
| DT Digest 등 요약 배달 | ○ | △ 읽기 요약만 | ○ 유튜브·X·레딧 | △ 요약에만 | ○ | △ "No scroll" | × | 본문(업체 주장) |
| Bonsai (CHI 2026) | × 블루스카이 앱 | × | × | ○ 의도를 피드 설정으로 | △ 의도 기반 피드 | ○ | × | 본문 |
| 도이치텔레콤 AI 폰, Rabbit r1 | ○ | ○ | ○ | ○ | ? | × | ? | 본문 / 검색 요약 |
| OpenAI 기기 | ? | ? | ? | ○ | ? | △ "차분함" | ? | 본문 |
| Lyngs 피드 제거, Unhook, 도파민쉼터 | × | ○ 기능은 남김 | × | × | △ 가림 | ○ | × | 초록 / 본문 / 검색 요약 |
| AppFunctions + Gemini | ○ | ○ | ○ | ○ | ? SNS 없음 | × | × | 본문 |
| Meta Muse (인스타 DM 안) | × | △ | × | ○ | × | × | × | 본문 |
| DSA 제38조, 시간순 피드 | × | × | × | × | △ 피드는 남음 | △ | × | 본문 |
| 이 후보 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | |

표에서 보이는 것
1) A~E는 "Beeper MCP + 요약 배달 MCP + Claude"를 합치면 이미 거의 채워진다. 기성품을 이어 붙이면 DM 장면과 구독 목록 장면은 범용 AI 채팅에 한 문장으로 된다.
2) F를 내세운 쪽(Lyngs, Unhook, 도파민쉼터, Bonsai)은 모두 앱 안에서 가리거나 피드를 다시 만든다. A~D를 가진 쪽(Beeper, AppFunctions, AI 폰)은 F를 말하지 않는다. 두 무리가 아직 만나지 않았다는 점이 이 후보가 설 수 있는 자리다.
3) G(재생 뒤 추천 없이 닫힘)를 가진 사례는 찾지 못했다. 다만 기술로는 작은 일이라 이것 하나로 독창성을 주장하기는 약하다.

---

## 4. 필요 근거와 반대 근거

### 가. 필요 근거

1) 한국 스마트폰 과의존(2025년 조사, 과학기술정보통신부·한국지능정보사회진흥원, 2026-03-27 발표, 머니투데이 기사 본문 확인)
   - 과의존 위험군 22.7%(약 1,003만 명, 전년보다 0.2%p 줄어듦), 고위험군 4.1%
   - 청소년(10~19세) 43.0%(전년보다 0.4%p 늘어 모든 연령 중 가장 많이 늘어남), 중학생 47.6%, 20~30대 29.5%, 유아동 26.0%
   - 출처: https://www.mt.co.kr/tech/2026/03/27/2026032710122977237 (원 보고서는 열지 않음, 표본 수는 기사에 없음)
2) 숏폼 이용(같은 조사): 온라인 동영상 이용자의 91.7%가 숏폼을 본다. 가장 많이 보는 곳은 유튜브 쇼츠 45.6%, 인스타 릴스 21.1%, 틱톡 18.9%. 위험군은 틱톡(+6.5%p), 릴스(+3.9%p), 네이버 클립(+3.1%p) 이용률이 일반군보다 높다.
3) 숏폼 이용 시간(하루 몇 분 같은 숫자): 찾지 못했다. 이번에 따로 검색하지 않았다.
4) 자기 통제 문제: Allcott, Gentzkow, Song(American Economic Review, 2022)은 "앞으로의 사용 시간에 한도를 걸게 하면 사용이 크게 준다"고 했고, 모형 추정으로 "SNS 사용의 31%가 자기 통제 문제 때문"이라고 했다(초록 확인). https://www.aeaweb.org/articles?id=10.1257/aer.20210867
5) 피드가 사용 시간을 끈다: Guess 외(Science, 2023)는 페이스북·인스타 이용자를 알고리즘 피드에서 시간순 피드로 옮기자 플랫폼 이용 시간과 활동이 크게 줄었다고 했다(초록 확인). https://www.networkscienceinstitute.org/publications/how-do-social-media-feed-algorithms-affect-attitudes-and-behavior-in-an-election-campaign
6) 추천과 자동 재생이 주체감을 깎는다: Lukoff 외 2021(검색 요약만).
7) 규제 흐름: 호주 16세 미만 금지(2025-12-10 시행, 첫 달 약 470만 계정, 검색 요약만), EU DSA 제38조 비프로파일링 추천 선택지 의무(본문 확인).

### 나. 반대 근거

1) 사람들은 피드를 원하기도 한다
   - Lyngs 2020: 피드를 없애자 일부가 정보를 놓칠까 불안해했다(초록 확인).
   - Bonsai 2026: 참가자들이 피드를 직접 짜는 수고를 부담스러워했고, 추론 신호를 섞은 방식을 원했다(본문 확인). 발견의 즐거움을 통째로 빼는 설계에는 저항이 있을 수 있다.
   - Meta는 호주 금지법에 대해 "알고리즘 경험에 노출되지 않게 한다는 전제가 틀렸다"고 반박했다(업체 주장, 검색 요약만).
2) 피드를 빼도 다른 지표는 그대로일 수 있다
   - SwitchTube: 집중 모드가 주체감은 높였지만 사용 시간은 줄이지 않았다(검색 요약만).
   - Guess 2023: 시간순 피드가 3개월 동안 양극화, 정치 지식 같은 태도를 바꾸지 못했다(검색 요약만).
   - 시간순 피드로 옮긴 사람들이 다른 앱(유튜브, 틱톡)으로 옮겨 갔는지는 이번에 확인하지 못했다.
3) 기존 제한 도구도 이미 꽤 효과가 있다(새 방법이 넘어야 할 기준이 높다)
   - one sec(Grüning 외, PNAS 2023): 280명 6주 현장 연구에서 여는 시도의 36%가 팝업을 보고 그만두었고, 6주 뒤 실제 열기가 57% 줄었다(Europe PMC 초록 확인, PNAS 페이지는 403으로 열지 못함). DOI 10.1073/pnas.2213114120
   - 반대로 "앱 사용 제한을 금방 끄거나 무시한다"는 엄밀한 현장 연구는 찾지 못했다. 한 넛지 연구에서 앱 사용 제한이 하루 내내 도움이 됐다고 답한 사람이 약 38%였다는 내용이 있다(검색 요약만). https://pmc.ncbi.nlm.nih.gov/articles/PMC12310694/ "1주 안에 대부분 우회한다" 같은 숫자는 출처 없는 블로그 주장이라 쓰지 않는다.
4) AI 대화창 자체가 새 중독 장치가 될 수 있다
   - 같은 2025년 과의존 조사에서 AI 콘텐츠 이용자의 61.7%(위험군은 75.1%)가 AI 때문에 기기 사용이 늘었다고 답했다(기사 본문 확인).
   - "더 보여 줘"를 계속 받아 주는 대화창은 피드를 대화 모양으로 옮긴 것에 지나지 않는다. 그래서 도구 쪽에서 개수 상한을 걸어야 한다(5-나 참고).
5) 플랫폼이 길을 막는다
   - 인스타: 2024-12-04 뒤로 소비자 앱용 API가 없다(본문 확인). 메시징 API는 프로 계정만, 24시간 창 제한(FlowGent 업체 주장, 본문 확인).
   - 비공식 길: instagrapi 기반 도구는 README 스스로 약관 위반 가능성을 경고한다(본문 확인). Barinsta는 Meta 경고장을 받고 내려갔다(검색 요약만).
   - 유튜브: 임베드 플레이어의 관련 동영상은 끌 수 없고 같은 채널로만 줄일 수 있다(본문 확인).
   - 플랫폼은 반대로 AI를 앱 안에 넣고 있다(Meta Muse, 2026-11-24, 본문 확인). 피드 없는 기능을 플랫폼이 스스로 내줄 동기가 약하다.

---

## 5. 남는 차이를 한 문장으로 쓴 후보

### 가. 후보 문장

1) 웰빙 규칙을 도구 명세에 넣기
   "SNS 기능을 LLM 도구로 내놓을 때 '팔로우한 대상만, 최대 N개, 관련·추천 필드 없음, 다음 페이지 없음, 재생이 끝나면 닫힘'을 도구 명세에 못 박아, 피드가 생길 자리를 프롬프트가 아니라 구조에서 없앤다."
   - 찾지 못한 점: Beeper, AppFunctions, 비공식 MCP는 기능을 내놓기만 하고 이런 제한을 두지 않는다. 차단 앱들은 앱 화면을 가린다. 도구 명세 단계에서 피드를 막는 규칙을 둔 사례는 이번 조사에서 찾지 못했다.
   - 범용 AI 채팅과의 차이: "추천 보여 주지 마"라는 프롬프트는 사용자가 "더 보여 줘" 하면 무너진다. 도구 서버가 N개 넘게는 돌려주지 않으면 LLM이 무엇을 해도 피드가 생기지 않는다. 이 점이 한두 문장 지시로는 재현되지 않는 부분이다.
2) 앱과 대화창 비교 측정
   "같은 일(새 DM 확인, 구독 영상 하나 보기)을 앱으로 할 때와 기능만 꺼낸 대화창으로 할 때, 화면에 스친 추천·광고 항목 수와 목적 밖으로 샌 시간을 재서 비교한다."
   - 찾지 못한 점: 피드 제거 연구(Lyngs, SwitchTube)는 앱 안에서 가린 경우를 쟀다. LLM 대화창으로 기능을 꺼내 쓴 경우를 잰 연구는 찾지 못했다.
   - 약점: 과제 규모에서는 측정 인원이 적어 근거보다는 시연 숫자에 가깝다.
3) 차단 도구와 기능 분리 도구의 결합
   "중독 방지 앱들은 앱 앞에서 막고, 기능 분리 도구들은 웰빙을 말하지 않는데, 둘을 합쳐 '막지 않고 필요한 기능만 꺼내는 것'을 디지털 웰빙 방법으로 내놓는다."
   - 약점: 표현만 다를 뿐 Beeper MCP + DT Digest를 Claude에 붙이면 체감은 비슷하다. 심사자가 "이미 되는 것 아니냐"고 물으면 1번 문장으로 답해야 한다.

### 나. 판단

1) 아이디어를 "대화창으로 SNS 기능을 쓴다"로만 말하면 1~2점이다. DM 장면은 Beeper MCP로 지금 된다.
2) 1번 문장(도구 명세에 피드 금지 규칙)과 2번 문장(비교 측정)을 함께 내세우면 "비슷한 것은 있지만 분명한 차이가 하나 있음", 곧 3점 근처로 본다.
3) 5점(비슷한 것을 찾기 어려움)은 어렵다. 부품이 모두 공개되어 있고, OpenAI 같은 큰 업체도 같은 문제의식을 말했다.

---

## 6. 2명이 4주 안에 만들 범위와 시연 장면

일정 기준: 오늘 11/27, 코드 마감 12/20(약 3주 반), 발표 12/23.

### 가. 무엇을 실제로, 무엇을 지어낸 데이터로

| 기능 | 방식 | 이유 |
|---|---|---|
| 구독 채널 목록 | 실제. YouTube Data API `subscriptions.list`(`mine=true`, OAuth) | 공식 지원, 1단위로 가벼움(본문 확인) |
| 구독 채널 새 영상 | 실제. 채널마다 업로드 목록을 조회 | 새 영상 피드를 바로 주는 엔드포인트는 없음. 채널별 업로드 재생목록이나 채널 RSS를 쓰는 방법은 이번에 문서로 확인하지 않음 |
| 영상 재생 | 실제. IFrame 플레이어를 쓰고 재생 끝 이벤트에서 플레이어를 바로 닫음 | `rel=0`으로도 같은 채널 관련 영상은 남으므로, 끝나는 순간 닫는 방식이 필요. 이 방식이 YouTube API 정책에 맞는지는 확인 필요 |
| 인스타 DM 읽기·답장 | 지어낸 데이터. 인스타 모양의 작은 가짜 메신저 서버 | 개인 계정용 공식 API 없음(본문 확인). instagrapi는 약관 위반 위험 |
| 친구 오늘 사진 | 지어낸 데이터(인스타 모양). 여유가 있으면 블루스카이 실제 연결 | 인스타는 길이 없음. 블루스카이는 열린 프로토콜이라 Bonsai도 골랐음. 팔로잉 타임라인 API 이름은 이번에 확인하지 않음 |
| 여러 메신저 DM(선택) | Beeper MCP를 팀원 본인 계정에 붙여 보여 주기만 | 공개 베타, 데스크톱 전용. Beeper의 인스타 연결이 약관상 괜찮은지는 확인하지 못함. 발표 본편에는 넣지 않는 쪽을 권함 |

### 나. 구현 범위

1) 도구 서버 3개(MCP 형식): `youtube`(구독 새 영상, 재생), `dm`(안 읽은 DM, 답장), `friends`(친구 오늘 게시물).
2) 피드 금지 규칙을 도구 쪽에 넣기
   - 모든 목록 도구는 최대 5개, 팔로우·구독 대상만 돌려줌
   - 돌려주는 값에 관련·추천·인기 필드 없음, 다음 페이지 커서 없음
   - 재생 도구는 끝나면 닫히고 "다 봤어요"만 남김
   - 규칙 검사 테스트: 도구 응답이 규칙을 어기면 실패하는 자동 시험을 둔다. 발표에서 "구조상 없음"의 증거로 보여 준다.
3) 대화창: 영상 카드와 플레이어를 직접 띄워야 하므로 작은 웹 대화창을 만들고, 도구 호출이 되는 LLM API를 붙인다.
4) 짧은 비교 측정: 팀원과 지인 6~10명에게 "새 DM 확인 후 구독 영상 하나 보기"를 앱과 대화창으로 한 번씩 시킨다. 화면 녹화로 스친 추천·광고 항목 수, 끝내는 데 걸린 시간, 과제 밖 행동 횟수를 센다. 인원이 적으므로 시연 숫자로만 쓴다.
5) 주별 계획
   - 1주(11/27~12/3): 도구 명세와 규칙 정하기, 가짜 DM·친구 데이터 만들기, YouTube OAuth 연결
   - 2주(12/4~12/10): 도구 서버 3개, 규칙 검사 시험
   - 3주(12/11~12/17): 웹 대화창, 영상 카드(끝나면 닫힘), LLM 연결
   - 마지막(12/18~12/20): 비교 측정, 시연 녹화, 정리

### 다. 시연 장면

화면을 둘로 나눈다. 왼쪽은 실제 유튜브 앱 녹화, 오른쪽은 우리 대화창이다.

1) 오른쪽에 "구독 채널 새 영상 있어?"라고 친다. 카드 5개가 뜬다. 하나를 누르면 그 영상만 재생된다. 끝나는 순간 플레이어가 닫히고 "다 봤어요."만 남는다.
2) 왼쪽은 같은 영상을 앱에서 본 녹화다. 홈의 쇼츠 선반, 옆 추천, 끝 화면 추천이 차례로 보인다.
3) 아래 숫자판에 "화면에 스친 추천 항목 수: 앱 OO개, 대화창 0개"를 띄운다(OO은 실제로 세서 채운다).
4) 이어서 팀원이 무대 옆에서 휴대폰으로 가짜 메신저에 DM을 보낸다. 대화창에 "DM 온 거 있어?" → 1개가 보이고, "7시에 보자고 답해 줘" → 보낸다.
5) 마지막에 "더 보여 줘"를 쳐도 도구가 5개 넘게 돌려주지 않는 장면을 보여 주고, 규칙 검사 시험이 통과하는 화면으로 마무리한다.

---

## 7. 쓴 검색어

웹 검색은 처음 계획(12회 안팎)보다 많은 19회를 했다. 가장 가까운 사례를 놓치지 않으려고 "LLM으로 SNS를 쓰며 피드를 피한다"는 표현과 "앱 없는 AI 폰"을 따로 더 찾았다.

### 가. 웹 검색어 (순서대로)

1) AI assistant read Instagram DMs and YouTube subscriptions without opening the app, avoid feed addiction
2) Beeper Desktop API MCP server Claude read Instagram WhatsApp messages
3) LLM agent browse social media on behalf of user digital wellbeing arXiv CHI feed intent
4) "app-free" OR "no apps" AI phone reduce screen addiction LLM agent instead of apps 2025 2026
5) Android AppFunctions Gemini WhatsApp messages Instagram app functions exposed 2026
6) Lyngs "hack myself" Facebook newsfeed removal study; Lukoff YouTube sense of agency; SwitchTube; Purpose Mode intentional social media
7) Altman Jony Ive device "Times Square" "cabin" calmer than smartphone feeds notifications
8) 2025년 스마트폰 과의존 실태조사 과학기술정보통신부 과의존위험군 비율 숏폼
9) Instagram DMs only app no feed no reels third-party; Barinsta discontinued Facebook cease and desist; Instagram Basic Display API deprecated
10) screen time app limits ineffective users disable or ignore study digital wellbeing apps abandonment self-control field experiment
11) Australia social media minimum age under 16 ban December 2025 accounts removed; EU DSA Article 38 non-profiling recommender option feed
12) Barinsta Instagram client discontinued Facebook legal; NewPipe Grayjay YouTube without recommendations; Invidious Google cease and desist
13) github MCP server Instagram DM instagrapi send read messages; YouTube MCP server subscriptions feed
14) 숏폼 중독 방지 앱 릴스 쇼츠 차단 국내 서비스 2026; 카카오 PlayMCP 카카오톡 도구 AI 에이전트
15) patent virtual assistant retrieve social network messages content without launching application user interface suppress recommended content
16) AI app reads your social media feeds and sends a daily digest so you don't have to scroll (X, Instagram, YouTube) startup 2025 2026
17) Guess 2023 Science chronological feed experiment Facebook Instagram time spent decreased users moved to other platforms
18) "without opening" Instagram OR YouTube OR TikTok via ChatGPT OR Claude MCP to avoid doomscrolling feed blog OR reddit OR "hacker news"
19) Deutsche Telekom app-free AI phone Brain.ai MWC 2024 concept no apps; Rabbit r1 large action model no apps

검색어 여러 개를 세미콜론으로 묶은 검색(6, 9, 11, 12, 13, 14)은 앞쪽 주제만 결과가 나온 경우가 많았다. 그래서 NewPipe·Grayjay·Invidious, YouTube 구독 MCP 서버, 카카오 PlayMCP는 "결과 0건"이 아니라 "제대로 검색되지 않음"으로 본다.

### 나. 직접 연 페이지

1) 본문 확인: beeper.com/mcp, developers.beeper.com/desktop-api/mcp, instagram-dm-mcp README(unpkg), arXiv 2509.10776v2(Bonsai, 앞 절반), Android Developers Blog 2026-02-25, flowgent.ai 블로그, dtdigest.com, TechCrunch 2025-11-24, YouTube player_parameters 문서, YouTube subscriptions.list 문서, unhook.app, DSA 제38조(비공식 조문 사이트), Digital Trends(Meta Muse), 도이치텔레콤 보도자료, Meta 개발자 블로그(Basic Display API 종료), 머니투데이 2026-03-27 기사
2) 초록 확인: arXiv 2001.04180(Lyngs 2020), AER(Allcott 2022), Europe PMC(one sec 2023), Network Science Institute(Guess 2023)
3) 열지 못함: pnas.org(403), iddp.gwu.edu(403), thelightphone.com(내용 비어 있음), playmcp.kakao.com(내용 비어 있음), support.apple.com 알림 요약 안내(404)
