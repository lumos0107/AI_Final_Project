# 단순 문장 → 명제식: 선행 연구, 방법, LLM 활용 (12/4)

파트 A의 3단계(단순 문장을 명제식으로)를 어떻게 만들지 정하려고 선행 연구를 다시 조사한 결과입니다. 03의 3장 가(3단계 행)와 4장 라(명제식 만들기)를 넓혔습니다.

## 1. 조사 방법

1) GPT(GPT-6.2-Astra, 추론 max, 웹 검색)에 같은 질문을 맡겼습니다. 요청과 답 원문은 [gpt_review/10_sentence_to_formula_request.md](gpt_review/10_sentence_to_formula_request.md), [gpt_review/10_sentence_to_formula_answer.md](gpt_review/10_sentence_to_formula_answer.md)에 있습니다.
2) 이 문서에 쓴 수치는 원문과 다시 대조했고, 결과를 "대조" 칸에 적었습니다.
3) 지표 이름

| 지표 | 뜻 |
|---|---|
| 구문 통과율 | 만든 식을 풀이기가 읽을 수 있는 비율(뜻이 맞는지는 모름) |
| 식 동치율 | 만든 식이 정답 식과 뜻이 같은 비율(모든 참·거짓 조합에서 같은 값) |
| 결론 정답률 | 식으로 계산한 문제의 답이 맞은 비율 |

## 2. 하려는 일

"수빈이 MT에 참석하면 지현은 MT에 참석한다"를 `수빈 → 지현`으로 바꾸는 일입니다. 우리 단순 문장은 꼴이 정해져 있고, 원자는 "사람이 행사에 참석한다" 하나뿐이며, 논리는 명제논리와 인원 수 비교까지입니다(03 2장 다).

## 3. 선행 연구의 세 갈래

### 가. 규칙·문법: 꼴이 정해진 문장을 규칙으로 바꿈

| 연구 | 한 일 | 대조 |
|---|---|---|
| Fuchs, Kaljurand, Kuhn, "Attempto Controlled English for Knowledge Representation", Reasoning Web 2008 ([원문](https://attempto.ifi.uzh.ch/site/pubs/papers/reasoningweb2008_fuchs.pdf)) | 정해진 문법의 영어(ACE)를 파서가 1차 논리로 바꿈. 문법에 맞는 문장에는 정해진 해석 하나를 줌 | 03에서 확인 |
| Ranta, "Translating between Language and Logic: What Is Easy and What Is Difficult", CADE-23, 2011 ([원문](https://www.cse.chalmers.se/~aarne/articles/cade2011.pdf)) | Grammatical Framework: 하나의 추상 구문(나무)에 자연어와 논리 기호 표기를 각각 붙여 문장과 논리식을 함께 만듦(3.1·3.3·4.2절) | 맞음 |
| Lee, Choi, Lee, COMPSAC 1996 (03 3장 가) | 한국어 구문을 따르는 형식 언어를 1차 논리식으로 옮김. 도구 공개 흔적은 없음 | 12/3 원문 확인 |
| 이대홍, 유한석, 박상원, 「자연어의 논리식으로의 변환을 이용한 고급검색 및 이를 활용한 히스토리 검색」, 정보처리학회논문지 소프트웨어 및 데이터 공학 9(6), 2020 ([원문](https://ktsde.kips.or.kr/digital-library/manuscript/file/23580/03-20M-05-001E-%EC%9D%B4%EB%8C%80%ED%99%8D_195-204.pdf)) | 한국어 검색어를 형태소 분석과 규칙으로 AND·OR·NOT 검색식으로 바꿈. LLM 없음. 질의 하나에서 상위 60개 결과 중 맞는 비율 31% → 80%(그림 8) | 맞음 |

읽은 것: 꼴만 정해지면 규칙으로 정확히 바뀝니다. 특히 Ranta 2011의 "한 나무에서 문장과 식을 함께 만든다"는 우리 설계(같은 논리식 나무에서 단순 문장과 명제식을 찍음)와 같은 방식입니다.

### 나. LLM이 식을 바로 씀

| 연구 | 한 일 | 결과(조건) | 대조 |
|---|---|---|---|
| Olausson 외, "LINC", EMNLP 2023 ([원문](https://aclanthology.org/2023.emnlp-main.313.pdf)) | 영어 전제를 LLM이 1차 논리식으로 쓰고 증명기(Prover9)가 판정 | GPT-4(gpt-4-0613), 10번 뽑아 다수결, 결론 정답률 FOLIO 검증 182건 72.5%, ProofWriter 360건 98.3%(그림 3) | 맞음 |
| Pan 외, "Logic-LM", Findings of EMNLP 2023 ([원문](https://aclanthology.org/2023.findings-emnlp.248.pdf)) | LLM이 식을 쓰고 풀이기 오류 메시지를 받아 고침 | GPT-4, FOLIO, 고친 뒤 실행 가능률 79.9% → 85.8%, 실행된 것 중 정답률 80.4% → 79.9%(표 3). 고치기는 실행 가능률만 올림 | 맞음 |
| Han 외, "FOLIO", EMNLP 2024 ([원문](https://aclanthology.org/2024.emnlp-main.1229.pdf)) | 사람이 정답 식을 붙인 영어 추론 자료, LLM 번역 과제 | GPT-4, 시험 226건, 예시 없이 구문 통과 86.1%·결론 정답 51.7%, 예시 8개 93.9%·63.8%(표 5) | 맞음 |
| Brunello 외, "Do LLMs Really Struggle at NL-FOL Translation?", AAAI 2026 ([원문](https://arxiv.org/pdf/2511.11816)) | 쓸 술어와 상수를 미리 정해 주고 번역, 정답 식과 동치인지 풀이기로 채점 | o3-mini, 5번 평균 식 동치율 Tarski's World 159문장 0.94, FOLIO 전제 1,565문장 0.80(표 2) | 맞음 |
| Brunello 외, "Evaluating LLMs Capabilities at Natural Language to Logic Translation: A Preliminary Investigation", OVERLAY 2024 ([원문](https://ceur-ws.org/Vol-3904/paper13.pdf)) | 작은 모델로 영어 문장을 1차 논리로, 표현 종류별 정답률 | 전체 Llama 3.1 8B 87.50%, Gemma 2 9B 87.98%(표 4). "only if"가 든 문장 88.89%·100%, "if and only if" 60.00%·80.00%(표 7) | 맞음 |
| Steffes, Sasdelli, "Catch the Platypus! Negated Conditionals as a Challenge for Machine Translation from Natural Language into Logical Formalisms Using Large Language Models", Journal of Computational Law and Legal Technology 2026 ([원문](https://ojs.bonviewpress.com/index.php/JCLLT/article/download/9092/1908/47757)) | 부정이 든 조건문이 나오는 영어 대화 4개를 LLM이 논리식으로 | GPT-5 단순 지시 2/4, 자세한 지시 3/4(표 1~3에서 셈). 의도한 `P → ¬Q`를 `¬(P → Q)`로 쓴 오류(4.1절) | 맞음 |

읽은 것

1) 어휘를 미리 정해 줘도 LLM은 조건 방향("only if"), 양방향("if and only if"), 부정 위치에서 틀립니다. 우리 문장에서 가장 중요한 부분이 바로 이것입니다.
2) 풀이기 오류를 돌려주어 고치게 하면 읽을 수 있는 식은 늘지만 뜻은 나아지지 않았습니다(Logic-LM).

### 다. 중간 나무를 거쳐 코드가 식을 찍음

| 연구 | 한 일 | 결과(조건) | 대조 |
|---|---|---|---|
| Putra 외, "NL2Logic: AST-Guided Translation of Natural Language into First-Order Logic with Large Language Models", Findings of EACL 2026 ([원문](https://aclanthology.org/2026.findings-eacl.317.pdf)) | LLM이 문장 부분마다 연산자를 골라 JSON 노드를 만들고, 코드가 나무를 조립해 식을 출력 | FOLIO에서 구문 통과율이 거의 모든 모델에서 0.9 이상으로 오름(Gemma-2-27B 0.81 → 0.99, 표 1). 추론 정답률은 작은 모델에서 오르고(Qwen-2.5-7B 0.01 → 0.37) 큰 모델에서는 떨어짐(Gemma-2-27B 0.61 → 0.40, 표 3) | 맞음 |

읽은 것: 나무 꼴을 강제하면 식을 못 읽는 오류는 사라지지만, 뜻이 맞는지는 별개입니다. NL2Logic에서는 LLM이 나무 모양까지 정했습니다. 우리는 LLM이 정해진 칸만 채우고 나무 모양은 코드가 정하므로, LLM이 나무를 잘못 쪼개는 오류는 생기지 않습니다.

### 라. 형식 검증기(Lean 등)와 잇기

| 연구 | 한 일 | 결과(조건) | 대조 |
|---|---|---|---|
| Jiang, Fonseca, Cohen, "LeanReasoner", NAACL 2024 ([원문](https://aclanthology.org/2024.naacl-long.416.pdf)) | GPT-4가 영어 추론 문제를 Lean으로 옮기고, 사람이 원문 사실을 다 옮겼는지 검사 | 형식화 정답률 ProofWriter 94%, FOLIO 60%. 줄마다 주석을 쓰게 하면 99%, 75%(표 1) | 맞음 |

읽은 것: Lean이 통과했다는 것은 "입력한 식에서 결론이 따른다"까지입니다. 식이 원문 뜻과 맞는지는 따로 확인해야 합니다.

### 마. 한국어

1) 한국어 문장을 LLM으로 명제식이나 1차 논리식으로 바꾼 연구는 Claude와 GPT 모두 찾지 못했습니다.
2) 규칙으로 바꾼 연구는 가의 Lee·Choi·Lee 1996과 이대홍 외 2020이 있습니다.
3) 부정이 무엇에 붙는지(조건 쪽인지 결과 쪽인지)에 따라 뜻이 달라집니다(4장 가 표의 마지막 두 줄). 그래서 칸에서 부정을 조건과 결과에 따로 둡니다.

## 4. 조건문을 옮기는 규칙

### 가. 방향

`S`를 수빈의 참석, `J`를 지현의 참석이라 하면, 방향을 확인하는 가장 쉬운 방법은 그 문장이 금지하는 경우를 보는 것입니다.

| 단순 문장 | 식 | 금지하는 경우 |
|---|---|---|
| 수빈이 참석하면 지현은 참석한다 | `S → J` | 수빈은 가고 지현은 안 감 |
| 수빈이 참석할 때만 지현은 참석한다 | `J → S` | 지현은 가고 수빈은 안 감 |
| 두 방향을 다 말함 | `S ↔ J` | 둘 중 한 명만 감 |
| 수빈이 참석하지 않으면 지현은 참석한다 | `¬S → J` | 둘 다 안 감 |
| 수빈이 참석하면 지현은 참석하지 않는다 | `S → ¬J` | 둘 다 감 |

### 나. 조건문 완성

1) "가면 감"을 "안 가면 안 감"까지 읽는 현상(조건문 완성)이 있습니다(Geis, Zwicky, "On Invited Inferences", Linguistic Inquiry 2(4), 1971). 이렇게 읽는 비율은 문맥에 따라 크게 달랐습니다(Farr 2011, 03 2장 라 3).
2) 그래서 `↔`는 두 방향을 다 말했을 때만 씁니다. "수빈이 가면 나도 가. 수빈이 안 가도 교수님이 부르면 갈 거야"처럼 첫 문장만 보고 역방향을 넣으면 두 번째 가능성이 사라집니다.
3) 이 규칙과 결론의 뜻(확정·미정·최대)의 관계는 12/4 3·4단계 시험에서 따로 정리했습니다(#32에서 파트 B와 맞출 것).

## 5. 우리 방법

### 가. 흐름

```mermaid
flowchart LR
    A["검사한<br>JSON 칸"] --> B["논리식 나무<br>(코드)"]
    B --> C["단순 문장<br>(사람 확인)"]
    B --> D["명제식<br>계산·Lean"]
```

단순 문장은 사람이 원 메시지 옆에서 맞는지 읽어 보는 용도이고, 명제식은 결론 계산과 Lean 검증에 씁니다.

1) 칸이 이미 정해져 있으므로 3단계는 코드 규칙으로 충분합니다. 만든 단순 문장을 LLM에 다시 읽혀 식으로 바꾸면 조건 방향을 두 번 정하게 되어 오류만 늘어납니다.
2) 같은 나무에서 문장과 식을 함께 찍으므로 둘이 서로 어긋날 수 없습니다(Ranta 2011과 같은 방식).
3) 12/4에 대화 예 4개를 이 방식으로 명제식으로 바꾸고, 찍어 낸 Lean 코드가 Lean v4.37.0-rc2(live.lean-lang.org)에서 통과하는 것을 확인했습니다. 일부러 넣은 틀린 결론은 반례와 함께 실패했습니다.

### 나. 확인 방법

1) 진리표 비교: 사람이 몇 명뿐이라 모든 참석 조합에서 정답 식과 만든 식을 비교할 수 있습니다. 다르면 값이 갈리는 조합 하나를 오답 근거로 남깁니다.
2) 정답 식은 우리 코드로 만들지 않고 두 사람이 원문을 보고 직접 씁니다. 같은 코드로 만들면 같은 실수가 그대로 통과합니다. 공개 영어 자료의 정답 식에도 오류가 많았다는 보고가 있습니다(Brunello 외, "Fixing FOLIO and MALLS", EMNLP 2026 ([원문](https://aclanthology.org/2026.emnlp-main.576.pdf)): FOLIO 검증부 사례 275개(이야기 73, 결론 202) 중 117개, MALLS 시험부 첫 100문장 중 42개, 표 1).
3) 짝 문장 시험: "면/때만/양방향", "모두/하나라도", "조건 부정/결과 부정"에서 하나만 바꾼 짝으로 오류 원인을 따로 셉니다.
4) 역번역 화면: 식에서 다시 만든 문장을 원 메시지 옆에 보여 주어 사람이 방향을 읽어 볼 수 있게 합니다.

## 6. 정리

1) 단순 문장 → 명제식은 코드 규칙으로 만듭니다. 꼴이 정해진 문장에는 규칙이 정확하고(3장 가), LLM은 어휘를 정해 줘도 조건 방향과 부정 위치에서 틀리기 때문입니다(3장 나).
2) LLM이 필요한 곳은 2단계(말뜻 읽기)까지입니다.
3) 3단계의 정확도는 "사람이 쓴 정답 칸을 넣었을 때 코드가 만든 식이 진리표로 맞은 비율"로 따로 잽니다.
