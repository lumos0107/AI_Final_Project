# 메시지 읽기에서 자주 틀리는 곳

`add_message`가 `retry`와 함께 `need_read`를 돌려주었을 때 읽는다. 규칙의 원본은 도구가 준 `instructions`와 `schema`다.

## 가. 실제로 떨어졌던 곳

| 오류 위치와 까닭 | 뜻 | 고치는 법 |
|---|---|---|
| `items[i].source`: "직접 발언의 출처는 화자입니다" | 직접 한 말인데 `source`가 그 발언의 `speaker`와 다르다(예: `"speaker"`라는 글자를 넣음) | `source`에 그 발언의 `speaker`와 같은 참여자 ID(예: `p1`)를 넣는다 |
| `items[i].result_join`: "묶음과 목록이 맞지 않습니다" | `results`가 있는데 `result_join`이 `null`이다. 결과가 하나여도 마찬가지다 | `results`가 있으면 `"all"`(모두) 또는 `"any"`(하나라도), 없으면 `null`. `conditions`와 `condition_join`도 같다 |

## 나. 지시문에서 놓치기 쉬운 규칙

1. 전해 들은 말이면 `source`에 원래 말한 사람의 ID를, 누군지 모르면 `"unknown"`을 넣는다.
2. 인용은 원문 그대로, 메시지 안에서 위치를 하나로 정할 만큼 길게 쓴다.
3. `input.known_predicates`에 같은 뜻의 서술이 있으면 그 글자를 그대로 쓴다.
4. 질문, 인사, 정정만 하는 말은 `no_proposition`, 읽지 못한 말은 `held`(까닭을 적음)다.

다시 낼 때는 오류가 난 칸만이 아니라 현재 메시지의 JSON 전체를 다시 만들어 `reads` 끝에 더한다.
