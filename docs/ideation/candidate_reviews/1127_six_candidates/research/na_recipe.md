# 앱이 달라도 그대로 도는 기능 레시피: 비슷한 사례와 근거 조사

- 조사일: 2026-11-27
- 대상 아이디어: 사용자가 말로 엮은 기능 조합(레시피)을 앱 이름이 아니라 기능 뜻("메시지 보내기(받는 사람, 내용)", "버스 도착(정류장)")으로 저장하고, 다른 사람·다른 폰·다른 LLM으로 옮기면 받는 쪽에 깔린 앱 기능에 맞게 다시 연결해 돌리며, 연결이 안 되는 칸만 따로 표시한다.
- 표시 약속
  - 본문 확인: 페이지를 직접 열어 해당 문장을 확인함
  - 검색 요약만: 검색 결과 요약으로만 봄(본문 열기 실패 또는 열지 않음)
  - 업체 문서: 회사가 자기 제품을 설명한 문서(기능 동작 설명으로만 씀)
  - 배경지식: 이번 검색으로 확인하지 않은 일반 지식. 판단 근거로 쓰지 않음

## 1. 가장 가까운 것 (가까운 순)

### 가. EUPont와 그 후속 연구(Politecnico di Torino, Vrije Universiteit Brussel)

1) 무엇을 하나: IoT·웹 서비스 자동화 규칙(IFTTT 같은 "이러면 저렇게")을 특정 기기·서비스 이름이 아니라 상위 의미(예: "사람이 있는지 감지", "방을 데움")로 적고, 그 동작을 할 수 있는 아무 기기·서비스로 실행한다. 후속 연구는 IFTTT 같은 플랫폼 전용 규칙을 자연어 처리로 상위 의미 규칙으로 바꿔, 다른 플랫폼과 기기에서 쓰게 한다.
2) 날짜: EUPont 학술지 논문 2019년 5월(International Journal of Human-Computer Studies 125호), 후속 연구(Attoh, Signer) 2023-10-23
3) 출처
   - EUPont: https://iris.polito.it/retrieve/handle/11583/2720712/221644 (403으로 열기 실패)
   - 후속: https://arxiv.org/abs/2310.15024
4) 같은 점: 기능 뜻으로 저장, 받는 환경에서 그 뜻을 할 수 있는 기기·서비스로 실행. 이번 아이디어의 핵심 문장과 거의 같다. EUPont는 IFTTT에 공개 공유된 규칙 290,963개를 자기 표현으로 옮겼다고 한다.
5) 다른 점: 대상이 IoT 기기와 웹 서비스이고 휴대폰 앱 기능 단위(MCP, AppFunctions, App Intents)가 아니다. LLM이 없다. 사람 사이 공유 후 받는 쪽에서 칸별로 "안 되는 칸"을 보여 주는 기능은 확인하지 못했다.
6) 확인 방법
   - EUPont "any device or service able to perform the required action can be used" 문장, 290,963개 숫자: 검색 요약만(원문 PDF 403)
   - 후속 연구 "the rules authored via these platforms are usually tied to the platforms", "apply their rules across different IoT platforms and devices": 본문(초록 페이지) 확인

### 나. Fujitsu Task Computing(태스크 컴퓨팅)

1) 무엇을 하나: 사용자가 주변 기기·웹 서비스를 골라 하나의 작업으로 엮고(OWL-S 의미 기술), 저장해 다시 쓴다. W3C 입장 논문은 "특정 서비스 인스턴스로 엮은 조합은 그 서브네트워크를 벗어나면 못 쓴다. 비슷한 프로젝터가 다른 곳에 있어도 실행 불가가 된다. 대신 '해상도 XGA 이상인 프로젝터 종류의 서비스'처럼 조건으로 저장하면 다른 환경에서도 쓸 수 있다"고 쓴다.
2) 날짜: ISWC 2003 논문, 특허 우선일 2002-12-19(US8561069B2, 2013-10-15 등록), W3C 입장 논문은 페이지에 날짜 없음(규칙 언어 상호운용 워크숍 제출본)
3) 출처
   - https://www.w3.org/2004/12/rules-ws/paper/66
   - https://patents.google.com/patent/US8561069
4) 같은 점: "구체 대상 대신 기능 종류 조건으로 저장해야 다른 곳에서 돈다"는 문제와 해법을 20년 전에 그대로 적었다. 이번 아이디어의 "기능 뜻으로 저장"과 "받는 쪽에서 다시 연결"의 원형이다.
5) 다른 점: 사무실 기기(프로젝터 등) 대상이고, 사람 사이 공유·휴대폰 앱·LLM이 없다. 다시 연결은 제안 수준이며 실제 동작 여부는 확인하지 못했다. 특허 본문에는 "같은 목적에 쓸 수 있는 새 서비스 구현 추가", 실패 시 "작업 재지정" 문장은 있으나 다른 환경에서 자동으로 다시 묶는다는 문장은 앞부분 10만 자 안에서 찾지 못했다.
6) 확인 방법: 입장 논문 본문 확인, 특허 앞부분 본문 확인

### 다. Home Assistant 블루프린트(blueprint)

1) 무엇을 하나: 자동화를 기기 이름 없이 "입력 칸"이 있는 틀로 만들어 공개 게시판·GitHub·주소로 공유한다. 받는 사람이 가져와서 칸을 채우면 자기 집 기기로 돈다. 입력 칸은 도메인(조명, 동작 감지 센서 등)이나 기기 종류로 걸러 보여 줄 수 있다.
2) 날짜: 공식 문서 현재판(블루프린트 기능 도입은 2020년 12월로 알고 있으나 배경지식)
3) 출처: https://www.home-assistant.io/docs/automation/using_blueprints/ , https://www.home-assistant.io/docs/blueprint/schema
4) 같은 점: 사람 사이 공유, 받는 쪽 기기로 다시 묶기, 칸을 기능 종류로 거르기. 공유 생태계가 실제로 크게 돌아간다(공식 교환 게시판).
5) 다른 점: 다시 묶기가 자동이 아니다. 문서는 "Fill in the fields of the blueprint"라고만 하며 사용자가 손으로 고른다. 맞는 기기가 없을 때 어떻게 되는지는 문서에 없다. 집 기기 대상이고 휴대폰 앱·LLM이 아니다.
6) 확인 방법: 사용법 페이지 본문 확인(손으로 채운다는 점), 도메인·기기 종류 필터는 검색 요약만

### 라. 에이전트 스킬 공개 표준(Agent Skills, agentskills.io)

1) 무엇을 하나: 일 처리 방법을 SKILL.md(이름, 설명, 자연어 본문)로 묶어 폴더째 공유하면, 이 형식을 지원하는 어떤 에이전트(LLM 제품)에서도 쓸 수 있게 한다.
2) 날짜: 2025-12-18 공개 표준으로 발표(검색 요약: docs.rs 문서, Simon Willison 2025-12-19 글)
3) 출처: https://agentskills.io/specification , https://simonwillison.net/2025/Dec/19/agent-skills
4) 같은 점: 말로 된 레시피를 사람 사이에 공유, 다른 LLM에서도 돌기. 본문이 자연어라 "엄마에게 메시지 보내기"처럼 앱 이름 없이 쓰면 받는 쪽 LLM이 실행 중에 자기 도구를 골라 쓴다. 즉 "다른 LLM", "받는 쪽 도구로 다시 연결"이 별도 장치 없이 어느 정도 이미 된다.
5) 다른 점: 기능 뜻을 정해진 어휘로 적는 칸이 없다. 쓸 도구를 적는 allowed-tools는 "Experimental. Support for this field may vary between agent implementations"이고 도구 이름을 그대로 적는다. 환경 요구는 compatibility(자유 글 500자)뿐이다. 그래서 받기 전에 "어느 칸이 안 되는지" 미리 알려 주는 장치가 없고, 실행 중 LLM이 알아서 하다가 조용히 실패할 수 있다.
6) 확인 방법: 규격 페이지 본문 확인, 발표 날짜는 검색 요약만. "30개 이상 에이전트 채택"은 검색 요약만(arXiv 2603.14805)

### 마. 안드로이드 암시적 인텐트(implicit intent)와 구글 "Intent fulfillment" 특허

1) 무엇을 하나: 앱이 "지도 보기", "사진 찍기" 같은 동작과 데이터만 적어 보내면 시스템이 그 기기에 깔린 앱 중 처리할 수 있는 앱으로 연결한다. 처리할 앱이 없으면 앱이 죽으므로 resolveActivity로 미리 확인하라고 문서가 경고한다. 구글 특허는 "깔린 앱 중 아무도 이 의도를 처리 못 하면 서버에 처리 가능한 앱을 물어 설치해 처리"하는 방법이다.
2) 날짜: 인텐트는 안드로이드 초기부터(배경지식), 특허 US8589911B1 출원 2012-07-26, 등록 2013-11-19
3) 출처: https://developer.android.com/guide/components/intents-common , https://patents.google.com/patent/US8589911B1/en
4) 같은 점: 한 동작 단위로는 "기능 뜻 → 받는 기기에 깔린 앱으로 늦게 연결 → 없으면 미리 알기"가 이미 OS 기본 기능이다. 공통 인텐트 목록에 지도(Maps), 이메일, 캘린더 등이 있다.
5) 다른 점: 여러 단계를 엮은 레시피 단위가 아니고, 레시피를 사람 사이에 보내는 개념이 없다. 버스 도착처럼 돌려받는 값이 있는 기능은 인텐트로 거의 다루지 않는다. LLM이 없다.
6) 확인 방법: 개발자 문서 본문 확인, 특허 앞부분 본문 확인

### 바. 애플 App Intents 분야 규격(app schema domains)과 안드로이드 AppFunctions 사전 정의 규격

1) 무엇을 하나
   - 애플: 앱이 자기 기능을 시스템 정의 규격(예: .mail.createDraft)에 맞추면 Siri와 Apple Intelligence가 그 앱 기능을 부를 수 있다. 현재 문서에 주요 분야 13개가 있고, 그중 Messages("messaging app's actions"), Maps("navigation app's actions")가 들어 있다. 대중교통·날씨 분야는 없다.
   - 안드로이드: AppFunctionSchemaDefinition으로 "범주·이름·버전"이 정해진 기능 규격(예: Notes 범주의 findNotes)을 만들고, 에이전트는 AppFunctionSearchSpec으로 schemaCategory, schemaName을 걸어 그 규격을 구현한 앱들을 찾을 수 있다.
2) 날짜: 애플 규격은 WWDC 2024 발표(검색 요약), 현재 문서는 2026년판. 안드로이드 Jetpack appfunctions 1.0.0(출시 날짜는 페이지에서 확인 못 함)
3) 출처: https://developer.apple.com/documentation/appintents/app-schema-domains (JSON판으로 본문 확인), https://developer.android.com/reference/kotlin/androidx/appfunctions/AppFunctionSchemaDefinition , https://developer.android.com/reference/kotlin/androidx/appfunctions/AppFunctionSearchSpec
4) 같은 점: "기능 뜻 어휘"를 플랫폼 회사가 이미 만들고 있고, "이 뜻을 구현한 앱을 이 기기에서 찾기"도 API로 된다. 아이디어의 재료가 대부분 플랫폼에 있다.
5) 다른 점: 두 플랫폼 모두 자기 비서(Siri, Gemini 등)가 그때그때 부르는 구조이고, 사람이 만든 다단계 레시피를 다른 사람 폰으로 옮겨 칸별로 다시 묶는 기능은 찾지 못했다. 애플 단축어(Shortcuts) 공유에서 받는 쪽에 앱이 없을 때 다른 앱으로 바뀌는지는 공식 문서에서 찾지 못했다(개발자 포럼 답변은 "앱이 깔려야 그 앱 동작이 단축어에 보인다"는 정도, 검색 요약만). 애플 규격과 안드로이드 규격 사이를 옮기는 장치도 찾지 못했다.
6) 확인 방법: 애플 분야 목록, 안드로이드 두 API 페이지 본문 확인(업체 문서). 단축어 공유 시 앱 없음 동작은 찾지 못함

### 사. CMU Project Aura

1) 무엇을 하나: 사용자의 작업(task)을 일급 대상으로 모델링하고, 사용자가 다른 컴퓨팅 환경으로 옮겨 가면 그 작업 모델로 새 환경을 다시 구성해 작업을 이어 가게 한다.
2) 날짜: 2002년(WICSA, IFIP)
3) 출처: https://www.cs.cmu.edu/~able/publications/wicsa3-aura , https://www.cs.cmu.edu/~aura/absdir/sg01.htm
4) 같은 점: 작업을 특정 프로그램이 아니라 작업 모델로 들고 다니고, 환경이 바뀌면 거기 있는 자원으로 다시 묶는다.
5) 다른 점: 한 사람이 장소를 옮기는 경우이고 사람 사이 공유가 아니다. LLM, 휴대폰 앱이 아니다.
6) 확인 방법: 초록만 본문 확인("user tasks become first class entities", "use models of user tasks to set up, monitor and adapt computing environments proactively"). "텍스트 편집 같은 추상 서비스를 환경마다 다른 프로그램(공급자)으로 묶는다"는 세부 내용은 본문 PDF를 열지 못해(403, 빈 페이지) 확인하지 못함

### 아. Zapier 템플릿 공유(현재 상용 제품의 일반 모습)

1) 무엇을 하나: 만든 자동화(Zap)를 템플릿으로 공유하면 받는 사람이 "자기 계정을 연결하고 각 단계를 채워" 쓴다. 최근 "guided template"은 받는 사람이 자기 연결을 고르도록 안내한다.
2) 날짜: 현재 도움말(guided template 도입 시점은 확인 못 함)
3) 출처: https://help.zapier.com/hc/en-us/articles/8496292155405 , https://help.zapier.com/hc/en-us/articles/45056869696653-Introducing-guided-templates-for-sharing-Zaps
4) 같은 점: 사람 사이 공유, 받는 사람 환경(계정)으로 다시 묶기.
5) 다른 점: "Zap templates include all steps and their app and app event selections"로 앱은 고정이고 계정만 바뀐다. Gmail을 Outlook으로 바꾸는 식의 앱 바꿔 끼우기는 문서에 없다. 이번 아이디어와의 차이가 가장 분명한 상용 사례다.
6) 확인 방법: 업체 문서 본문 확인

## 2. 관점별로 찾은 것

### 가. 처음 조사(일반 검색)

1) 찾은 것: EUPont 계열(기능 뜻 규칙의 이식), Task Computing(조건으로 저장해야 다른 곳에서 돈다), Home Assistant 블루프린트(공유 후 자기 기기 연결)
2) 못 찾은 것: "LLM이 받는 쪽 폰 앱 기능에 맞춰 레시피를 다시 연결하고 안 되는 칸을 보여 준다"는 제품·공개 프로젝트는 찾지 못함. 넓은 검색어로 한 번 더 찾았을 때도 Mobilerun(LLM으로 안드로이드·iOS 조작, 매크로 재생), Automator(Gemini로 YAML 스크립트 생성) 같은 인접 프로젝트만 나왔고 공유 후 다시 연결 기능은 보이지 않았다(검색 요약만)

### 나. 상용 제품·스타트업

1) 애플 단축어
   - 공유 링크를 받으면 설명이 보이고 "Get Shortcut"으로 추가한다(검색 요약만, 애플 지원 문서)
   - 받는 쪽에 앱이 없을 때 다른 앱으로 바꿔 주는지: 공식 문서에서 찾지 못함
   - iOS 27(2026-06-09 발표, 베타)부터 단축어를 말로 설명하면 Apple Intelligence가 자동으로 만들어 준다(MacRumors 본문 확인). 공유·앱 바꿔 끼우기 언급은 없음
2) Zapier: 공유 시 앱 고정, 계정만 받는 사람 것으로(업체 문서 본문 확인). "share a copy"는 Teams·Enterprise 요금제에서만, 코드 단계나 비공개 앱이 있으면 복사 공유 불가(검색 요약만)
3) 삼성 모드와 루틴: 다른 폰에 루틴을 공유하는 기능과 앱이 없을 때의 동작을 찾지 못함(검색 결과가 오류 문의 글뿐이었음, 검색은 정상 동작)
4) IFTTT 애플릿, n8n·Make 워크플로 공유, GPT 스토어, Claude 아티팩트 공유: 이번에 따로 검색하지 않음. 배경지식으로는 모두 특정 서비스(노드, 모듈, Action API)에 묶여 있어 받는 쪽 앱이 다르면 바꿔 주지 않는 것으로 알고 있으나 확인하지 않았으므로 판단 근거에서 뺌

### 다. 연구·오픈소스

1) 의미 기반 서비스 합성, 늦은 연결
   - Task Computing(OWL-S, 2003~2005): 조건으로 저장해야 다른 환경에서 쓸 수 있다는 제안(본문 확인)
   - EUPont(2019), Attoh·Signer(2023): 상위 의미 규칙을 다른 플랫폼·기기에 적용(초록 본문 확인)
   - Project Aura(2002): 작업 모델로 환경 이동 시 재구성(초록만)
   - OWL-S 일반의 늦은 연결 문헌은 따로 찾지 않음
2) 워크플로 이식성
   - Arazzo(OpenAPI 워크플로 기술) 등은 이번에 찾지 않음
   - schema.org Actions: potentialAction으로 "앞으로 할 수 있는 동작"을 서비스와 떼어 적고, target(EntryPoint)에 웹·안드로이드·iOS 등 여러 실행 경로를 붙일 수 있다. 소비자가 그중 무엇을 고르는지는 문서에 없음(본문 확인, 문서판 V30.1, 2026-09-16)
3) LLM 에이전트의 도구 이식성
   - ToolBeHonest(2024-06-28): "필요한 도구가 없는" 상황을 LLM이 알아채는지 평가. GPT-4o 37.0점, Gemini-1.5-Pro 45.3점(100점 만점), 오류의 주원인은 "풀 수 있는 과제인지 판단"(본문 확인). 안 되는 칸을 LLM에게만 맡기면 틀리기 쉽다는 근거
   - SkillWeaver(2025-04-09): 강한 에이전트가 만든 스킬(API)을 약한 에이전트에 주면 성공률이 오른다, 스킬을 여러 웹 에이전트가 공유 가능(본문 확인). 스킬은 웹사이트별로 만들어짐
   - SkillCraft(arXiv 2603.00718), SkillFlow(2604.17308) 등 2026년 벤치마크: 기존 도구 사용 벤치마크는 도구 묶음과 모델을 고정한다는 지적, 같은 추상 워크플로가 다른 과제로 옮겨 가는지 평가(검색 요약만). 도구 묶음 자체를 바꾸며 같은 워크플로를 돌리는 벤치마크는 찾지 못함
   - SkillsBench(2602.12670): 다듬어진 스킬이 평균 약 16%p 도움, 스스로 만든 스킬은 효과가 작거나 음수(검색 요약만)
4) 에이전트 스킬 표준과 MCP의 이식성
   - Agent Skills: 위 1장 라 참고
   - MCP: 공식 명세는 클라이언트·서버의 기능 협상(capability negotiation)까지만 다루고, 같은 일을 하는 서버를 바꿔 끼우는 규격은 찾지 못함(검색 요약만)
   - 비공식 제안 문서(구글 문서)에 "interface"를 이름·버전이 있는 도구 묶음(예: chat.assistant.v1)으로 정의하고 서버가 구현한 인터페이스를 밝히자는 안이 있음. SEP 번호는 확인 못 함(검색 요약만, https://docs.google.com/document/d/18ueGSeqd2sQEGcaR4spzf1NIxFtmcRFOR3F8dnhyYBc). 이것이 채택되면 MCP 쪽 "기능 뜻 어휘"가 생기는 셈
5) GitHub: 레시피를 기능 뜻으로 저장해 남의 폰에서 다시 묶는 공개 프로젝트는 찾지 못함(검색 1회, GitHub 직접 검색은 안 함)

### 라. 빅테크·표준·특허

1) 애플 App Intents 분야 규격: Messages, Maps 포함 13개 주요 분야, 대중교통·날씨 없음(본문 확인)
2) 안드로이드 AppFunctions: 규격 범주·이름·버전, 규격으로 앱 찾기(본문 확인). 실제로 어떤 범주가 미리 정의돼 있는지 전체 목록은 찾지 못함. 플랫폼판 AppFunctionSchemaMetadata가 API 37에 추가됐다는 검색 결과 제목만 봄
3) schema.org Actions: 위 다 2) 참고
4) MCP 명세: 위 다 4) 참고
5) 특허
   - US8589911B1(구글, 2012 출원): 깔린 앱 중 의도를 처리할 앱이 없으면 서버에 물어 설치(본문 확인)
   - US9335983B2, US20150033219A1: 설치 안 된 앱 중 인텐트를 처리할 수 있는 앱을 보여 주기(검색 요약만)
   - US8561069B2(Fujitsu Task computing): 작업 저장·재사용, 같은 목적의 새 서비스 구현 추가(본문 일부 확인)
   - US10,893,093: 한 기기의 앱 데이터를 다른 OS 기기의 다른 앱으로 옮기며 형식 변환(검색 요약만)
   - "공유된 자동화 레시피를 받는 기기에서 앱이 없을 때 같은 기능의 다른 앱으로 바꿔 연결"을 직접 청구한 특허는 찾지 못함(검색 2회, patents.google.com 결과 포함). 특허 검색이 넓지 않았으므로 "없다"가 아니라 "찾지 못함"

## 3. 요소 표

표시: ○ 있음, △ 일부 또는 손으로, × 없음, ? 확인 못 함

| 사례 | 기능 뜻으로 저장 | 말로 엮기 | 사람 사이 공유 | 받는 쪽 앱에 자동 재연결 | 다른 LLM에서도 돌기 | 안 되는 칸 미리 표시 | 휴대폰 앱 기능 단위 |
|---|---|---|---|---|---|---|---|
| EUPont, Attoh·Signer | ○ | △(기존 규칙을 자연어 처리로 변환) | ? | ○(주장, 검색 요약) | × | ? | × |
| Task Computing | ○(서비스 종류 조건) | × | ? | △(제안 수준) | × | ? | × |
| Home Assistant 블루프린트 | △(입력 칸을 종류로 거름) | × | ○ | ×(손으로 채움) | × | ? | × |
| Agent Skills 표준 | △(자연어라 가능, 강제 없음) | ○ | ○ | △(실행 중 LLM이 알아서) | ○ | × | × |
| 안드로이드 암시적 인텐트·구글 특허 | ○(한 동작) | × | × | ○(실행 시점) | 해당 없음 | ○(resolveActivity, 특허) | ○ |
| 애플 분야 규격·AppFunctions 규격 | ○ | ○(Siri, 비서) | ?(단축어 공유 시 동작 확인 못 함) | △(규격 구현 앱 검색 가능) | × | ? | ○ |
| Project Aura | ○(작업 모델) | × | × | ○(초록 수준) | × | ? | × |
| Zapier 템플릿 | × | ? | ○ | ×(계정만 바뀜) | × | ? | × |
| iOS 27 말로 만드는 단축어 | ? | ○ | ?(기존 공유와 같다고 추정) | ? | × | ? | ○ |
| ToolBeHonest(평가 연구) | 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 | 평가만(LLM이 잘 못함) | 해당 없음 |

1) 요소마다 이미 가진 사례가 있다. "기능 뜻으로 저장 + 다른 환경에서 다시 연결"은 2002~2019년 연구(Aura, Task Computing, EUPont)가 같은 생각을 이미 했다.
2) 찾지 못한 것은 "휴대폰 앱 기능 단위 + 사람 사이 공유 + 받는 쪽에서 자동 재연결 + 받기 전에 칸별로 안 되는 곳 표시"를 한 번에 하는 것이다. 다만 이는 기존 생각을 새 영역(LLM과 앱 기능 규격)에 옮긴 조합이다.
3) 채점 기준으로 보면 "비슷한 것이 있지만 분명한 차이가 하나 있음"(3점)에 가깝다. 5점(비슷한 것을 찾기 어려움)은 근거가 약하다.
4) 범용 AI 채팅 감점 위험이 크다. 레시피를 자연어로 친구에게 보내고 친구가 자기 LLM(자기 폰 도구가 연결된)에 붙여 넣으면, LLM이 알아서 라인·카카오맵을 쓰는 결과가 상당 부분 나온다. Agent Skills가 바로 이 방식이다. 차이를 보이려면 "받기 전 칸별 점검"과 "조용한 실패를 줄인다"는 것을 숫자로 보여야 한다(ToolBeHonest가 근거).

## 4. 필요 근거와 반대 근거

### 가. 필요 근거

1) 친구와 쓰는 지도 앱이 다를 가능성이 크다
   - 2026년 1분기 월평균 사용자(MAU): 네이버지도 2,892만, 카카오맵 1,255만, 구글지도 969만(모바일인덱스, 전자신문 2026-05-18, 본문 확인)
   - 2026년 8월: 구글지도 1,012만 명으로 처음 1,000만 돌파, 네이버지도 3,079만, 카카오맵 1,349만(검색 요약만, CEO스코어데일리 2026-10-26·전자신문 2026-09-03)
   - 한 사람이 여러 지도 앱을 함께 쓰므로 "다른 앱을 쓰는 사람 비율"로 바로 바꿀 수는 없다. 그래도 장면 속 "네이버지도 대신 카카오맵"은 현실적이다
2) 자동화 규칙은 남이 만든 것을 받아 쓰는 문화가 있다
   - IFTTT 공개 공유 규칙 200,000개 이상 분석(Ur 외, CHI 2016, 검색 요약만), EUPont 연구가 옮긴 IFTTT 공개 규칙 290,963개(검색 요약만)
   - Home Assistant는 블루프린트 공식 교환 게시판을 운영한다(검색 요약, 공식 문서)
3) 플랫폼에 묶여 못 옮기는 문제가 연구에서 계속 지적된다
   - "the rules authored via these platforms are usually tied to the platforms"(Attoh·Signer 2023, 본문 확인)
   - "Even if the similar projector services is available in some other place, the service composition becomes non-executable."(Fujitsu 입장 논문, 본문 확인)
4) 안 되는 칸을 LLM에게만 맡기기 어렵다: 도구가 없는 상황 판단에서 GPT-4o 37.0점, Gemini-1.5-Pro 45.3점(ToolBeHonest 2024, 본문 확인)
5) 다듬어진 스킬을 받아 쓰면 효과가 있다: 평균 약 16%p 향상, 스스로 만든 스킬은 효과가 작음(SkillsBench 2026, 검색 요약만)
6) 메신저가 갈리는 층이 있다: 청소년이 가장 자주 쓰는 메신저 카카오톡 47.3%, 인스타그램 DM 47.2%(한국언론진흥재단 조사, 한경 매거진 2025-11 인용, 검색 요약만, 조사 연도 확인 못 함). 해외(일본 LINE, 미국 iMessage 등)와 주고받는 경우도 메신저가 다르다(배경지식)

### 나. 반대 근거

1) 국내에서는 메신저가 거의 하나다: 카카오톡 MAU 4,819만 명(2025년 8월, 와이즈앱·리테일), 국내 인구의 약 94%(검색 요약만). 2025년 부가통신사업 실태조사(과기정통부, 19~69세 2,500명)에서도 메신저 1위는 카카오톡(검색 요약만). 장면의 "카톡 대신 라인"은 국내 친구 사이에서는 드물다
2) 자동화 자체를 쓰는 사람이 적을 수 있다: 아이폰 단축어 이용률 공식 통계는 찾지 못함. 포럼 추정(70~95%가 안 쓴다)은 근거가 없어 쓰지 않음. 즉 "필요하다"도 "필요 없다"도 숫자로는 대지 못함
3) 받는 쪽이 그냥 말로 다시 만들면 된다: iOS 27부터 단축어를 말로 설명하면 자동으로 만들어 준다(2026-06-09 발표, 본문 확인). 레시피를 옮기는 것보다 "이런 거 만들어 줘" 한 문장을 보내는 편이 쉽다
4) 자연어 레시피는 이미 LLM 사이에서 옮겨진다: Agent Skills는 자연어 본문이라 다른 에이전트에서 그대로 쓰이고 도구 선택은 실행 중 LLM이 한다(규격 본문 확인). 범용 채팅 한두 문장으로 비슷한 결과가 나올 수 있다
5) 상용 시장은 "같은 앱, 다른 계정" 공유에 머문다: Zapier 템플릿 공유는 앱 고정·계정만 교체(업체 문서). 앱 바꿔 끼우기 수요가 크다는 근거는 찾지 못함(수요가 없다는 근거도 찾지 못함)
6) 앱 쪽 준비가 안 됐을 수 있다: 카카오톡·라인·카카오맵이 AppFunctions나 App Intents 규격으로 기능을 내놓는지는 확인하지 못함. 애플 분야 규격에는 대중교통·날씨가 없다(본문 확인). 실제 폰에서는 "기능 뜻으로 부를 대상"이 아직 적을 수 있다

## 5. 남는 차이를 한 문장으로 쓴 후보

### 가. 받기 전 이식 점검표

1) 한 문장: 남이 보낸 앱 기능 레시피를 실행하기 전에, 칸마다 내 폰의 어느 앱 기능으로 바뀌는지와 바꿀 수 없는 칸을 표로 먼저 보여 준다.
2) 기존과 차이: Agent Skills·범용 채팅은 실행 중에 LLM이 알아서 고르므로 미리 알 수 없고 조용히 틀릴 수 있다. 블루프린트는 손으로 채운다. EUPont는 IoT이고 칸별 점검 표시는 확인하지 못했다.
3) 약점: 안드로이드 resolveActivity가 한 동작 단위로 같은 생각이다. 예상 점수 3점.

### 나. 애플 규격과 안드로이드 규격 사이 번역

1) 한 문장: 아이폰 App Intents 분야 규격(Messages, Maps)으로 만든 레시피를 갤럭시의 AppFunctions 규격과 MCP 도구로 옮겨 그대로 돌린다.
2) 기존과 차이: 두 회사 모두 자기 플랫폼 안에서만 규격을 쓰고, 둘 사이를 잇는 것은 찾지 못했다(검색 범위가 좁아 "찾지 못함"일 뿐 "없다"는 아님).
3) 약점: 실제 앱이 두 규격을 거의 안 내놓았을 가능성이 커서 4주 안에는 가짜 앱으로만 보여 줄 수 있다. 결국 "규격 대응표 만들기"로 보일 위험. 예상 점수 3점, 대응표가 넓고 시연이 실감 나면 4점 가능성.

### 다. 정해진 규칙으로 먼저 묶고 LLM은 빈칸만

1) 한 문장: 레시피 다시 연결을 LLM에 통째로 맡기지 않고 기능 뜻 어휘로 먼저 묶은 뒤, 못 묶은 칸만 LLM이 후보를 제안해 사람이 고르게 한다.
2) 기존과 차이: ToolBeHonest가 보인 "LLM은 없는 도구를 잘 못 알아챈다"는 약점을 구조로 막는다. 범용 채팅으로는 같은 결과(칸별 확정·불확정 구분)가 안 나온다.
3) 약점: 아이디어라기보다 구현 방식이다. 독창성 채점에서는 가에 붙여 "어떻게 만들었나"로 쓰는 편이 낫다.

### 라. 종합

- 비슷한 것을 찾기 어려운 수준(5점)의 차이는 찾지 못했다. 가를 주장으로, 다를 구현 방법으로, 나를 덤으로 묶는 것이 그나마 날카롭다.

## 6. 2명이 4주 안에 만들 범위와 시연 장면

### 가. 범위

1) 기능 뜻 어휘 12개 안팎: 메시지 보내기, 날씨 예보, 버스 도착, 길찾기, 일정 추가, 알림 등. 각 뜻에 애플 분야 규격 이름, AppFunctions 범주·이름, MCP 도구 이름을 대응표로 붙임
2) 레시피 형식(JSON): 시작 조건(시각, "비 오면"), 단계마다 기능 뜻 + 입력값(받는 사람, 정류장) + 앞 단계 결과 연결
3) 가짜 앱 MCP 서버 8개 안팎: 카톡형, 라인형, 네이버지도형, 카카오맵형, 기상청형, 구글캘린더형 등. 일부러 도구 이름·인자 이름을 서로 다르게 만듦. 폰 프로필 2~3개(나, 친구, 앱이 적은 친구)
4) 재연결기: 1단계 규칙 매칭(기능 뜻 표시, 인자 형식) → 2단계 못 묶은 칸만 LLM이 도구 설명을 보고 후보 제안 → 결과를 칸별 "확정 / 확인 필요 / 없음"으로 표시
5) LLM 교체: 같은 레시피를 서로 다른 LLM 두 개(예: 상용 하나, 로컬 작은 모델 하나)로 실행해 결과 비교
6) 비교 실험: 레시피 20개 × 폰 프로필 3개. 기준선은 "레시피를 자연어로 받는 쪽 LLM에 붙여 넣기"(범용 채팅 방식). 재연결 정확도, 없는 기능을 있다고 하고 진행한 비율(조용한 실패)을 비교. 이 실험이 범용 채팅 감점을 막는 근거가 됨
7) 하지 않을 것: 실제 카카오톡·라인 연동, 실제 안드로이드 AppFunctions 앱 제작(시간이 남으면 메모 앱 하나만 AppFunctions로 시험)

### 나. 시연 장면 1개

1) 내 화면에서 "비 오는 날 아침 7시에 날씨 보고 우산 챙기라고 엄마한테 카톡 보내고, 버스 도착 시간도 같이"를 말하면 레시피 카드가 만들어진다(칸 4개: 시작 조건, 날씨 예보, 버스 도착, 메시지 보내기).
2) 레시피를 파일(또는 QR)로 친구 프로필에 보낸다.
3) 친구 화면의 받기 표: 날씨 예보 → 기상청형 확정, 버스 도착 → 카카오맵형 확정(정류장 이름 그대로), 메시지 보내기 → 라인형 확정(받는 사람 "엄마"는 친구 연락처에서 다시 고르기), 추가 칸 "엄마에게 내 위치 공유" → "이 칸은 친구 폰에 맞는 기능이 없어요".
4) 같은 레시피를 기준선(자연어 붙여 넣기)으로 돌리면 위치 공유 칸에서 LLM이 엉뚱한 도구를 부르거나 했다고 말하는 장면을 나란히 보여 준다.
5) 마지막에 실험 표(20개 × 3 프로필)의 정확도·조용한 실패 비율을 한 장으로 보여 준다.

## 7. 쓴 검색어 목록

계획(12회 안팎)보다 많은 21회를 썼다. 첫 검색이 원문을 못 찾아 다시 찾은 경우가 5회쯤 된다.

1) EUPont ontology end-user development IoT technology-independent trigger-action rules different devices
2) Project Aura task migration abstract service suppliers user mobility ubiquitous computing Sousa Garlan
3) Apple Shortcuts shared shortcut uses app not installed on recipient device what happens action
4) Home Assistant blueprints share automation import selector your own entities device-agnostic
5) Agent Skills open standard December 2025 portable across agents tools allowed-tools specification
6) Android AppFunctions predefined schema AppFunctionSchemaDefinition categories notes calendar messaging Gemini
7) App Intents assistant schemas domains list AssistantSchemas mail photos messages "AssistantIntent"
8) patent automation routine shared to second device lacking application substitute equivalent application same function capability mapping
9) LLM agent workflow transfer across apps tool substitution portable skills different toolset benchmark 2025
10) 2025 지도 앱 MAU 네이버지도 카카오맵 티맵 모바일인덱스 카카오톡 메신저 점유율
11) Samsung Modes and Routines share routine with another Galaxy phone app not installed
12) Task Computing Fujitsu semantic web services end user compose tasks pervasive environment OWL-S Masuoka
13) survey percentage of iPhone users who use Shortcuts app automation adoption statistics
14) 카카오톡 메신저 점유율 2025 국내 메신저 앱 사용자 비중 라인 텔레그램
15) MCP standard tool interface interchangeable servers capability-based tool binding same workflow different provider github
16) Sousa Garlan "Aura" architectural framework user mobility ubiquitous computing environments task suppliers pdf 2002
17) Zapier share Zap template recipient different app swap app Copilot "share a copy" connect their own accounts
18) patent shortcut workflow shared received device determine application not installed identify alternative application providing same intent replace action
19) Ur "Trigger-Action Programming in the Wild" IFTTT 200,000 recipes shared adopted times CHI 2016
20) app-agnostic portable automation recipe LLM rebinds to user's installed apps capability placeholders share with friends open source
21) "interface is a named, versioned collection" MCP tool method specifications proposal SEP

### 가. 직접 연 페이지

1) 본문 확인: W3C Fujitsu 입장 논문, arXiv 2310.15024 초록, Home Assistant 블루프린트 사용법, agentskills.io 규격, AppFunctionSchemaDefinition, AppFunctionSearchSpec, 애플 분야 규격(JSON판), ToolBeHonest 초록, Aura 초록 페이지 2개, Zapier 도움말, 전자신문 지도 앱 기사, MacRumors iOS 27 기사, 구글 특허 US8589911B1, Fujitsu 특허 US8561069B2(앞부분), SkillWeaver 초록, 안드로이드 공통 인텐트 문서, schema.org Actions 문서
2) 열기 실패: EUPont 원문 PDF 2개(403), Aura 본문 PDF(DTIC 403, CMU 저장소 403, scispace 빈 페이지), IFTTT 측정 논문 IMC 2017(인증서 오류), 애플 분야 규격 일반 페이지(스크립트로만 보여 빈 페이지, JSON판으로 대신 확인)
