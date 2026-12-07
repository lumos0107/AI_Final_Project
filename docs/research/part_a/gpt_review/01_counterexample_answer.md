## 1. 주장별 결론

| 주장 | 판정 | 발표에 쓸 수 있는 수정 문장 | 근거 연구 |
|---|---|---|---|
| 1) 다섯 요소를 모두 갖춘 연구는 없다 | **고쳐야 함. 다섯 요소의 동시 충족은 못 찾음.** 영어에서는 네 요소에 대응하는 2024년 연구가 있고, 한국어에서도 세 사람이 나눈 대화를 논리적으로 표상한 연구가 있다. | “2026년 12월 2일까지 조사한 공개 문헌에서, 한국어 3인 이상 메신저의 조건부 발화와 전언 출처를 함께 추출하고 그 전제로 참석 결론을 기계 검증한 연구는 찾지 못했다.” | [Lund·Villadsen 2024](https://orbit.dtu.dk/en/publications/on-verified-automated-reasoning-in-propositional-logic-teaching-s/) · [이동영 2002](https://koreascience.or.kr/article/JAKO200211921495625.pdf) · [송현제·김혜원 2024 공개특허](https://patents.google.com/patent/KR20240050890A/ko) |
| 2-가) 대화의 전언과 직접 발화를 구분해 논리 전제에 남긴 선례를 못 봤다 | **고쳐야 함. 직접 반례가 있다.** Ann이 전달한 Bob의 말에 대해, Ann의 신빙성에 따라 Bob의 말에서 무엇을 추론할 수 있는지가 달라지는 명제식이 있다. | “전달자와 원화자를 구분해 추론하는 선례가 있다. 우리 프로젝트에서는 한국어 단톡의 ‘-대요’ 전언에 전달자·원출처·근거 메시지를 기록하고, 전언 채택 여부에 따라 참석 결론을 비교한다.” | [Lund·Villadsen의 Isabelle 코드](https://hol.compute.dtu.dk/Logic.thy) · [Faller 2019](https://semprag.org/index.php/sp/article/download/sp.12.8/pdf/8979) |
| 2-나) 대화에서 나온 결론을 증명기로 검증한 선례를 못 봤다 | **고쳐야 함. Isabelle/HOL과 Coq 반례가 있다.** 자연어 대화 시스템이 사용자의 발화를 논리형으로 바꾸고 자체 증명기로 답을 구한 연구도 있다. | “대화 퍼즐과 튜터·상담 대화에는 기계 증명 선례가 있다. 한국어 단체 메신저의 참석 결론을 Lean 4로 검증한 사례는 이번 조사에서 찾지 못했다.” | [Lund·Villadsen 2024](https://orbit.dtu.dk/en/publications/on-verified-automated-reasoning-in-propositional-logic-teaching-s/) · [Frings 2022](https://www.cs.ru.nl/bachelors-theses/2022/Kimberley_Frings___1027103___Formalizing_and_proving_knights_and_knaves_puzzles_in_three_valued_logic_in_Coq.pdf) · [Field·Ramsay 2007](https://aclanthology.org/W07-2320/) |
| 3) 한국어를 1차 논리·명제식으로 바꾸는 공개 통제 언어는 없다 | **고쳐야 함.** 한국어 구문을 따르는 제한 언어를 하나의 1차 논리식으로 옮긴다는 1996년 논문이 있다. 그 파서의 현재 공개 배포는 **확인 못 함**. 한국어 KRG는 지금도 공개되어 있다. | “한국어 구문 기반의 1차 논리 입력 언어와 공개 한국어 의미 파서 KRG가 존재한다. 이번 조사에서는 한국어 통제문을 입력하면 1차 논리식·명제식을 직접 출력하는, 현재 내려받을 수 있는 ACE형 파서를 확인하지 못했다.” | [Lee·Choi·Lee 1996, 415쪽](https://citeseerx.ist.psu.edu/document?doi=8a5c6a53400ac258766cbad81b97561922fc1539&repid=rep1&type=pdf) · [KRG 배포 파일](https://github.com/delph-in/grammary/releases/expanded_assets/2026.03.15) |

## 2. 원문에서 확인한 연구

요소 번호는 **① 한국어, ② 한 대화에 3명 이상 참여, ③ 화자별 조건과 직접·전언 출처 보존, ④ 명제식·논리식으로 변환, ⑤ 증명기·풀이기로 결론 검증**이다. ‘③ 일부’는 화자, 조건, 출처 중 실제로 확인된 항목만 뜻한다. 특히 **화자 이름이 입력에 주어지는 것**, **누구의 말을 전했는지 추출하는 것**, **그 말을 전제로 채택하는 것**은 따로 확인했다.

### 가. 다자 대화와 기계 증명

| 연구 | 발표처·연도 | URL | 겹치는 요소 | 우리와 다른 점 | 확인 방법 |
|---|---|---|---|---|---|
| **Simon Tobias Lund·Jørgen Villadsen, _On Verified Automated Reasoning in Propositional Logic: Teaching Sequent Calculus to Computer Science Students_** | *Vietnam Journal of Computer Science* 11(4), 2024. 같은 퍼즐을 다룬 학회판은 ACIIDS 2022 | [저널판](https://orbit.dtu.dk/en/publications/on-verified-automated-reasoning-in-propositional-logic-teaching-s/) · [Isabelle 코드](https://hol.compute.dtu.dk/Logic.thy) · [학회판](https://link.springer.com/chapter/10.1007/978-3-031-21743-2_31) | **②③④⑤에 기능상 대응.** 세 인물의 발화, 전달자·원화자별 신빙성 조건, 명제식, Isabelle 검증 | 영어 가상 대화를 사람이 형식화했다. ③의 조건은 각 인물의 진실성이다. 조건부 참석 약속이나 메시지 번호를 추출하지 않는다. | 저널판 7절의 두 전제와 공개 `Logic.thy`의 `riddle`, 네 개의 `by eval` 결과 대조 |
| **이동영, 「상황정보에 기반한 한국어대화의 전산적 처리와 표상구조의 구축」** | *정보처리학회논문지B* 9(6), 2002 | [학회 원문](https://koreascience.or.kr/article/JAKO200211921495625.pdf) · [RISS](https://www.riss.kr/search/detail/DetailView.do?control_no=7a1ae9abbada0d0db7998d826d417196&p_mat_type=1a0202e37d52c72d) | **①②④**, ③ 일부. 부장·과장·대리 세 사람이 말을 주고받는 예를 처리한다. 발화별 화자·청자·화행과 술어를 담화표상구조에 넣는다. | 화자·청자 식별자가 입력에 주어진다. Prolog의 주된 역할은 표상 구축과 생략 성분 해석이다. 전언 채택에 따른 별도 결론 증명은 확인 못 함. | 표 2, 그림 9·13, 표 4 확인. 별도 실험에서 전처리한 자연발생 라디오 대화 **163발화 중 149개, 91.4%**의 표상을 자동 구축했다. |
| Roxana Szomiu·Adrian Groza, _A Puzzle-Based Dataset for Natural Language Inference_ | 제16회 ConsILR, 2021 | [저자 원문](https://users.utcluj.ro/~agroza/papers/2021/21_consilr_preprint.pdf) | **②④⑤**, ③ 일부. 네 등장인물의 발언을 담은 영어 퍼즐을 문법 규칙으로 1차 논리로 바꾸고 Mace4·Prover9로 함의·모순·미정을 판정한다. | 제한된 문형으로 서술된 퍼즐이다. 화자의 주장과 제3자의 전언을 따로 채택하는 기능은 확인 못 함. | Puzzle 3의 영어 문장, 문법 규칙, 생성한 논리 이론과 정답 검증 절차 확인 |
| Christoph Benzmüller·Sebastian Reiche, _Automating Public Announcement Logic and the Wise Men Puzzle in Isabelle/HOL_ | *Archive of Formal Proofs*, 2021 | [공식 항목](https://isa-afp.org/entries/PAL.html) · [증명 원문](https://www.isa-afp.org/browser_info/current/AFP/PAL/document.pdf) | **②④⑤.** A와 B가 차례로 자신의 흰 점을 알지 못한다고 공개 발언한 뒤, C가 자기 점이 희다는 것을 알게 된다는 정리를 증명한다. | 세 사람의 지식 퍼즐을 공개발표논리로 직접 작성했다. 전언이나 자연어 파싱은 다루지 않는다. | `whitespot-c` 정리와 완료된 `by (smt (verit))` 확인 |
| Kimberley Frings, _Formalizing and Proving Knights and Knaves Puzzles in Three Valued Logic in Coq_ | Radboud University 학사학위논문, 2022 | [대학 원문](https://www.cs.ru.nl/bachelors-theses/2022/Kimberley_Frings___1027103___Formalizing_and_proving_knights_and_knaves_puzzles_in_three_valued_logic_in_Coq.pdf) | **④⑤.** 인물의 발언을 명제 전제로 형식화하고 퍼즐의 해를 Coq로 증명한다. 3.6절에는 **②**에 해당하는 다자 전언 예도 있다. | 3.6절 전언 예 자체는 불완전한 해를 설명하는 사례다. 해당 예까지 Coq 부록에서 증명했다고 셀 근거는 확인 못 함. | 3.2절의 Coq 정리, 3.6절, 부록의 완성된 증명을 구분해 확인 |
| Debora Field·Allan Ramsay, _Deep-reasoning-centred Dialogue_ | ENLG, 2007 | [ACL 서지](https://aclanthology.org/W07-2320/) · [원문](https://aclanthology.org/W07-2320.pdf) | **④⑤**, ③ 일부. 사용자 발화를 논리형으로 바꾸고 누가 무엇을 말했는지 기록한다. 이전 발화와 지식 규칙을 이용해 자체 증명기가 후속 질문의 답을 구한다. | 영어 사용자 한 명과 시스템의 대화다. 범용 증명 보조기 대신 자체 인식논리 증명기를 쓴다. | 발화 분석 결과와 그림 5의 실제 증명 트리 확인 |
| Manooshree Patel 외, _LeanTutor: Towards a Verified AI Mathematical Proof Tutor_ | AAAI, 2026 | [AAAI 원문](https://ojs.aaai.org/index.php/AAAI/article/download/41514/45475) | **④⑤.** 학생이 자연어로 낸 증명 단계를 자동 형식화하고 Lean으로 검사해 피드백을 준다. | 검증 대상은 한 학생의 수학 증명이다. 사람들 사이의 대화에서 합의나 참석 결론을 추출한 실험으로 셀 수 없다. | 그림 1의 학생 입력, 증명 검사기, 피드백 흐름과 평가 자료 확인 |

**가장 직접적인 반례는 Lund·Villadsen이다.** Bob이 외국어로 대답하자 Ann이 “우리 중 기사는 한 명이라고 했어”라고 전하고, Cat은 Ann이 거짓말쟁이라고 말한다. `A`, `B`, `C`가 각각 그 사람이 기사라는 명제일 때, 연구진이 Ann의 전언에서 만든 전제는 `A → (B ↔ one(A,B,C))`이다. Ann을 믿을 수 있어야 그 전언이 Bob에 관한 제약으로 작용한다. Cat의 직접 발언에서는 `C ↔ ¬A`가 나온다. 검증 결과는 **Ann은 거짓말쟁이, Cat은 기사, Bob은 어느 쪽인지 결정 불가**다. 한국어 실채팅, 화자 자신의 행동 조건, 자동 추출까지 엄격히 요구하면 네 요소의 완전 일치 사례는 **못 찾음**이다. [저널판 7절](https://backend.orbit.dtu.dk/ws/portalfiles/portal/380515623/lund-villadsen-2024-on-verified-automated-reasoning-in-propositional-logic-teaching-sequent-calculus-to-computer.pdf) · [실제 검증 코드](https://hol.compute.dtu.dk/Logic.thy)

### 나. 전언의 출처가 표상이나 추론에 남는가

| 연구 | 발표처·연도 | URL | 겹치는 요소 | 우리와 다른 점 | 확인 방법 |
|---|---|---|---|---|---|
| Martina Faller, _The Discourse Commitments of Illocutionary Reportatives_ | *Semantics and Pragmatics* 12, 2019 | [원문](https://semprag.org/index.php/sp/article/download/sp.12.8/pdf/8979) | **④**, ③ 일부. 전언을 현재 발화한 사람과 명제의 진실성에 책임지는 제3자를 형식적으로 구분한다. 청자들이 받아들이면 이후 대화에서 그 내용을 전제할 수 있다. | 쿠스코 케추아어의 형식 의미론이다. 자동 추출기나 실행 가능한 증명기는 제시하지 않는다. | 전언 발화자가 같은 내용을 부정할 수 있는 예와 담화 갱신 규칙 확인 |
| Roser Saurí·James Pustejovsky, _FactBank: A Corpus Annotated with Event Factuality_ | *Language Resources and Evaluation* 43, 2009 | [논문](https://link.springer.com/article/10.1007/s10579-009-9089-9) · [주석 지침](https://catalog.ldc.upenn.edu/docs/LDC2009T23/annotationGuidelines.pdf) | **③ 일부.** 같은 사건도 누구의 관점인지에 따라 사실성 값을 따로 기록한다. 저자가 전달한 다른 사람의 관점처럼 출처를 중첩한다. | 뉴스 말뭉치의 주석이다. 출처별 사실성 값으로 대화 결론을 증명하는 시스템은 아니다. | 지침의 출처 도입 술어, 중첩 출처, 사건별 사실성 부여 절차 확인 |
| Ralf Krestel·Sabine Bergler·René Witte, _Modeling Human Newspaper Readers: The Fuzzy Believer Approach_ | *Natural Language Engineering* 20(2), 2014 | [저자 원문](https://users.encs.concordia.ca/~bergler/publications/KrestelBerglerWitteNLE.pdf) | **③④ 일부.** 보도된 발언에서 출처와 내용을 추출하고 내용을 술어–논항 구조로 바꾼다. 독자의 신뢰 전략에 따라 믿음으로 받아들이거나 기각하는 명제가 달라진다. | 영어 신문과 퍼지 신뢰 모델이다. Lean식 연역 증명과는 검증 대상이 다르다. | 시스템 구조와 믿음 채택·기각 절차 확인 |
| Eunkyul Leah Jo 외, _K-UniMorph: Korean Universal Morphology and its Feature Schema_ | Findings of ACL, 2023 | [논문](https://aclanthology.org/2023.findings-acl.414/) · [원문](https://aclanthology.org/2023.findings-acl.414.pdf) | **①**, ③ 일부. 형태 분석된 세종 말뭉치의 종결어미 `대·내·래`를 전언 자질 `HRSY`에 대응시킨다. | **전언 형태를 자동 처리한 선례**다. 누가 원래 말했는지 식별하거나 전언을 논리 전제로 채택하는 평가는 없다. | 원문 6614쪽의 *Evidentiality* 설명과 자질 표 확인 |
| 박명관, _The Reporting of Embedded Clause Types in Korean: A Reduced Reported Speech Analysis_ | *언어* 51(2), 2026 | [KCI](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART003351075) | **①**, ③④ 일부. 한국어 축약 전언형이 ‘누군가가 S라고 말했다’는 뜻을 더하며 논리형에 발화 술어 `하-`가 남는다고 분석한다. | 언어학의 논리형 분석이다. 원화자 이름을 복원하거나 증명기에 넣는 프로그램은 제시하지 않는다. | KCI 저자 초록에서 표면 축약과 논리형의 발화 술어를 확인 |
| Sarah Hye-yeon Lee·Elsi Kaiser, _Consequences of Evidential Marking on the Interpretation of Subjective Predicates: Experimental Data from Korean_ | *Proceedings of Sinn und Bedeutung 25*, 2021 | [원문](https://ojs.ub.uni-konstanz.de/sub/index.php/sub/article/download/953/877/) | **①**, ③ 일부. 한국어 `-더-`의 직접 경험, `-대`의 전언, 추론 표지가 해석에 미치는 영향을 구분해 실험했다. | 사람의 해석 실험이다. 단톡에서 `-더라`의 경험자와 `-대요`의 원출처를 함께 자동 복원한 평가는 **못 찾음**이다. | 실험 조건과 참여자 판단 과제 확인 |

출처를 **코드의 어느 자리에 넣는지**까지 보려면 오클랜드대의 2001년 Prolog 강의자료도 직접적인 기술 선례다. `says(b,says(a,isa(a,knave)))`에는 전달자 B와 원화자 A가 각각 남는다. B를 신뢰하는 후보 해에서는 안쪽 발언을 처리하고, B가 거짓말쟁이인 후보 해에서는 그 전언을 건너뛴다. 영어 가상 대화를 사람이 입력한 교육 자료이며, 학술논문 건수에서는 제외했다. [University of Auckland, CS360 Lecture 12, 17–22쪽](https://www.cs.auckland.ac.nz/courses/compsci367s2c/resources/prologLectures/L12-NegationContdKnightsAndKnaves.pdf)

프로젝트 예문에서도 이 구별이 중요하다. 민지가 “교수님 이번엔 못 오신대요”라고 썼다면 **메시지 작성자는 민지, 불참할 것으로 언급된 사람은 교수, 원래 말한 사람은 미상**일 수 있다. 이 전언만이 교수 불참의 근거이고 다른 전제가 `교수 불참 → 수빈 참석`이라면, 전언 채택 시 수빈 참석을 증명할 수 있고 전언 제외 시에는 수빈의 참석 여부가 미정으로 남는다. 이 두 실행을 같은 근거 메시지까지 추적해 비교하는 것이 발표에서 구체적으로 설명할 수 있는 차이다.

### 다. 한국어 메신저·일정 대화에서 실제로 측정한 것

| 연구 | 발표처·연도 | URL | 겹치는 요소 | 우리와 다른 점 | 확인 방법 |
|---|---|---|---|---|---|
| 김혜원·송현제, 「CANINE 모델을 활용한 온라인 대화에서 시간일정 추출」 | 한국정보과학회 한국컴퓨터종합학술대회, 2022 | [DBpia](https://www.dbpia.co.kr/journal/articleDetail?nodeId=NODE11113378) | **①**, ③ 일부. 온라인 대화에서 일정 관련 시간 정보를 추출한다. | CANINE을 사용했다. 이 학회 논문의 공개 미리보기만으로는 참여 인원과 정확도 수치를 **확인 못 함**. | 학회 서지·초록·쪽수 494–496 확인 |
| 송현제·김혜원, 「다수 온라인 대화자의 시간 일정 스케줄링 시스템 및 그 방법」 | 대한민국 공개특허 KR20240050890A, 2024 | [공개 명세서](https://patents.google.com/patent/KR20240050890A/ko) | **①②**, ③ 일부. **네 명**의 한국어 메신저 대화에서 사람별 시간 표현과 가능 여부를 추출하고 모두 가능한 시간을 찾는다. | ISO-8601 시간으로 정규화해 공통 시간을 구한다. 다른 사람의 참석을 조건으로 한 약속, 전언 원출처, 명제 증명은 확인 못 함. 특허의 예시는 정확도 평가와도 구별된다. | 도 3의 P1–P4, 처리 단계, 청구항 확인 |
| Hyungtak Choi 외, _KILDST: Effective Knowledge-Integrated Learning for Dialogue State Tracking using Gazetteer and Speaker Information_ | ICON, 2022 | [ACL 서지](https://aclanthology.org/2022.icon-main.8/) · [원문](https://aclanthology.org/2022.icon-main.8.pdf) | **①**, ③ 일부. 실제 사용자가 약속을 잡는 한국어 채팅에서 화자 정보와 함께 날짜·시간·장소를 추출한다. 10K 데이터셋에서 **모든 슬롯 동시 정답률 77.80%, 슬롯 F1 93.61%**. | 두 사용자 A·B의 화자 ID는 **입력**이다. BERT 계열 모델로 약속의 세부 정보를 추적하며, 화자 추출 정확도나 조건부 참석 약속의 정확도를 잰 값은 아니다. | 표 1의 최종 KILDST 행, 데이터 수집 절, 부록의 대화 예 확인 |
| 최재웅·이요한·황금하, 「대규모 생성형 언어 모델의 한국어 대화 상태 추적 성능 평가」 | 한글 및 한국어 정보처리 학술대회(HCLT), 2024 | [ETRI 서지](https://ksp.etri.re.kr/ksp/article/read?id=70209) · [학회 원문](https://koreascience.or.kr/article/CFKO202404272001653.pdf) | **①**, ③ 일부. 생성형 LLM이 한국어 식당 예약 대화에서 요구 조건을 추출한다. 5-shot Llama 3.1 8B의 **예약 인원 수 F1은 0.9683, 주차 조건 F1은 0.3990**이다. | 사용자–시스템 대화다. ‘인원 수’는 예약할 좌석 수이고, 단톡에서 참석을 약속한 사람의 신원을 맞히는 과제와 다르다. | 표 3에서 동일 모델의 두 슬롯 수치를 대조 |
| Heechan Lee 외, _TIDES: A Longitudinal Bilingual Dataset for Modeling Multi-Party Social Dynamics_ | COLM, 2026 | [연구팀 사이트](https://tides.cstlab.org/) · [논문](https://arxiv.org/abs/2608.01724) | **①②.** 3–5명으로 된 실제 대학생 12팀 중 7팀이 한국어 팀이고, 11팀의 채팅 기록이 있다. 다음 화자 예측에서 미세조정한 Gemma가 **64.53%**, bigram 기준선이 **50.75%**였다. | 이 수치는 **회의의 다음 화자 예측** 결과다. 모델링 시 한국어 회의 전사는 영어로 번역했다. 한국어 채팅에서 현재 화자·약속·조건을 뽑은 성적은 아니다. | 연구팀의 채팅 자료 설명, 원문 전처리 절과 실험 표 1 대조 |

따라서 **한국어 생성형 LLM의 요구 조건 추출 평가**, **한국어 약속 채팅의 일정 추출 평가**, **한국어가 포함된 실제 다자 대화의 화자 예측 평가**는 각각 있다. **한국어 3인 이상 메신저에서 LLM이 ‘누가, 누구의 참석을 조건으로, 무엇을 약속했는지’를 추출하고 세 항목의 정확도를 함께 보고한 연구는 못 찾음**이다.

## 3. 한국어에서 논리식으로 가는 공개 도구

### 가. KRG와 그 밖의 파서

| 연구 | 발표처·연도 | URL | 겹치는 요소 | 우리와 다른 점 | 확인 방법 |
|---|---|---|---|---|---|
| **Sang-goo Lee·Dong-Hoon Choi·Sang-Ho Lee, _A Logic Database System with Extended Functionality_** | IEEE COMPSAC, 1996 | [원문](https://citeseerx.ist.psu.edu/document?doi=8a5c6a53400ac258766cbad81b97561922fc1539&repid=rep1&type=pdf) · [서울대 서지](https://snu.elsevierpure.com/en/publications/logic-database-system-with-extended-functionality/) | **①④.** 한국어 구문을 따른 형식 사용자 언어를 개발했고, 적법한 문장은 논리적으로 동치인 표현을 제외하면 **하나의 1차 논리식**으로 번역된다고 명시했다. | 논리 데이터베이스의 규칙·질의용 제한 언어다. 현재 받을 수 있는 원래 파서 소스나 실행파일은 **확인 못 함**. | 415쪽 *User Interface* 설명과 서울대의 COMPSAC 서지 대조 |
| **Jong-Bok Kim·Jaehyung Yang·Sanghoun Song·Francis Bond, _Deep Processing of Korean and the Development of the Korean Resource Grammar_** | *Linguistic Research* 28(3), 2011. 배포 현황은 LREC 2026에서도 확인 | [원문](https://bond-lab.github.io/static/pdf/2011-lr-krg2.pdf) · [소스](https://github.com/bond-lab/krg) · [버전별 파일](https://github.com/delph-in/grammary/releases/expanded_assets/2026.03.15) | **①**, ④ 일부. 한국어 HPSG 문법으로 문장을 분석하고 **MRS**를 출력한다. **소스와 컴파일된 문법 모두 공개**되어 있다. | MRS는 술어와 논항을 담되 양화사의 작용 범위 등을 미정으로 남길 수 있다. 문장마다 하나로 확정한 1차 논리식을 내는 ACE형 통제 언어로 세기 어렵다. | 논문의 MRS 설명, 실제 `krg.tdl`, 2026년 배포의 두 파일명·크기·업로드 상태 확인 |
| Jiangming Liu·Shay B. Cohen·Mirella Lapata·Johan Bos, _Universal Discourse Representation Structure Parsing_ | *Computational Linguistics* 47(2), 2021 | [논문](https://aclanthology.org/2021.cl-2.15/) · [원문 표 7](https://aclanthology.org/2021.cl-2.15.pdf) | **①④.** 한국어를 포함해 문장을 형식적 담화표상인 UDRS로 바꾸는 파서를 실험했다. 표 7에 한국어 결과가 별도로 있다. | 번역으로 구축한 자료를 이용한 학습형 파서다. 출력은 UDRS이며, 한국어용 완성 모델을 현재 받을 수 있는 배포처는 **확인 못 함**. | 출력 정의, 다언어 학습 방법, 표 7의 Korean 행 확인 |
| 이대홍·유한석·박상원, 「자연어의 논리식으로의 변환을 이용한 고급검색 및 이를 활용한 히스토리 검색」 | *정보처리학회논문지 소프트웨어 및 데이터 공학* 9(6), 2020 | [학회 원문](https://ktsde.kips.or.kr/digital-library/manuscript/file/23580/03-20M-05-001E-%EC%9D%B4%EB%8C%80%ED%99%8D_195-204.pdf) | **①④**, 검색 도메인 한정. 한국어 ‘A 또는 B’, ‘A 제외’를 OR·NOT 등에 대응시켜 불리언 검색식을 생성한다. | 검색 키워드를 결합하는 논리식이다. 사건·화자·조건명제를 다루는 파서의 공개 배포는 **확인 못 함**. | 3.2절의 한국어 변환 규칙과 H 브라우저 예 확인 |

**KRG는 현재 받을 수 있다.** 2026년 3월 15일자 DELPH-IN 배포에서 `KRG_2011.06.29.dat.xz`와 `KRG_2011.06.29.db.xz`를 확인했다. GitHub 배포 API에서 두 파일 모두 `uploaded`이고, 소스 저장소의 문법 파일 내용도 열렸다. 압축 파일을 내려받아 한국어 예문을 직접 실행하는 검증까지는 하지 않았다. 이 배포의 **ACE**는 DELPH-IN 문법 처리기의 이름이다. 별도 프로젝트인 **Attempto Controlled English**의 다국어판 `ACE-in-GF`도 확인했으며, 공개 빌드 언어 목록에는 한국어가 없다. [DELPH-IN 배포 파일](https://github.com/delph-in/grammary/releases/expanded_assets/2026.03.15) · [LREC 2026 배포 논문](https://aclanthology.org/2026.lrec-1.922/) · [Attempto 빌드 언어 목록](https://raw.githubusercontent.com/Attempto/ACE-in-GF/master/Makefile)

### 나. 질문에 지정한 한국어 통제 언어 세 가지의 배포 여부

| 연구 | 발표처·연도 | URL | 겹치는 요소 | 실제로 확인한 구현과 차이 | 원래 도구의 현재 공개 배포 |
|---|---|---|---|---|---|
| Munpyo Hong·Chang-Hyun Kim, _Controlled Korean for Korean-English MT_ | PACLIC 22, 2008 | [ACL 원문](https://aclanthology.org/Y08-1040.pdf) | **①** | 논문에 **Controlled Korean Checker**의 규칙 적용과 기계번역 성능 실험이 있다. 목적 출력은 영어 번역이다. | **확인 못 함** |
| Hyun Namgoong·Hong-Gee Kim, _Ontology-Based Controlled Natural Language Editor Using CFG with Lexical Dependency_ | ISWC/ASWC, 2007 | [출판사](https://link.springer.com/chapter/10.1007/978-3-540-76298-0_26) · [저자 공개 원문](https://www.researchgate.net/publication/221466275_Ontology-Based_Controlled_Natural_Language_Editor_Using_CFG_with_Lexical_Dependency) | **①**, ④ 일부 | 5절과 그림 7에 **실제 한국어 병리 보고 편집 화면**이 있다. 단어 선택을 안내하고 완성된 문장을 RDF 트리플로 저장한다. | **확인 못 함** |
| 한혜진·정기현·최경희, 「구조화된 자연어 요구사항으로부터 테스트 케이스 및 스크립트 생성」 | *정보처리학회논문지 소프트웨어 및 데이터 공학* 8(8), 2019 | [KCI](https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART002493044) · [원문](https://koreascience.or.kr/article/JAKO201924752114651.pdf) | **①④**, ⑤ 일부 | 제한 한국어 요구사항의 조건·연산자를 파싱하고 **Yices SMT 풀이기로 테스트 입력값**을 구했다. 그림 7에서 C# 생성기 구현도 확인했다. | 연구진이 만든 **전체 파서·생성기 배포는 확인 못 함**. Yices 사용은 원문에 명시되어 있다. |

## 4. 실제 검색어와 열어 본 사이트

### 가. 검색어

**1) 한국어 대화·일정**　`다자 대화 논리`, `단체 채팅 명제`, `대화 논리식 변환`, `메신저 대화 추론`, `일정 조율 대화 LLM`, `한국어 일정 약속 추출 대규모 생성형 언어모델 팀 대화 회의록 실행 항목 추출`, `한글 및 한국어 정보처리 학술대회 대화 상태 약속 일정`, `상황정보에 기반한 한국어대화의 전산적 처리와 표상구조의 구축`.

**2) 출처·증거성·증명**　`한국어 전언 증거성 자동 분석`, `한국어 간접 인용 발화 출처 자동 추출`, `Korean computational evidentiality annotation tagger automatic -더라`, `"reported speech" dialogue theorem prover`, `"multi-party dialogue" "logic"`, `"formalizing" "knights and knaves" Coq`, `"Deep-reasoning-centred Dialogue" theorem prover`, `Isabelle chat conversation proof Coq dialogue logic natural language meetings`.

**3) 한국어 통제 언어·파서**　`"Korean" "controlled natural language" logic`, `한국어 자연어 일차 술어 논리 변환 공개`, `"Korean Resource Grammar" MRS GitHub`, `Korean Discourse Representation Structure DRS Korean semantic parsing`, `"OntoPath" download editor`, `"A Logic Database System with Extended Functionality" Korean`, `한국어 통제언어 ACE`.

### 나. 사이트와 검색 점검

**1) 대조 검색.** 새 후보를 판정하기 전에 기존 연구 두 편이 실제로 잡히는지 확인했다. `CSP4SDG`는 arXiv 원문, Google Scholar 결과, Semantic Scholar 검색에서 찾았다. 김군오 2017은 ScienceON 상세와 KISTI 원문을 모두 열었다. 이 논문은 ScienceON 서지에는 **‘공통믿음’**, PDF 표지에는 **‘공동믿음’**으로 적혀 있어 두 표기가 검색 재현에 영향을 준다. 두 연구는 위의 신규 반례 건수에 넣지 않았다. [CSP4SDG 원문](https://arxiv.org/abs/2511.06175) · [ScienceON 상세](https://scienceon.kisti.re.kr/srch/selectPORSrchArticle.do?cn=JAKO201718851431024) · [KISTI 원문 표지](https://society.kisti.re.kr/sv/SV_svpsbs03V.do?cn1=JAKO201718851431024&method=download)

**2) 열어 본 사이트.** 국외에서는 arXiv, ACL Anthology, AAAI, Semantic Scholar, Google Scholar, Springer, *Semantics and Pragmatics*, LDC, Archive of Formal Proofs, DTU·Radboud·Auckland 대학 저장소, DELPH-IN·GitHub를 확인했다. 국내에서는 KCI, DBpia, RISS, ScienceON, KoreaScience, 한국정보과학회 한국컴퓨터종합학술대회 논문집, 한국정보처리학회 학술지·학술대회 자료, HCLT 학술대회 논문집, ETRI 지식공유플랫폼, 대학 dCollection을 열었다. [HCLT 2024 논문집](https://koreascience.or.kr/journal/OOGHAK/y2024m10a.page) · [ETRI 서지](https://ksp.etri.re.kr/ksp/article/read?id=70209) · [한국정보과학회 학회 논문](https://www.dbpia.co.kr/journal/articleDetail?nodeId=NODE11113378)

**3) 접근 제한.** DBpia의 CANINE 논문은 공개 미리보기 범위까지만 확인했다. Google Scholar는 일부 요청에서 오류를 냈고, 다른 접근 경로에서 실제 결과 제목을 확인했다. ScienceON 일부 상세 페이지는 로그인 화면을 반환해 KoreaScience 원문으로 대조했다. GitHub 압축 파일은 웹 도구에서 직접 열리지 않아 공식 배포 목록·API·소스 파일로 확인했다. 따라서 위의 **‘못 찾음’은 검색 결과가 0건이라는 뜻이 아니라, 열람한 자료에서 해당 요건을 충족하는 사례를 확인하지 못했다는 뜻**이다.
