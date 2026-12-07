# GPT 조사 결과 (12/2, 원문 그대로)

> 같은 프롬프트(`00_research_prompt.md`)로 GPT(Codex, Firecrawl 조사 스킬 사용)에 맡긴 결과를 lumos0107이 채팅에 붙여 준 것입니다. 앞부분의 도구 실행 기록(검색·스크랩 호출 목록과 중간 안내 문장)은 빼고 최종 답만 그대로 옮겼습니다.

## 1. 단계별 결론

**추천 구성은 ‘LLM의 문맥 복원 → 근거가 붙은 통제된 한국어 문장·슬롯 → 코드의 결정적 논리식 변환’입니다.** 2주 프로젝트에서는 범용 한국어→1차 논리 모델을 학습하기보다, 참석·역할·일정에 필요한 표현을 제한하는 편이 현실적입니다.

아래는 논문 원문, 공식 데이터 안내, 공개 저장소와 실제 코드 일부를 직접 열어 확인한 결과입니다. **문헌에서 검증된 결과**와 **이 프로젝트를 위한 설계 제안**을 구분했습니다. 4·5단계의 계산·증명 구현은 조사 범위에서 제외했습니다.

### 가. 1단계: 참여자 ID를 고정한 문맥 복원

**추천: 참여자·행사 목록을 먼저 만들고, LLM이 지시대상·생략·발화 출처를 구조화해서 반환하게 합니다.**

“나”는 발화자 ID에 연결하고, “걔·교수님”은 문맥상의 개체 ID에 연결합니다. 확정할 수 없는 대상은 후보와 `unresolved`를 남깁니다. 모든 복원 결과에 원문 메시지 ID를 붙여야 사람이 확인할 수 있습니다.

### 나. 2단계: 조건과 출처를 보존하는 통제된 한국어

**추천: 자유로운 문장 요약보다, 소수의 문장 틀과 의미 슬롯을 채우는 방식을 사용합니다.**

예를 들어 `조건부 의사 / 주체=지현 / 조건=수빈의 MT 참석 / 행동=MT 참석`을 만들고, 코드가 “수빈이 MT에 참석하면 지현은 MT에 참석한다”를 표시합니다. ACE와 통제된 자연어 기반 의미 파싱에서 가져올 핵심은 **문법이 제한된 중간표현과 형식언어 사이의 명확한 대응**입니다.

### 다. 3단계: 슬롯을 논리식 AST로 컴파일

**추천: 2단계의 구조화된 결과를 코드로 JSON AST에 옮기고, 같은 AST에서 Lean 입력을 생성합니다.**

이렇게 하면 LLM을 한 번 더 호출하면서 조건 방향이나 부정을 바꾸는 위험을 줄일 수 있습니다. 처음에는 명제논리와 유한 인원 수·정수 비교만 지원하고, 일반적인 `∀·∃`는 실제 필요가 확인될 때 추가하는 것이 좋습니다.

**중요한 경계:** Lean이 확인하는 것은 **입력한 전제로부터 결론이 따라오는지**입니다. 원래 대화를 올바르게 해석했는지는 1·2·3단계의 별도 평가가 필요합니다.

---

## 2. 단계별 자료 표

수치의 의미를 구분해 읽어야 합니다.

- **구문·실행 성공률:** 형식이 맞아 파서나 풀이기가 처리했는가.
- **번역 의미 정확도:** 사람·부정·조건·수량 등이 원문과 같은가.
- **최종 답 정확도:** 변환한 식으로 얻은 답이 정답인가.

세 지표는 서로 대체할 수 없습니다. 아래 표에서 별도 표시한 입출력 예시는 방법을 설명하기 위해 이 프로젝트에 맞춰 만든 예시입니다.

### 가. 1단계: 다자 대화의 화자·지시대상·생략·출처

#### 1) 핵심 연구

| 방법·자료 | 하는 일 | 입력 → 출력 예 | 검증 방법·자료·수치 | 우리가 쓸 수 있나 | 출처 |
|---|---|---|---|---|---|
| **C²: 상호참조와 인물 연결**. 영어 **다자대화** | 화자 정보와 문맥을 함께 사용해 대명사·호칭을 등장인물에 연결 | `Ross: I told mom…` → `I=Ross`, `mom=Judy` | Character Identification v2.0. **표 2:** coreference 평균 F1 **85.06±0.16**. **표 3:** 인물 연결 micro F1 **87.0±0.1**, macro **81.1±0.1**. §4.2의 **단수 mention 평가 조건**에 유의 | 화자와 문장 주어를 분리하는 설계·평가 참고. 영어 모델을 한국어에 그대로 사용하기는 어려움. [코드](https://github.com/HKUST-KnowComp/C2) 공개, large 학습 최소 **24GB GPU**. 코드 라이선스 확인 못 함 | Jiaxin Bai·Hongming Zhang·Yangqiu Song·Kun Xu, **2021, EACL**. [*Joint Coreference Resolution and Character Linking for Multiparty Conversation*](https://aclanthology.org/2021.eacl-main.43/), arXiv **2101.11204** |
| **MEI: 주요 개체 목록을 먼저 주는 LLM 추출**. 영어 **서사문·비대화** | 개체 ID 목록을 제공하고 원문 단어에 ID를 붙임. 태그 생성과 범위 복원을 분리 | `#1=Alice, #2=Alice의 엄마` + `that lady` → `that lady#2` | §4–5: **3개×6문장 예시**, 온도 0. **표 6, LitBank:** GPT-4 micro F1이 단일 프롬프트 **70.7** → 두 단계 **81.3** → word-level+spaCy **85.5**. 정답 mention을 제공한 별도 실험과 구분 필요 | **참여자·외부 인물 ID 사전** 방식의 근거로 적합. 영문 spaCy 후처리는 한국어에 그대로 적용 불가. [코드](https://github.com/KawshikManikantan/MEI) 공개, 라이선스 확인 못 함. API 사용 시 로컬 GPU 불필요 | Kawshik Manikantan·Shubham Toshniwal·Makarand Tapaswi·Vineet Gandhi, **2024, EMNLP**. [*Major Entity Identification: A Generalizable Alternative to Coreference Resolution*](https://aclanthology.org/2024.emnlp-main.652/), arXiv **2406.14654** |
| **IUR: 불완전 발화 다시 쓰기**. 영어·중국어, **다자 검증 아님** | 대화 이력에서 생략된 조건·대상을 가져와 독립적으로 이해되는 발화로 복원 | `그럼 지중해 음식은?` → `비싼 가격대의 지중해 음식은?` | **5-shot** 예시 선택. **표 4, CANARD:** random→제안법 ROUGE-L **52.41→55.69**, BLEU-4 **29.70→34.05**. **표 11, TASK/GPT-3.5:** ROUGE-L **78.07→82.77**, BLEU-4 **56.35→65.47**. **논리 의미 정확도는 아님** | 과제 정의는 “나도” 복원에 적합. 원 논문의 RL 예시 선택기 학습 대신, MVP는 사람이 고른 한국어 예시부터 사용. 재현 코드·라이선스·최소 GPU 사양 확인 못 함 | Haowei Du·Dongyan Zhao, **2024, arXiv 사전논문**. [*In-Context Learning with Reinforcement Learning for Incomplete Utterance Rewriting*](https://arxiv.org/html/2408.13028v1), **2408.13028**. 학회 게재 확인 못 함 |
| **TEIDAN: 누구에게 한 말인지 인식**. 일본어 **3인 대화** | 직전 대화와 현재 발화를 보고 지목한 다음 화자를 A/B/C/불특정으로 분류 | `너는 어떻게 생각해?` → `대상=B` 또는 `불특정` | 최종본 **§4:** GPT-4o 정확도 **80.9%**, 다수클래스 기준 **80.6%**. **표 1:** 387 turns 중 명시적 대상 있는 발화 75개. **직전 5 turns**를 준 것이며 5-shot이라는 뜻은 아님 | 텍스트만으로 “너”를 자동 확정하는 데 한계가 있다는 근거. `unknown` 허용 필요. 코드·데이터 배포·라이선스 확인 못 함 | Koji Inoue 외, **2025, IWSDS**. [*An LLM Benchmark for Addressee Recognition in Multi-modal Multi-party Dialogue*](https://aclanthology.org/2025.iwsds-1.36/), arXiv **2501.16643v2** |
| **FactBank / De Facto: 출처별 사실성**. 영어 **뉴스·비대화** | 사건의 주체, 발언·판단의 출처, 긍부정, 확실성을 분리 | `A가 B는 안 갔다고 말했다` → `사건=B의 방문`, `부정`, `출처=A` | **§5.2:** event/source 주석 κ **0.81**. **표 10:** 전체 출처 factuality 분류 micro/macro F1 **0.80/0.70**, 수동 수정 parser 사용 시 **0.85/0.74**. 전체 정보 추출 정확도가 아님 | 전언을 무조건 사실로 만드는 오류를 막는 **메타데이터 설계**에 매우 적합. 개념 채택에는 GPU 불필요. 구현·라이선스 확인 못 함 | Roser Saurí·James Pustejovsky, **2012, Computational Linguistics 38(2)**. [*Are You Sure That This Happened? Assessing the Factuality Degree of Events in Text*](https://direct.mit.edu/coli/article/38/2/261/2145/Are-You-Sure-That-This-Happened-Assessing-the), DOI **10.1162/COLI_a_00096** |
| **메신저 발화 분할**. 영어 **2인 고객지원 채팅** | 전송 메시지와 의미·화행 단위를 구별 | 한 메시지의 `안녕하세요. 환불 가능한가요?` → 인사·질문 | **§2:** 9채팅·550발화. **§5.3:** 분할 후 **화행분류 정확도 84%**. 이것을 **분할 정확도 84%로 인용하면 안 됨**. 분할은 WindowDiff로 평가 | “전송 한 줄=명제 하나”가 아니라는 근거. 다만 §3에서 발화가 메시지 경계를 넘지 않는다고 가정하므로, 여러 줄 합치기의 검증 근거로는 부족. 코드·라이선스 확인 못 함 | Edward Ivanovic, **2005, ALTA**. [*Automatic Utterance Segmentation in Instant Messaging Dialogue*](https://aclanthology.org/U05-1033/) |

여기서 **상호참조**, **호명 대상**, **생략 복원**은 관련되지만 서로 다른 과제입니다. 각각의 수치를 합쳐 “대화 이해 정확도”라고 부르면 안 됩니다.

#### 2) 공개 데이터와 사용 조건

| 데이터 | 언어·대화 종류 / 제공 정보 | 시험에 활용하는 방법 | 이용조건·내려받기 |
|---|---|---|---|
| **AI Hub 한국어 SNS** | **한국어 메신저**. 공식 통계 대화 **200만 건**. `numberOfParticipants`, `participantID`, `utteranceID`, `turnID`, 날짜·시간 제공. **200만 건 모두 다자라는 뜻은 아님** | 참여자 3명 이상을 필터링하고 지시대상·조건·생략 정답을 추가 주석. 기존 데이터에는 이 프로젝트의 논리식 정답이 없음 | NIA, 구축 2020·개방 2021. [공식 데이터, dataset 114](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=114). 내국인 신청, 가입·본인확인·목적 작성·승인 후 다운로드. 아래 이용정책 주의 |
| **Character Identification v2.0** | **영어 다자대화**, *Friends*. 화자, 전사, mention 위치, 인물 ID를 JSON으로 제공. 대화에 없는 가족 등 외부 인물도 포함 | 화자·지시대상 연결 모듈의 영어 시험용. JSON이라 접근이 쉬움. 한국어 성능 검증을 대신하지는 못함 | Emory NLP 공개 배포. 데이터 **Apache 2.0** 확인. [저장소](https://github.com/emorynlp/character-identification), [v2.0 다운로드](https://github.com/emorynlp/character-identification/archive/character-identification-2.0.tar.gz). **C² 코드의 라이선스와 별개** |
| **MMC: Multilingual Multiparty Coreference** | **영어·중국어·페르시아어 다자대화**, 한국어 없음. 영어 1,222장면, 중국어·페르시아어 각각 1,215장면. CoNLL 형식 | 불확실한 지시대상·복수 지시대상 주석 지침 참고. 중국어·페르시아어는 투영한 silver 주석이며 중국어 corrected test가 별도로 있음 | Boyuan Zheng·Patrick Xia·Mahsa Yarmohammadi·Benjamin Van Durme, [*Multilingual Coreference Resolution in Multiparty Dialogue*](https://arxiv.org/html/2208.01307v2), arXiv **2208.01307**, 2022/2023판. 논문 §3에 **Apache License** 명시. [공식 배포](https://nlp.jhu.edu/multicoref/), [ZIP](https://nlp.jhu.edu/multicoref/MultiCoref.zip). 학회 게재 확인 못 함 |
| **AI Hub 온라인 구어체 말뭉치** | **한국어 게시판·댓글**, 단톡방 코퍼스가 아님. 신조어·형태소 등의 정보 | 표현·신조어 후보 수집용. `ㅇㅇ→응`, `ㄱㄱ→가자`의 문맥별 정답쌍이 제공되는지는 확인 못 함 | NIA, 구축 2021·개방 2022. [공식 데이터, dataset 625](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=625). AI Hub 신청·이용조건 적용 |

**AI Hub 사용 조건은 프로젝트 선택에 영향을 줍니다.** 직접 확인한 [공식 이용정책](https://aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105)은 “인공지능 학습모델의 학습용으로만” 사용, 국외 반출 시 별도 합의, 승인받지 않은 제3자 제공 금지 등을 명시합니다. 따라서 **외부 API에 보내 평가하는 사용이 허용되는지 확인해야 합니다.** 공개 다운로드 가능과 자유로운 API 전송 가능은 다릅니다.

[공식 API 안내](https://aihub.or.kr/devsport/apishell/list.do?currMenu=403&topMenu=100)에 따른 절차는 승인 후 API 키를 발급받고 Linux 또는 Windows WSL에서 `aihubshell`을 사용하는 것입니다.

```bash
# 파일 목록 확인
aihubshell -mode l -datasetkey 114

# 승인된 파일 내려받기
aihubshell -mode d -datasetkey 114 -filekey 선택한_파일키 -aihubapikey 발급받은_키
```

이번 조사에서는 실제 데이터 다운로드까지 수행하지 않았습니다. **3인 이상 대화의 비율, 조건부 합의 사례 수, 초성 표현 보존 여부는 미확인**입니다. 마감까지의 외부 API 실험은 팀이 직접 작성한 가상 대화를 우선 사용하는 것이 빠릅니다.

#### 3) 한국어 연구에서 확인한 범위

- **조지원·차정원, 2024, 한국컴퓨터종합학술대회, 「대화에서 프롬프트를 이용한 생략 복원」.** [DBpia 서지·초록](https://www.dbpia.co.kr/journal/articleDetail?nodeId=NODE11861915)을 확인했습니다. 상품 정보를 가진 **사람 1명↔챗봇** 대화이며, 전문·실험표·정확도·코드는 **확인 못 함**입니다.
- **이숙의, 2023, 어문연구 115, 「생략어 복원 말뭉치 구축과 활용 방안」.** [KCI 서지·초록](https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002945040)을 확인했습니다. **한국어 위키백과·비대화** 자료입니다. 직접 인용문에서도 단순 인칭 변환보다 근거가 되는 명시적 명사구를 복원한다는 주석 원칙을 참고할 수 있습니다. 전문·정량 성능·코퍼스 이용조건은 **확인 못 함**입니다.

### 나. 2단계: 정해진 형식의 단순 문장

#### 1) 방법별 비교

| 방법·자료 | 하는 일 | 입력 → 출력 예 | 검증 방법·자료·수치 | 우리가 쓸 수 있나 | 출처 |
|---|---|---|---|---|---|
| **ACE: 통제된 자연어**. 영어, **비대화** | 제한된 영어 문법을 DRS와 FOL에 비모호하게 대응 | `Every customer inserts a card.` → 양화사가 있는 의미표현 | **§2:** 구성·해석 규칙, 부정·조건·양화·대용 처리. 자유로운 대화를 ACE로 바꾸는 정확도를 측정한 논문은 아님 | **문장 틀→형식언어의 결정적 대응**을 채택. ACE 자체는 한국어를 처리하지 않음. [APE](https://github.com/Attempto/APE)는 SWI-Prolog 기반, **GPL-3.0**, CPU 사용. 한국어를 영어로 우회 번역하는 것은 오류 단계가 늘어남 | Norbert E. Fuchs·Kaarel Kaljurand·Tobias Kuhn, **2008, Reasoning Web, LNCS 5224**. [*Attempto Controlled English for Knowledge Representation*](https://attempto.ifi.uzh.ch/site/pubs/papers/reasoningweb2008_fuchs.pdf) |
| **통제된 문장으로 바꾸는 의미 파싱**. 영어, **단일 사용자 발화·질의** | LLM이 통제된 자연어를 생성하고 문법이 목표 의미표현으로 변환. 생성 중 문법 제약 적용 | `주간회의가 얼마나 길어?` → `주간회의의 지속시간` → 의미 프로그램 | **표 4, SMCalFlow:** 예시 후보 300개 조건에서 GPT-3 constrained canonical **33%**, constrained meaning **25%**, unconstrained meaning **20%**. 동일 표의 표본 평가 조건. 입력당 최대 **20개 예시**. 최종 의미표현 정확도 | **추천 구조와 가장 가까운 근거.** [코드](https://github.com/microsoft/semantic_parsing_with_constrained_lm) **MIT**. 원 코드는 오래된 Python·GPT API를 사용하므로 구조를 참고해 작게 구현. 한국어 성능은 별도 평가 | Richard Shin 외, **2021, EMNLP**. [*Constrained Language Models Yield Few-Shot Semantic Parsers*](https://arxiv.org/html/2104.08768v2), arXiv **2104.08768** |
| **LLM Split-and-Rephrase**. 주 평가 영어, **비대화** | 복잡한 문장을 의미를 보존한 여러 문장으로 분리 | `A가 준비하고 B가 발표한다` → `A가 준비한다. B가 발표한다.` | **표 4, DeSSE:** Pythia-6.9B LoRA SARI **69.47**, 분할 준수율 **94.64%**; GPT-4 Turbo zero-shot **63.69 / 99.20%**. **표 6:** 사람 평가에서 사실 누락 없음 **84.13%**, 새 사실 없음 **99.50%**, 올바른 분할 **91.13%** | 문장 분리 지시·평가 항목을 채택. **조건문의 관계까지 자동 보존한다는 보장은 없음.** Appendix A: 학습 **A40 48GB 1대**, 6K 데이터 약 6시간. 저자 전용 학습 코드·라이선스는 논문·저자 홈페이지에서 확인 못 함. 재학습 비추천 | David Ponce·Thierry Etchegoyhen·Jesús Calleja·Harritxu Gete, **2024, ACL**. [*Split and Rephrase with Large Language Models*](https://aclanthology.org/2024.acl-long.622/), arXiv **2312.11075** |
| **DisSim: 관계를 남기는 문장 분리**. 영어·독일어, **비대화** | 문장을 작은 명제로 나누되 조건·시간·배경 관계를 트리로 보존 | `C이면 D이다` → `C`, `D`, 두 문장 사이 `CONDITION` 관계 | **§4:** 영어 RST Discourse Treebank 비교에서 문맥 계층 precision **약 90%**, 관계 분류 평균 precision **약 70%**. 독일어 평가는 당시 진행 중 | 단순 문장 목록에 **관계가 함께 있어야 한다**는 근거. [코드](https://github.com/Lambda-3/DiscourseSimplification) **GPL-3.0**, Java·규칙 기반, GPU 불필요. 영어 35개·독일어 29개 규칙을 한국어로 이식하는 작업은 2주에 부담 | Christina Niklaus·Matthias Cetto·André Freitas·Siegfried Handschuh, **2019, INLG**. [*DisSim: A Discourse-Aware Syntactic Text Simplification Framework for English and German*](https://aclanthology.org/W19-8662/) |
| **MinIE: 의미 주석을 붙인 Open IE**. 영어, **뉴스·위키 비대화** | 주어·관계·목적어에 부정·양태·출처·수량을 붙임 | `A는 B가 안 갔다고 믿는다` → `(B, 가다, …)` + `negative`, `attribution=A` | **표 4:** MinIE-S factual precision NYT **0.75**, Wiki **0.74**; attribution precision **0.93/0.96**. §7.1 두 명 독립 주석. §7.3은 출처 사례가 적어 출처 수치의 신뢰가 제한적이라고 명시 | **출처·부정·가능성·수량 메타데이터**를 채택. 삼중항만으로 조건문을 완전하게 나타내기는 부족. [코드](https://github.com/uma-pi1/minie) **GPL-3.0**, Java/CoreNLP, GPU 불필요. 한국어 직접 적용은 어려움 | Kiril Gashteovski·Rainer Gemulla·Luciano del Corro, **2017, EMNLP**. [*MinIE: Minimizing Facts in Open Information Extraction*](https://aclanthology.org/D17-1278/) |

Ponce 외 연구의 지시문은 단순히 **“Split the sentence below into separate sentences.”**였고, zero-shot·5-shot·LoRA 미세조정 등을 비교했습니다. **5-shot이 모든 지표에서 더 좋지는 않았습니다.** 따라서 “예시를 넣으면 정확하다”가 아니라, 우리 한국어 자료에서 직접 비교해야 합니다.

#### 2) 프로젝트에 맞는 최소 문장 틀

다음은 위 연구의 원리를 조합한 **자체 설계안**입니다. 검증된 기존 “한국어 ACE”를 가져온 것은 아닙니다.

| 종류 | 표시할 통제된 문장 예 | 반드시 보관할 항목 |
|---|---|---|
| 사실·상태 | `교수는 MT에 참석하지 않는다.` | 주체, 행동·상태, 대상 행사, 긍부정, 시점, 출처 |
| 의사·약속 | `민수는 발표자료를 준비하겠다고 말했다.` | 주체, 작업, `commitment`, 근거 |
| 가능·불가능 | `지현은 금요일 18시에 참석할 수 있다.` | 주체, 행사·시간, `availability` |
| 조건부 의사 | `수빈이 참석하면 지현은 참석한다.` | 조건, 결과, 조건 방향, 발화유형 |
| 복합 조건 | `지현과 수빈이 모두 참석하면 준호는 참석한다.` | 조건 목록, **모두/하나 이상**, 결과 |
| 일정·수량 제한 | `회의 시작은 18시 이후이다.` / `1인당 비용은 20,000원 이하이다.` | 비교 대상, 연산자, 값, 단위, 적용 범위 |
| 조건부 동의 | `비용이 20,000원 이하이면 지현은 제안 P1에 동의한다.` | 동의한 사람, 제안 ID, 조건 |
| 전언 | `조교는 교수가 참석하지 않는다고 전했다.` | 전달자, 내용의 주체, 원출처 또는 미상 |
| 수정·철회 | `지현은 앞선 참석 의사를 철회했다.` | 변경 대상 문장 ID, 변경 유형, 시점 |

세 가지를 특히 분리해야 합니다.

- **“간다”, “갈 수 있다”, “가고 싶다”**는 각각 의사·가능성·선호일 수 있습니다.
- **한 사람이 동의했다**는 것과 **그룹 전체가 합의했다**는 것은 다릅니다. 구성원별 동의와 대상 제안 ID를 먼저 기록해야 합니다.
- 조건문을 분리할 때 `C`와 `D`를 각각 무조건 사실로 만들면 안 됩니다. **조건 관계를 함께 보존**해야 합니다.

#### 3) LLM에 줄 지시의 골격

처음에는 3~5개의 한국어 예시로 시작하되, 개수는 자체 실험으로 결정하는 것이 좋습니다.

```text
입력: 참여자·외부 인물·행사 목록, 메시지 ID가 붙은 대화

1. 원문과 문맥으로 확인되는 내용만 복원한다.
2. 사람·행사·제안은 제공된 ID로 연결한다.
3. 발화유형, 긍부정, 조건, 수량, 출처를 지정된 슬롯에 기록한다.
4. 각 결과에 근거 메시지 ID를 붙인다.
5. 대상이나 조건이 모호하면 unresolved와 후보를 반환한다.
6. 아직 발화되지 않은 후속 결론을 추가하지 않는다.
7. 질문·희망·전언·약속을 구별한다.
```

같은 화자의 연속 메시지는 하나의 **후보 말차례**로 묶을 수 있지만, 원래 ID는 보존해야 합니다. 최종적으로는 **여러 메시지→한 문장**, **한 메시지→여러 문장**이 모두 가능해야 합니다.

### 다. 3단계: 단순 문장→명제논리·1차 논리

#### 1) 주요 선행 연구

아래 연구는 모두 주 평가가 **영어·비대화 지문**입니다. 한국어 다자대화의 예상 정확도로 가져오면 안 됩니다.

| 방법·자료 | 하는 일·입출력 | 검증 방법·자료·수치 | 우리가 쓸 수 있나 | 출처 |
|---|---|---|---|---|
| **FOLIO** | 전문가가 자연어 전제·결론과 FOL을 병렬 작성. `모든 A는 B` → `∀x(A(x)→B(x))` | **표 5:** GPT-4 0-shot 구문 유효율 **86.1%**, 실행 답 정확도 **51.7%**; 8-shot **93.9% / 63.8%**. §4.2: 후자는 **결론 라벨 정확도**, 번역 의미 정확도가 아님 | 정답 작성·평가 구분에 유용. [구버전 GitHub](https://github.com/Yale-LILY/FOLIO) **CC BY-SA 4.0**. [개선판](https://huggingface.co/datasets/yale-nlp/FOLIO)은 로그인·정보 공유 동의 필요. 데이터 사용에는 GPU 불필요 | Simeng Han 외, **2024, EMNLP**. [*FOLIO: Natural Language Reasoning with First-Order Logic*](https://aclanthology.org/2024.emnlp-main.1229.pdf), arXiv **2209.00840** |
| **LogicLLaMA / MALLS** | NL–FOL 데이터로 LLaMA LoRA 학습. 직접 번역·다른 모델 출력 교정·RL 교정 비교 | **표 3, FOLIO LE:** 13B 직접 **.832**, 교정 **.852**, RL 교정 **.858**. **LE는 정확도 85.8%가 아님.** §3.2 인간 평가에서 데이터 필터링 전·후 완전 정답 **84.5→92.8%** | [코드](https://github.com/gblackout/LogicLLaMA) **Apache 2.0**, 데이터 README는 **CC BY-NC 4.0**. RL 공개 항목은 미완료. Appendix D: 일반 학습 약 **4090 5 GPU시간**, RL 약 **A100 50 GPU시간**. 이번에는 학습보다 오류 분류 참고 | Yuan Yang·Siheng Xiong·Ali Payani·Ehsan Shareghi·Faramarz Fekri, **2024, ACL**. [*Harnessing the Power of Large Language Models for Natural Language to First-Order Logic Translation*](https://aclanthology.org/2024.acl-long.375.pdf), arXiv **2305.15541** |
| **Logic-LM** | 문법 설명·2개 예시로 FOL/논리 프로그램/CSP/SMT 생성. 풀이기 오류를 받아 수정 | **표 2, FOLIO/GPT-4:** CoT **70.58%**, Logic-LM **78.92%**. **표 3:** 수정 전→후 실행률 **79.9→85.8%**, 실행된 사례의 답 정확도 **80.4→79.9%** | [코드](https://github.com/teacherpeterpan/Logic-LLM) **MIT**, API 사용 시 GPU 불필요. **실행 실패 시 CoT 답으로 fallback**하는 원 논문 방식은 프로젝트 원칙과 다르므로 제거해야 함 | Liangming Pan·Alon Albalak·Xinyi Wang·William Yang Wang, **2023, Findings of EMNLP**. [*Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning*](https://arxiv.org/html/2305.12295v2), **2305.12295** |
| **LINC** | LLM은 FOL 의미 파서, Prover9가 판단. 8개 예시·10회 다수결 | **그림 3, FOLIO:** GPT-3.5 CoT **54.9%**→LINC **62.6%**; GPT-4 **75.3%→72.5%**, 차이 유의하지 않음, **p=.58**. ProofWriter GPT-4 **72.2→98.3%**. 모두 최종 답 정확도 | **역할 분리 철학이 가장 가까움.** [코드·출력](https://github.com/benlipkin/linc) 공개, 라이선스 확인 못 함. API 경로는 GPU 불필요. 10회 다수결은 호출 비용 증가 | Theo X. Olausson 외, **2023, EMNLP**. [*LINC: A Neurosymbolic Approach for Logical Reasoning by Combining Language Models with First-Order Logic Provers*](https://aclanthology.org/2023.emnlp-main.313.pdf), arXiv **2310.15164** |
| **SatLM** | 절차 대신 변수·제약을 선언하는 DSL을 만들고 Z3로 변환 | **표 1, code-davinci-002:** GSM-SYS CoT **46.5%**→SatLM **69.4%**, LSAT **23.5→35.0%**, ProofWriter **80.1→99.7%**. 모두 최종 답 정확도. ProofWriter는 **closed-world** 조건 | [코드](https://github.com/xiye17/SAT-LM) **MIT**. `Count` 등 수량 표현과 DSL 컴파일 방식 참고. 원 모델 지원 종료로 저장소는 **캐시 출력 제공**. 과거 수치의 그대로 재현은 어려움 | Xi Ye·Qiaochu Chen·Isil Dillig·Greg Durrett, **2023, NeurIPS**. [*SatLM: Satisfiability-Aided Language Models Using Declarative Prompting*](https://proceedings.neurips.cc/paper_files/paper/2023/file/8e9c7d4a48bdac81a58f983a64aaf42b-Paper-Conference.pdf), arXiv **2305.09656** |
| **Logic-LM++** | 수정 전·후 식을 비교하고 의미가 나빠지면 되돌림 | **표 1, FOLIO/GPT-4:** Logic-LM **78.92%**→**84.80%**. **표 2:** backtracking 전·후 실행률 **85.8→86.7%**, 실행 사례 답 정확도 **79.9→85.8%**. 번역 등가율은 아님 | 오류 수정이 뜻을 바꿀 수 있음을 보여주는 자료. 공식 코드·라이선스 확인 못 함. 전체 재현보다 수정 전후 diff 아이디어만 사용 | Shashank Kirtania·Priyanshu Gupta·Arjun Radhakrishna, **2024, NLRSE Workshop@ACL**. [*LOGIC-LM++: Multi-Step Refinement for Symbolic Formulations*](https://aclanthology.org/2024.nlrse-1.6/), arXiv **2407.02514** |
| **문법 제약 디코딩, GCD** | 생성 토큰을 문법으로 제한해 FOL 형식 오류를 줄임 | **표 3·5, FOLIO/Gemma2-9B 0-shot:** 최종 답 정확도 **.23→.51**, 실행률 **.41→.90**. §4.3: 문법이 맞아도 술어 인자 수·변수 참조 오류는 남음 | [코드](https://github.com/federaspa/gcd-llm-logical-parsing) **MIT**, 로컬 GGUF·llama.cpp. 실제 [모델 코드](https://raw.githubusercontent.com/federaspa/gcd-llm-logical-parsing/main/scripts/utils/model.py)의 `LlamaGrammar` 적용 확인. 최소 VRAM은 확인 못 함. MVP는 JSON 스키마 검사부터 | Federico Raspanti·Tanir Ozcelebi·Mike Holenderski, **2025, ACL Industry Track**. [*Grammar-Constrained Decoding Makes Large Language Models Better Logical Parsers*](https://aclanthology.org/2025.acl-industry.34.pdf) |

**논문 간 점수를 순위표로 비교하면 안 됩니다.** FOLIO 2024 논문은 test 226개, Logic-LM은 204개, LINC는 구버전 204개에서 오류 22개를 제외한 182개를 사용합니다. ProofWriter도 open-world/closed-world 설정이 다릅니다.

공개 코드를 직접 읽어 확인한 두 가지는 프로젝트 평가에 특히 중요합니다.

- **LogicLLaMA의 LE:** [평가 코드](https://raw.githubusercontent.com/gblackout/LogicLLaMA/main/metrics.py)와 [파서](https://raw.githubusercontent.com/gblackout/LogicLLaMA/main/fol_parser.py)는 술어 대응을 바꾸어 truth-table overlap을 최대화하며, 해당 평가 경로에서 양화부를 건너뜁니다. **엄밀한 FOL 의미 등가 판정이 아닙니다.** 이 프로젝트에서는 사람·행사 ID를 고정해야 합니다.
- **SatLM의 중간언어:** [파서](https://raw.githubusercontent.com/xiye17/SAT-LM/master/prog_solver/arlsat_parser.py)가 `Count`를 `Sum`으로 바꾸고 Z3 코드를 생성합니다. 가져올 부분은 **제한된 중간표현→코드 변환**입니다.

#### 2) 직접 번역·예시·미세조정·오류 수정의 선택

| 선택 | 조사에서 확인한 장점과 한계 | 이번 프로젝트 권고 |
|---|---|---|
| Zero-shot 직접 번역 | 구현은 빠르지만 FOLIO·GCD 연구에서 구문 실패가 큼 | 비교 기준으로만 유지 |
| 소수 예시 | FOLIO에서 구문 유효율과 답 정확도가 개선됨. 예시 수·선택에 영향받음 | 한국어 예시 3~5개부터 시작하고 자체 측정 |
| 미세조정 | LogicLLaMA·SPRP 연구에서 효과가 있으나 정답 데이터·GPU·재현 부담이 있음 | 핵심 기능 마감 전에는 제외 |
| 풀이기 오류 피드백 | 실행률은 개선할 수 있으나 의미 오류를 고친다는 보장은 없음 | 구문 오류 수정은 최대 1회 등으로 제한하고 변경 내용을 기록 |
| 통제된 슬롯→결정적 변환 | 지원 문법 내에서는 같은 입력에 같은 식이 나옴. 언어 해석 오류는 2단계에 남음 | **주 구현으로 추천** |

#### 3) `→`와 `↔`: 조건문 완전화 처리

언어학에서는 `if p, q`를 듣고 `¬p → ¬q`까지 추론하는 현상을 **conditional perfection**이라고 부릅니다. 이는 문맥에 따른 화용적 강화이며 모든 조건문에 붙는 논리적 의미가 아닙니다.

직접 확인한 근거는 다음과 같습니다.

- **Johan van der Auwera, 1997, Journal of Pragmatics 27:** [*Pragmatics in the last quarter century: The case of conditional perfection*](https://web.mit.edu/24.954/www/files/vanderauwera.condperf.pdf). **§2**에서 충분조건이 문맥상 필요조건으로 강화되는 현상과 화용적 설명을 다룹니다. 영어 예문 중심의 이론·검토 논문입니다.
- **Marie-Christine Farr, 2011, Sinn und Bedeutung 15:** [*Focus Influences the Presence of Conditional Perfection: Experimental Evidence*](https://ojs.ub.uni-konstanz.de/sub/index.php/sub/article/download/374/307/619). **독일어 사람 판단 실험**, 다자채팅 실험은 아닙니다. **§5.3:** 조건문 완전화를 시사하는 부정응답이 문맥별 **89.2% 대 16.3%**, 분석 대상 48명. 문맥에 따라 크게 달라졌습니다.
- **Fabrizio Cariani·Lance J. Rips, 2022**, *Conditionals: Logic, Linguistics and Psychology* 수록 [*Experimenting with (Conditional) Perfection* 공개 원고](https://philarchive.org/archive/CAREWCv2). 질문과 완전화의 관계가 일관되게 재현되지는 않는다는 결과도 있어, 질문 유형만으로 `↔`를 자동 결정하는 것도 과도합니다.

프로젝트에서는 다음처럼 명시적인 규칙을 두는 것이 좋습니다.

| 표현 | 기본 형식 |
|---|---|
| `수빈이 가면 지현도 간다` | `수빈참석 → 지현참석` |
| `수빈이 갈 때만 지현이 간다` | `지현참석 → 수빈참석` |
| `수빈이 가면 가고, 안 가면 안 간다` | `수빈참석 ↔ 지현참석` |
| 문맥상 두 해석이 가능함 | `ambiguous`와 후보를 보존하고 자동 확정하지 않음 |

**“때만” 하나만으로도 `↔`가 되는 것은 아닙니다.** 또한 `수빈→지현`에서 `¬수빈→¬지현`을 추가하면 안 됩니다.

#### 4) 명제논리와 1차 논리, 숫자 조건

| 요구 | 적절한 표현 | 주의점 |
|---|---|---|
| 이름이 정해진 사람들의 한 행사 참석 | `attend_subin_mt1` 같은 명제 원자 | 사람 이름만 원자로 쓰지 말고 행동·행사 포함 |
| 역할·여러 행사 | `assigned(person, task)`, `attends(person, event)` | 유한한 인물·작업이면 명제 원자로 펼칠 수 있음 |
| `모든 조원`, `어떤 발표자` 같은 일반화 | 필요에 따라 `∀·∃`를 갖는 FOL | 집합이 명확한 소규모 팀이면 유한 전개도 가능 |
| `세 명 이상이면 간다` | 유한 집합의 cardinality 제약 | 본인을 포함하는지 먼저 결정 |
| `2만 원 이하면 가능` | 정수 금액 비교 `cost_krw ≤ 20000` | 총액/1인당, 통화, “가능”의 의미 보존 |

[Z3 공식 명제논리 문서](https://microsoft.github.io/z3guide/docs/logic/propositional-logic/)는 `at-least`, `at-most`, 가중 Boolean 합을 지원하고, [산술 문서](https://microsoft.github.io/z3guide/docs/theories/Arithmetic/)는 `Int/Real`과 비교 연산을 설명합니다.

따라서 **숫자가 등장한다는 이유만으로 일반 FOL 전체를 구현할 필요는 없습니다.** 반대로 `2만원이하`를 해석할 수 없는 원자 하나로만 저장하면 실제 금액과 연결할 수 없으므로, 수치·연산자·단위를 별도 슬롯으로 남겨야 합니다.

### 라. 이미 찾은 7개 자료에서 가져올 부분

소개를 반복하지 않고, 1~3단계에 재사용할 부분만 정리합니다.

| 자료·범위 | 가져올 방법·수치 | 적용성·공개 상태·서지 |
|---|---|---|
| **AutoConcierge** — 영어, 단일 사용자↔봇 | **§3.1:** 술어·인자·허용값 사전, **11개 예시**, 출력 필터. E2E 앞 500개를 적응한 평가에서 술어·인자 생성 정확도 **89.33%** | [실제 프롬프트](https://raw.githubusercontent.com/Sambour/Concierge-bot/main/call_gpt.py)·[필터](https://raw.githubusercontent.com/Sambour/Concierge-bot/main/filter.py) 확인, **MIT**. Zeng 외, arXiv **2303.08941**, **PADL 2024**, [*Automated Interactive Domain-Specific Conversational Agents that Understand Human Dialogs*](https://arxiv.org/html/2303.08941) |
| **AutoManager** — 영어, 관리자·고객과 봇의 별도 대화 | **§V:** 새 정보를 `new_`로 구별하는 상태 수정 표현. 조건 철회·변경 기록에 참고. Table II의 Understanding **9.18**은 **대화 품질 평점**으로 추출 정확도가 아님 | 코드·라이선스 확인 못 함. Zeng·Gupta, **2025**, [*Reliable Collaborative Conversational Agent System Based on LLMs and Answer Set Programming*](https://arxiv.org/html/2505.06438), **2505.06438**. 학회 게재 확인 못 함 |
| **Hao 외 여행 SMT** — 영어, 단일 사용자 질의 | **§3.3:** 3개 예시, 9개 제약 주제, 선택적 JSON 중간층. **표 8:** GPT-4 시험셋 계획 통과율 JSON 전·후 **90.2→97.0%**. 번역 정확도는 아님 | [코드](https://github.com/yih301/LLM_Formal_Travel_Planner) 공개, 코드 라이선스 확인 못 함. Hao·Chen·Zhang·Fan, arXiv **2404.11891**, **NAACL 2025**, [*Large Language Models Can Solve Real-World Planning Rigorously with Formal Verification Tools*](https://arxiv.org/html/2404.11891) |
| **LeanReasoner** — 영어, 비대화 지문 | 원문 문장 주석과 대응 식을 함께 생성. **§5.1 표 1:** 수동 formalization 평가에서 GPT-4 Base→Comments, ProofWriter **94→99%**, FOLIO **60→75%**. 각각 100·40문제 | 의미 충실성 평가의 직접 근거. [코드·프롬프트](https://github.com/Some-random/theorem-proving-reasoning) **Apache-2.0**. Jiang·Fonseca·Cohen, **NAACL 2024**, [*LeanReasoner: Boosting Complex Logical Reasoning with Lean*](https://arxiv.org/html/2403.13312), **2403.13312** |
| **Lim 외** — **일본어 LINE**, 실제 3~5명 그룹 | 참여자·대안→지시표현 연결→반응→근거의 단계 분리. **표 3:** GPT-5 식당 언급 연결 F1 **.99**, 반응 **.82–.83**, 암묵적 근거 Positive-F1 **.37–.40** | **§3.4에서 단계마다 5회 중 최고 출력을 다음 단계로 넘겨 일반적인 end-to-end 수치로 해석할 수 없음.** 코드·원자료 조건 확인 못 함. Lim·Sato·Takami·Parady·Kim, **2026**, [*Can large language models interpret unstructured chat data on dynamic group decision-making processes? Evidence on joint destination choice*](https://arxiv.org/pdf/2601.05582), **2601.05582**, 게재처 확인 못 함 |
| **GroupTravelBench** — **중국어**, 2~6명 사용자 시뮬레이션 | **Appendix A 표 4·6:** `must/reject/prefer/avoid`, 사용자별 선호·초기 메시지 스키마. **650개 과제**지만 NL→논리식 정답셋은 아님 | [코드](https://github.com/small-xiangcheng/GroupTravelBench) **MIT**, 데이터·캐시 **CC BY-NC 4.0**. 정적 사례 일부 활용 가능. Cheng 외, **2026**, [*GroupTravelBench: Benchmarking LLM Agents on Multi-User, Multi-Turn Travel Planning*](https://arxiv.org/html/2605.25200), **2605.25200**, 게재처 확인 못 함 |
| **Do LLMs Game Formalization?** — 영어, 비대화 지문 | 번역된 전제를 뒤 단계가 수정하지 못하도록 고정. **표 7:** 분석한 공리 추가 사례 105개 중 **59개**는 결론 자체를 전제로 추가 | 전체 오류율이 아니라 **선택된 사례의 분석**임. [코드](https://github.com/koreankiwi99/formalization-gaming) **MIT**. Kim·Poiroux·Bosselut, **VerifAI-2 Workshop, ICLR 2026**, [*Do LLMs Game Formalization? Evaluating Faithfulness in Logical Reasoning*](https://arxiv.org/html/2604.19459), **2604.19459** |

---

## 3. 예시 대화의 1→2→3단계 변환

아래는 **추천 스키마를 적용한 수작업 예시**입니다. 실제 모델을 실행해 얻은 성능 결과는 아닙니다.

### 가. 1단계: 사람·행사·생략·출처 복원

먼저 다음을 고정합니다.

```text
참여자: 민수, 지현, 수빈, 준호, 조교
외부 인물: 교수
행사 ID: mt1
행사 설명: 이번 주 금요일 MT
```

대화 작성 날짜가 없으므로 “이번 주 금요일”을 조사일 기준의 절대 날짜로 바꾸지는 않습니다.

| 메시지 | 복원한 내용 | 함께 보존할 정보 |
|---|---|---|
| m1 민수 | MT 참석자를 묻는다 | `question`. 민수의 참석 사실은 생성하지 않음 |
| m2 지현 | “나”=지현, “감”=mt1 참석. 수빈 참석을 조건으로 지현이 참석하겠다는 의사 | `conditional_commitment`, 근거 `[m1,m2]` |
| m3 수빈 | “ㅇㅇ”은 수긍 표지. 이 문맥의 “ㄱㄱ”는 수빈의 참석 의사. 조건은 교수 불참 | 주체=수빈, 조건=교수 불참, 근거 `[m1,m3]` |
| m4 준호 | 생략된 행동은 mt1 참석. “둘 다”=지현·수빈 | 조건 결합=`모두`, 근거 `[m1,m4]` |
| m5 조교 | 조교가 교수의 불참 소식을 전달한다 | 전달자=조교, 내용 주체=교수, 전언=true, **원출처=미상** |

**“교수님 못 오신대요”만으로 원발화자가 교수라고 단정할 수는 없습니다.** 교수는 사건의 주체이고, 조교는 전달자입니다. 교수에게 직접 들었는지는 따로 명시되지 않았습니다.

### 나. 2단계: 통제된 문장과 채택 상태

| ID | 통제된 문장 | 발화유형·출처 | 계산용 처리 |
|---|---|---|---|
| r1 | 수빈이 mt1에 참석하면 지현은 mt1에 참석한다. | 지현의 조건부 참석 의사 | 의사를 지킨다는 모델링 가정 아래 채택 |
| r2 | 교수가 mt1에 참석하지 않으면 수빈은 mt1에 참석한다. | 수빈의 조건부 참석 의사 | 동일 |
| r3 | 지현과 수빈이 모두 mt1에 참석하면 준호는 mt1에 참석한다. | 준호의 조건부 참석 의사 | 동일 |
| f1 | 교수는 mt1에 참석하지 않는다. | 조교의 전언 내용 | 조교의 보고를 전제로 받아들인다는 정책 아래 채택 |

사용자에게 보여 주는 문장과 함께 다음과 같은 기록을 보관합니다.

```json
{
  "id": "r1",
  "kind": "conditional_commitment",
  "speaker_id": "jihyun",
  "event_id": "mt1",
  "condition": {
    "subject_id": "subin",
    "action": "attend",
    "polarity": "positive"
  },
  "result": {
    "subject_id": "jihyun",
    "action": "attend",
    "polarity": "positive"
  },
  "evidence_message_ids": ["m1", "m2"],
  "status": "resolved"
}
```

전언은 별도의 근거 정보를 가집니다.

```json
{
  "id": "f1",
  "reporter_id": "ta",
  "content_subject_id": "professor",
  "original_source_id": null,
  "evidentiality": "reported",
  "evidence_message_ids": ["m5"],
  "acceptance_basis": "report_adopted_as_premise"
}
```

### 다. 3단계: 논리식과 Lean 전달 형식

#### 1) 논리식

`S·J·H·P`는 각각 **이번 대화에서 채택한 mt1 참석 예정**을 나타낸다고 정의합니다.

```text
S = 수빈의 mt1 참석
J = 지현의 mt1 참석
H = 준호의 mt1 참석
P = 교수의 mt1 참석
```

그러면 다음과 같습니다.

```text
r1: S → J
r2: ¬P → S
r3: (J ∧ S) → H
f1: ¬P
```

`¬S → ¬J`는 추가하지 않습니다. 민수에 관한 참석·불참 명제도 추가하지 않습니다.

#### 2) 공통 AST

코드가 2단계 슬롯을 다음처럼 변환합니다.

```json
{
  "id": "r3",
  "op": "implies",
  "left": {
    "op": "and",
    "args": [
      {"op": "atom", "id": "attend_jihyun_mt1"},
      {"op": "atom", "id": "attend_subin_mt1"}
    ]
  },
  "right": {"op": "atom", "id": "attend_junho_mt1"},
  "evidence_message_ids": ["m1", "m4"]
}
```

초기 허용 노드는 다음 정도면 충분합니다.

```text
atom, not, and, or, implies, iff
확장: compare, count_at_least
```

알 수 없는 인물, 지원하지 않는 연산자, 빠진 금액 단위 등은 변환 실패로 반환합니다. 임의의 술어나 전제를 만들어 채우지 않습니다.

#### 3) Lean 4 입력 예

[Lean 공식 *Theorem Proving in Lean 4*, Chapter 3](https://lean-lang.org/theorem_proving_in_lean4/Propositions-and-Proofs/)에서 설명하는 `Prop`, `→`, `∧`, `¬`에 맞추면 다음과 같은 입력을 생성할 수 있습니다.

```lean
variable
  (attend_subin_mt1 attend_jihyun_mt1
   attend_junho_mt1 attend_professor_mt1 : Prop)

variable
  (r1 : attend_subin_mt1 → attend_jihyun_mt1)
  (r2 : ¬ attend_professor_mt1 → attend_subin_mt1)
  (r3 : (attend_jihyun_mt1 ∧ attend_subin_mt1)
        → attend_junho_mt1)
  (f1 : ¬ attend_professor_mt1)
```

이는 **전달 형식 예시이며 이번 조사에서 Lean 실행 검증을 한 코드는 아닙니다.** 증명 코드는 범위에 포함하지 않았습니다.

원문·발화자·근거 ID는 JSON에 보존하고, Lean 선언에는 대응 ID를 주석으로 붙이는 것이 좋습니다. 이후 사용자의 질문이 바뀌어도 전제 AST는 바뀌지 않도록 고정합니다.

이 예시에서 “교수가 열쇠”라는 표현은 **교수 불참 전언이 연쇄 도출의 출발 근거**라는 뜻으로 제한하는 편이 정확합니다. 현재 식만으로 “교수가 오면 나머지는 안 온다”나 실제 인과적 영향력까지 말할 수는 없습니다.

---

## 4. 2·3단계 정확도를 잴 방법 제안

### 가. 정답 자료 만들기

#### 1) 규모와 구성

2주 일정에 맞춘 **프로젝트 제안**은 한국어 짧은 대화 **100개**, 개발용 20개·고정 시험용 80개입니다. 표본이 작으므로 결과는 탐색적 평가로 보고합니다.

참석·역할 분담·일정·조건부 합의를 포함하되 다음 현상이 골고루 들어가게 만듭니다.

- `나도·너·걔·교수님`과 외부 인물.
- 주어·행동·행사 생략.
- `ㅇㅇ·ㄱㄱ` 및 여러 메시지에 나누어 보낸 한 발화.
- 부정과 부정 범위.
- `모두·하나 이상·때만`과 조건 방향.
- 전언·추측·희망·가능성·약속.
- 수량·금액·시간·단위.
- 수정·철회·모호한 사례.

**논리 틀을 먼저 만들고 다른 사람이 자연스러운 단톡방 말투로 바꾸는 자료**와, **자연스러운 대화를 먼저 쓴 뒤 두 사람이 정답을 주석하는 자료**를 섞는 것이 좋습니다. 전자만 쓰면 시스템이 좋아하는 문장만 시험할 수 있습니다.

#### 2) 주석 절차

두 팀원이 독립적으로 다음을 작성한 뒤 불일치를 합의합니다.

```text
인물·행사·제안 ID
발화유형
통제된 문장·슬롯
gold AST
근거 메시지 ID
모호함·미지원 여부
```

단일 정답을 강제로 정할 수 없는 문장은 복수 해석을 허용하거나 `검토 필요`가 정답이 되게 합니다.

- MinIE **§7.1**의 독립 이중 주석.
- MMC **§3.2**의 이중 주석·불일치 조정.
- FOLIO의 문맥·이야기 단위 분할.
- LeanReasoner **§5.1**의 “모든 사실·규칙을 정확히 포착했는가” 기준.

이 네 가지를 참고할 수 있습니다. **같은 대화의 표현만 바꾼 변형은 개발셋과 시험셋에 나누어 넣지 않는 것**이 중요합니다.

### 나. 2단계 평가

| 지표 | 어떻게 측정하나 | 필요한 이유 |
|---|---|---|
| **핵심 슬롯 정확도/F1** | 인물, 행동, 행사, 긍부정, 조건, 결합 방식, 발화유형, 수량·단위를 정답과 비교 | 단어가 비슷해도 의미가 달라지는 오류 검출 |
| **문장 단위 완전 의미 정답률** | 필요한 슬롯이 모두 맞고, 누락·추가된 내용이 없는 문장의 비율 | 여러 작은 오류를 평균으로 가리지 않음 |
| **내용 누락률·근거 없는 추가율** | 원문에서 빠진 내용, 원문에 없는 내용을 각각 집계 | Ponce 외 표 6의 missed/new facts 평가와 연결 |
| **출처·근거 정확도** | 전달자, 원출처/미상, 근거 메시지 ID가 맞는지 | 전언을 사실로 바꾸거나 출처를 만들어내는 오류 검출 |
| **모호성 처리** | 모호한 사례를 보류한 비율과, 명확한 사례까지 보류한 비율을 함께 보고 | 무조건 보류하거나 무조건 확정하는 방식 방지 |
| **주석자 일치도** | 범주형 슬롯의 Cohen’s κ 등과 합의 전 일치율 | 정답 자체의 불확실성을 공개 |

BLEU·ROUGE·BERTScore는 보조지표로만 사용하세요. “교수가 온다”와 “교수가 **안** 온다”는 표면적으로 매우 비슷합니다.

### 다. 3단계 평가

#### 1) 입력 조건을 분리

다음 두 실험을 반드시 나눕니다.

- **정답 2단계 입력 → 3단계:** 변환기 자체의 정확도.
- **모델이 만든 2단계 입력 → 3단계:** 앞 단계 오류를 포함한 전체 정확도.

결정적 변환기가 맞게 동작해도 잘못 복원된 사람이나 조건은 그대로 잘못된 식이 됩니다.

#### 2) 평가 지표

| 지표 | 판정 방법 |
|---|---|
| 스키마·파싱 통과율 | 허용 노드, 필수 필드, 인자 수, 자료형 검사 |
| AST 구조 정확도 | 고정된 인물·행사 ID 아래 부정·조건 방향·연산자·값 비교 |
| **문장별 논리 등가율** | 명제식은 모든 진리값 대입으로 비교하거나 `gold XOR prediction`의 불충족 여부 확인 |
| 수량·산술 의미 일치 | 같은 변수·단위 아래 비교식이 동치인지 확인. 시간초과·판정불가는 별도 기록 |
| 대화 전체 정답률 | 필요한 모든 식과 근거 연결이 맞아야 정답 |
| 오류 유형별 빈도 | 사람 혼동, 조건 역전, 부정 누락, `or→xor`, 양태 혼동, 출처 혼동 등 |

**사람·행사 ID를 자유롭게 바꾸어 등가로 인정하면 안 됩니다.** “수빈→지현”과 “준호→민수”는 논리 모양이 같아도 이 프로젝트에서는 다른 내용입니다.

또한 전체 전제 묶음의 동치만 검사하지 말고 **각 문장도 검사**해야 합니다. 모순된 전제 묶음에서는 서로 다른 잘못된 입력이 모두 거짓으로 평가되는 문제가 있기 때문입니다.

최종 결론 정확도는 팀 전체 평가의 보조지표로 사용할 수 있지만, 2·3단계 정확도를 대신하지는 못합니다.

### 라. 작은 비교실험과 일정

#### 1) 비교 조건

동일한 모델·시험셋으로 다음 세 조건이면 프로젝트의 기여를 설명하기 좋습니다.

| 조건 | 구성 |
|---|---|
| A | 원문 대화→논리식 직접 zero-shot |
| B | 참여자 ID·소수 예시를 제공한 원문→논리식 |
| C | **문맥 복원→통제된 슬롯→결정적 AST 변환** |

API 모델명·버전, 프롬프트, 예시, 온도, 재시도 수, 입력·출력 토큰 수, 실행 시간을 저장합니다. 논문의 오래된 모델 점수와 비교하기보다 **같은 조건에서 A·B·C를 비교**하는 것이 설득력 있습니다.

#### 2) 마감에 맞춘 범위

- **12월 3~5일:** 사람·행사 ID, 문장 틀, AST, 주석 지침을 확정.
- **12월 6~9일:** 1·2단계 프롬프트와 3단계 변환기 구현, 정답 자료 작성.
- **12월 10~12일:** 고정 시험셋 평가, 오류 유형별 수정.
- **12월 13~16일:** 팀원이 맡은 뒤 단계와 연결하고 핵심 기능 완성.
- **12월 17~20일:** 재현 방법·실험 결과·코드 정리.

API 방식이면 1~3단계에 별도 GPU가 필수는 아닙니다. 유료 API 비용은 모델과 토큰 수에 따라 달라 이번 조사에서는 금액을 산정하지 않았습니다. 로컬 모델을 선택하면 모델 크기·양자화에 맞는 메모리가 필요합니다.

---

## 5. 남은 질문과 찾지 못한 곳

### 가. 구현 전에 확정할 의미 규칙

다음은 추가 문헌보다 **프로젝트의 명시적인 정의**가 필요한 부분입니다.

1) **“간다”의 의미:** 실제 미래 행동인가, 현재 참석 의사인가? 이 프로젝트에는 후자가 더 적합합니다.

2) **전언 채택:** 조교·팀장의 보고를 기본 전제로 받아들일 것인가? 채택하더라도 출처를 남겨야 합니다.

3) **합의의 범위:** 한 명의 동의, 참석자 전원의 동의, 다수결 중 무엇을 합의로 볼 것인가?

4) **수량의 범위:** “세 명”에 화자를 포함하는가? “2만 원”은 총액인가, 1인당인가?

5) **수정·충돌:** 새 발언이 이전 발언을 철회한 것인지, 다른 사람이 반대 정보를 낸 것인지 구분해야 합니다. 충돌한 두 기록을 조용히 하나로 합치지 않는 편이 좋습니다.

### 나. 검색했지만 확인하지 못한 부분

| 확인하지 못한 사항 | 검색한 곳·검색어와 확인 범위 |
|---|---|
| 한국어 단톡방 `ㅇㅇ·ㄱㄱ`의 문맥별 정규화 정확도와 공개 정답쌍 | Firecrawl 웹 검색: `"Korean" "chat" "normalization" "ㅋㅋ" dataset`, `Korean chat text normalization abbreviations consonant slang dataset paper`, `"한국어" "비표준어" "정규화" 대화 논문`. AI Hub 공식 자료까지 확인했지만 해당 정답쌍·직접 평가 수치는 확보 못 함 |
| 여러 전송 메시지에 걸친 한국어 발화 합치기의 검증 | `"Korean" "utterance segmentation" chat`, `"한국어" "단톡방" "말뭉치" 발화`. 확보한 Ivanovic 연구는 영어 2인 대화이고 메시지 경계를 넘는 발화를 모델링하지 않음 |
| 한국어 다자대화에서 지시대상·생략·전언을 함께 평가한 LLM 결과 | `"LLM" "coreference" "multiparty"` 및 한국어 관련 검색. 영어 개체 연결·일본어 다자 호명 인식·한국어 단일 사용자 생략 복원 자료는 확보했으나 통합 성능은 확인 못 함 |
| 한국어 다자대화→명제/FOL의 공개 의미 정답 벤치마크 | `"Korean" "natural language" "first-order logic" LLM translation`, `한국어 대화 자연어 명제논리 변환 LLM 논문`. 해당 범위를 직접 평가한 벤치마크를 확보 못 함 |
| 한국어 통제언어→논리식의 바로 사용할 구현 | `Korean controlled natural language logical form sentence simplification dialogue LLM`, `"통제 한국어" "논리"`. 이번에 확인한 범위에서는 바로 사용할 한국어 파서·검증 수치를 확보 못 함 |
| 일부 코드·라이선스·전문 | C²·MEI·LINC의 코드 라이선스, Logic-LM++ 공식 구현, AutoManager 코드, 한국어 KCC 논문 전문 등은 위 표에 개별 표시. “공개 저장소가 있다”와 “재사용 허가를 확인했다”를 구분함 |

이 결과는 해당 연구가 **없다는 뜻이 아닙니다.** 위 검색과 원문 확인 범위에서 확보하지 못했다는 뜻입니다.

### 다. “전례 없는 것”으로 주장할 수 있는 범위

**LLM이 자연어를 형식언어로 바꾸고 별도 도구가 계산하는 구조 자체는 선행 연구가 있습니다.** 따라서 그 구조만으로 “최초”를 주장하기는 어렵습니다.

이번 프로젝트의 기여는 다음처럼 구체화하는 편이 타당합니다.

> **한국어 다자 대화에서 화자·전언·생략·조건의 근거를 보존하고, 모호한 해석을 드러낸 뒤, 통제된 문장과 논리식의 대응을 단계별로 평가하는 소규모 시스템.**

발표에서는 “전례 없음”을 단정하기보다, **어떤 선행 방법을 가져왔고, 한국어 다자대화에서 무엇을 새로 구현·검증했는지**를 보여 주는 것이 가장 설득력 있습니다.
