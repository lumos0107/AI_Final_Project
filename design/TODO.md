# 화면 디자인 할 일

> 앱 화면을 시안 → 규칙 → 부품 → 조립 → 코드 → 비교 순서로 만든다. Todo 6-18 ~ 6-25를 쪼갠 것이다.

## 작업 규칙

- 피그마 파일: 대화 명제 분석 디자인 https://www.figma.com/design/yjLfemiiCGy7whgEae19qy (페이지: Foundations 규칙, Components 부품, Screens 화면)
- 피그마에 쓰고 읽는 일은 피그마 MCP로 한다.
- 한 번에 한 가지만 한다. 끝나면 화면을 찍어 확인하고 여기에 체크한다.
- 모든 배치는 오토 레이아웃으로 한다.
- Tokens 변수를 만든 뒤에는 색, 간격, 모서리, 글자 크기에 변수만 쓴다. 규칙의 원본은 `design/tokens.md`이고, 여기에 없는 값이 필요하면 먼저 더한 뒤 쓴다.
- 컴포넌트를 만든 뒤에는 같은 요소를 새로 그리지 않고 인스턴스로 넣는다.
- 페이지, 레이어, 컴포넌트 이름은 영어로, 용도가 드러나게 짓는다.
- 앱 창의 기준 크기는 너비 1280, 높이 800이다.

## 할 일

- [x] 1단계 시안: Analysis / Desktop (원문 옆에 문장, 단순 문장, 명제식이 한 줄씩 나란히, 6-19)
- [x] 2단계 규칙: 쓰인 값 조사 (6-20)
- [x] 2단계 규칙: 확정안과 Tokens 변수 등록 (6-20)
- [x] 2단계 규칙: 시안에 변수 연결 (6-20)
- [x] 2단계 규칙: 글꼴 정하기 (6-21)
- [x] 3단계 부품: MessageRow, SentenceLine, StatusTag, JudgmentBadge, EvidenceChip, Button (6-22)
- [x] 4단계 조립: Premises / Desktop, Ask / Desktop (6-23)
- [x] 5단계 코드: tokens.css → components.css → 화면 (6-24)
- [x] 6단계 비교: 앱 화면과 시안을 글꼴 → 색 → 간격 → 정렬 순으로 (6-25)

## 화면에 없는 상태

- 전해 들은 말을 넣은 결과와 뺀 결과가 다를 때("바뀜" 표시, 참이 되는 조건, 반례)는 피그마 화면 대신 앱 화면으로 둔다: `design/screens/app_ask_hearsay_differs.png`(데모 도예 참가비, 전체 판정 뒤 "참이 되려면?")
