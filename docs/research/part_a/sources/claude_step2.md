# 2단계 조사: 대화를 정해진 형식의 단순 문장으로 바꾸기

> 12/2 원문 대조 정정: Lim 외 2026의 "명시적인 말 0.82 이상, 함축 0.37~0.44"는 원문의 분류와 다르고(0.82는 주관적 과제 값), 장우성 외 2020의 78개는 조건문이 아니라 기능 요구사항 문장 전체입니다(원인·결과 문장은 23개). 자세한 것은 `sources/claude_number_check.md`.

- 작성: Claude, 2026-12-02
- 범위: 요청서(00_research_prompt.md) 4장 나의 1~4번. 1단계와 3단계는 다루지 않았다. 4장 라의 자료는 2단계에 쓸 수 있는 부분만 봤다.
- 출처 표시
  - [열어 확인]: 본문이나 표를 직접 열어 확인함
  - [초록만]: 초록이나 소개 쪽만 열어 봄
  - [확인 못 함]: 열지 못함. 이 표시가 붙은 자료의 수치는 쓰지 않았다.

## 1. 결론

가. 추천 방법

LLM은 정해진 칸(JSON 스키마)만 채우고, 한국어 틀 문장과 3단계용 식은 코드가 그 칸에서 기계적으로 만든다. 원형은 Shin 외 2021의 "정준 문장(canonical utterance)" 방식이다.

나. 이유

1) LLM에게 정해진 꼴의 문장을 쓰게 하면 형식 언어를 바로 쓰게 할 때보다 정확했다. Shin 외 2021 표 2(GPT-3, Calendar 영역): 정준 문장+제약 0.82, 의미 표현+제약 0.68, 제약 없는 의미 표현 0.50. Hao 외 2024 표 8에서도 중간 JSON 요약 단계를 넣자 GPT-4 시험 통과율이 90.2에서 97.0으로 올랐다.
2) 한국어에는 ACE의 APE 같은 바로 쓸 통제 언어 파서가 없다(ACE는 영어 전용, GF 한국어 문법은 일부만 완성, 통제 한국어 Hong·Kim 2008은 번역용 작성 규칙). LLM이 칸을 채우고 코드가 문장을 만들면 한국어 파서가 필요 없고, 형식 위반은 API의 구조화 출력(JSON 스키마 강제)과 검사 코드로 막을 수 있다.
3) 칸 단위로 정답과 바로 비교되므로 정확도를 재기 쉽다(Lim 외 2026의 칸별 F1, AutoConcierge의 "인자까지 맞은 술어 비율" 89.33%). 2명이 2주 안에 할 수 있다: 유료 API(또는 로컬 모델과 GBNF 문법), 파이썬 검사 코드, 정답 대화 30~50개면 된다.

## 2. 자료 목록

가. 통제된 자연어(Controlled Natural Language)

1) Attempto Controlled English(ACE)와 파서 APE

- 하는 일: 영어의 부분집합만 허용하는 글쓰기 규칙. 파서 APE가 이 문장을 담화 표상 구조(DRS), 1차 논리, TPTP, OWL 등으로 바꾼다.
- 형식(구성 규칙 문서): 단순문, 부정("John does not enter a code.", "It is false that a screen blinks."), 조건("If ... then ..."), and/or, 양상(can, must, should, may), 수량("at least 2 cards", "exactly 3 cards", "There are more than 6 clerks."), 시간·장소 부사구, "There is ...".
- 입력과 출력 예: "If John enters a card then the automated-teller accepts it." → APE 실행 옵션 `-cfol`(1차 논리), `-ctptp`(TPTP), `-cdrs`(DRS)로 원하는 꼴을 출력.
- 검증: Kuhn 2009. 비전문가 15명이 ACE 문장 40개(그림 4장 × 10문장)를 그림 속 상황과 맞춰 참·거짓을 고름. 결정률 93%, 정답 85%(우연이면 50%), 한 판단에 평균 21초, 특이 문장 4개를 빼면 정답 92%(3절, 그림 2). 다른 언어와 비교한 실험은 아니다.
- 우리가 쓸 수 있나: APE 코드 공개, 라이선스 LGPL-3.0, SWI-Prolog로 빌드, HTTP 서버 모드 있음, GPU 불필요. 그러나 영어 전용이라 한국어 대화에 바로 쓰지 못한다. 쓰려면 "한국어 → LLM → ACE 영어 문장 → APE" 경로가 되는데, LLM이 ACE 문장을 얼마나 잘 쓰는지 잰 연구는 찾지 못했다(6장 다).
- 2단계에 가져올 점: 문장 꼴의 종류(사실, 조건, 부정, 양상, 수량)와 "대명사 대신 이름" 같은 규칙.
- 대화 종류와 언어: 글(명세 문서), 영어.
- 출처
  - ACE 구성 규칙: http://attempto.ifi.uzh.ch/site/docs/ace_constructionrules.html [열어 확인]
  - APE: https://github.com/Attempto/APE, LICENSE.txt [열어 확인]
  - Kuhn, T. (2009). How to Evaluate Controlled Natural Languages. CNL 2009 워크숍(CEUR Vol. 448). arXiv 0907.1251 [열어 확인]
  - Kuhn, T. (2014). A Survey and Classification of Controlled Natural Languages. Computational Linguistics 40(1), pp.121-170. arXiv 1507.01701 [초록만: 영어 기반 통제 언어 100개를 조사했다고 적음]

2) Logical English

- 하는 일: 논리 프로그램(Prolog)을 영어처럼 쓰는 통제 언어. "결론 if 조건들" 꼴.
- 설계 규칙(발표 자료 4쪽): 대명사 금지(he, she, it, they), 한 낱말은 한 뜻, 활용 없음, 시간은 있되 시제는 없음, 사전 없음. 조건은 and, or, "it is not the case that"으로 묶는다.
- 입력과 출력 예: 법 조항 "A if A1 and A2 or A3 ... unless B1 or B2 ..."가 괄호 없이는 모호하다는 것을 보이고, 들여쓰기로 묶음을 드러내 한 가지 뜻으로 고정(발표 자료 11~13쪽).
- 검증: 발표 자료라 수치가 없다. LLM으로 영국 교통 법규를 Logical English로 바꾼 Dal Pont 외 2025는 서버가 막아 열지 못했다.
- 우리가 쓸 수 있나: SWI-Prolog 위에서 동작, 영어 전용. 그대로는 못 쓰지만 설계 규칙은 그대로 가져올 만하다. 특히 "대명사 금지"와 "한 낱말은 한 뜻"(예: 오다, 가다, 참석하다, ㄱㄱ를 모두 "간다" 하나로).
- 대화 종류와 언어: 글(법 문서), 영어.
- 출처
  - Kowalski, R. (J. Dávila, M. Calejo 함께). Logical English for legal applications. CNL 2021 발표 자료. https://www.doc.ic.ac.uk/~rak/papers/Logical%20English%20at%20CNL2021.pdf [열어 확인]
  - Dal Pont, T., Sartor, G., Wyner, A., Sartor, G. (2025). You Take the High Road, and I'll Take the Low Road: Large Language Models, Logical English and the Highway Code. ICAIL 2025. DOI 10.1145/3769126.3769254 [확인 못 함: HTTP 403]

3) 요구사항 문장 틀 EARS

- 하는 일: 키워드 몇 개로 요구사항 문장의 꼴을 고정. 기본 "The <system> shall <response>", 상태 "While <precondition>, ...", 사건 "When <trigger>, ...", 선택 기능 "Where <feature is included>, ...", 원치 않는 동작 "If <trigger>, then the <system> shall <response>", 그리고 이들을 합친 복합 꼴.
- 검증: 원 논문을 열지 못해 수치를 쓰지 않는다. 틀 5종(EARS, Adv-EARS, Boilerplates, MASTeR, SPIDER) 비교 연구와 LLM으로 요구사항을 틀로 바꾼 KIT 연구도 열지 못했다(6장 나).
- 우리가 쓸 수 있나: 틀 설계 참고용. 조건 꼴을 키워드로 나누는 방식(While, When, If)은 우리 "조건 종류" 칸 설계에 참고가 된다.
- 대화 종류와 언어: 글(요구사항 명세), 영어.
- 출처: Mavin, A., Wilkinson, P., Harwood, A., Novak, M. (2009). Easy Approach to Requirements Syntax (EARS). RE'09, pp.317-322. DOI 10.1109/RE.2009.9 [원문 확인 못 함, 틀은 위키백과 https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax 로만 확인]

4) 통제 한국어(Controlled Korean), Hong·Kim 2008

- 하는 일: 한영 기계번역 품질을 높이려는 한국어 작성 규칙과 자동 검사기. 어휘 제한은 포기하고 작성 규칙만 정했다(2.2절).
- 규칙(표 1, 번역을 망치는 작성 오류 8가지): 주어와 서술어의 의미 불일치, 문장 첫머리 주제 표지(은/는) 명사구(격이 불분명), 애매한 표현('-으로', '하다', '대하다' 등), 구어체 표현, 이중 주어·목적어, 문장 부호, 사소한 문법 오류, 경동사 표현.
- 검증: 오류 유형마다 50문장을 검사기 제안대로 고친 뒤 번역 품질을 비교(표 2). 애매한 표현 +25%, 주어-서술어 불일치 +21%, 이중 주어·목적어 +20%, 주제 표지 +12.5%, 문장 부호 +12.5%, 구어체 +7.5%. 검사기를 붙인 전체 번역 성능은 +4.25%(3.1절). 검사기는 손으로 만든 어휘 규칙과 메타 규칙 약 6,000개로 동작.
- 우리가 쓸 수 있나: 검사기와 규칙의 공개 여부는 확인 못 함. 논리 변환이 아니라 번역용이다. 가져올 점은 규칙 목록: 주어를 이름으로 분명히, 구어체(ㅇㅇ, ㄱㄱ) 금지, 애매한 조사 피하기.
- 대화 종류와 언어: 글(학술 논문), 한국어.
- 출처: Hong, M., Kim, C.-H. (2008). Controlled Korean for Korean-English MT. PACLIC 22, pp.391-396. https://aclanthology.org/Y08-1040/ [열어 확인]

5) Grammatical Framework(GF) 한국어 자원 문법

- 하는 일: 여러 언어의 통제 언어를 추상 문법 하나로 만드는 도구. ACE도 GF로 여러 언어판이 만들어졌다(Kaljurand·Kuhn 2013, 언어 목록은 확인 못 함).
- 한국어 상태: RGL 상태표의 Kor 행은 Paradigms ++, Lexicon·Syntax·API·Symbolic +, Dict·WordNet·출판 -. `LexiconKor.gf`는 대부분 줄이 주석 처리되어 있고 `go_V = mkV "가다"`, `come_V = mkV "오다"` 같은 일부만 살아 있다.
- 검증: 한국어판을 평가한 자료는 찾지 못했다.
- 우리가 쓸 수 있나: 어휘가 적은 우리 영역이라 이론상 가능하지만, GF 언어를 새로 배우고 한국어 문법을 직접 보태야 해서 2주 안에는 무리.
- 대화 종류와 언어: 해당 없음(문법 도구), 한국어 포함.
- 출처
  - GF RGL 상태표: https://www.grammaticalframework.org/lib/doc/status.html [열어 확인]
  - 한국어 문법 파일: https://github.com/GrammaticalFramework/gf-rgl/tree/master/src/korean [열어 확인, 저장소 라이선스는 확인 못 함]
  - Kaljurand, K., Kuhn, T. (2013). A Multilingual Semantic Wiki Based on Attempto Controlled English and Grammatical Framework. ESWC 2013. arXiv 1303.4293 [초록만]

6) Gherkin 한국어 키워드

- 하는 일: 소프트웨어 시험 시나리오를 Given/When/Then 꼴로 쓰는 반쯤 정해진 언어. 공식 한국어 키워드: 조건·먼저(Given), 만일·만약(When), 그러면(Then), 그리고(And), 하지만·단(But).
- 의미: 이번 조사에서 "공식 한국어 키워드를 둔 정해진 문장 틀"로 확인한 것은 이것뿐이다. 다만 키워드만 고정할 뿐 문장의 논리 의미는 정하지 않는다.
- 검증: 없음(도구 문서).
- 우리가 쓸 수 있나: 한국어 키워드 고르기 참고 정도.
- 출처: cucumber/gherkin, gherkin-languages.json의 "ko" 항목. https://github.com/cucumber/gherkin [열어 확인]

7) eXa-LM: 프랑스어 통제 언어와 LLM

- 하는 일: LLM이 지문을 정해진 프랑스어 통제 언어의 사실·규칙 문장으로 다시 쓰고, 규칙 기반 분석기(eXaSem)가 그것을 Prolog로 바꿔 SWI-Prolog로 푼다. "LLM은 정해진 문장까지, 논리 변환은 규칙으로"라는 점에서 우리 구조와 가장 닮았다.
- 검증: 깃허브에는 FOLIO, ProofWriter, ProntoQA로 평가한다고만 적혀 있다. 논문은 열지 못해 수치를 쓰지 않는다. 동료 심사 전 사전 공개본이다.
- 우리가 쓸 수 있나: MIT 라이선스, 프랑스어 전용, Microsoft Access 데이터베이스가 필요하다고 적혀 있음. 지시문 파일("Original Prompt - French.txt")은 열지 않았다. 지시문 설계를 참고할 가치는 있다.
- 대화 종류와 언어: 글(논리 문제), 프랑스어.
- 출처
  - Frydman, F. eXa-LM. https://github.com/FFrydman/eXa-LM [열어 확인]
  - Frydman, F. (2025). eXa-LM: A Controlled Natural Language Bridge between Large Language Models and First-Order Logic Solvers. Preprints.org 202512.1848 [확인 못 함: 접속 차단]

나. 문장 나누기·다시 쓰기(split-and-rephrase)

1) LLM으로 문장 나누기·다시 쓰기, Ponce 외 2024

- 하는 일: 긴 문장 하나를 뜻을 지키며 짧은 문장 여러 개로 나눈다.
- LLM을 시킨 방법: 지시문 "Split the sentence below into separate sentences."에 예시 0개 또는 5개(부록에서 10개도 시험). Alpaca-7B, Dolly 2.0 7B, GPT-4 Turbo(예시 0개). 미세조정은 Pythia 410M~12B를 LoRA(r=8)로, A40 GPU 1장, 6.9B 모델을 6천 쌍으로 약 6시간(부록 A).
- 검증 자료와 지표: DeSSE(의견 에세이), BiSECT, Wiki-BM. SARI, BERTScore, BLEU, 그리고 나누기를 지켰는지 보는 비율(CPL).
- 수치
  - DeSSE, LoRA Pythia-6.9B: SARI 69.47, BERTScore 88.78, CPL 94.64(표 2, 표 4).
  - 훈련 자료 3천~6천 쌍을 넘으면 향상이 거의 멈춤(표 3).
  - 사람 평가(7절 표 6, 평가자 8명, 100문장): 말이 됨 86.12%, 문법 맞음 92.62%, 빠뜨린 사실 없음 84.13%, 새 사실 없음 99.50%, 올바르게 나눔 91.13%.
- 약점: 어떤 방식도 나누기를 100% 지키지 못함(최고 약 95%, 5.4절). GPT-4 Turbo는 지킴 비율은 가장 높았으나 내용을 바꿔 쓰고 덧붙이는 경향(6.1절).
- 우리가 쓸 수 있나: 저자 코드 공개 안내 없음. 영어 중심(독일어·프랑스어·스페인어는 예비 실험, 부록 G). 가져올 점은 사람 평가 항목(빠뜨림, 지어냄, 올바른 나눔)과 지킴 비율 지표.
- 대화 종류와 언어: 글, 영어.
- 출처: Ponce, D., Etchegoyhen, T., Calleja, J., Gete, H. (2024). Split and Rephrase with Large Language Models. ACL 2024, pp.11588-11607. arXiv 2312.11075 [열어 확인]

2) DisSim: 담화 관계를 지키는 문장 단순화

- 하는 일: 손으로 만든 규칙(영어 35개, 독일어 29개)으로 복잡한 문장을 핵심 문장과 문맥 문장으로 나누고, 둘 사이에 수사 관계 이름(CONDITION, CONTRAST, BACKGROUND, LIST, ELABORATION 등)을 붙인다. 출력은 JSON.
- 입력과 출력 예: 그림 2의 의학 문장이 핵심 문장 1개와 L:CONDITION, L:CONTRAST 등이 붙은 문맥 문장들의 2층 구조로 나뉨.
- 검증: RST Discourse Treebank 기준 계층 정밀도 약 90%, 관계 분류 정밀도 평균 약 70%, 열린 정보 추출에 붙였을 때 정밀도 최대 346%·재현율 최대 52% 향상(4·5절, 이 판에는 표가 없음).
- 우리가 쓸 수 있나: Java 코드 공개(https://github.com/Lambda-3/DiscourseSimplification, 라이선스는 확인 못 함). 영어·독일어 전용이라 한국어에는 못 쓴다. 가져올 점은 "조건은 따로 떼어 내고 관계 이름을 붙인다"는 출력 모양.
- 대화 종류와 언어: 글, 영어·독일어.
- 출처: Niklaus, C., Cetto, M., Freitas, A., Handschuh, S. (2019). DisSim: A Discourse-Aware Syntactic Text Simplification Framework for English and German. INLG 2019(W19-8662). arXiv 1909.12140 [열어 확인]

3) 추상적 명제 나누기, Hosseini 외 2024

- 하는 일: 글을 명제 문장들로 다시 쓴다. 명제의 조건 5가지(3.1절): 문법에 맞음, 사실 하나만 담음(원자성), 문맥 없이 이해됨(자족성), 원문에 근거 있음, 모두 모으면 빠짐없음.
- LLM을 시킨 방법: Gemini Pro·Ultra에 예시 몇 개를 주는 방식, 기존 정답 자료(ROSE)로 미세조정, 큰 모델이 만든 합성 자료로 작은 모델(Gemma 2B·7B)을 증류하는 방식을 비교.
- 지표(3.2절): 자연어 추론 모델(T5-11B)로 함의 여부를 잼.
  - 정답 없이: 원문이 각 명제를 함의하나(정밀도), 명제 묶음이 원문의 각 문장을 함의하나(재현율).
  - 정답과 비교: 정답 명제와 예측 명제가 서로 함의하는지(양방향 중 작은 값)로 짝지어 정밀도·재현율.
- 수치
  - ROSE, 정답 비교 F1: 예시 몇 개 Gemini Ultra 47.74, 미세조정 Gemini Ultra 56.49, 증류 Gemma 7B 55.41(표 1).
  - 예시 몇 개 방식은 덜 뽑는 경향: 재현율 53~83%, 학생 모델은 97% 이상(5.4절).
  - 지표와 사람 판단의 상관: 정답 비교 정밀도 0.718, 재현율 0.731(6절 표 5).
- 우리가 쓸 수 있나: Gemma-APS 2B·7B 모델 공개(Hugging Face, Gemma 이용 약관 동의 필요). 모델 설명에 영어 전용이라고 적혀 있다. 지표를 그대로 쓰려면 한국어 함의 판정 모델이 필요하다. 가져올 점은 명제 조건 5가지와 "양방향 함의로 짝짓는" 채점법.
- 대화 종류와 언어: 글(뉴스 요약, Reddit 답변, 상품평), 영어.
- 출처
  - Hosseini, M. J., Gao, Y., Baumgärtner, T., Fabrikant, A., Amplayo, R. K. (2024). Scalable and Domain-General Abstractive Proposition Segmentation. Findings of EMNLP 2024, pp.8856-8872. arXiv 2406.19803 [열어 확인]
  - https://huggingface.co/google/gemma-2b-aps-it [열어 확인]

4) 대화 관점 바꾸기(perspective shift), Bertsch 외 2022

- 하는 일: 채팅 대화의 1인칭 비격식 발화를 한 줄씩 "말한 사람 이름을 넣은 3인칭 격식 문장"으로 바꾼다. 필요한 일 4가지: 상호참조 풀기, 구문 바꾸기, 격식화, 감정을 사람에게 돌리기.
- 입력과 출력 예(표 1)
  - "Laura: I need a new printer :/" → "Laura is frustrated that she needs a new printer."
  - "Laura: could be" → "Laura says that's possible."
- 주석 규칙(2·3절): 말한 사람 이름을 반드시 넣고 1인칭 대명사를 모두 없앤다, 질문을 없앤다, 문법을 표준화한다, 이모티콘은 부사로 옮긴다. "we"가 누구인지 모르면 "<말한 사람> and others"로 쓴다.
- 자료: SAMSum(메신저 대화, 화자 2~20명) 중 833개 대화(훈련 314, 검증 368, 시험 151)(3절).
- 모델과 수치: BART-large 미세조정. 대화 앞뒤 문맥을 모두 넣은 방식이 가장 좋음: ROUGE-1 63.57, ROUGE-2 40.74, ROUGE-L 62.04(표 2, 표 3). 문맥 없는 모델은 대화에 없는 이름을 지어냄. 사람 비교(22개 대화, 평가자 2명, Cohen's kappa 0.62)에서 앞뒤 문맥 모델이 86% 선호됨(4절).
- 우리가 쓸 수 있나: 코드 공개(라이선스 표시 없음). 주석 자료는 SAMSum 라이선스 때문에 공개하지 못했다고 적음(각주 2). 영어. 여러 사람 대화를 다루고 주석 규칙이 우리 2단계와 가장 가깝다. 다만 출력이 자유 문장이라 정해진 형식은 아니다.
- 대화 종류와 언어: 여러 사람 대화(2~20명), 영어.
- 출처
  - Bertsch, A., Neubig, G., Gormley, M. R. (2022). He Said, She Said: Style Transfer for Shifting the Perspective of Dialogues. Findings of EMNLP 2022. arXiv 2210.15462 [열어 확인]
  - https://github.com/abertsch72/perspective-shifting [열어 확인]

5) 한국어 요구사항 문장의 조건절·결과절 나누기, 장우성 외 2020

- 하는 일: 한국어 요구사항 문장을 가장 작은 절로 나눠 조건절(condition), 결과절(result), 접속절(AND/OR)로 트리를 만들고(C3Tree), 각 절에 의미역 칸(행동주 arg0, 대상 arg1, 부정 argm_neg, 시간 argm_tmp, 장소 argm_loc 등)을 붙인 XMI 모델로 만든다. 한국어 조건 연결어미 분류, 접속문 분류, 엑소브레인 의미역 분석을 쓴다.
- 입력과 출력 예(표 6~8): "사용자가 Q를 입력하고, Enter 키를 누르면, 프로그램을 종료한다." → 조건: [사용자가 Q를 입력하다.] AND [사용자가 Enter키를 누르다.], 결과: [프로그램을 종료한다.]
- 검증: 기능 요구사항 78개 중 75개를 올바르게 변환(약 96.1%, 표 10). 원인과 결과를 포함한 문장은 75개 중 23개(표 11). 정답 기준과 판정한 사람은 적혀 있지 않다.
- 우리가 쓸 수 있나: 코드 공개는 확인 못 함. 규칙 기반이고 글(요구사항)용이라 단톡 말투에는 맞지 않는다. 가져올 점은 우리가 제안하는 형식과 거의 같은 "조건 목록 + 연결(AND/OR) + 결과 + 의미역 칸" 구조가 한국어에서 이미 쓰였다는 것.
- 대화 종류와 언어: 글, 한국어.
- 출처: 장우성, 정세준, 김영철 (2020). 비정형 요구사항으로부터 원인-결과 그래프 자동 발생을 위한 문장 의미 모델(Sentence Semantic Model) 설계. 제32회 한글 및 한국어 정보처리 학술대회 논문집, pp.215-219. https://koreascience.or.kr/article/CFKO202030060841858.pdf [열어 확인]

다. 열린 정보 추출(Open Information Extraction)

1) OLLIE: 조건 칸과 출처 칸이 있는 열린 정보 추출

- 하는 일: 문장에서 (주어; 관계; 목적어) 묶음을 뽑되, 조건("if", "when")은 enabler 칸에, 남의 말("Some people say")은 attrib 칸에 따로 둔다.
- 입력과 출력 예(README)
  - `(I; 'd be late for; work)[enabler=If I slept past noon]`
  - `(Barack Obama; was not born in; the United States)[attrib=Some people say]`
- 검증: 원 논문을 열지 않아 수치를 쓰지 않는다.
- 우리가 쓸 수 있나: 영어, Java, 오래된 도구. 가져올 점은 칸 설계: 조건 칸과 출처(전해 들은 말) 칸을 결과와 분리.
- 대화 종류와 언어: 글, 영어.
- 출처
  - https://github.com/knowitall/ollie [열어 확인]
  - Mausam, Schmitz, M., Bart, R., Soderland, S., Etzioni, O. (2012). Open Language Learning for Information Extraction. EMNLP-CoNLL 2012 [확인 못 함]

2) LLM으로 열린 정보 추출, Ling 외 2023

- LLM을 시킨 방법: GPT-3.5-Turbo. 고정 예시 3개, 또는 훈련 자료에서 구조가 비슷한 문장을 골라 예시로 넣기, 여러 번 뽑아 불확실성이 큰 묶음 거르기, 그리고 본 작업 전에 오류 고치기 퀴즈.
- 검증: CaRB, OIE2016, ReOIE. F1(표 1): 예시 0개 39.1/45.9/25.9, 고른 예시와 불확실성 거르기 52.1/65.1/67.9, 지도학습 IMOJIE 56.8/-/76.2. 지도학습보다 평균 약 6% 낮음. 오류로 원문에 없는 해석을 덧붙이는 사례를 보임(표 2).
- 우리가 쓸 수 있나: 프롬프트만으로 재현 가능. 가져올 점은 "입력과 비슷한 예시 고르기"와 "여러 번 돌려 일치하는 것만 남기기". 3항 묶음 자체는 조건과 부정을 잃기 쉬워 우리 형식으로는 부족하다.
- 대화 종류와 언어: 글, 영어.
- 출처: Ling, C., Zhao, X., Zhang, X., Liu, Y., Cheng, W., Wang, H., Chen, Z., Osaki, T., Matsuda, K., Chen, H., Zhao, L. (2023). Improving Open Information Extraction with Large Language Models: A Study on Demonstration Uncertainty. arXiv 2309.03433 [열어 확인, 학회 표기 없음]

3) 대화에서 관점 값이 붙은 3항 묶음 뽑기, Vossen 외 2024

- 하는 일: 사회적 대화 발화에서 (주어, 술어, 목적어)와 관점 값(극성 -1~1, 확실성 0~1, 감정 -1~1)을 뽑는다.
- 입력과 출력 예: "I am from Amsterdam." → `{"subject": "I", "predicate": "be_from", "object": "Amsterdam", "sentiment": 0, "polarity": 1, "certainty": 1}`
- 자료: PersonaChat, DailyDialog, Circa에서 뽑은 대화 조각 941개(두 사람이 번갈아 말함), 한 발화 시험 331개.
- 수치: 진술 발화의 완전 묶음 정밀도 최고 51.14(규칙 문법), 요소 정밀도 최고 69.32(CONV-mBERT)(표 4). Llama 3.2 예시 몇 개 방식은 진술 발화 술어 정밀도 21.59(표 4). 대화 수준에서는 완전 묶음 정밀도 3.29(표 7). 재현율은 계산하지 않았다.
- 우리가 쓸 수 있나: 자료와 모델 공개(github.com/leolani/cltl-knowledgeextraction, 라이선스는 확인 못 함). 영어, 두 사람 대화. 가져올 점은 부정(극성)과 확실성을 칸으로 두는 설계, 그리고 자유 3항 묶음은 대화 수준에서 정확히 맞히기가 매우 어렵다는 점(술어 어휘를 미리 고정해야 하는 이유).
- 대화 종류와 언어: 두 사람 대화, 영어.
- 출처: Vossen, P., Báez Santamaría, S., Bajčetić, L., Belluci, T. (2024). Extracting triples from dialogues for conversational social agents. arXiv 2412.18364 [열어 확인]

4) 사실 묶음과 조건 묶음 분리, Jiang 외 2019

- 하는 일: 과학 문장에서 사실 묶음과 그 사실이 성립하는 조건 묶음을 따로 뽑는다.
- 입력과 출력 예(후속 논문): 사실 `(alkaline_pH, increases, {TRPV5/V6_channels: activity})`, 조건 `(TRPV5/V6_channels, in, Jurkat_T_cells)`.
- 검증: 원 논문(KDD 2019)을 열지 못했고, 후속 논문에는 수치가 없다.
- 출처
  - Jiang, T. 외 (2019). The Role of "Condition": A Novel Scientific Knowledge Graph Representation and Construction Model. KDD 2019 [확인 못 함]
  - Constructing Information-Lossless Biological Knowledge Graphs from Conditional Statements. arXiv 1907.00720 [열어 확인]

라. 정해진 꼴로 바꾸는 의미 파싱

1) 정준 문장으로 바꾸기, Shin 외 2021 (추천 방법의 근거)

- 하는 일: 개발자가 "영어처럼 보이는 정해진 문장(정준 문장)과 의미 표현"을 짝지은 문법을 쓰고, LLM은 사용자 말을 정준 문장으로만 바꿔 쓴다. 문법에 맞는 다음 낱말만 허용하는 제약 디코딩을 쓴다. 정준 문장에서 의미 표현으로는 기계적으로 바꾼다.
- 입력과 출력 예(그림 1): 정준 문장 "What time am I brewing coffee with Megan and Megan and Megan?"
- LLM을 시킨 방법: GPT-3 예시 몇 개(관련도로 고른 최대 20개), BART·GPT-2 미세조정(약 200~300개).
- 검증: Overnight(실행 결과 정답률), Break(정규화 완전 일치), SMCalFlow.
- 수치
  - Overnight Calendar, GPT-3(표 2): 정준 문장+제약 0.82, 의미 표현+제약 0.68, 제약 없는 의미 표현 0.50.
  - Break, 200개(표 3): 0.31, 0.24, 0.17. 전체 약 4만 4천 개로 훈련한 기존 방법은 0.42.
  - 자료가 많아지면 정준 문장의 이점이 줄어듦(그림 5).
- 우리가 쓸 수 있나: 코드와 문법 공개(MIT, 2026-09-15에 보관 처리되어 읽기 전용). GPT-3(davinci) API 전제라 그대로 실행은 어렵다. 생각만 가져오면 된다: 우리 "정해진 형식"이 정준 문장이고, 지금 API의 JSON 스키마 강제 출력이 제약 디코딩 역할을 한다.
- 대화 종류와 언어: 한 사람의 요청 문장(SMCalFlow도 이 논문에선 대화 기록을 쓰지 않음), 영어.
- 출처
  - Shin, R. 외 (2021). Constrained Language Models Yield Few-Shot Semantic Parsers. EMNLP 2021, pp.7699-7715. arXiv 2104.08768 [열어 확인]
  - https://github.com/microsoft/semantic_parsing_with_constrained_lm [열어 확인]

2) 통제 언어를 의미 파싱의 목표로 쓰기, Lehmann 외 2023

- 하는 일: 지식 그래프 질의에서 SPARQL 대신 통제 언어 2가지를 LLM의 출력 목표로 삼음. 초록에 "필요한 훈련 자료가 크게 줄었다"고 적음.
- 검증: 본문을 열지 못해 수치를 쓰지 않는다.
- 출처: Lehmann, J., Ferré, S., Vahdati, S. (2023). Language Models as Controlled Natural Language Semantic Parsers for Knowledge Graph Question Answering. ECAI 2023. DOI 10.3233/FAIA230411 [초록만]

3) 중간 언어 고르기 문제, Beiser·Penz 2025

- 하는 일: LLM이 논리 문제를 형식 중간 언어로 옮길 때, 어떤 중간 언어를 쓰느냐에 따라 결과가 크게 달라짐을 보임.
- 수치(초록): ProntoQA, ProofWriter에서 답 집합 프로그래밍과 Python Knowledge Engine을 비교했을 때 전체 정답률 최대 53.20%p, 실행 정답률 최대 49.26%p 차이.
- 우리에게 주는 뜻: 2단계의 "정해진 형식"을 고르는 일 자체가 정확도를 크게 바꿀 수 있다. 형식 후보 둘 이상을 같은 정답 자료로 비교할 가치가 있다(4장 다).
- 출처: Beiser, A., Penz, D. (2025). Making LLMs Reason? The Intermediate Language Problem in Neurosymbolic Approaches. arXiv 2502.17216 [초록만]

4) 한국어 AMR 말뭉치

- 하는 일: 문장 의미를 그래프로 적는 AMR을 한국어에 적용. 1,253문장(엑소브레인 말뭉치에서).
- 검증과 공개: 초록에 일치도 수치 없음, 말뭉치 공개 여부 확인 못 함.
- 우리가 쓸 수 있나: 우리 형식보다 훨씬 무겁고 한국어 파서가 없어 참고만.
- 출처: Choe, H., Han, J., Park, H., Oh, T. H., Kim, H. (2020). Building Korean Abstract Meaning Representation Corpus. DMR 2020, pp.21-29. https://aclanthology.org/2020.dmr-1.3 [초록만]

마. 여러 사람 대화에서 정해진 칸 뽑기

1) 회의의 할 일(action item) 칸, Purver 외 2007

- 칸(표 1): 할 일 설명(D), 기한(T), 맡은 사람(O, 자기가 맡거나 남에게 맡김), 동의(A, 명시적 동의나 약속).
- 자료와 일치도: ICSI 회의 18개. 칸마다 주석자 사이 kappa 0.64~0.78. "할 일 관련 발화"를 한 덩어리로 판정했던 이전 연구는 kappa 0.36(2절, 3.1절).
- 수치: 할 일 설명 문구 뽑기 F1 기준선 .43, 상한 .61(표 9, 음성 인식 오류 포함).
- 우리에게 주는 뜻: 역할 분담과 일정 틀의 칸 근거. 그리고 "칸을 잘게 나누면 사람 사이 일치도가 오른다"는 근거(정답 자료 만들 때).
- 대화 종류와 언어: 여러 사람 회의(음성), 영어.
- 출처: Purver, M., Dowding, J., Niekrasz, J., Ehlen, P., Noorbaloochi, S., Peters, S. (2007). Detecting and Summarizing Action Items in Multi-Party Dialogue. SIGDIAL 2007, pp.18-25. https://aclanthology.org/2007.sigdial-1.4 [열어 확인]

2) 회의의 결정 칸, Fernández 외 2008

- 칸(표 1): 쟁점(I), 해결(R: 처음 제안 RP, 다시 확인 RR), 동의(A).
- 자료와 일치도: AMI 회의 17개(15,680 발화). 주석자 사이 kappa 0.63~0.73(4절). 결정 구간 찾기 F1 0.58.
- 우리에게 주는 뜻: "조건이 붙은 합의" 틀의 칸 근거(무엇을, 누가 제안했고, 누가 동의했나).
- 대화 종류와 언어: 여러 사람 회의, 영어.
- 출처: Fernández, R., Frampton, M., Ehlen, P., Purver, M., Peters, S. (2008). Modelling and Detecting Decisions in Multi-party Dialogue. SIGdial 2008, pp.156-163. https://aclanthology.org/W08-0125/ [열어 확인]

3) 단톡방 집단 결정 해석, Lim 외 2026 (요청서 4장 라 5)

- 2단계에 쓸 부분: 대화를 표로 한 번에 바꾸지 않고 4단계 사슬 프롬프트로 나눴다(개체 찾기 → 상호참조 → 사람별 선호 극성 → 선호 이유). 단계마다 정답과 칸 단위 F1을 재서 단계별로 가장 좋은 프롬프트 기법(예시 0개, 생각 사슬, 스스로 고치기, 과제 나누기 등)을 골랐다(3.2·3.3절). 출력 칸과 채점 단위는 표 1에 정리되어 있다.
- 자료: 일본 LINE 단톡 47개, 친구 3~5명이 실제로 식당을 고른 대화(3.1절). 정답은 여행 행동 연구 전문가가 주석. 채팅은 일본어(부록 지시문 "The following is a conversation in Japanese").
- 수치(GPT-5, 5번 실행의 평균, 표 2·3): 참가자 목록 1.00, 최종 선택 0.92~0.96, 언급 표 0.99, 선호 표 0.82~0.83, 남의 제안에 대한 반응 0.38~0.44, 선호 이유 0.37~0.40. 부록 A에 GPT-4o 비교.
- 우리에게 주는 뜻: 명시적으로 말한 것은 잘 뽑고 함축은 약하다. 그러므로 2단계는 명시적 진술만 형식화하고 애매한 것은 "불확실"로 남기는 설계가 맞다. 칸 단위 F1 채점과 여러 번 실행 평균을 그대로 가져올 수 있다.
- 출처: Lim, S.-Y., Sato, K., Takami, K., Parady, G., Kim, E.-J. (2026). Can large language models interpret unstructured chat data on dynamic group decision-making processes? Evidence on joint destination choice. arXiv 2601.05582 [열어 확인]

4) GroupTravelBench (요청서 4장 라 6)

- 2단계에 쓸 부분: 사람마다 선호 표를 두고 선호마다 강도 4단계(must, prefer, avoid, reject, 강한 것 ±2, 약한 것 ±1)를 붙인다. 말투로 강도를 가른다("I must take a flight"와 "If possible, I would prefer to fly"). 칸 예: `attractions.must_visit`(부록 A.1 표 4).
- 수치: 선호 수집 재현율(Preference Completeness) DeepSeek-V4-Pro 64.0, GPT-5.1 31.0(5.2절 표 1).
- 우리에게 주는 뜻: "확정, 불확실" 같은 강도 칸을 둘 근거. 대화 언어는 논문에 명시되어 있지 않다(중국 국내 여행 기반).
- 출처: Cheng, X., Hu, Y., Zheng, L., Zhang, X., Pan, Z., Li, X., Liu, Y. (2026). GroupTravelBench: Benchmarking LLM Agents on Multi-Person Travel Planning. arXiv 2605.25200 [열어 확인]

바. 요청서 4장 라의 나머지 자료에서 2단계에 쓸 부분

1) AutoConcierge(arXiv 2303.08941, Zeng 외 2023) [열어 확인]
- GPT-3에게 예시 11개("문장 ### 술어 목록" 꼴)를 주어 문장을 미리 정한 술어로 바꾼다. 예: "There is a restaurant in the city center, Alimentum, which is not family-friendly. ### restaurant-name(alimentum), establishment(restaurant), family-friendly(no)".
- E2E 자료 앞 500개로 잰 정확도 89.33%. 지표는 "인자까지 맞게 만든 술어의 비율"(3.1절 앞 본문, 표 아님).
- LLM 출력과 추론기 사이에 거르는 단계를 둔다. 한 사람 대화, 영어.

2) AutoManager(arXiv 2505.06438, Zeng·Gupta 2025) [열어 확인]
- GPT-4에게 술어 어휘, 술어 설명, 예시 몇 개를 준다. 예: `edit('Grilled Cheese Burrito', price, 3.80)`.
- 이 단계 정확도 수치는 없다. "두 에이전트 협업으로 한정한다"고 적음.

3) Hao 외 2024(arXiv 2404.11891) [열어 확인, 본문 앞 100,000자까지]
- 선택 단계로 "자연어 요청 → 정해진 꼴 JSON 요약"을 넣으면 통과율이 오른다(표 8): GPT-4 검증 93.3 → 98.9, 시험 90.2 → 97.0, Mistral-Large 검증 66.7 → 84.4.
- 중간 정해진 꼴이 도움이 된다는 직접 증거. 한 사람 요청, 영어.

4) LeanReasoner(arXiv 2403.13312, Jiang·Fonseca·Cohen, NAACL 2024) [열어 확인]
- Lean 코드 옆에 원문에서 딴 설명 주석을 달게 하자 형식화 정확도(손 검사)가 올랐다(5.1절 표 1): FOLIO 40개 GPT-4 60% → 75%, ProofWriter 100개 94% → 99%.
- 2단계 단순 문장을 3·5단계 식 옆에 주석으로 남길 근거가 된다.

5) Do LLMs Game Formalization?(arXiv 2604.19459, Kim·Poiroux·Bosselut, ICLR 2026 VerifAI-2 워크숍) [열어 확인]
- 형식화와 증명을 두 단계로 나눴을 때 DeepSeek-R1은 형식화 단계에서 전제를 잘못 옮겼고, 이 오류는 내부적으로 일관돼 단계 비교로도 잡히지 않았다(4.3절). GPT-5가 증명 단계에서 공리를 지어낸 것은 단계 비교로 잡혔다(표 6, 107건). LLM 판정(Claude Opus 4.5)은 사람이 50건을 검사했을 때 놓친 사례가 있었다.
- 2단계에 주는 뜻(우리 해석, 논문의 권고는 아님): 형식 문장이 원문과 맞는지는 뒤 단계(Lean)가 잡아 주지 못하므로, 2단계 레코드에 원문 발화 번호를 남겨 사람이 대조할 수 있게 해야 한다.

사. LLM 출력을 정해진 꼴로 묶는 공식 도구

1) OpenAI Structured Outputs [열어 확인, 문서 앞부분]
- Responses API의 `text.format`에 `type: "json_schema"`, `strict: true`. 거절이 아닌 완료 출력이 스키마를 따르도록 제약한다. `enum`, `required` 지원. gpt-4o-mini, gpt-4o-2024-08-06 이후 모델.
- 문서에 "스키마로 표현할 수 없는 업무 규칙은 앱에서 처리해야 한다"고 적혀 있다. 이름이 참가자 목록에 있는지 같은 검사는 우리 코드가 해야 한다.
- https://developers.openai.com/api/docs/guides/structured-outputs

2) Claude structured outputs [열어 확인]
- `output_config.format`에 `type: "json_schema"`. 제약 디코딩으로 스키마를 지킨다.
- 제약: 재귀 스키마 미지원, `oneOf`·`not` 미지원, 숫자 범위(`minimum`, `maximum`) 미지원, 객체는 `additionalProperties: false`만.
- https://platform.claude.com/docs/en/build-with-claude/structured-outputs

3) llama.cpp GBNF 문법 [열어 확인]
- 로컬 모델 출력을 문법으로 제한한다. JSON 스키마를 문법으로 바꾸는 기능이 있고, 유니코드 문자를 지원한다(문서에는 일본어 히라가나 범위 예가 있음). 한글 틀 문장 자체를 문법으로 강제할 수도 있다.
- https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md

4) 우리에게 주는 뜻: 재귀 스키마가 안 되는 도구가 있으므로 조건을 중첩하지 않는 평평한 꼴로 설계한다(5장).

## 3. 예시 대화를 추천 방법으로 2단계 처리한 결과

가. 전제

1) 아래 결과는 나항의 지시문과 5장 라의 스키마를 이 조사를 한 Claude가 직접 따라 만든 것이다. API로 여러 번 돌린 결과가 아니고 정확도도 재지 않았다.
2) 1단계(누가 누구를 가리키는지)는 다른 조사자의 몫이라, 여기서는 "발화 번호와 말한 사람을 붙인 원문"을 그대로 넣었다. 1단계 결과가 따로 있으면 그것을 넣는다.

나. 지시문 초안

```
너는 단톡방 대화를 정해진 칸으로 옮기는 일만 한다. 결론을 내리지 마라.
규칙
1. 발화가 단정하는 내용만 옮긴다. 질문, 맞장구, 인사는 옮기지 않는다.
   단, 질문 속에 전제된 일정(언제, 어디서)은 사실 틀로 옮기고 certainty를 "전제"로 둔다.
2. 대명사와 생략은 사람 이름으로 채운다(나, 나도, 너, 걔, 교수님 → 참가자 목록의 이름).
3. 같은 뜻의 동사는 술어 어휘의 낱말 하나로 바꾼다(오다, 가다, 참석하다, ㄱㄱ → 간다).
4. 부정은 negated=true로만 표시한다(안, 못 → 같은 부정).
5. 전해 들은 말은 said_by(말한 사람)와 owner(원래 주인)를 따로 적는다.
6. 조건은 조건 목록과 연결(모두/하나라도) 하나로만 적는다. 조건 안에 조건을 넣지 않는다.
7. "~면"은 cond_kind="면", "~어야만, ~때만"은 "만", 둘 다 말했으면 "면과만".
8. 원문에 없는 내용을 더하지 않는다. 애매하면 certainty="불확실".
술어 어휘: 간다, 맡는다, 한다, 된다, 제안한다, 동의한다
참가자: 민수, 지현, 수빈, 준호, 조교, 교수
```

예시는 3~5개를 붙이는 것을 권한다(AutoConcierge는 11개, Shin 외는 최대 20개를 썼다).

다. LLM 출력(JSON)

```json
{"records": [
 {"id": "r1", "turn": 1, "said_by": "민수", "owner": "민수", "frame": "사실", "certainty": "전제",
  "result": {"subject": "MT", "predicate": "한다", "object": "", "time": "이번 주 금요일", "place": "", "negated": false},
  "cond_join": "없음", "cond_kind": "없음", "conditions": []},
 {"id": "r2", "turn": 2, "said_by": "지현", "owner": "지현", "frame": "조건", "certainty": "확정",
  "result": {"subject": "지현", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": false},
  "cond_join": "모두", "cond_kind": "면",
  "conditions": [
   {"kind": "명제", "atom": {"subject": "수빈", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": false},
    "quantity_name": "", "compare": "없음", "number": 0, "unit": ""}]},
 {"id": "r3", "turn": 3, "said_by": "수빈", "owner": "수빈", "frame": "조건", "certainty": "확정",
  "result": {"subject": "수빈", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": false},
  "cond_join": "모두", "cond_kind": "면",
  "conditions": [
   {"kind": "명제", "atom": {"subject": "교수", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": true},
    "quantity_name": "", "compare": "없음", "number": 0, "unit": ""}]},
 {"id": "r4", "turn": 4, "said_by": "준호", "owner": "준호", "frame": "조건", "certainty": "확정",
  "result": {"subject": "준호", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": false},
  "cond_join": "모두", "cond_kind": "면",
  "conditions": [
   {"kind": "명제", "atom": {"subject": "지현", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": false},
    "quantity_name": "", "compare": "없음", "number": 0, "unit": ""},
   {"kind": "명제", "atom": {"subject": "수빈", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": false},
    "quantity_name": "", "compare": "없음", "number": 0, "unit": ""}]},
 {"id": "r5", "turn": 5, "said_by": "조교", "owner": "교수", "frame": "사실", "certainty": "확정",
  "result": {"subject": "교수", "predicate": "간다", "object": "MT", "time": "", "place": "", "negated": true},
  "cond_join": "없음", "cond_kind": "없음", "conditions": []}
]}
```

라. 코드가 칸에서 만든 틀 문장

1) MT는 이번 주 금요일에 한다. (민수, 1번 발화, 전제)
2) 지현은 수빈이 가면 MT에 간다. (지현, 2번 발화)
3) 수빈은 교수가 가지 않으면 MT에 간다. (수빈, 3번 발화)
4) 준호는 지현이 가고 수빈이 가면 MT에 간다. (준호, 4번 발화)
5) 교수는 MT에 가지 않는다. (조교가 전함, 원래 주인 교수, 5번 발화)

문장 만드는 규칙은 짧다. 주어 조사(은/는, 이/가)는 마지막 글자의 받침으로 고르고, 술어는 어휘마다 활용형 몇 개(가면, 가고, 가거나, 가지 않으면, 간다, 가지 않는다)를 표로 둔다. 연결 "모두"는 "-고", "하나라도"는 "-거나"로 잇는다.

마. 요청서 2장 나와 비교

1) 2)~5)는 요청서 2장 나의 1)~4)와 같은 내용이다. 다른 점은 "둘 다"를 틀 낱말로 바꾼 것("가고 ... 가면"), 대상 "MT에"를 넣은 것, 출처 꼬리표가 붙은 것이다.
2) 1)은 요청서에 없다. 질문 속 전제를 남길지는 팀이 정해야 한다(6장 가).
3) 수빈의 "ㅇㅇ"는 민수 질문에 대한 긍정으로 볼 수도 있으나 바로 뒤에 조건이 붙어 조건문 하나로만 옮겼다. 이 판단은 1단계와 겹친다.

바. 3단계로 넘길 때의 모양(참고)

1) 원자 명제 하나가 명제 변수 하나가 된다. (수빈, 간다, MT) → `수빈_간다`
2) 조건 틀은 "조건들을 연결로 묶은 것 → 결과", 사실 틀은 "원자 또는 그 부정"이 된다. 위 r2~r5는 요청서 2장 다의 식 4개와 같게 나온다. r1은 일정 정보라 이번 계산의 변수로는 쓰이지 않는다.
3) Lean 4 공식 참조 문서는 식별자 글자로 영문, 그리스 문자 등을 들고 한글은 언급하지 않는다. 대신 겹꺾쇠 `«...»`로 감싸면 거의 모든 글자를 쓸 수 있다고 적혀 있다. 그래서 `«수빈_간다»`처럼 감싸거나 영문 이름을 같이 두는 것이 안전하다(https://lean-lang.org/doc/reference/4.22.0-rc4/Source-Files-and-Modules/, [열어 확인]). 아래는 모양만 보인 것이며 Lean으로 돌려 보지는 않았다.

```lean
axiom «수빈_간다» : Prop
axiom «지현_간다» : Prop
-- r2: 지현은 수빈이 가면 MT에 간다. (지현, 2번 발화)
axiom r2 : «수빈_간다» → «지현_간다»
```

## 4. 2단계 정확도를 잴 방법 제안

가. 정답 자료 만들기

1) 대화 모으기: 30~50개. 요청서 예시처럼 짧은 단톡(4~10줄)을 직접 쓰고, 1단계 조사자가 찾은 공개 한국어 대화 자료에서 일부를 섞는다. 틀 종류(사실, 조건, 부정, 전해 들은 말, 역할, 일정, 제안·동의, 수량 조건)가 고르게 들어가게 한다.
2) 주석 지침 쓰기: 5장의 형식과 3장 나의 지시문 규칙을 그대로 주석 지침으로 쓴다(Bertsch 외가 부록 D에 주석 지침을 공개한 방식).
3) 두 사람이 따로 주석하기: 처음 10개를 두 사람이 따로 만들고 일치도를 잰 뒤, 어긋난 곳을 토론해 지침을 고친다. 칸을 잘게 나눌수록 일치도가 오른다는 근거가 있다: Purver 외 2007(한 덩어리 판정 0.36, 칸별 0.64~0.78), Fernández 외 2008(0.63~0.73), Bertsch 외 2022(0.62).
4) 걸리는 시간(추정): 대화 하나에 레코드 5개 안팎이면 두 사람이 하루 이틀에 50개를 만들 수 있다.

나. 지표

1) 형식 지킴 비율: 출력이 스키마와 검사 코드(이름이 참가자 목록에 있나, 술어가 어휘에 있나, 발화 번호가 맞나)를 통과한 비율. Ponce 외의 지킴 비율(CPL)과 같은 생각. 구조화 출력을 쓰면 JSON 꼴은 거의 지켜지므로 어휘와 이름 검사가 핵심이다.
2) 레코드 단위 정밀도·재현율·F1: 레코드를 (틀, 주체, 술어, 대상, 부정, 조건 집합, 연결, 조건 종류)로 정규화해 완전히 같으면 맞음으로 친다. 조건 목록은 순서를 무시하고 집합으로 비교한다. Lim 외 2026의 집합 F1, AutoConcierge의 "인자까지 맞은 술어 비율"과 같은 방식이다.
3) 칸별 정확도: 주체, 술어, 부정, 조건, 출처를 따로 채점해 어느 칸에서 틀리는지 본다(예: 부정을 놓치는지, 전해 들은 말의 원래 주인을 틀리는지).
4) 빠뜨림과 지어냄: 정답에 있는데 출력에 없는 레코드, 정답에 없는데 생긴 레코드를 센다. Ponce 외 표 6의 "빠뜨린 사실 없음 84.13%, 새 사실 없음 99.50%"처럼 대화 단위 비율로 보고한다.
5) 논리적으로 같은가: 레코드를 3단계 규칙으로 식으로 바꾼 뒤, 정답 식 묶음과 동치인지 진리표나 SAT 풀이기로 확인한다. 변수가 15개 안팎이면 2^15 = 32,768가지라 전수 확인도 된다. 표현이 달라도 뜻이 같으면 맞음으로 친다. Shin 외 2021의 실행 결과 정답률과 같은 생각이다. 이 지표에는 3단계 규칙의 오류도 섞이므로 2)와 함께 본다.
6) 여러 번 실행 안정성: 같은 대화를 3~5번 돌려 평균과 표준편차를 낸다(Lim 외 표 2·3은 5번 실행). 온도는 가장 낮게 둔다.
7) 우선순위를 낮출 지표: BLEU, ROUGE, SARI 같은 겹침 지표는 우리 형식이 칸 단위 완전 비교가 되므로 필요 없다. Hosseini 외의 함의 기반 지표는 한국어 함의 판정 모델이 필요하고 자유 문장용이다. LLM 판정은 Do LLMs Game Formalization?에서 놓침이 확인되었으므로 사람 검사와 함께만 쓴다.

다. 2주 안에 해 볼 만한 비교 실험

1) 예시 0개, 고정 예시 3~5개, 입력과 비슷한 예시 고르기(Ling 외 2023, Shin 외 2021의 방식).
2) JSON 칸 채우기와, 한국어 틀 문장을 LLM이 바로 쓰고 정규식으로 읽는 방식(중간 언어 고르기 문제, Beiser·Penz 2025).
3) 한 번에 처리와, 1단계 결과를 먼저 받고 2단계를 따로 처리(Lim 외 2026의 사슬 프롬프트).

## 5. "정해진 형식" 후보 제안

가. 설계 원칙과 근거

1) 대명사 없이 이름만 쓴다: Logical English(대명사 금지), Bertsch 외(1인칭 대명사 모두 제거), 통제 한국어(주어를 분명히).
2) 한 낱말은 한 뜻: Logical English. 오다, 가다, 참석하다, ㄱㄱ는 모두 "간다".
3) 문장 하나는 원자 명제 하나이거나 "조건 → 결과" 하나: Hosseini 외의 원자성·자족성, DisSim과 장우성 외의 조건·결과 분리, ACE와 Logical English의 if-then 꼴.
4) 조건은 평평하게, 즉 조건 목록과 연결 하나: 구조화 출력 도구의 재귀 스키마 제약(Claude 문서), 그리고 3단계와 Lean이 다루기 쉬운 꼴. 복잡한 조건은 중간 원자 명제를 새로 만들어 레코드 둘로 나눈다.
5) 의미역 칸(주체, 술어, 대상, 때, 곳, 부정): 장우성 외 2020의 arg0, arg1, argm_tmp, argm_loc, argm_neg.
6) 출처 칸(말한 사람, 원래 주인, 발화 번호): OLLIE의 attrib 칸, 요청서 1단계의 "전해 들은 말", 그리고 원문 대조(Do LLMs Game Formalization?).
7) 확실성 칸(확정, 불확실, 전제): GroupTravelBench의 강도 단계, Vossen 외의 certainty 값.
8) 조건 종류 칸(면, 만, 면과만): "가면 간다"를 →로 볼지 ↔로 볼지는 3단계가 정하되, 2단계는 화자가 쓴 표지를 그대로 남긴다. EARS가 While, When, If를 키워드로 나눈 방식과 같은 생각이다.

나. 원자 명제의 꼴

[주체]는 ([대상]에/을) ([때]에) ([곳]에서) [술어] / [술어]지 않는다.

- 주체: 참가자 이름, 역할 이름(교수, 조교), 또는 행사 이름(MT)
- 술어: 고정 어휘 6개. 간다(참석), 맡는다(역할), 한다(행사가 열림), 된다(시간이 됨), 제안한다, 동의한다
- 대상, 때, 곳: 없으면 빈 칸
- 부정: 참 또는 거짓

다. 문장 꼴은 둘, 쓰임새는 술어로 나눈다

문장 꼴은 "사실"과 "조건" 둘뿐이고, 역할·일정·합의는 술어 어휘로 구분한다. 이렇게 하면 틀이 적어 LLM과 사람 모두 덜 헷갈리고, 3단계 변환 규칙도 두 가지면 된다.

| 쓰임새 | 한국어 틀 | 예 | 식 모양(참고) |
|---|---|---|---|
| 사실 | [주체]는 [술어]. | 교수는 MT에 가지 않는다. | ¬교수_간다 |
| 조건 | [주체]는 [조건1]-고 [조건2]-면 [술어]. | 준호는 지현이 가고 수빈이 가면 MT에 간다. | (지현 ∧ 수빈) → 준호 |
| 역할 | [주체]는 [일]을 맡는다. | 지현은 장보기를 맡는다. | 지현_장보기_맡는다 |
| 일정 | [행사]는 [때]에 [곳]에서 한다. / [주체]는 [때]에 된다. | MT는 금요일에 한다. 준호는 토요일에 된다. | MT_금요일_한다 |
| 제안 | [주체]는 [안]을 제안한다. | 민수는 '펜션 A'를 제안한다. | 민수_펜션A_제안한다 |
| 조건 붙은 합의 | [주체]는 [조건]-면 [안]에 동의한다. | 수빈은 회비가 2만 원 이하면 '펜션 A'에 동의한다. | (회비 ≤ 20000) → 수빈_펜션A_동의한다 |
| 수량 조건 | [주체]는 [n]명 이상이 가면 간다. | 지현은 세 명 이상 가면 간다. | 개수 조건(3단계 표시) |

1) 조건 칸의 항목은 세 종류다. "명제"(원자 명제 하나), "인원"(어떤 술어를 참으로 만든 사람 수를 n과 비교), "값"(회비 같은 이름 있는 양을 n과 비교).
2) "인원"과 "값"은 명제논리만으로는 담기 어렵다. 2단계는 칸만 채우고, 1차 논리나 개수 제약으로 처리할지는 3단계 조사 결과에 맡긴다.

라. JSON 스키마 초안

Claude와 OpenAI 구조화 출력에 모두 넣을 수 있게 재귀, `oneOf`, 숫자 범위 제약을 쓰지 않았다. 빈 값은 빈 문자열 또는 "없음"으로 통일했다.

```json
{
  "type": "object",
  "properties": {
    "records": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "turn": {"type": "integer"},
          "said_by": {"type": "string"},
          "owner": {"type": "string"},
          "frame": {"type": "string", "enum": ["사실", "조건"]},
          "certainty": {"type": "string", "enum": ["확정", "불확실", "전제"]},
          "result": {"$ref": "#/$defs/atom"},
          "cond_join": {"type": "string", "enum": ["없음", "모두", "하나라도"]},
          "cond_kind": {"type": "string", "enum": ["없음", "면", "만", "면과만"]},
          "conditions": {"type": "array", "items": {"$ref": "#/$defs/cond"}}
        },
        "required": ["id", "turn", "said_by", "owner", "frame", "certainty",
                     "result", "cond_join", "cond_kind", "conditions"],
        "additionalProperties": false
      }
    }
  },
  "required": ["records"],
  "additionalProperties": false,
  "$defs": {
    "atom": {
      "type": "object",
      "properties": {
        "subject": {"type": "string"},
        "predicate": {"type": "string",
                      "enum": ["간다", "맡는다", "한다", "된다", "제안한다", "동의한다"]},
        "object": {"type": "string"},
        "time": {"type": "string"},
        "place": {"type": "string"},
        "negated": {"type": "boolean"}
      },
      "required": ["subject", "predicate", "object", "time", "place", "negated"],
      "additionalProperties": false
    },
    "cond": {
      "type": "object",
      "properties": {
        "kind": {"type": "string", "enum": ["명제", "인원", "값"]},
        "atom": {"$ref": "#/$defs/atom"},
        "quantity_name": {"type": "string"},
        "compare": {"type": "string", "enum": ["없음", "이상", "이하", "초과", "미만", "같음"]},
        "number": {"type": "number"},
        "unit": {"type": "string"}
      },
      "required": ["kind", "atom", "quantity_name", "compare", "number", "unit"],
      "additionalProperties": false
    }
  }
}
```

스키마로 못 막는 검사(이름이 참가자 목록에 있나, "명제" 항목이면 compare가 "없음"인가, 발화 번호가 대화 범위 안인가)는 파이썬 검사 코드로 한다.

마. 이 형식으로 담지 못하는 것

1) 마음을 바꾼 말("아까는 간다 했는데 못 감"): 나중 레코드가 앞 레코드를 대신한다는 표시가 필요하다. `replaces` 칸(대신하는 레코드 id)을 추가 후보로 둔다.
2) 선호의 세기 비교("A보다 B가 좋아")와 확률("아마 70%"): 이번 범위에서 빼고 "불확실"로만 표시한다.
3) 조건 안의 조건: 중간 원자 명제를 만들어 레코드 둘로 쪼갠다.

## 6. 남은 질문과 찾지 못한 곳

가. 팀이 정할 것

1) 질문 속 전제(예: "이번 주 금요일 MT")를 레코드로 남길지.
2) 술어 어휘를 고정할지, 대화마다 LLM이 어휘를 먼저 뽑게 할지.
3) 조건 종류의 기본값(→로 볼지 ↔로 볼지): 3단계 조사의 conditional perfection 결과를 보고 정한다.
4) 수량·숫자 조건을 이번 범위에 넣을지(넣으면 3단계에서 1차 논리나 개수 제약이 필요).
5) 마음 바꿈 처리(`replaces` 칸)를 넣을지.

나. 열지 못한 자료(확인 못 함)

1) eXa-LM 논문(preprints.org 202512.1848): 접속 차단. 검색 결과 요약에 FOLIO 정답률이 보였으나 원문을 못 봐 쓰지 않았다.
2) Dal Pont 외 2025, ICAIL(cris.unibo.it의 PDF): HTTP 403.
3) LLM으로 요구사항을 EARS·MASTeR 틀로 바꾼 KIT 연구(publikationen.bibliothek.kit.edu/1000194588): 연결 끊김과 시간 초과.
4) 요구사항 틀 5종 비교 연구(Requirements Engineering 저널, DOI 10.1007/s00766-024-00427-0): 로그인 페이지로 넘어감.
5) EARS 원 논문(IEEE RE'09): 열지 않음, 틀은 위키백과로만 확인.
6) OLLIE 원 논문, Jiang 외 KDD 2019 원 논문, Lehmann 외 ECAI 2023 본문, Kaljurand·Kuhn 2013 본문, 한국어 AMR 본문.
7) 한국어 정보 추출 자료 OASYS(arXiv 2207.07597, 카카오엔터프라이즈)와 SRDF(LREC 2018): 검색 결과로만 봤고 열지 않음.

다. 찾았으나 찾지 못한 것(검색 장소와 검색어)

모두 웹 검색(영어권 검색 엔진)으로 찾았고, 결과에 나온 arXiv, ACL Anthology, koreascience 쪽을 열어 봤다.

1) LLM이 ACE 문장을 얼마나 잘 쓰는지 잰 연구: "large language model translate natural language into Attempto Controlled English evaluation", "LLM generate controlled natural language intermediate representation logical reasoning PENG ACE GPT-4 accuracy parse". eXa-LM(프랑스어)과 Lehmann 외(지식 그래프 질의)만 나왔다.
2) 논리용 한국어 통제 언어: "통제 언어 한국어 controlled language 기계번역 연구", "controlled Korean OR Korean controlled language natural language", GF RGL 문서. 번역용 Hong·Kim 2008과 GF 한국어 문법(일부 완성)만 나왔다. "한국어 요구사항 문장 템플릿 보일러플레이트 정형 명세 변환 논문"으로 장우성 외 2020을 찾았다.
3) 한국어 대화를 3인칭 문장으로 바꾸거나 다시 쓰는 연구: "한국어 대화 발화 재작성 생략 복원 대화 요약 3인칭 변환 연구". 생략 복원 연구(1단계 몫)만 나왔다.
4) 여러 사람 대화의 불완전 발화 재작성 자료와 LLM 평가: "incomplete utterance rewriting multi-party dialogue dataset ellipsis coreference", "ChatGPT GPT-4 incomplete utterance rewriting evaluation few-shot CANARD Restoration-200K LLM". 두 사람 대화나 과제 대화 자료(CANARD, Restoration-200K, RiSAWOZ)만 나왔다.
5) LLM으로 회의 할 일을 뽑는 공개 벤치마크: "LLM action item extraction meeting transcripts owner deadline evaluation F1 benchmark 2024 2025". 제품 블로그와 개인 글만 나왔다.
6) 한국어 명제 나누기·원자 사실 분해: "Korean atomic fact decomposition LLM benchmark factuality Korean FActScore". 다국어 FActScore(Multi-FAct)와 한국어 질의응답(KoSimpleQA)만 나왔고 열지 않았다.
7) 대화에서 열린 정보 추출: "open information extraction from conversations dialogue triples LLM benchmark". Vossen 외 2024(두 사람 대화) 외에 여러 사람 대화 자료는 나오지 않았다.

라. 다음에 확인할 것

1) 3장 나의 지시문을 실제 API로 정답 대화 10개에 돌려 4장 지표로 첫 수치를 얻는다.
2) JSON 칸 채우기와 한국어 틀 문장 바로 쓰기를 같은 정답 자료로 비교한다(4장 다 2).
3) 위 나항의 열지 못한 자료 중 eXa-LM 지시문 파일과 KIT 연구는 다른 경로(브라우저, 도서관)로 다시 열어 본다.
