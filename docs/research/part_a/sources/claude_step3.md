# 3단계 조사: 단순 문장을 수학 명제식으로 바꾸기

> 12/2 원문 대조 정정: Morosi 외 2026의 LLM 25개는 두 무리로 다 나뉘지 않습니다(→ 12개, ↔ 8개, 어느 쪽도 아님 5개). Logic-LM의 고치기 단계는 전체 정답률을 조금 올립니다(GPT-3.5 약 +3점). LINC의 문법 오류는 GPT-4 13%이고 "13~38%"는 StarCoder+ 38%, GPT-3.5 24%를 묶은 범위입니다. NL2LOGIC 표 4의 0.99는 문법 통과율이 아니라 Logic-LM에 넣었을 때의 실행 가능 비율이고, 의미 정확도 범위는 FOLIO 0.26~0.40입니다. 자세한 것은 `sources/claude_number_check.md`, `sources/aside_gpt_number_check.md`.

- 조사일: 2026-12-02
- 조사자: Claude (Opus 5.5), WebSearch·WebFetch로 원문을 직접 열어 확인
- 범위: 요청서 4장 다(3단계) 1~5번, 4장 라의 이미 찾은 자료 중 3단계에 쓸 부분만
- 표시 규칙
  - [확인]: 원문 본문(표·절)까지 열어 확인
  - [초록만]: 초록 쪽만 열어 확인, 본문 수치는 못 봄
  - [확인 못 함]: 열어 보지 못함. 다른 글에 인용된 것만 봄
  - [우리 제안]: 문헌에 직접 근거가 없는 설계 의견
  - [실행 확인]: 실제로 돌려 봄 / [실행 안 해 봄]: 돌려 보지 않음
- 공통 사항: 3단계 선행 연구는 모두 "글 지문(한 덩어리 문장들)"을 논리식으로 바꾸는 연구입니다. 여러 사람 대화를 논리식으로 바꾼 연구는 찾지 못했습니다(8장 가 참고). 언어는 모두 영어입니다.

## 1. 결론

### 가. 추천 방법

고정 어휘를 준 LLM 번역 + 기계 검사와 다시 시키기 + 여러 번 뽑아 동치 다수결

1) 2단계 문장과 함께 "쓸 수 있는 원자 이름 목록"(예: subin_go = 수빈이 간다)을 LLM에 줍니다.
2) LLM은 Lean 코드를 직접 쓰지 않고, 정해진 JSON 꼴의 논리식 나무만 냅니다.
3) 코드가 JSON 꼴을 검사하고 Lean 4 식으로 찍어 컴파일합니다. 어느 쪽이든 실패하면 오류문을 붙여 LLM에 다시 시킵니다(최대 2번).
4) 같은 문장을 3~5번 뽑아 진리표가 같은 답끼리 묶고, 가장 큰 묶음을 고릅니다.
5) 조건문은 기본을 →로 두고, ↔로 읽힐 수 있는 문장에는 "완성 추정" 꼬리표를 따로 답니다.

### 나. 이유

1) 술어·원자 이름을 미리 주면 LLM 번역 정확도가 크게 오릅니다. Brunello 외(AAAI-26)는 어휘를 준 상태에서 o3-mini가 FOLIO 문장 번역 0.80, Stanford 자료 0.94를 냈고(표 2), Vossel 외(2025)는 정답 술어 목록을 주자 동치 정확도가 38.83에서 70.27로 올랐습니다(표 5, 4.2절). 우리 2단계 문장은 틀이 정해져 있어 이 조건에 딱 맞습니다.
2) 풀이기 오류를 받아 고치기와 다수결은 문법 오류를 줄이지만, "실행됨"이 "맞음"을 뜻하지는 않습니다(Logic-LM 4.4절, Do LLMs Game Formalization? 결론). 그래서 진리표 동치 검사와 사람이 만든 정답 자료를 함께 둡니다.
3) 조건문을 ↔로 읽을지는 LLM마다 제멋대로입니다. 25개 LLM 중 한 무리는 늘 진리표대로(→), 다른 무리는 늘 ↔로 읽었습니다(Morosi 외 2026, 5절). LLM에게 조용히 맡기지 말고 꼬리표로 드러내야 합니다.

## 2. 자료 목록

### 가. 요청서에 적힌 출발점 자료

#### 1) FOLIO

- 하는 일: 사람이 쓴 영어 추론 문제(전제 여러 개 + 결론)에 1차 논리식을 붙인 자료. 문장과 논리식 짝을 번역 자료로도 씁니다.
- 입력과 출력 예(표 2): "Tom is not an Eastern wild turkey." → `¬EasternWildTurkey(tom)`
- 기호(부록 E.2): ¬, ∧, ∨, →, ∀, ∃, =. 술어는 필요하면 여러 자리(n-place)로 씁니다(부록 E.3).
- 검증 [확인]
  - 규모: 예제 1,430개, 전제 묶음 487개(초록)
  - 번역 실험(4.2절, 5.2절, 표 5): 지표는 문법 통과율(SynV)과 추론기 실행 정확도(ExcAcc) 두 가지뿐
  - GPT-4: 예시 없이 SynV 86.1, ExcAcc 51.7 / 예시 주고 SynV 93.9, ExcAcc 63.8
  - GPT-3.5-Turbo: 예시 없이 68.4, 50.4 / 예시 주고 93.3, 56.0
  - 저자도 "더 믿을 만한 번역 지표는 다음 연구로 남긴다"고 적음(4.2절)
  - 추론기는 Prover9가 아니라 Stanford CS221 수업 추론기를 썼음(부록 G)
- 주의: 정답 논리식 자체에 오류가 꽤 있습니다. LINC 저자는 검증용 204개 중 22개에 오류가 있다고 적었고(LINC 3절, 부록 C), Brunello 외(EMNLP 2026) 초록은 틀린 논리식 비율을 약 42.5%(검증용)와 42%(시험용 일부)로 보고했습니다.
- 우리가 쓸 수 있나: 자료는 GitHub Yale-LILY/FOLIO, CC-BY-SA-4.0. 영어라 우리 시험 자료로는 맞지 않고, 논리식 표기 규칙과 지표를 참고하는 정도. GPU·유료 API 필요 없음.
- 대화 형태와 언어: 대화 아님(글 지문), 영어
- 출처: Han, Schoelkopf, Zhao 외, "FOLIO: Natural Language Reasoning with First-Order Logic", EMNLP 2024, 22017~22031쪽, arXiv 2209.00840

#### 2) Logic-LM

- 하는 일: LLM이 문제를 기호식으로 바꾸고, 기호 풀이기가 답을 내고, 풀이기 오류문을 LLM에 돌려주어 식을 고치게 합니다(자기 고치기).
- 자료별 식과 풀이기(표 1): ProofWriter·PrOntoQA는 논리 프로그램(Pyke), FOLIO는 1차 논리(Prover9), LogicalDeduction은 제약 문제(python-constraint), AR-LSAT는 SAT(Z3)
- 입력과 출력 예(부록 C.3): `∀x (Drinks(x) → Dependent(x)) ::: All people who regularly drink coffee are dependent on caffeine.` 처럼 "논리식 ::: 원문 설명" 꼴
- 검증 [확인]
  - FOLIO 정확도(표 2, GPT-4): 바로 답 69.11, 단계 풀이(CoT) 70.58, Logic-LM 78.92
  - 자기 고치기 효과(표 3, FOLIO): GPT-4 실행 가능 비율 79.9% → 85.8%, 실행된 것의 정확도 80.4 → 79.9. GPT-3.5는 66.7% → 84.3%, 61.8 → 64.3
  - 4.4절: 고치기를 반복하면 실행 가능 비율은 오르지만 FOLIO 정확도는 제자리. "문법상 맞는 식이 곧 맞는 번역은 아니다"
- 자주 나는 오류(4.5절): 술어를 잘못 나눔(`WildTurkey(eastern)`), 방향 혼동("below"를 거꾸로 읽어 `Dan > Eve`), 1차 논리에 숫자 비교를 섞은 잘못된 식(`Rating(subway, y) ∧ y > 9`)
- 우리가 쓸 수 있나: 코드 GitHub teacherpeterpan/Logic-LLM, MIT. OpenAI API를 씀(유료). "오류문 돌려주기" 고리는 2주 안에 직접 짜기 쉬움.
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Pan, Albalak, Wang, Wang, "Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning", Findings of EMNLP 2023, arXiv 2305.12295

#### 3) LINC

- 하는 일: LLM을 "의미 파서"로 써서 전제와 결론을 1차 논리식으로 바꾸고 Prover9가 증명합니다. 같은 문제를 10번 뽑아 문법 오류는 버리고 다수결(K=10)로 답을 정합니다(2·3절).
- 출력 꼴: Prover9용 식. 예 `all x. all y. (Person(x) & Reads(x, y) & Book(y) -> Gains(x, Knowledge))` (5.1절)
- 검증 [확인]
  - FOLIO에서 GPT-4 + LINC 72.5%, GPT-4 단계 풀이 75.3%(5절 첫머리, 그림 3). 차이는 유의하지 않음(McNemar p = 0.58, 4절)
  - ProofWriter에서는 LINC가 크게 앞섬(초록: StarCoder+ 15.5B + LINC가 GPT-4 CoT보다 10%p 높음)
- 자주 나는 오류(5.1절)
  - L1: 전제에 안 적힌 상식(예: Harry는 사람이다)을 식에 넣지 않음
  - L2: 표현을 고르는 방식 때문에 적힌 정보가 사라짐(예: "Nazi German politician"을 한 술어로 묶어 "German"을 못 끌어냄)
  - L3: 문법 오류. 생성물 중 StarCoder+ 38%, GPT-3.5 24%, GPT-4 13%. 가장 흔한 것은 같은 기호를 다른 개수의 인자로 씀
  - 부록 A: 문법(CFG)에 맞는 말만 뽑게 제한하면 문법 오류를 모두 없앨 수 있다고 제안(측정은 안 함)
- 우리가 쓸 수 있나: 코드 GitHub benlipkin/linc, 라이선스 표시 없음(GitHub API 기준). 다수결 아이디어만 가져다 쓰면 됨. API 호출이 문장당 10배라 비용을 봐야 함.
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Olausson, Gu, Lipkin, Zhang, Solar-Lezama, Tenenbaum, Levy, "LINC: A Neurosymbolic Approach for Logical Reasoning by Combining Language Models with First-Order Logic Provers", EMNLP 2023, 5153~5176쪽, arXiv 2310.15164

#### 4) SatLM

- 하는 일: LLM이 풀이 순서가 아니라 "조건 목록(선언형 명세)"을 쓰게 하고, Z3가 답을 찾습니다.
- 출력 꼴(부록 F, 그림 5): z3py와 거의 같은 파이썬 문법. 원문 자연어는 주석으로 붙입니다.
  ```
  People = [Alice, Bob]                 # declare enum set
  visit = Function(People, Cities)      # declare function
  visit(Alice) != visit(Bob)            # logic
  ForAll(x: People, Implies(visit(x) == Austin, eats(x) == Banana))
  ```
  간단한 정규식 변환기로 진짜 z3py 코드로 바꿔 실행(부록 F)
- 3.1절: 자연어를 주석으로 넣으면 번역 충실도가 좋아졌다고 보고. 특수 언어 대신 파이썬을 쓴 이유는 모델이 많이 본 꼴이라서
- 풀이기 되먹임(3.2절): 식 오류(ERROR), 조건끼리 모순(UNSAT), 답이 여러 개(AMBIG)를 구분해 그런 경우 답을 내지 않음
- 검증 [확인]
  - 표 1(code-davinci-002, 탐욕 생성): ProofWriter(깊이 5) SatLM 99.7, CoT 80.1 / LSAT 35.0, CoT 23.5
  - 표 5(CLUTRR): UNSAT 15.5%, AMBIG 5.0%, 답을 낸 것만 보면 정확도 89.9(ProgLM 73.7)
- 우리가 쓸 수 있나: 코드 GitHub xiye17/SAT-LM, MIT. 우리에게 쓸모 있는 점은 UNSAT(단톡방 말끼리 모순)와 AMBIG(결론이 안 정해짐)를 따로 알려 주는 방식. 주요 실험 모델은 code-davinci-002이고 표 6에 gpt-3.5-turbo 결과가 따로 있음.
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Ye, Chen, Dillig, Durrett, "SatLM: Satisfiability-Aided Language Models Using Declarative Prompting", NeurIPS 2023, arXiv 2305.09656

#### 5) LogicLLaMA (MALLS 자료)

- 하는 일: GPT-4로 만든 문장과 1차 논리 짝(MALLS, ACL판 기준 2만 8천 개)으로 LLaMA2 7B·13B를 LoRA 미세조정. 바로 번역하기와 GPT-3.5 결과 고치기 두 방식
- 지표(4.3절, 그림 3): 논리 동치 점수(LE). 두 식의 원자를 맞춰 진리표를 만들고 일치하는 줄의 비율을 셈(예: 8줄 중 7줄 일치면 0.875). BLEU도 쓰지만 "시끄러운 지표"라고 적음
- 검증 [확인](표 3): LogicLLaMA-13B 고치기+RLHF가 FOLIO LE 0.858(BLEU 0.384), MALLS LE 0.924
- GPT-4가 자주 낸 오류(3.1절): 묶이지 않은 변수, "A가 B, C, D를 가지면 E이다" 같은 문장에서 ∧·→·↔를 뒤섞음, "A or B"를 배타적 또는(⊕)로 씀. 걸러 내기로 정답 비율이 84.5% → 92.8%(3.2절)
- 우리가 쓸 수 있나: 코드·데이터·가중치 Apache 2.0(LLaMA 라이선스도 따라야 함, 논문 "Artifact statements"). 7B·13B 모델을 직접 돌려야 해서 GPU가 필요(사용자 PC의 RTX 4080 SUPER에서 돌아가는지는 시험 안 해 봄). 영어 전용이라 한국어 문장에는 맞지 않음. 우리에게는 LE 지표 방식과 오류 목록이 쓸모 있음.
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Yang, Xiong, Payani, Shareghi, Fekri, "Harnessing the Power of Large Language Models for Natural Language to First-Order Logic Translation", ACL 2024, 6942~6959쪽, arXiv 2305.15541

### 나. 2024~2026년 새 연구

#### 1) CLOVER (나눠서 번역하고 검증하기)

- 하는 일: 문장을 "원자 문장 + 딸린 부분"의 의존 구조로 쪼갠 뒤 차례로 1차 논리로 바꿉니다. 후보 식이 여러 개 나오면 Z3로 두 가지 검증을 합니다(3.3절).
  - 논리 일관성: 문법이 맞는 후보끼리 동치인지 SAT로 따져 묶고, 가장 큰 묶음의 식을 고름
  - 반례로 걸러 내기: 두 식이 다르게 나오는 해석(반례)을 찾아 LLM에게 원문에 맞는지 물어 틀린 쪽을 버림
- 검증 [확인](GPT-4o 위주, 4.1절)
  - 표 1, FOLIO: Logic-LM 75.4, SymbCoT 76.9, CLOVER 78.8 / AR-LSAT: 42.4, 34.2, 62.8
  - 표 2, FOLIO: 실행 가능 비율 65.5 → 74.9, 실행 정확도 78.2 → 83.6(Logic-LM 대비)
  - 4.4절, 그림 3: AR-LSAT 일부에서 Logic-LM 오류의 53.7%가 논리·문법 오류. CLOVER는 그런 오류가 거의 없고 오류의 78.6%가 전처리 등
- 우리가 쓸 수 있나: 코드 GitHub Hyun-Ryu/clover, 라이선스 표시 없음. 전체를 가져다 쓰기는 무겁고, "여러 후보를 동치로 묶어 큰 묶음 고르기"만 우리 다수결에 씀. 명제논리면 진리표로 바로 비교 가능.
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Ryu, Kim, Lee, Yang, "Divide and Translate: Compositional First-Order Logic Translation and Verification for Complex Logical Reasoning", ICLR 2025, arXiv 2410.08047

#### 2) Thatikonda 외 (작은 모델 미세조정과 검증기)

- 2024년 논문 [확인]
  - 하는 일: GPT-4o로 ProofWriter 일부에 1차 논리를 붙인 ProofFOL(10,424쌍)을 만들고, LLaMA-2 13B·Mistral 7B를 미세조정. 오류 유형으로 망가뜨린 자료를 만들어 고치는 검증기를 학습
  - 오류 분류(2절, 표 7): 문법(괄호, 양화사 빠짐, 모르는 연산자 등), 의미(술어 오류, 양화사 틀림, 인자 개수 틀림 등)
  - 표 1: ProofWriter에서 Mistral 7B 미세조정 97.83, LLaMA-2 70B 예시 학습 78.33 / FOLIO에서는 27.59 대 34.97로 오히려 낮음(한 자료에 맞춘 미세조정이 다른 자료로 잘 안 옮겨감)
  - 표 2: LLaMA-2 13B FOLIO 32.02 → 검증기 붙여 37.44
  - 코드 GitHub RamyaKeerthy/Translation-NL2FOL, MIT. 미세조정용 GPU 필요(종류는 논문에 없음)
  - 출처: Thatikonda, Han, Buntine, Shareghi, "Strategies for Improving NL-to-FOL Translation with LLMs: Data Generation, Incremental Fine-Tuning, and Verification", arXiv 2409.16461(학회 표시 못 찾음)
- 2026년 후속 [초록만]
  - 술어 먼저 만들고 그다음 논리식으로 바꾸는 두 단계 추론, 술어 인자 개수 오류를 잡는 검증기. 초록에 수치 없음
  - 출처: 같은 저자, "Improving Symbolic Translation of Language Models for Logical Reasoning", AAAI 2026 제3회 NeusymBridge 워크숍, arXiv 2601.09446
- 대화 형태와 언어: 대화 아님, 영어

#### 3) Vossel 외 (술어 이름이 병목)

- 하는 일: T5·Flan-T5·LLaMA3.1-8B 등을 MALLS + Willow(49,950쌍)로 미세조정하고, 술어 목록을 주는 조건과 안 주는 조건을 비교
- 지표: 문자열 완전 일치, Z3로 따진 논리 동치(¬(φ↔φ′)가 풀리지 않으면 동치, 10초 제한)
- 검증 [확인]
  - 표 5: Flan-T5-XXL, 술어 목록 없음 → 일치 35.79, 동치 38.83
  - 4.2절: 정답 술어 목록을 주면 63.45, 70.27 / 섞인 목록(표 7) 62.39, 69.06
  - 4.2절: 술어를 따로 먼저 예측해 넣으면 25.96, 28.26으로 오히려 나쁨
  - 표 4: GPT-4o 예시 학습은 이 자료에서 동치 18.22, 규칙 기반 ccg2lambda는 0.27
- 결론: "LLM은 논리 구조보다 술어 이름을 맞게 재현하는 데 더 애먹는다"
- 우리에게 주는 뜻: 우리는 사람 이름과 "간다" 같은 행동이 정해져 있으니 목록을 주면 이 병목이 대부분 사라짐
- 우리가 쓸 수 있나: 코드 GitHub fvossel/NL2FOL(라이선스 표시 없음), 모델은 Hugging Face. 우리는 쓰지 않고 결과만 근거로 씀
- 대화 형태와 언어: 대화 아님, 영어(독일어·프랑스어 학습 실험 일부)
- 출처: Vossel, Mossakowski, Gehrke, "Advancing Natural Language Formalization to First Order Logic with Fine-tuned LLMs", arXiv 2509.22338(2025)

#### 4) Brunello 외, AAAI-26 (공정하게 재면 LLM이 잘한다)

- 하는 일: 기존 평가가 LLM 번역 능력을 깎아 본다고 보고, 어휘(술어 목록 + 설명)를 준 상태에서 "논리 번역"만 따로 잼. 정답 비교는 Z3 동치 검사
- 검증 [확인]
  - 표 2(논리 번역 정확도, Stanford 자료 / FOLIO): o3-mini 0.94 / 0.80, GPT-4o-mini 0.84 / 0.73, Qwen3-8B 0.84 / 0.72
  - 표 5: BLEU와 LE 점수는 풀이기 판정과의 상관이 낮고 들쭉날쭉. 두 지표 모두 우리 정확도 지표로 쓰지 말 것
- 정답 자료 문제: MALLS 지침이 →, ∧, ↔를 경우에 따라 바꿔 써도 된다고 해 논리적으로 틀린 정답이 생김
- 우리가 쓸 수 있나: 코드 GitHub dslab-uniud/NL-FOL-LT(라이선스 표시 없음). "어휘를 주고 동치로 잰다"는 평가 방식을 그대로 따라 하면 됨
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Brunello, Geatti, Mignani, Montanari, Saccomanno, "Do LLMs Really Struggle at NL-FOL Translation? Revealing their Strengths via a Novel Benchmarking Strategy", AAAI-26 채택(arXiv 2511.11816, 부록 포함판)

#### 5) Brunello 외, EMNLP 2026 (FOLIO·MALLS 정답 고치기) [초록만]

- 하는 일: FOLIO와 MALLS의 정답 논리식을 다시 확인하고 고친 자료를 공개
- 초록 수치: 틀린 논리식 약 42.5%와 42%(어느 자료의 어느 부분인지 초록 문장만으로는 짝이 분명하지 않음), 모호한 자연어 문장 17.8%와 51%, 틀린 추론 정답 8.4%. 고친 정답으로 재면 LLM 3개의 점수가 11~23%p 오름
- 우리에게 주는 뜻: 우리 정답 자료도 두 사람이 따로 만들고 대조해야 함(7장)
- 출처: Brunello, Curaba, Geatti, Mignani, Montanari, Saccomanno, "Fixing FOLIO and MALLS: Verified Annotations and an LLM-assisted Framework to Focus Human Relabeling", EMNLP 2026, 13195~13220쪽

#### 6) Brunello 외, 2026 서베이 (NL→1차 논리 자동 형식화 정리)

- 방법 분류(4절): 미세조정(지도 학습, 강화학습, 선호 최적화), 프롬프트(예시, 단계 풀이, 검색 보강, 메타 프롬프트), 검증과 고치기(문법 검증, 의미 검증: 풀이기 되먹임, LLM 심판)
- 지표(3.2절): 문자열 계열(완전 일치, BLEU 등)은 의미를 못 봄. LE 점수는 식을 명제처럼 다뤄 양화사 구조를 버림. 어휘를 입력으로 주고 논리 동치만을 지표로 쓰라고 권함(3.2.2절)
- 결론(4.3.2절): 최신 추론 모델은 단순한 단계 풀이만으로도 강함. 작은 모델 미세조정은 좁은 범위에서만 쓸 만함. 평가 방식이 제각각이라 "어느 방법이 최고"라고 정하기 어렵다
- 조건문 완성(conditional perfection), Lean, 여러 사람 대화, 한국어는 다루지 않음 [확인]
- 출처: Brunello, Curaba, Geatti, Mignani, Montanari, Saccomanno, "Natural Language to First-Order Logic LLM-based Autoformalization", arXiv 2610.12030(2026-10)

#### 7) NL2Logic (논리식 나무를 거쳐 번역)

- 하는 일: 문장을 원자·양화·논리 결합·부정으로 분류하고 위에서 아래로 쪼개 1차 논리 구문 나무(AST)를 만든 뒤, 두 번 훑는 변환기가 Z3 코드를 찍음
- 중간 꼴 예(그림 9): `{"operator": "And", "left_operand": "Alice sings", "right_operand": "Alice dances"}`
- 검증 [확인]
  - 표 1: 문법 정확도 최대 0.99(문법 제한 생성 방식 GCD는 FOLIO에서 0.01~0.81)
  - 표 4: Logic-LM 번역 단계를 바꿔 끼우자 실행 가능 비율이 모델·자료 모두 0.99
  - 표 3: 의미 정확도는 FOLIO 약 0.32~0.40으로 낮음(0.5B~27B 작은 공개 모델). 쪼개기가 지나쳐 의미를 잃는 문장이 있음
- 우리에게 주는 뜻: "LLM은 나무(JSON)만, 문법은 코드가"라는 우리 추천 꼴의 근거. 다만 문법이 맞아도 뜻이 틀릴 수 있어 동치 검사는 따로 필요
- 우리가 쓸 수 있나: 코드 GitHub peng-gao-lab/nl2logic, MIT. 작은 공개 모델로 실험해서 GPU로 돌릴 수 있음
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Putra, Basuki, Cheng, Gao, "NL2Logic: AST-Guided Translation of Natural Language into First-Order Logic with Large Language Models", arXiv 2602.13237(2026)

#### 8) NL2UNIFOL (문장들이 같은 이름을 쓰게 맞추기)

- 하는 일: 문장마다 따로 번역하면 같은 대상이 다른 이름(술어·상수)으로 나오는 문제를, 이름을 묶어 하나로 합쳐 공통 어휘의 이론으로 만듦. MALLS로 검증, 초록상 "대부분 올바르게 묶였다"
- 우리에게 주는 뜻: 단톡방에서 "수빈", "수빈이", "걔"가 같은 원자로 가야 함. 우리는 어휘를 먼저 정해 주는 방식이라 이 문제를 미리 막음
- 우리가 쓸 수 있나: 코드 GitHub DJ4ME/BlueFairy, Apache-2.0. 논문 CC BY 4.0
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Magnini, Liga, Pasetto, "NL2UNIFOL: From Natural Language Sentences to Uniform First-Order Logic Formulae", SKILLED-LLMs 2026 워크숍(FLoC 2026), CEUR-WS Vol-4229(2026-07-23 게재) [제목·초록·서지 확인, 본문 수치는 안 봄]

#### 9) ∀uto∃val (명제논리 번역을 왕복으로 재기)

- 하는 일: 식 φ를 자연어로 풀고 다시 식 φ′로 바꾼 뒤, 검증기(Z3, Prover9)로 φ ≡ φ′인지 따져 사람 정답 없이 번역 능력을 잼. 명제논리, 1차 논리, 정규식을 다룸
- 검증 [확인]: GPT-4o, GPT-3.5-turbo, Claude Sonnet, LLaMA-3-8B 등. 식이 복잡해질수록 성능이 떨어짐(그림 3). 정확한 수치는 그림으로만 있음
- 자주 나는 오류(부록 H, 표 3~5): 자연어→식에서 괄호 짝 틀림, 부정 위치 틀림, 출력 지시 무시. 1차 논리에서는 상수와 변수 혼동, 인자 개수 틀림
- 우리가 쓸 수 있나: 코드 GitHub AAIR-lab/auto-llm-assessment, GPL-3.0. 왕복 검사는 정답 없이 쓸 수 있는 보조 검사로 쓸 만함
- 대화 형태와 언어: 대화 아님, 영어
- 출처: Karia, Bramblett, Dobhal, Verma, Srivastava, "∀uto∃val: Autonomous Assessment of LLMs in Formal Synthesis and Interpretation Tasks", arXiv 2403.18327(2024)

#### 10) 출력 언어 고르기에 관한 연구

- Lam 외, ALTA 2024 [초록만]
  - 같은 LLM 번역을 Z3, Pyke, Prover9 세 풀이기에 넣어 비교. LLM마다 실행 가능 비율이 50% 가까이 차이. Prover9는 실행 가능 비율이 정답률과 잘 맞음. "풀이기 선택이 결과를 바꾼다"
  - 출처: Lam, Thatikonda, Shareghi, "A Closer Look at Tool-based Logical Reasoning with LLMs: The Choice of Tool Matters", ALTA 2024, 41~63쪽, arXiv 2406.00284
- Beiser 외, 2025 [초록만]
  - 중간 형식 언어 4가지, 자료 3개, LLM 6개 비교. 형식 언어 선택이 문법·의미 추론 모두에 영향. 맥락을 담은 인코딩이 평균적으로 도움, 주석과 마크다운은 뚜렷한 효과 없음
  - 출처: Beiser, Penz, Musliu, "Intermediate Languages Matter: Formal Choice Drives Neurosymbolic LLM Reasoning", arXiv 2502.17216
- 정리: 주석 효과는 연구마다 다름(SatLM 3.1절과 LeanReasoner 표 1은 도움, Beiser 초록은 효과 없음). 우리는 원문을 주석으로 남기되 효과는 직접 재 봐야 함

#### 11) Logic-LM++ (고치기 단계에서 두 안 비교) [초록만]

- 고친 식이 정말 나아졌는지 LLM에게 이전 식과 짝으로 비교시켜 고름. FOLIO, ProofWriter, AR-LSAT에서 Logic-LM보다 평균 5% 높음(초록)
- 출처: Kirtania, Gupta, Radhakirshna, "LOGIC-LM++: Multi-Step Refinement for Symbolic Formulations", arXiv 2407.02514(2024)
- 대화 형태와 언어: 대화 아님, 영어

#### 12) AmP (모호한 문장을 여러 논리식으로) [초록만]

- 모호한 문장 다섯 유형을 틀로 만들어, 문장 하나에 가능한 논리식 두 개를 정답으로 둠. 큰 모델은 따로 지시하지 않으면 가능한 해석들의 분포를 잘 못 잡고, 입력에 모호함이 드러나 있으면 잘 잡음
- 우리에게 주는 뜻: 조건문 완성처럼 해석이 둘인 경우 "두 해석을 모두 내라"고 명시해야 함(3장)
- 코드 GitHub esteng/ambiguous_parsing(라이선스 NOASSERTION)
- 출처: Stengel-Eskin, Rawlins, Van Durme, "Zero and Few-shot Semantic Parsing with Ambiguous Inputs", ICLR 2024, arXiv 2306.00824

### 다. 이미 찾은 자료(요청서 4장 라) 중 3단계에 쓸 부분

#### 1) LeanReasoner (arXiv 2403.13312, NAACL 2024)

- Lean 버전: 논문엔 적혀 있지 않지만, 공개 코드의 leanpkg.toml이 `lean_version = "leanprover-community/lean:3.50.3"`이라 Lean 3입니다 [확인]. 우리 Lean 4와 문법이 다릅니다(`constant`, `begin ... end` 등).
- 형식화 꼴: 술어는 `constant Blue : obj → Prop`, 사실·규칙은 `axiom`, 질문은 `theorem`. 참·거짓 둘 다 증명해 보고 둘 다 안 되면 "모름"
- 3단계에 쓸 수치(표 1, 사람 판정): FOLIO 40개에서 GPT-4 형식화 정확도 60%, 원문을 주석으로 넣으니 75%. ProofWriter 100개는 94% → 99%
- 컴파일 오류가 나면 한 번 더 시킴(두 번 실패면 틀림으로 처리)
- 코드 GitHub Some-random/theorem-proving-reasoning, Apache-2.0

#### 2) Do LLMs Game Formalization? (arXiv 2604.19459, ICLR 2026 VerifAI-2 워크숍)

- Lean 4 꼴(부록 C): 모두 `axiom`으로 선언하고 결론은 `theorem goal : ... := sorry`
  ```lean
  axiom obj : Type
  axiom Cat : obj
  axiom Blue : obj → Prop
  axiom T1 : Blue Cat
  axiom R1 : ∀ x : obj, Blue x → Nice x
  theorem goal : Nice Cat := sorry
  ```
- 두 단계 분리: 1단계는 형식화만(sorry로 둠, 컴파일 확인), 2단계는 공리와 정리를 못 고치게 하고 증명만. 2단계에서 공리를 바꾸면 불충실 신호로 표시
- 수치(표 3): FOLIO에서 GPT-5 한 번에 하기 컴파일 98.2%, 정확도 85.3% / 두 단계 69.9%. 2단계에서 GPT-5가 공리를 지어낸 경우 107건(표 6)
- 결론: 컴파일률이나 정확도가 높아도 번역이 충실하다는 뜻은 아님. DeepSeek-R1은 형식화 단계에서 전제를 잘못 옮기는데 앞뒤가 맞아 잡기 어려움
- 3단계에 주는 뜻: 3단계가 만든 식을 고정하고, 5단계가 그 식을 바꾸지 못하게 해야 함. 5장 라의 `#print axioms` 확인이 한 방법
- 코드 GitHub koreankiwi99/formalization-gaming, MIT

#### 3) Hao 외 2024, LLM + SMT 여행 계획 (arXiv 2404.11891)

- 출력 꼴: 자연어 단계 → Z3 파이썬 코드(3.3.1~3.3.2절). 예산 같은 숫자 조건도 Z3로 표현(표 5, 부록 D.2)
- 풀리지 않을 때(3.3.3절): Z3 `get_unsat_core`로 충돌하는 조건을 찾아 LLM이 수정안을 내고 사용자가 고름(3.4절)
- 3단계에 쓸 수치: 질문을 먼저 JSON으로 정리하는 단계를 넣으면 통과율이 오름. 검증용 180개 GPT-4 93.3% → 98.9%, 시험용 1000개 90.2% → 97.0%(표 1, 표 8)
- 3단계에 주는 뜻: 단톡방 말끼리 모순될 때 "누구의 어느 말이 부딪히는지"를 unsat core로 보여 줄 수 있음

#### 4) AutoConcierge (arXiv 2303.08941), AutoManager (arXiv 2505.06438)

- 둘 다 LLM이 말을 미리 정한 술어로 바꾸고 s(CASP)(답 집합 프로그래밍 추론기)가 추론
- AutoManager 본문 [확인]: GPT-4에게 술어마다 쓰임새·지시·예시를 주고 술어만 뽑게 함. 예 "Hi, can I have a soft chicken taco?" → `order(Cantina Chicken Soft Taco, 1)`
- 번역 정확도 수치는 둘 다 없음. AutoManager는 여러 사용자 사이 충돌을 다루지 않음
- 3단계에 주는 뜻: "미리 정한 어휘 + 쓰임새 설명 + 예시" 프롬프트 꼴은 우리 추천과 같음

#### 5) Lim 외 2026 (arXiv 2601.05582), GroupTravelBench (arXiv 2605.25200)

- Lim 외: 자료는 일본의 외식 단톡방(한국어 아님). 결과물은 표(구성원별 선호)이고 논리식 단계 없음. 3단계에 쓸 것 없음 [초록만]
- GroupTravelBench [본문 앞부분 확인]: 선호를 "꼭/선호/피함/거부" 네 단계 표로 저장, 사용자마다 양보 가능 표시. "X일 때만 간다" 같은 조건부 제약은 따로 모델링하지 않음. 풀이기·논리식 안 씀. 최고 계획 유효율 8.0%(표 1, DeepSeek-V4-Pro). 초록에는 "12% 미만"으로 적혀 판 차이가 있음
- 3단계에 주는 뜻: 직접 쓸 방법은 없음. "조건부 참석을 논리식으로 다룬 다인 대화 연구가 없다"는 점이 우리 주제의 빈자리를 보여 줌

### 라. Lean 4·Z3 공식 문서

- Theorem Proving in Lean 4, "Propositions and Proofs" [확인]: `variable (p q r : Prop)`, →, ↔, ¬(= p → False), ∧, ∨ 표기와 가정을 인자로 받는 정리 예. 고전 논리는 `open Classical`
  - https://lean-lang.org/theorem_proving_in_lean4/propositions_and_proofs.html
- Lean 언어 참고서 "Source Files and Modules" 식별자 절 [확인]: 이름 첫 글자는 영문자, 밑줄, "글자 같은 문자"(그리스 문자 등). «»로 감싸면 »를 뺀 어떤 문자든 쓸 수 있고 «x»와 x는 같은 이름
  - https://lean-lang.org/doc/reference/latest/Source-Files-and-Modules/
- Lean 4 소스 `src/Init/Meta/Defs.lean`의 `isLetterLike` [확인, 2026-12-02 master]: 허용 범위는 그리스·콥트·글자꼴 기호·라틴 확장 등이고 한글(U+AC00~D7A3)은 없음. 그래서 한글 이름은 «지현»처럼 감싸야 함(5장 라에서 실행으로도 확인)
- Z3 파이썬 API 목록 [확인]: `Implies(a, b)`, `Not(a)`, `And(*args)`, `Or(*args)`, `Bools(names)`, `AtLeast(*args)`, `AtMost(*args)`, `PbGe(args, k)`, `PbLe(args, k)`, `If(a, b, c)`, `Int(name)` 함수가 있음(설명문은 목록에 없음)
  - https://z3prover.github.io/api/html/namespacez3py.html
- Z3 안내서 "Propositional Logic" [확인]: 식 F가 항상 참인지는 "not F가 풀리는지"로 따짐. 기수 제약과 의사 불 제약(예: 2p + q + 3r + 3s + 2t ≥ 4)이 있고 CNF보다 훨씬 짧게 쓸 수 있다고 설명
  - https://microsoft.github.io/z3guide/docs/logic/propositional-logic

## 3. 조건문 뜻(→와 ↔) 정리

### 가. 문제

1) 논리학의 "p이면 q"(p → q)는 p가 거짓이면 q와 상관없이 참입니다. 그래서 "수빈이 가면 나도 감"만으로는 수빈이 안 갈 때 지현이 어떻게 하는지 정해지지 않습니다.
2) 사람은 이런 문장을 "수빈이 갈 때만 간다"(p ↔ q)로 강하게 읽는 일이 많습니다. 언어학에서 conditional perfection(조건문 완성)이라고 부릅니다.

### 나. 연구 결과

1) 이름의 시작 [확인 못 함, 인용으로만 확인]
   - Geis & Zwicky(1971, "On Invited Inferences", Linguistic Inquiry 2)가 "If you mow the lawn, I'll give you five dollars"가 "안 깎으면 안 준다"를 "불러들인다"고 처음 적음
   - 뒤이은 논의: van der Auwera(1997, Journal of Pragmatics 27:261-274), Horn(2000, "From if to iff", Journal of Pragmatics 32:289-326)
   - 세 원문은 열어 보지 못했고, 아래 von Fintel 글의 본문과 참고문헌으로 서지를 확인함
2) von Fintel(2001, MIT 초고 "Conditional Strengthening: A Case Study in Implicature") [확인]
   - 완성은 늘 일어나지 않음. 반례: "If John quits, he will be replaced"(그만두지 않으면 교체 안 된다는 뜻이 아님), Lilje(1972)의 예들
   - 잔디 예조차 "다른 방법으로 5달러를 벌 수는 없나?"라고 물을 수 있음
   - 진짜 완성은 "다른 충분조건이 있었다면 말했을 것"이라고 볼 수 있는 상황에서 생김(Cornulier 1983의 '완전성 추정'을 양의 함축으로 풀어냄)
   - 우리 상황에 대 보면: "MT 갈 사람?"에 지현이 "수빈이 가면 나도 감"이라 답했다면, 다른 조건으로도 갈 생각이면 말했을 거라고 볼 여지가 있어 완성이 그럴듯함. 그러나 확실하지는 않음
3) Morosi 외(2026, arXiv 2605.21299) [확인]
   - 설계(3.1절): 카탈루냐어·영어·이탈리아어·스페인어로 참·거짓 판단 과제. 핵심 조건은 "p가 거짓인 상황에서 q가 참이냐"를 묻는 것. 일반 조건문 9개, 비스킷 조건문(예: "배고프면 오븐에 피자 있어") 9개 등
   - 사람(5절): 일반 조건문을 완성해 읽은 비율이 언어 평균 88% 이상, 비스킷 조건문을 독립으로 읽은 비율 57%
   - LLM 25개(5절): 한 무리(GPT-4o, GPT-5, Claude Sonnet 4.5, Gemini 2.5 Pro 등)는 진리표대로 읽어 완성하지 않음. 다른 무리(GPT-4o-mini, Llama3.3 70B, Mistral-7B 등)는 모든 조건문을 ↔로 읽음. 사람처럼 맥락에 따라 고르는 모델은 드묾
   - 언어 차이는 작음(평균 정확도 영어 .639 ~ 카탈루냐어 .652, 4.2절). 한국어는 시험하지 않음
4) LLM 번역에서 생기는 ↔ 혼동 [확인]
   - LogicLLaMA 3.1절: GPT-4가 복잡한 조건문에서 ∧·→·↔를 뒤섞음
   - Brunello 외 AAAI-26: MALLS 지침 자체가 →, ∧, ↔를 바꿔 써도 된다고 해서 정답 자료가 틀림
5) 한국어 연구: 한국어 조건문 완성을 다룬 연구는 찾지 못함(8장 가)

### 다. 처리 방법 제안 [우리 제안]

1) 식은 기본을 →로 씁니다. 말한 사람이 실제로 말한 것만 담아 틀린 결론을 내지 않기 위해서입니다.
2) ↔로 읽힐 수 있는 조건문에는 JSON에 `"perfection": "추정"` 꼬리표를 답니다. LLM에게 "→ 해석과 ↔ 해석을 모두 내고, ↔가 그럴듯한지 표시하라"고 명시합니다(AmP 결과: 지시해야 여러 해석을 냄).
3) 4·5단계는 두 해석으로 모두 계산합니다.
   - 결론이 같으면 그대로 보여 줌
   - 결론이 다르면 "해석에 따라 다름"으로 보여 주고, 해당 사람에게 확인 질문을 만듦(예: "지현님, 수빈이 안 가면 안 가는 거죠?")
4) 한국어 표지별 기본값(근거 문헌 못 찾음, 시험으로 정해야 함)
   - "~면", "~면 나도": p → q, 완성 추정 꼬리표
   - "~때만", "~야만", "~아니면 안": q → p(오직 ~일 때만). 말 자체가 ↔에 가까우면 ↔로 적고 "명시" 꼬리표
   - "~든 말든", "~와 상관없이": 조건 없음(q만 참). 비스킷 조건문처럼 독립으로 봄
   - "~면 몰라도", "~지 않으면": ¬p → q 꼴로 바꾸되 사람 확인 필요
5) 예시 대화에서 실제로 해 본 결과(6장, Lean 실행 확인): 교수가 안 오는 실제 상황에서는 두 해석의 결론이 같습니다. 교수가 온다고 가정하면 → 해석에서는 "지현 안 감"이 나오지 않고, ↔ 해석에서는 "지현 안 감"이 나옵니다. 즉 이 대화에서 해석 차이는 "교수가 오면?"이라는 가정 질문에서만 드러납니다.

## 4. 명제논리와 1차 논리 중 무엇이 필요한가

### 가. 결론

단톡방은 사람과 일정이 정해진 작은 세계(유한 정의역)라서, 적을 때는 1차 논리 꼴(`간다(지현, 금요일)`)로 적고 계산할 때는 사람·일정마다 참/거짓 변수로 펼치면(grounding) 명제논리로 충분합니다. 수량·숫자 조건만 따로 처리합니다. [우리 제안, 근거는 아래]

### 나. 근거

1) SatLM 부록 F 그림 5, CLOVER 부록 J: 사람·도시 같은 대상을 열거형 집합(enum)으로 선언하고 함수로 관계를 표현. 대상이 정해진 문제는 이렇게 유한하게 다룸
2) 양화사(∀, ∃)는 번역 오류가 잦은 곳: Thatikonda 2024 표 7(양화사 빠짐·틀림), Brunello AAAI-26(MALLS의 양화사 오용), LINC 5.1절(같은 술어의 인자 개수 불일치). "다 가면"을 `지현 ∧ 수빈 ∧ 준호`처럼 펼쳐 쓰면 이 종류 오류를 피할 수 있다고 봄(측정은 안 함)

### 다. 수량 조건: "세 명 이상이면 갈래"

1) 순수 명제논리로 쓰면 "셋 중 셋", "넷 중 셋"처럼 조합을 모두 나열해야 해서 사람이 늘면 식이 급격히 길어집니다.
2) Z3에는 기수 제약과 의사 불 제약이 있어 짧게 씁니다(Z3 안내서). 파이썬 API로는 `AtLeast`, `PbGe([(a,1),(b,1),(c,1)], 3)` 꼴 [실행 안 해 봄]
3) Lean 4에서는 Bool 목록에서 참의 개수를 세는 함수를 만들고 `decide`로 따질 수 있음 [실행 확인, 5장 라의 `count_ex`]

### 라. 숫자 조건: "2만 원 이하면 가능"

1) 정수 변수가 필요합니다. SMT 풀이기의 선형 정수 산술(Z3 `Int`)이나 Lean의 `Nat`/`Int` + `omega` 전술로 다룹니다 [Lean은 실행 확인, 5장 라의 `cost_ex`]
2) Prover9 꼴 1차 논리는 숫자 비교를 못 씀: LINC 부록 E 오류 예 "> is not allowed in Prover9's FOL", Logic-LM 4.5절의 잘못된 식 `Rating(subway, y) ∧ y > 9`. 그래서 출력 대상은 Prover9보다 Lean이나 Z3가 맞음

### 마. 일정과 역할 [우리 제안]

1) 일정이 둘 이상이면 원자를 일정별로 나눔: `jihyun_go_fri`, `jihyun_go_sat`
2) 역할은 행동별 원자로: `minsu_drive`, `subin_book`
3) "금요일이나 토요일 중 하나"처럼 하나만 고르는 조건은 ∨와 ¬(둘 다)를 함께 써야 함. "또는"을 배타적 또는으로 잘못 쓰는 오류(LogicLLaMA 3.1절의 aggressive xor)에 주의

## 5. Lean 4에 넣을 출력 모양과 예

### 가. 선행 연구가 풀이기에 넘긴 꼴

1) Logic-LM: Prover9용 1차 논리, "식 ::: 원문" 꼴(부록 C.3). Z3, Pyke 꼴도 씀
2) LINC: Prover9 꼴(`all x. (... -> ...)`)
3) SatLM: z3py 비슷한 파이썬 + 원문 주석(부록 F)
4) CLOVER: Z3(`EnumSort`, `Function`)(부록 J)
5) NL2Logic: JSON 구문 나무 → Z3 코드(그림 8, 9)
6) Hao 외: Z3 파이썬 코드, 앞에 JSON 정리 단계(표 8)
7) LeanReasoner: Lean 3(`constant`, `axiom`, `theorem`)
8) Do LLMs Game Formalization?: Lean 4, 모두 `axiom` + `theorem ... := sorry`

### 나. 추천 모양: LLM은 JSON 나무만, Lean은 코드가 찍음

1) 이유
   - LLM이 식 문자열을 직접 쓰면 문법 오류가 13~38% 나옴(LINC 5.1절). 나무를 거치면 문법 정확도가 0.99까지 오름(NL2Logic 표 1, 표 4)
   - JSON 정리 단계를 넣으면 통과율이 오름(Hao 외 표 8)
   - Lean 한글 이름 규칙(«»), 괄호, 연산자 우선순위 같은 실수를 코드가 대신 막음
   - 같은 JSON에서 Lean, Z3, 진리표를 모두 찍을 수 있어 서로 대조 가능
2) 주의: 나무가 문법을 보장해도 뜻이 틀릴 수 있음(NL2Logic 표 3 의미 정확도 0.32~0.40). 동치 검사와 정답 자료는 따로 필요

### 다. JSON 예 [우리 제안]

```json
{
  "atoms": {
    "jihyun_go": "지현이 간다",
    "subin_go": "수빈이 간다",
    "junho_go": "준호가 간다",
    "prof_go": "교수가 간다"
  },
  "formulas": [
    {"id": "f1", "from": "2단계 문장 1", "speaker": "지현",
     "formula": {"op": "imp", "if": {"atom": "subin_go"}, "then": {"atom": "jihyun_go"}},
     "perfection": "추정"},
    {"id": "f2", "from": "2단계 문장 2", "speaker": "수빈",
     "formula": {"op": "imp", "if": {"op": "not", "arg": {"atom": "prof_go"}}, "then": {"atom": "subin_go"}},
     "perfection": "추정"},
    {"id": "f3", "from": "2단계 문장 3", "speaker": "준호",
     "formula": {"op": "imp",
                 "if": {"op": "and", "args": [{"atom": "jihyun_go"}, {"atom": "subin_go"}]},
                 "then": {"atom": "junho_go"}},
     "perfection": "추정"},
    {"id": "f4", "from": "2단계 문장 4", "speaker": "조교", "hearsay": true,
     "formula": {"op": "not", "arg": {"atom": "prof_go"}}}
  ]
}
```

- 연산자는 `atom`, `not`, `and`, `or`, `imp`, `iff`, 수량은 `atleast`(k, 목록), 숫자는 `le`/`ge`(정수 변수, 값)만 허용하면 충분함
- `speaker`, `hearsay`(전해 들은 말)는 1단계 결과를 이어받는 칸. 결론의 근거를 보여 줄 때 씀

### 라. Lean 4 예 [실행 확인]

- 실행 환경: live.lean-lang.org(공개 웹 편집기), "Latest Mathlib with Lean v4.37.0-rc1", 2026-12-02
- 결과 요약
  - 아래 코드 전체가 오류 없이 통과
  - `#print axioms`로 `mt_A`, `mt_B`, `iff_determined`가 "does not depend on any axioms"(sorry나 추가 공리 없이 증명됨)임을 확인
  - 확인용으로 일부러 넣은 틀린 줄(`example : (1 : Nat) = 2 := by decide`)은 "decide proved that the proposition 1 = 2 is false" 오류가 남. 편집기가 실제로 검사하고 있다는 뜻
  - 따옴표 없는 한글 이름 `variable (지현 : Prop)`은 오류("expected token" 등)
  - Mathlib의 `tauto`는 `import Mathlib`가 없으면 "unknown tactic", 맨 위에 `import Mathlib`를 넣으니 통과
  - 회비가 25000일 때 `omega`로 `subin`을 증명하려 하면 실패(2만 원을 넘으니 결론이 안 나오는 게 맞음)

1) 꼴 A: Prop 변수 + 가정을 인자로(사람에게 근거를 보여 주기 좋음)

```lean
section A
variable («지현» «수빈» «준호» «교수» : Prop)

theorem mt_A
    (h1 : «수빈» → «지현»)
    (h2 : ¬«교수» → «수빈»)
    (h3 : «지현» ∧ «수빈» → «준호»)
    (h4 : ¬«교수») :
    «수빈» ∧ «지현» ∧ «준호» := by
  have hs : «수빈» := h2 h4
  have hj : «지현» := h1 hs
  exact ⟨hs, hj, h3 ⟨hj, hs⟩⟩
end A
```

- 증명 줄이 곧 근거 사슬: `hs := h2 h4`(교수 안 감 → 수빈 감), `hj := h1 hs`(수빈 감 → 지현 감), `h3 ⟨hj, hs⟩`(둘 다 감 → 준호 감)
- 가정을 `axiom`으로 선언하지 않고 정리의 인자로 받으면, 3단계 식 말고 다른 전제가 끼어들 틈이 줄고 `#print axioms`로 확인하기 쉬움 [우리 제안]
- 증명을 자동으로 찾게 하려면 `import Mathlib` 후 `by tauto`

2) 꼴 B: Bool + decide(모든 경우를 따져 결론이 정해지는지 자동 판정)

```lean
def premises (jihyun subin junho prof : Bool) : Bool :=
  (!subin || jihyun) && (prof || subin) && (!(jihyun && subin) || junho) && !prof

theorem mt_B : ∀ jihyun subin junho prof : Bool,
    premises jihyun subin junho prof = true →
    (subin && jihyun && junho) = true := by
  decide
```

3) 조건문 해석에 따라 결론이 바뀌는 예(교수가 온다고 가정)

```lean
def premisesIf (j s jun p : Bool) : Bool :=
  (!s || j) && (p || s) && (!(j && s) || jun) && p
def premisesIff (j s jun p : Bool) : Bool :=
  (s == j) && (p != s) && ((j && s) == jun) && p

-- → 로 읽으면 "지현 안 감"이 나오지 않음(반례가 있음)
theorem if_undetermined :
    ¬ (∀ j s jun p : Bool, premisesIf j s jun p = true → j = false) := by
  decide
-- ↔ 로 읽으면 "지현 안 감"이 나옴
theorem iff_determined :
    ∀ j s jun p : Bool, premisesIff j s jun p = true → j = false := by
  decide
```

4) 수량 조건과 숫자 조건

```lean
-- "세 명 이상 가면 민수도 간다"
def countTrue (xs : List Bool) : Nat := (xs.filter id).length
theorem count_ex : ∀ a b c m : Bool,
    (countTrue [a, b, c] ≥ 3 → m = true) →
    a = true → b = true → c = true → m = true := by
  decide

-- "2만 원 이하면 수빈이 간다", 회비 18000원
theorem cost_ex (cost : Nat) (subin : Prop)
    (h : cost ≤ 20000 → subin) (hc : cost = 18000) : subin := by
  apply h
  omega
```

5) 이름 규칙
   - 한글 이름은 반드시 «지현»처럼 감쌈(소스 확인 + 실행 확인)
   - 또는 영문 이름(`jihyun_go`)을 쓰고 한글 대응표를 JSON `atoms`에 둠. 코드가 찍을 때 둘 중 하나로 통일
6) 아직 모르는 것: 사람 수가 많아질 때 `decide`가 얼마나 느려지는지는 시험 안 해 봄(꼴 B는 원자가 n개면 2ⁿ가지 경우를 모두 따짐)

### 마. Z3 파이썬 예 [실행 안 해 봄, 이 PC에 z3 없음]

```python
from z3 import Bools, Implies, Not, And, Solver, PbGe, unsat
jihyun, subin, junho, prof = Bools('jihyun subin junho prof')
premises = [Implies(subin, jihyun), Implies(Not(prof), subin),
            Implies(And(jihyun, subin), junho), Not(prof)]
s = Solver()
s.add(premises)
s.add(Not(junho))           # 결론의 부정을 넣어서
print(s.check() == unsat)   # 풀리지 않으면(unsat) "준호 간다"가 반드시 참
# 수량 조건 예: 셋 중 셋 이상
# s.add(Implies(PbGe([(jihyun, 1), (subin, 1), (junho, 1)], 3), minsu))
```

- 쓰임: 4단계 계산이나 정답 대조용 보조 검사. unsat core로 "어느 말끼리 부딪히는지"를 뽑을 수 있음(Hao 외 3.3.3절)

## 6. 요청서 2장 예시를 추천 방법으로 3단계 처리한 결과

- 주의: 아래는 추천 방법의 규칙대로 제가 손으로 바꾼 결과입니다. 실제 LLM API로 여러 번 뽑아 보지는 않았습니다. Lean 검사는 실제로 돌렸습니다.

### 가. 입력(2단계 결과, 요청서 2장 나)

1) 지현은 수빈이 가면 간다.
2) 수빈은 교수가 가지 않으면 간다.
3) 준호는 지현과 수빈이 둘 다 가면 간다.
4) 교수는 가지 않는다.

### 나. 고정 어휘

- 원자: `jihyun_go`(지현), `subin_go`(수빈), `junho_go`(준호), `prof_go`(교수)
- 민수는 질문만 했고 조건을 말하지 않아 원자를 만들지 않음

### 다. 명제식

1) 수빈 → 지현 (완성 추정 꼬리표)
2) ¬교수 → 수빈 (완성 추정 꼬리표)
3) (지현 ∧ 수빈) → 준호 (완성 추정 꼬리표)
4) ¬교수 (출처: 조교가 전한 말)

- 요청서 2장 다의 손으로 만든 식과 같습니다. 방향(조건이 앞, 결과가 뒤)도 같습니다.
- JSON 꼴은 5장 다 참고

### 라. Lean 검사 결과(5장 라 코드)

1) → 해석: `mt_A`, `mt_B` 통과. 결론은 수빈 감, 지현 감, 준호 감
2) 근거 사슬: h4(교수 안 감) → h2로 수빈 감 → h1로 지현 감 → h3로 준호 감
3) 해석 차이(교수가 온다고 가정할 때)
   - → 해석: "지현 안 감"을 끌어낼 수 없음(`if_undetermined` 통과)
   - ↔ 해석: "지현 안 감"이 나옴(`iff_determined` 통과)
   - 실제 상황(교수 안 옴)에서는 두 해석의 결론이 같음
4) 뒤 단계에 넘길 정보: 문장 4가 전해 들은 말이고, 이 문장이 바뀌면(교수가 온다면) 결론이 해석에 따라 갈린다는 점

## 7. 3단계 정확도를 잴 방법 제안

### 가. 정답 자료 만들기

1) 우리 2단계 출력 문장으로 만듭니다. 대화 20~30개, 문장 100~150개 정도 [우리 제안, 2주 안 분량 기준]
2) 두 사람이 고정 어휘로 따로따로 식을 씁니다. 진리표로 동치인지 따져 일치율을 내고, 다른 것만 토론해 하나로 정합니다
   - 이유: 공개 정답 자료도 오류가 많음(LINC 3절: FOLIO 검증용 204개 중 22개 / Brunello 외 EMNLP 2026 초록: 틀린 논리식 약 42%)
3) 조건문마다 "완성 여부"도 사람이 따로 표시합니다. Morosi 외 3.1절처럼 "조건이 거짓인 상황(예: 수빈이 안 감)에서 결과(지현이 감)가 어떻게 되느냐"를 물어 판단
4) LLM 프롬프트에 넣는 예시 문장은 정답 자료에서 빼 둡니다

### 나. 지표

1) 문법 통과율: Lean 컴파일 통과 비율(FOLIO의 SynV, Logic-LM의 실행 가능 비율에 해당)
2) 식 동치 정확도(주 지표): 정답 식과 진리표가 완전히 같은 비율. 원자가 스무 개 안팎이면 진리표를 모두 나열해도 되고, 많으면 Z3로 ¬(φ ↔ φ′)가 풀리지 않는지 봄(Vossel 외, Brunello 외 AAAI-26 방식)
   - LogicLLaMA의 부분 점수(LE)는 참고로만. BLEU는 쓰지 않음(Brunello 외 AAAI-26 표 5)
3) 원자 일치율: 원자 이름을 맞게 골랐는지(Vossel 외: 이름 맞추기가 병목)
4) 결론 일치율: 사람마다 "간다/안 간다/미정"이 정답과 같은지(FOLIO ExcAcc에 해당). 결론이 맞아도 식이 틀릴 수 있으니 2)와 함께 봄(Logic-LM 4.4절)
5) 완성 판단 일치율: "완성 추정" 꼬리표가 사람 판단과 맞는지
6) 오류 종류별 개수: 방향 뒤집힘, ↔ 남용, 부정 위치, 빠진 조건(LINC L1·L2), 지어낸 조건(Do LLMs Game의 공리 지어내기), 문법 오류(LINC L3), "또는"을 배타적으로 씀(LogicLLaMA)

### 다. 비교할 조건(선행 연구의 비교 축을 따름)

1) 바로 바꾸기(예시 없음)
2) 예시 3~5개 주기(FOLIO 표 5: 예시가 문법 통과율을 크게 올림)
3) 2) + 오류문 받아 다시 시키기 최대 2번(Logic-LM 표 3)
4) 3) + 5번 뽑아 동치 다수결(LINC, CLOVER 3.3절)
5) 시간이 남으면 정답 없이 재는 왕복 검사(∀uto∃val 방식: 식 → 한국어 → 식)를 보조 지표로

### 라. 결과 표시

- 조건별로 위 지표 1)~5)를 한 표로, 오류 종류는 막대그래프로 보여 줌
- 2주 일정이라면 문장 100개 × 조건 4개 × (최대) 5번 뽑기라 API 호출이 많으니, 4)는 일부 문장에만 해도 됨

## 8. 남은 질문과 찾지 못한 곳

### 가. 찾지 못한 것(어디서 어떤 검색어로)

1) 한국어 문장을 논리식으로 바꾼 자료·연구
   - WebSearch: "Korean natural language to first-order logic translation dataset LLM 한국어 논리식 변환" → 영어 자료만 나옴
   - KCI, 한국정보과학회 논문집은 직접 찾아보지 않음. 다음 검색어 후보: "한국어 의미 파싱 논리식", "Korean semantic parsing first-order logic"
2) 한국어 조건문 완성(쌍조건 해석) 연구
   - WebSearch: "조건문 쌍조건 해석 "조건 완벽화" OR "조건 완성" 한국어 화용론" → 직접 다룬 글 없음(형식논리 위키, 다른 주제 논문만)
   - 다음 검색어 후보: KCI에서 "조건문 함축", "조건 강화", "~면 화용론"
3) 여러 사람 대화를 논리식으로 바꾼 연구
   - WebSearch: "multi-party dialogue to propositional logic OR first-order logic translation LLM group chat commitments formalization" → 문장 단위 번역 연구만 나옴
   - 다음 검색어 후보: "dialogue commitment semantics", "deontic logic multi-agent conversation"
4) 명제논리 전용 번역 정확도 수치
   - WebSearch: "natural language to propositional logic translation LLM benchmark accuracy 2024 2025" → ∀uto∃val(수치는 그림만), Rosetta-PL(열지 않음)

### 나. 열어 보지 못했거나 일부만 본 것

1) Geis & Zwicky 1971, van der Auwera 1997, Horn 2000 원문: 확인 못 함(von Fintel 2001 참고문헌으로만 서지 확인)
2) LogicPO(arXiv 2506.18383), Rosetta-PL(arXiv 2505.00001), Proof of Thought: 검색 결과에만 나왔고 열지 않음
3) Logic-LM++, Beiser 외 2025, Thatikonda 외 2026, AmP: 초록만
4) Brunello 외 서베이 부록 A.1의 표기 비교(Lam 외 인용 부분), GroupTravelBench 본문 뒷부분: 페이지가 길어 일부만 읽음
5) Thatikonda 외 2024의 학회: arXiv 페이지에 표시 없어 확인 못 함

### 다. 실행 못 한 것

1) Z3 예(이 PC에 z3 없음)
2) 사람 수가 많을 때 Lean `decide` 속도
3) 실제 LLM API로 예시 대화를 여러 번 바꿔 보기

### 라. 팀이 정할 것

1) 조건문 기본값을 →로 둘지(추천), 완성 추정일 때 사용자에게 확인 질문을 할지
2) Lean 이름을 «한글»로 할지, 영문 + 대응표로 할지
3) Mathlib를 쓸지(`tauto` 사용 가능, 불러오는 데 시간이 걸림) 아니면 핵심 Lean만 쓸지(`decide`, `omega`는 import 없이 통과 확인)
4) 수량·숫자 조건을 이번 범위에 넣을지. 넣는다면 JSON 연산자에 `atleast`, `le`, `ge`를 추가
