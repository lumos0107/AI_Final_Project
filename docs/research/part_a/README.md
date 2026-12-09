# 파트 A 조사: 대화 → 단순 문장 → 수학 명제식

[#26 역할 분담](https://github.com/lumos0107/AI_Final_Project/issues/26)에서 lumos0107이 맡은 파트 A를 어떻게 만들지 조사한 결과입니다. 12/2까지의 조사(00~05), 12/3~12/4 확인과 시험(06~08), 12/4 추가 조사(09~11)가 있습니다. 이슈는 [#28](https://github.com/lumos0107/AI_Final_Project/issues/28)입니다.

## 1. 먼저 읽을 것

| 문서 | 내용 |
|---|---|
| [03_part_a_summary.md](03_part_a_summary.md) | 최종 정리. 하려는 것, 가능성 판단, 선행 연구, LLM 구현 방식, 팀이 정할 것 |
| [04_evidence_check.md](04_evidence_check.md) | 03 첫 판의 근거 18곳을 원문과 맞춘 기록 |
| [05_counterexamples.md](05_counterexamples.md) | "같은 연구는 못 찾았다"는 주장의 반례를 더 찾은 기록과 GPT 검토 반영표 |
| [06_remaining_checks.md](06_remaining_checks.md) | 12/3. 03에 남겨 둔 확인 4가지(TIDES 채팅의 참석·일정 대화, KRG 문법 파서, 김군오 2022, 한국어 통제 언어 도구 공개) |
| [07_try_steps_3_4.md](07_try_steps_3_4.md) | 12/4. 3·4단계를 직접 해 보고 조건문 읽는 법 세 가지(A안, B안, 완성안) 비교, Lean, 전언 표지, GPT 검토 |
| [08_llm_first_test.md](08_llm_first_test.md) | 12/4. LLM이 대화를 JSON 칸으로 옮기는 첫 시험(대화 12개, 정답 55항목) |
| [09_dialogue_to_sentence.md](09_dialogue_to_sentence.md) | 12/4 추가 조사. 대화 → 단순 문장의 선행 연구, 방법, LLM 활용 |
| [10_sentence_to_formula.md](10_sentence_to_formula.md) | 12/4 추가 조사. 단순 문장 → 명제식의 선행 연구, 방법, LLM 활용 |
| [11_feasibility_and_plan.md](11_feasibility_and_plan.md) | 12/4. 가능성 판단, 위험, 평가 설계, 일정 제안, 파트 B와 정할 것 |

파트 B와 맞출 것은 03의 4장 사(팀이 정할 것)에 모았습니다.

## 2. 조사 과정

```mermaid
flowchart LR
    A["조사<br>프롬프트"] --> B["세 곳<br>조사"]
    B --> C["종합과<br>대조"]
    C --> D["정리<br>첫 판"]
    D --> E["근거<br>검증"]
    E --> F["반례<br>추가 조사"]
    F --> G["GPT 검토<br>2라운드"]
    G --> H["정리<br>고친 판"]
```

| 차례 | 한 일 | 문서 |
|---|---|---|
| 1 | 같은 조사 프롬프트를 Claude, Aside, GPT 세 곳에 맡김 | [00_research_prompt.md](00_research_prompt.md), [sources/](sources/) |
| 2 | 세 곳의 답을 모으고, 서로 다른 곳과 수치를 원문과 대조 | [01_claude_synthesis.md](01_claude_synthesis.md), [02_three_way_comparison.md](02_three_way_comparison.md), [sources/claude_number_check.md](sources/claude_number_check.md), [sources/aside_gpt_number_check.md](sources/aside_gpt_number_check.md) |
| 3 | 정리 첫 판을 씀 | 03의 첫 커밋 |
| 4 | 첫 판의 근거 18곳을 원문으로 다시 확인. 논문 16편은 모두 실제로 있었고 7곳은 일부 틀림 | [04_evidence_check.md](04_evidence_check.md) |
| 5 | 학술 검색 4곳을 브라우저로 직접 검색하고, GPT에게 웹 검색으로 반례를 찾게 한 뒤 원문으로 다시 확인 | [05_counterexamples.md](05_counterexamples.md), [gpt_review/01_counterexample_answer.md](gpt_review/01_counterexample_answer.md) |
| 6 | 검증 결과를 03에 반영하고 GPT에게 두 번 검토받아 고침 | [03_part_a_summary.md](03_part_a_summary.md), [gpt_review/](gpt_review/) |
| 7 | (12/3~12/4) 03에 남겨 둔 확인 4가지를 하고, 3·4단계와 LLM 칸 채우기를 직접 시험. 3·4단계 가설은 GPT에게 검토받음 | [06](06_remaining_checks.md), [07](07_try_steps_3_4.md), [08](08_llm_first_test.md), [gpt_review/07_*](gpt_review/07_try_steps_3_4_request.md) |
| 8 | (12/4) 대화 → 단순 문장, 단순 문장 → 명제식, 가능성과 진행 방법을 GPT에게 세 갈래로 맡기고, Claude가 한국어 쪽을 따로 찾음. 문서에 쓴 수치는 에이전트 세 개가 원문 PDF와 다시 대조 | [09](09_dialogue_to_sentence.md), [10](10_sentence_to_formula.md), [11](11_feasibility_and_plan.md), [gpt_review/](gpt_review/) |

## 3. 결론 요약

1) 가능성: 첫 판을 참석 문제 하나, 명제논리와 숫자 비교까지로 좁히면 12/16까지 만들 수 있다고 봅니다.
2) 선행 연구: 한국어, 3명 이상의 실제 대화, 조건과 말의 출처를 자동으로 뽑아 보존, 명제식, 정리 증명기 검증의 다섯 요소를 모두 갖춘 연구는 2026-12-02까지 찾은 범위에서 없었습니다. 요소 하나하나에는 선례가 있어서, 차별점은 "실제 한국어 단톡에서 다섯 요소를 자동으로 잇는다"로 말합니다.
3) 구현: LLM은 대화를 읽고 정해진 JSON 칸을 채우는 데까지만 씁니다. 명제식은 코드가 규칙으로 만들고, 결론은 논리 계산과 Lean으로 냅니다.
4) 정확도: 직접 쓴 대화 30~50개로 단계마다 따로 재고, 비교 실험 A~D로 우리 방식이 나은지 봅니다.
5) 12/4 추가: 대화 → 단순 문장은 "LLM이 칸 채우기 + 코드가 템플릿으로 문장", 단순 문장 → 명제식은 "코드 규칙"이 선행 연구에 맞습니다(09, 10). 범위를 지키면 12/16까지 가능하다고 보고, 실제 대화 25~30개를 두 사람이 따로 정답 써서 "LLM이 식을 바로 쓰기"와 비교하는 일정을 제안합니다(11).
6) 12/3~12/4 확인과 시험: TIDES 한국어 채팅에서 참석에 조건이 붙은 조율 묶음 31개를 찾았고, KRG 문법 파서는 단톡 말투를 거의 분석하지 못해 "LLM이 칸 채우기, 명제식은 코드 규칙" 설계를 유지합니다(06). 3·4단계를 직접 해 보고 조건문 읽는 법 세 가지를 비교했습니다(07). LLM 첫 시험에서 GPT는 쉬운 대화 12개의 55항목을 모두 맞혔고 qwen 7B는 42항목을 맞혔습니다. 정답을 Claude 혼자 써서 정확도 수치로는 쓰지 않습니다(08).

## 4. AI를 쓴 방법과 AI가 틀린 곳

1) 쓴 도구
   - Claude Code: 조사, 종합, 정리, 근거 검증. 에이전트를 여러 개 띄워 원문 PDF를 나눠 읽게 함
   - Aside, ChatGPT: 같은 프롬프트로 따로 조사(답은 lumos0107이 붙여 넣음)
   - Codex CLI의 GPT-6.2-Astra(추론 max, 웹 검색): 반례 찾기, 고친 정리 검토 2라운드, 3·4단계 가설 검토(07), 12/4 추가 조사 세 갈래(09~11). 08의 LLM 시험에서는 시험 대상 모델로 씀
2) 사람이 한 일(lumos0107): 조사 범위와 프롬프트 정하기, 세 곳에 맡기기, "근거가 진짜 있는지" 검증 요청, 반영과 추가 조사 지시
3) AI가 틀린 곳
   - Claude가 쓴 03 첫 판: 근거 18곳 가운데 7곳이 원문보다 넓게 쓰였거나 조건이 빠짐(04 2장)
   - Claude가 04에서 "한 건도 못 봤다"고 한 차별점 두 가지: 퍼즐, 신문, 2인 대화 시스템에 선례가 있었음(05 3장)
   - GPT가 낸 반례 21건 가운데 1건은 일부 틀리고 1건은 원문을 열 수 없어 뺌(05 3장)
   - GPT 검토에서 나온 03의 함의 방향 오류, 설계 규칙의 빈틈(05 4장)
   - 12/4 GPT 답 원문(gpt_review/09~11)에서 원문 대조로 바로잡은 곳. 수치가 틀린 곳은 없었고 위치나 표현이 틀림. 09~11 문서에는 바로잡은 내용을 썼고, GPT 답 원문은 그대로 둠
     - E2E 템플릿(Puzikov 2018)을 "수작업" 템플릿이라 함: 원문은 "결정적(deterministic) 템플릿 방식"
     - Hu 2022의 "예시 10개"를 모든 설정에 붙임: 원문은 적은 자료 실험에만 적음
     - Alrahabi 2010의 "§6.2": 원문은 하위 절 없는 6장(166쪽)
     - 정영상 외 2023의 KLUE-NER 결과를 "표 5": 원문은 표 6
     - Brunello 외 2026(EMNLP)의 FOLIO "고유 문장 117/275": 원문은 사례 275개(이야기 73, 결론 202) 중 117개
     - Maheshwari 외 2024의 근거를 "표 I·II": 과제별 대변 정도는 표 I, 표 II는 다른 내용
     - Lee·Choi·Lee 1996(COMPSAC)을 찾지 못했다고 함: 12/3에 Claude가 원문을 확인한 논문(03 3장 가)
   - Claude가 쓴 09 첫 판도 E2E 템플릿을 "사람이 만든 규칙 템플릿"이라 썼다가 대조 뒤 고침
   - 12/4 07의 GPT 검토가 세션이 두 갈래로 돌아 두 번 실행되고, 나중에 끝난 답이 앞의 답을 덮음. 덮인 답은 Codex 세션 기록에서 되살려 둘 다 올림(07 6장)
   - Claude가 07에서 권하고 합친 계획에 넣은 "사람끼리 부정 조건 보류"는 규칙 문장대로면 MT 예의 외부 사실 조건(교수 불참)까지 걸려 대표 시연이 깨짐. 12/7 PR #41 리뷰에서 lgosoup이 짚어 없앰
   - 원문 자체가 어긋난 곳: KoBALT(2025)는 글에 "LLM 20개"라 적었지만 표의 모델은 18개(09 4장 가)

## 5. 파일

```
part_a/
├── README.md
├── 00_research_prompt.md          조사 프롬프트
├── 01_claude_synthesis.md         Claude 조사 종합
├── 02_three_way_comparison.md     세 곳 대조
├── 03_part_a_summary.md           최종 정리
├── 04_evidence_check.md           근거 검증
├── 05_counterexamples.md          반례 추가 조사, GPT 검토 반영표
├── 06_remaining_checks.md        남은 확인 4가지 (12/3)
├── 07_try_steps_3_4.md           3·4단계 해 보기 (12/4)
├── 08_llm_first_test.md          LLM 첫 시험 (12/4)
├── 09_dialogue_to_sentence.md     대화 → 단순 문장 (12/4)
├── 10_sentence_to_formula.md      단순 문장 → 명제식 (12/4)
├── 11_feasibility_and_plan.md     가능성과 진행 계획 (12/4)
├── sources/                       세 곳 조사 원문, 수치 원문 대조, Aside 첨부
└── gpt_review/                    GPT 요청과 답 (01~03: 12/2, 07: 12/4 답 두 개, 09~11: 12/4)
```

06~08의 코드와 결과는 [experiments/part-a-checks/](../../../experiments/part-a-checks/)(06), [experiments/step34-check/](../../../experiments/step34-check/)(07), [experiments/llm-first-test/](../../../experiments/llm-first-test/)(08)에 있습니다.

## 6. 공개 전에 바꾼 것

1) PC 경로는 가렸고, Aside 첨부 링크는 [sources/aside_attachments/](sources/aside_attachments/)로 바꿨습니다.
2) 팀원 이름은 깃허브 아이디로 적었습니다.
3) 작업할 때 쓴 파일 이름(한글)은 영어로 바꾸고, 문서 안의 참조도 함께 바꿨습니다.
4) GPT 검토 요청에 붙였던 문서 본문은 뺐습니다. 그 시점의 판은 커밋 기록에 있습니다. Codex 실행 기록은 올리지 않았습니다.
5) 12/4 GPT 요청(09~11)은 붙인 문서 없이 질문만 있어 그대로 올렸습니다.
6) 06~08(12/3~12/4 기록)은 12/9에 올렸습니다. TIDES 채팅 원문(문서 속 인용, 표본 원문, 판정 메모)과 논문에서 뽑은 글, 남의 웹 페이지는 뺐습니다. 06의 TIDES 예는 원문 대신 꼴만 적었습니다. GPT 실행 로그도 올리지 않았습니다.
