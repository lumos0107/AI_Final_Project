# 후보 조사: 그림 카드로 엮는 기능 (AAC 사용자용)

조사일: 2026-11-27
아이디어 한 문장: 말 대신 그림 카드를 누르는 사람(AAC 사용자)도 카드 몇 장으로 앱 기능을 엮어 실제 일을 할 수 있다.

표시 규칙
- 본문 확인: 페이지(또는 특허·논문 초록)를 직접 열어 주장이 본문에 있는지 봄
- 검색 요약만: 페이지를 열지 못했거나 열지 않고 검색 결과 요약만 봄
- 업체 주장: 회사가 스스로 쓴 소개·지원 문서
- 찾지 못함: 검색은 됐지만 해당 내용이 결과에 없었음 / 접속 실패: 페이지가 연결을 거부함

전체 판단 (먼저 적어 둠)
- 하나의 제품·연구가 이 아이디어 전체를 가진 경우는 찾지 못했다.
- 그러나 앞쪽 절반(카드 여러 장의 순서와 맥락을 LLM이 읽어 뜻을 추측)은 국내 업체 스피치와이즈의 특허(2024 우선일)가, 뒤쪽 절반(AAC 버튼이 다른 앱 기능을 실제로 부름)은 TD Snap의 애플 단축어·구글 어시스턴트 버튼이 이미 가지고 있다.
- 따라서 채점 기준으로는 "비슷한 것이 있지만 분명한 차이가 하나 있음"(3점) 근처로 본다. 5점을 받으려면 남는 차이(5절)를 아주 좁고 날카롭게 말해야 한다.

---

## 1. 가장 가까운 것 (가까운 순)

### 가. TD Snap(토비 다이나복스)의 단축어·구글 어시스턴트 버튼

1) 무엇을 하나
- AAC 기호 버튼에 '앱 실행' 동작을 넣어 iPadOS 단축어를 돌린다. 지원 문서 예시는 메시지 창에 만든 문장을 미리 정한 전화번호로 문자 보내기.
- 구글 어시스턴트 버튼은 정해 둔 명령을 어시스턴트에 넘겨 조명·음악·날씨 같은 일을 한다.
2) 날짜: 단축어 실행은 TD Snap 1.37 이상(iPadOS). 문자 보내기 지원 문서는 2025-08-22(검색 요약 기준). 구글 어시스턴트 연동은 현재 앱스토어 설명에 있음.
3) 출처
- 앱스토어 설명: https://apps.apple.com/us/app/td-snap/id1072799231
- 문자 보내기 지원 문서: https://se.tobiidynavox.com/blogs/support-articles/how-can-i-use-ipados-shortcuts-and-td-snap-to-send-a-text-message
- 단축어 실행 지원 문서: https://ca.tobiidynavox.com/blogs/support-articles/launch-apple-shortcuts-from-td-snap%C2%AE-ipados-only-version-1-37-and-above
- 구글 어시스턴트 소개: https://us.tobiidynavox.com/pages/td-snap-google-assistant
4) 같은 점: 그림 버튼이 곧 다른 앱 기능을 부르는 입력이 된다. 애플 단축어는 여러 앱 동작을 이어 붙일 수 있으므로, 도우미가 미리 만들어 두면 "여러 기능 엮기"도 된다.
5) 다른 점
- 버튼 하나에 명령과 받는 사람이 고정된다. 도우미(치료사·보호자)가 조합마다 버튼을 하나씩 미리 만들어야 한다.
- 카드 여러 장의 뜻을 추측하는 단계가 없다(LLM 없음).
- 그림으로 된 실행 전 확인 화면, 보호자 확인이 없다. 애플 단축어가 문자를 보낼 때 '보내기'를 한 번 더 누르게 하는 제한은 있으나 글자 화면이고, 설정으로 끌 수 있다(애플 단축어 안내, 검색 요약만).
6) 확인 방법: 앱스토어 설명은 본문 확인, 업체 주장("Google Assistant: An integrated tool enabling symbol-supported access to Google Assistant"). 토비 다이나복스 누리집 세 곳은 접속 실패(연결 거부)로 열지 못해 검색 요약만.

### 나. 스피치와이즈(국내 업체) 특허 "상황 기반 의사소통 기능 제공 방법"

1) 무엇을 하나: 상대와의 앞선 대화 정보를 받고, 카드 여러 장을 보여 준 뒤, 사용자가 고른 카드와 맥락을 AI 모델에 보내 발화를 만들어 출력한다. 청구항에 카드를 고른 순서와 몸짓으로 발화를 정하는 것, 후보 발화를 보여 주고 사용자가 고르게 하는 것, 말투·글자 크기·색·이모지 같은 출력 형태를 정하는 것이 있다. 명세서에 "LLM을 써서 앞선 대화에서 맥락을 정할 수 있다"는 문장이 있다.
2) 날짜: 우선일 2024-10-02, 미국 공개 2026-04-02(심사 중). 같은 출원인의 국내 건 KR102909600B1, KR20260048043A, KR20260143549A(제목만 확인).
3) 출처: https://patents.google.com/patent/US20260094609A1/en
4) 같은 점: 그림 카드 입력, 카드 순서로 뜻 추측, LLM 사용, 맥락 사용, 후보를 보여 주고 당사자가 고르게 함. 이 아이디어의 "추측" 부분과 거의 겹친다.
5) 다른 점: 결과물이 말(음성·글·이모지·수어)뿐이다. 문자 보내기, 교통 조회, 결제 같은 다른 앱 기능 실행은 명세서에 없다. 맥락은 주로 앞선 대화이고, 달력·위치 센서 사용은 설명되지 않는다(시간·장소로 대화 정보를 나눌 수 있다는 언급만 있음).
6) 확인 방법: 구글 특허 본문 확인. 이 특허를 쓴 실제 앱이 나왔는지는 찾지 못함.

### 다. 국내 특허 KR102873586B1 "일상생활지원을 위한 배리어프리 서비스 제공 시스템"

1) 무엇을 하나: 사용자 단말, 보호자 단말, 서버로 이루어진다. 사용자와 보호자의 거리가 정해 둔 값보다 멀어지면 서버가 생성형 AI(RAG)로 응답을 만들어 안내한다. 청구항에 AI 비서(일정, 음성 메모, 날씨, 통화 기록), 음성 안내 경로와 이동수단(도보·대중교통·택시) 탐색, 단계별 행동 안내, AAC 아이콘 의사소통, 보호자와 감정 공유, 지도 위치와 AI 대화를 보호자와 함께 보는 화면이 있다. 대상은 장애인·노인 등 취약계층이며 지적장애를 예로 든다.
2) 날짜: 출원·우선일 2025-03-27, 공개 2025-10-17, 등록(개인 출원).
3) 출처: https://patents.google.com/patent/KR102873586B1/ko
4) 같은 점: 발달·지적장애를 포함한 취약계층의 일상 지원, AAC 아이콘, 생성형 AI, 교통 안내, 위치, 보호자 단말을 한 시스템에 묶었다.
5) 다른 점: 명세서에서 AAC 아이콘은 "다른 사용자와 의사소통"하는 용도로만 나온다. 아이콘이 기능 실행으로 이어지지 않는다. 실시간 버스 도착 조회, 문자·메신저 발송, 결제는 없다. 실행 전 확인 화면, 보호자 승인 단계도 없다(요구가 입력되면 보호자 단말로 자동 전송).
6) 확인 방법: 구글 특허 본문(영문·국문) 확인.

### 라. 스마트박스 Grid 3

1) 무엇을 하나: 기호·글자 격자로 이메일, SMS, SNS(접근성 판 WhatsApp·Facebook·Instagram), 환경 제어(Servus 장치로 TV·전화·난방·침대)를 쓴다. AI 도구는 Smart Prompt(글로 지시해 격자 만들기), Fix(맞춤법·약어 펼치기), ElevenLabs 합성 목소리 세 가지다.
2) 날짜: 누리집 저작권 표시 2026, 기능별 출시일 표시 없음.
3) 출처: https://smartboxaac.com/ai-tools-in-grid/ , https://smartboxaac.com/ai-ethics-statement/ , https://smartboxaac.com/try-grid/
4) 같은 점: AAC 화면 안에서 문자·메신저·기기 조작을 실제로 한다.
5) 다른 점: 사용자가 기능 화면을 하나씩 직접 조작한다. 카드 조합의 뜻 추측, 여러 기능 엮기가 없다. AI는 격자 만들기와 글 고치기에 한정된다. 업체 AI 윤리 문서에 "The person using AAC is always in control of what is spoken"이라고 적어, LLM이 대신 말을 만드는 쪽을 스스로 경계한다.
6) 확인 방법: AI 도구·AI 윤리 페이지는 본문 확인, 업체 주장. 문자·WhatsApp·환경 제어 기능은 검색 요약만(업체·판매처 페이지).

### 마. 지적장애인의 그림 표현을 사람과 LLM이 읽는 연구 (CHIIR 2024)

1) 무엇을 하나: Hajizadeh Saffar 외, "Human and Large Language Model Intent Detection in Image-Based Self-Expression of People with Intellectual Disability". 지적장애인이 대화에서 일반 사진으로 뜻을 나타낼 때 사람과 GPT-4가 의도를 어떻게 읽는지 비교했다. LLM이 여러 종류의 모호함을 잡아내는 가능성을 보였고, 의도를 되묻는 설계 전략을 제안했다. 상황·개인·이력 맥락이 의도 이해에 중요하다고 했다.
2) 날짜: 2024-03-10, CHIIR '24(셰필드), 199~208쪽.
3) 출처: https://api.crossref.org/works/10.1145%2F3627508.3638347 (DOI 10.1145/3627508.3638347)
4) 같은 점: 그림 입력에서 LLM으로 의도를 추측하고, 되묻기가 필요하다고 봄.
5) 다른 점: 앱 기능 실행이 없는 연구 단계. 입력이 정해진 AAC 카드가 아니라 일반 사진.
6) 확인 방법: 제목·저자·날짜는 Crossref 본문 확인. 초록 내용은 검색 요약만(AMiner·ACM 페이지는 열지 못함).

### 바. AACessTalk (CHI 2025)

1) 무엇을 하나: 말이 거의 없는 자폐 아동과 부모의 대화에서 LLM이 부모에게 실시간 안내를 주고, 아동에게 맥락에 맞는 어휘 카드를 추천한다. 11쌍을 2주 동안 배치해 대화와 주고받기가 늘었고 아동의 주도권이 커졌다고 보고했다. 국내 연구진 연구(검색 요약 기준).
2) 날짜: arXiv 첫 제출 2024-09-15, CHI '25 수록.
3) 출처: https://arxiv.org/abs/2409.09641
4) 같은 점: 카드와 LLM, 맥락 사용, 당사자 주도권을 중요하게 봄.
5) 다른 점: 대화 지원만 하고 앱 기능 실행이 없다.
6) 확인 방법: arXiv 초록 본문 확인.

### 사. 애플 Assistive Access

1) 무엇을 하나: 인지 장애인을 위해 카메라·사진·음악·통화·메시지를 핵심 기능만 남긴 큰 그림 격자 화면으로 바꾼다. 메시지에 이모지만 있는 자판과 영상 메시지가 있다.
2) 날짜: 2023-05-16 발표(그해 하반기 제공 예고).
3) 출처: https://www.apple.com/newsroom/2023/05/apple-previews-live-speech-personal-voice-and-more-new-accessibility-features/
4) 같은 점: 그림 위주 화면으로 문자·통화 같은 실제 기능을 쓴다.
5) 다른 점: 앱을 단순하게 만들 뿐 사용자가 앱을 직접 골라 조작한다. 뜻 추측, 기능 엮기, AI가 없다.
6) 확인 방법: 애플 뉴스룸 본문 확인.

### 아. 휴대폰 LLM 에이전트와 앱 기능 형식 (참고용)

1) 무엇을 하나: AppAgent(CHI 2025), AppAgentX(arXiv 2025) 같은 휴대폰 에이전트, 안드로이드 AppFunctions, 애플 App Intents, MCP는 자연어 지시로 여러 앱 기능을 엮어 실행한다.
2) 출처: https://dl.acm.org/doi/10.1145/3706598.3713600 , https://arxiv.org/html/2503.02268v1
3) 같은 점: 여러 앱 기능을 엮어 실제로 실행한다.
4) 다른 점: 입력이 글이나 말이다. AAC 그림 입력과 연결한 사례는 찾지 못했다.
5) 확인 방법: 검색 요약만. 팀이 이미 아는 구조라 자세히 보지 않았다.

---

## 2. 관점별로 찾은 것

### 가. 처음 조사 (일반 검색)

1) "그림 기호 입력 → LLM 에이전트 → 문자·버스 조회 실행"을 한꺼번에 가진 자료는 찾지 못함(검색은 정상, 결과 안에 없음).
2) 걸린 것은 휴대폰 에이전트 논문들(AppAgent, AppAgentX, 휴대폰 에이전트 보안 연구)과 SpeakFaster뿐이었다.

### 나. 상용 제품·스타트업

1) 나의AAC: 상징 1만여 개(KAAC 상징, 커뮤니상징, NC 상징), AI 합성음, 상황판 공유, 상징 사용 통계(앱스토어 설명, 검색 요약만). 문자 보내기 같은 다른 앱 기능 실행은 찾지 못함.
2) 스마트 AAC, 키즈 AAC: 이번 검색 결과에 걸리지 않아 찾지 못함.
3) Proloquo2Go: 화면 나누기로 다른 앱(구글 지도 등)을 함께 여는 정도가 기능 비교 자료에 나옴(검색 요약만). Alexa·Siri 연동은 찾지 못함.
4) TD Snap: 1절 가 참고. 애플 단축어로 문자 보내기, 구글 어시스턴트 버튼.
5) Grid 3: 1절 라 참고. 문자·이메일·SNS·환경 제어, AI는 격자 만들기와 글 고치기.
6) Cboard(오픈소스): AI 낱말 예측·문장 만들기, Cbuilder라는 AI 판 생성기(Global Symbols 2025-08-28 글, 본문 확인). 앱 기능 실행은 찾지 못함.
7) Avaz, Lingraphica: 기능 정보가 검색에 걸리지 않아 찾지 못함.
8) AI를 내세우는 AAC 앱 전반(Global Symbols 2025-08-28 정리, 본문 확인, https://globalsymbols.com/news/2025-08-28-catching-up-with-news-about-ai-in-aac-apps?locale=en)
- 대부분 낱말 예측·문장 만들기: Cboard, Alek, Spoken, AI Communicator, SmartPredict
- 판·기호 만들기: Easy AAC, SymboTalk(ChatGPT 연동), Click AAC, QuickPic AAC, Cboard Cbuilder
- 다른 앱 기능을 대신 실행하는 앱은 이 정리에 없다.
9) 만든 문장을 다른 앱으로 넘기기: 여러 iOS AAC 앱이 공유 기능으로 메시지·메일 앱에 문장을 넘긴다는 안내 자료, WhatsApp·메시지 연동 AAC 메시징을 내세우는 Ner Chat(검색 요약만, 업체 주장). 사람이 직접 넘기는 방식이다.
10) Speech AAC(2026, 해외 개인 개발사): 기호 버튼으로 문장을 만들어 읽기, 다음 낱말 제안, 복약 알림(앱스토어 본문 확인). 실행 기능 없음.
11) 생성형 AI AAC 앱이 사람 대신 예약·주문·문자를 하는 사례: 따로 검색했으나 찾지 못함.
12) AAC와 스마트홈 음성 비서: 장애인 7명이 Alexa로 스마트홈을 쓴 연구에서 음성 인식 정확도 평균 76.03%, 말 장애가 있는 2명은 매우 낮았다(arXiv 2311.13223, 검색 요약만). 음성 비서는 AAC 사용자에게 그대로는 막혀 있다는 근거.
13) 애플 Assistive Access: 1절 사 참고.
14) 구글 Look to Speak, Project Relate, 삼성 접근성 기능: 검색 횟수 때문에 따로 검색하지 않음. Look to Speak는 눈짓으로 미리 적어 둔 문장을 골라 읽어 주는 앱으로 알려져 있으나 이번에 확인하지 않았다.

### 다. 연구·오픈소스

1) SpeakFaster(구글, Nature Communications 2024-11-01, 본문 확인, https://pmc.ncbi.nlm.nih.gov/articles/PMC11530652/): 약어로 입력하면 LLM이 문장을 만든다. 모의 실험에서 운동 동작을 기존 예측 자판보다 57% 더 줄였고, 눈짓 입력 ALS 사용자 2명에게서 입력 속도가 29~60% 올랐다. 출력은 음성 읽기뿐이다.
2) Valencia 외, "The less I type, the better"(CHI 2023, 초록 본문 확인, https://research.google/pubs/the-less-i-type-the-better-how-ai-language-models-can-enhance-or-impede-communication-for-aac-users/): AAC 사용자 12명이 LLM 제안 문장을 써 봤다. 시간과 힘을 아껴 주지만 자기 말투가 담겨야 한다고 했다. 직접 쓰던 사람이 AI 문장을 고르는 사람으로 바뀔 수 있다고 경고했다.
3) Weinberg 외, AAC 유머 연구(CHI 2025, arXiv 2410.16634, 검색 요약만): 때를 놓치면 안 되는 상황에서는 AAC 사용자가 주도권을 일부 내주고 속도를 택하기도 한다.
4) CHIIR 2024 지적장애인 그림 표현 의도 추측: 1절 마 참고.
5) AACessTalk(CHI 2025): 1절 바 참고.
6) FRAAC(arXiv 2611.20094, 2026-11-15, 초록 본문 확인): 최신 멀티모달 LLM도 그림 기호 열을 믿을 만하게 해석·생성하지 못한다고 보고했다. 프랑스어 그림 기호-문장 쌍 140만 개를 합성해 만들었다. 카드 순서로 뜻을 추측하는 부분의 기술 위험을 보여 준다.
7) GenAAC(KAIST, 검색 요약만): 생성형 AI로 AAC 기호를 그때그때 만든다.
8) 국내 학위논문 "대규모 언어 모델과 QLoRA 미세 조정 기반 보완대체의사소통 상징 시퀀스의 한국어 문장 변환"(성신여대 저장소, 검색 결과 제목만): 상징 열을 한국어 문장으로 바꾸는 연구. 실행 없음.
9) "Interactive Intent-Based Image Recommendations for Assistive Communication"(ACM, DOI 10.1145/3800645.3813056): 의도 기반 그림 추천의 반복 사용자 연구. ACM 페이지가 403으로 막혀 검색 요약만.
10) "Designing a LLM-Enhanced Storytelling AAC Tool for Children with Complex Communication Needs"(ACM, DOI 10.1145/3794786.3830764, 검색 요약만): 아동이 고른 ARASAAC 그림을 에이전트형 생성 AI가 여러 쪽 이야기로 만든다. 실행 없음.
11) PicTalky(2021, 검색 요약만): 글을 그림 기호로 바꿔 주는 발달장애 아동용 AAC.
12) Speak Ease(arXiv 2503.17479, 검색 요약만): 음성 인식, LLM 문장 생성, 개인 음성 합성을 묶은 AAC 앱 연구.
13) KWickChat: 이번에 따로 검색하지 않음.
14) AAC·지적장애인의 스마트폰 사용 연구(검색 요약만)
- UCL 연구: 두 나라 지적장애인 모두 사용성 문제와 요금 관리를 장벽으로 꼽았고, 사용이 "할 수 있게 함과 통제 사이의 긴장"으로 정리됐다. 돌보는 사람이 취약성을 걱정해 사용을 막는 경우도 보고됐다.
- 호주 NSW 지적장애 성인 32명 면담: 길 찾기를 포함해 여러 용도로 앱을 쓰지만 접근 제한과 사용 어려움이 있었다.
- Mechling(2011) 인용: 지적장애 성인의 휴대폰 사용 27.7%(오래된 자료).
- 문자·대중교통·결제 앱을 콕 집은 AAC 사용자 연구는 찾지 못함.
15) 그림 기호 입력으로 에이전트(도구 호출)를 부리는 연구: 두 번 검색('function calling', 'tool use', 'agentic' 포함)했으나 찾지 못함.
16) 오픈소스·MCP
- willwade/aac-mcp(GitHub, 2025-07 생성, 2025-11 갱신, 저장소 파일 목록 본문 확인): AAC 판 파일 변환·처리 도구를 MCP로 내놓는다. 판을 만드는 사람용이며, 사용자가 앱 기능을 실행하는 도구는 아니다.
- Project YUAN(MCP 목록 사이트 등록): 학습자용 AAC 시스템으로 소개되나 도구 목록이 비공개라 무엇을 하는지 확인 못 함.

### 라. 빅테크·표준·특허

1) 애플: Assistive Access(2023). 2026-05 접근성 발표는 음성 제어의 자연어 이해 등을 다루며 AAC·App Intents 연결 언급은 없다(검색 요약만). AAC와 App Intents를 직접 이은 공식 사례는 찾지 못했다. 다만 TD Snap이 애플 단축어를 부르는 것이 사실상 "AAC 버튼 → 애플 앱 동작"의 가장 가까운 예다.
2) 구글: SpeakFaster(연구), TD Snap의 구글 어시스턴트 연동(업체 쪽). AppFunctions와 AAC를 이은 사례는 찾지 못함.
3) 마이크로소프트: 따로 검색하지 않음.
4) MCP: 다 16) 참고. AAC 사용자가 MCP 도구로 일상 기능을 실행하는 사례는 찾지 못함.
5) 특허 (구글 특허 검색 2회, 결과 11건·27건을 제목으로 훑고 가까운 3건은 본문 확인)
- 스피치와이즈 4건(1절 나): 카드 순서+LLM+맥락 → 발화. 본문 확인(미국 건).
- KR102873586B1(1절 다): AAC 아이콘+생성형 AI+교통 안내+보호자 단말. 본문 확인.
- WO2025264476A1(개인 출원, 우선일 2024-06-17): 제안 낱말을 줄로 늘어놓는 AAC 입력 화면, LLM 예측을 낱말 사전으로 묶어 씀. 다른 앱 실행·보호자 확인 없음. 본문 앞부분 확인(청구항은 잘려 못 봄).
- 제목만 본 것: US10747315B2 "Communication and control system and method"(Technology Against ALS, 2013), JP7149492B2 근전도 AAC의 상황 맞춤 화면(Control Bionics, 2017), US12361951B2 "Tool for assisting people with speech disorder"(Cerner, 2018), US20250273089A1 의사소통 기술을 키우는 대화형 챗봇(IBM, 2024).
- 가상 비서로 집안 기기를 다루는 특허(애플 US10354011B2, 구글 US12067990B2)는 AAC·그림 입력 언급이 없다(검색 요약만).
- "AAC 카드 조합 → LLM 추측 → 앱 기능 실행 → 그림 확인 → 보호자 승인"을 함께 청구한 특허는 찾지 못함.

---

## 3. 요소 표

표시: ○ 있음, △ 일부·조건부, × 찾은 자료 안에서 없음, ? 확인 안 함

| 사례 | A 그림 카드 입력 | B 카드 순서·조합으로 뜻 추측(LLM) | C 시간·위치 같은 상황 정보 | D 다른 앱 기능 실제 실행 | E 여러 기능 엮기 | F 그림으로 된 실행 전 확인 | G 돈 나가는 기능은 보호자 확인 | H 표준 기능 형식(App Intents·AppFunctions·MCP) |
|---|---|---|---|---|---|---|---|---|
| TD Snap 단축어·어시스턴트 버튼 | ○ | × | × | ○ | △ 도우미가 단축어에 미리 엮으면 | × 글자 확인만 | × | △ 애플 단축어 |
| 스피치와이즈 특허 | ○ | ○ | △ 앞선 대화 위주 | × | × | △ 후보 발화 고르기(글자) | × | × |
| KR102873586B1 | ○ 말 전달용 | × | ○ 위치·보호자 거리 | △ 경로 안내·보호자 알림 | △ AI 비서 | × | × 보호자는 지켜보기만 | × |
| Grid 3 | ○ | × | × | ○ 문자·메일·WhatsApp·환경 제어 | × | × | × | × |
| CHIIR 2024 연구 | ○ 사진 | ○ GPT-4 | △ 맥락 필요성 제시 | × | × | △ 되묻기 설계 제안 | × | × |
| AACessTalk | ○ | △ 카드 추천 | △ 대화 맥락 | × | × | × | × | × |
| 애플 Assistive Access | △ 그림 격자·이모지 자판 | × | × | ○ 직접 조작 | × | × | × | × |
| FRAAC | ○ | ○ 그림 열 → 글 | × | × | × | × | × | × |
| SpeakFaster | × 약어 글자 | △ 약어 → 문장 | △ 대화 맥락 | × | × | × | × | × |
| 휴대폰 LLM 에이전트·앱 기능 형식 | × | × 글 입력 | ? | ○ | ○ | ? | ? | ○ |
| 이 아이디어 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |

표에서 읽히는 것
1) A·B는 스피치와이즈 특허가, A·D는 TD Snap과 Grid 3가, D·E·H는 일반 에이전트가 이미 가진다.
2) F(그림으로 된 실행 전 확인)와 G(돈 나가는 기능의 보호자 확인)를 AAC 맥락에서 가진 사례는 찾지 못했다.
3) B와 D를 한 흐름으로 잇는 사례(카드 조합의 뜻을 추측한 결과가 곧 앱 기능 실행이 되는 것)도 찾지 못했다.

---

## 4. 필요 근거와 반대 근거

### 가. 필요 근거

1) 국내 인구
- 2021년 발달장애인 실태조사(보건복지부): 등록 발달장애인 25만 2천 명(지적 21만 9천, 자폐성 3만 2천). 의사소통이 거의 불가능한 비율 18.4%(지적 17.1%, 자폐성 27.5%). 모든 일상생활에서 도움이 필요한 비율 22.5%. 출처: 코메디닷컴 2022-09-06 기사(본문 확인, https://kormedi.com/1417996/). 실태조사 원문은 열지 못함.
- 위 숫자로 계산하면 의사소통이 거의 불가능한 발달장애인은 약 4만 6천 명(25.2만 × 18.4%, 2021년 기준, 직접 계산). 뇌병변·언어장애 중 AAC가 필요한 사람은 빠진 값이다.
- 2025년 말 등록장애인 262만 7761명(인구의 5.1%), 지적장애 9.0%, 뇌병변장애 8.9%. 출처: 데일리메디 2026-04-19, 보건복지부 2025년도 등록장애인 현황(본문 확인, https://dailymedi.com/news/news_view.php?wr_id=935759). 비율로 계산하면 지적장애 약 23만 6천 명, 뇌병변 약 23만 4천 명(직접 계산). 2025년 자폐성장애 수는 찾지 못함.
- 장애아동 중 지적장애 42.6%, 자폐성 34.0%, 뇌병변 9.2%(한국장애인개발원 자료 인용 기사, 검색 요약만).
2) 국외 인구
- 미국 약 500만 명, 세계 9,700만 명이 AAC로 도움을 받을 수 있다(Beukelman & Light, 2020, AAC 교과서 5판 머리말·1장, 출판사 발췌 PDF 본문 확인, https://brookespublishing.com/wp-content/uploads/2020/02/Beukelman-Excerpt-wTOC.pdf).
- 영국 인구의 0.5%가 AAC 필요(Creer 외 2016), 미국인 1.3%가 말로 일상 의사소통을 못 함(Beukelman & Mirenda 2013). 둘 다 검색 요약만.
3) 국내 제도
- 발달장애인법 제3조 ②: 발달장애인은 자신에게 영향을 미치는 일을 이해하고 의사를 표현하도록 필요한 도움을 받을 권리가 있다. 제10조(의사소통지원) ②: 교육부장관은 의사소통도구를 개발하고 의사소통지원 전문인력을 양성해야 한다. 2014년 제정본 조문 기준(위키문헌 본문 확인), 현행 개정 여부는 확인하지 않음.
- 정보통신보조기기 보급사업: 의사소통보조기기가 보급 품목에 있다(서울시 2026년 공지, 신청 2026-05-07~06-23, 검색 요약만). 제품 가격의 80%를 정부가 지원(군산시 2023 계획서, 검색 요약만).
- 공급이 모자람: 2022년 정보통신보조기기 신청자 1만 4010명 중 33.8%(4739명)만 지원 예정(서울신문 2022-09-27, 본문 확인).
- AAC 보조기기의 공적급여 품목이 제한적이라는 논문 지적(재활복지공학회지, 검색 요약만).
- 제도는 기기 보급과 말하기 지원에 맞춰져 있고, 문자·교통·결제 같은 휴대폰 일상 기능 사용을 돕는 제도는 찾지 못했다.
4) 휴대폰 일상 기능의 어려움
- 음성 비서는 말 장애가 있으면 인식이 매우 낮다(Alexa 연구, 검색 요약만). AAC 사용자가 "말로 시키는" 기존 비서를 쓰기 어렵다는 근거다.
- 여러 단계를 차례로 하는 일(실행 기능, 순서 정하기)이 인지 장애인의 터치 화면 사용 장벽으로 꼽힌다(W3C 인용 연구, 검색 요약만). 앱 여러 개를 오가는 일이 어렵다는 근거로 쓸 수 있다.
- 사용성, 요금 관리, 돌보는 사람의 제한(UCL 연구, 검색 요약만).

### 나. 반대 근거

1) 그만두는 비율
- "AAC 시스템 5개 중 3개까지 1년 안에 선반에 방치될 수 있다"(MedBridge 블로그, 언어치료사 작성, 2022-03-23, 본문 확인). 블로그가 인용한 원 논문은 확인하지 못했다.
- 같은 자료와 다른 연구들은 훈련·지원 부족, 학교가 바뀌는 시기 같은 전환기, 보호자가 사용법을 익히지 못하는 것을 원인으로 꼽는다(검색 요약 포함). 새 기능을 얹어도 보호자 교육 부담이 늘면 그만둘 위험이 커진다.
2) LLM이 당사자의 말을 대신 만드는 문제(자기결정권)
- Valencia 외(CHI 2023): 사용자는 AI 문장에 자기 말투가 담기길 원하고, 직접 쓰는 사람에서 AI 문장을 고르는 사람으로 바뀔 위험이 있다.
- 스마트박스 AI 윤리 문서: "The person using AAC is always in control of what is spoken." 업계가 스스로 "AI가 대신 말하지 않는다"를 원칙으로 둔다.
- 이 아이디어는 말을 대신 만드는 데서 그치지 않고 문자 발송 같은 행동까지 대신한다. 엄마는 받은 문자를 당사자의 말로 받아들이므로, 추측이 틀리면 피해가 더 크다.
- 기술 위험: 최신 멀티모달 LLM도 그림 기호 열을 믿을 만하게 해석하지 못한다(FRAAC, 2026-11). 의도 이해에는 상황·개인·이력 맥락이 필요하다(CHIIR 2024).
- 반대쪽 근거도 있다: 때가 중요하면 AAC 사용자가 주도권을 일부 내주고 속도를 택한다(CHI 2025 유머 연구, 검색 요약만).
3) 보호자가 이미 대신 해 준다는 시각
- 2021년 조사에서 주 돌봄자는 부모가 78.6%, 모든 일상생활에서 도움이 필요한 사람이 22.5%다. 이런 사람에게는 보호자가 문자·교통·결제를 대신 하는 것이 현실이다.
- 의사소통이 거의 불가능한 18.4%에게는 카드 2~3장을 조합하는 것 자체가 어려울 수 있다. 실제 대상은 "카드 몇 장을 순서대로 고를 수 있고 혼자 이동도 하는 사람"으로 좁아진다. 이 대상 규모를 보여 주는 국내 통계는 찾지 못했다.
- 돌보는 사람이 취약성을 걱정해 휴대폰 사용을 막는 경우가 보고된다(UCL 연구). 돈·연락 기능을 열어 주는 설계에 보호자가 반대할 수 있다.
4) 다른 방법으로 대신할 수 있다는 시각
- 도우미가 TD Snap 방식으로 "엄마에게 집에 간다고 보내기" 버튼을 미리 만들어 두면 LLM 없이 같은 일을 안전하게 한다. 이 아이디어가 이기려면 "조합이 많아져 버튼을 다 미리 만들 수 없는 경우"를 보여 줘야 한다.
- 범용 AI 채팅(문자·지도가 연결된 휴대폰 비서 포함)에 "버스, 집, 엄마, 현재 위치"를 글로 넣으면 비슷한 추측이 나올 가능성이 크다(이번 조사에서 직접 시험하지 않음). 채점의 "한두 문장 지시로 같은 결과" 감점에 걸릴 수 있으므로, 차이는 추측 자체가 아니라 "글을 못 쓰는 사람의 입력 방식, 그림 확인, 위험 등급별 승인"에 두어야 한다.

---

## 5. 남는 차이를 한 문장으로 쓴 후보

1) "AAC 버튼에 동작을 하나씩 미리 묶어 두는 방식(TD Snap)과 달리, 카드 몇 장의 순서와 그때의 시간·위치로 LLM이 여러 앱 기능의 묶음을 골라 그림으로 되물은 뒤 실행한다."
- 가장 가까운 것: TD Snap(실행) + 스피치와이즈 특허(추측). 두 개를 합친 모양이라 "분명한 차이 하나"로 3점 근처.
2) "LLM이 당사자의 말을 대신 만들지 않도록, 추측한 뜻은 실행 전에 그림으로 되묻고, 연락·돈처럼 위험한 기능은 앱 기능 형식에 붙인 위험 등급에 따라 보호자 확인으로 넘긴다."
- 가장 가까운 것: 스마트박스 AI 윤리 원칙(원칙만 있고 실행 장치는 아님), 일반 에이전트의 실행 전 확인. AAC 맥락에서 그림 확인과 보호자 승인을 기능 단위로 강제한 사례는 찾지 못했다. 다만 "확인 후 실행"은 에이전트 일반에서 흔한 안전 장치라 차이가 약하게 보일 수 있다.
3) (변형, 이번 조사 범위 밖) "앱이 기능을 내놓을 때 그 기능의 그림 카드도 함께 내놓아, 어떤 앱이든 AAC 카드판에 기능 카드로 바로 꽂힌다."
- 이번 조사에서 같은 것은 찾지 못했지만 이 방향으로는 따로 검색하지 않았다. 채택하려면 추가 확인이 필요하다.

5점 기준("비슷한 것을 찾기 어려움")을 넘는 차이는 찾지 못했다. 세 후보 모두 3점 근처로 본다.

---

## 6. 2명이 4주 안에 만들 범위와 시연 장면

### 가. 범위

1) 화면(웹, 태블릿 크기): 카드 30장 안팎(사람: 엄마·아빠·선생님 / 장소: 집·학교·병원·편의점 / 탈것: 버스·택시 / 행동: 가다·사다·먹다·도와줘 / 물건 몇 개). 그림은 공개 기호 모음(예: ARASAAC, 비상업 조건의 라이선스는 다시 확인) 또는 단순 아이콘.
2) 기능 도구(MCP 서버 하나, 파이썬)
- 버스 도착 조회: 공공데이터포털 버스도착정보 API(실제 값)
- 문자 보내기: 시연용 실제 발송 경로 하나(SMS 발송 API 또는 메신저 봇 중 쉬운 것)
- 현재 위치·시각: 브라우저 위치 또는 고정값
- 보호자 승인 요청: 보호자 폰의 웹 화면에 [예] [아니요]
- 결제: 모의(실제 돈은 다루지 않음)
3) 위험 등급: 도구마다 조회 / 연락 / 돈 등급을 붙이고, 등급별 확인 규칙을 LLM 바깥 코드에서 강제한다(LLM이 확인을 건너뛰지 못하게).
4) LLM 단계: 카드 열 + 시각 + 위치 + 최근 사용 기록을 넣고, 도구 호출 계획 후보 2~3개를 받는다. 첫 후보를 그림 확인 화면으로 보여 주고 [예] [아니요] [다른 뜻].
5) 그림 확인 화면: 결과를 다시 카드 그림으로 그림(버스 그림 + 302 + 시계 7분 / 엄마 그림 + 말풍선 "버스 타고 집에 가요"), 소리로도 읽어 줌. 보낼 문장은 카드에 있는 낱말만으로 짧게 만들고, 카드에 없는 내용을 덧붙이지 않게 한다.
6) 평가(당사자 시험 없이 할 수 있는 것)
- 팀이 만든 카드 열 시나리오 30개(당사자 자료가 아님을 밝힘)
- 첫 후보 정답률, 되묻기 횟수, LLM이 카드에 없는 내용을 지어낸 비율
- 비교군: 카드를 문장으로 읽어 주기만 하는 기존 방식, 범용 채팅에 카드 이름만 글로 넣은 경우
- 실제 발달장애인 대상 시험은 기관 윤리 심의 없이 하지 않는다.
7) 주차
- 1주: 카드판, 도구 3개(버스, 문자, 위치)
- 2주: LLM 연결, 그림 확인 화면
- 3주: 위험 등급, 보호자 승인 화면, 기록
- 4주: 시나리오 평가, 발표 준비

### 나. 시연 장면

노트북(사용자 카드판)과 폰 1대(엄마 겸 보호자 폰)를 준비한다. 사용자 역할 팀원이 [버스] [집] [엄마]를 누른다. 화면이 "버스 그림 302, 시계 7분 / 엄마 그림, 말풍선 '버스 타고 집에 가요' 보낼까요? [예] [아니요]"를 보여 주고 소리로 읽는다. [예]를 누르면 엄마 폰에 실제 문자가 오고, 카드판에는 실제 버스 API에서 받은 도착 시간이 뜬다. 시간이 남으면 이어서 [과자] [사다]를 눌러, 결제 확인이 사용자 화면에서 끝나지 않고 보호자 폰의 승인 요청으로 넘어가는 것을 보여 준다.

---

## 7. 쓴 검색어 목록

### 가. 웹 검색 (23회, 요청한 12회 안팎보다 많음. 앞쪽 검색 상당수가 빈손이라 늘렸다)

1) AAC symbol pictogram input LLM agent performs smartphone actions send message bus arrival
2) Grid 3 Smartbox AAC send SMS WhatsApp phone calls environment control features
3) large language model AAC CHI ASSETS 2024 2025 symbol-based augmentative communication LLM
4) TD Snap Proloquo2Go Alexa Siri Shortcuts smart home control AAC app button action
5) 나의 AAC 스마트 AAC 키즈 AAC 앱 기능 문자 보내기 의사소통 앱
6) pictogram AAC LLM intent recognition execute tasks agent "smart home" OR "assistant" people with intellectual disability study
7) "Human and Large Language Model Intent Detection in Image-Based Self-Expression of People with Intellectual Disability"
8) patent augmentative communication symbol selection natural language processing generate command execute third-party application smart device
9) Apple Assistive Access AAC App Intents OR Google AppFunctions accessibility AAC users agent 2025 2026
10) AI-powered AAC app startup generative AI symbols "AAC" agent books rides orders sends texts on behalf of user 2025 2026
11) 2025 등록 발달장애인 수 지적장애 자폐성장애 통계 보건복지부 의사소통 지원 AAC 필요 인구
12) AAC device abandonment rate percent study; LLM AAC autonomy authorship concerns "speaking for" users Valencia CHI
13) "Less is More" Valencia CHI 2023 AAC large language model agency authorship augmented communication
14) 발달장애인 권리보장 및 지원에 관한 법률 의사소통 지원 조항 보완대체의사소통 보조기기 교부 의사소통 보조기기 품목
15) people with intellectual disability smartphone use barriers texting public transport apps study; AAC users mainstream smartphone apps difficulties
16) "TD Snap" "Shortcuts" button run iPadOS shortcut send text message support article
17) AAC pictogram "function calling" OR "tool use" OR "agentic" LLM assistive communication intellectual disability arXiv 2025 2026
18) 2025년 등록장애인 현황 지적장애 자폐성장애 명 보건복지부 2026년 4월 발표
19) 정보통신보조기기 보급사업 의사소통 보조기기 AAC 지원 80% 발달장애인 보조기기 교부 의사소통
20) patent speech generating device symbol selection send command to virtual assistant smart home Tobii Dynavox OR "augmentative" "virtual assistant" patent
21) 스피치와이즈 AAC 앱 카드 LLM 발달장애 의사소통
22) "Model Context Protocol" OR "MCP server" AAC augmentative alternative communication symbols agent accessibility
23) estimated number of people worldwide who need AAC complex communication needs percent of population Beukelman Light

### 나. 구글 특허 검색 (2회)

1) ("augmentative and alternative communication") (symbol OR pictogram) ("large language model"), 우선일 2026-11-27 이전 → 11건
2) (augmentative communication) (symbol OR pictogram OR icon) ("intent") ("application programming interface" OR "smart home" OR "text message"), 우선일 2015-01-01 이후 → 27건

### 다. 열어 본 페이지와 결과

1) 본문 확인: TD Snap 앱스토어, Global Symbols AI 정리, 스마트박스 AI 도구·AI 윤리·체험 페이지, SpeakFaster(PMC), Valencia 외(구글 리서치), FRAAC(arXiv), AACessTalk(arXiv), CHIIR 2024 서지(Crossref), 애플 Assistive Access 뉴스룸, 특허 US20260094609A1·KR102873586B1(영문·국문)·WO2025264476A1, Speech AAC 앱스토어, willwade/aac-mcp 저장소, Project YUAN 목록, 코메디닷컴 2022-09-06, 데일리메디 2026-04-19, 서울신문 2022-09-27, 위키문헌 발달장애인법, MedBridge 2022-03-23, Beukelman & Light 발췌 PDF
2) 접속 실패: 토비 다이나복스 누리집 3곳(연결 거부), ACM 디지털 도서관 2곳(403), AMiner(내용 없음)
