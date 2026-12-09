**12/23 발표에는 ‘내 PC에서 여는 웹 화면 + 같은 판정기를 호출하는 로컬 stdio MCP’ 조합을 권합니다.** 웹에서는 관객이 원문과 근거를 볼 수 있고, Claude Code에서는 다른 AI가 같은 입력으로 같은 판정을 얻는 모습을 보여 줄 수 있습니다. 12/20까지 MCP 도구 하나만 완성할 여력이 있다면 `judge_case`가 우선입니다.

**발표 뒤 사람이 쓰는 서비스의 첫 후보는 ‘필요한 대화만 붙여 넣거나 내보낸 파일을 선택하는 웹’입니다.** 카카오톡에는 제휴 봇을 단체방에 초대하는 공식 경로가 있습니다. 다만 공식 웹훅이 전달하는 것은 사용자가 **봇에게 보낸 메시지**입니다. 기존 방의 일반 발언과 과거 기록 전체를 읽는 공개 API는 확인하지 못했습니다. 이 프로젝트에서는 봇 초대 가능성보다 **판정에 필요한 발언을 빠짐없이 얻을 수 있는지**가 더 중요한 선택 기준입니다. [카카오톡 봇 이용 안내][kb] · [채팅방 이벤트 웹훅][kw] · [대화 내보내기 도움말][ke]

## 1장. 형태별 비교

확인 기준일은 **2026-12-08**입니다. 표의 마감 평가는 모두 **(짐작)**입니다. 2인이 한국어 추출·진리표·Lean 핵심을 먼저 완성하고, **각 후보 하나를 추가**한다고 가정했습니다. ‘가능’은 발표용 시제품 기준입니다. 외부 심사나 스토어 공개까지 포함하는 경우에는 따로 적었습니다.

### 1.1 AI와 카카오에서 쓰는 형태

| 후보 | 가. 사용자 흐름 | 나. 원문을 얻는 방법과 허용 범위 | 다. 추가로 만들 것 | 라. 12/20까지 (짐작) | 마. 개인정보·보안 | 바. 비슷한 제품 |
|---|---|---|---|---|---|---|
| **로컬 MCP · stdio** | 사용자가 Claude Code 등에 대화를 붙인다. AI가 칸을 채워 PC의 판정기를 부른다. | 호스트가 호출 인자에 넣은 데이터만 서버가 받는다. MCP 연결 자체에는 채팅 기록 읽기 권한이 없다. [MCP 아키텍처][ma] | 기존 판정 함수의 MCP 래퍼, 실행 명령, 입출력 스키마 | **높음.** 한 호스트와 `judge_case`에 집중 | 로컬 프로세스는 사용자 계정 권한으로 실행된다. 클라우드 AI에 붙인 원문은 그 AI에도 전달된다. | [lean-lsp-mcp][leanrepo] |
| **원격 MCP · Streamable HTTP** | 다른 AI나 다른 PC가 같은 URL에 접속해 판정한다. | 호출자가 넘긴 칸이나 대화만 받는다. 메신저 기록을 가져오려면 별도 권한이 필요하다. [전송 사양][mt] · [인증 사양][mau] | HTTPS 배포, 인증, 요청 크기·연산시간 제한, Lean 실행 환경 | **중간.** 공개 예문 서버는 가능. 실대화 운영은 별도 | 서버·프록시·오류 로그에 원문이 남을 수 있다. 사용자 간 요청 격리 필요 | [Imandra Universe MCP][imcp] |
| **MCP Apps / OpenAI Apps SDK** | AI 답변 아래에서 참석자 표를 보고 전언을 켜거나 근거 번호를 누른다. | 일반 MCP와 같은 입력 경로다. 호스트가 지원할 때 도구 결과와 연결된 HTML을 대화 안에 표시한다. [MCP Apps][mui] · [Apps SDK][oasdk] | 화면 리소스, 호스트와의 통신, 화면을 못 여는 클라이언트용 텍스트 결과 | **중간~낮음.** 한 호스트의 결과 카드까지. 기존 웹과 이중 구현 부담 | 화면에 넘긴 데이터와 모델에 넘긴 데이터를 점검해야 한다. 외부 스크립트·이미지 요청도 노출 경로다. | [MCP Apps의 Excalidraw 사례][muirepo] |
| **Agent Skill** | `/attendance`를 실행하거나 AI가 요청에 맞는 Skill을 고른다. 지침에 따라 추출 후 MCP를 호출한다. | 현재 대화, 사용자가 준 파일, 호스트가 허용한 도구를 이용한다. `SKILL.md` 설치로 메신저 권한이 늘어나지는 않는다. [Agent Skills 사양][aspec] · [Claude Code Skills][askill] | 추출 규칙, `~면/~때만` 예시, 전언 처리, 도구 호출·오류 처리 지침 | **높음.** 기존 코드를 호출하는 작은 Skill | 자동 선택과 지침 준수에 편차가 있다. 동봉한 스크립트에는 실행 권한 문제가 따른다. | [Anthropic 문서 처리 Skills][askillsrepo] |
| **카카오 PlayMCP** | 개발자가 서버를 임시 등록한다. 사용자는 PlayMCP 채팅이나 도구함을 연결한 AI에서 판정한다. | 원격 도구에 넘긴 입력을 받는다. 공식 예시의 ‘카카오톡 나와의 채팅방’과 일반 단체방 기록은 별개다. [카카오 기술 문서][kp] · [도구함 활용 사례][kplay26] | 원격 서버, 도구 설명, 등록 정보, 공개 시 심사 | **중간.** 원격 서버가 있으면 비공개 테스트 가능. 공개 시점 미확정 | PlayMCP·선택한 AI·우리 서버 중 어디에 어떤 데이터가 가는지 안내해야 한다. | 카카오맵·톡캘린더 MCP |
| **카나나 인 카카오톡** | 이용자가 카카오톡에서 카나나를 켜면 대화 맥락에 맞는 일정·장소 제안을 받는다. | 약관상 카나나의 온디바이스 모델이 대화 맥락을 처리한다. 대학 팀이 같은 원문을 받아 판정기를 넣는 공개 인터페이스는 확인하지 못했다. [서비스 약관][kanterms] · [카카오 발표][kan26] | 외부 연동 경로 또는 제휴가 먼저 필요 | **낮음.** 발표의 비교 사례로 적합 | 약관은 응답 생성에 필요한 컨텍스트·연동 정보를 제3자 AI 모델에 전송할 수 있다고 명시한다. | 카나나 선톡·일정 브리핑 |
| **카카오톡 채널 챗봇 · 오픈빌더** | 사용자가 우리 채널과 대화하며 필요한 발언을 복사해 보낸다. | 스킬 서버의 `userRequest.utterance`는 봇에 전달된 사용자 발화다. 기존 친구 단체방의 앞선 발언은 따라오지 않는다. [카카오비즈니스 스킬 가이드][kchannel] | 채널, 블록, 스킬 서버, 긴 계산의 콜백, 답변 말풍선 | **중간.** 붙여 넣은 발화 판정까지 | 상담 채널에 다른 참여자의 말을 복사하게 된다. 운영자·서버에 보이는 범위를 안내해야 한다. | [카나나 상담매니저][kmanager] |
| **카카오톡 단체방 제휴 봇 API** | 지원 방에 봇을 초대하고 `@봇`을 불러 요청한다. | 일반·오픈·팀 채팅을 공식 지원한다. 웹훅/게이트웨이의 `MESSAGE_CREATE`는 봇에 보낸 발화를 전달한다. 일반 메시지 전수 수신이나 과거 기록 조회는 공개 명세에서 확인하지 못했다. [이용 안내][kb] · [웹훅][kw] | 제휴, 앱·봇 토큰, 웹훅 또는 웹소켓, 입력 범위를 정하는 대화 방식 | **낮음.** 카카오는 제휴 제안을 **30일 내 회신**한다고 안내한다. 12/20 전 승인에 기대기 어렵다. | 봇 호출문에도 제3자 정보가 포함될 수 있다. 답변은 방 참여자에게 공개된다. | [카카오톡의 `@ChatGPT` 챗봇][kgpt] |

카카오 관련해서는 두 가지를 더 구분할 필요가 있습니다. **독립 카나나 앱·PC 서비스**에는 2026-10-15 종료가 공지됐습니다. 현재 카카오톡 내 카나나를 별도 앱의 그룹방 개발 플랫폼으로 잡으면 일정이 어긋납니다. 한편 2026년 카카오는 **PlayMCP 공모전 선발작을 Kakao Tools로 카카오톡 이용자에게 공개하는 경로**도 운영했습니다. 이는 외부 도구를 배포한 선례이고, 단체방 원문 접근을 허가한 선례로 볼 근거는 없습니다. [종료 공지 캡처를 실은 보도][kanclose] · [카카오 공모전 발표][kcontest]

### 1.2 다른 메신저 봇

| 후보 | 가. 사용자 흐름 | 나. 원문·권한 | 다. 추가로 만들 것 | 라. 12/20까지 (짐작) | 마. 개인정보·보안 | 바. 비슷한 제품 |
|---|---|---|---|---|---|---|
| **Discord** | 시험 서버의 지정 채널에 봇을 넣고 `/판정`을 실행한다. | 일반 본문에는 `MESSAGE_CONTENT`가 필요하다. 기록 조회에는 `VIEW_CHANNEL`·`READ_MESSAGE_HISTORY`도 필요하다. Intent가 없어도 봇과의 DM, 봇 멘션, 봇이 보낸 메시지, 사용자가 메시지 메뉴 명령으로 지정한 메시지에는 예외가 있다. [Gateway][dg] · [기록 조회][dh] | 봇 설정·초대, 채널·범위 선택, 메시지 ID 연결 | **높음~중간.** 소규모 시험 서버 한 곳 | API 본문으로 모델을 훈련하려면 Discord의 명시적 허가가 필요하다. 개발자 정책은 스크래핑도 금지한다. [개발자 정책][dp] | [sesh 일정·참석 봇][sesh] |
| **Slack** | 앱을 채널에 초대하고, 선택한 구간이나 스레드의 참석을 판정한다. | 봇 토큰은 봇이 참여한 대화에서 관련 scope가 있어야 한다. 공개 채널 `channels:history`, 비공개 `groups:history`, DM `im:history`, 그룹 DM `mpim:history`. 기록은 `conversations.history`, 스레드는 `conversations.replies`다. [기록][sh] · [스레드][sr] | OAuth 설치, scope, 스레드·페이지 처리, 속도 제한 대응 | **중간.** 내부 시험 워크스페이스 한 곳 | 외부 제공 앱은 설치 조직의 명시적 승인이 필요하다. 약관은 타 조직 데이터의 LLM 훈련·무단 대량 반출을 제한한다. [API 약관][st] | [Simple Poll][spoll] |
| **Telegram** | 그룹에 봇을 넣고 명령이나 답장으로 분석할 발언을 지정한다. | 기본 privacy mode는 봇용 명령·답장 등을 받는다. 관리자 봇 또는 privacy mode를 끄고 다시 추가한 봇은 일반 참여자의 새 메시지도 받는다. 과거 기록 가져오기와는 다른 기능이다. [Bot Features][tg] | BotFather 설정, 업데이트 수신, 요청별 입력 범위 | **높음.** 명시적으로 제출한 예문 기준 | 공개방 수집을 통한 AI 제품·데이터셋 구축은 제한된다. 직접 제출과 고지·개별 동의 요건이 있고, AI 이용 예외는 해당 대화와 콘텐츠에 한정된다. [봇 약관 §4.3][tgt] · [콘텐츠 약관][tgc] | [Telegram 그룹 투표][tgp] |
| **LINE** | 그룹에 공식 계정을 초대하고 참석 질문을 보낸다. | Messaging API의 그룹 참여 설정은 기본 꺼짐이다. 켜고 초대하면 그룹 메시지 웹훅을 받는다. 한 그룹에 공식 계정은 동시에 하나다. 과거 인용 메시지도 ID만으로 본문을 다시 받을 수 없다. [그룹 문서][lg] · [웹훅][lw] | 공식 계정, Messaging API 채널, 웹훅 서명 검증, 발송 취소 처리 | **중간.** 시험 그룹 한 곳 | 그룹의 다른 사람 발언도 들어온다. 이용 목적 고지·보관기간·제3자 제공 조건을 확인해야 한다. [User Data Policy][lp] | [LINE Schedule][lsched] |
| **네이버 밴드** | 밴드 게시글과 댓글로 참석 의사를 받고 해당 글을 분석한다. | 공개 Open API에 게시글·댓글 조회가 있다. 밴드 **채팅방 메시지**를 읽는 API는 공개 목록에서 확인하지 못했다. 신규 서비스는 2025-09-15부터 OAuth Client ID·Secret 발급 전 사전 심사를 받는다. [API 목록][ba] · [심사 공지][bn] | OAuth, 게시글·댓글을 발언으로 변환, 심사 | **중간~낮음.** 승인된 앱이 있으면 게시판 시제품 가능 | 비공개 밴드 글과 댓글의 열람 범위를 유지해야 한다. | [BAND 행사 RSVP·출석부][bguide] |

**디스코드와 슬랙은 오래된 수치가 특히 오해를 부릅니다.**

- **Discord**는 2026-06-10에 특권 Intent 심사 기준을 변경했습니다. 설치된 서버 전체에서 **앱에 접근할 수 있는 고유 사용자 10,000명**에 도달하면 심사 대상입니다. 이전 기준은 서버 100개였습니다. 심사 대상 앱은 통지 뒤 90일 안에 신청하고, 승인 접근권은 매년 재심사를 받습니다. 단체방 참여자 수가 적어도 여러 서버에 배포하면 합산됩니다. [변경 발표][dnew] · [심사 절차][dreview]
- **Slack**의 개정 공지에 따르면, 2025-05-29부터 **Marketplace 밖에서 상업 배포하는 신규 앱과 기존 앱의 신규 설치**에는 두 기록 API 각각 **워크스페이스·앱당 분당 1회, 요청당 최대 15개**가 적용됩니다. 내부 고객 제작 앱과 Marketplace 승인 앱은 이 인하 대상에서 제외됩니다. 같은 공지의 현재판은 종전 비등재 배포 앱의 **기존 설치에도 새 제한을 적용하지 않는다**고 명시합니다. 공개 상업 배포는 별도로 Marketplace 계약 또는 파트너 계약도 확인해야 합니다. [개정 공지·FAQ][slimit] · [제한 산정 단위][srate] · [현행 약관][st]

### 1.3 웹·모바일·확장·가드레일

| 후보 | 가. 사용자 흐름 | 나. 원문·허용 범위 | 다. 추가로 만들 것 | 라. 12/20까지 (짐작) | 마. 개인정보·보안 | 바. 비슷한 제품 |
|---|---|---|---|---|---|---|
| **웹 · 붙여 넣기** | 조율에 필요한 발언만 복사하고 사람과 질문을 고른다. | 사용자가 직접 제출한다. 메신저 API나 방 접근 권한이 필요 없다. | 기존 화면에 발언 번호·해석 미리보기 | **가장 높음.** 현재 첫 판 범위 | 복사한 범위 밖의 조건은 계산할 수 없다. 외부 LLM을 쓰면 로컬 웹에서도 전송이 발생한다. | [브라우저에서 처리하는 카톡 대화 분석기][kfileobs] |
| **웹 · 내보낸 파일 선택** | `.txt` 등을 선택하고, 분석할 구간을 잘라 확인한다. | 사용자가 메신저에서 내보내고 브라우저 파일 선택기로 전달한다. 브라우저 안에서 먼저 읽을 수 있다. [카카오 내보내기][ke] · [W3C File API][fileapi] | 형식 감지, 여러 줄 메시지 처리, 미리보기 | **높음**은 Windows TXT 한 형식. 기기 전체 지원은 **중간 이하** | 파일 전체에는 수개월치 사담·이름·첨부 흔적이 섞일 수 있다. 구간 선택을 서버 전송보다 앞에 둔다. | [Mayalibrarywiki 카카오톡 대화 분석기][kfileobs] |
| **공개 HTTP API** | 다른 서비스가 `POST /v1/judge`로 칸과 질문을 보내 JSON을 받는다. | 호출 서비스가 권한을 갖고 받은 데이터만 제출한다. 우리 API 키가 원래 메신저의 접근권을 대신하지 않는다. | 버전 규약, 인증, 요청 제한, 오류 코드, Lean 작업 제한 | **중간.** 명세·시험 엔드포인트 가능 | 원문 대신 가명 칸을 받는 설계가 가능하다. 요청 본문 로그·키 유출·고비용 요청에 주의 | [AWS Bedrock `ApplyGuardrail` API][awsapi] |
| **모바일 공유 시트** | 내보낸 파일을 ‘공유 → 우리 앱’으로 보낸다. | Android는 `ACTION_SEND`와 MIME 형식, iOS는 Share Extension으로 사용자가 고른 내용을 받는다. 내보내기 화면이 메일만 지원하면 저장 후 파일 앱에서 공유한다. [Android][andshare] · [Apple][iosshare] · [카카오][ke] | OS별 수신부, 파일 URI·첨부 처리, 구간 선택 | **중간**은 Android 한 기기. 양대 OS 배포는 **낮음** | 임시 파일과 공유 미리보기에 원문이 남을 수 있다. | [Readwise Reader의 파일 공유][reader] |
| **Android 알림 읽기** | 사용자가 알림 접근을 허용하면 새로 뜬 알림에서 문장을 추출한다. | `NotificationListenerService`가 받는 것은 OS 알림이다. 무음·미리보기 숨김·잘린 알림·과거 발언 때문에 대화 복원이 불완전하다. Android 15부터 신뢰되지 않은 리스너에는 감지된 OTP 내용도 가려진다. [API][anotify] · [Android 15][a15] | 상시 리스너, 앱 필터, 중복·누락 처리, 권한 설명 | **기술 실험은 중간, 판정 서비스로는 낮음** | 타 앱 알림까지 접근 범위가 커진다. 누락된 불참 조건 하나가 판정도 바꾼다. [Google Play 사용자 데이터 정책][gplay] | [Pixel 알림 기록][pixel] |
| **브라우저 확장** | 웹 메신저에서 발언 범위를 선택하고 확장 버튼을 누른다. | Chrome `activeTab`은 사용자 동작 뒤 현재 탭에 임시 접근을 허용한다. 화면에 로드되지 않은 기록이나 PC 네이티브 앱은 이 경로로 얻을 수 없다. 해당 메신저의 수집 약관도 적용된다. [Chrome][active] · [스토어 정책][cws] | 선택 영역 처리, 지원 사이트별 작성자·본문 매핑 | **중간**은 한 웹 화면의 선택 텍스트. 여러 메신저는 **낮음** | 탭 전체에 대한 접근, DOM 변경, 가상 스크롤 누락 위험. Discord 등 스크래핑 금지 플랫폼에 적용하기 어렵다. [Discord 정책][dp] | [Summarize On Select][selectext] |
| **LLM 답 검증기 · 가드레일** | 다른 LLM이 쓴 참석자 답을 넘기면 사람별로 ‘일치·반대·확정 근거 부족’을 돌려준다. | 호출자가 같은 대화 또는 확정된 칸과 초안 답을 함께 제공한다. 우리 쪽에서 메신저를 읽을 필요가 없다. | 초안 답의 주장 추출 또는 구조화 입력, 사람별 대조, 충돌 처리 | **높음**은 구조화 답 비교. 자유문장 전반은 **중간** | 초안과 판정기가 같은 잘못된 칸을 공유하면 오류를 놓친다. 원문·초안을 모두 외부에 보내면 노출량도 늘어난다. | [AWS Automated Reasoning checks][aws] |

**카카오 내보내기 형식.** 카카오 고객센터는 Windows와 Mac 모두 **TXT로 저장**한다고 안내합니다. Windows는 채팅방 메뉴의 ‘대화 내용 → 대화 내보내기’ 또는 `Ctrl+S`입니다. Android는 ‘텍스트만 보내기 / 모든 메시지 내부저장소에 저장’, iOS는 ‘텍스트 메시지만 보내기 / 모든 메시지 도큐멘트로 저장하기’로 나뉩니다. 한편 독립 분석기 운영자는 **2023년 Mac 실파일 한 건에서 `Date,User,Message` CSV**를 확인했다고 기록했습니다. 운영자의 형식 조사 원문은 열었고 해당 CSV 첨부 원본은 **못 엶**입니다. 첫 파일 버전은 Windows TXT를 명시 지원하고, 다른 파일은 형식 감지와 미리보기를 통과한 경우에만 받는 편이 타당합니다. 줄 단위로 번호를 붙이면 여러 줄짜리 발언의 근거 번호가 틀어지므로 **메시지로 묶은 뒤** `m1`, `m2`를 부여해야 합니다. [카카오 공식 도움말][ke] · [기기별 형식과 시험 자료][kfileobs]

## 2장. MCP 자세히

### 2.1 최신 사양과 프로젝트에서 쓸 기능

**2026-12-08에 공식 Versioning 문서가 `Current`로 표시한 판은 `2026-07-28`입니다.** `2025-06-18`에 구조화된 도구 출력·elicitation·도구 결과의 리소스 링크가 추가됐습니다. `2025-11-25`에는 URL 방식 elicitation과 JSON Schema 2020-12 기본 방언이 추가됐습니다. `2026-07-28`은 프로토콜을 무상태 요청 중심으로 바꿨습니다. 현재판을 근거로 설계하되, 시연 PC에서는 실제 호스트와 SDK가 공통으로 지원하는 판을 고정하는 것이 좋습니다. [현재 판][mv] · [2025-06 변경][m06] · [2025-11 변경][m11] · [2026-07 릴리스][m26]

| 사양 기능 | 프로젝트에서 쓸 곳 | 지원 차이·주의점 |
|---|---|---|
| **Tools · `outputSchema`** | `judge_case`가 `structuredContent`에 판정·근거 번호·검증 상태를 반환한다. 웹과 가드레일은 이 값을 직접 읽는다. | 스키마를 선언한 서버는 그에 맞는 결과를 내야 하고 클라이언트는 검증하는 것이 권고된다. 호환용 `content` 텍스트에도 같은 JSON을 직렬화한다. **LLM이 올바른 칸을 채웠는지**는 별도 검사가 필요하다. [Tools][mtools] |
| **Resources** | `attendance://rules/v1`에 `~면/~때만`, 전언, 미정의 의미를 읽기 전용으로 제공한다. 공개 시연 예문도 별도 URI로 제공할 수 있다. | 호스트가 리소스를 읽을지 결정한다. 실제 단체방 원문을 서버의 공개 리소스 목록에 두지 않는다. [Resources][mres] |
| **Prompts** | `review_attendance` 템플릿으로 ‘칸 검토 → 사람 선택 → 판정 호출 → 근거 표시’ 절차를 제공한다. | 사용자가 고르는 템플릿이다. 템플릿 선택만으로 도구 호출 성공을 보장하지 않는다. [Prompts][mprom] |
| **Elicitation** | ‘여기서 “나”는 지현인가요?’처럼 발언 하나의 주체를 선택하게 한다. 거절·취소하면 ‘해석 확인 필요’로 돌려준다. | 지원 호스트에서만 사용한다. 미지원 호스트는 웹 수정 화면으로 연결한다. 현재판은 `input_required`를 반환하고 클라이언트가 답을 실어 재요청하는 방식이다. 폼으로 암호·API 키를 요구하면 안 된다. [Elicitation][meli] · [현행 요청 흐름][m26] |
| **MCP Apps** | `judge_case`의 `_meta.ui.resourceUri`를 `ui://attendance/result`에 연결한다. 전언 양쪽 판정과 근거 발언을 펼쳐 본다. | 호스트가 샌드박스 iframe에서 표시하는 선택 확장이다. 화면이 없어도 세 도구의 JSON만으로 사용할 수 있게 한다. [MCP Apps 개요][mui] |

### 2.2 도구 설계

**원문에서 한 번 추출한 칸을 고정하고, 세 도구가 같은 칸을 받게 하는 설계**를 제안합니다. 웹에서는 사용자가 해석을 확인한 시점에 고정합니다. 다른 AI에서는 Skill이 원문에 번호를 붙여 한 번 추출합니다. 판정 뒤 설명을 만들 때 다시 원문을 해석하면, 근거가 처음 계산과 달라질 수 있습니다.

| 도구 이름 | 모델에 보여 줄 설명 문장 | 입력 스키마 | 출력 스키마 |
|---|---|---|---|
| `judge_case` | “특정 사람의 참석·불참이 주어진 발언에서 확정되는지 물을 때 호출합니다. 전언 포함과 제외 판정을 모두 반환합니다.” | `JudgeIn` · 고정된 칸, 질문 명제 | `JudgeOut` · 두 판정 각각의 상태, 근거 메시지, Lean 상태, 필요 시 가능한 배정 |
| `find_condition` | “특정 사람의 참석·불참을 확정할 추가 조건을 물을 때 호출합니다. 허용한 후보 안에서 조건 수가 가장 적은 모든 답을 찾습니다.” | `FindIn` · 같은 칸, 목표, 전언 사용 여부, 가정해도 되는 후보 | `FindOut` · 이미 확정/찾음/없음/전제 충돌, 최단 길이, 조건별 근거 |
| `explain_premises` | “지정한 메시지를 어떤 한국어 문장과 명제식으로 옮겼는지, 누가 말했고 전언 때문에 제외됐는지 보여 줍니다.” | `ExplainIn` · 같은 칸, 메시지 번호, 전언 사용 여부 | `ExplainOut` · 메시지별 화자·원출처·채택 여부·규칙으로 생성한 문장과 식 |

아래는 **세 도구의 입력·출력 JSON Schema 2020-12**입니다. 등록할 때 표에 적힌 정의를 각 `inputSchema`·`outputSchema`의 루트로 쓰고, 거기서 참조하는 `$defs`를 함께 넣습니다. `+p3`은 사람 `p3`의 참석, `-p3`은 불참입니다. 실제 이름과 원문은 화면 쪽에서 보관할 수 있습니다.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$defs": {
    "Person": {"type":"string","pattern":"^p[1-9][0-9]*$"},
    "Mid": {"type":"string","pattern":"^m[1-9][0-9]*$"},
    "Lit": {"type":"string","pattern":"^[+-]p[1-9][0-9]*$"},
    "Mids": {"type":"array","items":{"$ref":"#/$defs/Mid"},"uniqueItems":true},
    "Lits": {"type":"array","items":{"$ref":"#/$defs/Lit"},"uniqueItems":true},
    "Source": {"anyOf":[{"$ref":"#/$defs/Person"},{"type":"null"}]},
    "Lean": {"enum":["verified","failed","not_run"]},

    "Slot": {
      "type":"object","additionalProperties":false,
      "required":["mid","claim","kind","join","conditions","reported","source"],
      "properties":{
        "mid":{"$ref":"#/$defs/Mid"}, "claim":{"$ref":"#/$defs/Lit"},
        "kind":{"enum":["fact","if","only_if"]}, "join":{"enum":["all","any"]},
        "conditions":{"$ref":"#/$defs/Lits"},
        "reported":{"type":"boolean"}, "source":{"$ref":"#/$defs/Source"}
      }
    },
    "Case": {
      "type":"object","additionalProperties":false,
      "required":["people","speakers","slots"],
      "properties":{
        "people":{"type":"array","items":{"$ref":"#/$defs/Person"},"uniqueItems":true},
        "speakers":{"type":"object","propertyNames":{"$ref":"#/$defs/Mid"},
                    "additionalProperties":{"$ref":"#/$defs/Person"}},
        "slots":{"type":"array","items":{"$ref":"#/$defs/Slot"}}
      }
    },

    "JudgeIn": {
      "type":"object","additionalProperties":false,"required":["case","target"],
      "properties":{"case":{"$ref":"#/$defs/Case"},"target":{"$ref":"#/$defs/Lit"}}
    },
    "Verdict": {
      "type":"object","additionalProperties":false,"required":["state","mids","lean"],
      "properties":{
        "state":{"enum":["entailed","refuted","undetermined","conflict"]},
        "mids":{"$ref":"#/$defs/Mids"}, "lean":{"$ref":"#/$defs/Lean"},
        "models":{"type":"array","items":{"$ref":"#/$defs/Lits"}}
      }
    },
    "JudgeOut": {
      "type":"object","additionalProperties":false,"required":["with_reports","without_reports"],
      "properties":{
        "with_reports":{"$ref":"#/$defs/Verdict"},
        "without_reports":{"$ref":"#/$defs/Verdict"}
      }
    },

    "FindIn": {
      "type":"object","additionalProperties":false,
      "required":["case","target","use_reports","candidates"],
      "properties":{
        "case":{"$ref":"#/$defs/Case"}, "target":{"$ref":"#/$defs/Lit"},
        "use_reports":{"type":"boolean"}, "candidates":{"$ref":"#/$defs/Lits"}
      }
    },
    "Solution": {
      "type":"object","additionalProperties":false,"required":["conditions","mids"],
      "properties":{"conditions":{"$ref":"#/$defs/Lits"},"mids":{"$ref":"#/$defs/Mids"}}
    },
    "FindOut": {
      "type":"object","additionalProperties":false,
      "required":["state","min_size","solutions","conflict_mids","lean"],
      "properties":{
        "state":{"enum":["already","found","none","conflict"]},
        "min_size":{"type":["integer","null"],"minimum":0},
        "solutions":{"type":"array","items":{"$ref":"#/$defs/Solution"}},
        "conflict_mids":{"$ref":"#/$defs/Mids"}, "lean":{"$ref":"#/$defs/Lean"}
      }
    },

    "ExplainIn": {
      "type":"object","additionalProperties":false,"required":["case","mids","use_reports"],
      "properties":{
        "case":{"$ref":"#/$defs/Case"}, "mids":{"$ref":"#/$defs/Mids"},
        "use_reports":{"type":"boolean"}
      }
    },
    "Premise": {
      "type":"object","additionalProperties":false,
      "required":["mid","speaker","source","reported","active","sentence","formula"],
      "properties":{
        "mid":{"$ref":"#/$defs/Mid"}, "speaker":{"$ref":"#/$defs/Person"},
        "source":{"$ref":"#/$defs/Source"}, "reported":{"type":"boolean"},
        "active":{"type":"boolean"}, "sentence":{"type":"string"}, "formula":{"type":"string"}
      }
    },
    "ExplainOut": {
      "type":"object","additionalProperties":false,"required":["premises"],
      "properties":{"premises":{"type":"array","items":{"$ref":"#/$defs/Premise"}}}
    }
  }
}
```

JSON 모양 검사 뒤에는 다음 **의미 검사**가 필요합니다.

- **메시지와 사람.** `speakers`는 원문에서 확정한 `메시지 번호 → 화자` 표입니다. 모든 `mid`가 그 표에 있고, 화자·목표·조건의 사람이 `people`에 있는지 검사합니다. m1처럼 질문만 한 사람도 목록에 남깁니다. m5의 **화자는 조교**, **불참의 대상은 교수님**입니다. 조교가 누구에게 들었는지 명시되지 않았으므로 원출처 `source`는 `null`이 맞습니다.
- **방향과 부정.** `fact`는 조건이 비어야 하고 `if`와 `only_if`는 조건이 있어야 합니다. 조건 목록을 결합한 식을 C, 참석·불참 주장을 A라 하면 `if`는 `C → A`, `only_if`는 `A → C`입니다. 사람이름에 이어 부정 위치와 화살표를 화면에 보여 주면 잘못 채운 칸을 발견하기 쉽습니다.
- **네 가지 판정.** 먼저 Γ가 만족 가능한지 검사합니다. 불가능하면 `conflict`와 함께 동시에 성립할 수 없는 발언 집합을 반환합니다. 가능할 때 `Γ ∧ ¬φ`가 불가능하면 `entailed`, `Γ ∧ φ`가 불가능하면 `refuted`, 둘 다 가능하면 `undetermined`입니다. 미정에는 φ가 참인 배정과 거짓인 배정을 하나씩 보여 줄 수 있습니다.
- **최단 조건.** `Γ ∧ ψ`가 만족 가능하면서 `Γ ∧ ψ ⊨ φ`여야 합니다. 후보에서 목표와 그 부정을 빼고, 가정 개수가 적은 순서로 검사합니다. 최초 성공 길이의 동률을 모두 반환합니다. 이미 확정이면 길이 0, 후보를 다 봐도 없으면 `none`입니다. 시간 초과는 `none`이나 `undetermined`와 구별하는 실행 오류입니다.
- **검증 표시.** `verified`는 고정된 Γ와 목표로 만든 검증을 Lean이 통과했을 때만 표시합니다. 실패·미실행은 별도 상태입니다. 최소성까지 Lean으로 확인했는지, 충분성은 Lean으로 확인하고 최소성은 진리표 열거로 확인했는지도 결과 설명에 구분해 적는 편이 정확합니다.

**제공하신 예문을 직접 진리표로 대조한 결과**입니다. 아래는 이번 조사에서 열거한 결과이며, 팀의 Lean 실행 결과는 4장에 구분했습니다.

| 준호에 대한 요청 | 결과 | 근거 |
|---|---|---|
| 전언 포함 판정 | **반드시 참석** | m5 교수 불참 → m3 수빈 참석 → m2 지현 참석 → m4 준호 참석 |
| 전언 제외 판정 | **미정** | 교수 참석·수빈 불참·지현 불참이면 준호 불참이 가능하다. 수빈 참석이면 준호 참석도 가능하다. |
| 전언 제외, 다른 사람의 **참석**만 추가 후보 | **`{수빈 참석}`**, 길이 1 | m2·m4 |
| 전언 제외, 교수님의 **불참도 가정 후보**에 허용 | **`{수빈 참석}`과 `{교수님 불참}`**, 둘 다 길이 1 | 각각 m2·m4, m3·m2·m4. 두 번째 답에서 교수님 불참은 새 가정이다. m5를 다시 사용하지 않는다. |

### 2.3 기존 논리·증명 MCP 서버

관리 상태의 날짜는 **2026-12-08에 GitHub 기본 브랜치 HEAD에서 확인한 마지막 커밋일(UTC)**입니다. 상용 원격 서버는 외부에서 확인할 수 있는 날짜의 종류를 따로 표시했습니다.

| 서버 | 하는 일 | 마지막 확인된 갱신 | 이 프로젝트와 다른 점 |
|---|---|---|---|
| [NewJerseyStyle/z3smt-mcp][zrepo] | Z3 Python 코드 실행, SMT 제약의 만족 가능성·해 탐색 | **2026-01-24**, PyPI 배포 자동화 커밋. [기록][zc] | 호출자가 Z3 문제를 만든다. 한국어 발언의 조건 방향·전언·근거 번호는 호출자가 책임진다. |
| [Stefan Szeider의 MCP Solver][srepo] | v4에서 PySAT, MaxSAT, Z3, 제약 프로그래밍, ASP 등 여러 백엔드로 해결한다. LLM이 백엔드용 프로그램을 작성한다. | **2026-11-22**, 린트 설정 변경. [기록][sc] | 일반 제약·최적화에 넓게 쓴다. 우리 도구는 모델이 채운 제한된 칸에서 코드가 식을 생성한다. |
| [Oliver Dressler의 lean-lsp-mcp][leanrepo] | Lean 언어 서버를 통해 목표 상태·오류·정리 검색·증명 개발 기능을 제공한다. | **2026-11-03**, `0.33.0` 릴리스. [커밋][lc] · [PyPI][leanpkg] | Lean 프로젝트를 작업하는 에이전트용이다. 사람별 참석 판정·최단 가정·전언 비교는 별도 구현이 필요하다. |
| [DICE Lab의 PrologMCP][prepo] | stdio로 SWI-Prolog 세션을 열고 프로그램을 적재·질의한다. | **2026-06-19**, README 갱신. [기록][pc] | Prolog 질의의 실패를 곧바로 ‘반드시 불참’으로 해석할 수 없다. 여기서는 참과 거짓이 각각 가능한지도 검사한다. |
| [Imandra Universe / ImandraX MCP][imcp] | 원격 Streamable HTTP·OAuth로 자동 추론기, 프로그램 검증, 상태공간 분해 등에 접근한다. | **서비스 마지막 배포일 미공개.** 공식 출시 **2025-06-04**. 공개 stdio 프록시의 마지막 커밋도 **2025-06-04**이며 서버 배포일과는 별개다. [출시][imlaunch] · [프록시 커밋][imcommit] | 이미 ‘AI가 형식 추론기를 부르는 서비스’가 존재한다. 팀의 차별점은 한국어 단톡의 어느 발언을 어떤 전제로 채택해야 결론이 나오는지 사용자에게 보여 주는 데 있다. |

### 2.4 주요 클라이언트 연결 방법

| 클라이언트 | 로컬 stdio | 원격·인증 | 실제 연결과 제한 |
|---|---|---|---|
| **Claude Desktop** | 가능. `claude_desktop_config.json`의 `mcpServers`에 실행 명령·인자를 등록하거나 `.mcpb` 확장을 설치 | 원격 커넥터 가능. OAuth·API 키·무인증. 원격 연결은 Anthropic 서버에서 시작하므로 해당 서버에서 접근 가능한 HTTPS 주소 필요 | Windows 수동 설정은 `%APPDATA%\Claude\claude_desktop_config.json`. 원격은 `Customize → Connectors`. 대화 안의 인터랙티브 커넥터도 지원한다. [로컬 설정][clocal] · [원격 설정][cremote] · [화면 지원][cui] |
| **Claude Code** | 가능. 예를 들어 팀 모듈을 `attendance_mcp`로 패키징했다면 `claude mcp add --transport stdio attendance -- python -m attendance_mcp` | `claude mcp add --transport http attendance <URL>`. 보호된 서버는 `/mcp`에서 OAuth 또는 서버에 맞는 헤더 설정 | `/mcp`로 연결을 확인하고 실제 질문을 실행한다. 터미널 발표는 JSON·텍스트 결과로 충분하다. [Claude Code MCP][ccode] |
| **ChatGPT 개발자 모드·Apps** | **직접 실행 불가.** 개발 PC의 HTTP 서버는 지원되는 Secure MCP Tunnel로 연결 가능 | 공개 HTTPS 또는 터널. SSE·스트리밍 HTTP. OAuth·무인증·혼합 인증 지원 | 현재 웹 UI는 `Plugins → + → Add custom MCP server` 경로이며 새 UI에서는 Developer Mode 선행 토글이 필요 없다. 도움말상 전체 MCP는 Business·Enterprise/Edu, Pro는 커스텀 서버의 읽기·가져오기 권한을 지원한다. 조직 권한과 계정에서 실제로 보이는 기능을 확인해야 한다. [연결·요금제][oac] · [전송·인증][oaguide] · [테스트·공개 제출 차이][oatest] |
| **Cursor / Grok Build** | 가능. 프로젝트 `.cursor/mcp.json` 또는 사용자 `~/.cursor/mcp.json` | Streamable HTTP·SSE, OAuth 또는 서버별 헤더·키 | Cursor는 **2026-11-30 Grok Build로 이름이 바뀌었다.** 현재 Agents Window 문서가 기존 설정 경로와 MCP Apps 지원을 안내한다. 호스팅된 Cloud Agent는 개인 PC의 설정을 그대로 읽지 않는다. [명칭 변경][gname] · [현재 MCP 설정][gdocs] |
| **VS Code / Copilot** | 가능. `Chat: Open Customizations → MCP Servers → Add Server → Command (stdio)` | 같은 화면에서 HTTP 선택. OAuth 로그인 또는 서버별 헤더·키 | 새 Copilot 설정은 사용자 `mcp-config.json` 등을 쓴다. 예전 `.vscode/mcp.json`은 Local 실행 방식용이므로 설치 버전과 설정 위치를 맞춰야 한다. MCP Apps는 문서상 실험 기능이다. [설치][vscode] · [설정·인증][vsconfig] |
| **카카오 PlayMCP** | **직접 등록 불가.** 카카오 기술 문서가 원격 서버만 지원한다고 명시 | 원격 Streamable HTTP. 인증이 필요한 서버는 커스텀 헤더 Key/Token 또는 OAuth. 카카오계정 인증과 개별 서버 인증은 용도가 다르다. | `MCP Endpoint → 정보 불러오기 → 임시 등록 → AI 채팅 테스트`, 공개는 심사 요청. 우리 PC의 stdio 명령을 입력하는 경로는 없다. 자체 MCP Apps 화면 렌더링은 미확인이다. [개발팀의 등록·인증 설명][kp] · [도구함][ktoolbox] |

### 2.5 LLM이 도구를 호출하게 할 때의 이점과 위험

| 쟁점 | 확인된 근거 | 팀 설계에 적용 |
|---|---|---|
| **추론을 계산기에 맡길 이점** | Pan 외의 *Logic-LM*에서 FOLIO 시험 문제 **204개**, GPT-4, 자기수정 없는 표 2 기준 정확도는 일반 프롬프트 **69.11%**, 사고과정 프롬프트 **70.58%**, Logic-LM **78.92%**였다. 영어 논리 문제 실험이다. [논문 표 2][logic] | 같은 Γ에 대해 답이 재현되고, 미정이면 서로 다른 두 배정을 제시할 수 있다. 한국어 단톡 정확도는 팀 자료로 따로 측정한다. |
| **도구를 아예 안 부를 위험** | 일반적인 자동 도구 선택은 호출 0회도 허용한다. OpenAI API는 자동 선택, 하나 이상 강제, 특정 함수 강제를 구분한다. 외부 채팅 호스트에서는 선택권을 서비스 개발자가 완전히 통제하기 어렵다. [함수 호출 문서][force] · [ChatGPT 도구 선택 안내][oaguide] | 웹의 ‘판정’ 버튼은 코드가 판정기를 직접 호출한다. MCP 시연에서는 실제 `tools/call` 기록을 보여 준다. 호출 기록 없이 나온 자연어 답에는 검증 표시를 붙이지 않는다. |
| **설명 문구에 따라 도구 선택이 달라짐** | Li·Qiao·Gao의 2026년 통제 실험은 **모델 5종, 과제 5종, 과제당 질의 50개**를 사용했다. 후보 도구 3개 비교에서 설명 효과 추정치 **30개 중 21개**는 95% 신뢰구간이 0을 제외했고 모두 매개변수를 설명한 도구 쪽이었다. 이는 **후보 중 선택** 지표다. [논문 §4–5][meta] | `judge_case`에는 ‘이미 주어진 발언에서 확정되는지’, `find_condition`에는 ‘새 가정이 무엇이면 확정되는지’를 적는다. 같은 예문으로 설명 변경 전후의 **올바른 도구 호출 수 / 호출이 필요한 질문 수**를 비교한다. |
| **설명을 늘린 효과와 비용** | Hasan 외의 2026년 연구에서 6개 분야·231개 과제의 MCP-Universe를 이용한 설명 보강 뒤, 분야·모델 조합별 **과제 성공률 변화 중앙값은 +5.85%p**였다. 일부 조합은 악화됐다. 이는 단순 호출률과 다른 지표다. [연구 원문][smell] | 설명을 길게 쓰는 것보다 두 도구가 갈리는 한국어 예문을 시험한다. 결과표에 호출 성공과 최종 정답을 따로 센다. |
| **칸을 잘못 채워도 Lean은 통과할 수 있음** | 스키마는 자료형을 검증한다. Lean은 전달된 명제의 증명을 검사한다. `~때만`을 거꾸로 옮긴 자연어 해석 오류는 둘 다 통과할 수 있다. [구조화 결과의 범위][mtools] · [Logic-LM의 형식화 단계][logic] | `원문 m번호 → 채운 칸 → 생성 문장 → 식`을 한 줄로 연결한다. 평가에서도 **칸 정확도**, **정답 칸을 넣었을 때 판정 정확도**, **원문부터 최종 답까지 정확도**를 나눠 기록한다. |

## 3장. 추천

### 3.1 12/23 발표 시연

**기존 웹 + 로컬 `judge_case` + 작은 `attendance` Skill**을 권합니다. 웹과 MCP가 한 판정 함수를 공유하면, 관객에게 보여 주는 결과와 AI가 실제로 받은 결과를 맞대어 볼 수 있습니다. 원격 배포·메신저 심사·로그인에 발표 성공 여부가 달리지 않습니다.

| 순서 | 발표에서 보여 줄 것 | 드러나는 기술적 판단 |
|---|---|---|
| 1 | 웹에 공개 예문 m1~m5를 붙인다. m2의 `수빈 → 지현`, m5의 ‘화자 조교 / 원출처 불명’을 펼친다. | LLM이 담당한 자연어 해석을 관객이 검토할 수 있다. |
| 2 | 준호를 누른다. 전언 포함은 반드시 참석, 제외는 미정이다. 미정의 두 가능한 배정을 보여 준다. | ‘간다고 말하지 않음’을 ‘안 감’으로 바꾸지 않았음을 보여 준다. |
| 3 | 전언 제외 상태에서 조건 찾기를 실행한다. 후보를 ‘다른 사람의 참석’으로 표시하고 `{수빈 참석}`, m2·m4를 보여 준다. | ‘가장 짧다’의 기준과 근거가 보인다. |
| 4 | Claude Code에서 `/attendance`를 실행한다. 같은 칸으로 `judge_case`를 호출한 기록, `structuredContent`, 웹과 일치하는 결과를 보여 준다. | **Skill**은 추출·호출 절차를 재사용하고, **MCP**는 다른 AI가 실제 계산기를 사용하게 한다. |
| 5 | 시간이 남으면 “m6 수빈: 나는 이번엔 안 가”를 추가한다. 전언을 켠 상태에서 충돌 근거 m3·m5·m6을 보여 준다. | 모순이 있을 때 임의의 참석 결론을 내지 않는 동작까지 확인한다. |

**일정 배분 (짐작).** 12/08~13은 추출·논리·Lean을 연결하고, 12/14~17은 웹과 stdio가 같은 예문을 통과하게 합니다. 12/18~20은 고정된 시연 PC에서 실제 Skill·MCP 호출과 실패 처리를 점검하는 데 쓰는 편이 좋습니다. 두 사람이 나눈다면 한 명은 **원문·칸·화면**, 다른 한 명은 **판정·Lean·MCP**를 맡고, 두 쪽을 잇는 칸 형식을 먼저 합의하는 방식이 맞습니다.

채점 자료로는 **Skill 파일 하나, 도구 호출 기록 하나, 계산과 Lean 결과 하나**면 각각의 역할을 설명할 수 있습니다. ‘전례 없는’의 근거로 제시할 만한 조합은 **한국어 전언을 빼는 순간 달라지는 참석 판정과, 그 판정을 회복하는 최단 조건을 원 발언 번호까지 거슬러 보여 주는 것**입니다. 기존 논리 MCP 서버들과의 차이도 이 예문에서 바로 드러납니다.

### 3.2 발표 후 실제 서비스

| 대상 | 권하는 형태 | 이유 |
|---|---|---|
| **일반 단톡방 참여자** | **붙여 넣기 웹 → 카카오 TXT 파일 선택 → 모바일 공유** 순서 | 기존 방에 봇을 초대하거나 멤버 전원이 앱을 설치할 필요가 없다. 사용자가 분석 구간을 확인할 수 있다. |
| **다른 AI·개발자** | **같은 계산기를 원격 MCP와 공개 HTTP API로 제공** | MCP 호스트는 도구를 발견해 호출하고, 일반 서비스는 HTTP로 직접 호출할 수 있다. 두 경로가 같은 판정 규약을 공유한다. |
| **팀·커뮤니티의 반복 사용** | **동의한 Discord 시험 채널 또는 Slack 내부 앱** | 지정 채널·스레드로 범위를 좁힐 수 있고 실제 권한을 시험할 수 있다. 카카오에서는 이후 PlayMCP 도구 배포를 별도로 검토할 수 있다. |
| **기존 LLM 서비스 운영자** | **가드레일 API** | 판정기가 ‘반드시 거짓’인데 초안이 ‘참석’이면 **반대**, 판정기가 ‘미정’인데 초안이 ‘확정 참석’이면 **근거 부족**, Γ가 충돌하면 **판정 보류**로 돌려줄 수 있다. 소비 서비스가 정정 이유까지 표시할 수 있다. |

실사용 웹에서 먼저 결정할 사항은 **원문이 어디까지 이동하는가**입니다. 브라우저에서 구간 선택·가명화를 한 뒤 추출기에 보내고, 판정기에는 사람 ID·조건·메시지 번호만 전달하는 설계가 가능합니다. 운영 로그에도 원문을 남기지 않도록 해야 ‘대화 저장 없음’이라는 설명과 실제 동작이 일치합니다. 한국 개인정보 보호법은 개인정보처리자의 수집·이용 근거와 목적에 필요한 최소 수집을 각각 규정합니다. 사용자가 파일을 선택했다는 사실과 서비스 운영자가 타인의 대화를 처리할 근거는 구분해 검토해야 합니다. [개인정보 보호법 제15·16조][pipa]

## 4장. 확인 못 한 것

| 항목 | 확인 한계 |
|---|---|
| 카카오 일반 단체방 전체 기록 | 제휴 봇의 초대·호출 이벤트는 공식 문서에서 확인했다. 멘션 없는 일반 메시지 전수 수신, 설치 전 기록 조회, 대학 팀에 대한 별도 계약 허용은 확인하지 못했다. 2026-11-30에 같은 내용을 물은 데브톡 글도 다른 문의처 안내로 끝난다. [원문][kforum] |
| PlayMCP와 카나나 | PlayMCP 개발팀의 원격 등록·인증 설명은 확인했다. 로그인 후 현재 심사 화면과 자체 MCP Apps 렌더링은 실측하지 않았다. 독립 카나나 앱의 종료 공지 원게시물은 **못 엶**이며, 공지 캡처를 실은 기사와 기존 웹 주소의 전환을 확인했다. [공지 보도][kanclose] · [현행 카나나][kanhome] |
| 내보내기 파일 호환성 | 카카오의 기기별 도움말은 열었다. 2026-12 현재 각 OS·앱 버전의 실제 파일을 직접 내보내 보지는 않았다. Mac CSV 첨부 원본은 **못 엶**이다. 인코딩·여러 줄·이름 변경·시스템 메시지는 팀이 만든 시험방 파일로 검증해야 한다. [공식 도움말][ke] · [형식 조사][kfileobs] |
| 실제 클라이언트·계정 | 연결 방법과 인증은 공식 문서 기준이다. 팀 계정의 ChatGPT 플랜 권한, 학교 관리자 설정, 설치된 호스트별 MCP 판·elicitation·화면 지원은 실측하지 않았다. 특히 개인 Plus 계정으로 전체 시연이 된다고 가정하지 않았다. |
| 서버·프로젝트 성능 | 공개 저장소 네 곳의 HEAD는 확인했다. Imandra 상용 서버의 마지막 배포일은 확인하지 못했다. 예문은 진리표로 대조했지만 팀 코드와 Lean은 실행하지 않았다. 한국어 단톡의 추출 정확도·호출률·최대 처리 인원·응답시간에는 아직 팀 측정값이 없다. |

## 출처 목록

별도 날짜가 없는 항목은 **2026-12-08에 열어 확인한 문서판**입니다. 제품 사례는 해당 제작자·운영자의 설명을 사용했습니다.

- **Model Context Protocol 프로젝트** — [Versioning][mv], [Architecture][ma], [Transports][mt], [Authorization][mau]. 변경 이력은 [2025-06-18][m06], [2025-11-25][m11], David Soria Parra·Den Delimarsky의 [2026-07-28 릴리스 발표][m26].
- **Model Context Protocol 프로젝트** — 2026-07-28판 [Tools][mtools], [Resources][mres], [Prompts][mprom], [Elicitation][meli]. MCP Apps 작업그룹의 [Apps 개요][mui], [공식 저장소와 화면 사례][muirepo].
- **Anthropic·Agent Skills** — [Agent Skills Specification][aspec], [Extend Claude with skills][askill], [공개 Skills 저장소][askillsrepo], [Claude Code MCP][ccode], [Claude 원격 커넥터][cremote], [인터랙티브 커넥터][cui]. 로컬 설정은 MCP 프로젝트의 [Claude Desktop 연결 가이드][clocal].
- **OpenAI** — [Connecting custom MCP servers in ChatGPT][oac], [Add custom MCP server][oaguide], [Connect and test your plugin][oatest], [Building with the Apps SDK][oasdk], [Function calling][force].
- **Grok·Microsoft** — Grok, [Cursor is now Grok Build][gname], 2026-11-30 및 [Agents Window MCP][gdocs]. Microsoft, [Add and use MCP servers in VS Code][vscode], [MCP configuration reference][vsconfig].
- **카카오** — bennie.lim·kloong.96·holden.rye, [PlayMCP 개발·인증·등록][kp], 2025-09-08. 카카오, [도구함 추가][ktoolbox], 2025-11-24, [PlayMCP 외부 에이전트 연동][kplay26], 2026-05-01, [AGENTIC PLAYER 10][kcontest], 2026-06-17.
- **카카오·카카오비즈니스** — [카카오톡 봇 이해하기][kb], [채팅방 이벤트 웹훅][kw], [채널 챗봇 콜백 가이드][kchannel], [카카오톡 대화 저장 도움말][ke]. 카카오, [단체방 ChatGPT 챗봇 출시][kgpt], 2026-06-16, [카나나 상담매니저][kmanager], 2026-09-29. 카카오 데브톡, [기존 단체방 Bot API 문의][kforum], 2026-11-30.
- **카나나·내보내기 형식** — 카카오, [카나나 서비스 약관][kanterms], 2026-01-12 시행, [카나나 인 카카오톡 소개][kan26], 2026-09-08, [현행 서비스][kanhome]. 박서린·ZDNet Korea, [독립 앱·PC 종료 공지 보도][kanclose], 2026-09-15. Mayalibrarywiki Tools, [내보내기 형식과 시험 자료][kfileobs], 2026-10-17 검토.
- **Discord·Slack** — Discord, [특권 접근 변경 발표][dnew], 2026-06-10, [심사 절차][dreview], 2026-06-11, [Gateway][dg], [Message Resource][dh], [Developer Policy][dp], 2024-07-08 시행. Slack, [기록][sh], [스레드][sr], [속도 제한 단위][srate], [비등재 앱 변경 공지 개정본][slimit], 2025-05-29자, [API Terms][st], 2025-10-10 시행.
- **Telegram·LINE·BAND** — Telegram, [Bot Features][tg], [Bot Developer Terms][tgt], [Content Licensing Terms][tgc]. LINE, [Group chats][lg], [Receive messages][lw], [User Data Policy][lp], 2023-10-01 개정. BAND Developers, [Open API 목록][ba], [신규 앱 심사 공지][bn], 2025-08-12.
- **웹·모바일·개인정보** — W3C, [File API 초안][fileapi], 2026-12-04. Google, [Android 공유 수신][andshare], 2026-12-04, [NotificationListenerService][anotify], [Android 15 변경점][a15], [Google Play User Data][gplay], [Chrome activeTab][active], [Chrome Web Store Limited Use][cws]. Apple, [Share Extension 가이드][iosshare], 2017-10-19. 국가법령정보센터, [개인정보 보호법][pipa], 2026-09-11 시행본.
- **논리 서버** — NewJerseyStyle, [z3smt-mcp][zrepo], [2026-01-24 커밋][zc]. Stefan Szeider, [MCP Solver][srepo], [2026-11-22 커밋][sc]. Oliver Dressler 외, [lean-lsp-mcp][leanrepo], [2026-11-03 릴리스][lc]. DICE Lab, [PrologMCP][prepo], [2026-06-19 커밋][pc]. Imandra, [Universe MCP 문서][imcp], [출시 발표][imlaunch]·[공개 프록시 커밋][imcommit], 2025-06-04.
- **논문** — Liangming Pan 외, [Logic-LM][logic], EMNLP Findings, 2023-12. Mohammed Mehedi Hasan 외, [MCP Tool Descriptions Are Smelly!][smell], 2026-05-31 수정판. Xiaofan Li·Fengchun Qiao·Xing Gao, [Which Metadata Matters for LLM Tool Selection in MCP?][meta], 2026-10-09.
- **제품 비교 사례** — AWS, [Automated Reasoning checks][aws]·[ApplyGuardrail][awsapi]. 각 제작사의 [sesh][sesh], [Simple Poll][spoll], [Telegram Polls][tgp], [LINE Schedule][lsched], [BAND RSVP·출석][bguide], [Readwise Reader 공유][reader], [Google Pixel 알림 기록][pixel]. Belagum, [Summarize On Select][selectext], 2026-06-27 갱신.

[mv]: https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning
[ma]: https://modelcontextprotocol.io/specification/2026-07-28/architecture
[mt]: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports
[mau]: https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization
[m06]: https://modelcontextprotocol.io/specification/2025-06-18/changelog
[m11]: https://modelcontextprotocol.io/specification/2025-11-25/changelog
[m26]: https://blog.modelcontextprotocol.io/posts/2026-07-28/
[mtools]: https://modelcontextprotocol.io/specification/2026-07-28/server/tools
[mres]: https://modelcontextprotocol.io/specification/2026-07-28/server/resources
[mprom]: https://modelcontextprotocol.io/specification/2026-07-28/server/prompts
[meli]: https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation
[mui]: https://apps.extensions.modelcontextprotocol.io/api/documents/overview.html
[muirepo]: https://github.com/modelcontextprotocol/ext-apps
[aspec]: https://agentskills.io/specification
[askill]: https://code.claude.com/docs/en/skills
[askillsrepo]: https://github.com/anthropics/skills
[clocal]: https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers
[cremote]: https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
[cui]: https://support.claude.com/en/articles/13454812-use-interactive-connectors-in-claude
[ccode]: https://code.claude.com/docs/en/mcp
[oac]: https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
[oaguide]: https://developers.openai.com/api/docs/guides/custom-mcp-server
[oatest]: https://developers.openai.com/plugins/deploy/connect-chatgpt
[oasdk]: https://help.openai.com/en/articles/12515353-building-with-the-apps-sdk
[force]: https://developers.openai.com/api/docs/guides/function-calling
[gname]: https://grok.com/news/cursor-is-now-grok-build
[gdocs]: https://docs.grok.com/build/agents-window/mcp
[vscode]: https://code.visualstudio.com/docs/agent-customization/mcp-servers
[vsconfig]: https://code.visualstudio.com/docs/agents/reference/mcp-configuration
[kp]: https://tech.kakao.com/posts/734
[kplay26]: https://www.kakaocorp.com/page/detail/12012
[ktoolbox]: https://www.kakaocorp.com/page/detail/11817
[kcontest]: https://www.kakaocorp.com/page/detail/12059
[kb]: https://developers.kakao.com/docs/ko/bot/common
[kw]: https://developers.kakao.com/docs/ko/bot/webhook
[kchannel]: https://kakaobusiness.gitbook.io/main/tool/chatbot/skill_guide/ai_chatbot_callback_guide
[ke]: https://cs.kakao.com/helps_html/1073209354?locale=ko
[kgpt]: https://www.kakaocorp.com/page/detail/12056
[kmanager]: https://www.kakaocorp.com/page/detail/12151
[kforum]: https://devtalk.kakao.com/t/bot-api-b2b/153130
[kanterms]: https://kanana.kakao.com/chat/policy
[kan26]: https://www.kakaocorp.com/page/detail/12132
[kanhome]: https://kanana.kakao.com/
[kanclose]: https://zdnet.co.kr/view/?no=20260915141629
[kfileobs]: https://tools.mayalibrarywiki.com/kakaotalk-analyzer
[dg]: https://docs.discord.com/developers/events/gateway
[dh]: https://docs.discord.com/developers/resources/message#get-channel-messages
[dnew]: https://discord.com/blog/updated-requirements-to-how-apps-access-data-in-servers
[dreview]: https://support-dev.discord.com/hc/en-us/articles/40281523410967-Changes-to-Privileged-Intent-Access-for-Discord-Apps
[dp]: https://support-dev.discord.com/hc/en-us/articles/8563934450327-Discord-Developer-Policy
[sh]: https://docs.slack.dev/reference/methods/conversations.history/
[sr]: https://docs.slack.dev/reference/methods/conversations.replies/
[slimit]: https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps/
[srate]: https://docs.slack.dev/apis/web-api/rate-limits/
[st]: https://slack.com/terms-of-service/api
[tg]: https://core.telegram.org/bots/features
[tgt]: https://telegram.org/tos/bot-developers
[tgc]: https://telegram.org/tos/content-licensing
[lg]: https://developers.line.biz/en/docs/messaging-api/group-chats/
[lw]: https://developers.line.biz/en/docs/messaging-api/receiving-messages/
[lp]: https://terms2.line.me/LINE_Developers_user_data_policy?lang=en
[ba]: https://developers.band.us/develop/guide/api
[bn]: https://developers.band.us/develop/policy/notice
[fileapi]: https://www.w3.org/TR/2026/WD-FileAPI-20261204/
[andshare]: https://developer.android.com/develop/ui/compose/sharing/receive
[iosshare]: https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/Share.html
[anotify]: https://developer.android.com/reference/android/service/notification/NotificationListenerService
[a15]: https://developer.android.com/about/versions/15/behavior-changes-all
[gplay]: https://support.google.com/googleplay/android-developer/answer/10144311?hl=en
[active]: https://developer.chrome.com/docs/extensions/develop/concepts/activeTab
[cws]: https://developer.chrome.com/docs/webstore/program-policies/limited-use
[pipa]: https://www.law.go.kr/LSW/lsLinkCommonInfo.do?lsJoLnkSeq=1029334879
[zrepo]: https://github.com/NewJerseyStyle/z3smt-mcp
[zc]: https://github.com/NewJerseyStyle/z3smt-mcp/commit/33133e712471e60c7f81537af47a45dfb9a51df3
[srepo]: https://github.com/szeider/mcp-solver
[sc]: https://github.com/szeider/mcp-solver/commit/639629e245333e654e68796729d5cfa953c7af02
[leanrepo]: https://github.com/oOo0oOo/lean-lsp-mcp
[lc]: https://github.com/oOo0oOo/lean-lsp-mcp/commit/7932203d79db213852db215835bd79c943bb99b0
[leanpkg]: https://pypi.org/project/lean-lsp-mcp/
[prepo]: https://github.com/dicelab-rhul/PrologMCP
[pc]: https://github.com/dicelab-rhul/PrologMCP/commit/4ae536fd9b1cef8419d1798b5d4cb1569cba3cae
[imcp]: https://docs.imandra.ai/universe/mcp/
[imlaunch]: https://www.imandra.ai/articles/imandra-universe-launch
[imcommit]: https://github.com/imandra-ai/mcp-proxy/commit/32eff3c10ff71b8ed604c6c8805dde596fb963a2
[logic]: https://aclanthology.org/2023.findings-emnlp.248.pdf
[smell]: https://arxiv.org/html/2602.14878v3
[meta]: https://arxiv.org/html/2610.14334v1
[aws]: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html
[awsapi]: https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_ApplyGuardrail.html
[sesh]: https://sesh.fyi/
[spoll]: https://simplepoll.rocks/
[tgp]: https://telegram.org/blog/polls-2-0-vmq
[lsched]: https://help.line.me/line/?contentId=20023797
[bguide]: https://pages.band.us/band-guide-global
[reader]: https://docs.readwise.io/reader/docs/faqs/adding-new-content
[pixel]: https://support.google.com/pixelphone/answer/16785488?hl=en-GB
[selectext]: https://addons.mozilla.org/en-US/firefox/addon/summarize-on-select/