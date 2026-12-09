# 비슷한 서비스, "전례 없는"의 반례, 개인정보와 위험

우리 도구를 서비스로 내놓는다고 할 때 이미 있는 제품이 조건부 발언을 어떻게 다루는지, "전례 없는"이라는 주장을 깨는 반례가 있는지, 한국에서 단톡 대화를 받아 LLM에 보낼 때 무엇을 조심해야 하는지 조사했습니다. GPT-6.2-Astra(max, 웹 검색)에게 조사를 맡기고, 제품·특허 출처 18곳과 법·연구 출처 14곳을 원문과 다시 대조했습니다(맞음 23, 부분 9, 틀림 0). 부분 9곳은 이 문서에서 고쳐 적었습니다. GPT 답 원문은 [gpt_review/03_similar_and_risks_answer.md](gpt_review/03_similar_and_risks_answer.md)에 있습니다.

법 쪽 내용은 조문과 판례를 읽고 정리한 것이며, 법률 자문이 아닙니다. 실제 서비스를 열 때는 전문가 확인이 필요합니다.

## 1. 한눈에 보기

1) 대화·회의 요약 AI는 결정과 할 일을 뽑고, 일부는 근거 메시지나 녹취 위치로 이동하게 해 줍니다. 그러나 조건을 조건째로 남겨 계산하거나 전해 들은 말을 구별하는 기능은 공식 문서에서 찾지 못했습니다(2장).
2) 일정·참석 회신 도구 아홉 개의 공개 기능에서 "누가 가면 나도 간다"를 자동으로 잇는 기능은 찾지 못했습니다(3장).
3) 그러나 특허에는 바로 그 생각이 있습니다. 2005년 출원된 Research In Motion 특허는 다른 초대객의 수락을 불리언 함수로 묶어 내 회신을 자동으로 바꾸고, 2017년 등록된 Opus Deli 특허 명세서에는 "I'll go if Wayne is going"이 그대로 나옵니다(4장).
4) 그래서 "사람끼리 조건을 거는 생각이 처음"이라고 말하면 안 됩니다. 내세울 수 있는 것은 아래 문장 정도입니다.
   - "한국어 단톡에서 말한 사람, 참석 당사자, 전해 들은 말의 출처를 구분하고, 전해 들은 말을 넣고 뺐을 때의 참석 판정과 확정에 충분한 가장 짧은 조건을 근거 메시지와 Lean 검증까지 이어 보여 준다."
   - 이번 조사의 공개 자료에서 이것을 모두 갖춘 서비스는 찾지 못했습니다.
5) 논리 검증을 API나 MCP로 파는 상용 제품은 이미 있습니다(AWS, WritersLogic, Imandra, Harmonic, Forma). 이것도 우리 차이를 "대화 입력과 전언 비교"로 좁혀야 하는 이유입니다(5장).
6) 개인정보는 발표에 만든 대화만 쓰고, 실제 대화는 로컬에서 처리하거나 이름을 가린 뒤 보낼 내용을 먼저 보여 주는 설계가 안전합니다(6장).

## 2. 대화·회의 요약 AI

"찾지 못함"은 공식 문서에서 그 기능의 설명이나 예를 찾지 못했다는 뜻이고, 기능이 없다는 뜻은 아닙니다. 전해 들은 말을 구별하는 기능은 표의 모든 제품에서 찾지 못했습니다.

| 제품 | 결정·할 일 | 근거로 이동 | 조건부 약속 |
|---|---|---|---|
| 카카오톡 대화 요약 | 2026-07-15 6차 업데이트에서 채팅방별 밀린 메시지를 "대화 요약" 버튼으로 요약[1] | 찾지 못함 | 찾지 못함 |
| Microsoft Teams Copilot | 채팅의 결정과 할 일 정리 | Sources를 누르면 그 채팅 메시지로 이동[2] | 찾지 못함 |
| Otter | 담당자별 할 일 | 할 일마다 "View in transcript"로 원래 대목 확인[3] | 찾지 못함 |
| Slack AI, Google Chat Gemini, Zoom, Google Meet, 클로바노트, Fireflies, Read.ai, tl;dv | 요약, 할 일, 다음 단계 | 제품마다 출처·전사 위치로 이동하는 기능이 일부 있음 | 찾지 못함 |
| Granola | 약속, 담당자, 기한 추출. 영업팀 소개와 제품팀 사양이 둘 다 준비돼야 하는 예처럼 조건 사이 의존을 다룸 | 대조 범위 밖 | 조건부·유보적 합의는 사람이 해석하고 검토해야 한다고 스스로 밝힘[4] |
| Hemory | 결정과 할 일 | 말한 사람과 출처 발화를 함께 적음 | "I can update the pricing page copy once legal signs off the wording"을 상태 "Conditional on legal sign-off"로 남긴 예가 있음[5]. 자동 추출이 늘 그렇게 하는지는 모름 |

1) 카카오톡, Teams, Otter, Granola, Hemory 행은 원문과 대조했고, 나머지 묶음 행은 GPT 답을 줄인 것입니다.
2) 조건을 남기는 제품도 조건을 "글"로 남길 뿐, 조건이 채워졌는지 계산하거나 "무엇이 정해지면 확정되나"를 답하지는 않습니다.
3) 근거 메시지로 이동하는 기능은 여러 제품에 있습니다. 우리 도구의 근거 메시지 표시는 그 자체로 새롭지 않고, 결론이 어느 전제들의 사슬에서 나왔는지를 보여 주는 점이 다릅니다.

## 3. 일정·참석 회신 도구

| 도구 | 받는 회신 | "수빈이 가면 나도"와의 관계 |
|---|---|---|
| When2meet | 가능한 시간대 표시 | 특정인 조건 없음(찾지 못함) |
| Rallly | 시간마다 Yes / If need be / No. 2026-08 모바일 개편[6] | If need be는 그 시간에 대한 차선 의사 |
| Doodle | 날짜별 if-need-be, 인원 제한. 인원 제한 투표에서는 if-need-be를 Yes로 셈[7] | 사람 이름을 거는 조건 없음(찾지 못함) |
| Calendly 그룹, Howbout, Partiful, Luma | 좌석 한도, Maybe, 날짜 투표 뒤 RSVP 전환, 주최자 승인·대기 | 이름을 지정한 상호 의존 회신은 찾지 못함 |
| 카카오톡 투표·톡캘린더, 네이버 밴드 일정 | 날짜 투표, 참석 회신, 정원과 대기자 | 다른 사람의 회신을 조건으로 거는 기능은 찾지 못함 |

Rallly와 Doodle 행은 원문과 대조했고, 나머지 행은 GPT 답을 줄인 것입니다.

## 4. "전례 없는" 주장의 반례

| 선례 | 겹치는 점 | 다른 점 |
|---|---|---|
| Research In Motion 특허 US8019065B2(2005-05-20 출원, 2011-09-13 등록)[8] | 초대객이 누구의 수락에 자기 수락을 걸지 고름. 도면 6에서 여러 사람의 수락을 불리언 함수로 묶고, 조건이 채워지면 잠정 회신이 자동 수락으로 바뀜 | 입력은 초대 화면에서 직접 고른 조건. 이미 오간 한국어 발언의 해석, 전언 비교, 최단 조건은 없음 |
| Opus Deli 특허 US9734463B2(2017-08-15 등록)[9] | 명세서에 "I'll go if Wayne is going"이 그대로 나옴. 지정한 다른 초대객이 수락할 때만 자기 카드 결제를 허용 | 예약·결제 조건을 당사자가 설정함. 메시지에서 약속을 복원하지 않음 |
| Qualcomm EP2839683A2(2015 공개)[10], Microsoft EP3295389A1(2018 공개)[11] | 초대에 대한 자유 문장 답에서 조건부 답을 분석하거나, 이메일·메신저에서 약속과 요청을 뽑음 | 참석 진리표나 최단 조건 계산은 없음. 두 출원 모두 지금은 효력이 없는 상태 |
| KT 공개특허(2019)[12], 케플러랩 공개특허(2023)[13] | 메신저 챗봇이 회의 참석자, 일정, 장소 가운데 적어도 하나를 정하거나, 지정 참석자의 일정으로 다자 회의 일정을 만듦 | 입력이 주관자 요청과 지정 참석자 일정. 자유로운 단톡 발언의 조건 사슬은 다루지 않음. 두 건 모두 지금은 효력이 없는 상태 |
| Kalia 외, IEEE SCC 2013[14] | 약속을 의무자, 상대방, 선행 조건, 결과로 모델링하고 Enron 이메일과 HP 지원 채팅에서 약속의 생성과 변화를 검출 | 업무 약속의 생애 추적. 참석의 최단 충분 조건은 다루지 않음 |
| MeetMate(Lawless 외, ACM TiiS 2024) | 자연어 일정 선호를 LLM이 파이썬 제약으로 옮기고 제약 풀이로 회의 시간을 구함. "LLM이 읽고 풀이기가 결론"의 직접 선례 | 결과가 회의 시간. 여러 사람의 전언을 넣고 빼서 참석 필연성을 비교하지 않음 |
| Rally(VibeHack London 2026 출품)[15] | 단톡에서 사람별 예산·음식·거리 조건을 뽑고, 꼭 지킬 조건으로 거른 뒤 정해진 점수 계산으로 장소 후보 카드 세 장을 냄 | 결과가 장소 후보. 참석 명제가 모든 경우에 성립하는지 증명하지 않음 |
| leaveitto.tech(HackTX 2026 출품)[16] | 단톡 화면 캡처를 Gemini가 읽어 참여자, 제약, 남은 질문을 정형 JSON으로 냄 | 명제 풀이나 증명은 없음 |
| WritersLogic SMT Contract & Policy Logic Prover[17] | ID가 붙은 자연어 조항이나 JSON 논리식에 "가능한가, 항상 성립하나, 모순인가"를 묻고 반례나 충돌 조항 ID를 돌려줌. 우리 판정기 뒷부분과 가장 가까운 상용 사례 | 대상이 계약·정책 규칙. 말한 사람, 전언 출처, 전언을 끈 판정, 최단 조건은 공개 API에서 찾지 못함 |
| 김군오 2017, Stable Invitations(AAAI 2015), Togedule(CSCW 2025) | 12/5 활용 문서와 파트 A 조사에서 이미 다룸 | 같음 |

1) 특허 행의 "겹친다"는 공개된 명세서와 도면에 그 생각이 실렸다는 뜻입니다. 권리 범위나 침해 여부를 판단한 것은 아닙니다.
2) KIPRIS 검색 화면은 결과 목록을 열지 못했습니다. 국내 두 건은 Google Patents에서 공개공보를 열어 확인했습니다. "국내에 더 없다"는 뜻이 아닙니다.
3) 합친 PRD 2장은 이미 "조건부 참석을 논리로 푸는 생각은 특허와 연구에 있다"고 적고, 새로운 점을 "실제 한국어 단톡, 전언 켬·끔, 확정에 필요한 조건, 원문과 검증"으로 좁혔습니다. 이번 조사로 그 판단이 더 단단해졌고, 반례 목록에 Opus Deli, Qualcomm, Microsoft, KT, 케플러랩 특허와 Kalia 2013, 해커톤 두 건, WritersLogic이 새로 더해졌습니다.

## 5. 논리 검증을 파는 상용 제품

| 제품 | 검증하는 것 | 파는 방식 |
|---|---|---|
| AWS Bedrock Automated Reasoning checks[18] | 정책 문서를 형식 규칙으로 바꾸고 LLM 답의 주장을 검사. 결과는 VALID, INVALID, SATISFIABLE(참인 경우와 거짓인 경우를 함께 줌), IMPOSSIBLE 등. 지원 언어는 미국 영어뿐 | Bedrock 호출에 붙이거나 ApplyGuardrail API. 정책 하나당 글 단위 1,000개에 US$0.17, 한 단위는 1,000자까지 |
| WritersLogic[17] | 자연어 조항이나 정형 표현의 불리언·수치 제약 | HTTP API, MCP. 문서 표시 가격 호출당 2.50 USDC |
| Imandra CodeLogician, ImandraX | 코드와 명세를 수학으로 모델링해 증명하거나 반례를 찾음 | API 키, 파이썬 라이브러리, MCP 서버들(01_forms.md 3장 다) |
| Harmonic Aristotle[19] | 증명을 만들고 Lean이 검사. 결과는 증명됨, 반박됨(Refuted), 미해결 | 공식 클라이언트 저장소 README에 Aristotle API용 CLI와 파이썬 라이브러리, 호스팅 MCP 서버가 있음. 제품 페이지에는 private cloud, on-prem 배포가 적혀 있음 |
| Forma[20] | 범위가 정해진 요청을 규칙으로 검사 | HTTP API, MCP, 월 구독과 선불 크레디트 |

1) AWS의 SATISFIABLE은 우리 "미정"과 같은 생각입니다. 같은 전제에서 참인 경우와 거짓인 경우가 모두 있으면 둘 다 보여 줍니다. 우리 화면도 미정일 때 두 경우를 하나씩 보여 주면 뜻이 분명해집니다.
2) Harmonic의 "미해결"은 증명기가 끝내지 못했다는 뜻일 수 있어 우리 "미정"과 다릅니다.
3) AWS 기능은 미국 영어만 받으므로 한국어 대화에는 바로 쓸 수 없습니다.

## 6. 한국 법과 개인정보

### 가. 단톡을 받아 외부 LLM으로 보낼 때의 쟁점

| 쟁점 | 근거 | 줄이는 설계 |
|---|---|---|
| 누구의 개인정보인가 | 이름, 별명, 역할, 발언을 합쳐 살아 있는 사람을 알아볼 수 있으면 개인정보가 될 수 있음. 방에 없는 교수도 해당할 수 있음. 수집·이용 근거와 최소 수집은 개인정보 보호법 제15·16조[21] | 발표는 만든 대화만. 실제 대화는 참석과 무관한 줄, 연락처, 불참 사유를 먼저 지움 |
| 다른 참여자의 동의 | 이루다 조사 브리핑(2021-04-28): 한쪽이 입력한 카톡 대화는 상대방 회원정보를 함께 수집하지 않는 한 입력한 사람의 개인정보로 수집된 것으로 본다고 질의응답에서 설명. 상대방 발화를 응답으로 그대로 내보낸 것과 수집 목적 밖 이용은 위법으로 봄[22] | 우리 도구는 다른 사람 이름 아래 참석 여부와 조건 관계를 새로 만들어 보여 주므로, 이 설명만으로 정당화하기 어렵다고 봄(GPT 짐작). 올린 사람의 체크 한 번을 다른 사람 동의로 보지 않음 |
| 외부 API가 수탁자인가 | 공급자가 우리 지시대로 추론만 하면 제26조 업무위탁, 공급자가 자기 목적(학습 등)에 쓰면 제17·18조 제3자 제공·목적 외 이용을 따로 검토[21] | API의 학습 이용, 로그, 삭제, 재위탁 조건을 확인 |
| 국외 이전 | 제28조의8은 국외 제공뿐 아니라 국외에서 조회하게 하는 것, 국외 처리위탁·보관도 다룸. 근거는 별도 동의, 법률·조약, 계약 이행에 필요한 위탁·보관을 처리방침에 공개하거나 알리는 경우, 인증, 동등 수준 인정 등[23] | 해외 API를 쓰면 보내기 전에 이전 항목, 국가, 시기와 방법, 받는 자(법인이면 명칭과 연락처), 목적과 보유 기간, 거부 방법과 효과를 보여 줌 |
| 가명 치환 | `수빈 → P2`로 바꿔도 대응표나 주변 맥락으로 알아볼 수 있으면 여전히 보호 대상. 제28조의2의 동의 없는 가명정보 처리는 "통계작성, 과학적 연구, 공익적 기록보존 등"을 위한 것이라 상용 참석 서비스에 그대로 쓰기 어려움[21] | PC 안에서 이름과 호칭을 그 세션에서만 쓰는 기호로 바꾸고, 대응표는 기기 메모리에만 둠 |
| 저장 안 함 | 저장하지 않아도 전송과 이용은 일어남. 파기(제21조), 민감정보(제23조), 안전조치와 처리방침(제29·30조)[21] | 원문뿐 아니라 프롬프트, 응답, 오류 로그에도 대화가 남는지 점검. "수술 때문에 못 가"는 판정에 필요한 "불참"만 남김 |

개인정보보호위원회는 「생성형 인공지능(AI) 개발·활용을 위한 개인정보 처리 안내서」(2025-08-22)와 「생성형 AI 서비스 이용자를 위한 개인정보 보호 가이드」(2026-05-19)를 냈습니다[24].

### 나. 통신비밀보호법과 카카오 정책

| 상황 | 근거와 판단 |
|---|---|
| 참여자가 이미 받은 자기 방 대화를 내보냄 | 대법원 2016.10.13. 선고 2016도8137은 감청을 송수신 중인 내용을 실시간으로 얻는 것으로 보고, 송수신이 끝난 기록을 나중에 얻는 것은 감청이 아니라고 봄[25]. 그래서 참여자가 받은 대화를 손으로 내보내는 첫 판은 실시간 감청과 거리가 있다고 봄(GPT 짐작). 외부 전송의 개인정보 쟁점은 따로 남음 |
| 봇이 실시간으로 읽거나 다른 곳으로 보냄 | 대법원 2021.08.26. 선고 2021다236999는 제3자가 통화 당사자 한쪽의 동의만 받고 녹음한 것을 감청으로 봄[26]. 대법원 2024.02.29. 선고 2023도8603은 제3조 제1항의 '대화'를 원칙적으로 현장에 있는 당사자들이 육성으로 주고받는 의사소통으로 풀이함[27]. 문자 봇은 누가 예정된 수신자인지, 언제 어떤 길로 내용을 얻는지를 먼저 따져야 함 |
| 카카오 대화 내보내기와 외부 서비스 | 카카오는 Windows·Mac TXT 저장과 모바일 내보내기를 공식 안내함. 운영정책은 타인 개인정보 무단 수집·유포, 비정상 프로그램을 통한 부정 수집, 프로토콜·API 악용을 제한함[28]. 손으로 내보낸 파일을 외부 LLM에 올리는 것을 허용하거나 금지하는 조항은 찾지 못함. 내보내기 단추가 다른 참여자의 외부 처리 동의를 뜻하지는 않음 |

### 다. 실제 서비스 사례와 첫 판 설계

1) 톡톡분석은 카카오톡 내보내기 파일의 기본 분석을 서버로 보내지 않고 브라우저 탭 안에서 하며, 외부 AI를 쓰는 오픈채팅 요약은 따로 안내합니다[29].
2) 카카오톡 안 카나나는 친구와 나눈 대화 원문을 기기 안의 온디바이스 AI로만 처리하고, 선톡이 필요할 때 모델이 요약한 정보를 쓴다고 설명합니다[30].
3) Anthropic API는 입력과 출력을 기본적으로 30일 안에 백엔드에서 지우되, 별도 계약, 이용정책 위반 대응, 법적 사유 같은 예외가 있습니다[31]. "저장 안 함"은 우리 서버, 브라우저, API 공급자 각각의 조건을 따로 적어야 정확합니다.
4) 첫 판에 적용할 것
   - 발표와 저장소 예제는 만든 대화만 씁니다(합친 PRD 7장: TIDES 원문은 로컬에서 가린 뒤에만 API로 보냄).
   - 외부 API를 부를 때는 이름을 가린 뒤 실제로 보낼 문장을 화면에 보여 줍니다. 판정에 필요한 구분(메시지 번호, 말한 사람 P4, 참석 당사자 P5, 전언, 원래 출처 모름)은 유지됩니다.
   - 결과는 "입력한 발언을 전제로 반드시 참석"이라고 표시하고, 실제 예약 명단에는 당사자 최종 회신을 받으라고 안내합니다(7장).

## 7. 그 밖의 위험

| 위험 | 근거 | 우리 대응 |
|---|---|---|
| 확정 오판으로 예약·회비 문제 | 온라인 행사 응답과 실제 참석은 어긋날 수 있음(Huang 외, CSCW 2014, 면담 31명)[32] | "입력한 발언을 전제로" 확정이라고 표시. 예약에는 본인 최종 회신 |
| 조건 관계가 "불참 책임"으로 읽힘 | 미국 Doodle 투표 34만여 건(2011년 7~9월) 분석에서 앞선 응답이 보이는 투표와 숨긴 투표의 응답 양상이 달랐음(Zou 외, CSCW 2015)[33] | `수빈 → 지현`은 수빈이 안 올 때 지현의 선택을 정하지 않음. 전체 관계도를 자동 공개하지 않고 질문 한 건의 근거만 보여 줌 |
| 감시받는 느낌 | 핀란드 지식 노동자 33명 면담에서 업무 단톡의 AI 팀원에 대해 관리자가 어떻게 쓸지, AI가 조직에서 어떻게 작동하고 발전할지를 걱정함(Mäkinen 외, 2025)[34] | 첫 판은 손으로 붙여 넣은 범위만 분석하고, 결과를 누가 볼지 사용자가 정함 |
| 잘못 읽은 문장을 Lean이 정확히 증명함 | 대화 요약이 원 대화와 사실이 어긋나는 오류 연구(Wang 외, EMNLP 2022). AWS도 자연어를 형식으로 옮기는 단계와 수학 검증을 구분함 | "~면"과 "~때만"의 방향, 부정, 말한 사람과 참석 당사자를 원문 옆에서 고칠 수 있게 함. m5에서 말한 사람은 조교, 불참 당사자는 교수, 원래 출처는 모름 |

## 8. 확인 못 한 것

1) 같은 한국어 대화를 각 유료 제품에 넣었을 때의 실제 결과. 이번에는 공식 문서와 공개 예만 비교했습니다.
2) 네이버 밴드 단톡 AI 요약, Messenger의 단톡 요약, 일본 LINE WORKS 출처 기능의 한국판 제공 여부
3) KIPRIS 검색 결과 목록과 상세 본문(검색 화면은 열었으나 결과를 못 엶)
4) 학생 단톡을 내보내 외부 LLM에 보내고 참석 관계까지 추론한 것과 같은 사안의 판결이나 개인정보위 결정
5) 잘못된 참석 판정 때문에 생긴 예약금 손실이나 관계 갈등의 국내 통계

## 출처

확인일은 모두 2026-12-08입니다. 표에 번호가 없는 항목(MeetMate, Wang 외 2022 등)은 GPT 답 원문의 출처 목록에 있고, 이번 대조 범위에는 넣지 않았습니다.

1. 카카오, 카카오톡 6차 정기 업데이트(2026-07-15): https://www.kakaocorp.com/page/detail/12082
2. Microsoft, Copilot in Teams chats and channels: https://support.microsoft.com/en-us/teams/copilot/how-to-use-microsoft-365-copilot-in-teams-chats-and-channels
3. Otter, Action Items Overview: https://help.otter.ai/hc/en-us/articles/25983095114519-Action-Items-Overview
4. Granola, How AI extracts commitments from your notes(2026-05-07): https://www.granola.ai/blog/meeting-action-items-ai-extraction
5. Hemory, How to Extract Action Items from a Meeting(2026-11-13): https://www.hemory.com/blog/workflows/extract-action-items-from-a-meeting/
6. Rallly, A clearer way to vote on your phone(2026-08-14): https://rallly.co/blog/mobile-voting-redesign
7. Doodle, 마감·인원 제한 도움말: https://help.doodle.com/en/articles/9457346-how-do-i-set-a-deadline-limit-participants-send-automatic-reminders-or-make-my-group-poll-hidden
8. US8019065B2: https://patents.google.com/patent/US8019065B2/en
9. US9734463B2: https://patents.google.com/patent/US9734463B2/en
10. EP2839683A2: https://patents.google.com/patent/EP2839683A2/en
11. EP3295389A1: https://patents.google.com/patent/EP3295389A1/en
12. KR20190005137A: https://patents.google.com/patent/KR20190005137A/ko
13. KR20230143899A: https://patents.google.com/patent/KR20230143899A/ko
14. Kalia·Motahari-Nezhad·Bartolini·Singh, Monitoring Commitments in People-Driven Service Engagements, IEEE SCC 2013: https://www.csc2.ncsu.edu/faculty/mpsingh/papers/societal/SCC-13-people.pdf
15. Devpost, Rally: https://devpost.com/software/rally-xmeygo
16. Devpost, leaveitto.tech: https://devpost.com/software/leaveitto-tech
17. WritersLogic, SMT Contract & Policy Logic Prover: https://agents.writerslogic.com/docs/smt-contract-prover/
18. AWS, Bedrock 가격, Automated Reasoning checks 개념과 안내: https://aws.amazon.com/bedrock/pricing/, https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html, https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html
19. Harmonic, Aristotle 제품 페이지와 공식 클라이언트 저장소: https://www.harmonic.fun/aristotle/, https://github.com/harmonic-ai/aristotle
20. Forma, Pricing·Technology: https://formalogic.io/pricing, https://formalogic.io/technology
21. 국가법령정보센터, 개인정보 보호법(2026-09-11 시행): https://www.law.go.kr/LSW/lsInfoR.do?ancYnChk=0&efYd=20260911&lsiSeq=283839
22. 대한민국 정책브리핑, 개인정보보호위원회 이루다 조사 결과 브리핑(2021-04-28): https://www.korea.kr/briefing/policyBriefingView.do?newsId=156449232
23. 국가법령정보센터, 개인정보 보호법 제28조의8: https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029334743
24. 개인정보보호위원회, 안내서(2025-08-22)와 이용자 가이드 발간 알림(2026-05-19): https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=G010030040&nttId=11439, https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12084
25. 대법원 2016.10.13. 선고 2016도8137 판결: https://sc.scourt.go.kr/supreme/news/NewsViewAction2.work?gubun=4&searchOption=&searchWord=&seqnum=5381
26. 대법원 2021.08.26. 선고 2021다236999 판결: https://www.law.go.kr/LSW/precInfoP.do?precSeq=226957
27. 대법원 2024.02.29. 선고 2023도8603 판결: https://www.law.go.kr/LSW/precInfoP.do?evtNo=2023%EB%8F%848603
28. 카카오 고객센터 대화 내용 저장, 카카오톡 운영정책(개인정보 침해, 비정상 이용): https://cs.kakao.com/helps_html/1073209354?locale=ko, https://talksafety.kakao.com/policy/usersafety/privacyviolations, https://talksafety.kakao.com/policy/stability/abnormalusage
29. 톡톡분석, 카카오톡 대화 내보내기와 개인정보: https://kakaotalk.goddaehee.co.kr/guide/export-privacy
30. 카나나: https://kanana.kakao.com/
31. Anthropic, How long do you store my organization's data: https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data
32. Huang 외, De-Virtualizing Social Events, CSCW 2014: https://scholars.lib.ntu.edu.tw/entities/publication/82d57d41-7c13-469b-a772-0e878416cfa4
33. Zou 외, Strategic Voting Behavior in Doodle Polls, CSCW 2015(DOI 10.1145/2675133.2675273): https://parkes.seas.harvard.edu/sites/g/files/omnuum8711/files/2025-05/zou_cscw15.pdf
34. Mäkinen·Koivula·Leppälä, knowledge workers' perceptions of privacy and surveillance in group-based communicative AI(2025): https://researchportal.tuni.fi/en/publications/this-might-sound-like-im-wearing-a-tinfoil-hat-knowledge-workers-
