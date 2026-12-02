# 파트 A 조사: 대화 → 단순 문장 → 수학 명제식

[#26 역할 분담](https://github.com/lumos0107/AI_Final_Project/issues/26)에서 lumos0107이 맡은 파트 A를 어떻게 만들지 12/2까지 조사한 결과입니다. 이슈는 [#28](https://github.com/lumos0107/AI_Final_Project/issues/28)입니다.

## 1. 먼저 읽을 것

| 문서 | 내용 |
|---|---|
| [03_part_a_summary.md](03_part_a_summary.md) | 최종 정리. 하려는 것, 가능성 판단, 선행 연구, LLM 구현 방식, 팀이 정할 것 |
| [04_evidence_check.md](04_evidence_check.md) | 03 첫 판의 근거 18곳을 원문과 맞춘 기록 |
| [05_counterexamples.md](05_counterexamples.md) | "같은 연구는 못 찾았다"는 주장의 반례를 더 찾은 기록과 GPT 검토 반영표 |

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

## 3. 결론 요약

1) 가능성: 첫 판을 참석 문제 하나, 명제논리와 숫자 비교까지로 좁히면 12/16까지 만들 수 있다고 봅니다.
2) 선행 연구: 한국어, 3명 이상의 실제 대화, 조건과 말의 출처를 자동으로 뽑아 보존, 명제식, 정리 증명기 검증의 다섯 요소를 모두 갖춘 연구는 2026-12-02까지 찾은 범위에서 없었습니다. 요소 하나하나에는 선례가 있어서, 차별점은 "실제 한국어 단톡에서 다섯 요소를 자동으로 잇는다"로 말합니다.
3) 구현: LLM은 대화를 읽고 정해진 JSON 칸을 채우는 데까지만 씁니다. 명제식은 코드가 규칙으로 만들고, 결론은 논리 계산과 Lean으로 냅니다.
4) 정확도: 직접 쓴 대화 30~50개로 단계마다 따로 재고, 비교 실험 A~D로 우리 방식이 나은지 봅니다.

## 4. AI를 쓴 방법과 AI가 틀린 곳

1) 쓴 도구
   - Claude Code: 조사, 종합, 정리, 근거 검증. 에이전트를 여러 개 띄워 원문 PDF를 나눠 읽게 함
   - Aside, ChatGPT: 같은 프롬프트로 따로 조사(답은 lumos0107이 붙여 넣음)
   - Codex CLI의 GPT-6.2-Astra(추론 max, 웹 검색): 반례 찾기, 고친 정리 검토 2라운드
2) 사람이 한 일(lumos0107): 조사 범위와 프롬프트 정하기, 세 곳에 맡기기, "근거가 진짜 있는지" 검증 요청, 반영과 추가 조사 지시
3) AI가 틀린 곳
   - Claude가 쓴 03 첫 판: 근거 18곳 가운데 7곳이 원문보다 넓게 쓰였거나 조건이 빠짐(04 2장)
   - Claude가 04에서 "한 건도 못 봤다"고 한 차별점 두 가지: 퍼즐, 신문, 2인 대화 시스템에 선례가 있었음(05 3장)
   - GPT가 낸 반례 21건 가운데 1건은 일부 틀리고 1건은 원문을 열 수 없어 뺌(05 3장)
   - GPT 검토에서 나온 03의 함의 방향 오류, 설계 규칙의 빈틈(05 4장)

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
├── sources/                       세 곳 조사 원문, 수치 원문 대조, Aside 첨부
└── gpt_review/                    GPT 요청과 답 3쌍
```

## 6. 공개 전에 바꾼 것

1) PC 경로는 가렸고, Aside 첨부 링크는 [sources/aside_attachments/](sources/aside_attachments/)로 바꿨습니다.
2) 팀원 이름은 깃허브 아이디로 적었습니다.
3) 작업할 때 쓴 파일 이름(한글)은 영어로 바꾸고, 문서 안의 참조도 함께 바꿨습니다.
4) GPT 검토 요청에 붙였던 문서 본문은 뺐습니다. 그 시점의 판은 커밋 기록에 있습니다. Codex 실행 기록은 올리지 않았습니다.
