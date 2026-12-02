# 선행 연구 주장 원문 대조 (2026-12-02, Claude)

다른 조사자가 쓴 주장 13개를 원문과 하나씩 맞춰 본 기록입니다. 보고서 파일은 고치지 않았습니다.

## 1. 대조 방법과 판정 요약

### 가. 방법

1) arXiv 논문은 PDF를 내려받아 글자로 바꾼 뒤 숫자와 문장을 찾았습니다. 표가 글자 추출에서 칸이 밀리는 경우(Lim 외 표 2·3, Shin 외 표 2, Vossel 외 표 5, Logic-LM 표 3·그림 4)는 그 쪽을 그림으로 그려 눈으로 다시 확인했습니다.
2) 학회 이름은 arXiv 초록 쪽의 Comments 칸으로 확인했습니다.
3) 장우성 외 2020은 KoreaScience PDF를, Lean 4는 GitHub의 lean4 저장소 master 소스와 Lean 언어 참조 문서를 직접 열었습니다.
4) 판정 기준: 맞음(숫자·위치·뜻이 모두 원문과 같음), 일부 틀림(숫자는 있으나 범위·대상·묶음이 원문과 다름), 틀림, 확인 못 함.

### 나. 판정 요약

| 번호 | 대상 | 판정 | 한 줄 요지 |
|---|---|---|---|
| 1 | Bertsch 외 2022 | 맞음 | 86%, 이름 지어내기 모두 4.1절에 있음. 비교 대화는 22개뿐 |
| 2(가) | Lim 외 2026 자료 | 맞음 | 일본 LINE 단톡방 47개 |
| 2(나) | Lim 외 2026 표 2·3 | 맞음 | 1.00·1.00(표 2), 0.99·0.38(표 3). 0.38은 Positive-F1 |
| 2(다) | 다른 조사자 설명 | 일부 틀림 | 숫자는 표에 있으나 0.82(3단계 지각)를 '명시적'으로 묶은 것이 원문 분류와 어긋남 |
| 3 | Murzaku·Rambow 2025 | 맞음 | 중첩 F1 최고 25.3(DeepSeek r1 Hybrid), Hybrid가 모든 모델에서 Unified보다 나음 |
| 4 | Shin 외 2021 | 맞음 | 0.82 / 0.68 / 0.50(표 2, 작은 시험 표본) |
| 5 | Hao 외 2024 | 맞음 | 표 8, GPT-4 시험 세트 90.2 → 97.0 |
| 6 | Brunello 외 2026 | 맞음 | 표 2, o3-mini FOLIO .80, Stanford .94 |
| 7 | Vossel 외 2025 | 맞음 | arXiv 2509.22338. 38.83은 표 5, 70.27은 4.2절 본문(표 없음) |
| 8 | Morosi 외 2026 | 일부 틀림 | 88%는 맞음. LLM 25개가 두 무리로 다 나뉘지 않음(12개·8개, 나머지 5개는 어느 쪽도 아님) |
| 9 | Logic-LM 2023 | 맞음 | 실행 비율은 오르고 실행 정확도는 -1.2~+2.6 변화. 단 4.4절은 최종 성능이 '조금 오른다'고도 씀 |
| 10 | MultiLexNorm++ 2026 | 맞음 | 한국어만 모든 LLM에서 ERR이 음수(표 2, 표 6). 초성체 따로의 결과는 없음 |
| 11 | 장우성 외 2020 | 일부 틀림 | 78개는 '조건문'이 아니라 기능 요구사항 전체. 75개 바르게 분석. 원인·결과를 가진 문장은 23개뿐 |
| 12 | AutoConcierge 2023 | 맞음 | 3.1절, E2E 자료 첫 500개에서 89.33%. 대화 자료가 아님 |
| 13 | Lean 4 한글 식별자 | 맞음 | 한글은 식별자 글자 범위 밖, «지현»은 됨. 소스·문서로 확인(직접 실행은 안 함) |

## 2. 주장별 대조

### 가. 주장 1: Bertsch 외 2022 (arXiv 2210.15462)

1) 판정: 맞음
2) 원문 위치와 값
   - 논문: Amanda Bertsch, Graham Neubig, Matthew R. Gormley. "He Said, She Said: Style Transfer for Shifting the Perspective of Dialogues". arXiv Comments 칸에 "Findings of EMNLP 2022, 18 pages"라고 적혀 있습니다.
   - 4.1절 "Formulation of the Prediction Problem"의 Results 문단(PDF 4쪽).
   - 문제 설정 4가지 중 "left and right context"(입력은 대화 전체, 바꿀 발화 하나를 [SEP]로 표시, 출력은 그 발화 하나)가 "no context"(발화 하나만 입력)보다 86% 선호되었습니다. 맹검 비교 대화 22개, 평가자 2명, Cohen's kappa 0.62.
3) 원문 인용
   - "In our blind comparison of 22 conversations, the left and right context model was preferred over the no context model 86% of the time (2 annotators, Cohen's kappa 0.62)."
   - "we observe a high rate of named entity hallucination in the converted outputs. For instance, for the input utterance "Hannah: Hey, do you have Betty's number?", the no context model outputs "Hannah asks John if he has Betty's number." However, the other conversational partner in this dialogue is "Amanda," not "John.""
4) 보탤 점
   - 86%는 문맥 없는 모델과의 1:1 비교이고, 대화 22개라는 작은 규모입니다.
   - 모델은 BART-large 미세조정이고, 자료는 SAMSum(사람이 만든 합성 메신저 대화)입니다.
   - 대화 전체를 한 번에 바꾸는 "conversation-level" 모델은 따로 있으며, 자동 지표가 더 낮았습니다(표 2, ROUGE-L 51.80 대 62.04). "대화 전체를 문맥으로 준 모델"이 가리키는 것은 conversation-level이 아니라 left and right context 모델입니다.

### 나. 주장 2: Lim 외 2026 (arXiv 2601.05582)

1) 논문: Sung-Yoo Lim, Koki Sato 외. "Can large language models interpret unstructured chat data on dynamic group decision-making processes? Evidence on joint destination choice". 2026-01-09 제출(v1).

2) (가) 자료: 맞음
   - 3.1절: 일본 LINE 단톡방 47개. 친구 3~5명이 외식 장소를 정하는 실제 대화(x-GDP 자료, Parady 외 2025b).
   - 인용: "The x-GDP dataset used in this study comprises 47 LINE messenger group chats documenting real-time restaurant choice negotiations"
   - 인용(1절): "group chat data collected via LINE, Japan's most widely used messaging platform"
   - 저자 일부가 아주대(한국) 소속이라 한국 자료로 오해하기 쉽지만, 자료는 일본 것입니다.

3) (나) GPT-5 수치: 맞음(단서 하나)
   - 표 2(13쪽, 1단계, 기법 ND·ZS·CoT의 평균): 참여자 목록 1.00, 식당 목록 1.00, 최종 선택 식당 0.95(ND 0.92, ZS 0.96, CoT 0.95), 제안 목록 0.67, 응답 목록 0.41.
   - 표 3(13~14쪽, 2~4단계, 기법 CoT·SR·PD·MoRE의 평균): 누가 어떤 식당을 꺼냈나(Mentioned Table, 2단계) 0.99, 식당에 대한 지각(Perception Table, 3단계) 0.82, 이유 해석(Interpretation Table, 4단계) 0.38.
   - "참여자·대상 찾기 0.99~1.00"은 참여자 1.00, 식당 목록 1.00(표 2), 2단계 연결 0.99(표 3)와 맞습니다. 다만 최종 선택 식당까지 '대상'에 넣으면 0.95입니다.
   - "숨은 이유 추론 0.38"은 표 3 4단계 평균과 맞지만, 이 값은 일반 F1이 아니라 Positive-F1(정답에 이유가 하나 이상 있는 칸만 평균)입니다.
   - 인용: "Across all prompting strategies, performance remains low (Positive-F1=0.37–0.40), indicating that the model infrequently selects the same reasoning factors as humans."

4) (다) "명시적인 말은 F1 0.82 이상, 함축은 0.37~0.44": 일부 틀림
   - 숫자 출처: 0.82는 표 3의 3단계 지각 표(기법별 0.82~0.83)입니다. 0.37~0.44는 표 3 4단계 기법별 0.37~0.40과 표 2 응답 목록 기법별 0.38~0.44를 합친 범위로 보입니다(또는 4.2절 "In Step 4, the average F1 score was approximately 0.44").
   - 어긋나는 점 1: 논문은 3단계 지각을 '명시적 추출'이 아니라 주관적 과제로 분류하고 "partial alignment"라고 씁니다. 논문이 "정답이 정해진 과제"로 묶은 것은 1.1단계와 2단계로, 값은 0.92~1.00입니다.
     인용: "In contrast, the LLM shows substantial difference from human annotation in subjective tasks." / "In Step3, the model shows partial alignment with human annotations when evaluating each participant's perception toward restaurants (F1 = 0.82–0.83)."
   - 어긋나는 점 2: 논문이 "명시적으로 드러나는 경우가 많다"고 한 제안 목록(자기 주장 강도)은 0.65~0.69로 0.82보다 낮습니다.
     인용: "Egocentrism in suggestions is often expressed explicitly, making it easier for the model to detect"
   - 정리: (나)는 표 값과 그대로 맞습니다. (다)는 숫자는 표 2·3에 있지만 '명시적 대 함축'으로 묶는 방식이 원문 분류(정답이 정해진 과제 / 주관적 과제)와 다릅니다. 인용할 때는 (나)처럼 단계별 값을 그대로 쓰는 편이 안전합니다.
   - 덧붙임: 4.2절 정성 분석에는 표와 다른 평균이 나옵니다(2단계 0.98, 3단계 0.73, 4단계 약 0.44). 어떤 기준으로 계산했는지 본문에 없으므로, 수치 인용은 표 2·3 값을 쓰기를 권합니다.

### 다. 주장 3: Murzaku·Rambow 2025 (arXiv 2502.08777)

1) 판정: 맞음
2) 원문 위치와 값
   - 논문: John Murzaku, Owen Rambow. "Zero-Shot Belief: A Hard Problem for LLMs". arXiv Comments는 "Submitted to ACL 2025"(채택 여부는 arXiv에 없음).
   - 표 1(3쪽), 중첩 출처 F1(Nest): DeepSeek r1 Hybrid 25.3이 최고. 같은 모델 Unified는 24.1. 다른 모델 Hybrid는 GPT-4o 22.9, Claude 3.5 21.4, LLaMA 3.3 19.9, o1 19.2, DeepSeek-v3 18.2, o3-mini 17.0.
   - Hybrid = 미세조정한 DeBERTa로 사건(event)을 먼저 찾고 LLM이 출처와 믿음 표지를 붙이는 방식. Unified = LLM 혼자 한 번에 하는 방식. 7개 모델 모두 Hybrid가 Full·Author·Nest 세 지표에서 Unified보다 높습니다.
3) 원문 인용
   - "Our top performing model is r1, which achieves a nested F1 of 25.3%."
   - "We see improvements in every model ... On average, our Hybrid models outperform our Unified models by 5.7% for Full, 5.9% for Author, and 2.0% for Nest."
4) 보탤 점
   - 전용 탐지기는 사건 찾기만 맡고, 중첩 출처 찾기는 여전히 LLM이 합니다. 그래서 Nest 향상 폭은 작습니다(o1 +0.3, o3-mini +1.4, r1 +1.2). 논문도 "showcasing the models' lack of capabilities for nested belief predictions"라고 씁니다.

### 라. 주장 4: Shin 외 2021 (arXiv 2104.08768)

1) 판정: 맞음
2) 원문 위치와 값
   - 논문: Richard Shin 외. "Constrained Language Models Yield Few-Shot Semantic Parsers". arXiv Comments "EMNLP 2021".
   - 표 2(PDF 5쪽), GPT-3, 학습 예시 200개, Overnight의 Calendar 영역, 지표는 denotation accuracy:
     - Constrained Canonical 0.82*
     - Constrained Meaning 0.68*
     - Unconstrained Canonical 0.68*
     - Unconstrained Meaning 0.50*
     - (예시 20개) Constrained Canonical 0.67*
3) 원문 인용
   - 표 2 설명: "Variations of our method using GPT-3 and BART. "*" denotes accuracies computed on a smaller test set randomly sampled from the full set due to the computational cost of using GPT-3."
   - 본문: "Table 2 shows that both constrained decoding and the use of English-like canonical utterances rather than Lisp-like logical forms substantially increases the accuracy."
4) 보탤 점
   - 세 값 모두 "*" 표시가 붙은 작은 무작위 시험 표본의 값입니다. 전체 시험 세트 값(표 1)과 섞어 쓰지 않는 것이 좋습니다(표 1의 GPT-3 Constrained Canonical Calendar는 0.792).

### 마. 주장 5: Hao 외 2024 (arXiv 2404.11891)

1) 판정: 맞음
2) 원문 위치와 값
   - 논문: Yilun Hao, Yongchao Chen, Yang Zhang, Chuchu Fan. "Large Language Models Can Solve Real-World Planning Rigorously with Formal Verification Tools". 최신판 v3(2025-01-29) 기준.
   - 표 8(부록 D.1, PDF 19쪽), TravelPlanner 최종 통과율(Final Pass Rate):
     - GPT-4: 검증 세트 93.3 → 98.9, 시험 세트(1,000개) 90.2 → 97.0
     - Claude-3: 검증 93.3 → 98.3, 시험 93.9 / JSON 판 없음
     - Mistral-Large: 검증 66.7 → 84.4, 시험 67.8 / JSON 판 없음
3) 원문 인용
   - "Our framework achieves final pass rates of 98.9%, 98.3%, and 84.4% respectively on validation set, and 97.0% for GPT-4 on test set. From the result, the performance is further improved by 5.6%, 5.0%, and 17.7% for GPT-4, Claude-3, and Mistral on validation set, and is further improved by 6.8% for GPT-4 on test set."
4) 보탤 점
   - 본문 표 1에는 공정한 비교를 위해 JSON 단계를 넣지 않았다고 적혀 있습니다(5.1절). JSON 단계 결과는 부록 표 8에만 있습니다.
   - v1·v2에서는 표 번호가 다를 수 있습니다(v3만 확인).

### 바. 주장 6: Brunello 외, AAAI-26 (arXiv 2511.11816)

1) 판정: 맞음
2) 원문 위치와 값
   - 논문: Andrea Brunello 외. "Do LLMs Really Struggle at NL-FOL Translation? Revealing their Strengths via a Novel Benchmarking Strategy". arXiv Comments "Full version of the paper accepted for publication at ... AAAI 2026".
   - 표 2(PDF 7쪽), 논리 번역(5회 반복 평균 ± 표준편차):
     - O3-MINI: DStanford .94 ± .00, DFOLIO .80 ± .00
     - 참고: GPT-4O-MINI .84 / .73, QWEN3-8B .84 / .72, QWEN3-30B .85 / .74
   - "어휘"는 논문의 온톨로지(ontology)로, 서명(술어·함수·상수)과 각 기호의 뜻풀이를 묶은 것입니다. 시스템 프롬프트에 넣어 주었고, 채점은 Z3로 정답 식과 논리적으로 같은지 확인했습니다.
3) 원문 인용
   - "we built a system prompt that: defines the NL-FOL translation task, supplies the ontology"
   - "All the models perform well on the considered datasets. The weakest result is the .72 achieved by QWEN3-8B on DFOLIO"
4) 보탤 점
   - "Stanford 자료"는 Stanford의 논리 교재 연습 기록인 Grade Grinder Corpus에서 뽑은 159개(공개되지 않은 자료)입니다. FOLIO 쪽은 학습 분할의 전제 문장 1,565개입니다.
   - 예시 없이(zero-shot) 자동 CoT 프롬프트를 썼습니다.

### 사. 주장 7: Vossel 외 2025

1) 판정: 맞음
2) 서지
   - Felix Vossel, Till Mossakowski, Björn Gehrke. "Advancing Natural Language Formalization to First Order Logic with Fine-tuned LLMs". arXiv 2509.22338 (v1 2025-09-26, v2 2025-11-30). arXiv Comments에 IJCLR 2025(International Joint Conference on Learning & Reasoning) 채택이라고 적혀 있습니다. 아래 값은 v2 기준입니다.
3) 원문 위치와 값
   - 38.83: 표 5(PDF 10쪽, 실험 1 일반 미세조정), Flan-T5-XXL의 Equiv.(논리 동치) 정확도.
   - 70.27: 4.2절 본문(PDF 11쪽), 같은 Flan-T5-XXL에 정답 술어 목록을 입력으로 주고 미세조정한 실험 3의 동치 정확도. 이 값은 표에는 없고 본문에만 있습니다. 표 7은 실험 4(술어 목록에 방해 술어를 섞은 판)로, Flan-T5-XXL 동치 69.06입니다.
4) 원문 인용
   - "Models fine-tuned with ground-truth predicate names substantially outperform all other configurations. The best-performing model (Flan-T5-XXL) achieves 63.45% on the exact match and 70.27% on the equivalence match"
5) 보탤 점
   - 프롬프트만 바꾼 결과가 아니라 미세조정한 모델의 결과입니다. 자료는 MALLS와 Willow(시험 9,990개)입니다.
   - 표 5에는 술어 이름을 맞춰 준 뒤의 동치 값(Equiv. (Pred.)) 54.79도 있습니다. 초록의 "predicate availability boosts performance by 15-20%"는 이쪽(54.79 → 70.27)에 가까운 폭이고, 38.83 → 70.27은 약 31점 차이입니다. 어느 기준의 차이인지 밝혀 적는 것이 좋습니다.

### 아. 주장 8: Morosi 외 2026 (arXiv 2605.21299)

1) 판정: 일부 틀림
2) 원문 위치와 값
   - 논문: Paolo Morosi 외. "Tracing the ongoing emergence of human-like reasoning in Large Language Models". 2026-05-20 제출.
   - 5절(Discussion, PDF 14쪽): 사람은 일반 조건문(SC)을 언어 평균 88% 넘게 쌍조건으로 강화해 읽었습니다. 이 비율은 전건이 거짓인 결정적 시행에서 "후건도 거짓"이라고 답한 비율입니다. 비스킷 조건문은 57%.
   - 5절(PDF 15쪽): LLM의 "두 큰 행동 유형"
     - 진리표대로 읽는 무리 12개: Perplexity sonar-reasoning-pro, GPT-4o, GPT-5, GPT-oss 120b, DeepSeek-v3.1, Claude Sonnet 4.5, Claude Haiku 4.5, Claude Opus 4, Qwen3-vl-235b, Gemini 2.5 Pro, Virtuoso Large, GLM-4.6
     - 쌍조건으로 읽는 무리 8개: OLMo 2-0325-32b-instruct, Nvidia-nemotron-nano-9b-v2, Kimi K2-Instruct-0905, GPT-4o-mini, Llama3.3 70b Instruct, Grok 4 Fast, Mistral-7B Instruct v0.2, Llama4 Scout
     - 두 무리에서 벗어난 모델: Gemini 2.5 Flash, Gemma-3-4b-it, Phi-4 reasoning plus(들쭉날쭉), Falcon 7-B(무조건 '예' 쪽으로 기움). 25번째인 DistilBERT는 어느 무리에도 이름이 없습니다.
3) 원문 인용
   - "In our study, humans perfected SCs at a stable rate of more than 88% on average across languages, while biscuit readings for BCs were observed at 57% on average."
   - "Inspection of individual model performance revealed two broad behavioral profiles."
   - "Some models deviated from these two dominant patterns. Gemini 2.5 Flash, Gemma-3-4b-it, Phi-4 reasoning plus, for instance, showed a more variable behavior ... Falcon 7-B tended to provide positive responses across conditions and conditional types"
4) 바른 표현
   - "LLM 25개 중 20개가 두 무리(진리표대로 12개, 늘 쌍조건 8개)로 나뉘었고, 나머지는 어느 쪽에도 들지 않았다."
   - 언어는 카탈루냐어·영어·이탈리아어·스페인어 4개이고(한국어 없음), 사람은 제외 후 313명입니다.

### 자. 주장 9: Logic-LM (Pan 외, arXiv 2305.12295)

1) 판정: 맞음(단서 있음)
2) 원문 위치와 값
   - 논문: Liangming Pan, Alon Albalak, Xinyi Wang, William Yang Wang. "Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning". arXiv Comments "EMNLP 2023 (Findings, long paper)".
   - 표 3(PDF 7쪽), 고치기 전(−) → 후(+). Exe_Rate는 풀이기가 실행되는 비율, Exe_Acc는 실행된 것 중 정답 비율:
     - GPT-3.5: ProntoQA 99.4 → 100.0 / 84.9 → 85.0, ProofWriter 87.3 → 95.6 / 73.6 → 74.1, FOLIO 66.7 → 84.3 / 61.8 → 64.3, LogicalDeduction 100 → 100 / 62.0 → 62.0, AR-LSAT 11.3 → 21.8 / 57.7 → 60.3
     - GPT-4: ProntoQA 100 → 100 / 83.2 → 83.2, ProofWriter 99.0 → 99.0 / 79.6 → 79.6, FOLIO 79.9 → 85.8 / 80.4 → 79.9, LogicalDeduction 100 → 100 / 87.6 → 87.6, AR-LSAT 32.6 → 39.8 / 60.0 → 58.8
   - 그림 4(PDF 8쪽, FOLIO 전체 정확도, 고치기 0~3회): GPT-3.5 61.27 → 62.25 → 64.56 → 63.84, GPT-4 78.92 → 78.43 → 79.9 → 79.41. 같은 동안 실행 비율은 GPT-3.5 66.7% → 84.3%, GPT-4 79.9% → 85.8%.
3) 원문 인용(4.4절)
   - "self-refinement is effective in fixing the in-executable symbolic formulations, increasing the Exe_Rate by 5.01 on average."
   - "However, the accuracy tends to stagnate in subsequent rounds, even though the Exe_Rate continues to increase."
4) 단서
   - 표 3의 '정확도'는 실행된 것만의 정확도(Exe_Acc)입니다. 전체 정확도는 그림 4에 있고, 조금 오릅니다(GPT-3.5 약 +3점, GPT-4 약 +0.5점). 논문도 같은 절에서 "leading to an enhancement in the final performance"라고 씁니다. 그래서 "정확도는 거의 그대로"는 맞지만 "전혀 오르지 않는다"로 쓰면 틀립니다.

### 차. 주장 10: MultiLexNorm++ (2026)

1) 판정: 맞음
2) 서지
   - Weerayut Buaphet, Thanh-Nhi Nguyen, Risa Kondo, Tomoyuki Kajiwara, Yumin Kim, Jimin Lee, Hwanhee Lee 외. "MultiLexNorm++: A Unified Benchmark and a Generative Model for Lexical Normalization for Asian Languages". arXiv 2601.16623 (2026-01-23).
   - 한국어 자료: 디시인사이드 글(Choi 외 2023 자료), 16,618낱말, 고친 비율 7.52%, 주석자 3명 kappa 0.916.
3) 원문 위치와 값(지표 ERR: 고칠 일 중 해결한 비율, 음수면 바르게 고친 것보다 틀리게 고친 것이 많음)
   - 표 2(PDF 6쪽, 탐지기+사전+LLM 8-shot 파이프라인), 한국어 ERR: MFR(가장 흔한 치환) 6.35, ÚFAL(ByT5 미세조정) −2.38, LLaMA3 −14.82, Qwen2.5 −6.88, Gemma3 −8.73, GPT-4o −8.73.
   - 표 6(부록 B, PDF 16쪽, LLM 혼자), 한국어 ERR: LLaMA3 −19.31, Qwen2.5 −11.64, Gemma3 −13.49, GPT-4o −12.17.
   - 같은 표에서 일본어는 LLM 값이 양수(표 2에서 14.66~22.52)여서, 음수는 한국어에서만 나옵니다.
4) 원문 인용
   - "a negative ERR indicates more incorrect normalizations than correct normalizations."
   - "Performance on Japanese and Korean is low overall"
   - 부록: "For Korean, we additionally found that emotional nuance, hateful words, and missing cultural context lead to lower performance."
5) 보탤 점
   - 논문은 한국어 비격식 글 전체의 결과만 내며, 초성체(ㅋㅋ, ㅇㅇ 등)만 따로 본 결과는 없습니다. 오류 유형 분석(6.2절)에서도 한국어는 성능이 낮아 뺐다고 적혀 있습니다. 종합 문서(01_claude_synthesis.md 49줄)처럼 "초성체를 고치게 하면 나빠진다"로 좁혀 쓰면 원문보다 한 걸음 나간 해석입니다.

### 카. 주장 11: 장우성 외 2020

1) 판정: 일부 틀림
2) 서지
   - 장우성, 정세준, 김영철 (2020). 비정형 요구사항으로부터 원인-결과 그래프 자동 발생을 위한 문장 의미 모델(Sentence Semantic Model) 설계. 제32회 한글 및 한국어 정보처리 학술대회 논문집, pp.215-219. 홍익대 소프트웨어공학연구실. https://koreascience.or.kr/article/CFKO202030060841858.pdf (접속 때 인증서 폐기 확인 오류가 나서 그 확인만 끄고 내려받았습니다.)
3) 원문 위치와 값
   - 5절 "실험 결과"(PDF 5쪽, 논문집 219쪽):
     - 표 10: 모든 요구사항 78, 올바르게 분석된 요구사항 75, 올바르지 않게 분석된 요구사항 3. 본문 "약 96.1%의 정확도".
     - 표 11: 전체 문장 75, 원인과 결과를 포함한 문장 23, 포함하지 않는 문장 52. 본문 "약 31.9%가 원인과 결과를 포함".
   - 모델 구성: 조건절(condition), 결과절(result), 접속절(connection, AND·OR) 태그와 세종전자사전 의미역(arg0~arg4, argm_cnd, argm_neg, argm_tmp, argm_loc 등).
4) 원문 인용
   - "총 78개의 요구사항을 입력하였다."
   - "약 96.1%의 정확도로 요구사항이 Sentence Semantic Model로 자동 변환되었다."
   - "전체 기능적 요구사항 문장의 약 31.9%가 원인과 결과를 포함하였다."
5) 틀린 곳과 바른 값
   - 78개는 '한국어 조건문'이 아니라 실제 업무용 기능 요구사항 문장 전체입니다(예: "사용자는 메모에 테이블을 삽입할 수 있다."). 조건·결과를 가진 문장은 바르게 분석된 75개 중 23개뿐입니다.
   - 평가한 것은 조건절·결과절·연결 나누기만이 아니라 절 나누기와 의미역 분석까지 포함한 문장 의미 모델 전체 변환입니다.
   - 바른 표현: "기능 요구사항 78문장을 문장 의미 모델로 자동 변환해 75문장(약 96.1%)을 바르게 분석했고, 그중 조건·결과를 가진 문장은 23개였다."
   - 덧붙임: 정답 기준과 판정자는 논문에 적혀 있지 않습니다. 또 23/75는 30.7%인데 본문은 31.9%라고 써서, 논문 안에서도 숫자가 조금 맞지 않습니다.

### 타. 주장 12: AutoConcierge (arXiv 2303.08941)

1) 판정: 맞음(단서 있음)
2) 원문 위치와 값
   - 논문: Yankai Zeng 외. "Automated Interactive Domain-Specific Conversational Agents that Understand Human Dialogs". 2023.
   - 3.1절 "Translating Sentences to Predicates"(PDF 3쪽): 예시 11개를 준 GPT-3로 E2E 자료 첫 500개를 술어로 바꿨을 때 89.33%. 표는 없고 본문에만 있습니다.
3) 원문 인용
   - "We adapted the first 500 examples in the E2E dataset for our specialized GPT-3 model (i.e., GPT-3 augmented with in-context learning) and obtained an accuracy of 89.33%. The accuracy metric we use is designed to account for the proportion of predicates produced with their correct arguments."
4) 단서
   - E2E는 식당 정보와 그 설명 문장의 짝으로, 사람 사이 대화 자료가 아닙니다.
   - 계산식은 "인자까지 맞은 술어의 비율을 반영하도록 설계"라고만 적혀 있고 정확한 식은 없습니다.

### 파. 주장 13: Lean 4 한글 식별자

1) 판정: 맞음(소스와 공식 문서로 확인, Lean을 직접 실행하지는 않음)
2) 소스에서 본 규칙(GitHub leanprover/lean4 master, 이 파일의 마지막 커밋 ca9edcd, 2026-11-24)
   - src/Init/Meta/Defs.lean
     - isIdFirst c = c.isAlpha || c = '_' || isLetterLike c
     - isIdRest c = c.isAlphanum || '_' || '\'' || '!' || '?' || isLetterLike c || isSubScriptAlnum c
     - isLetterLike의 범위: 그리스 소문자(λ 제외)·대문자(Π, Σ 제외), 콥트 문자, 그리스 확장(0x1f00~0x1ffe), 글자꼴 기호 블록(0x2100~0x214f), 수학 영숫자(0x1d49c~0x1d59f), 라틴-1 보충 글자(×, ÷ 제외), 라틴 확장-A(0x0100~0x017f).
     - idBeginEscape = '«', idEndEscape = '»'
   - src/Init/Data/Char/Basic.lean: Char.isAlpha는 ASCII 영문자만 참("Returns `true` if the character is an ASCII letter.").
   - 한글 음절(U+AC00~U+D7A3, 예: 지 U+C9C0, 현 U+D604)은 위 어느 범위에도 없습니다.
   - src/Lean/Parser/Basic.lean의 identFnAux: 첫 글자가 '«'이면 '»'까지를 이름 한 조각으로 받고, isIdFirst이면 보통 식별자로 읽고, 둘 다 아니면 mkTokenAndFixPos로 넘어가 맞는 토큰이 없을 때 "token" 오류(토큰이 필요하다는 구문 오류)를 냅니다.
3) 공식 문서 인용(Lean Language Reference 5.2.3 "Keywords and Identifiers")
   - "Letters are English letters, upper- or lowercase, and the letter-like characters include a range of non-English alphabetic scripts, including the Greek script ..., the Coptic script, the members of the Unicode letter-like symbol block ..., the Latin-1 supplemental letters (with the exception of × and ÷), and the Latin Extended-A block."
   - "Identifiers components may also be surrounded by double guillemets ('«' and '»'). Such identifier components may contain any character at all aside from '»' ... The guillemets are not part of the resulting identifier component, so «x» and x denote the same identifier."
4) 보탤 점
   - 그래서 def 지현 ... 은 구문 오류가 나고, def «지현» ... 은 됩니다. 이름을 다시 출력할 때도 Lean이 «지현»처럼 감싸서 보여 줍니다(Defs.lean의 이름 탈출 처리).
   - 정확한 오류 문구는 실행해 보지 않았으므로, 보고서에 오류 문장을 그대로 적으려면 Lean에서 한 번 돌려 확인해야 합니다.

## 3. 확인에 쓴 원문

1) arXiv PDF: 2210.15462(v1), 2601.05582(v1), 2502.08777(v1), 2104.08768(v2), 2404.11891(v3), 2511.11816(v1), 2509.22338(v2), 2605.21299(v1), 2305.12295(v2), 2303.08941(v2), 2601.16623(v1)
2) arXiv 초록 쪽 Comments 칸(학회 확인)
3) KoreaScience PDF: CFKO202030060841858
4) Lean 4: raw.githubusercontent.com/leanprover/lean4/master/src/Init/Meta/Defs.lean, src/Init/Data/Char/Basic.lean, src/Lean/Parser/Basic.lean, lean-lang.org/doc/reference/latest/Source-Files-and-Modules/
