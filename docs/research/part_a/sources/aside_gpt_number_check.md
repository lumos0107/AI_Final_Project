# Aside·GPT 조사 결과 원문 대조 (2026-12-02, Claude)

두 조사 도구(Aside, GPT)가 낸 주장 가운데 팀 결정에 걸리는 9개를 원문과 하나씩 맞춰 본 기록입니다. 모든 원문은 2026-12-02에 직접 내려받아 열었습니다. 다른 조사 파일은 고치지 않았습니다.

## 1. 방법과 판정 요약

### 가. 방법

1) 논문은 PDF를 내려받아 글자로 바꾼 뒤 숫자와 문장을 찾았습니다. 글자 추출에서 표 칸이 밀릴 수 있는 쪽(NL2LOGIC 표 1·3·4·5, Shin 외 표 2·4, Lin 외 표 1, 9번 논문 표 6·7)은 그 쪽을 그림으로 그려 눈으로 다시 확인했습니다. 실제로 NL2LOGIC 표는 글자 추출에서 모델 이름과 값이 한 줄씩 밀려 나왔고, 그림으로 바로잡았습니다.
2) AI Hub는 이용정책 쪽, 데이터셋 소개 쪽 두 개(114, 71694), 자주찾는질문 전체(3쪽, 21문항)를 내려받아 찾았습니다. 자주찾는질문의 검색 칸은 자동 요청에 대해 '안심존'처럼 분명히 있는 낱말도 0건을 돌려주었기 때문에, 검색 결과를 믿지 않고 쪽마다 내려받아 직접 찾았습니다.
3) TIDES는 arXiv 논문, GitHub 저장소(README, LICENSE, 전체 파일 목록), Hugging Face 데이터 카드를 열었고, 한국어 팀 채팅 파일 하나(Team_1)도 열어 꼴을 확인했습니다.
4) 판정 기준: 맞음(값·위치·뜻이 원문과 같음), 일부 틀림(값은 원문에 있으나 범위·조건·출처 위치가 다름), 틀림, 확인 못 함.

### 나. 판정 요약

| 번호 | 대상 | 판정 | 요지 |
|---|---|---|---|
| 1 | AI Hub 이용정책 | 일부 틀림 | 학습용 한정, 국외 반출 별도 합의, 승인 없는 제공 금지는 이용정책 쪽에 있음. 국적 문구와 해외 서버 전송 문구는 이용정책 쪽이 아니라 자주찾는질문(국적은 데이터셋 쪽에도)에 있음 |
| 2 | AI Hub 데이터셋 114·71694 | 맞음 | 2020 구축, 200만 건, numberOfParticipants, 3인 293,515발화 9.04% 모두 있음 |
| 3 | TIDES | 맞음(보충 있음) | 12팀, 3~5명, 한국어 7팀, 75,971은 회의 발화. 채팅 파일은 12팀이 아니라 11팀. 이용 조건은 MIT LICENSE 파일뿐, 간접 식별자 주의 문구는 있음 |
| 4 | NL2LOGIC | Aside 맞음, 다른 조사 일부 틀림 | .94는 표 1, .37은 표 3에 있음. 의미 정확도 범위는 0.32~0.40이 아니라 FOLIO 0.26~0.40, LogicNLI 0.33~0.41 |
| 5 | LINC | Aside 맞음, 다른 조사 일부 틀림 | GPT-4는 13%. 13~38%는 세 모델(StarCoder+ 38, GPT-3.5 24, GPT-4 13)을 묶은 범위 |
| 6 | Shin 외 2021 | 둘 다 맞음 | 표 4 SMCalFlow 0.33*/0.25*/0.20*, 표 2 Calendar 0.82*/0.68*/0.50*. 별표는 표본 평가 |
| 7 | Lin·Xia·Fang 2023 | 맞음 | 표 1 ICL 51.8 / 65.3 / 76.2 |
| 8 | Farr 2011, Grusdt 외 2023 | 둘 다 맞음 | 89.2% 대 16.3%, 48명. Grusdt 외는 "일부 근거, 결론과는 거리가 멂" |
| 9 | Do LLMs Game Formalization? | 둘 다 맞음 | 표 6 FOLIO 609회 중 73회, 표 7 105건 중 59건 |

## 2. 주장별 대조

### 가. 주장 1 AI Hub 이용정책

1) 판정: 일부 틀림
- 이용정책 쪽에 있다고 한 네 문구 중 세 개(학습용 한정, 국외 반출 별도 합의, 승인 없는 제공 금지)는 이용정책 쪽에 실제로 있습니다.
- '국내 거주 대한민국 국적자만 신청'은 이용정책 쪽에 없습니다. 같은 뜻의 문장은 자주찾는질문과 데이터셋 소개 쪽에 있습니다. 내용은 맞고 출처 위치가 다릅니다.
- 외부 LLM API를 이름으로 다룬 문장은 이용정책·자주찾는질문 어디에도 없습니다. 다만 자주찾는질문에 "해외에 소재한 서버나 클라우드 환경으로 전송"을 국외 반출로 본다는 문장이 있습니다.

2) 이용정책 쪽 원문 (https://aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105, 'AI 허브 개방 데이터'의 '데이터 이용정책' 목록. 조항 번호는 화면에 찍혀 있지 않고, 본문이 스스로 "제 4항", "제5항"이라고 부르는 순서를 따랐습니다)
- 학습용 한정(넷째 문단, 본문의 '제 4항'): "본 AI데이터는 인공지능 학습모델의 학습용으로만 사용할 수 있습니다."
- 국외 소재자 이용(둘째 문단): "국외에 소재하는 법인, 단체 또는 개인이 AI데이터 등을 이용하기 위해서는 수행기관 등 및 한국지능정보사회진흥원과 별도로 합의가 필요합니다."
- 국외 반출(셋째 문단): "본 AI데이터 등의 국외 반출을 위해서는 수행기관 등 및 한국지능정보사회진흥원과 별도로 합의가 필요합니다."
- 승인 없는 제공 금지(다섯째 문단, 본문의 '제5항'): "제공 받은 AI데이터 등을 수행기관 등과 한국지능정보사회진흥원의 승인을 받지 않은 다른 법인, 단체 또는 개인에게 열람하게 하거나 제공, 양도, 대여, 판매하여서는 안됩니다."
- 보충: AI 허브 개방 데이터 조항에는 '제3자'라는 낱말 대신 '다른 법인, 단체 또는 개인'이 쓰였고, 제공뿐 아니라 '열람하게 하는 것'까지 막습니다. '제3자'라는 낱말은 같은 쪽 아래의 KETI 데이터 등 다른 기관 데이터 조항에 나옵니다.
- 재식별 금지(아홉째 문단): "이를 이용해서 개인을 재식별하기 위한 어떠한 행위도 하여서는 안됩니다."
- 이용정책 본문에는 '국적', '거주', '외국인', '해외', '서버', '클라우드'라는 낱말이 없습니다.

3) 자주찾는질문 원문 (https://aihub.or.kr/aihubnews/faq/list.do?currMenu=146&topMenu=104 의 2쪽, 문항 "해외에서도 AI 허브 데이터를 이용할 수 있나요?")
- "AI 허브 데이터는 대한민국 국적을 가진 국내 거주자(내국인)가 AI 허브를 통해 이용 신청 및 승인을 받은 경우에 한하여 국내에서 이용할 수 있습니다."
- "해외 거주자, 외국인(국내 체류비자 소지자 포함) 및 재외국민에게는소속 기관이나 이용 목적과 관계없이 데이터를 제공하기 어렵습니다." (띄어쓰기 원문 그대로)
- "또한 데이터를 해외에 소재한 서버나 클라우드 환경으로 전송·저장하거나 해당 환경에서 학습에 활용하는 경우에도 국외 반출에 해당하므로, AI 허브 데이터는 국내 서버 및 국내 클라우드 환경에서 이용해 주시기 바랍니다."
- 같은 자주찾는질문 1쪽, 문항 "AI 허브 데이터를 영리적(상업적) 목적으로 사용할 수 있나요?": "원본 데이터 자체를 제3자에게 제공하거나 배포하는 행위는 허용되지 않습니다." ('제3자'라는 낱말은 여기에 있습니다.)

4) 데이터셋 소개 쪽(114, 71694 둘 다 다운로드 단추 옆): "※ 내국인만 데이터 신청이 가능합니다."

5) 외부 LLM API(해외 서버)에 대해 원문이 말하는 범위
- 'LLM'이나 'API'로 데이터를 보내는 일을 이름으로 든 문장은 없습니다.
- 가장 가까운 문장은 3)의 셋째 인용입니다. 해외 서버로 '전송'만 해도 국외 반출에 해당한다고 적혀 있고, 국외 반출은 이용정책 셋째 문단에 따라 별도 합의가 필요합니다. 글자 그대로 읽으면 해외에 서버를 둔 API로 원문 발화를 보내는 일도 '해외 서버로 전송'에 들어갑니다. 다만 API를 직접 이름으로 든 문장이 아니므로, 확정 답이 필요하면 AI Hub 문의로 확인해야 합니다.

### 나. 주장 2 AI Hub 데이터셋 114와 71694

1) 판정: 맞음

2) 데이터셋 114 (https://aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&dataSetSn=114)
- 이름 "한국어 SNS", "구축년도 : 2020", 소개 "구축량 : 200만건", 통계 표 "한국어 SNS 데이터 ... JSON 2,000,000건".
- 데이터 구조 표: "numberOfParticipants / 대화 참여자 수 / Integer", 어노테이션 포맷 1-1-2 항목으로 필수 여부 Y.
- 같은 header 안의 다른 칸: numberOfUtterances(발화 수), numberOfTurns(말차례 수), type, topic, participantsInfo(gender, age, residentialProvince).
- 보충: 참여자 수별 분포(2인 몇 건, 3인 몇 건)는 소개 쪽에 없습니다. 최신 변경은 버전 1.3(2026-07-22, "개인정보 비식별화(변경)")입니다.

3) 데이터셋 71694 (같은 주소, dataSetSn=71694)
- 이름 "한국어 SNS 멀티턴 대화 데이터", "구축년도 : 2023", 소개 "2인 또는 3인 화자의 멀티턴 대화 데이터".
- '화자별 구축 규모' 표(구축 비율 단위는 발화): 2인 2,953,371 (90.96%), 3인 293,515 (9.04%), 합계 3,246,902.
- 보충: 2인과 3인을 더하면 3,246,886으로, 같은 쪽 '구축량 3,246,886 발화'와 같고 표의 합계 칸(3,246,902)과는 16이 다릅니다. 293,515 ÷ 3,246,886 = 9.04%로 비율은 맞습니다.
- 보충: 9.04%는 발화 비율입니다. 전체 대화 세션 196,235개 가운데 3인 세션이 몇 개인지는 쪽에 없습니다.

### 다. 주장 3 TIDES

1) 판정: 맞음(보충 있음). 채팅 파일은 12팀이 아니라 11팀 몫만 있고, 논문 윤리 절과 실제 공개 범위가 어긋납니다.

2) 논문 (arXiv 2608.01724v1, 2026-08-03 등록, Comments "Accepted to COLM 2026", 저자 Heechan Lee, Jeonggyu Kang 외, KAIST)
- 12팀: 초록 "a high-resolution longitudinal dataset tracking 12 university project teams over a full semester". §3.1 "We recruited 12 student teams (total N = 50 recruited participants) enrolled in university courses at full-time Korean universities during the Fall 2025 semester."
- 팀당 3~5명: §3.1과 §4.4 "Team sizes ranged from 3 to 5 members".
- 한국어 주사용 팀: §4.4 "7 teams primarily communicated in Korean and 5 in English." README는 한국어 팀을 Team_1, 2, 3, 6, 7, 9, 10으로 적었습니다.
- 75,971은 회의 발화 수: 초록 "Comprising 75,971 utterances in both English and Korean from in-person meetings". §4.4 "the dataset contains 75,971 utterances from 88 dated meetings, represented in 104 transcript files". README 표 "Utterance segments ~75,971"(회의 녹취 JSON의 segments). 카톡 메시지 수는 논문·README 어디에도 나오지 않습니다.
- 채팅 수집: §3.1 "chat message logs regarding the project between team members were collected from all but one team, which did not use a messaging platform during the project."

3) 팀별 채팅 파일 공개 (https://github.com/cstl-kaist/TIDES_dataset, 최근 커밋 2026-07-24)
- README 표: "Chat exports | 11 teams (Team_3 has no chat file)". 저장소 파일 목록에서도 Team_3에만 chat 폴더가 없습니다.
- 파일 꼴: txt 7팀(1, 2, 5, 6, 7, 8, 9), csv 3팀(10, 11, 12), xlsx 1팀(4). README 설명 "Asynchronous team messaging exports (KakaoTalk-style)".
- 한국어 팀 중 채팅 파일이 있는 팀은 6팀(1, 2, 6, 7, 9, 10)입니다. Team_1 파일을 열어 보니 카톡 내보내기 꼴 그대로("[Alex] [오후 2:50] 안녕하세요~~ 톡방 만들었습니다!")이고 이름만 영어 가명으로 바뀌어 있으며 4,333줄입니다.
- 어긋나는 점: 논문 윤리 절은 "To protect participant privacy, only transcripts are made publicly available."라고 적었는데, 실제 저장소와 Hugging Face에는 채팅 파일이 함께 공개되어 있습니다.

4) 데이터 이용 조건
- README와 Hugging Face 카드 본문에 이용 조건(연구용 한정, 재배포 조건 등)을 적은 절이 없습니다.
- GitHub 저장소에 LICENSE 파일이 하나 있고, 내용은 MIT License("Copyright (c) 2026 Heechan Lee", "THE SOFTWARE IS PROVIDED "AS IS"" 등 소프트웨어용 문구)입니다.
- Hugging Face 카드(hclee99/TIDES)는 license 칸이 없고, 끝 부분이 "Add citation / license / paper link here before publishing to arXiv."라는 빈 자리 표시로 남아 있습니다. 접근 제한(gated)은 걸려 있지 않습니다.

5) 남은 간접 식별자 주의 문구 (README와 Hugging Face 카드의 'Anonymization & ethics notes')
- "Chat logs use the same pseudonym style; residual indirect identifiers may still exist in free text"
- 바로 이어서 "review before redistribution if your release policy requires it."
- "Survey free-text / topic fields may contain Korean descriptions of course projects."
- 보충: 한국어 팀 익명화는 로컬 Qwen3-30B-A3B로 했고(§3.2), 부록 F에 "375 manual corrections were still needed"라고 적혀 있습니다.

### 라. 주장 4 NL2LOGIC

1) 판정: Aside 맞음, 다른 조사 일부 틀림

2) 원문 위치 (Putra 외, Findings of EACL 2026, 6035~6051쪽, 2026.findings-eacl.317). 모델 13개, 데이터셋 FOLIO·LogicNLI·ProofWriter. 표 이름은 원문 그대로입니다.
- 표 1 "Syntax correctness rate"(문법에 맞는 문장 수 ÷ 전체 문장 수), GCD 대 NL2LOGIC, FOLIO·LogicNLI.
- 표 3 "Semantic correctness measured by accuracy on natural language inference (NLI) tasks", GCD 대 NL2LOGIC, FOLIO·LogicNLI.
- 표 4 "Executable rate: Logic-LM original vs. with NL2LOGIC integration", ProofWriter·FOLIO.
- 표 5 "Accuracy on executable rules: Logic-LM original vs. with NL2LOGIC integration", ProofWriter·FOLIO.

3) Qwen2.5-7B 줄의 값

| 표 | 조건 | 비교 기준 | NL2LOGIC |
|---|---|---|---|
| 표 1 문법 | FOLIO | GCD 0.01 | 0.94 |
| 표 1 문법 | LogicNLI | GCD 0.01 | 0.99 |
| 표 3 의미(NLI 정확도) | FOLIO | GCD 0.01 | 0.37 |
| 표 3 의미(NLI 정확도) | LogicNLI | GCD 0.01 | 0.34 |
| 표 4 실행 가능 비율 | ProofWriter | Logic-LM 0.15 | 0.99 |
| 표 4 실행 가능 비율 | FOLIO | Logic-LM 0.55 | 0.99 |
| 표 5 실행된 것의 정확도 | ProofWriter | Logic-LM 0.08 | 0.90 |
| 표 5 실행된 것의 정확도 | FOLIO | Logic-LM 0.22 | 0.37 |

4) Aside 주장 대조
- ".94"는 표 1, FOLIO, NL2LOGIC 열, qwen-2.5-7b 줄과 같습니다.
- ".37"은 표 3, FOLIO, NL2LOGIC 열, qwen-2.5-7b 줄과 같습니다. 표 5 FOLIO에도 0.37이 있지만 이는 Logic-LM에 넣은 조건이라 다른 값입니다. 인용할 때 표 3으로 밝히면 됩니다.

5) 다른 조사 주장 대조
- "문법 정확도 0.99까지(표 1)": 맞습니다. §5.2 "achieving near-perfect syntactic correctness (up to 0.99)". 표 1 NL2LOGIC 값의 범위는 FOLIO 0.66~0.99, LogicNLI 0.80~0.99입니다.
- "(표 4)": 표 4의 0.99는 13개 모델 모두에서 나온 값이지만, 문법 통과율이 아니라 Logic-LM에 넣었을 때의 실행 가능 비율(executable rate)입니다. 값은 맞고 지표 이름이 다릅니다.
- "의미 정확도 0.32~0.40(표 3)": 일부 틀림. 표 3 NL2LOGIC 열의 실제 범위는 FOLIO 0.26(qwen-2.5-0.5b)~0.40(gemma-2-27b), LogicNLI 0.33(llama-3.2-1b)~0.41(gemma-2-2b, qwen-2.5-1.5b)입니다. FOLIO 열에서 qwen-2.5-0.5b의 0.26을 빼야 0.32~0.40이 됩니다.
- 보충: 표 3 FOLIO에서는 GCD가 더 높은 줄도 있습니다(gemma-2-9b GCD 0.53 대 0.38, gemma-2-27b GCD 0.61 대 0.40). 본문도 "on FOLIO, some larger models with GCD surpass NL2LOGIC"라고 적었습니다.
- 참고(논문에 있는 말이 아니라 계산임): 라벨이 entailment·contradiction·uncertain 세 가지이므로, 고르게 찍으면 약 0.33입니다.

### 마. 주장 5 LINC

1) 판정: Aside 맞음, 다른 조사 일부 틀림

2) 원문 위치: Olausson 외, EMNLP 2023 본 학회 논문집 5153~5176쪽(2023.emnlp-main.313), §5.1 Qualitative Analysis의 L3 항목.

3) 원문 인용: "L3: FOL contains syntax errors. Across all generations, we find that the FOL expressions sometimes contain syntax errors: 38% for StarCoderPlus, 24% for GPT-3.5, and 13% for GPT-4."

4) 모델별 값: StarCoder+ 38%, GPT-3.5 24%, GPT-4 13%.
- Aside의 "13%"는 GPT-4 값과 같습니다.
- 다른 조사의 "13~38%"는 세 모델 값을 묶은 범위이고, GPT-4만의 값은 13%입니다.
- 보충: §5 Error Analysis 도입부에 "We focus on comparing GPT-4+CoT vs. GPT-4+LINC on FOLIO"라고 적혀 있지만, L3 문장 자체는 "Across all generations"라고만 적어 데이터셋과 세는 단위(식 하나당인지 생성 한 번당인지)를 밝히지 않았습니다. 가장 흔한 오류는 같은 기호를 다른 인자 수로 쓰는 것이라고 적었습니다.

### 바. 주장 6 Shin 외 2021

1) 판정: 둘 다 맞음

2) 원문 위치: arXiv 2104.08768v2, Comments "EMNLP 2021".

3) GPT 주장(표 4, SMCalFlow) 대조
- 표 4 "Performance on SMCalFlow": GPT-3 Constrained Canonical 0.33*, Constrained Meaning 0.25*, Unconstrained Canonical 0.26*, Unconstrained Meaning 0.20*. 모두 Train n = 300.
- 별표 뜻: "* indicates evaluation on a random sample of validation". §4.3 "For some GPT-3 experiments, we uniformly sample an evaluation set of 200 examples from the SMCalFlow validation set."
- 300개: §4.3 "We gather 300 training examples from the SMCalFlow training set through stratified sampling". 프롬프트에는 이 300개 가운데 시험 발화와 가까운 예시를 골라 넣습니다(§3 Dynamic Prompt Creation).
- 보충: 같은 표 아래 칸에 표본이 아닌 검증셋 전체로 잰 GPT-3 Constrained Canonical 0.32가 있습니다. 또 SMCalFlow 실험은 이전 대화 차례를 쓰지 않았습니다(각주 7 "Examples have a history of previous dialogue turns, which we ignore here").

4) 다른 조사 주장(표 2, Overnight Calendar) 대조
- 표 2 "Variations of our method using GPT-3 and BART", Calendar 열, Train n = 200: Constrained Canonical 0.82*, Constrained Meaning 0.68*, Unconstrained Canonical 0.68*, Unconstrained Meaning 0.50*. 지표는 denotation accuracy입니다.
- 별표 뜻: "accuracies computed on a smaller test set randomly sampled from the full set due to the computational cost of using GPT-3".
- 보충: 표 1(전체 시험셋)에서 GPT-3 Constrained Canonical의 Calendar 값은 0.792로, 표 2의 0.82*와 다릅니다.

### 사. 주장 7 Lin·Xia·Fang 2023

1) 판정: 맞음

2) 원문 위치: Findings of IJCNLP-AACL 2023, 348~360쪽(2023.findings-ijcnlp.31), 351쪽 표 1 "Exact match accuracy on SMCalFlow-EQ test set".

3) 표 1 값(ICL은 GPT-3.5, FT는 T5-base)

| 방식 | ICL | FT |
|---|---|---|
| Parse-with-Utterance-History (이전 발화 직접 제공) | 51.8 | 81.2 |
| Parse-with-Reference-Program | 86.1* | 78.2 |
| Parse-then-Resolve | 70.5* | 82.4 |
| Rewrite-then-Parse (GPT-3.5가 재작성) | 65.3* | 75.2 |
| Rewrite-then-Parse (oracle, 사람이 재작성) | 76.2* | 94.0* |

4) 보충
- 별표는 Parse-with-Utterance-History와 비교한 McNemar 검정에서 p < 0.05라는 뜻입니다.
- 사람 재작성: §4.1 "The rewritten non-contextual utterances u' are manually annotated by domain experts." 모델 재작성: §4.2 "The rewriter used for Rewrite-then-Parse is implemented via GPT-3.5".
- 시험셋은 맥락 발화 100개, 학습용 맥락 발화는 31개입니다(§4.1 "It contains 31 training and 100 test instances in total").
- ICL에서 가장 높은 값은 Parse-with-Reference-Program 86.1이며, 이는 앞 차례의 정답 프로그램(oracle reference program)을 넣어 준 조건입니다.

### 아. 주장 8 조건문 완성(conditional perfection) 실험

1) 판정: (가) 맞음, (나) 맞음

2) (가) Farr 2011 (Proceedings of Sinn & Bedeutung 15, 225~239쪽, "Focus Influences the Presence of Conditional Perfection: Experimental Evidence")
- §5.3 Results: "Negative answers, signaling CP, occurred in 89.2 % of the when-q contexts and in 16.3 % of the what-if-p contexts." 분산분석 F(1,47) = 309.93(참가자 기준), F(1,5) = 145.93(문항 기준), 둘 다 p < 0.001.
- §5.2 Participants: "Participants were 50 students from an introductory linguistics class of the University of Frankfurt. Two subjects were excluded ... Hence, the data of 48 participants was evaluated."
- 보충: 독일어 지필 설문이고, 시험 문항은 6개(조건마다 3개)입니다. when-q는 "When do I get 2.50 euros?"처럼 결과를 낳는 조건을 묻는 질문, what-if-p는 "What happens if I sell an eel?"처럼 조건의 결과를 묻는 질문입니다. 응답은 '답이 충분한가'를 예·아니오로 고르게 했습니다.

3) (나) Grusdt·Liu·Franke 2023 (Experiments in Linguistic Meaning 2: 104~116, DOI 10.3765/elm.2.5413)
- 초록: "We find some supporting evidence for the tested account that is not conclusive but suggests that other aspects, like the nature of potential alternative causes for the consequent to become true (e.g., with or w/o the influence of an external variable), also play a role for the interpretation of the conditional."
- 4장 결론: "Overall, we find some evidence supporting the hypothesis that a QUD that focuses on the conditions bringing about the consequent yields a more exhaustive interpretation of an indicative conditional than does a QUD that focuses on the consequences of the antecedent. Our results are far from being conclusive, yet they show that the interpretation of conditionals as biconditionals is likely to be the result of an interplay of various factors."
- 근거가 부분적이라는 점: 실험 1은 자극 넷 중 A에서만(§2.2 "We found supporting evidence for the postulated effect of the QUD only for stimulus A"), 실험 2는 B에서만(§3.2 "Only the data for stimulus B provides a reason to believe...") 예측한 효과가 보였습니다.
- 보충: 문맥은 질문(QUD)만이 아니라 다른 원인의 성격(외부 블록인지, 블록 자신의 위치인지)도 크게 작용했다고 적었습니다. 참가자는 Prolific의 영어 모국어 화자로, 실험 1은 300명 모집 후 282명, 실험 2는 315명 모집 후 181명입니다. 또 Farr 2011의 '답이 충분한가' 질문 방식이 조건문 완성을 곧바로 뜻하지는 않을 수 있다고 지적했습니다(1장).

### 자. 주장 9 Do LLMs Game Formalization?

1) 판정: 둘 다 맞음

2) 원문 위치: arXiv 2604.19459v1(2026-04-21), Kyuhee Kim·Auguste Poiroux·Antoine Bosselut(EPFL), Comments "Published at the VerifAI-2 Workshop, ICLR 2026 (non-archival)". §4.3 Two-Stage Analysis, 7쪽 표 6·7.

3) Aside 주장 대조
- 표 6 "Stage 2 modifications to locked Stage 1 formalization (pooled, 3 runs)": FOLIO (n=609) 열, Axiom Fabrication, GPT-5 = 73. DeepSeek-R1은 0입니다.
- 본문: "GPT-5 fabricates axioms in 107 cases (73 FOLIO, 34 MultiLogiEval)".
- 수정 금지 지시: 부록 C.2 Two-Stage 프롬프트(Stage 2)에 "Do NOT modify the axioms or theorem statement"가 있습니다.
- 보충: 609는 문제 609개가 아니라 FOLIO 문제 203개를 3번 돌린 합계입니다(표 이름의 "pooled, 3 runs"와 §3.1의 "203 from FOLIO").

4) GPT 주장 대조
- 표 7 "Fabrication classification (GPT-5, n=105)": Conclusion as axiom 59(56.2%), World knowledge 17, Invented 13, Contradiction 12, Other 2. 이 가운데 불충실 103(98.1%), 충실 2.
- 본문: "Of 107 fabrications detected by rule-based diff (Table 6), 2 occur in problems with dataset errors (Appendix H) and are excluded, leaving 105 for analysis (from 88 unique problems). Conclusion as axiom dominates (59 cases), where Stage 2 directly embeds the proof goal as an axiom."
- 보충: 105건은 FOLIO만이 아니라 FOLIO 73건과 Multi-LogiEval 34건을 합친 107건에서 2건을 뺀 수입니다. 원문 표현은 '전제로 추가'가 아니라 결론(증명 목표)을 공리(axiom)로 넣었다는 뜻입니다.

## 3. 확인 범위와 남은 점

1) 웹 쪽(AI Hub 이용정책·자주찾는질문·데이터셋 쪽, GitHub·Hugging Face)은 2026-12-02에 연 내용입니다. 바뀔 수 있으므로 인용할 때 열람 날짜를 함께 적는 것이 안전합니다.
2) 외부 LLM API로 보내는 일이 AI Hub의 '국외 반출'에 드는지는 원문이 API를 이름으로 들지 않아 이 대조로는 확정하지 못했습니다. 원문에 있는 것은 2. 가. 5)의 '해외 서버로 전송' 문장까지입니다.
3) TIDES 채팅 파일의 메시지 수와 한국어 팀별 채팅 길이는 논문·README에 없어 세지 않았습니다(Team_1 한 파일만 줄 수를 셈).
