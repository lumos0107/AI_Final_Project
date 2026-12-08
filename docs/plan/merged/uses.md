# 쓰일 곳 (합친 판)

[합친 PRD](prd.md)의 도구가 어디에 쓰일 수 있는지, 지금 있는 도구와 무엇이 다른지 조사한 문서입니다. 분야마다 실제 상황, 지금 있는 도구가 하는 일, 우리 범위(명제논리, 대화 입력, 수량·시간 조건 제외)와 맞는 정도를 적습니다.

## 1. 도구가 하는 일

전제를 모두 묶은 식을 Γ, 요청을 명제로 옮긴 것을 φ라 할 때 도구는 네 가지를 냅니다(PRD 4번).

| 기능 | 묻는 것 | 답 |
|---|---|---|
| 판정 | φ가 맞나 | `Γ → φ`면 반드시 참, `Γ → ¬φ`면 반드시 거짓, 둘 다 아니면 미정. Γ가 모순이면 전제 충돌과 부딪힌 발언 |
| 전언 켬·끔 | 전해 들은 말을 빼면 무엇이 바뀌나 | 판정을 두 전제 묶음(전언 넣은 Γ, 뺀 Γ)에 돌린 결과와 바뀐 원자 |
| 조건 찾기 | 미정인 φ가 확정되려면 | `Γ ∧ ψ`가 가능하고 `Γ ∧ ψ → φ`인 가장 짧은 ψ |
| Lean 검증 | 결론이 정말 따라 나오나 | 통과, 또는 반례(어떤 참·거짓 조합에서 깨지는지) |

모든 결론에는 근거 메시지 번호가 붙습니다. 첫 판의 원자는 "누가 모임에 참석한다"이고, 다른 분야는 원자의 뜻을 바꿔 같은 계산을 씁니다.

## 2. 지금 있는 도구와 다른 점

### 가. LLM 요약과 다른 점

| | LLM 요약 | 우리 도구 |
|---|---|---|
| 결론을 내는 것 | LLM이 대화를 읽고 글로 씀 | 코드가 명제 계산으로 내고 Lean으로 검증 |
| 같은 입력 | 다시 물으면 답이 바뀔 수 있음 | 같은 칸이면 늘 같은 결론 |
| 근거 | 글 속에 섞이거나 인용 링크만 붙음 | 결론마다 그 결론을 만든 전제와 메시지 번호 |
| 전해 들은 말 | 구별한다는 설명이 없음 | 켜고 끈 결과를 나란히 보여 줌 |
| 지어낸 결론 | 대화에 없는 결론을 지어낼 수 있음 | 결론 단계에 LLM이 없음 |
| 틀렸을 때 | 어디서 틀렸는지 찾기 어려움 | 칸 채우기, 식 만들기, 판정 가운데 어느 단계인지 가르고 반례를 보여 줌 |

1) LLM은 조건문 추론에서 아직 틀립니다. 29개 모델에 조건문 추론(역, 후건 긍정 같은 오류 포함)을 시킨 연구에서 가장 높은 모델이 89.50%였고 21개 모델이 80% 미만이었습니다[19]. LogicBench에서 GPT-4의 후건 부정("P면 Q, Q가 아니다 → P가 아니다") 정확도는 55.28 / 59.05였습니다[20].
2) LLM이 문제를 기호식으로 옮기고 풀이기가 추론하게 하면 정확도가 오릅니다. GPT-4 기준 깊이 5 추론(ProofWriter)에서 일반 프롬프트 52.67, 생각의 사슬 68.11, Logic-LM 79.66이었고[21], Lean을 쓴 LeanReasoner는 98.3이었습니다[22]. 다만 PrOntoQA에서는 생각의 사슬(98.79)이 Logic-LM(83.20)보다 높았습니다[21].
3) 한계도 함께 적습니다. 칸 채우기는 LLM이 하므로 여기서 잘못 읽으면 결론도 틀립니다. Lean은 받아들인 전제에서 결론이 따라오는지만 검증하고, 전제가 원문 뜻과 맞는지는 검증하지 않습니다. 그래서 결론마다 원문 메시지 번호를 붙이고, 비교 실험(Todo 4단계)으로 칸 채우기에서 틀리는 정도를 잽니다.

### 나. LLM 출력을 형식 논리로 검증하는 제품과 다른 점

| 제품 | 입력 | 하는 일 | 우리와 다른 점 |
|---|---|---|---|
| AWS Bedrock Automated Reasoning checks[16][17][18] | 미리 올린 규정 문서, 질문 1개와 LLM 답변 1개 | 규정을 if-then 규칙으로 뽑고 SMT 풀이기로 답변을 VALID, INVALID, SATISFIABLE, IMPOSSIBLE 등으로 판정. 2025년 8월 정식 출시 | 입력이 규정 문서와 질문·답변 한 쌍이고 영어(미국)만 지원. 여러 사람 대화는 다루지 않음. SATISFIABLE이면 참·거짓 상황 예시를 주고 빠진 조건은 사람이 찾게 함 |
| Azure AI Content Safety 근거 확인[23] | LLM 답변과 근거 문서 | 답변에 근거가 있는지 없는지 탐지 모델로 판정 | 형식 논리를 쓴다는 설명이 없음 |
| Vertex AI Check grounding[24] | 답변과 사실 문장 | 주장마다 사실에서 도출되는지 0~1 점수와 인용 | 모순을 따로 검사한다는 설명이 없음, 대화 입력 없음 |

"LLM은 옮기기만 하고 판정은 풀이기가 한다"는 나눔은 이미 있습니다. 우리 도구의 다른 점은 입력과 구성입니다. 한국어 여러 사람 단톡을 받고, 원자마다 판정과 근거 메시지를 붙이고, 전언을 켜고 끄며, 확정에 필요한 조건을 직접 계산합니다. 같은 입력을 다루는 제품과 연구는 검색한 범위에서 찾지 못했습니다.

## 3. 쓰일 곳

### 가. 메신저 모임 참석 조율 (첫 판 대상)

1) 상황
   - 아는 사이가 많은 큰 단톡방에서 계획을 세우면 의견, 대안, 곁가지 대화가 뒤엉킨다는 글이 있습니다(20명 포틀럭 단톡방 사례)[1].
   - 단체 일정 조율이 어려운 문제라는 점은 MIT 연구진의 Togedule 논문이 문제 정의로 다룹니다(참가자 66명 실험)[2].
   - 성인 1,006명 조사에서 취미·자기개발 모임에 들어갈 때 온라인 플랫폼을 쓴 사람이 45.1%였고, 2030은 카카오톡 오픈채팅(44.5%)을 가장 많이 썼습니다[3]. 모임 조율이 어렵다는 조사는 아니고, 메신저로 모이는 규모를 보여 주는 자료입니다.
   - 한국 단톡방에서 모임 참석을 정하기 어렵다는 것을 숫자로 보여 주는 설문은 검색한 범위에서 찾지 못했습니다.
2) 예 (PRD 3-1의 MT 대화)
   - 판정: 전언 켬이면 수빈·지현·준호 확정 참석, 민수 미정
   - 전언 켬·끔: 조교 말(m5)을 끄면 네 명 모두 미정, 바뀐 세 명 표시
   - 조건 찾기: 전언을 끈 상태에서 "준호가 확정되려면?" → {수빈 참석}
3) 지금 있는 도구 (공식 자료 기준)

   | 도구 | 하는 일 | 조건부 참석 | 전언 구분 | 결론의 근거 |
   |---|---|---|---|---|
   | 카카오톡 톡캘린더[4] | 채팅방에서 일정을 만들어 공유하고 알림 | 언급 없음 | 언급 없음 | 해당 없음 |
   | 카카오톡 대화 요약(카나나)[5] | 채팅방의 쌓인 메시지 핵심을 정리 | 언급 없음 | 언급 없음 | 언급 없음 |
   | 네이버 밴드[6] | 일정 카드에서 참석 여부를 바로 응답 | 언급 없음 | 언급 없음 | 해당 없음 |
   | Doodle "if need be"[7] | "필요하면 그 날짜에 갈 수 있음" 표시 | 다른 사람에 따른 조건은 없음 | 언급 없음 | 해당 없음 |
   | PledgeBank(2005~2015)[8] | "다른 N명이 하면 나도 한다"는 조건부 약속 | 인원 숫자 조건 하나뿐 | 없음 | 해당 없음 |
   | LINE AI 요약[9] | 오픈채팅 메시지를 생성형 AI로 요약. 정확성을 보장하지 않으니 원문과 함께 확인하라고 안내 | 언급 없음 | 언급 없음 | 언급 없음 |
   | Slack AI[10] | 채널·스레드 요약과 매일 아침 리캡. AI 답변에는 출처 메시지 인용 | 언급 없음 | 언급 없음 | 답변에 인용 링크 |

   공식 문서를 연 도구 가운데 조건부 참석을 받거나 전해 들은 말을 직접 말과 구분한다는 설명은 찾지 못했습니다.
4) 가까운 연구
   - 채팅·이메일에서 약속을 뽑아 "조건부 관계(채무자, 채권자, 전제, 결과)"로 형식화한 연구가 있습니다. IT 지원 업무 대화가 대상이고 모임 참석이나 전언은 다루지 않습니다[11].
   - 메신저 대화에서 일정을 추적하는 AI 에이전트 평가 데이터셋(PROEVENT)이 있습니다. 조건부 참석과 전언은 다루지 않습니다[12].
5) 범위: 그대로 맞음.

### 나. 전해 들은 말 따라가기

1) 상황
   - 10명이 차례로 말을 전하는 실험에서 메시지가 점점 짧아지고 부정확해지며 사슬마다 달라졌습니다(Moussaïd 외, PNAS 2015)[13].
   - 믿을 만한 출처처럼 보일수록 소문이 더 잘 퍼진다는 실험 연구도 있습니다(Altay 외, 2020)[14].
2) 예: 민지 "휴강이면 모이자"(`휴강 → 모임`, 직접), 지호 "민지가 휴강이래"(`휴강`, 전언)
   - 전언 켬이면 "모임"은 반드시 참, 끄면 미정
   - 조건 찾기: 전언 없이 모임이 정해지려면 → {휴강}을 직접 확인
3) 지금 있는 것
   - 사건의 사실성을 누구의 관점(출처)인지에 따라 주석한 말뭉치(FactBank)가 있지만 영어 문서입니다[15].
   - 한국어 '-대'를 정보 출처 표지로 본 언어학 연구가 있습니다[25]. '-대', '-래'를 자동으로 판별하는 자연어처리 자료는 검색한 범위에서 찾지 못했습니다.
   - 전해 들은 말을 논리 계산에서 켜고 끄는 조건으로 쓰는 도구는 검색한 범위에서 찾지 못했습니다.
4) 범위: 그대로 맞음. 우리 도구만의 기능이 가장 잘 드러나는 분야입니다.

### 다. 누구에게 먼저 확인할지 정하기 (조건 찾기)

1) 상황: 미정인 사람이 많을 때, 누구 한 명만 확인하면 다른 사람이 정해지는지 알고 싶습니다(PRD 3-1 페르소나가 바라는 것).
2) 비슷한 것
   - 형식적 설명 가능 AI에서는 예측을 강제하는 가장 작은 입력 조건 묶음(prime implicant)을 설명으로 씁니다(Ignatiev 외, AAAI 2019)[26]. 대상은 머신러닝 모델의 예측입니다.
   - 제품 구성기는 사용자 요구가 충돌할 때 충돌한 특성과 값을 보여 줍니다(SAP 구성기)[27]. 확정에 필요한 조건이 아니라 충돌 이유를 보여 주는 것입니다.
   - AWS Automated Reasoning checks는 참·거짓 상황 예시를 비교해 빠진 조건을 사람이 찾으라고 안내합니다[17].
   - 일반 사용자 서비스에서 확정에 충분한 가장 짧은 조건을 계산해 보여 주는 예는 검색한 범위에서 찾지 못했습니다.
3) 범위: 그대로 맞음(길이 1은 P1, 길이 2는 P2).

### 라. 조건문 논리 교육

1) 상황
   - 고등학생 대상 연구(2023)에서 카드 과제는 7.78%, 실생활 맥락 과제는 9.28%만 올바르게 추론했습니다[28].
   - 중학생은 실생활 조건명제와 형식적인 조건명제의 참·거짓 판정에 유의미한 차이를 보였고, 대학생은 차이가 없었습니다[29].
2) 예: "수빈이 가면 지현도 간다"(`수빈 → 지현`)와 "수빈이 갈 때만 지현이 간다"(`지현 → 수빈`)는 수빈 불참·지현 참석에서 갈립니다. 도구는 두 식을 각각 Lean에 넣어 이 반례를 보여 줍니다.
3) 비슷한 것: 논리 교재에서 진리표로 반례 하나를 찾아 "항상 참"이 아님을 보이게 하는 예가 있습니다[30]. 반례를 보여 주는 교구의 학습 효과를 평가한 연구는 검색한 범위에서 찾지 못했습니다.
4) 범위: 그대로 맞음. 명제논리 자체이고 모임 참석 예를 그대로 쓸 수 있습니다.

### 마. 원자의 뜻만 바꾸면 쓸 수 있는 곳

| 분야 | 상황 | 지금 있는 것 | 맞는 정도 |
|---|---|---|---|
| 회의의 조건부 결정 | "승인되면 진행", "A안이면 B는 보류". 회의가 효율적이라고 답한 직장인은 38.1%(인크루트, 604명)[31] | Fireflies, Otter, Zoom AI Companion, 클로바노트는 할 일과 다음 단계를 뽑지만, 조건부 결정을 구분하거나 결정끼리 맞는지 검사한다는 설명은 찾지 못함[32][33][34][35] | 결정 하나를 원자로 두면 맞음. 기한(시간)은 빼야 함 |
| 팀 역할 분담 | "A가 발표하면 B는 자료 조사". 대학 교수법 안내도 팀플 갈등의 해결책으로 역할 정하기와 팀 계약을 권함[36] | 회의 일정용 LLM + 제약 풀이 시제품(MeetMate)[37] | 사람·역할을 참·거짓 원자로 두면 맞음 |
| 요구사항 충돌 | 여러 사람이 낸 요구가 서로 부딪힘 | LLM이 요구를 옮기고 SMT 풀이기가 충돌을 찾는 SAT-LLM(초기 실험)[38] | 단순한 요구에 한해 맞음 |

### 바. LLM 답 검증: LLM 세션을 대화로 보기

1) 생각: LLM 세션(컨텍스트 창)에는 사용자 요청, LLM 답, 도구 출력이 차례로 쌓입니다. 이것을 여러 사람 대화로 보면 같은 계산으로 LLM의 새 답을 검사할 수 있습니다.

   | 단톡 도구 | LLM 세션에 쓰면 |
   |---|---|
   | 말한 사람 | 사용자, LLM, 도구 출력(검색 결과, 파일 내용) |
   | 직접 한 말 | 사용자가 말한 조건과 사실 |
   | 전해 들은 말 | LLM이 앞서 스스로 한 말, 검색 결과 |
   | φ | LLM의 새 답 속 주장 |
   | 판정 | `Γ → φ`면 맞음, `Γ → ¬φ`면 사용자 말과 모순(반례), 둘 다 아니면 근거 없는 단정 |
   | 전언 끄기 | LLM 자기 앞말을 빼도 결론이 남는지. 자기 앞말에만 기대는 결론을 찾음 |
   | 조건 찾기 | 미정인 주장이 맞으려면 LLM이 말없이 깐 가장 짧은 가정 ψ |

   이 계산은 LLM 곁에서 구조적 검증기로 두 군데에 쓸 수 있습니다.
   - 답을 낼 때: 사용자가 준 조건과 허용 범위를 칸(JSON)으로 정리해 두고, 새 답의 주장마다 위 판정을 돌려 모순이나 근거 없는 단정을 걸러 냅니다.
   - 컨텍스트를 압축할 때: 무엇이 중요한지는 LLM이 정하고, 이 계산은 빼야 하는 것과 빼면 안 되는 것을 가립니다. 명제로 옮긴 층(결정과 조건)에만 쓸 수 있습니다.

     | 가리는 것 | 규칙 |
     |---|---|
     | 빼야 하는 것: 취소된 명제 | 뒤의 정정이 바꾼 전제(PRD 8번 정정 규칙) |
     | 빼도 되는 것: 남는 명제 | `Γ \ {p} → p`면 p를 빼도 뜻이 같음 |
     | 줄여도 되는 것: 경우가 줄어든 명제 | 반드시 참·거짓으로 정해진 원자로 바꾸고, 그것으로 이미 참이 된 식은 뺌(예: `A ∨ B` 뒤에 `¬A`가 오면 `B`만 남김) |
     | 빼면 안 되는 것 | 압축한 것을 Γ'라 할 때 사용자가 정한 조건 c마다 `Γ' → c`가 성립해야 함 |

     압축 전후가 같다는 것은 `Γ ↔ Γ'`로 Lean에서 검증하고, 남긴 명제에는 근거 메시지 번호를 그대로 붙입니다.

2) 상황
   - 대화 요약의 사실 오류: SAMSum 대화 요약의 36~50%에 사실 오류가 1개 이상 있었고, 가장 잦은 유형은 누가 누구에게 무엇을 했는지 바꾸는 주어·목적어 오류였습니다(FacEval)[42]. 오류가 있는 요약 문장은 SAMSum 33.3%, 회의 대화 QMSum 41.9%였습니다(DiaSumFact)[43].
   - 여러 턴에서 앞 조건을 잊음: 생성 과제 6개에서 여러 턴으로 나눠 주면 성능이 평균 39% 떨어졌고, 초반에 세운 가정과 일찍 낸 답에 기댔습니다[44]. 3턴 지시 준수 시험에서 o1-preview는 1턴 0.877에서 3턴 0.707로 떨어졌습니다(Multi-IF)[45].
   - 자기 앞말과 모순: ChatGPT가 만든 문장의 17.7%에 자기모순이 있었습니다[46]. 앞의 잘못된 답을 정당화하려고 거짓 주장을 더하는 현상(눈덩이 환각)도 보고되었습니다[47].
   - 출처를 바꾸는 환각: 언론 문서 질의 응답 40개 가운데 12개에 환각이 있었고, 누군가의 의견을 출처 없이 사실처럼 바꾸는 꼴이 나타났습니다(주석자 1명, 작은 표본)[48].
3) 지금 있는 방법

   | 방법 | 하는 일 | 결과 | 우리와 다른 점 |
   |---|---|---|---|
   | AlignScore[49], MiniCheck[50] | 주장과 문서를 넣어 근거 확인 | 근거 있음 확률 또는 0/1 | "모순"과 "근거 없음"을 결과에서 나누지 않음. MiniCheck 저자들도 여러 문장에 걸친 추론에 약하다고 씀 |
   | SelfCheckGPT[51] | 같은 질문에 여러 번 답해 서로 맞는지 봄 | 문장별 점수 | 원문과 대조하지 않음 |
   | AWS Automated Reasoning checks[17][52] | 정책 문서를 논리식으로 옮겨 Z3로 질문·답 한 쌍 검사 | Valid, Invalid, Satisfiable 등. Satisfiable이면 참·거짓 예를 주고 말하지 않은 가정을 표시 | 입력이 정책 문서, 영어만. 측정에서 건전성 99.2%, 재현율 15.6%로 옮길 수 있는 범위가 좁음[52] |
   | VeriCoT[53] | 생각의 사슬 단계마다 Z3로 검사, 실패를 근거 없음·모순·번역 불가로 나눔 | 근거 없는 단계에는 LLM이 받쳐 줄 전제를 만들어 넣음 | 전제를 LLM이 만들고 가장 짧은지는 따지지 않음 |
   | DRIFT-Bench[54] | 사용자 턴의 조건을 쌓아 Z3로 답을 검사, 모순은 가장 작은 모순 묶음으로 찾음 | 일관, 조건 이탈, 모순 | 가장 가까운 연구. 근거 없는 단정 판정과 숨은 가정 계산은 없고, 대화는 자동 생성한 퍼즐·일정 문제 |

4) 우리 방식이 다를 수 있는 점
   - 입력이 사람과 LLM이 섞인 실제 대화이고, 말한 사람과 전언을 전제에 구분해 넣습니다.
   - 맞음·모순·근거 없음에 더해, 근거 없는 주장이 맞으려면 필요한 가장 짧은 가정 ψ를 계산합니다.
   - 결론이 LLM 자기 앞말이나 검색 결과에만 기대는지 켜고 끄며 보여 줍니다. 이렇게 하는 연구는 검색한 범위에서 찾지 못했습니다.
5) 주장하면 안 되는 것
   - "형식 논리로 환각을 검증한 첫 시도"나 "세 갈래 판정이 새롭다": AWS(Valid/Invalid/Satisfiable)와 VeriCoT가 이미 비슷한 구조입니다.
   - "환각을 다 잡는다": 세션을 칸에 옮기는 것도 LLM이 하므로, 옮긴 것이 맞을 때만 결과가 보장됩니다. 환각이 생기는 것을 막는 것이 아니라 나온 답을 걸러 내는 방식이고, 걸린 답을 다시 쓰게 하면 결과적으로 줄어듭니다.
   - "압축이 결정을 하나도 잃지 않는다": 보장되는 것은 명제로 옮긴 층뿐이고, 명제로 옮기지 못한 설명이나 코드는 이 방식으로 가릴 수 없습니다. 컨텍스트 압축의 기존 방법과는 아직 비교하지 않았습니다.
   - "기존 방법보다 낫다": 비교 실험 전에는 말할 수 없습니다. Todo 4-11의 대조군(결론을 LLM이 바로 답하기)을 돌리면 LLM 답 가운데 몇 개가 모순이나 근거 없음이었는지 셀 수 있습니다.
6) 범위: 원자 뜻만 바꾸면 맞지만, LLM 답을 φ로 옮기는 일은 PRD 5번이 뺀 "자유 문장을 식으로 옮기기"와 같습니다. 첫 판 기능이 아니라 발표에서 "같은 계산을 LLM 자신에게 쓴다"는 다음 단계로 다룹니다.

### 사. 범위 밖 요소가 큰 곳 (발표에서 한계로 적음)

| 분야 | 범위 밖인 이유 | 지금 있는 것 |
|---|---|---|
| 공동구매·회비 | "5명 모이면 주문" 같은 수량 조건. 셀 대상과 본인 포함 규칙이 먼저 필요(PRD 5번) | PledgeBank[8] |
| 카풀·차량 배정 | 좌석 수와 출발 시각이 핵심 | 대화에서 상호 조건부 약속을 추적하는 도구는 검색한 범위에서 찾지 못함 |
| 계약·협상 | 의무·허가 논리, 금액, 기한, 1차 논리가 필요 | 계약 충돌 검사(CL 언어)[39], 매매 계약을 SMT로 검사하는 ContractCheck[40], 법조문을 코드로 옮기는 Catala[41] |

## 4. 지금까지의 판단

1) 어느 분야든 내세울 점은 결론을 수학으로 판단한다는 것입니다. 결론이 계산과 Lean 증명으로 나와 같은 칸이면 늘 같고, 근거가 전제와 메시지 번호로 이어지며, 결론 단계에서 지어낸 내용이 없습니다. LLM 출력을 형식 논리로 검증하는 제품은 이미 있지만, 한국어 여러 사람 대화를 입력으로 하는 것은 찾지 못했습니다.
2) 첫 판 대상은 가.(모임 참석)입니다. 지금 있는 메신저 도구는 일정 공유, 참석 응답, 요약까지 하고, 조건부 참석과 전언 구분은 하지 않습니다.
3) 나.(전언)와 다.(조건 찾기)는 우리 도구만의 기능이 드러나는 곳이라 대표 시연에 씁니다(PRD 4-3, 4-4).
4) 라.(조건문 교육)는 첫 판 그대로 쓸 수 있는 두 번째 쓰임새입니다. 모임 예가 그대로 반례 교구가 됩니다.
5) 마.는 "원자의 뜻만 바꾸면 같은 계산"으로 넓힐 수 있는 곳, 사.는 수량·시간 조건을 더해야 하는 다음 단계로 발표에서 다룹니다.
6) 바.(LLM 답 검증)는 가장 크게 넓힐 수 있는 곳입니다. LLM 세션도 여러 사람 대화라서, 전언 켬·끔과 조건 찾기가 "LLM 자기 앞말에만 기대는 결론"과 "말없이 깐 가정"을 보여 줍니다. 첫 판에는 넣지 않고, 비교 실험의 대조군 결과와 함께 다음 단계로 보여 줍니다.
7) 한국 단톡방에서 모임 조율이 어렵다는 숫자 근거는 찾지 못했습니다. 발표에서 수요를 숫자로 대려면 해외 자료[1][2]를 쓰거나 직접 설문을 해야 합니다.

## 출처

1. Mannell, "Overwhelmed by group chat messages? You're not alone", The Conversation (2023): https://theconversation.com/overwhelmed-by-group-chat-messages-youre-not-alone-215879
2. Togedule (arXiv 2505.01000): https://arxiv.org/abs/2505.01000
3. 전자신문, "'회식 대신 단기 모임' 커뮤니티에 몰린 2030" (오픈서베이 성인 1,006명): https://www.etnews.com/20260410000171
4. 카카오 톡캘린더: https://www.kakaocorp.com/page/service/service/TalkCalendar
5. 카카오톡 6차 정기 업데이트: https://www.kakaocorp.com/page/detail/12082?lang=KOR
6. 네이버 밴드 앱스토어 업데이트 내역: https://apps.apple.com/us/app/id542613198?l=ko
7. Doodle 도움말 "How do I vote 'if need be'": https://help.doodle.com/en/articles/7793859-how-do-i-vote-if-need-be-in-a-group-poll
8. mySociety, "The story of PledgeBank" (2015): https://www.mysociety.org/2015/02/24/the-story-of-pledgebank/
9. LINE야후 보도자료 000953: https://www.lycorp.co.jp/ja/news/release/000953/
10. Slack, Guide to AI features in Slack: https://slack.com/help/articles/25076892548883
11. Kalia 외, "Monitoring Commitments in People-Driven Service Engagements": https://www.csc2.ncsu.edu/faculty/mpsingh/papers/societal/SCC-13-people.pdf
12. PROEVENT (arXiv 2607.17701): https://www.alphaxiv.org/abs/2607.17701
13. Moussaïd 외, "The amplification of risk in experimental diffusion chains", PNAS 2015: https://pmc.ncbi.nlm.nih.gov/articles/PMC4426405
14. Altay 외 (2020), Evolutionary Human Sciences: https://pmc.ncbi.nlm.nih.gov/articles/PMC10427462/
15. FactBank 1.0 (LDC2009T23): https://catalog.ldc.upenn.edu/LDC2009T23
16. AWS, What are Automated Reasoning checks: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html
17. AWS, Automated Reasoning checks concepts: https://docs.aws.amazon.com/bedrock/latest/userguide/automated-reasoning-checks-concepts.html
18. AWS, Automated Reasoning checks 정식 출시 (2025-08): https://aws.amazon.com/about-aws/whats-new/2025/08/automated-reasoning-checks-amazon-bedrock-guardrails
19. Holliday 외, "Conditional and Modal Reasoning in Large Language Models", EMNLP 2024: https://arxiv.org/html/2401.17169v4
20. LogicBench, ACL 2024: https://arxiv.org/html/2404.15522v2
21. Logic-LM, EMNLP 2023 Findings: https://arxiv.org/abs/2305.12295
22. LeanReasoner, NAACL 2024: https://arxiv.org/html/2403.13312v1
23. Microsoft, Groundedness detection: https://learn.microsoft.com/en-gb/azure/ai-services/content-safety/concepts/groundedness
24. Google, Check grounding with RAG: https://docs.cloud.google.com/generative-ai-app-builder/docs/check-grounding
25. 韩汉语传信标记"-대"与"据说"的对比探析, 중국인문과학 85집 (2023): https://scholar.kyobobook.co.kr/article/detail/4010068194380
26. Ignatiev 외, "Abduction-Based Explanations for Machine Learning Models", AAAI 2019: https://arxiv.org/abs/1811.10656
27. SAP CRM 구성기 충돌 설명 도움말: https://help.sap.com/saphelp_crm70/helpdata/en/48/737ae2711272d7e10000000a42189c/content.htm
28. 김정훈 외, "실생활 맥락의 조건 명제에서 보이는 고등학생의 추론에 관한 연구" (2023): https://scholarworks.gnu.ac.kr/handle/sw.gnu/30225?mode=full
29. 박달원, "조건추론에 대한 학생들의 이해" (2009): https://www.earticle.net/Article/A114677
30. Rich & Cline, Reasoning 교재 2.7.5: https://www.cs.utexas.edu/~dnp/frege/counterexamples.html
31. 한국경제, 인크루트 직장인 회의 설문: https://www.hankyung.com/article/2026092801621
32. Fireflies, AI Action Items: https://fireflies.ai/blog/ai-action-items
33. Otter.ai, My Action Items: https://otter.ai/blog/streamline-workflows-with-my-action-items-otter-ai-can-now-keep-track-of-all-your-action-items-across-all-your-meetings
34. UNLV, Zoom AI Companion Meeting Summary: https://help.unlv.edu/TDClient/33/IT-Support-Portal/KB/Article/2120/AI-Companion-Meeting-Summary
35. 네이버웍스 클로바노트 AI 요약: https://help.worksmobile.com/ko/use-guides/clovanote/view/ai-summary/
36. CMU, 그룹 프로젝트의 어려움: https://www.cmu.edu/teaching/designteach/teach/instructionalstrategies/groupprojects/challenges.html
37. Lawless 외, "I Want It That Way" (MeetMate): https://arxiv.org/abs/2312.06908
38. Fazelnia 외, SAT-LLM (2024): https://par.nsf.gov/servlets/purl/10574434
39. Fenech·Pace·Schneider, "Automatic Conflict Detection on Contracts", ICTAC 2009: https://www.cse.chalmers.se/~gersch/ictac09-contracts.pdf
40. Khoja 외, ContractCheck (arXiv 2504.18422): https://arxiv.org/abs/2504.18422
41. Catala (arXiv 2103.03198): https://arxiv.org/abs/2103.03198
42. Wang 외, FacEval, EMNLP 2022: https://arxiv.org/abs/2210.11777
43. Zhu 외, DiaSumFact, ACL 2023: https://arxiv.org/abs/2305.16548
44. Laban 외, "LLMs Get Lost In Multi-Turn Conversation" (2025): https://arxiv.org/abs/2505.06120
45. Multi-IF (arXiv 2410.15553): https://arxiv.org/abs/2410.15553
46. Mündler 외, "Self-contradictory Hallucinations of Large Language Models", ICLR 2024: https://arxiv.org/abs/2305.15852
47. Zhang 외, "How Language Model Hallucinations Can Snowball", ICML 2024: https://arxiv.org/abs/2305.13534
48. "Not Wrong, But Untrue: LLM Overconfidence in Document-Based Queries" (arXiv 2509.25498): https://arxiv.org/abs/2509.25498
49. AlignScore, ACL 2023: https://arxiv.org/abs/2305.16739
50. MiniCheck, EMNLP 2024: https://arxiv.org/abs/2404.10774
51. SelfCheckGPT, EMNLP 2023: https://arxiv.org/abs/2303.08896
52. "A Neurosymbolic Approach to Natural Language Formalization and Verification" (AWS, arXiv 2511.09008): https://arxiv.org/abs/2511.09008
53. VeriCoT (arXiv 2511.04662): https://arxiv.org/abs/2511.04662
54. DRIFT-Bench, "Residual Drift Dominates Contradiction in Multi-Turn Constraint Reasoning" (arXiv 2605.23940): https://arxiv.org/abs/2605.23940
