# 대화 → 단순 문장: 선행 연구, 방법, LLM 활용 (12/4)

파트 A의 1·2단계(대화 파악, 정해진 꼴의 단순 문장 만들기)를 어떻게 만들지 정하려고 선행 연구를 다시 조사한 결과입니다. 03의 3장 가(단계별로 비슷한 것)를 넓히고, 방법 갈래마다 LLM을 어떻게 썼는지와 수치를 모았습니다.

## 1. 조사 방법

1) GPT(GPT-6.2-Astra, 추론 max, 웹 검색)에 같은 질문을 맡겼습니다. 요청과 답 원문은 [gpt_review/09_dialogue_to_sentence_request.md](gpt_review/09_dialogue_to_sentence_request.md), [gpt_review/09_dialogue_to_sentence_answer.md](gpt_review/09_dialogue_to_sentence_answer.md)에 있습니다.
2) 한국어 쪽은 Claude가 따로 검색했습니다(KoreaScience, arXiv, 국립국어원).
3) 이 문서에 쓴 수치는 모두 원문(논문 PDF, 보고서)과 다시 대조했습니다. 표의 "대조" 칸에 결과를 적었습니다. 원문을 열지 못한 것은 "못 엶"으로 적고 근거로 쓰지 않았습니다.
4) 수치는 조건(언어, 자료, 모델, 지표)과 함께 적었습니다. 지표가 서로 달라서 표 안의 숫자끼리 크기를 비교하면 안 됩니다.

지표 이름

| 지표 | 뜻 |
|---|---|
| EM(정확 일치) | 출력이 정답과 글자 그대로 같은 비율 |
| F1 | 찾아야 할 것을 빠뜨리지 않은 정도와 잘못 찾지 않은 정도를 함께 본 값 |
| JGA | 대화의 한 시점에서 모든 칸이 맞은 비율 |
| ROUGE-L, BLEU | 정답 문장과 낱말이 얼마나 겹치는지 |

## 2. 하려는 일

지현의 "수빈이 가면 나도 감"을 "수빈이 MT에 참석하면 지현은 MT에 참석한다."로 바꾸는 일입니다. 이 과정에는 세 가지가 들어 있습니다.

1) 지시와 생략 채우기: "나"는 지현, 무엇에 가는지는 앞 메시지의 MT
2) 뜻 뽑기: 누구의 참석인지, 조건은 무엇인지(수빈의 참석), 조건 종류(~면)
3) 문장 만들기: 뽑은 뜻을 정해진 꼴의 문장으로

## 3. 선행 연구의 세 갈래

### 가. 다시 쓰기: 대화 문장을 혼자 읽어도 통하게 고쳐 씀

| 연구 | 한 일 | 결과(조건) | 대조 |
|---|---|---|---|
| Bertsch, Neubig, Gormley, "He Said, She Said: Style Transfer for Shifting the Perspective of Dialogues", Findings of EMNLP 2022 ([원문](https://aclanthology.org/2022.findings-emnlp.355.pdf)) | 영어 메신저풍 대화의 발화를 화자 이름이 들어간 3인칭 문장으로 다시 씀. BART-large 미세조정 | 시험 대화 151개, ROUGE-L: 목표 발화만 61.41, 앞뒤 문맥 함께 62.04, 대화 전체를 한꺼번에 51.80(표 2) | 맞음 |
| Elgohary, Peskov, Boyd-Graber, "Can You Unpack That? Learning to Rewrite Questions-in-Context", EMNLP-IJCNLP 2019 ([원문](https://aclanthology.org/D19-1605.pdf)) | 앞 문답에 기대는 영어 질문을 혼자 읽혀도 통하게 다시 씀(CANARD 자료) | 시험 5,571쌍, BLEU: 원래 질문 그대로 36.25, 학습한 모델(LSTM 복사 모델) 49.67(표 3) | 맞음 |
| Cao 외, "Incomplete Utterance Rewriting with Editing Operation Guidance and Utterance Augmentation", EMNLP 2024 ([원문](https://aclanthology.org/2024.emnlp-main.410.pdf)) | 중국어 대화에서 생략된 말을 채워 다시 씀(REWRITE 자료) | GPT-4에 예시를 주고 바로 다시 쓰게 하면 EM 35.7, 저자가 학습시킨 모델 EO-IUR은 79.9(표 10) | 맞음 |

읽은 것: LLM에게 문장을 바로 다시 쓰게 하면 생략이 남거나 대화에 없는 내용이 들어가는 경우가 많습니다. 그래서 우리는 문장을 LLM이 직접 쓰게 하지 않고, 비교 실험의 기준으로만 둡니다.

### 나. 칸 채우기(정보 추출): 정해진 칸에 뜻을 뽑음

| 연구 | 한 일 | 결과(조건) | 대조 |
|---|---|---|---|
| Hu 외, "In-Context Learning for Few-Shot Dialogue State Tracking", Findings of EMNLP 2022 ([원문](https://aclanthology.org/2022.findings-emnlp.193.pdf)) | 영어 예약 대화에서 칸(식당, 시간 등)이 어떻게 바뀌는지 LLM이 예시를 보고 출력 | MultiWOZ 2.4, code-davinci-002, JGA: 예시를 고르는 자료가 1%일 때 48.35%, 100%일 때 62.43%(표 1, 3번 실행 평균) | 맞음 |
| Choi 외, "KILDST", ICON 2022 (03 2장 라) | 한국어 2인 약속 채팅에서 날짜·시간·장소를 뽑음 | JGA 77.80%. 참석자별 조건과 출처는 칸에 없음 | 맞음(03) |
| Kalia 외, "Monitoring Commitments in People-Driven Service Engagements", IEEE SCC 2013 ([원문](https://www.csc2.ncsu.edu/faculty/mpsingh/papers/societal/SCC-13-people.pdf)) | 영어 이메일과 업무 채팅(HP IT 장애 처리 기록)에서 약속이 생기거나 지켜지는 문장을 분류. 약속을 "누가, 누구에게, 어떤 조건에서, 무엇을"로 표현 | 약속이 생기는 문장 F1: 이메일 0.89, 채팅 0.81(나이브 베이즈, 10겹 교차검증, 표 VII·VIII). 조건 칸만의 점수는 없음 | 맞음 |
| Pareti, "PARC 3.0: A Corpus of Attribution Relations", LREC 2016 ([원문](https://aclanthology.org/L16-1619.pdf)) | 영어 뉴스에서 인용 표현, 출처, 인용 내용을 따로 표시한 말뭉치 | 주석자 사이 일치도: 표현 1.00, 출처 0.91, 내용 0.94(표 2) | 맞음 |
| Murzaku 외, "Towards Generative Event Factuality Prediction", Findings of ACL 2023 ([원문](https://aclanthology.org/2023.findings-acl.44.pdf)) | 영어 문장에서 "누구 관점에서, 어떤 일을, 얼마나 사실로" 말했는지를 함께 뽑음 | Flan-T5, 시험 392개, 출처 F1 0.894, 대상(사건) F1 0.724, 셋 모두 맞힘 F1 0.535(표 2·3) | 맞음 |

읽은 것

1) 칸 하나는 잘 맞혀도 칸끼리의 관계까지 맞히기는 훨씬 어렵습니다(Murzaku 외: 출처 0.894 대 셋 모두 0.535). 우리도 칸별 점수와 발화 전체 점수를 따로 냅니다.
2) 인용과 출처를 따로 칸으로 두는 방식(PARC 3.0)은 우리 "말한 사람, 원래 출처" 칸의 선례입니다.

### 다. 틀(템플릿)로 문장 만들기: 칸에서 코드가 문장을 찍음

| 연구 | 한 일 | 결과(조건) | 대조 |
|---|---|---|---|
| Puzikov, Gurevych, "E2E NLG Challenge: Neural Models vs. Templates", INLG 2018 ([원문](https://aclanthology.org/W18-6557.pdf)) | 영어 식당 정보 칸에서 문장을 만듦. 결정적 템플릿 방식(Model-T, 저자가 자료를 보고 만든 템플릿과 간단한 규칙)과 신경망(TGen)을 비교 | 개발 자료 100건을 사람이 검사: 내용 빠뜨림 템플릿 0건·TGen 9건, 내용 바꿈 템플릿 0건·TGen 4건(표 3) | 맞음 |

읽은 것: 칸이 맞으면 규칙으로 만든 문장은 내용을 빠뜨리거나 바꾸지 않습니다. 다만 틀린 칸도 그대로 옮기므로, 문장 쪽이 아니라 칸 쪽을 채점해야 합니다.

## 4. 한국어 연구와 자료

### 가. 연구

| 연구 | 한 일 | 결과 | 대조 |
|---|---|---|---|
| 박진솔, 최맹식, Andrew Matteson, 이충희, 「생략복원을 위한 ELECTRA 기반 모델 최적화 연구」, 한글 및 한국어 정보처리 학술대회 2021, 329~334쪽 ([원문](https://koreascience.kr/article/CFKO202130060666823.page)) | 생략된 주어를 앞 문구에서 찾아 복원. 국립국어원 무형 대용어 복원 말뭉치(문어 7,265문서)로 ELECTRA 학습 | 가장 좋은 조합 F1 75.68(표 4). 문어 자료라 단톡과는 다름 | 맞음 |
| Jung, Lee, "Deep Neural Architecture for Recovering Dropped Pronouns in Korean", ETRI Journal 2018 ([원문](https://onlinelibrary.wiley.com/doi/pdf/10.4218/etrij.2017-0085)) | 한국어 문장에서 생략된 대명사의 종류(인칭) 예측 | 학습 33,434문장, 시험 1,000문장, 2층 GRU F1 70.93(표 4). 그 사람이 대화의 누구인지는 다루지 않음 | 맞음 |
| Lee, Noh, Lee, "A Testset for Context-Aware LLM Translation in Korean-to-English Discourse Level Translation", COLING 2025 ([원문](https://aclanthology.org/2025.coling-main.110.pdf)) | 한국어 담화를 영어로 옮길 때 생략된 주체를 문맥으로 채우는지 사람이 평가 | 영형 대용어 100항목, GPT-4o(gpt-4o-2024-05-13) 사람 평가(3점 척도) 2.37 → 문맥을 먼저 검토하게 하면 2.68(표 2) | 맞음 |
| Shin 외, "KoBALT: Korean Benchmark For Advanced Linguistic Tasks", arXiv 2505.16125, 2025 ([원문](https://arxiv.org/abs/2505.16125)) | 한국어 언어 현상 700문항으로 LLM 평가(논문 글에는 20개로 적혔으나 표의 모델은 18개) | 가장 잘한 모델(Claude 3.7 Sonnet) 61%(표 3). 생략 범주 11문항에서 가장 높은 점수 0.36, GPT-4o 0.18(표 4) | 맞음 |
| 구영은, 김지연, 홍문표, 김영길, 「한국어 대화문 화행 자동분류를 위한 언어학적 기반연구」, 한글 및 한국어 정보처리 학술대회 2017 ([원문](https://skkhmp.github.io/papers/한국어%20대화문%20화행%20자동분류를%20위한%20언어학적%20기반연구.pdf)) | 한국어 대화 1,835발화의 화행(질문, 수락, 거절, 약속 등) 분류 | 수락 1건, 거절 2건, 약속 5건으로 이런 범주는 자료가 매우 적음(표 5). 전체 분류 정확도 40.27% → 59.56%(표 6) | 맞음 |
| 송재목, 「한국어 증거성표지의 중복실현」, 비교문화연구 22, 2011 ([원문](https://journal.kci.go.kr/ccs/archive/articlePdf?artiId=ART001542467)) | '-다고 해'가 '-대'로, '-라고 해'가 '-래'로 줄어드는 전언 표지를 문법으로 설명 | 356쪽 각주 4. 문법 분석이고 자동 인식 실험은 없음 | 맞음 |
| Alrahabi, Desclés, Suh, "Direct Reported Speech in Multilingual Texts", FLAIRS 2010 ([원문](https://cdn.aaai.org/ocs/1338/1338-7754-1-PB.pdf)) | 규칙으로 여러 언어의 직접 인용을 찾음 | 한국어 직접 인용 진술 범주 정밀도 93%, 재현율 85%, 한국어 평가자 18명(6장, 166쪽). 단톡의 간접 전언('못 오신대')에는 그대로 쓸 수 없음 | 맞음 |

### 나. 쓸 수 있는 자료

| 자료 | 내용 | 받는 곳 | 대조 |
|---|---|---|---|
| 국립국어원 무형 대용어 복원 말뭉치(2020, 2024, 2025) | 생략된 성분을 복원해 표시한 말뭉치. 2024년 판은 신문·일상 대화 각 100만 어절에서 복원 서술어 문어 134,758개, 구어 169,690개(보고서 45쪽 표 11). 2025년 판은 인용절에서 생략된 화자·청자를 '화자', '청자'로 복원하는 지침이 있음(보고서 70쪽 표 35) | 모두의 말뭉치에서 이용 약정 후 신청 ([신청](https://kli.korean.go.kr/corpus/request/corpusRegist.do), [2024 보고서](https://www.korean.go.kr/front/reportData/reportDataView.do?mn_id=207&report_seq=1188), [2025 보고서](https://www.korean.go.kr/front/reportData/reportDataView.do?mn_id=207&report_seq=1224)) | 맞음 |
| 국립국어원 상호 참조 해결 말뭉치 2019 | 같은 대상을 가리키는 표현을 연결한 말뭉치. 3,025,769어절, 표본 7,688개(문어 7,265, 구어 423, 보고서 35쪽 표 10) | 같음 ([보고서](https://www.korean.go.kr/front/reportData/reportDataView.do?mn_id=207&pageIndex=1&report_seq=1010&searchOrder=)) | 맞음 |
| TIDES (Lee 외, COLM 2026) | 대학생 팀 프로젝트의 실제 카카오톡 채팅(한국어 팀 7팀 중 6팀) | [GitHub](https://github.com/cstl-kaist/TIDES_dataset) | 맞음(03) |

### 다. 못 찾은 것

1) 3명 이상 한국어 단톡에서 생략, 화자, 조건, 전언 출처까지 한꺼번에 LLM으로 잰 연구는 Claude와 GPT 모두 찾지 못했습니다.
2) 단톡의 간접 전언('-대요', '-래')을 자동으로 찾는 한국어 연구도 찾지 못했습니다.
3) 못 찾은 것이지 없다는 증명은 아닙니다.

## 5. LLM 활용법 비교

| 활용법 | 근거 연구(조건) | 대조 | 우리 판단 |
|---|---|---|---|
| 문장을 바로 쓰게 함 | Cao 외 2024: GPT-4 EM 35.7(중국어 REWRITE) | 맞음 | 비교 실험의 기준으로만 둠 |
| JSON 칸 채우기 | Dagdelen 외, "Structured information extraction from scientific text with large language models", Nature Communications 2024 ([원문](https://perssongroup.lbl.gov/papers/dagdelen_structured_information_extraction_2024.pdf)): 같은 관계 추출(시험 77문장)에서 GPT-3는 JSON F1 0.725 대 꼴 문장 0.778, Llama-2 70B는 0.821 대 0.814(표 4) | 맞음 | JSON이 늘 더 정확해서가 아니라, 코드가 칸마다 검사하고 같은 문장을 다시 만들 수 있어서 택함 |
| 출력 모양 강제 | Geng 외, "Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning", EMNLP 2023 ([원문](https://aclanthology.org/2023.emnlp-main.674.pdf)): LLaMA-33B, 예시 4개, F1 17.5 → 36.0(표 1) | 맞음 | 목록에 없는 ID는 막지만, 목록에 있는 다른 사람을 고르는 실수는 못 막음. 그래서 코드 검사도 둠 |
| 먼저 다시 쓰고 칸 채우기(두 번 호출) | Lin, Xia, Fang, Findings of IJCNLP-AACL 2023 ([원문](https://aclanthology.org/2023.findings-ijcnlp.31.pdf)): GPT-3.5 예시 학습 51.8% → 다시 쓴 뒤 65.3%, 미세조정 T5는 81.2% → 75.2%로 오히려 떨어짐(표 1) | 맞음 | 한 번 호출과 두 번 호출을 비교 실험으로 정함 |
| 예시 수 | Xie 외, "Empirical Study of Zero-Shot NER with ChatGPT", EMNLP 2023 ([원문](https://aclanthology.org/2023.emnlp-main.493.pdf)): 중국어 개체명, 예시 0·3·5·10개에서 F1 35.16·38.67·44.51·52.45(표 4) | 맞음 | 같은 꼴을 반복하기보다 칸이 달라지는 짝(가면/갈 때만, 출처 있는/없는 전언)을 예시로 |
| 여러 번 뽑아 다수결 | Xie 외 2023: 5번 뽑아 투표해도 35.16 → 35.79(표 2) | 맞음 | 효과가 작아 첫 판에서 뺌 |
| 검사 후 다시 시키기 | 03 4장 라 1)의 설계 | - | 코드가 없는 ID, 없는 메시지 번호, 빈 조건을 짚어 한 번 다시 시킴 |

## 6. 우리 방법

### 가. 흐름

```mermaid
flowchart LR
    A["단톡<br>원문"] --> B["준비<br>(코드)"]
    B --> C["칸 채우기<br>(LLM)"]
    C --> D["검사<br>(코드)"]
    D -->|실패| C
    D --> E["단순 문장<br>(코드)"]
```

| 단계 | 하는 일 |
|---|---|
| 준비(코드) | 메시지 번호, 사람·행사 ID, 초성체 풀이, 전언 표시, 같은 사람이 이어 보낸 메시지 묶기 |
| 칸 채우기(LLM) | 원문, ID 목록, 대비 예시를 주고 발화마다 JSON 칸을 받음 |
| 검사(코드) | JSON 형식, ID가 목록에 있는지, 근거 메시지 번호가 있는지. 실패하면 오류를 붙여 한 번 다시 시킴 |
| 단순 문장(코드) | 칸에서 정해진 꼴의 문장을 만듦 |

1) LLM은 말뜻을 읽는 데(칸 채우기)만 씁니다. 문장은 코드가 칸에서 만듭니다(3장 다).
2) 다시 시켜도 실패한 발화는 "보류"로 표시하고 전제에서 뺍니다.
3) 전언 표시는 힌트로만 줍니다. 12/4에 형태소 분석기(Kiwi)와 규칙으로 TIDES 채팅을 훑어 보니, 잡힌 메시지 표본 40개 중 29개만 실제 전언이었고 나머지는 자기 말 인용, 부탁, 가정이었습니다.

### 나. 칸에서 고칠 것

GPT 조사와 TIDES를 읽으며 나온 것입니다. 03 4장 다의 칸 정의를 이렇게 고치자고 제안합니다.

1) 발화 기능(질문, 의향)과 전언 여부를 따로 둡니다. "교수님 못 오신대?"는 질문이면서 전언입니다.
2) '못'(할 수 없음)을 보존합니다. 불참 칸 하나로는 "못 오신다"를 다시 만들 수 없습니다.
3) 전달자, 참석 대상, 원래 출처를 다른 칸에 둡니다. "교수님 이번엔 못 오신대요"에서 전달자는 조교, 대상은 교수이고, 원래 누가 알려 줬는지는 알 수 없어 "미상"이 정답입니다.
4) 같은 사람이 두 번 말했을 때 앞 말을 고친 것인지 조건을 더한 것인지 칸으로 구분합니다.
5) '-거든'(이유), '-야겠다'(의향)처럼 글자만 보고 조건을 만들면 안 되는 어미가 있습니다([국립국어원 한국어기초사전 「-어야」](https://krdict.korean.go.kr/kor/dicSearch/SearchView?ParaWordNo=80224), [「-거든」](https://krdict.korean.go.kr/kor/dicSearch/SearchView?ParaWordNo=66501)).

### 다. 채점

1) 칸별 정확도: 누구, 불참, 조건 대상, 조건 방향, 모두/하나라도, 전언, 원래 출처, 근거 메시지
2) 발화 전체가 맞은 비율
3) 빠뜨린 것과 지어낸 것의 수
4) 정답은 두 사람이 모델 출력을 보지 않고 따로 쓰고, 일치도를 냅니다(11 문서 3장).

## 7. 정리

1) 대화 → 단순 문장은 "칸 채우기(LLM) + 템플릿 문장(코드)"으로 만듭니다. 칸 채우기는 정보 추출 연구, 템플릿 문장은 E2E 연구가 근거입니다.
2) 한국어 단톡에서 이 전체를 잰 연구는 찾지 못했으므로, 정확도는 우리 자료로 직접 잽니다.
3) LLM에게 문장을 바로 쓰게 하는 방식과 두 번 호출하는 방식은 비교 실험으로 둡니다.
