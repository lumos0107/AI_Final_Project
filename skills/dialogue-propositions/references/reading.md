# 메시지 읽기에서 자주 틀리는 곳

`add_message`가 `retry`와 함께 `need_read`를 돌려주었을 때 읽는다. 규칙의 원본은 도구가 준 `instructions`와 `schema`다.

## 가. 실제로 떨어졌던 곳

| 오류 위치와 까닭 | 뜻 | 고치는 법 |
|---|---|---|
| `items[i].source`: "직접 발언의 source는 speaker와 같은 참여자 ID입니다" | 직접 한 말인데 `source`가 그 발언의 `speaker`와 다르다(예: `"speaker"`라는 글자를 넣음) | `source`에 그 발언의 `speaker`와 같은 참여자 ID(예: `p1`)를 넣는다 |
| `items[i].result_join`: "목록이 있으면 묶음을 all 또는 any로, 목록이 비었으면 null로 둡니다" | `results`가 있는데 `result_join`이 `null`이다. 결과가 하나여도 마찬가지다 | `results`가 있으면 `"all"`(모두) 또는 `"any"`(하나라도), 없으면 `null`. `conditions`와 `condition_join`도 같다 |

## 나. 지시문에서 놓치기 쉬운 규칙

1. 전해 들은 말이면 `source`에 원래 말한 사람의 ID를, 누군지 모르면 `"unknown"`을 넣는다.
2. 인용은 원문 그대로, 메시지 안에서 위치를 하나로 정할 만큼 길게 쓴다.
3. `input.known_predicates`에 같은 뜻의 서술이 있으면 그 글자를 그대로 쓴다.
4. 질문, 인사, 정정만 하는 말은 `no_proposition`, 읽지 못한 말은 `held`(까닭을 적음)다. 앞말을 고치는 말이면 거두는 말("아니다", "취소할게")까지 인용에 넣는다. 빼면 고침이 거절된다.
5. "표는 넣지 마"처럼 누군가에게 시키는 말은 명제 없는 말이 아니다. 시킨 일을 결과로 읽는다(예: 주체 AI 도우미, 서술 "답변에 표를 넣다", 부정 "안"). 받는 사람이 하나로 정해지지 않으면 `held`다. 시킨 일을 그대로 받아들이기만 하는 답("알겠습니다. 표를 넣지 않겠습니다.")은 시킨 말이 이미 명제로 있을 때 `no_proposition`(other)이다. 시킨 말이 질문으로 읽혀 명제가 없으면("맡아 줄래?"에 "내가 맡을게.") 그 답을 claim으로 읽는다.

다시 낼 때는 오류가 난 칸만이 아니라 현재 메시지의 JSON 전체를 다시 만들어 `reads` 끝에 더한다.

## 다. 조각 메시지 묶기 예

m1 유진 "토요일 도예 수업, 나는 신청할게." 다음에 m2 유진 "참가비가 1인당 2만 원 이하면."이 온 경우, m2는 이렇게 읽는다. `items`의 조각과 `revisions`의 묶음을 둘 다 낸다.

```json
{
  "new_entities": {"people": [], "events": [], "external": [], "targets": []},
  "items": [
    {
      "kind": "held", "reason": "결과 없는 조건 조각", "speaker": "p1",
      "evidence": [{"message": "m2", "quote": "참가비가 1인당 2만 원 이하면."}],
      "results": [], "result_join": null,
      "conditions": [{"kind": "amount_limit", "amount": "참가비", "event": "e1", "basis": "per_person", "cmp": "le", "threshold_won": 20000}],
      "condition_join": "all", "condition_kind": "if",
      "hearsay": false, "source": "p1", "fills": [], "relation": null
    }
  ],
  "revisions": [
    {
      "kind": "merge",
      "prior": {"message": "m1", "quote": "토요일 도예 수업, 나는 신청할게.", "sentence_id": "m1.s1"},
      "replacement": {
        "kind": "claim", "reason": null, "speaker": "p1",
        "evidence": [
          {"message": "m1", "quote": "토요일 도예 수업, 나는 신청할게."},
          {"message": "m2", "quote": "참가비가 1인당 2만 원 이하면."}
        ],
        "results": [{"kind": "fact", "subject": "p1", "predicate": "신청", "event": "e1", "negation": null}],
        "result_join": "all",
        "conditions": [{"kind": "amount_limit", "amount": "참가비", "event": "e1", "basis": "per_person", "cmp": "le", "threshold_won": 20000}],
        "condition_join": "all", "condition_kind": "if",
        "hearsay": false, "source": "p1", "fills": [], "relation": null
      }
    }
  ]
}
```

`sentence_id`는 `input`이 앞 문장의 ID를 주었으면 그 값을, 주지 않았으면 `null`을 쓴다. 칸의 이름과 값은 도구가 준 `schema`를 따른다.
