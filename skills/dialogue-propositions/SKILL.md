---
name: dialogue-propositions
description: 대화(사람끼리의 대화, 사용자와 LLM의 작업 세션)를 메시지마다 명제로 저장하고, 무엇이 정해졌는지를 명제 계산과 Lean 검증으로 근거 메시지와 함께 꺼내는 dialogue-propositions MCP 도구의 사용 순서. 사용자가 지시·결정·정정을 할 때, 세션이 요약(compact)된 뒤 앞에서 정한 것을 다시 확인할 때, 대화를 주고 "결국 어떻게 돼?", "○○은 가?", "확정이야?", "이게 참이 되려면?", "지시를 어겼어?"를 물을 때 쓴다. 이런 물음에는 직접 추론해 답하지 않고 이 도구로 넣고 판정을 받는다.
---

# 대화 명제 분석 도구 쓰기

dialogue-propositions MCP 서버의 도구를 언제, 어떤 순서로 부를지 정한다. 서버는 LLM을 부르지 않는다. 메시지를 읽는 일과 요청을 식으로 세우는 일은 당신(연결한 에이전트)이 하고, 서버는 그것을 검사하고, 저장하고, 계산하고, Lean으로 검증한다.

## 지킬 것

1. 결론을 직접 짓지 않는다. 판정(확정 참, 확정 거짓, 미정, 전제 충돌), 근거 메시지, Lean 결과는 도구가 돌려준 그대로 전한다. 보류되거나 계산에서 빠진 말(`dropped`, `empty_scope`)이 있으면 그 까닭과 무엇이 있으면 풀리는지만 전하고, 빠진 말로 따로 결론을 짓지 않는다.
2. 실제로 한 말만 읽는다. 말하지 않은 뜻을 짐작해 더하지 않는다.
3. 메시지는 대화에 나온 순서대로 하나씩 넣는다. 앞 메시지를 건너뛰거나 순서를 바꾸지 않는다.
4. 도구가 돌려준 `instructions`(읽는 규칙)와 `schema`(출력 형식)를 따른다. 이 문서와 부딪히면 도구 쪽을 따른다.
5. 세운 식은 `formulation_text`(쉬운 문장)로 사용자에게 보여 주어, 뜻이 맞는지 사용자가 확인하게 한다.

날짜·요일·시각·수량은 `measure_limit`(조건)과 `measure_value`(값)에 같은 사건, 항목, 단위를 쓴다. 금액은 기존 금액 칸을 쓴다. "다 가면"과 "누구 한 명이라도 가면"은 메시지에서 `count`의 `k`를 각각 `"all"`, `"some"`으로 두고 `cmp`는 `ge`로 둔다. 단독 발언이나 결과는 `quantified`에 서술과 사건을 명시하고, "아무도 안 간다"는 `some` 전체를 부정한다. 질문에서는 같은 사건과 서술의 대상 원자만 모아 정수 인원수를 쓴다. `empty_scope`는 셀 사람이 없어 계산에서 빠진 문장이다.

## 1. 대화 고르기

1. `list_dialogues`로 있는 대화를 본다. 다른 도구의 `dialogue`에는 목록의 `name`을 넘긴다.
2. 이어 쓸 대화가 없으면 `create_dialogue`로 만든다. 이름은 영문, 숫자, `_`, `-`만 쓴다(예: `session-1213`).
3. 작업 세션 하나에는 대화 하나를 쓴다. 다른 세션과 섞지 않는다.

## 2. 메시지 넣기 (`add_message`)

언제 넣나
- 작업 세션: 사용자가 지시, 결정, 정정을 하면 그 메시지를 넣는다. 그 지시에 대한 당신의 답이 무엇을 하겠다거나 무엇이 맞다고 말하면 그 답도 넣는다. 도구 출력이 판단의 근거가 되면 그것도 넣는다.
- 사람끼리의 대화: 사용자가 대화를 주면 메시지를 처음부터 모두 넣는다.

`role`은 `human`(사람), `llm`(LLM 답변), `tool`(도구 출력)이다. 같은 화자의 `role`은 늘 같게 쓴다.

넣는 순서
1. `reads` 없이 부른다.
2. `status`가 `need_read`면 `instructions`를 규칙으로, `input`을 읽을 대상(새 메시지와 앞 문맥)으로 삼아 `schema`에 맞는 JSON 하나를 만든다.
3. 같은 인자에 `reads=[그 JSON]`, `request_id=받은 request_id`, `model=당신의 모델 이름`을 더해 다시 부른다.
4. 다시 `need_read`가 오고 `retry`가 있으면, `retry`의 오류를 고친 JSON 전체를 `reads` 끝에 더하고 새로 받은 `request_id`를 넘겨 다시 부른다. 앞 JSON은 지우지 않는다.
5. `need_read`에 `stale: true`가 있으면 읽는 사이에 대화가 바뀌어 낸 JSON을 쓰지 않은 것이다. `reads`를 비우고 새 `input`을 처음부터 다시 읽어, 새 `request_id`와 함께 낸다.
6. `status`가 `processed`면 끝이다. `failed`면 `failure.reason`을 사용자에게 알리고, 같은 메시지를 다시 넣지 않는다. 메시지가 보류되어도 대화를 새로 만들어 처음부터 다시 넣지 않는다. 보류는 그대로 두고 알리며, 뒤 메시지에서 풀리면 `revisions`로 푼다.
7. `processed`여도 `result.sentences`에 `status`가 `held`(보류)인 문장이 있으면, 그 문장과 `hold_reason`을 사용자에게 알린다. 정정이 보류되면 앞 지시가 거둬지지 않고 활성 명제로 남는다. 조각을 앞 문장에 묶은 메시지는 조각(`m2.part1` 꼴)이 `no_proposition`, 묶인 문장이 `proposition`으로 나온다. 조각이 `held`로 남아 있으면 묶기가 받아들여지지 않은 것이다.

조각 메시지 묶기
- 조건만 있거나 결과만 있는 메시지(예: 앞에서 "나는 신청할게."라고 한 사람이 이어서 "참가비가 2만 원 이하면.")는 같은 화자의 바로 앞 문장에 붙는 조각이다. 이때는 두 가지를 함께 낸다.
  1. `items`에 지금 메시지의 조각 하나. `kind`는 `held`, `reason`은 "결과 없는 조건 조각"(결과만 있으면 "조건 없는 결과 조각")으로 두고, 읽은 조건이나 결과 칸은 채운다.
  2. `revisions`에 `kind: "merge"` 하나. `prior`는 앞 문장, `replacement`는 앞 문장과 지금 조각을 합친 문장 전체다. `prior`의 `quote`와 `sentence_id`는 `input`이 준 앞 문장의 것을 그대로 쓴다. 앞 문장의 인용은 메시지 전체가 아닐 수 있다.
- `items`를 비우고 `revisions`만 내면 `retry`로 조각을 넣는 모양을 알려 주며 한 번 다시 읽기를 요청한다. 다시 낸 JSON에도 조각이 없으면 묶지 않고, 지금 메시지는 보류되며 앞 문장은 조건 없이 남는다.
- 모양은 [references/reading.md](references/reading.md)의 "다. 조각 메시지 묶기 예"에 있다. 조각 메시지를 처음 만나면 읽는다.

읽을 때 자주 틀리는 곳도 [references/reading.md](references/reading.md)에 있다. `retry`가 오면 읽는다.

## 3. 앞에서 정한 것 다시 꺼내기 (`get_active_premises`)

아래 때에 먼저 부르고, 그 결과를 지금 유효한 지시와 결정으로 삼는다.
- 세션이 요약(compact)된 직후, 또는 오래 쉬었다가 다시 시작할 때
- 사용자가 "아까 뭐라고 했지?", "지금 지켜야 할 게 뭐야?"를 물을 때
- 큰 작업을 시작하기 전

꺼낸 명제를 지시로 따르기 전에 `judge_dialogue`를 불러 전제 충돌(`conflict`)이 없는지 본다. `get_active_premises`는 정정으로 빠진 것만 걸러 주고, 남은 명제끼리 부딪히는지는 보지 않는다. 충돌이 있으면 4장의 전제 충돌대로 한다.

결과 읽기
- `premises`: 지금 유효한 명제. `sentence`(단순 문장), `said_by`(말한 사람), `evidence`(근거 메시지 ID)를 함께 전한다.
- `dropped`: 빠진 문장과 까닭. `corrected`(정정됨), `replaced`(새로 고쳐 씀), `dependency`(기댄 문장이 빠짐). 정정된 옛 지시를 다시 따르지 않는다.
- `atoms`: 원자 ID와 한글 뜻. 사용자에게는 ID 대신 한글 뜻으로 말한다.

## 4. 묻고 판정 받기

요청이 있을 때 (`ask`)
1. 사용자의 요청 문장을 그대로 `request`에 넣고 `formulations` 없이 부른다.
2. `need_formulation`이면 `input`의 원자 목록과 활성 명제만 써서 `schema`에 맞는 식을 세워 `formulations=[그 식]`, `request_id=받은 request_id`로 다시 부른다. `retry`가 오면 고친 식을 끝에 더하고 새 `request_id`를 넘긴다. `stale: true`면 `formulations`를 비우고 새 `input`으로 다시 세운다.
3. 지금 대화의 명제로 옮길 수 없는 요청이면 `kind: "none"`으로 답한다. 그러면 `status`가 `not_formulated`로 오고 `formulation_text`, 판정, Lean 결과는 없다.
4. `status`가 `answered`면 결과를 이 순서로 전한다: `formulation_text` → 판정(`on`, 전해 들은 말을 뺀 `off`가 다르면 둘 다) → 근거 메시지 → Lean 결과(`passed`, 반례가 있으면 반례).

요청 없이 전체를 볼 때는 `judge_dialogue`, 사용자가 식을 직접 주면 `check_formula`, 미정인 것이 "참이 되려면?"이면 `find_condition`을 부른다.

`check_formula`의 `formulation`은 `ask`에 내는 식과 같은 모양이다. 예: `{"kind": "judge", "goal": {"op": "and", "args": [...]}, "premises": null}`. `kind`는 `judge` 또는 `condition`이다.

결과별로 할 말
- 전제 충돌(`conflict`): 결론을 내지 말고, 부딪힌 발언과 그 메시지를 보여 주고 어느 쪽이 맞는지 사용자에게 묻는다. 당신의 답이 사용자의 지시와 부딪힌 것이면 그 답을 바로잡는다.
- `not_formulated`(옮길 수 없는 요청): 지금 대화의 명제로는 옮길 수 없는 요청이라고 알리고 끝낸다. 식을 고쳐 다시 묻지 않는다.
- `verification_failed`(검증 실패), `formulation_failed`(식을 세우지 못함): 결론이 없다고 그대로 알린다.
- 미정: 정해지지 않았다고 말한다. 사용자가 무엇이 있어야 확정되는지 물었거나, 전해 들은 말을 넣고 빼서 결과가 갈렸으면 미정인 쪽의 원자로 `find_condition`을 불러 그 답을 전한다. 무엇이 더 필요한지를 반례를 보고 직접 짓지 않는다.

## 5. 예: 작업 세션에서 요약 뒤 지시 지키기

1. 사용자: "답변에 표는 넣지 말고 문장으로만 써 줘." → `add_message(role="human")`
2. 당신: "알겠습니다. 표 없이 쓰겠습니다." → `add_message(role="llm")`
3. (세션이 요약됨)
4. 다음 답을 쓰기 전에 `get_active_premises` → "답변에 표 넣음: 거짓"이 m1, m2를 근거로 남아 있다 → 표 없이 쓴다.
5. 확실하지 않으면 `ask("답변에 표를 넣어도 돼?")` → 거짓, 근거 메시지, Lean 통과를 확인하고 따른다.
