# 회귀 대화에서 확인하는 꼴

기존 첫 시험 원문 일곱 개와 새 대화 일곱 개에 대한 개발용 손정답이다. 각 JSON의 `review`에 사람 확인 상태를 적는다. 메시지 번호는 각 파일의 `chat_text`를 읽은 순서다.

| 꼴 | 사례 | 메시지 또는 항목 |
|---|---|---|
| 질문 | d01 | m1 |
| 직접 단정 | d01 | m2.s1 |
| 때만 | d01 | m3.s1 |
| 면 | d01 | m4.s1 |
| 하나라도 | d02 | m3.s1 |
| 모두 | d02 | m4.s1 |
| 결과 부정 | d02 | m5.s1 |
| 가능과 참석 구분 | d04 | m2.s1 |
| 조건 없는 응답 | d04 | m5.s1 |
| 묶인 빈 행 | d05 | m3 |
| 연속 메시지 근거 | d05 | m4.s1 |
| 자기 앞말 고침 | d05 | m5.s1 |
| 뜻 보류 | d06 | m2.s1 |
| 앞 발언의 내용 채움 | d06 | m4.s1 |
| 출처 미상 전언 | d06 | m5.s1 |
| 서로 다른 화자의 면 | d08 | m2.s1 |
| 서로 다른 화자의 면 | d08 | m3.s1 |
| 정정 없는 뒤 발언 | d08 | m5.s1 |
| 출처 명시 전언 | d09 | m2.s1 |
| 당사자의 전언 고침 | d09 | m3.s1 |
| 직접 발언 충돌 | direct_conflict | m2.s1 |
| 직접 발언 충돌 | direct_conflict | m3.s1 |
| 전언 켬에서만 충돌 | hearsay_conflict | m2.s1 |
| 전언 켬에서만 충돌 | hearsay_conflict | m3.s1 |
| 인원 조건 | count | m5.s1 |
| 금액 조건 | fee | m2.s1 |
| 금액 값 | fee | m3.s1 |
| 금액 기준 불명 보류 | fee | m4.s1 |
| 주체 없는 입금 조건 | shipping | m2.s1 |
| 입금 확인 단정 | shipping | m3.s1 |
| 양방향 | two_directions | m2.s1 |
| 어도 | two_directions | m3.s1 |
| 더함 | two_directions | m4.s1 |
| 조건 부정 | negative_scope | m2.s1 |
| 결과 부정 | negative_scope | m3.s1 |
