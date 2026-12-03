# Aside 조사 결과 (12/2, 원문 그대로)

> 같은 프롬프트(`00_research_prompt.md`)로 Aside에 맡긴 결과를 lumos0107이 채팅에 붙여 준 것을 그대로 옮겼습니다. 본문의 첨부 링크는 Aside 세션 폴더를 가리키는데, 같은 파일을 `aside_attachments/`에 복사해 두었습니다(evidence.csv, mt-example.json, mt-premises.lean, check-translation.mjs, annotation-audit-table1.png).

## 1. 단계별 결론

**이 팀에는 `화자와 근거가 붙은 발화 → 한국어 통제 문장 → 규칙으로 만든 논리식`을 추천합니다.** LLM은 “누가 무엇을 어떤 조건에서 말했는가”까지만 해석합니다. 누구의 말을 사실로 채택할지, 어떤 결론이 따라오는지는 LLM에 맡기지 않습니다.

| 단계 | 추천 방법 하나 | 선택한 이유 |
|---|---|---|
| 가. 1단계: 대화 이해 | **화자 ID가 붙은 발화를 하나씩 복원** | `나`는 발신자 헤더에서 읽고, `너·걔·나도`의 지시 대상이나 생략된 행동만 문맥에서 찾습니다. 대화에 없는 교수도 지칭 대상이 될 수 있습니다. 근거가 없으면 `미상`을 허용합니다. |
| 나. 2단계: 단순 문장 | **발화별 구조화 카드(JSON)를 만들고, 코드로 제한된 한국어 문장을 출력** | 같은 “간다”라도 질문·의향·전언·합의는 다릅니다. 먼저 종류, 주체, 조건, 원문 근거를 채우면 나중에 자연스러운 문장을 만드는 과정에서 이 구분이 사라지지 않습니다. |
| 다. 3단계: 형식화 | **고정한 어휘와 문장 틀을 논리식 트리(AST)로 변환하고, 같은 트리에서 Lean 4 표현을 출력** | 정해진 문장을 다시 LLM에 자유 번역시킬 이유가 없습니다. `→` 방향, `¬` 범위, 사람 ID, 숫자 단위를 코드로 일관되게 보존할 수 있습니다. 다만 **올바르게 출력된 식이 원래 말을 올바르게 이해한 식인지는 별도 평가**해야 합니다. |

**바로 쓸 파일:** [40개 자료의 근거표 CSV](aside_attachments/evidence.csv) · [MT 발화별 정답 예시 JSON](aside_attachments/mt-example.json) · [Lean 4 전제 예시](aside_attachments/mt-premises.lean) · [명제식 동치 채점기](aside_attachments/check-translation.mjs)

## 2. 단계별 자료 표

아래는 구현 선택에 영향을 주는 결과입니다. CSV에는 자료별 **전체 제목·저자·연도·게재처·입출력 예·표나 절·코드·라이선스·GPU/API 조건·원문 링크**를 넣었습니다. 수치들은 서로 다른 과제의 결과이지, 한국어 MT 대화에서 기대할 정확도가 아닙니다.

### 가. 1단계: 화자, 지시 대상, 생략, 전언

| 방법·자료 | 하는 일과 입출력 예 | 실제로 검증한 것 | 2주 활용·출처 |
|---|---|---|---|
| Tan·Gu·Ling, *Is ChatGPT a Good Multi-Party Conversation Solver?*, Findings of EMNLP 2023 | 영어 다자 Ubuntu IRC. 발화 번호·화자 → 누구에게 답했는지 | [§3, §4.4, 표 2: GPT-4 청자 식별 정확도는 화자 제공 82.50%, 미제공 66.02%. 두 조건은 출력 과제도 달라 차이 전체가 화자 표시의 효과는 아니다.](https://aclanthology.org/2023.findings-emnlp.326.pdf) | [논문](https://aclanthology.org/2023.findings-emnlp.326.pdf) · [실제 프롬프트 코드](https://raw.githubusercontent.com/lxchtan/ChatMPC/main/ubuntu_mpc/chatgpt_ar.py). Apache-2.0, 원 실험 유료 API. 발화 번호는 차용하되 ‘이전 한 사람에게 반드시 답함’은 버립니다. |
| Choi·Chen, *SemEval 2018 Task 4: Character Identification on Multiparty Dialogues*, SemEval 2018 | 영어 다자 *Friends* 대본. `I`, `you`, `mom` 같은 **언급 → 인물 ID**. 발화자가 아닌 인물도 정답 가능 | [표 4·6: 시험 언급 2,429개, 전체 인물 설정에서 AMORE-UPF 정확도 74.72%, 인물별 macro-F1 41.05%. 청자 식별도, LLM 성능도 아니다.](https://aclanthology.org/S18-1007.pdf) | [논문](https://aclanthology.org/S18-1007.pdf) · [정답·평가기](https://github.com/emorynlp/semeval-2018-task4). CPU로 평가 형식 차용 가능. `화자`와 `지칭된 사람`을 다른 열로 두는 직접 근거입니다. |
| Cao·Li·Zhu, *Discourse Coherence and Response-Guided Context Rewriting for Multi-Party Dialogue Generation*, ACL 2026 | 영어 다자 IRC. 화자별 문맥과 예시 3개 → **마지막 발화만** 지시어·생략을 보충하고 새 정보는 추가하지 않음 | [부록 B 그림 7, §4.4 표 3: Qwen3-8B 재작성 전후 IRC-16 청자 분류 75.32→84.16%. 복원 문장 정답률이 아니라 간접 지표다.](https://aclanthology.org/2026.acl-long.877.pdf) | [논문·프롬프트](https://aclanthology.org/2026.acl-long.877.pdf). 그림 7만 한국어로 옮길 만합니다. 원 실험 A100 40GB, 저자 코드·라이선스 확인 못 함. |
| Lee·Noh·Lee, *A Testset for Context-Aware LLM Translation in Korean-to-English Discourse Level Translation*, COLING 2025 | 한국어→영어 수제 대화·글. [배포 원문 #6](https://raw.githubusercontent.com/minseye/korean-english-context-aware-translation-dataset/main/dataset/zero_anaphora.jsonl)에는 세 사람이 등장하고 “이 선생님 오늘 못 나오신대요”가 있음 | [§2·부록 A 표 5: 6현상 600문항. 표 2: GPT-4o 제로샷→단계식에서 영형대용어 번역은 사람 평가 2.37→2.68/3, 은어는 2.59→2.58/3. 문맥을 더 준다고 모든 현상이 좋아지지 않았다.](https://aclanthology.org/2025.coling-main.110.pdf) | [논문](https://aclanthology.org/2025.coling-main.110.pdf) · [데이터](https://github.com/minseye/korean-english-context-aware-translation-dataset), CC BY 4.0. 한국어 도전 문항으로 재주석할 수 있지만, 영어 번역을 전언·인물 정답으로 쓰면 안 됩니다. |
| Cervone 외, *Detecting Attribution Relations in Speech*, CLiC-it 2014 / Chungmin Lee, *Evidentials and Epistemic Modal in Korean*, PACLIC 2010 | 영어 2인 전화의 `출처·표지·내용` 주석 + 한국어 `-대/-래` 분석 → 보고자·원출처·내용 주어 분리 | [앞 논문 §3 표 1·2는 전화 4통에서 귀속 관계 223개를 분석한 것으로 자동 정확도가 아니다. 뒤 논문 §3 예 14~19는 전언 원출처가 생략되거나 문장 주어와 다를 수 있음을 보인다.](https://aclanthology.org/2014.clicit-1.22.pdf) | [영어 주석 연구](https://aclanthology.org/2014.clicit-1.22.pdf) · [한국어 연구](https://aclanthology.org/Y10-1023.pdf). 모델 재현 없이 카드 필드에 바로 반영할 수 있습니다. |

**단톡 전처리 규칙:** 한 전송문 안의 줄바꿈은 같은 메시지로 읽습니다. 반면 같은 사람이 연달아 보낸 두 메시지는 **합칠 후보**일 뿐입니다. [심현 외의 한국어 카카오톡 오픈방 연구(2025, §3-1·3-2)는 동일인이 같은 분에 연속 전송한 메시지를 합쳤고, TIDES 팀 1 원본에서도 연속 전송과 한 메시지 안 줄바꿈을 둘 다 확인할 수 있습니다.](https://doi.org/10.9728/dcs.2025.26.11.3269) 하지만 그 병합이 명제의 뜻을 보존한다는 평가 결과는 아닙니다. **원 ID는 남기고**, `ㅇㅇ`는 수신 확인인지 동의인지, `ㄱㄱ`는 개인 의향인지 집단 제안인지 뒤 문장까지 보고 정하는 편이 맞습니다.

### 나. 1단계 시험 데이터: 한국어 단톡을 실제로 구할 수 있는가

| 우선순위·자료 | 무엇을 받을 수 있나 | 내려받는 방법과 한계 |
|---|---|---|
| **1. TIDES**. Heechan Lee 외, COLM 2026, [논문](https://proceedings.colm.cc/paper_files/paper/2026/file/9ad996b5c45130de2bc00b60d8607904-Paper-Conference.pdf), arXiv:2608.01724 | [§3.1 및 저장소: 실제 한국 대학 프로젝트 12팀, 팀당 3~5명. 한국어 주사용 7팀 중 팀 3을 제외한 **1·2·6·7·9·10번 팀의 채팅 파일**을 쓸 수 있습니다. 75,971은 카톡 메시지가 아니라 회의 발화 수입니다.](https://proceedings.colm.cc/paper_files/paper/2026/file/9ad996b5c45130de2bc00b60d8607904-Paper-Conference.pdf) | [저장소](https://github.com/cstl-kaist/TIDES_dataset)에서 `Team_N/chat/`의 TXT·CSV 다운로드. [팀 1 실제 TXT](https://raw.githubusercontent.com/cstl-kaist/TIDES_dataset/main/Team_1/chat/Team1_chat_anonymized.txt)는 로그인 없이 열립니다. [저장소 MIT 문구는 소프트웨어·동반 문서를 가리키며 데이터카드에는 별도 라이선스 필드가 없습니다. 잔존 간접식별자 주의도 명시합니다.](https://raw.githubusercontent.com/cstl-kaist/TIDES_dataset/main/LICENSE) **로컬에서 시험하고 원문 재배포·외부 API 전송은 피하세요.** |
| **2. 국립국어원 온라인 대화 말뭉치 2021**. 박일섭 외, 국립국어원 2021·배포 설명서 2022 | [구축보고서 표 3-2(p.62)의 3~6인 대화 27,555건은 **구축 단계 수치**입니다. 배포 설명서 pp.1~4에서 다자 파일은 `MMRW21*.json`, 2인 파일은 `MDRW21*`로 구별됩니다.](https://korean.go.kr/common/download.do?file_path=reportData&c_file_name=63185785-42a5-4276-8e96-c0a833824a2d.pdf&o_file_name=2021%EB%85%84%20%EC%98%A8%EB%9D%BC%EC%9D%B8%20%EB%8C%80%ED%99%94%20%EC%9E%90%EB%A3%8C%20%EC%88%98%EC%A7%91%20%EB%B0%8F%20%EC%A0%95%EC%A0%9C_%EA%B2%B0%EA%B3%BC%20%EB%B3%B4%EA%B3%A0%EC%84%9C.pdf) | [신청 목록](https://kli.korean.go.kr/request/corpusRegist.do?lang=ko) → 본인 인증·목적 신청 → 승인·약정 → 다운로드. [승인 목적·제3자 이용 제한이 있고, 공개 결과물에 원문을 싣는 것과 결과 공개 전 승인에 제약이 있습니다.](https://kli.korean.go.kr/request/corpusRegist.do?lang=ko) 설명서·약관은 확인했지만 승인 후 원본 전체는 내려받지 않았습니다. |
| **3. AI Hub 한국어 SNS 멀티턴 대화 데이터 71694**. 2023 구축, 2024 공개판 | [공식 카드 ‘화자별 구축 규모’: 3인 **293,515발화(9.04%)**. 세션 수가 아닙니다. 2·3인 SNS 문체를 반영해 제작했고 화자·턴·화행·슬롯이 있습니다. 자연 발생 단톡 원본이나 참석 명제 정답은 아닙니다.](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71694) | [데이터 카드](https://aihub.or.kr/aihubdata/data/view.do?dataSetSn=71694)에서 신청·승인 후 웹 또는 [공식 Shell](https://www.aihub.or.kr/devsport/apishell/list.do)로 다운로드. [국내 거주 대한민국 국적자·국내 이용, 학습용 및 승인 목적, 해외 서버·클라우드 전송과 재배포 제한이 있습니다.](https://aihub.or.kr/intrcn/guid/usagepolicy.do?currMenu=151&topMenu=105) 평가 전용이면 신청 목적에 명시하세요. 원본 전체 다운로드는 확인 못 했습니다. |

**선택:** 승인 대기 없이 TIDES에서 **입력**을 확보하고, 두 사람이 독립적으로 **정답**을 붙이는 것이 가장 현실적입니다. 공개 시연·유료 API 비교에는 팀이 직접 만든 예시를 사용하세요. TIDES의 회의 화행 정답도 “어떤 사람이 어떤 조건에서 참석한다”의 정답은 아닙니다.

### 다. 2단계: 정해진 형식의 단순 문장

| 방법·자료 | 입력 → 출력 | 검증 방법·수치 | 우리가 쓸 부분 |
|---|---|---|---|
| Fuchs·Kaljurand·Kuhn, *Attempto Controlled English for Knowledge Representation*, Reasoning Web 2008 | 제한된 영어 → 담화표현(DRS) → FOL. 허용한 어휘와 문장 구조로 해석을 고정 | [§2.8~2.11, §3.1은 문법·해석과 동작하는 파서의 근거입니다. 임의의 한국어 대화를 바르게 재작성할 확률을 측정한 연구는 아닙니다.](https://attempto.ifi.uzh.ch/site/pubs/papers/reasoningweb2008_fuchs.pdf) | [논문](https://attempto.ifi.uzh.ch/site/pubs/papers/reasoningweb2008_fuchs.pdf) · [APE](https://github.com/Attempto/APE), LGPL, CPU. 영어 파서를 붙이지 말고 **한국어 틀만 작게 설계**하세요. |
| Mausam 외, *Open Language Learning for Information Extraction*, EMNLP-CoNLL 2012 | 영어 비대화 문장 → 관계와 인자 + `AttributedTo` 또는 `ClausalModifier(if…)` | [§4: 두 문맥 필드의 개발 세트 정밀도 약 98%. 전체 추출 재현율이나 한국어 단톡 정확도가 아닙니다.](https://aclanthology.org/D12-1048.pdf) | [논문](https://aclanthology.org/D12-1048.pdf) · [OLLIE](https://github.com/knowitall/ollie). 비상업 조건의 영어 구현. 삼중항만 남겨 **조건·전언을 사실로 바꾸지 않는 설계**를 차용합니다. |
| Kevin Lin·Patrick Xia·Hao Fang, *Few-Shot Adaptation for Parsing Contextual Utterances with LLMs*, Findings of IJCNLP-AACL 2023 | 영어 이용자↔일정 시스템. 이전 발화와 현재 발화 → 독립 문장 → 일정 프로그램. 재작성 프롬프트 예시 8개 | [부록 D, 표 1: SMCalFlow-EQ에서 ICL 프로그램 완전일치율은 이전 발화를 직접 준 경우 51.8%, 모델 재작성 후 65.3%, 사람 재작성 후 76.2%. 재작성 자체의 BLEU 93.6과는 다른 지표입니다.](https://aclanthology.org/2023.findings-ijcnlp.31.pdf) | [논문](https://aclanthology.org/2023.findings-ijcnlp.31.pdf) · [MIT 코드](https://github.com/microsoft/few_shot_adaptation_for_parsing_contextual_utterances_with_llms). 원 실험 GPT-3.5 계열 유료 API. **모델 문장 대 사람 문장** 비교를 가져올 가치가 큽니다. |
| Jo 외, *Multi-User MultiWOZ*, Findings of EMNLP 2023 | 영어 사용자 2명+시스템. 두 명이 따로 말한 지역·가격·시설 → 하나의 호텔 요청 | [§5.1~5.2 표 4: BART-large 제공 슬롯값 재현율 95.4%, 요청 슬롯명 재현율 92.5%, 환각률 16.5%. 마지막 값은 추출 개체 정밀도의 보수이지 ‘환각한 대화 비율’이 아닙니다.](https://aclanthology.org/2023.findings-emnlp.213.pdf) | [논문](https://aclanthology.org/2023.findings-emnlp.213.pdf) · [MIT 데이터](https://github.com/yohanjo/multiuser_multiwoz). 원 학습 V100, 데이터 열람 CPU. 두 사람의 **집단 요청 하나**가 정답인 점은 우리와 반대입니다. 개인 조건은 합치면 안 됩니다. |
| Meng 외, *DialogUSR*, Findings of EMNLP 2022 / Inoue 외, *Meeting Decision Tracker*, AACL-IJCNLP 데모 2022 | 중국어 한 이용자의 복합 발화 → 의도별 독립 질문 / 일본어 실제 다자 회의의 결정 발화 → 독립 문장 | [DialogUSR 표 1의 97.90은 **하위 질의 개수** 일치, EM Avg.는 71.45. 일본어 연구 §3.1·3.3은 두 원어민이 정답을 교차검토했고, 시험 190개에서 표 3의 문장 흐름은 2.53/3, 정답 의미 유사성은 1.90/3이었습니다.](https://aclanthology.org/2022.findings-emnlp.234.pdf) | [중국어 논문·MIT 코드](https://github.com/MrZhengXin/multi_intent_2022) · [일본어 논문](https://aclanthology.org/2022.aacl-demo.10.pdf). 원 학습 각각 A100 여러 장/P100 한 장. **독립된 의도만 나누고**, `A와 B가 오면 C`는 하나로 유지합니다. |

**최소 문장 틀은 다음 여섯 가지면 충분합니다.** `조건`은 별도 문장으로 떼지 말고 해당 카드에 붙입니다. [Purver·Ehlen·Niekrasz의 영어 다자 회의 연구 *Shallow Discourse Structure for Action Item Detection*(ACTS 2006, §4)도 업무·담당·기한·합의를 따로 주석했습니다. 한 회의에서 두 주석자 일치도 κ는 기한 .86, 담당 .77, 합의·설명 .73이었습니다.](https://aclanthology.org/W06-3405.pdf) 이는 자동 추출 정확도가 아닙니다.

| 카드 종류 | 팀이 출력할 한국어 문장 예 | 지켜야 할 구분 |
|---|---|---|
| 1) 질문 | `[질문] MT1에 참석할 사람은 누구인가?` | 전제 없음 |
| 2) 진술·의향 | `[의향] 만약 수빈이 MT1에 참석하면, 지현은 MT1에 참석한다.` | `의향/확정/가능` 구별. 무조건이면 조건 칸을 비움 |
| 3) 전언 | `[전언] 조교는 교수가 MT1에 참석하지 못한다고 전한다. 원출처는 미상이다.` | 보고됨과 내용이 참임을 구별 |
| 4) 역할 | `[담당] 지현은 숙소 예약을 담당한다. 기한은 목요일이다.` | 제안자·담당자·완료 여부 구별 |
| 5) 일정 | `[예정] 팀 회의는 금요일 19시에 열린다.` | 후보 일정과 확정 일정 구별. 연·월·일을 지어내지 않음 |
| 6) 조건부 합의 | `[합의] 비가 오면, 지현과 준호는 실내 장소를 선택하기로 합의했다.` | 누가 동의했는지 명시. 한 사람의 “그러자”를 전원 합의로 확대하지 않음 |

### 라. 3단계: 직접 번역, 예시 학습, 미세조정, 오류 보정 비교

다음 연구는 모두 **영어 비대화** 실험입니다. 같은 ‘정확도’라는 말 아래 **식의 문법, 결론 라벨, 식의 의미 동치**가 섞여 있어 구분했습니다.

| 방법·자료 | 입력 → 출력 | 원문 수치와 의미 | 2주 판단 |
|---|---|---|---|
| Han 외, [*FOLIO*](https://aclanthology.org/2024.emnlp-main.1229.pdf), EMNLP 2024 | 이야기의 전제·결론 → FOL, GPT-4 제로샷 대 8-shot | [§4.2·5.2 표 5: 한 사례의 **모든 식 문법 통과** 86.1→93.9%, 엔진이 낸 **결론 라벨 정답** 51.7→63.8%. 문장별 식 동치율은 측정하지 않았습니다.](https://aclanthology.org/2024.emnlp-main.1229.pdf) | [학회 정답 ZIP](https://aclanthology.org/attachments/2024.emnlp-main.1229.data.zip)은 CPU로 열람 가능, 원 실험 유료 API. ZIP·GitHub 구판·HF판의 접근 및 라이선스 표시가 달라 판본을 기록하세요. |
| Yang 외, [*Harnessing the Power of Large Language Models for Natural Language to First-Order Logic Translation*](https://aclanthology.org/2024.acl-long.375.pdf), ACL 2024 | LogicLLaMA-13B 직접 지도학습 / GPT-3.5 초안 지도보정 / RL 보정 → FOL | [표 3: MALLS 1K에서 LE .916/.918/.924. §4.3·부록 C 및 채점 코드는 리터럴을 유리하게 대응시킨 진리표 일치도를 사용해, 사람을 고정한 완전 동치나 양화사 보존을 보장하지 않습니다.](https://aclanthology.org/2024.acl-long.375.pdf) | [코드](https://github.com/gblackout/LogicLLaMA) Apache-2.0, [MALLS 데이터](https://huggingface.co/datasets/yuan-yang/MALLS-v0) CC BY-NC 4.0. 부록 D 지도학습 약 5 GPU시간/4090, RL 약 50 GPU시간/A100. 재학습보다 자유변수·누락·잘못된 `↔` 오류를 차용하세요. |
| Olausson 외, [*LINC*](https://aclanthology.org/2023.emnlp-main.313.pdf), EMNLP 2023 | 예시 8개, 문장별 FOL → Prover9 형식 | [§3~5·그림 3: 오류 항목 제외 후 구 FOLIO 182문제에서 GPT-4 10회 다수결의 **라벨** 정확도 LINC 72.5%, CoT 75.3%. §5.1의 GPT-4 생성 문법 오류 13%는 별도입니다.](https://aclanthology.org/2023.emnlp-main.313.pdf) | [코드·기존 출력](https://github.com/benlipkin/linc) 공개, 재배포 라이선스 확인 못 함. 원 GPT는 유료. `사람` 타입 누락, 같은 술어의 인수 개수 불일치를 검사할 근거입니다. |
| Pan 외, [*Logic-LM*](https://aclanthology.org/2023.findings-emnlp.248.pdf), Findings of EMNLP 2023 | 예시로 식 생성 → 풀이기 오류 메시지로 재작성 | [§3.3·표 3·그림 4: FOLIO GPT-4 보정 전→최대 3회 후 **실행률** 79.9→85.8%, **실행 가능 항목 중 라벨 정확도** 80.4→79.9%. 비교 방향 반전은 실행돼도 틀립니다.](https://aclanthology.org/2023.findings-emnlp.248.pdf) | [MIT 코드](https://github.com/teacherpeterpan/Logic-LLM), 기존 출력 CPU·새 생성 유료 API. 오류 보정이 원문에 없는 전제를 추가하도록 허용하면 안 됩니다. |
| Ye 외, [*SatLM*](https://proceedings.neurips.cc/paper_files/paper/2023/file/8e9c7d4a48bdac81a58f983a64aaf42b-Paper-Conference.pdf), NeurIPS 2023 | 수학 문장 → 주석이 달린 선언형 등식·부등식 → Z3 | [§3.1~3.2, 표 1·5·8: GSM-SYS 547개, 8-shot greedy에서 전체 문제 정답률 69.4%, 응답률 90.0%, 응답 중 정답률 77.1%. 부록 G 그림 7은 합계 조건을 빠뜨린 사례입니다.](https://proceedings.neurips.cc/paper_files/paper/2023/file/8e9c7d4a48bdac81a58f983a64aaf42b-Paper-Conference.pdf) | [MIT 코드·프롬프트](https://github.com/xiye17/SAT-LM). 원 모델은 종료됐지만 출력 캐시는 열람 가능. 생성된 프로그램을 그대로 실행하기보다 **검사한 수치 AST**만 넘기세요. |
| Putra 외, [*NL2LOGIC: AST-Guided Translation of Natural Language into First-Order Logic with Large Language Models*](https://aclanthology.org/2026.findings-eacl.317.pdf), Findings of EACL 2026 | 자연어 → 연산자·하위절 AST → 결정적으로 Z3/SMT-LIB 출력 | [§4, 표 1·3: Qwen2.5-7B의 FOLIO 문법 통과율 .94에 비해 NLI 라벨 정확도는 .37입니다. 내재적 부정과 연산자 순서가 오류 사례입니다.](https://aclanthology.org/2026.findings-eacl.317.pdf) | [MIT 구현](https://github.com/peng-gao-lab/nl2logic). **가장 가까운 설계 선례**입니다. 팀은 자유문 재귀 파싱까지 구현하지 않고 2단계 카드에서 바로 AST를 만들면 됩니다. |

### 마. 이미 확인한 일곱 자료에서 가져올 것만

- **1·2단계:** [AutoConcierge §3.1은 영어 식당 설명 500개에서 예시 11개로 ‘올바른 인자가 붙은 술어’ 89.33%를 보고합니다.](https://arxiv.org/html/2303.08941v2) 여기서는 **허용 술어와 인자를 모두 덮는 예시 구성**만 차용하세요. [AutoManager의 검토 전 후보와 반영 상태 구분, GroupTravelBench의 원래·추정·변경된 선호 구분](https://arxiv.org/html/2505.06438v2)도 카드에 유용합니다. [Lim 외 2026의 일본어 다자 LINE 자료는 arXiv판 표 2·3에서 최초 제안자 F1 .99, 선호 근거 속성 Positive-F1 .38로 차이가 컸습니다.](https://arxiv.org/pdf/2601.05582) **누가 말했는지**와 **왜 그랬는지**를 한 점수로 묶지 마세요.
- **3단계:** [Hao 외 §3.3·부록 G.1에서는 예산값·비교 방향·제약 이름을 보존하는 패턴](https://arxiv.org/html/2404.11891v3)만 가져오면 됩니다. [LeanReasoner §5.1 표 1에서 FOLIO 40문제의 사람 채점 형식화 정답률은 GPT-4 기본 예시 60%, 줄별 주석 예시 75%였습니다. 공개 구현은 **Lean 3.50.3**입니다.](https://arxiv.org/html/2403.13312v1) [*Do LLMs Game Formalization?*은 ICLR 2026 워크숍 논문으로, §4.3 표 6에서 수정 금지에도 GPT-5가 FOLIO 609회 중 73회 공리를 추가했습니다.](https://arxiv.org/html/2604.19459v1) 따라서 **원문 근거와 전제 목록을 고정한 뒤 인계**하세요.

## 3. MT 예시를 1→2→3단계로 바꾼 결과

### 가. 발화별 변환

아래는 **제가 만든 수작업 예시 정답**이지 모델 실행 결과가 아닙니다. `S, J, H, P`는 각각 **이번 금요일 MT에 수빈·지현·준호·교수가 참석할 예정**이라는 명제입니다. 실제 행사 후의 출석 기록과 구별합니다.

| 원 발화 | 1단계: 누가 무엇을 뜻했나 | 2단계: 통제 문장 | 3단계: 출력 |
|---|---|---|---|
| u1 민수: “이번 주 금요일 MT 갈 사람?” | 민수가 방 전체에 묻고, 뒤 발화가 참조할 행사 `MT1`을 제시. 메시지 날짜가 없어 절대 날짜는 미상 | `[질문] MT1에 참석할 사람은 누구인가?` | **전제 없음**. 민수가 간다는 뜻도 아님 |
| u2 지현: “수빈이 가면 나도 감” | `나=지현`, 생략된 목적지=`MT1`. 수빈의 참석을 조건으로 한 의향 | `[의향] 만약 수빈이 MT1에 참석하면, 지현은 MT1에 참석한다.` | `S → J` |
| u3 수빈: “ㅇㅇ 교수님 안 오시면 ㄱㄱ” | 이 답변에서는 `ㄱㄱ`를 수빈 자신의 참석 의향으로 읽음. `ㅇㅇ`만 떼어 무조건 승낙으로 보지 않음 | `[의향] 만약 교수가 MT1에 참석하지 않으면, 수빈은 MT1에 참석한다.` | `(¬P) → S`. 맥락상 집단 제안과 구별할 수 없으면 보류 |
| u4 준호: “지현이랑 수빈이 둘 다 가면 나도” | `나=준호`, 생략된 행동=`MT1 참석`. ‘둘 다’가 하나의 조건 | `[의향] 만약 지현과 수빈이 모두 MT1에 참석하면, 준호는 MT1에 참석한다.` | `(J ∧ S) → H`. 두 개의 독립 규칙이 아님 |
| u5 조교: “교수님 이번엔 못 오신대요” | **보고자=조교, 원출처=미상, 내용 주어=교수**, 전언 표지=`-대요`. 교수가 직접 말했다는 근거는 없음 | `[전언] 조교는 교수가 MT1에 참석하지 못한다고 전한다. 원출처는 미상이다.` | 내용 후보 `¬P`. **전언을 채택할 때만** 전제에 추가 |

**기본 출력은 조건식 3개입니다.** 이 상태에서는 교수의 불참이 확인되지 않았습니다. 팀이 원하는 시연에서는 “조교의 전언 내용을 채택하며, 참석 불가를 이번 행사의 불참 예정으로 읽는다”를 표시하고 `¬P`를 네 번째 전제로 넘기면 됩니다. 마찬가지로 u2~u4는 **발화 시점의 조건부 의향을 계획 규칙으로 쓰는 것**이지 실제 참석을 보장하는 법칙은 아닙니다. 이 두 가정을 드러내는 것이 단순 요약과의 중요한 차이입니다.

### 나. `→`와 `↔`, 수량과 금액을 구분하는 규칙

1) **“수빈이 가면 나도 감”은 기본적으로 `S → J`입니다.** 수빈이 안 가도 지현이 다른 이유로 갈 수 있습니다. 그 경우 원문과 `S → J`는 모순되지 않지만 `S ↔ J`는 거짓입니다. 반대로 “나는 **수빈이 갈 때만** 간다”는 `J → S`입니다. 두 방향을 모두 명시하거나 두 발화가 각각 뒷받침할 때만 `↔`를 냅니다. [Grusdt·Liu·Franke, *Testing the influence of QUDs on the occurrence of Conditional Perfection*, ELM 2023, §1~4는 조건문 강화가 문맥에 따라 나타나는 해석이며 두 행동 실험의 근거도 부분적이라고 보고합니다.](https://journals.linguisticsociety.org/proceedings/index.php/ELM/article/view/5413) 이를 한국어 `-면`의 고정 규칙으로 쓰면 안 됩니다.

2) **인물과 행사가 고정된 MT에는 명제논리로 충분합니다.** 반면 “모든 조장은 자기 팀원을 확인한다”처럼 사람이 변수로 바뀌고 관계가 반복되면 `Person`, `Team`, `Member`와 `∀` 같은 1차 논리 표현이 유리합니다. **숫자가 나온다는 이유만으로 일반 FOL 전체를 구현할 필요는 없습니다.** 인원·가격에는 타입이 있는 수치 비교를 추가하세요.

| 원문 | 먼저 정해야 할 뜻 | Lean 4에 넘길 표현 예 |
|---|---|---|
| “세 명 이상이면 갈래” | 누구를 세는가? 화자 포함인가? 관심 표시 인원인가, 이미 참석을 확정한 인원인가? | **다른 확정 참석자 수**라는 근거가 있을 때만 `3 ≤ otherConfirmed → willAttend`. 기준 미상이면 보류 |
| “2만 원 이하면 가능” | 1인당 금액인지 총액인지, 원화인지. **가능**은 참석 확약이 아님 | 1인 부담금이라는 근거가 있으면 `feePerPersonKRW ≤ 20000 → canAttend` |
| “모든 팀원이 오면 회의한다” | 전체 팀원 명부와 행사 고정 여부 | 고정 명부면 참석 명제의 `∧`; 열린 명부면 `(∀ x : Person, Member x → Attends x) → HoldMeeting` |

3) **Lean 인계 형식:** `원 발화 ID → 카드 ID → 타입이 있는 식 트리 → Lean 표현`을 보존하세요. 예를 들어 u4는 `imp(and(jihyeon, subin), junho)`이고 Lean에서는 `variable (h4 : (jihyeon ∧ subin) → junho)`입니다. u5는 기본 가설 목록에 없고, 전언 채택용 별도 목록에만 둡니다. [Lean 4 공식 문서 *Theorem Proving in Lean 4* 3·4장과 *Language Reference: Natural Numbers*에서 `Prop`, 명제 연결자, 양화사, `Nat` 표현을 확인했습니다.](https://lean-lang.org/theorem_proving_in_lean4/Propositions-and-Proofs) [첨부 `.lean`](aside_attachments/mt-premises.lean)은 **전제를 넘기는 예시**이며 이번 조사에서 Lean 실행 검사는 하지 않았습니다.

## 4. 2·3단계 정확도를 재는 방법

### 가. 정답 만들기

1) **대화 단위로 먼저 분리합니다.** 2인 2주 기준 제안량은 *개발용 10개, 봉인 시험용 20개 대화 창*, 각 4~8발화입니다. TIDES는 같은 팀 로그를 개발·시험 양쪽에 넣지 않습니다. 실제 한국어 채팅과 팀이 만든 최소대립 예시의 성적도 따로 보고합니다. 수량은 논문 수치가 아니라 팀 작업량 제안입니다.

2) **두 사람이 모델 출력을 보지 않고 독립 주석합니다.** 발화마다 `원문 근거, 보고자, 내용 주체, 사건, 종류, 조건, 부정 범위, 확약 강도, 전언 원출처, 채택 여부`를 적습니다. 그다음 통제 문장과 식을 각각 작성합니다. 불일치 조정 **전**의 일치율을 공개하고, 조정 후에도 두 해석이 타당하면 복수 정답 또는 `보류 정답`으로 둡니다.

3) **틀리기 쉬운 대립쌍을 반드시 넣습니다.** `가면/갈 때만`, `둘 다/둘 중 하나`, `안 온다/안 온대요`, `가능하다/가겠다`, `세 명 이상/세 명 초과`, `2만 원 이하/미만`, `누가 갈래?/내가 갈게`입니다. 사람 이름만 맞히고 조건을 거꾸로 붙인 모델을 잡아낼 수 있습니다.

[이 절차를 권하는 근거는 Brunello 외, *Fixing FOLIO and MALLS*, EMNLP 2026, §2 표 1입니다. 저자 재검수에서 FOLIO 검증의 서로 다른 문장 275개 중 117개, MALLS 테스트 **첫 100개** 중 42개에 잘못된 정답식이 있었습니다. §2.3 표 2에서 정답식과 제시 어휘를 교정하자 GPT-4o-mini의 FOLIO 번역 동치율이 48.4→61.5%로 달라졌습니다. 모델이 좋아진 결과가 아닙니다.](https://aclanthology.org/2026.emnlp-main.576.pdf)

![Brunello 외 EMNLP 2026 표 1 원문: 검수한 문장 수와 잘못된 정답식 수](aside_attachments/annotation-audit-table1.png)

### 나. 채점표

| 평가 항목 | 채점 방법 | 놓치지 않을 오류 |
|---|---|---|
| **2단계: 필드 보존** | `(발화 ID, 필드명, 값)` 묶음의 micro-정밀도·재현율·F1. 사람, 사건, 조건, 부정, 보고자, 원출처는 항목별로도 표시 | `교수`를 보고자로 오인하거나 ‘둘 다’ 중 한 사람을 누락 |
| **2단계: 카드 전체 정답률** | 한 발화의 정답 카드 집합과 예측 카드 집합이 모두 맞아야 1점. 조사·띄어쓰기 대신 ID, 술어, 상태, 조건, 근거로 비교 | 자연스러운 문장이지만 질문을 사실로 바꾸거나 제안을 합의로 바꿈 |
| **3단계: 문법·타입** | 전체 입력 중 AST 검사 성공률과 Lean 타입 검사 성공률을 따로 기록. 미등록 인물, 인수 개수, `Nat/Prop` 혼동 검사 | 컴파일 성공을 의미 정답으로 발표하는 오류 |
| **3단계: 의미 동치** | 인물·행사·술어 사전을 고정하고 명제식의 모든 진릿값 배정을 비교. 다른 배정이 하나라도 있으면 반례와 함께 오답. 산술은 동일 단위·도메인에서 두 식이 달라질 수 있는지 별도 검사 | `S→J`를 `J→S`로 뒤집거나, 사람 이름을 바꾼 식에 점수를 주는 오류 |
| **보류·근거·전언 정책** | `보류가 정답인 경우를 맞힌 비율`, `전체 중 식을 낸 비율`, `낸 식 중 정답률`, `전체 입력 기준 정답률`을 함께 제시. 질문·미확인 전언을 전제로 잘못 추가한 건수도 별도 공개 | 전부 보류해 정확도가 높아 보이거나, 내용식 `¬P`는 맞지만 무단으로 채택한 경우 |
| **오류 위치 분리** | ① 사람 정답 카드→코드 변환, ② 모델 카드→같은 코드 변환, ③ 대화→LLM 직접 논리식 기준선을 **같은 봉인 시험셋**으로 비교 | 1·2단계가 주체를 잘못 읽은 것인지, 3단계가 올바른 카드를 잘못 출력한 것인지 구별 |

[첨부 채점기](aside_attachments/check-translation.mjs)에서는 원자 4개의 16가지 배정으로 확인했습니다. **논리곱의 순서만 바꾼 식은 동치**, 함의 반전·양방향 강화·부정 누락·인물 교체는 각각 반례가 나왔습니다. 이는 **채점기 자체 시험 5개**이지 한국어 모델 성능이 아닙니다. 이 작은 채점기는 수량·양화사·전언 채택 정책까지 검사하지 않습니다.

## 5. 남은 질문과 찾지 못한 곳

### 가. 무엇을 아직 주장할 수 없는가

1) **한국어 자연 단톡에서 개인별 조건·전언 출처·명제식까지 함께 채점할 공개 정답은 확인 못 했습니다.** ACL Anthology·arXiv·GitHub에서 `Korean multi-party dialogue coreference resolution`, `Korean group chat referent resolution LLM`, `MALLS Korean first-order logic`, `한국어 다자 대화 논리`를, AI Hub·국립국어원·KCI에서 `한국어 SNS 다자 대화`, `메신저 말뭉치 3인 이상`, `카카오톡 메시지 분절`, `카카오톡 ㅇㅇ ㄱㄱ`를 확인했습니다. 다자 원문, 지칭 정답, 한국어 문맥 사례, 영어 논리 정답은 각각 찾았지만 이 네 가지가 결합된 평가셋은 확인하지 못했습니다.

2) **로컬 모델의 한국어 단톡 정확도와 속도는 실측 전입니다.** [Ollama 공식 문서는 JSON 스키마 출력을 지원하고, Qwen2.5-7B-Instruct는 한국어 지원·Apache-2.0이며 Ollama의 해당 양자화 파일은 4.7GB입니다.](https://docs.ollama.com/capabilities/structured-outputs) 이는 필요한 전체 메모리나 정확도가 아닙니다. 첫날 팀 노트북에서 짧은 대화로 속도와 인물 바꿔치기부터 확인하세요. 실패하면 모델 학습에 들어가기보다 지원 문장 틀을 줄이는 편이 낫습니다.

3) **“세계 최초”는 확인할 수 없습니다.** 다자 문장 재작성도, AST를 거친 논리식 출력도 선례가 있습니다. 발표에서 방어할 수 있는 차별점은 **“한국어 단톡에서 개인별 조건과 전언 근거를 보존하고, 어떤 가정을 채택했는지 바꾸어도 원 발화까지 추적할 수 있다”**입니다.

### 나. 두 사람의 마감선

```visual
<!doctype html><html lang="ko"><head><title>두 사람의 12월 구현 일정</title><style>
body{margin:0;color:var(--foreground);font:14px/1.5 var(--font-sans)}
dl{margin:0}dl>div{display:grid;grid-template-columns:96px 1fr;gap:12px;padding:9px 0;border-bottom:1px solid var(--border)}
dt{font-weight:600;font-variant-numeric:tabular-nums}dd{margin:0}strong{color:var(--chart-1)}small{display:block;color:var(--muted-foreground);font-size:12px}
</style></head><body><dl>
<div><dt>12/2~12/4</dt><dd>두 사람: 인물·행사 사전, 여섯 문장 틀, 전언 채택 기준 합의. 시험 팀과 대화 창부터 봉인.</dd></div>
<div><dt>12/5~12/10</dt><dd>A: 메시지 파서와 발화별 JSON 프롬프트. B: 통제 문장·AST·Lean 출력기. 두 사람 모두 독립 주석.</dd></div>
<div><dt>12/11~12/16</dt><dd><strong>핵심 기능 마감.</strong> 정답 조정, 직접 번역 기준선 비교, MT의 전언 보류·채택 두 출력과 반례 시연.</dd></div>
<div><dt>12/17~12/20</dt><dd>코드 마감. 고정 시험셋 재실행, 원문 없는 공개 예시, 사용 조건·오류표·재현 명령 정리.</dd></div>
</dl></body></html>
```

**12월 16일의 성공 기준은 높은 정확도 숫자 하나가 아닙니다.** `수빈이 가면 나도 감`에서 역조건을 만들지 않고, `교수님 못 오신대요`에서 원출처를 지어내지 않으며, 네 번째 전제 `¬P`가 **누구의 어떤 말을 근거로 어떤 가정 아래 들어갔는지** 화면에서 보여주면 프로젝트의 핵심을 입증할 수 있습니다.
