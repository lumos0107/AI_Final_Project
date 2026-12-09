**2026년 12월 8일 기준, “누가 가면 나도 간다는 조건을 컴퓨터로 푼다”에는 직접적인 선례가 있습니다.** 2005년에 출원된 특허에는 다른 초대객의 참석 여부를 불리언 함수로 조합하고, 조건이 충족되면 내 회신을 자동으로 바꾸는 절차까지 나옵니다. 2017년 등록 특허에는 “Wayne이 가면 나도 간다”는 예가 그대로 있습니다. 자연어 일정 선호를 LLM으로 읽어 제약 풀이기에 넘기는 연구도 있습니다. [Research In Motion 특허][rim] · [Opus Deli 특허][opus] · [MeetMate 논문][meetmate]

**발표에서 방어할 수 있는 독창성 주장은 다음 정도입니다.** “한국어 단톡에서 **말한 사람·참석 당사자·전언 출처**를 구분하고, **전언을 포함하거나 제외했을 때의 참석 판정**과 **참석을 확정하기에 충분한 가장 짧은 조건**을 근거 메시지와 함께 보여 준다.” 조사한 공개 자료에서 이 기능을 모두 갖춘 참석 서비스는 확인하지 못했습니다. 특히 전언 하나를 빼면 누구의 결론까지 달라지는지를 같은 화면에서 보여 주는 부분이 기존 제품과의 차이를 설명하기 좋습니다.

## 1장. 대화·회의 요약 AI 비교

아래에서 **미확인**은 공식 문서에서 해당 기능의 명시적 설명이나 출력 예시를 찾지 못했다는 뜻입니다. **전언**은 “조교가 교수님의 불참을 전했다”에서 조교·교수님·원래 발언자를 구분하고, 그 전언의 채택 여부를 바꾸어 판정하는 기능을 기준으로 보았습니다. 표의 모든 제품에서 이 전언 기능은 미확인입니다.

| 제품 | 결정 사항·할 일 | 누가 말했는지 확인하는 근거 | 조건부 약속 처리 |
|---|---|---|---|
| 카카오톡 AI 대화 요약·카나나 인 카카오톡 | 카카오톡 v26.6.0은 채팅방별 밀린 메시지를 요약합니다. 카나나는 대화 맥락으로 일정 브리핑, 장소·정보 제안을 합니다. 결정·할 일의 별도 추출은 미확인입니다. | 두 기능 모두 결론별 원문 메시지 링크는 미확인입니다. | 참석 선행조건 보존·계산 미확인. [카카오톡 업데이트][kakaosum] · [카나나 기능 설명][kananapr] |
| LINE WORKS AI·네이버웍스 | 일본판 AiStudio 타임라인이 대화에서 주요 업무와 할 일을 자동 추출합니다. 한국판 네이버웍스는 읽지 않은 메시지 요약을 안내합니다. | 일본판은 **할 일을 생성할 때 사용한 원래 대화**를 열 수 있습니다. | 선행조건 보존 미확인. 일본판의 출처 기능을 한국판 사양으로까지 확인하지는 못했습니다. [일본판 타임라인][line] · [한국판 메시지 요약][naverworks] |
| 네이버 밴드 | 공식 채팅 가이드와 일정 기능은 확인했습니다. 단톡 AI 요약·결정·할 일 추출은 미확인입니다. | 미확인 | 미확인. [밴드 채팅 가이드][bandchat] · [밴드 일정 가이드][bandcal] |
| Slack AI Recap·Huddle Notes | Recap은 선택한 채널의 안 읽은 대화를 매일 요약합니다. Huddle Notes는 핵심 내용과 할 일을 캔버스에 남깁니다. | 채널 요약에서 출처를 열 수 있습니다. 허용된 워크스페이스에서는 허들 캔버스에 전사본도 들어갑니다. | 할 일의 선행조건 보존 미확인. [Slack AI 가이드][slack] · [허들 노트][huddle] |
| Microsoft Teams Copilot·Facilitator | Copilot은 채팅의 결정·할 일을 정리합니다. Facilitator는 회의의 결정과 미해결 질문을 요약하고 후속 작업을 포착합니다. 사용자가 작업을 수락하면 Planner에 동기화할 수 있습니다. | **Copilot의 `Sources`를 누르면 해당 채팅 메시지로 이동**합니다. Facilitator는 대면 회의 기록에서 화자 구분도 지원합니다. | 조건을 별도 항목으로 유지하거나 조건 충족을 계산하는 기능은 미확인입니다. [Teams 채팅][teams] · [Facilitator][facil] |
| Google Chat Gemini | 대화 요약, 질문 응답, 할 일 목록을 지원합니다. 특정 사람의 할 일만 요청하는 예가 있습니다. | 사이드 패널 답변에서 인용 출처를 확인할 수 있습니다. | 결정 전용 필드와 조건 보존 사양은 미확인입니다. [Google Chat 도움말][gchat] |
| WhatsApp Meta AI | `Message Summaries`가 안 읽은 대화를 개인용으로 요약합니다. 기본 꺼짐이며 공식 공지는 일부 시장 배포를 명시합니다. | 항목별 원문·화자 근거는 미확인입니다. | 결정·할 일·조건별 추출 미확인. [WhatsApp 제품 공지][wa] |
| Messenger Meta AI | 그룹 대화에서 Meta AI를 불러 계획을 의논하는 기능은 확인했습니다. Meta가 별도로 발표한 Facebook의 댓글 요약은 공개 게시물·그룹의 댓글 기능입니다. | Messenger 단톡의 미확인 메시지 요약과 항목별 출처는 미확인입니다. | WhatsApp과 같은 조건의 단톡 요약 기능은 확인하지 못했습니다. [Messenger 사용 안내][mess] · [Meta 기능 발표][fb] |
| Zoom AI Companion | 회의의 결정, 담당자가 있는 할 일, 다음 단계를 분리합니다. | 전체 전사본에는 **화자와 타임스탬프**가 있습니다. 모든 결정 항목에 개별 인용을 붙인다는 사양은 미확인입니다. | 조건부 결정을 반드시 조건과 함께 남긴다는 사양은 미확인입니다. [Zoom 회의 요약][zoom] |
| Google Meet Gemini 메모 | `Next steps`에 실행할 일과 배정된 작업을 정리합니다. | **메모와 전사를 함께 켜면** 요약의 인용 시각을 눌러 해당 발언으로 이동합니다. | 조건의 별도 보존·검증은 미확인입니다. [Meet 도움말][gmeet] · [전사 인용 배포 공지][gmeetcite] |
| 네이버 클로바노트 | 주요 주제, 다음 할 일, 시간대별 요약을 만들며 이용자가 수정할 수 있습니다. | 발화 구간의 참석자 이름을 수정할 수 있습니다. 개별 할 일마다 근거 발화를 연결하는지는 미확인입니다. | 조건의 별도 보존 미확인. [AI 요약][clova] · [노트 편집][clovaedit] |
| Otter | 담당자별 할 일을 모아 보여 주며 수정·재배정할 수 있습니다. | **개별 할 일에서 `View in transcript`로 원래 대목을 확인**합니다. | 조건을 별도 필드로 유지하는지는 미확인입니다. [Otter Action Items][otter] |
| Fireflies | 결정, 할 일, 다음 단계를 정리하고 할 일을 관련 화자와 연결합니다. | 요약의 관련 화자 및 전사본을 확인할 수 있습니다. | 해당 화자가 다른 사람의 약속을 전달한 경우를 구분하는 사양과 조건 보존 사양은 미확인입니다. [Fireflies AI Meeting Summaries][fire] |
| Read.ai | 결정·핵심 내용·할 일을 회의 보고서로 만듭니다. | 전사·재생·하이라이트를 제공하며 중요 발언의 맥락으로 이동할 수 있습니다. 모든 할 일의 개별 근거 링크는 미확인입니다. | 조건 보존 미확인. [Read AI Meeting Reports][read] |
| **Granola** | 약속, 담당자, 기한을 추출합니다. 영업팀의 고객 소개와 제품팀의 기술 사양이 **둘 다 준비되어야** 하는 사례를 설명합니다. | Granola Chat의 인용을 누르면 해당 전사 구간으로 이동합니다. | **조건 간 의존성을 명시적으로 다룹니다.** 회사도 조건부·유보적 합의는 사람이 해석하고 검토해야 한다고 설명합니다. [Granola, 2026.05.07][gran] |
| tl;dv | 회의 주제별 메모와 할 일을 추출합니다. | 타임스탬프가 붙은 요약은 해당 주제를 논의한 녹화 시점으로 연결됩니다. | 조건 보존 미확인. [AI Meeting Notes][tldv] · [제품 설명][tldvprod] |
| **추가 비교 · Hemory** | 회의 노트에서 결정과 할 일을 만들고, 이용자가 전사로 담당자·기한을 확인하는 절차를 안내합니다. | 공개 예시가 발언자와 출처 발화를 함께 적습니다. | **“법무팀이 승인하면 페이지를 수정한다”를 ‘법무 승인 조건부’로 남긴 예시가 있습니다.** 사람의 검토를 포함한 작성 예시이며, 자동 추출의 일관성은 미확인입니다. [Hemory, 2026.11.13][hem] |

카나나의 이력도 구분할 필요가 있습니다. 카카오가 2024년에 소개한 별도 앱의 그룹 메이트 ‘카나’도 뒤늦게 합류한 사람에게 그룹 대화 맥락을 알려 주는 선례입니다. 별도 앱·PC 베타의 2026년 10월 15일 종료는 공지 화면을 실은 보도로 확인했고, 종료 공지 원문은 **못 엶**입니다. 위 표의 2026년 카카오톡 안 기능은 카카오 공식 발표로 확인했습니다. [카카오 최초 발표][kanaold] · [종료 공지 화면을 실은 ZDNet Korea 보도][kanaend]

## 2장. 일정·참석 회신 도구 비교

| 도구 | 실제로 받는 회신·조건 | “수빈이 가면 나도 간다”와의 관계 |
|---|---|---|
| When2meet | 참여자가 가능한 시간대를 표시하고 겹치는 시간을 봅니다. | 특정인의 회신을 내 회신의 조건으로 지정하는 기능은 미확인입니다. [공식 소개][w2m] |
| Rallly | 각 시간에 `Yes / If need be / No`. 2026년 모바일 개편으로 세 선택지가 한꺼번에 보입니다. | `If need be`는 그 시간에 대한 차선 의사입니다. 특정인 지정은 미확인입니다. [2026.08.14 업데이트][rallly] |
| Calendly 그룹 | 한 호스트의 같은 시간에 여러 사람이 좌석 한도까지 예약합니다. `Collective`는 여러 호스트가 모두 가능한 시간을 찾는 별도 유형입니다. | 호스트 일정 교집합이나 남은 좌석이 조건입니다. 초대객끼리의 조건부 회신은 미확인입니다. [2026.10.13 그룹 예약 문서][calendly] |
| **Doodle** | 날짜별 `if-need-be`, 인원 제한, 숨은 투표, 자동 알림을 지원합니다. `Sign-up Sheet`는 회차별 신청을 받습니다. | **인원 제한을 건 투표에서는 `if-need-be`를 정원 계산상 Yes로 셉니다.** 사람 이름으로 연결하는 조건은 미확인입니다. [조건부 선호][doodle] · [정원 집계 규칙][doodlecap] · [Sign-up Sheet][doodlesign] |
| Howbout | 모임에 `Maybe`로 회신할 수 있습니다. 친구 그룹의 달력은 `free / busy / maybe busy`를 구분합니다. | 누구의 일정을 볼 수 있는지와 누구의 참석이 내 회신을 바꾸는지는 다른 기능입니다. 후자는 미확인입니다. [RSVP 안내][howr] · [그룹 가용성][how] |
| **Partiful** | `Maybe` 회신, 날짜별 `Yes / No / Maybe`, 주최자만 보는 질문지가 있습니다. 주최자가 날짜를 고르면 해당 투표 응답을 RSVP로 전환합니다. | **날짜 선택에 따른 자동 전환**이 있습니다. 질문지에 사람 조건을 글로 받는 것은 가능해 보이지만 **(짐작)**, 그 사람의 실제 응답에 따라 자동 전환하는 기능은 미확인입니다. [투표·질문지][partq] · [Maybe 설정][partm] |
| Luma | 등록, 주최자 승인 대기, 정원 대기, 한 사람이 여러 장을 신청하는 그룹 등록을 지원합니다. | 승인이나 잔여 정원이 상태를 바꿀 수 있습니다. 이름을 지정한 상호 의존 회신은 미확인입니다. [등록 절차][luma] · [그룹 등록][lumag] |
| 카카오톡 투표·톡캘린더 | 날짜 투표 1위와 제목을 일정으로 복사할 수 있습니다. 친구를 일정에 초대하고 참석 여부를 회신받습니다. | 날짜를 고르는 투표와 사람의 참석 회신을 지원합니다. 다른 사람의 회신을 조건으로 거는 기능은 미확인입니다. [PC v4.1.5][kakaopoll] · [톡캘린더][kakaocal] |
| 네이버 밴드 일정 | 멤버가 참석·거절을 표시하고, 관리자가 참석자를 추가·취소할 수 있습니다. 정원 초과 시 대기자를 관리합니다. | 정원·대기 순서에 따른 상태가 있습니다. 특정 참가자에 연동되는 회신은 미확인입니다. [밴드 일정 가이드][bandcal] · [2026년 캘린더 개편][bandnew] |

**이 아홉 도구의 공개 사양에서는 특정인의 회신을 내 회신에 자동 연동하는 기능을 찾지 못했습니다.** 다만 3장의 Research In Motion과 Opus Deli 특허에는 바로 그 기능이 나옵니다. 따라서 “주요 일정 도구의 공개 기능과 다르다”는 설명은 가능하지만, “사람끼리 조건을 거는 발상이 처음”이라는 주장은 반례에 걸립니다. [Research In Motion][rim] · [Opus Deli][opus]

## 3장. “전례 없는” 주장을 시험하는 반례

| 선례·종류 | 프로젝트와 겹치는 부분 | 확인한 차이 |
|---|---|---|
| **Research In Motion, US8019065B2** · 2005.05.20 출원, 2011.09.13 등록 | 초대객이 **어느 사람의 수락에 의존하는지** 고릅니다. 도면 6은 여러 사람의 수락을 불리언 함수로 조합합니다. 조건이 충족되면 잠정 회신이 자동 수락으로 바뀝니다. | 명시적으로 입력한 초대 회신에서 시작합니다. 이미 오간 한국어 발언의 해석, 전언 비교, 질문별 최소 충분조건은 확인되지 않습니다. [특허 원문][rim] |
| **Opus Deli, US9734463B2** · 2017.08.15 등록 | 명세서에 **“I’ll go if Wayne is going”**이 나옵니다. 지정한 다른 초대객이 수락할 때만 자기 카드 결제를 허용하는 사례입니다. | 예약·티켓 결제 조건을 당사자가 설정합니다. 메시지에서 약속을 복원하는 방식과 다릅니다. 실제 출시 여부는 확인하지 못했습니다. [특허 원문][opus] |
| **Kalia 외, Monitoring Commitments in People-Driven Service Engagements** · IEEE SCC 2013 | 약속을 **의무자·상대방·선행조건·결과**로 모델링합니다. Enron 이메일과 HP 지원 채팅에서 약속 생성·변화 등을 검출하는 프로토타입을 평가했습니다. | 업무 약속의 생애주기를 추적합니다. 한국어 단톡에서 임의의 `~면/~때만`을 복원하거나 참석의 최소 충분조건을 구했다는 실험은 아닙니다. [저자 공개 논문][kalia] |
| **Qualcomm, EP2839683A2** · 2015.02.25 공개 | 휴대전화 모임 초대에 직접 작성한 SMS·이메일 등으로 답할 수 있습니다. 시간·장소·가격을 바꾸면 참석한다는 **조건부 답을 분석**해 행사 변경을 제안합니다. | 초대에 대한 답과 행사 속성 변경이 중심입니다. 사람 사이의 명제 함의나 전언을 판정하는 절차는 미확인입니다. [특허 원문][qual] |
| **Microsoft, EP3295389A1** · 2018.03.21 공개 | 이메일·인스턴트 메시지 등에서 약속과 요청, 관련 사람, 작업 정보를 추출합니다. “대화에서 누가 무엇을 하기로 했는지 뽑는다”와 겹칩니다. | 추출된 약속을 이용한 참석 진리표·최소조건 계산은 확인되지 않습니다. [특허 원문][mspt] |
| **Lee·Shoham, Stable Invitations** · AAAI 2015 | 몇 명이 오는지, **어떤 사람이 오는지**에 관한 선호를 함께 두고 안정적인 초대 명단을 계산합니다. | 구조화된 선호를 받아 안정적인 명단을 찾습니다. 기존 단톡에서 이미 나온 발언이 특정인의 참석을 강제하는지 묻는 문제와 목적이 다릅니다. [논문][stable] |
| **Lawless 외, MeetMate** · ACM TiiS 2024 | 자연어로 설명한 일정 선호를 LLM이 **Python 제약으로 번역**하고 제약 프로그래밍으로 회의 시간을 구합니다. “LLM으로 읽고 솔버로 결론을 낸다”는 구조의 직접 선례입니다. | 사용자와 상호작용하며 좋은 시간을 찾습니다. 여러 화자의 전언을 선택해 참석의 필연성을 비교하는 문제와 다릅니다. [논문 전문][meetmate] |
| **김군오, 카카오톡 채팅방 공동믿음 연구** · 2017.02 | 국내에서 이미 카카오톡 그룹 채팅을 모델로 삼아 다중 에이전트의 믿음을 메타논리 프로그래밍으로 형식화하고 질의를 실험했습니다. | 신뢰하는 에이전트 사이에서 공동믿음이 성립하는 조건을 연구합니다. 실제 한국어 채팅의 참석 약속을 추출하는 서비스는 아닙니다. [논문 원문][kim] |
| **국내 공개특허 2건** · KT 2019.01.15, 케플러랩 2023.10.13 | KT는 메신저에서 회의 요청·이력을 이용해 참석자·일시·장소를 정합니다. 케플러랩은 지정 참석자의 일정과 기한으로 여러 회의 일정을 생성합니다. | KT의 입력은 주관자 요청과 이력, 케플러랩의 입력은 지정 참석자와 일정입니다. 두 공보에서 자유로운 단톡 발언의 조건 사슬 판정은 확인되지 않습니다. [KT 공보][kt] · [케플러랩 공보][kepler] |
| **Togedule** · CSCW 2025, 공개 원고 v5 2026.03.30 | LLM이 그룹의 가용성과 선호에 맞추어 일정 후보와 표현 방식을 바꿉니다. 공개 구현도 있습니다. | 결과는 회의 시간 선택입니다. 사람별 참석 명제의 참·거짓·미정과 전언 전후 차이를 반환하는 인터페이스는 미확인입니다. [논문][toge] · [GitHub][togegit] |
| **Rally** · VibeHack London, 2026.06.07 Devpost 등록 | 그룹 채팅에서 사람별 예산·식사·거리 조건을 추출하고, 필수 조건으로 후보를 거른 뒤 결정적인 점수 계산으로 장소를 고릅니다. **단톡 조건 추출과 규칙 계산의 분업**이 겹칩니다. | 결과는 장소 후보, 적합도, 반대할 수 있는 사람입니다. 참석 명제가 모든 가능한 경우에 성립하는지를 증명하지는 않습니다. [제작자 출품 설명][rallyhack] |
| **leaveitto.tech** · HackTX, 2026.10.25 Devpost 등록 | 단톡 스크린샷을 Gemini가 읽어 참여자·제약·미해결 질문을 **정형 JSON**으로 냅니다. | 검색 결과와 다른 모델을 이용해 계획을 작성합니다. 명제 풀이·증명 절차는 출품 문서에서 확인되지 않습니다. [제작자 출품 설명][leave] |
| **austin-hwang/ai-scheduler** · GitHub | 자연어 일정 입력과 사람별 제약을 받아 탐색 알고리즘으로 일정을 구하는 공개 코드입니다. | 사람별 시간 제약은 별도 형식으로 작성합니다. 한국어 단톡에서 사람끼리의 약속을 자동 복원하는 저장소는 아닙니다. [README·소스][schedgit] |
| **WritersLogic SMT Contract & Policy Logic Prover** · 상용 API | **ID가 붙은 자연어 조항 또는 JSON 논리식 → 가능성·항상 성립·모순 질의 → 반례 또는 충돌 조항 ID**까지 제공합니다. 판정기 뒷부분과 가장 가까운 상용 사례입니다. | 계약·정책 규칙이 대상입니다. 채팅 화자와 전언 원출처, 전언을 끈 판정, 참석을 위한 최소 추가조건은 공개 API에서 확인되지 않습니다. [API 사양][writer] |

특허 행의 “겹친다”는 공개된 명세서·도면에 해당 아이디어가 실렸다는 뜻입니다. 등록 청구항의 현재 권리범위나 한국에서의 침해 여부까지 판단한 결과는 아닙니다.

## 4장. 형식 검증 상용 제품과 판매 방식

| 회사·제품 | 무엇을 검증하는가 | 판매·접속 형태와 가격 |
|---|---|---|
| **AWS Bedrock Guardrails Automated Reasoning checks** | 정책 문서를 형식 규칙으로 바꾸고 LLM 답변의 주장을 검사합니다. `VALID`, `INVALID`, `SATISFIABLE` 등을 반환합니다. **`SATISFIABLE`이면 참인 상황과 거짓인 상황을 함께 줍니다.** `IMPOSSIBLE`은 전제 충돌을 살펴볼 수 있고, 지원·충돌 규칙 ID도 제공합니다. 현재 문서상 **미국 영어만 지원**합니다. | Bedrock 호출에 붙이거나 `ApplyGuardrail` API로 단독 호출합니다. **정책 하나당 텍스트 단위 1,000개에 US$0.17**, 한 단위는 최대 **1,000자**입니다. AWS의 월 5,000건 예시에서 건당 500자·2,000자·4,500자를 각각 검사하면 총 40,000단위, **검사료 US$6.80**입니다. 모델 호출료는 이 숫자 밖입니다. [가격][awsprice] · [판정 의미][awsstat] · [지원 언어·API][aws] |
| **Imandra CodeLogician·ImandraX** | 소스 코드의 동작과 명세를 수학적으로 모델링해 속성을 증명하거나 반례를 찾습니다. 금융시장 규칙·시스템 검증도 판매합니다. | Universe API 키, Python 라이브러리, MCP 서버를 제공합니다. 기업용은 고객 Azure 환경에 배치하는 VM 방식도 견적 문의를 받습니다. CodeLogician의 고정 호출 단가는 미확인입니다. [개발 문서][imandra] · [기업용 상품][imarket] |
| **Harmonic Aristotle** | 코드와 자연어 요구 속성에 대해 증명을 생성하고 Lean이 검사합니다. 결과는 증명, 반례가 있는 반박, 미해결입니다. | API, Python·CLI, 호스팅 MCP를 제공합니다. 좌석수 대신 사용량 과금이며 기업 견적이 별도입니다. 공개 페이지에서 고정 호출 단가는 미확인입니다. [제품·과금][harmonic] · [공식 클라이언트][harmgit] |
| **WritersLogic** | 자연어 조항이나 정형 중간표현에 대해 불리언·수치 제약을 풉니다. 자연어를 두 번 형식화해 동치 여부를 검사하고, 불일치하면 이를 드러낸다고 설명합니다. | HTTP API, MCP, RapidAPI, Apify. 공개 문서 표시 가격은 **호출당 2.50 USDC**입니다. [API·가격][writer] |
| **Forma** | 차트·도형 명세 또는 보장 정책처럼 범위가 정해진 요청을 규칙으로 검사합니다. 요청한 결과에 필요한 데이터가 빠진 경우도 식별합니다. | HTTP API·MCP, 월 구독 및 선불 크레디트. 공개표상 Pro는 월 2,500회, Enterprise는 월 15,000회이며 추가 크레디트 1,000회는 US$10입니다. 월 구독 금액은 콘솔에서 제시합니다. [기술 사양][forma] · [가격][formaprice] |

프로젝트와 특히 가까운 대목은 AWS의 **양쪽 가능**과 WritersLogic의 **충돌 조항 ID**입니다. 한편 Harmonic의 **미해결**은 증명기가 주어진 작업을 마치지 못했다는 결과일 수 있습니다. 여러분의 **미정**은 같은 전제에서 질문이 참인 경우와 거짓인 경우가 실제로 모두 존재한다는 뜻이므로, 두 경우의 진리값 배치를 하나씩 보여 주면 의미가 정확해집니다. [AWS 판정 문서][awsstat] · [Harmonic 결과 설명][harmonic]

## 5장. 한국 법·개인정보

### 단톡을 받아 외부 LLM으로 보내는 경로

| 쟁점 | 근거와 적용 | 이 프로젝트에서 줄이는 설계 |
|---|---|---|
| **누구의 개인정보를 처리하는가** | 이름·닉네임·역할·발언의 조합으로 살아 있는 사람을 알아볼 수 있으면 개인정보가 될 수 있습니다. 채팅방에 없는 교수님도 해당할 수 있습니다. 수집·이용 근거와 최소수집 원칙은 개인정보 보호법 제2·15·16조가 출발점입니다. 서비스 운영자가 업무 목적으로 개인정보파일을 운용하는지와 개인이 자기 PC에서 쓰는 경우도 구체적으로 구별해야 합니다. [현행법][pipa] | 합성 대화를 기본 예제로 둡니다. 실제 대화에서는 참석과 무관한 줄, 연락처, 주소, 불참 사유를 먼저 제거합니다. 이름·화자·참석 당사자가 서로 다른 경우만큼은 유지합니다. |
| **다른 참여자 전원의 동의** | 직접 관련된 선례가 **이루다 조사**입니다. 개인정보위는 그 사건에서 상대방의 회원정보를 함께 수집하지 않은 경우, 일방이 입력한 대화를 그 제공자의 개인정보로 수집한 것으로 보았다고 설명했습니다. 동시에 상대방 발언을 응답으로 그대로 내보낸 문제와 다른 서비스 목적의 이용을 지적했습니다. 이 판단에는 구체적인 수집·출력 방식이라는 전제가 있습니다. [개인정보위 조사 브리핑, 2021.04.28][iruda] | **(짐작)** 이 서비스는 타인의 이름 아래 참석 여부·의존 관계를 새로 만들어 보여 주므로 이루다의 수집 단계 판단만으로 정당화하기 어렵습니다. 동의를 근거로 삼는다면 누구의 어떤 정보를 어느 목적으로 처리하는지 정하고, 업로더의 체크 한 번을 다른 사람들의 동의 증거로 취급하지 않는 편이 타당합니다. |
| **외부 API가 수탁자인가, 독자적 목적으로 받는가** | 공급자가 서비스 운영자의 지시대로 추론만 하는 구조라면 제26조 처리위탁을 검토합니다. 위탁 계약, 목적 제한, 공개·관리감독이 따릅니다. 공급자가 자체 학습·제품 개선 등 독립 목적으로 이용한다면 제17·18조의 제3자 제공·목적 외 이용 문제를 별도로 검토해야 합니다. 구조와 계약에 따라 달라집니다. [현행법][pipa] · [개인정보위 개발·활용 안내서][pipc25] | API 상품의 학습 이용, 로그, 삭제, 재위탁 조건을 확인합니다. 수업용 입력을 나중에 모델 평가·학습 자료로 남기는 기능은 별도 목적이 생깁니다. |
| **국외 이전** | 제28조의8은 국외 제공뿐 아니라 **국외에서 조회하게 하는 경우, 처리위탁·보관**도 다룹니다. 별도 동의가 한 경로입니다. 정보주체와의 계약 체결·이행에 **처리위탁·보관이 필요한 경우**에는 법정 사항을 처리방침에 공개하거나 정해진 방법으로 알리는 경로도 있습니다. 업로더와의 계약이 다른 참석자 모두에 대해 이 요건을 충족하는지는 별도 문제입니다. [제28조의8][transfer] | 해외 API를 선택하면 전송 전에 **항목, 국가, 시기·방법, 받는 자와 연락처, 목적·보유기간, 거부 방법·절차·효과**를 보여 줍니다. 서버 위치 외에 재수탁자와 해외 접근 범위도 확인합니다. |
| **가명 치환·익명화** | `수빈→P2`여도 매핑표나 주변 맥락으로 당사자를 알아볼 수 있으면 여전히 보호 대상입니다. 제28조의2의 동의 없는 가명정보 처리는 통계작성·과학적 연구·공익적 기록보존 등 목적에 한정됩니다. 상용 참석 서비스에 일괄 적용할 수 없습니다. 추가정보 분리 등은 제28조의4, 합리적으로 재식별할 수 없는 정보는 제58조의2가 관련됩니다. [현행법][pipa] | PC 안에서 이름과 본문 속 호칭·별칭을 **세션 한정 동일 기호**로 바꿉니다. “우리 과 유일한 ○○ 교수님”, 희귀한 장소·날짜 등도 미리보기에서 지울 수 있게 합니다. 매핑은 기기 메모리에 따로 둡니다. |
| **무저장, 민감정보, 동의 화면** | 제21조는 불필요해진 정보의 파기, 제23조는 건강 등 민감정보, 제29·30조는 안전조치와 처리방침을 다룹니다. 저장하지 않아도 전송·이용 단계는 발생합니다. 동의를 받는 경우 제15·17·22조 등에 맞춰 목적과 동의 사항을 구분해야 합니다. [현행법][pipa] · [개인정보위 이용자 가이드][pipc26] | 원문뿐 아니라 프롬프트·응답·오류 로그·분석 SDK에도 대화가 남는지 점검합니다. “수술 때문에 못 가”는 판정에 필요한 `불참`만 남길 수 있습니다. 동의 화면에는 **실제 전송될 문장**, 받는 사업자, 저장 기간, 로컬 이용 선택지를 표시합니다. |

### 통신비밀보호법과 카카오 정책

| 상황 | 확인한 근거와 판단 |
|---|---|
| **참여자가 이미 받은 자기 방의 문자 대화를 내보냄** | 대법원은 카카오톡 사건에서 전기통신의 감청을 통신 중 실시간 취득 등으로 해석했고, 송수신이 끝난 기록을 사후에 열어보는 행위를 구별했습니다. 따라서 **(짐작)** 참여자가 이미 수신한 문자를 수동으로 내보내는 첫 판은 통상적인 실시간 감청과 거리가 있습니다. 이어지는 외부 전송·공개에는 개인정보 쟁점이 별도로 남습니다. [통신비밀보호법 제3조][wire] · [대법원 2016도8137][case16] |
| **봇이 실시간으로 읽거나 다른 곳으로 전달함** | 수신자로 명시해 초대한 봇, 수신 후 기록을 처리하는 봇, 참여자 몰래 송수신 중 내용을 가로받는 제3자는 사실관계가 다릅니다. 대법원은 **제3자가 전화 당사자 한쪽의 동의만 받고 통화를 녹음**한 사건에서 감청을 인정했습니다. 제14조의 비공개 ‘대화’는 판례상 원칙적으로 현장에서 육성으로 주고받는 말입니다. **(짐작)** 문자 봇은 누가 예정된 수신자인지, 언제 어떤 경로로 내용을 얻는지를 먼저 따져야 합니다. [대법원 2021다236999][case21] · [대법원 2023도8603][case24] · [제14조][wire14] |
| **카카오의 내보내기 기능과 제3자 서비스** | 카카오는 Windows·Mac의 `.txt` 저장, 모바일의 텍스트 내보내기를 공식 안내합니다. 운영정책은 타인 개인정보 무단 수집·유포, 비정상 프로그램을 통한 개인정보·프로필의 부정 수집·제3자 제공, 프로토콜·API 악용을 제한합니다. **수동 내보내기 파일의 외부 LLM 업로드 전반을 허용하거나 일률 금지하는 명시 조항은 찾지 못했습니다.** 내보내기 버튼만으로 참여자들의 외부 처리 동의를 확인할 수는 없습니다. [카카오 고객센터][kexport] · [운영정책][kpolicy] · [개인정보보호 위반][kprivacy] · [허용하지 않는 이용 방식][kabnormal] |

### 첫 판에 적용할 설계와 실제 사례

1. **발표용은 합성 대화, 실제 대화는 로컬 처리를 기본값으로 둡니다.** 브라우저 화면을 PC에서 열더라도 그 화면이 외부 LLM을 호출하면 원격 전송은 발생합니다. 완전 로컬 모드에서는 추출·진리표·Lean까지 기기에서 처리합니다. 국내 서비스 **톡톡분석**은 카카오톡 내보내기 파일의 기본 분석을 브라우저 안에서 하고, 외부 AI를 쓰는 오픈채팅 분석은 별도로 안내합니다. 이는 운영자 설명 기준입니다. [톡톡분석 개인정보 안내][toktok]
2. **외부 API 모드는 이름을 가린 뒤 전송 내용을 보여 줍니다.** `m5 / 발화자 P4 / 참석 당사자 P5 / 전언 / 원출처 미상`처럼 판정에 필요한 구분은 유지할 수 있습니다. 카나나는 친구와 나눈 **대화 원문을 기기 안에서 처리**하고 선제 제안이 필요할 때 모델이 요약한 정보를 활용한다고 설명합니다. WhatsApp은 기본 꺼짐인 `Private Processing`을 채택했습니다. 두 사례는 서로 다른 처리 방식입니다. [카나나 개인정보 설명][kanana] · [WhatsApp 기술 설명][wa]
3. **“저장 안 함”의 주체를 화면에 씁니다.** 예를 들어 Anthropic은 일반 API 입출력을 원칙적으로 수신·생성 후 **30일 이내** 백엔드에서 삭제하고, 별도 계약·일부 기능·법적 사유 등의 예외를 둡니다. 따라서 서버·브라우저·API 공급자 각각에 대해 실제 조건을 적는 것이 정확합니다. [Anthropic 상용 데이터 보관 정책, 2026.07.01][ant]

## 6장. 그 밖의 위험

| 위험 | 관련 근거 | 이 프로젝트에서의 대응 |
|---|---|---|
| **참석 확정 오판으로 예약·회비 발생** | Huang 외의 2014년 인터뷰 연구에서 참가자 31명은 온라인 행사 응답과 실제 참석에 영향을 주는 요인으로 관계, 행사 성격, 연락 방식을 설명했습니다. 온라인 응답과 현장 참석 사이에 차이가 있습니다. [CSCW 연구][huang] | **(짐작)** 화면의 ‘확정’을 보고 총무가 숙소 인원이나 선결제 회비를 정할 수 있습니다. 결과를 **“입력한 발언을 전제로 반드시 참석”**으로 표시하고, 실제 예약용 명단에는 당사자 최종 회신을 받습니다. |
| **관계 조건이 ‘불참 책임’으로 읽힘** | Zou 외는 **2011년 7~9월 미국에서 만든 Doodle 투표 34만 건 이상**을 분석했습니다. 앞선 응답이 보이는 투표와 숨은 투표에서 시간대 선택 패턴이 달랐습니다. Partiful은 게스트에게 `Going/Maybe`는 보이되 `Can't Go` 명단은 숨깁니다. [Doodle 연구][zou] · [Partiful 공개 범위][partprivacy] | **(짐작)** `수빈이 가면 지현도 간다`를 공개하면 “수빈 때문에 지현이 안 온다”로 오독할 수 있습니다. 원문은 수빈이 안 올 때 지현의 선택을 정하지 않습니다. 전체 관계도를 자동 공개하기보다 질문 한 건의 근거만 표시하는 편이 적절합니다. |
| **단톡이 감시받는 느낌과 자기검열** | Mäkinen 외는 **핀란드 지식근로자 33명**에게 업무 단톡의 AI 팀원 시나리오를 제시해 인터뷰했습니다. 참여자들은 데이터 보안뿐 아니라 관리자가 어떻게 이용할지, AI의 역할이 어떻게 커질지를 우려했습니다. Slack은 허들 노트의 시작·중지·취소를 참석자에게 알립니다. [연구, 2025.12.23][makinen] · [Slack 운영 사례][huddle] | **(짐작)** 학생 단톡에서도 과거 발언이 개인별 약속으로 재분류되면 말하기를 꺼릴 수 있습니다. 첫 판의 수동 붙여넣기 범위를 유지하고, 분석 전에 대상 발언과 결과를 볼 사람을 확인하게 합니다. |
| **잘못 읽은 문장을 Lean이 정확하게 증명** | Wang 외는 대화 요약 결과에서 원대화와 사실이 어긋나는 오류를 분석했습니다. AWS도 자연어의 형식화와 그 뒤의 수학적 검증을 구분합니다. [EMNLP 연구][wang] · [AWS 검증 원리][awsstat] | `~면`과 `~때만`의 방향, 부정, 화자와 참석 당사자를 원문 옆에서 고칠 수 있게 합니다. 예시 m5에서 **말한 사람은 조교**, **불참 당사자는 교수님**, **원래 발언자는 문장만으로 미상**입니다. 이 셋을 한 사람으로 채우면 이후 증명이 맞아도 사용자 답은 틀립니다. |

**제시한 예시에서 바로 고칠 수 있는 표시가 하나 있습니다.** 전언을 끄고 준호 자신의 참석은 후보에서 제외하되, 교수님의 불참도 후보로 허용하고 한 개의 조건으로 센다면, 준호 참석의 최단 충분조건은 **동률**입니다.

| 충분조건 | 근거 |
|---|---|
| `{수빈 참석}` | m2로 지현 참석, m4로 준호 참석 |
| `{교수님 불참}` | m3로 수빈 참석, m2로 지현 참석, m4로 준호 참석 |

둘째 줄의 ‘교수님 불참’은 m5를 몰래 되살린 결론이 아니라 **질문에 대한 추가 가정**입니다. 따라서 화면에는 “유일한 조건”보다 **“가장 짧은 충분조건 중 하나”**가 정확합니다. 후보를 학생의 긍정 참석으로만 제한한다면 그 제한을 함께 표시하면 됩니다.

## 7장. 확인 못 한 것

- **같은 입력에 대한 실제 제품 성능.** 제품 문서·공개 예시를 비교했습니다. 각 유료 제품에 한국어 예시를 넣어 조건 보존율, 화자 오류율, 전언 정확도를 측정하지 않았습니다. 표의 ‘미확인’만으로 기능 부재나 성능 우열을 판단할 수 없습니다.
- **지역·버전별 비공개 기능.** 네이버 밴드의 단톡 AI 요약, Messenger의 WhatsApp식 미확인 메시지 요약, 일본 LINE WORKS 출처 기능의 한국판 동일 제공, WhatsApp의 한국 계정별 제공 상태는 확인하지 못했습니다. 별도 카나나 베타 종료 공지 원문도 **못 엶**입니다.
- **KIPRIS 검색 결과 목록·상세 본문.** 공식 검색 화면에 `(조건부*참석)*(메신저+초대)`, `다자간*회의*일정`, 출원번호 `1020220062835`를 조회했지만 결과 목록과 개별 상세 본문은 **못 엶**입니다. **검색 결과 0건이라는 뜻이 아닙니다.** 국내 두 건은 Google Patents에서 한국 공개공보 원문을 열어 확인했습니다. 전 세계·국내 미공개 출원, 모든 청구항과 권리 상태는 조사 범위 밖입니다. [KIPRIS 검색 화면][kipris] · [KIPRIS 상세 경로][kipdetail] · [KT][kt] · [케플러랩][kepler]
- **법 적용의 마지막 사실관계.** 비공개 한국 학생 단톡을 참여자가 내보내 이 방식으로 외부 LLM에 보내고 참석 관계까지 추론한 동일 사안의 공개 판결·개인정보위 결정은 찾지 못했습니다. 실제 서비스의 API 계약, 전송 국가, 재위탁자, 보관 기간도 아직 정해지지 않아 적법 근거를 하나로 확정할 수 없습니다.
- **피해의 국내 발생률과 판매 실적.** 한국 대학 단톡에서 잘못된 참석 판정 때문에 예약금 손실이나 관계 갈등이 얼마나 발생하는지 보여 주는 직접 통계는 찾지 못했습니다. Devpost는 제작자 설명, GitHub는 공개 코드·README, 상용 가격은 공개 판매 문서 기준입니다. 해커톤 구현의 재현, 실제 유료 호출·청구, 특허의 제품 상용화 여부는 검증하지 않았습니다.

## 출처 목록

날짜는 발표일·문서 갱신일·특허 공개일 또는 등록일입니다. 별도 날짜가 없는 도움말·가격표·저장소는 **2026.12.08 열람판**입니다. 링크는 원문으로 연결됩니다.

| 분야 | 만든 곳·날짜·문서 |
|---|---|
| 국내·일본 메신저 | 카카오, 2026.07.15 [카카오톡 6차 정기 업데이트][kakaosum], 2026.09.08 [카나나 인 카카오톡 서비스 설명][kananapr], [Kanana 이용하기][kanana], 2024.10.22 [그룹 AI 메이트 발표][kanaold]. ZDNet Korea, 2026.09.15 [카나나 앱·PC 서비스 종료 보도][kanaend]. LINE WORKS [タイムラインの確認][line]. 네이버웍스 [읽지 않은 메시지 요약][naverworks]. BAND [밴드 채팅 활용 가이드][bandchat]. |
| 해외 메신저 | Slack [Guide to AI features][slack], [Use AI to take huddle notes][huddle]. Microsoft [Copilot in Teams chats and channels][teams], [Facilitator in Teams meetings][facil]. Google [Collaborate with Gemini in Google Chat][gchat]. WhatsApp, 2025.06.25·10.13 갱신 [Private Message Summaries][wa]. Meta, 2026.06.05 [How to use Meta AI on Facebook and Messenger][mess], 2024.10.04·2025.06.26 갱신 [Facebook·Messenger 기능 발표][fb]. |
| 회의 도구 | Zoom [AI Meeting Summary][zoom]. Google [Take notes for me][gmeet], 2025.02.20 [Transcript citations in Google Meet][gmeetcite]. 네이버 [클로바노트 AI 요약][clova], [노트 편집][clovaedit]. Otter, 2026.07.27 [Action Items Overview][otter]. Fireflies [AI Meeting Summaries][fire]. Read AI [Meeting Reports][read]. Granola, 2026.05.07 [How AI extracts commitments from your notes][gran]. tl;dv, 2025.11.24 [AI Meeting Notes][tldv], [제품 설명][tldvprod]. Hemory Team, 2026.11.13 [How to Extract Action Items from a Meeting][hem]. |
| 일정 투표·예약 | When2meet [About][w2m]. Rallly, 2026.08.14 [A clearer way to vote on your phone][rallly]. Calendly, 2026.10.13 [Group event type overview][calendly]. Doodle, 2026.08.13 [If-need-be response][doodle], 2026.03.27 [Group poll limits][doodlecap], 2026.03.24 [Introduction to Sign-up Sheet][doodlesign]. Howbout, 2024.07.25 [그룹 계획과 Maybe 회신][howr], [Group availability][how]. |
| 행사 회신·국내 일정 | Partiful, 2026.06.16 [Guest Questionnaire와 날짜 투표][partq], [Maybe 설정][partm], [Guest list visibility][partprivacy]. Luma [Event Registration Process][luma], [Group Registration][lumag]. 카카오, 2024.08.13 [날짜 투표 결과를 톡캘린더 일정으로][kakaopoll], 2019.09.17 [톡캘린더 기능 출시][kakaocal]. BAND [일정 참석·대기자 가이드][bandcal], 2026.07.08 [밴드 캘린더 개편][bandnew]. |
| 특허 원문·검색 | Research In Motion, 2011 [Conditional acceptance of meeting requests][rim]. Opus Deli, 2017 [Conditional event ticketing and reservation][opus]. Qualcomm, 2015 [Dynamic group and event update method][qual]. Microsoft Technology Licensing, 2018 [Automatic extraction of commitments and requests][mspt]. KT, 2019 [회의 일정을 스케줄링하는 챗봇 서버, 메신저 서버 및 방법][kt]. 케플러랩, 2023 [다자간 회의 일정을 스케줄링하는 방법][kepler]. KIPRIS [특허 검색][kipris]. |
| 연구·공개 구현 | Kalia·Motahari-Nezhad·Bartolini·Singh, IEEE SCC 2013 [Monitoring Commitments in People-Driven Service Engagements][kalia]. Lee·Shoham, AAAI 2015 [Stable Invitations][stable]. 김군오, 2017 [소셜 네트워크에서 공동믿음의 형성과 추론][kim]. Lawless 외, ACM TiiS 2024 [“I Want It That Way”][meetmate]. Song·Ashktorab·Malone, 2025·2026 개정 [Togedule][toge], [저자 저장소][togegit]. Darshan Chheda, 2026.06.07 [Rally][rallyhack]. Sarina Mahmud 외, 2026.10.25 [leaveitto.tech][leave]. Austin Hwang [AI Scheduler][schedgit]. |
| 형식 검증 사업 | AWS [Amazon Bedrock Pricing][awsprice], [Automated Reasoning checks][aws], [판정 유형·규칙·시나리오][awsstat]. Imandra [CodeLogician][imandra], [Microsoft Marketplace 기업 상품][imarket]. Harmonic [Aristotle][harmonic], [공식 클라이언트][harmgit]. WritersLogic [SMT Contract & Policy Logic Prover][writer]. Forma [Technology][forma], [Pricing][formaprice]. |
| 한국 법령·판례 | 국가법령정보센터 [개인정보 보호법, 법률 제21445호, 2026.09.11 시행][pipa], [제28조의8][transfer]. [통신비밀보호법 제3조, 법률 제21989호, 2026.10.02 시행][wire], [제14조][wire14]. 대법원 [2016.10.13 선고 2016도8137][case16], [2021.08.26 선고 2021다236999][case21], [2024.02.29 선고 2023도8603][case24]. |
| 개인정보 지침·서비스 사례 | 개인정보보호위원회, 2021.04.28 [이루다 조사 결과 브리핑][iruda], 2025.08.22 [생성형 인공지능 개발·활용을 위한 개인정보 처리 안내서][pipc25], 2026.05.19 [생성형 AI 서비스 이용자를 위한 개인정보 보호 가이드][pipc26]. 카카오 [대화 내용을 저장하는 방법][kexport], 2025.12.06 시행 [카카오톡 운영정책][kpolicy], [개인정보보호 위반][kprivacy], [허용하지 않는 방법에 의한 서비스 이용][kabnormal]. 톡톡분석 [카카오톡 대화 내보내기와 개인정보][toktok]. Anthropic, 2026.07.01 [Commercial data retention][ant]. |
| 사회적 위험·요약 오류 | Huang 외, CSCW 2014 [De-Virtualizing Social Events][huang]. Zou 외, CSCW 2015 [Strategic Voting Behavior in Doodle Polls][zou]. Mäkinen·Koivula·Leppälä, 2025.12.23 [Knowledge workers’ perceptions of privacy and surveillance in group-based communicative AI][makinen]. Wang 외, EMNLP 2022 [Analyzing and Evaluating Faithfulness in Dialogue Summarization][wang]. |

[kakaosum]: https://www.kakaocorp.com/page/detail/12082
[kananapr]: https://www.kakaocorp.com/page/detail/12132
[kanana]: https://kanana.kakao.com/
[kanaold]: https://www.kakaocorp.com/page/detail/11293
[kanaend]: https://zdnet.co.kr/view/?no=20260915141629
[line]: https://help.worksmobile.com/ja/use-guides/aistudio/timeline/check-timeline/
[naverworks]: https://help.worksmobile.com/ko/use-guides/message/check-message/summary-unread-message/
[bandchat]: https://docs.band.us/d/promotion/chattingguide
[slack]: https://slack.com/help/articles/25076892548883-Guide-to-AI-features-in-Slack
[huddle]: https://slack.com/help/articles/31377193680019-Use-AI-to-take-huddle-notes-in-Slack
[teams]: https://support.microsoft.com/en-us/teams/copilot/how-to-use-microsoft-365-copilot-in-teams-chats-and-channels
[facil]: https://support.microsoft.com/en-us/teams/copilot/facilitator-in-microsoft-teams-meetings
[gchat]: https://support.google.com/chat/answer/15345722?hl=en
[wa]: https://blog.whatsapp.com/catch-up-on-conversations-with-private-message-summaries
[mess]: https://meta.ai/learn/ai-basics/how-to-use-meta-ai-on-facebook
[fb]: https://about.fb.com/news/2024/10/facebook-local-tab-messenger-communities-ai/
[zoom]: https://www.zoom.com/en/products/ai-assistant/features/ai-note-taking/features/ai-meeting-summary/
[gmeet]: https://support.google.com/meet/answer/14754931?hl=en
[gmeetcite]: https://workspaceupdates.googleblog.com/2025/02/transcript-citations-take-notes-for-me-google-meet.html
[clova]: https://help.naver.com/service/24269/contents/20568?lang=ko&osType=PC
[clovaedit]: https://help.naver.com/service/24269/contents/12829?osType=PC
[otter]: https://help.otter.ai/hc/en-us/articles/25983095114519-Action-Items-Overview
[fire]: https://guide.fireflies.ai/articles/9547055509-Fireflies-AI-Meeting-Summaries%3A-View%2C-Customise%2C-Expand%2C-Regenerate?lang=en
[read]: https://www.read.ai/meeting-reports
[gran]: https://www.granola.ai/blog/meeting-action-items-ai-extraction
[tldv]: https://support.tldv.io/en/articles/7198123-ai-meeting-notes
[tldvprod]: https://tldv.io/
[hem]: https://www.hemory.com/blog/workflows/extract-action-items-from-a-meeting/
[w2m]: https://www.when2meet.com/?About=
[rallly]: https://rallly.co/blog/mobile-voting-redesign
[calendly]: https://calendly.com/help/group-event-type-overview
[doodle]: https://help.doodle.com/en/articles/9457343-how-does-the-if-need-be-group-poll-response-work
[doodlecap]: https://help.doodle.com/en/articles/9457346-how-do-i-set-a-deadline-limit-participants-send-automatic-reminders-or-make-my-group-poll-hidden
[doodlesign]: https://help.doodle.com/en/articles/9943968-introduction-to-sign-up-sheet
[howr]: https://howbout.app/blog/group-planning/how-to-actually-see-all-your-friends-over-christmas-
[how]: https://howbout.app/get-help/group-availability
[partq]: https://help.partiful.com/en-us/articles/15525422-can-i-poll-or-survey-my-guests
[partm]: https://help.partiful.com/en-us/articles/15525363-how-do-i-turn-off-the-option-to-rsvp-maybe-on-my-event
[partprivacy]: https://help.partiful.com/en-us/articles/15525438-can-guests-see-who-s-been-invited-to-the-event
[luma]: https://help.luma.com/p/event-registration-process
[lumag]: https://help.luma.com/p/group-registration
[kakaopoll]: https://pc.kakao.com/talk/notices/ko/2854?agent=win32
[kakaocal]: https://www.kakaocorp.com/page/detail/8721
[bandcal]: https://docs.band.us/d/promotion/scheduleguide
[bandnew]: https://help.mobilecore.naver.com/notice/viewNotice.nhn?countryCode=KR&languageCode=ko_KR&noticeNo=5323&serviceCode=band
[rim]: https://patents.google.com/patent/US8019065B2/en
[opus]: https://patents.google.com/patent/US9734463B2/en
[kalia]: https://www.csc2.ncsu.edu/faculty/mpsingh/papers/societal/SCC-13-people.pdf
[qual]: https://patents.google.com/patent/EP2839683A2/en
[mspt]: https://patents.google.com/patent/EP3295389A1/en
[stable]: https://ojs.aaai.org/index.php/AAAI/article/view/9296
[meetmate]: https://arxiv.org/html/2312.06908v3
[kim]: https://society.kisti.re.kr/sv/SV_svpsbs03V.do?cn1=JAKO201718851431024&method=download#page=1
[kt]: https://patents.google.com/patent/KR20190005137A/ko
[kepler]: https://patents.google.com/patent/KR20230143899A/ko
[toge]: https://arxiv.org/abs/2505.01000
[togegit]: https://github.com/jyoonsong/togedule
[rallyhack]: https://devpost.com/software/rally-xmeygo
[leave]: https://devpost.com/software/leaveitto-tech
[schedgit]: https://github.com/austin-hwang/ai-scheduler
[writer]: https://agents.writerslogic.com/docs/smt-contract-prover/
[awsprice]: https://aws.amazon.com/bedrock/pricing/
[awsstat]: https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html
[aws]: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html
[imandra]: https://docs.imandra.ai/universe/code_logician/
[imarket]: https://marketplace.microsoft.com/en-us/product/imandra1785773746586.public_saas?tab=overview
[harmonic]: https://www.harmonic.fun/aristotle/
[harmgit]: https://github.com/harmonic-ai/aristotle
[forma]: https://formalogic.io/technology
[formaprice]: https://formalogic.io/pricing
[pipa]: https://www.law.go.kr/LSW/lsInfoR.do?ancYnChk=0&efYd=20260911&lsiSeq=283839
[transfer]: https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029334743
[iruda]: https://www.korea.kr/briefing/policyBriefingView.do?newsId=156449232
[pipc25]: https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=G010030040&nttId=11439
[pipc26]: https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12084
[wire]: https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1028764197
[wire14]: https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1035328205
[case16]: https://sc.scourt.go.kr/supreme/news/NewsViewAction2.work?gubun=4&searchOption=&searchWord=&seqnum=5381
[case21]: https://www.law.go.kr/LSW/precInfoP.do?precSeq=226957
[case24]: https://www.law.go.kr/LSW/precInfoP.do?evtNo=2023%EB%8F%848603
[kexport]: https://cs.kakao.com/helps_html/1073209354?locale=ko&service=8
[kpolicy]: https://talksafety.kakao.com/policy
[kprivacy]: https://talksafety.kakao.com/policy/usersafety/privacyviolations
[kabnormal]: https://talksafety.kakao.com/policy/stability/abnormalusage
[toktok]: https://kakaotalk.goddaehee.co.kr/guide/export-privacy
[ant]: https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data
[huang]: https://scholars.lib.ntu.edu.tw/entities/publication/82d57d41-7c13-469b-a772-0e878416cfa4
[zou]: https://parkes.seas.harvard.edu/sites/g/files/omnuum8711/files/2025-05/zou_cscw15.pdf
[makinen]: https://researchportal.tuni.fi/en/publications/this-might-sound-like-im-wearing-a-tinfoil-hat-knowledge-workers-/
[wang]: https://aclanthology.org/2022.emnlp-main.325/
[kipris]: https://www.kipris.or.kr/khome/search/searchResult.do?tab=patent&searchKind=totalSearch&queryText=%EB%8B%A4%EC%9E%90%EA%B0%84%2A%ED%9A%8C%EC%9D%98%2A%EC%9D%BC%EC%A0%95&expression=%EB%8B%A4%EC%9E%90%EA%B0%84%2A%ED%9A%8C%EC%9D%98%2A%EC%9D%BC%EC%A0%95
[kipdetail]: https://www.kipris.or.kr/khome/detail/newWindow.do?applno=1020220062835&right=kpat