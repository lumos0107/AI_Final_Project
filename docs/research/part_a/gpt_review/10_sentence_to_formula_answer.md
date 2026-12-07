## 1장. 방법 갈래별 선행 연구

**이 프로젝트의 3단계에는 지금의 규칙 기반 방식을 유지하는 것이 가장 적합합니다.** 2단계 JSON에 사람·행사, 긍정·부정, 조건 방향, 조건의 묶음이 이미 들어 있다면, 3단계는 그 값을 논리 연산자로 옮기는 일입니다. JSON에서 논리식 나무(AST)를 한 번 만들고, 같은 나무에서 한국어 문장과 논리식을 각각 출력하면 됩니다. 성능을 가르는 측정은 **정답 JSON을 주었을 때 코드가 맞는 식을 내는 비율**과 **실제 대화에서 얻은 JSON이 원뜻을 보존하는 비율**입니다.

아래 쪽수는 별도 표시가 없으면 PDF의 첫 장을 1쪽으로 센 값입니다. **식 동치율**은 정답식과 뜻이 같은 문장의 비율, **구문 통과율**은 파서가 읽은 비율, **결론 정답률**은 추론 문제의 답을 맞힌 비율입니다. 같은 ‘정확도’라는 이름으로 발표된 수치도 이 구분에 따라 적었습니다.

### 1.1 규칙·문법과 의미 파서

| 방법과 원문 | 입력 → 출력, LLM 사용 | 확인한 결과와 한국어 여부 |
|---|---|---|
| **ACE와 APE**. Fuchs·Kaljurand·Kuhn, Reasoning Web, 2008. [Attempto Controlled English for Knowledge Representation](https://attempto.ifi.uzh.ch/site/pubs/papers/reasoningweb2008_fuchs.pdf) | 통제 영어 → APE 파서 → 담화표상구조(DRS) → 1차 논리로 해석. 문법과 해석 규칙을 사람이 정한다. LLM 없음. | 허용된 문장에는 정해진 해석을 부여한다. 자유 문장을 대상으로 한 정답률은 제시하지 않는다. 영어. 1–3쪽, §3. |
| **Grammatical Framework(GF)**. Ranta, CADE-23, 2011. [Translating between Language and Logic: What Is Easy and What Is Difficult](https://www.cse.chalmers.se/~aarne/articles/cade2011.pdf) | 자연어 표면형 ↔ 타입이 있는 공통 구문 나무 ↔ 논리 표기. 문장 분석과 출력을 문법으로 정의한다. LLM 없음. | **하나의 구조에서 사람이 읽을 문장과 기계가 읽을 식을 함께 만든다**는 점에서 가장 가까운 선례다. 여러 언어의 문법 예시를 다루며, 이 논문에는 한국어 번역 정확도 실험이 없다. §§3–5. |
| **CCG와 람다 의미론**. Martínez-Gómez 외, ACL System Demonstrations, 2016. [ccg2lambda: A Compositional Semantics System](https://aclanthology.org/P16-4015.pdf) · Mineshima 외, EMNLP, 2015. [Higher-order logical inference with compositional semantics](https://aclanthology.org/D15-1244.pdf#page=4) | CCG 구문 분석 나무의 각 부분에 의미 틀을 붙이고 람다식으로 합성 → 고차논리식 → Coq 추론. LLM 없음. | 시스템은 영어·일본어를 지원한다. 선행 실험에서 영어 FraCaS의 6개 분야, 정답이 정해진 181문제의 **함의 판정 정확도 0.69**. 2015년 논문 4쪽 표 3. |
| **MRS**. Copestake 외, *Research on Language and Computation*, 2005. [Minimal Recursion Semantics: An Introduction](https://www.cl.cam.ac.uk/~aac10/papers/mrs.pdf) | 문장 → 기본 술어들과 범위 제약. 양화사·부정의 범위가 여러 가지면 가능한 해석을 보존한다. 목표 논리식을 하나로 출력하려면 해석 선택이 필요하다. LLM 없음. | 의미 표현 체계를 제안한 연구다. 문장별 정답식 일치율은 보고하지 않는다. 한국어 적용 원문은 4장의 김종복 연구에 있다. §§1–3. |

### 1.2 학습 모델과 LLM을 쓰는 번역

| 연구와 원문 | 입력 → 출력 및 모델 역할 | 원문에서 확인한 수치와 조건 |
|---|---|---|
| **명제식 직접 번역**. Lu 외, COLING, 2022. [Parsing Natural Language into Propositional and First-Order Logic with Dual Reinforcement Learning](https://aclanthology.org/2022.coling-1.481.pdf#page=7) | 문장과 기호 정의 → 명제식 또는 1차 논리식. 자연어로 되돌리는 역방향 과제도 함께 학습한다. | **중국어** Chinese-PL/FOL의 명제식 시험 264건. Dual-mT5-base의 **정답 표기 완전일치 70.45%**, 생성한 비라벨 자료 추가 시 **75.00%**. 논리적으로 동치인 다른 표기도 완전일치에서는 오답이 될 수 있다. 5쪽 표 2, 7쪽 표 3. |
| **LINC**. Olausson 외, EMNLP, 2023. [LINC: A Neurosymbolic Approach for Logical Reasoning by Combining Language Models with First-Order Logic Provers](https://aclanthology.org/2023.emnlp-main.313.pdf#page=5) | 영어 전제·결론 → LLM이 1차 논리식 생성 → Prover9 → 결론 판정. | GPT-4, 10개 출력을 이용한 부트스트랩 다수결. **결론 정답률**은 오류 사례를 제외한 FOLIO 검증 182건에서 **72.5%**, 합성 영어 ProofWriter의 열린 세계 설정 360건에서 **98.3%**. 3·5쪽, 그림 3. |
| **Logic-LM**. Pan 외, Findings of EMNLP, 2023. [Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning](https://aclanthology.org/2023.findings-emnlp.248.pdf#page=7) | 영어 문제 → LLM이 과제에 맞는 1차 논리식·규칙·제약 생성 → 풀이기 실행. 실행 오류 메시지를 LLM에 돌려 수정한다. | GPT-4, 영어 FOLIO. 수정 전후 **실행 가능률 79.9% → 85.8%**. **실행된 문제 중 결론 정답률 80.4% → 79.9%**. 오류 피드백의 가장 분명한 효과는 실행 가능한 출력의 증가였다. 7쪽 표 3. |
| **SatLM**. Ye 외, NeurIPS, 2023. [SatLM: Satisfiability-Aided Language Models Using Declarative Prompting](https://proceedings.neurips.cc/paper_files/paper/2023/file/8e9c7d4a48bdac81a58f983a64aaf42b-Paper-Conference.pdf#page=6) | 영어 문제 → LLM이 사실과 제약을 선언형 코드로 기술 → SAT/SMT 풀이. | 영어 ProofWriter, 깊이 5, `code-davinci-002`, 탐욕적 디코딩. **최종 답 정확도**는 단계별 자연어 추론 80.1%, SatLM **99.7%**. 6쪽 표 1. |
| **FOLIO 번역 과제**. Han 외, EMNLP, 2024. [FOLIO: Natural Language Reasoning with First-Order Logic](https://aclanthology.org/2024.emnlp-main.1229.pdf#page=8) | 전문가가 영어 전제·결론에 1차 논리식을 붙였다. LLM이 새 이야기의 식을 생성한다. | 영어 시험 226건, GPT-4. 예시 없이 **구문 통과 86.1%, 결론 정답 51.7%**. 예시 8개를 주면 **93.9%, 63.8%**. 구문 통과는 해당 예의 식이 모두 파싱되어야 성공이다. 6–8쪽, 표 5. |
| **LogicLLaMA·MALLS**. Yang 외, ACL, 2024. [Harnessing the Power of Large Language Models for Natural Language to First-Order Logic Translation](https://aclanthology.org/2024.acl-long.375.pdf#page=7) | 영어 → 1차 논리식. GPT-4로 학습 자료를 생성·선별하고, 작은 모델에 직접 번역 또는 GPT-3.5 초안 수정을 학습시킨다. | 영어 MALLS 시험 1,000건. LogicLLaMA-13B 직접 번역 **LE 0.916**, 강화학습을 거친 초안 수정 **0.924**. LE는 술어를 대응시켜 부울 진리표가 일치한 행의 비율을 계산한 **부분점수**다. 6–7쪽 §4.3, 표 3. |
| **NL2FOL**. Lalwani 외, IJCNLP–AACL, 2025. [Autoformalizing Natural Language to First-Order Logic: A Case Study in Logical Fallacy Detection](https://aclanthology.org/2025.findings-ijcnlp.8.pdf#page=6) | 영어 주장 → 지시 대상, 술어, 배경 관계를 단계별로 추출 → 1차 논리식 → CVC4로 오류 논증 판정. | GPT-4o, 예시를 준 설정. **오류 논증 분류 정확도**는 LOGIC+SNLI에서 **0.78**, LOGICClimate+SNLI에서 **0.80**. 같은 모델의 직접 분류는 각각 0.96, 0.70이었다. 6쪽 표 2. |
| **분해 후 번역(CLOVER)**. Ryu 외, ICLR, 2025. [Divide and Translate: Compositional First-Order Logic Translation and Verification for Complex Logical Reasoning](https://proceedings.iclr.cc/paper_files/paper/2025/file/3e592c571de69a43d7a870ea89c7e33a-Paper-Conference.pdf#page=9) | 영어 복문을 논리적 의존관계에 따라 나눠 번역한다. 여러 후보 사이의 불일치를 풀이기로 조사한다. | GPT-4o-2024-05-13, 영어 AR-LSAT. **최종 문제 정답률**은 직접 번역 53.3%, 분해 번역 55.0%, 분해 번역에 반증 검사까지 적용하면 **62.8%**. 9쪽 표 3. |
| **코드로 식 만들기(CODE4LOGIC)**. Junnan Liu, NAACL, 2025. [Few-Shot Natural Language to First-Order Logic Translation via Code Generation](https://aclanthology.org/2025.naacl-long.547.pdf#page=7) | 영어 → LLM이 미리 정의된 술어·양화사·연결사 생성 함수를 호출하는 코드 작성 → 함수가 식 출력. | 영어 FOLIO 검증 세트, CodeGeeX2, 예시 제공. 텍스트로 식을 쓰면 **56.71**, 함수 호출 코드로 쓰면 **84.77**. 지표는 **LE × 100**. 표현 방식과 프롬프트가 함께 바뀐 실험이다. 6–7쪽, 표 1. |
| **JSON·AST로 식 만들기(NL2Logic)**. Putra 외, Findings of EACL, 2026. [NL2Logic: AST-Guided Translation of Natural Language into First-Order Logic with Large Language Models](https://aclanthology.org/2026.findings-eacl.317.pdf#page=7) | LLM이 문장 부분의 연산자를 재귀적으로 고르고 JSON 노드를 만든다. 코드가 나무를 조립해 1차 논리식을 출력한다. | 영어 FOLIO, Gemma-2-27B. 문법 제약 디코딩 → NL2Logic에서 **구문 통과 0.81 → 0.99**, **추론 정답률 0.61 → 0.40**. 나무 형식을 강제해도 모델이 잘못 고른 부정·연결사 범위는 남는다. 7쪽 표 1, 8쪽 표 3. |
| **어휘를 고정한 직접 번역**. Brunello 외, AAAI, 2026. [Do LLMs Really Struggle at NL-FOL Translation? Revealing their Strengths via a Novel Benchmarking Strategy](https://arxiv.org/pdf/2511.11816#page=7) | 사용할 술어·상수와 그 뜻을 먼저 준다. 영어 문장 → 1차 논리식. 풀이기로 정답식과의 동치를 채점한다. | o3-mini, 5회 평균 **식 동치율**. 영어 Tarski’s World 159문장 **0.94**, FOLIO 학습부에서 XOR를 제외한 전제 1,565문장 **0.80**. 사람·행사 ID를 먼저 주는 우리 설정과 비교하기 좋다. 5–7쪽, 표 2. |
| **명제식과 역번역(VeriTrans)**. Xuan Liu 외, AIware, 2026. [VeriTrans: Fine-Tuned LLM-Assisted NL-to-PL Translation via a Deterministic Neuro-Symbolic Pipeline](https://arxiv.org/pdf/2604.10341#page=5) | 영어 요구사항 → 명제식 → CNF·SAT. 명제식에서 영어도 다시 생성해 원문과 유사도를 잰다. | 영어 SatBench 부분집합 201건, GPT-4o-mini, 예시 100개 미세조정. **SAT/UNSAT 판정 일치 94.5%**, **역번역 텍스트 유사도 중앙값 88.1%**. 서로 역인 두 함의도 모두 만족 가능하므로 두 지표만으로 방향 오류를 판정할 수 없다. 5쪽 표 2. |

**오류가 생기는 위치도 다릅니다.** Logic-LM의 실제 오류에는 같은 개념을 `EasternWildTurkey`라는 술어와 `WildTurkey(eastern)`이라는 구조로 다르게 잡아 후속 문장과 연결하지 못한 예가 있습니다. NL2Logic에서는 `Not`과 `And` 중 무엇을 바깥 노드로 놓는지가 오류 원인이었습니다. 참석 프로젝트에서는 첫 오류를 고정된 사람·행사 ID로 줄일 수 있습니다. 두 번째 오류와 조건 방향은 ID를 고정한 뒤에도 별도로 검사해야 합니다. [Pan 외, 9쪽 §4.5](https://aclanthology.org/2023.findings-emnlp.248.pdf#page=9) · [Putra 외, 8쪽 §5.3](https://aclanthology.org/2026.findings-eacl.317.pdf#page=8)

### 1.3 Lean·Isabelle·Coq와 원문 의미 검사

| 연구와 원문 | 입력 → 출력 | 무엇을 맞혔는지 |
|---|---|---|
| **LeanReasoner**. Jiang·Fonseca·Cohen, NAACL, 2024. [LeanReasoner: Boosting Complex Logical Reasoning with Lean](https://aclanthology.org/2024.naacl-long.416.pdf#page=6) | 영어 추론 문제 → GPT-4가 Lean 사실·규칙·목표 작성. 사람이 원문의 사실과 규칙을 모두 옮겼는지 검사했다. | ProofWriter 검증 100건 / FOLIO 학습부 표본 40건. GPT-4 기본 프롬프트의 **형식화 정답률 94% / 60%**, 줄마다 주석을 쓰게 하면 **99% / 75%**. 같은 주석 설정의 **증명 성공률은 15% / 15%**. 5–6쪽, 표 1. |
| **Isabelle/HOL**. Wu 외, NeurIPS, 2022. [Autoformalization with Large Language Models](https://proceedings.neurips.cc/paper_files/paper/2022/file/d0c6bc641a56bebee9d985b937307367-Paper-Conference.pdf#page=6) | 영어 수학 문제 → Codex가 Isabelle/HOL 정리문 생성. 사람이 정리문을 채점했다. | MATH의 대수·정수론·중급대수 각 50건에서 **완전히 맞는 정리문 38/150, 25.3%**. 6쪽 표 2. |
| **Coq**. Cunningham·Bunescu·Juedes, MathNLP, 2022. [Towards Autoformalization of Mathematics and Code Correctness: Experiments with Elementary Proofs](https://aclanthology.org/2022.mathnlp-1.4.pdf#page=6) | 통제된 영어·LaTeX 정리와 증명 → 지도학습한 Universal Transformer → Coq. | 합성 COMPOSITES 자료, 길이 매개변수 `n=2`. **출력열 완전일치 76.7%**, **정리문 일치와 Coq 증명 통과를 함께 요구한 점수 97.6%**. 6쪽 표 1. |
| **Lean 4에서 정답 정리와 비교**. Poiroux 외, EMNLP, 2025. [Reliable Evaluation and Benchmarks for Statement Autoformalization](https://aclanthology.org/2025.emnlp-main.907.pdf#page=4) | 생성한 정리와 참조 정리가 서로를 함의하는지 증명을 시도한다. 사람 판정과 비교한다. | ProofNetVerif에서 동치 검사기 BEq+의 **정밀도 98.0%, 재현율 48.3%**. 의미가 맞아도 제한된 증명 탐색으로 놓치는 사례가 있다. 4쪽 표 1. |

프로젝트에서 `bv_decide`가 통과했다는 것은 **입력한 형식 전제에서 입력한 결론이 성립한다**는 증거입니다. “지현이 오려면 수빈이 와야 한다”를 코드가 반대로 옮겼는지는 별도의 질문입니다. 다행히 이 프로젝트의 유한 명제식에서는 정답식과 생성식이 달라지는 참석 조합을 직접 찾을 수 있습니다.

## 2장. 조건문 번역과 조건문 완성

`S`를 수빈의 MT 참석, `J`를 지현의 MT 참석으로 두면, 조건 방향을 가장 쉽게 확인하는 방법은 **그 문장이 금지하는 참석 조합**을 쓰는 것입니다.

| 통제 문장 | 식 | 문장이 금지하는 조합 |
|---|---|---|
| 수빈이 오면 지현이 온다. `J if S` | `S → J` | 수빈은 오고 지현은 안 온다. |
| 수빈이 올 때만 지현이 온다. `J only if S` | `J → S` | 지현은 오고 수빈은 안 온다. |
| 수빈이 오면 지현이 오고, 지현이 오면 수빈이 온다. | `S ↔ J` | 둘 중 한 명만 온다. |
| 수빈이 안 오면 지현이 온다. | `¬S → J` | 둘 다 안 온다. |
| 수빈이 오면 지현이 안 온다. | `S → ¬J` | 둘 다 온다. |

**조건문 완성**은 `A면 B`를 듣고 문맥상 `A가 아니면 B도 아니다`까지 받아들이는 현상입니다. 이 추가 해석을 채택하면 고전 명제논리에서 `A ↔ B`가 됩니다. 예를 들어 “수빈이 가면 나도 가. 수빈이가 안 가도 교수님이 부르면 갈 거야”는 자연스러운 발화입니다. 첫 문장에서 역방향을 자동 생성하면 두 번째 가능성을 잃습니다. 따라서 **양방향의 발화 근거가 있을 때만 `↔`를 기록한다**는 현재 정책에는 언어학적 근거가 있습니다. 두 방향이 서로 다른 메시지에서 왔다면 각 메시지의 출처와 활성 상태도 보존해야 합니다. [Geis·Zwicky, *On Invited Inferences*, Linguistic Inquiry, 1971, 저자 공개본](https://linguistics.osu.edu/sites/default/files/workingpapers/osu_wpl_08.pdf#page=167) · [Grusdt·Liu·Franke, *Testing the influence of QUDs on the occurrence of Conditional Perfection*, Experiments in Linguistic Meaning, 2023](https://journals.linguisticsociety.org/proceedings/index.php/ELM/article/download/5413/5084/10878)

**LLM이 조건문을 얼마나 맞혔는지 직접 잰 연구**로는 Brunello 외의 실험이 가장 가깝습니다. 영어 Tarski’s World 208문장에 기호 어휘와 문법을 고정해 주고, 첫 출력을 정답 1차 논리식과 Z3로 비교했습니다. 오른쪽 두 열은 해당 표현이 들어간 **문장 전체의 동치율**입니다. [Brunello 외, *Evaluating LLMs Capabilities at Natural Language to Logic Translation: A Preliminary Investigation*, OVERLAY, 2024, 5쪽 표 4·6쪽 표 7](https://ceur-ws.org/Vol-3904/paper13.pdf#page=6)

| 모델 | 전체 문장 | `only if` 포함 | `if and only if` 포함 |
|---|---:|---:|---:|
| Llama 3.1 8B | 87.50% | 88.89% | 60.00% |
| Gemma 2 9B | 87.98% | 100.00% | 80.00% |

이 표로부터 Llama가 `only if` 문장의 11.11%에서 틀렸다고는 할 수 있습니다. **그 전부가 화살표를 뒤집은 오류라는 수치는 논문에 없습니다.** 별도로 Steffes·Sasdelli는 부정된 조건문이 나오는 영어 대화 4개를 만들었습니다. 저자의 정답표와 출력표를 대조하면 GPT-5는 단순 프롬프트에서 **2/4**, 자세한 프롬프트에서 **3/4**를 맞혔습니다. 실제 오답 중에는 의도한 `P → ¬Q`를 `¬(P → Q)`로 쓴 사례가 있습니다. 이는 부정의 위치를 바꾸는 것만으로 뜻이 달라지는 사례입니다. [Steffes·Sasdelli, *Catch the Platypus! Negated Conditionals as a Challenge for Machine Translation from Natural Language into Logical Formalisms Using Large Language Models*, Journal of Computational Law and Legal Technology, 2026, 4쪽 표 1–3](https://ojs.bonviewpress.com/index.php/JCLLT/article/download/9092/1908/47757#page=4)

## 3장. 이 프로젝트에 맞는 방법과 비교 실험

### 3.1 JSON에서 두 출력을 함께 만들기

**권장 경로는 `검사한 JSON → 공통 AST → 한국어 문장과 논리식`입니다.** 현재 설계처럼 문장과 식을 나란히 만들면 됩니다. 이미 생성한 한국어 문장을 다시 LLM에 읽혀 식으로 바꾸면 같은 조건 방향을 두 번 결정하게 됩니다.

| JSON에 담긴 뜻 | 코드가 만들 구조 | 확인할 경계 사례 |
|---|---|---|
| 누가 어느 행사에 참석 | `(person_id, event_id)`마다 부울 원자 하나 | 참석이라는 관계의 종류는 하나다. 수빈의 MT 참석과 수빈의 종강 모임 참석은 서로 다른 원자다. |
| 조건 `C`, 본문 `B`, 조건 종류 | `~면`은 `C → B`, `~때만`은 `B → C`, 명시적 양방향은 `C ↔ B` | `C`가 복합식이면 묶음 전체를 옮긴다. “둘 다 올 때만 내가 간다”는 `나 → (A ∧ B)`다. |
| 모두·하나라도·불참 | `And(…)`, `Or(…)`, 해당 원자나 묶음에 `Not(…)` | `¬(A ∧ B)`와 `¬A ∧ ¬B`를 구별한다. 응답하지 않은 사람의 참석값은 미정으로 둔다. |
| 인원 수 비교 | 정해진 집합 `G`에서 `Σ[사람 i가 행사 e에 참석] ≥ k` 등으로 출력 | `2명 이상`과 `2명 초과`는 정확히 2명일 때 갈린다. 집합의 인물 ID를 중복 제거하고 화자 포함 여부를 명시한다. |
| 질문·의향·전언 | 질문은 질의로, 채택한 의향은 전제로, 전언은 출처가 붙은 선택 전제로 저장 | 전언을 끄면 그 전제만 뺀다. 반대 사실을 추가하지 않는다. 전달자와 원출처를 별도 칸에 둔다. |

제공한 대화에서는 수빈·지현·준호·교수님의 MT 참석을 각각 `S, J, H, P`라 두면 다음과 같습니다. **조교가 전달자라는 사실과 교수님이 참석 판단의 대상이라는 사실은 서로 다른 칸**에 들어갑니다.

| 근거 발화 | 3단계 출력 |
|---|---|
| 민수 “이번 주 금요일 MT 갈 사람?” | 질문. 민수 참석 전제 없음. |
| 지현 “수빈이 가면 나도 감” | `S → J` |
| 수빈 “교수님 안 오시면 ㄱㄱ” | `¬P → S` |
| 준호 “지현이랑 수빈이 둘 다 가면 나도” | `(J ∧ S) → H` |
| 조교 “교수님 이번엔 못 오신대요” | 전언을 켰을 때만 `¬P`. 이 문장만으로 최초 정보 제공자는 특정되지 않는다. |

위 식은 참석 조합을 열거해 확인했습니다. 전언을 켜면 `S, J, H`가 모두 참입니다. 끄면 `P=참, S=J=H=거짓`도 전제를 모두 만족합니다. 이 한 조합이 **전언을 껐을 때 세 학생의 참석을 확정하면 안 되는 이유**를 보여 줍니다.

### 3.2 LLM을 쓸 자리와 평가 설계

**형식이 완성된 JSON에는 규칙으로 충분합니다.** LLM의 가치는 “지현만 가면 나도 갈 수도”, “둘 중 걔가 가면”처럼 조건의 의미나 지시 대상이 아직 결정되지 않은 원문에 있습니다. 이때 모델에는 후보 슬롯, 근거 메시지, 또는 `미결정`을 반환하게 하고, 채택한 슬롯만 같은 코드에 넣는 편이 좋습니다. 필수 칸 누락이나 존재하지 않는 ID는 코드로 바로 검출할 수 있습니다.

| 비교군 | 같은 시험 자료로 할 일 | 답할 수 있는 질문 |
|---|---|---|
| **A. 사람이 확정한 JSON → 규칙** | 원문을 보고 별도로 만든 정답식·진리표와 비교 | 3단계 코드 자체가 방향, 부정, 묶음, 인원 수를 정확히 보존하는가 |
| **B. 통제 한국어 → LLM이 식 직접 출력** | 고정된 사람·행사 ID와 허용 연산자를 제공 | 형식이 정해진 문장에도 LLM 번역 오류가 얼마나 생기는가 |
| **C. 같은 통제 한국어 → LLM이 JSON/AST 출력 → 규칙** | B와 모델·문장·예시 수를 맞추고 출력 방식만 바꾼다 | 중간 표현으로 구문 오류와 의미 오류가 각각 얼마나 달라지는가 |
| **D. 실제 대화 → 현재 1·2단계 → 규칙** | 같은 대화에서 사람이 작성한 JSON 결과 A와 대조한다. 규칙 밖 발화를 LLM으로 복구한 경우도 표시한다 | 오류가 원문 해석에서 생겼는지, 3단계 출력에서 생겼는지, 보류한 발화가 얼마나 되는가 |

우선순위가 높은 측정은 다음 세 가지입니다.

1. **문장 단위 의미 동치율을 주지표로 둡니다.** 같은 사람·행사 ID 아래 정답식 `G`와 생성식 `F`가 모든 참석 조합에서 같으면 1점입니다. 다르면 `F XOR G`가 참인 조합 하나를 오답 근거로 남깁니다. 인원 수 조건도 같은 명단을 사용합니다. 수빈과 지현을 서로 바꾸어 가장 잘 맞는 대응을 찾으면 방향 오류가 가려지므로 ID는 고정합니다.
2. **최소 대조쌍으로 원인별 오류를 셉니다.** `~면/때만/명시적 양방향`, `모두/하나라도`, `조건 부정/본문 부정`, `이상/초과`, `전언 켬/끔`에서 한 요소만 바꿉니다. 예를 들어 `때만`을 틀린 건수 안에서도 **방향 역전**, **불필요한 ↔ 추가**, **다른 오류**를 따로 셉니다. 시험용 대화와 문형 변형은 프롬프트 예시에서 분리합니다.
3. **보류·수정의 분모를 공개합니다.** 전체 중 의미 정답률, 전체 중 자동 처리율, 자동 처리분 중 의미 정답률, 첫 출력과 수정 후의 구문 통과율을 함께 냅니다. 정답식은 생성 코드를 재사용해 만들지 말고, 두 사람이 원문을 보고 독립적으로 적은 뒤 불일치를 조정하는 것이 좋습니다. 영어 자료에서도 사람이 재검토한 FOLIO 검증부의 고유 문장 **117/275**, MALLS 시험부 첫 100문장 중 **42/100**에서 기존 정답식 오류가 보고됐습니다. [Brunello 외, *Fixing FOLIO and MALLS: Verified Annotations and an LLM-assisted Framework to Focus Human Relabeling*, EMNLP, 2026, 3쪽 표 1](https://aclanthology.org/2026.emnlp-main.576.pdf#page=3)

**역번역은 사람 검토 화면에 특히 쓸 만합니다.** 실제 생성된 AST에서 “지현이 참석하면 수빈이 참석한다”를 출력하고 바로 옆에 원메시지를 보여 주면 `때만`의 방향을 읽어볼 수 있습니다. 정답식이 있는 시험에서는 진리표가 최종 판정을 맡고, 정답식이 없는 실제 대화에서는 사람이 원문과 역번역을 대조하면 됩니다. 이 역할 구분은 VeriTrans가 보고한 텍스트 유사도와 LeanReasoner가 사용한 사람의 의미 판정을 함께 활용하는 방법입니다. [Xuan Liu 외, AIware 2026, 5쪽](https://arxiv.org/pdf/2604.10341#page=5) · [Jiang 외, NAACL 2024, 5–6쪽](https://aclanthology.org/2024.naacl-long.416.pdf#page=5)

## 4장. 한국어 문장과 논리 표현 연구

한국어에서 직접 확인한 가장 가까운 사례는 **한국어 문장을 개념그래프로 바꾼 연구**, **양화·부정의 범위를 형식화한 연구**, **한국어 질의를 불린 검색식으로 바꾼 구현**입니다. 각각 출력과 평가 대상이 다릅니다.

| 연구와 출처 | 한국어 입력과 실제 출력 | 원문 확인 범위 |
|---|---|---|
| 송준용, KAIST 전산학과 석사논문, 1987. [명제어로 표현된 한국어 문장의 개념분석에 관한 연구](https://library.kaist.ac.kr/search/detail/view.do?bibCtrlNo=65673&flag=t) | 술어·명사·시제·접속 표현을 담은 중간 표현인 ‘명제어’를 입력받아 개념 구조를 분석한다. 제목의 ‘명제어’는 오늘날의 부울 명제식보다 넓다. | KAIST 서지·초록 확인. **본문 못 엶.** |
| 양기철·최기선, AAAI Fall Symposium, 1996. [Construction of a Knowledge Base by Using Korean Text](https://cdn.aaai.org/Symposia/Fall/1996/FS-96-04/FS96-04-014.pdf#page=2) | 한국어 문장 → 의존문법 분석 → 문장별 개념그래프 → 지식베이스. 그래프를 1차 논리식으로 해석하는 대응도 예시한다. | **본문 확인.** 한국어 문장을 기계용 의미 표현으로 바꾼 직접 선례다. §2. |
| 이병희·권오석, 정보처리학회논문지 B, 2001. [한국어 보조동사의 개념그래프적 기술 방안](https://ktccs.kips.or.kr/digital-library/manuscript/file/12319/B-2001-8-4-373.pdf#page=1) | 한국어 보조동사의 의미를 KIF로 기술하고, 보조동사가 들어간 문장을 개념그래프로 바꾸는 C++ 프로그램을 구현했다. | **본문 확인.** ‘갈 수 있다’와 같은 표현을 단순 참석 단언과 구별할 때 참고할 수 있다. §4. |
| 김종복, 『언어학』 14(2), 2006. [Minimal Recursion Semantics: An Application into Korean](https://www.academia.edu/17685419/Minimal_Recursion_Semantics_An_Application_into_Korean) | 한국어 문장 → MRS. ‘모든 학생들이 사과를 먹지 않았다’에서 ‘모든’과 ‘않다’ 중 어느 것이 넓은 범위를 갖는지에 따라 두 읽기를 제시한다. | **본문 확인.** 부정을 붙일 위치를 JSON에 명시해야 하는 직접적인 한국어 사례다. 예문 (11)–(12). |
| 송도규, 『언어과학』 13(1), 2006. [한국어 양화표현의 형식화와 온톨로지 변환](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART000993595) · 『한국어 의미학』 19, 2006. [한국어 부정표현의 형식화와 온톨로지 변환](https://journal.kci.go.kr/semantics/archive/articleView?artiId=ART001007916) | 전칭·존재 양화, 부정을 술어·양화논리로 형식화하고 OWL 온톨로지 표현에 대응시킨다. | 서지·초록 확인. 두 편 모두 **본문 못 엶.** 번역 정확도 수치는 인용하지 않았다. |
| 홍문표·김창현, PACLIC 22, 2008. [Controlled Korean for Korean-English MT](https://aclanthology.org/Y08-1040.pdf) | 한국어 특허 문장의 작성 방식을 제한해 한영 기계번역을 돕는다. 출력은 영어다. | **본문 확인.** 통제 한국어의 설계 선례로 쓸 수 있다. §2. |
| 염재일, 『어학연구』 49(1), 2013. [‘-어야’의 의미와 서법](https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART001762528) · 양정석, 『언어와언어학』 89, 2020. [한국어 ‘-으면’ 조건문의 양상 이론적 기술](https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART002618183) | 각각 `-어야`의 의미·화용과 `-으면`의 양상적 해석을 분석한다. 프로젝트가 허용하는 통제 문형의 범위를 명시할 근거다. | 서지·초록 확인. 두 편 모두 **본문 못 엶.** |
| 이대홍·유한석·박상원, 정보처리학회논문지 소프트웨어 및 데이터 공학 9(6), 2020. [자연어의 논리식으로의 변환을 이용한 고급검색 및 이를 활용한 히스토리 검색](https://ktsde.kips.or.kr/digital-library/manuscript/file/23580/03-20M-05-001E-%EC%9D%B4%EB%8C%80%ED%99%8D_195-204.pdf#page=3) | 한국어 질의 → 형태소 분석·규칙 → 포함·제외·선택 조건이 붙은 불린 검색식. LLM 없음. | **본문 확인.** 예를 들어 질의 1에서 상위 60개 검색 결과 중 요구에 맞는 비율이 일반 검색 **31%**, 변환 후 **80%**였다. 측정 대상은 검색 결과 적합도다. 인쇄 201–202쪽, 그림 8. |

이미 조사한 김군오의 카카오톡 연구는 **참석 발화를 전제로 채택한 뒤 대화 참여자들의 믿음을 어떻게 표현·추론할지**를 설명하는 인접 연구로 연결할 수 있습니다. 3단계의 한국어 문장별 번역 성공률을 인용하려면 별도의 평가 자료가 필요합니다. [김군오, 「소셜 네트워크에서 공동믿음의 형성과 추론: 카카오톡 채팅방 중심으로」, 한국지능시스템학회 논문지, 2017](https://doi.org/10.5391/JKIIS.2017.27.1.007)

## 5장. 확인 못 한 것

| 항목 | 확인 결과 |
|---|---|
| **Lee·Choi·Lee 1996의 ‘한국어 형식 언어’** | 저자 표기와 연도만으로 일치하는 제목·학회·URL을 식별하지 못했다. **원문 못 엶.** 4장의 1996년 AAAI 논문은 저자가 **양기철·최기선 두 명**이므로 별도 문헌으로 기록했다. |
| **한국어 `~면`·`~때만`의 방향 역전율** | 두 문형을 최소 대조쌍으로 주고 **방향만 뒤집은 오류**를 따로 집계한 한국어 LLM 번역 실험은 확인하지 못했다. 2장의 영어 `only if` 수치를 한국어 오류율로 옮길 근거도 찾지 못했다. |
| **이 프로젝트와 같은 조건의 공개 벤치마크** | 한국어 다자 채팅, 참석 관계 하나, 인원 수 비교, 선택 가능한 전언, 문장별 정답식을 모두 갖춘 공개 평가셋은 확인하지 못했다. 4장은 원문이나 서지를 확인한 범위다. |
| **현재 코드의 일반 정확도** | 12월 4일의 대화 4개와 `bv_decide` 통과는 사용자가 보고한 구현 결과다. 위에서는 제공된 예시 한 개의 식과 참석 조합을 확인했다. 네 사례 전체의 원문·정답 JSON·생성식을 독립 대조한 측정치는 없다. |

기말 보고서에서 가장 설득력 있는 자체 결과는 **“사람이 확정한 JSON에서 생성한 식의 동치 정답 건수 / 전체 건수”**와 **“실제 대화에서 출발했을 때의 같은 수치”**입니다. 두 수치가 있으면 규칙으로 충분했던 범위와 LLM의 해석이 더 필요했던 발화를 구체적으로 설명할 수 있습니다.