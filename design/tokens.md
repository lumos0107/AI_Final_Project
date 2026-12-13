# 디자인 규칙 (토큰)

> 시안에 쓰인 값을 조사해 이름 붙인 값으로 정리한다. 피그마 Tokens 변수와 `src/app/web/tokens.css`의 원본이다. 이름의 슬래시는 CSS에서 하이픈이 된다(`color/primary` → `--color-primary`).

## 1. 쓰인 값 조사 (Screens / Analysis / Desktop)

시안을 그릴 때 넣은 값을 종류별로 모았다.

### 가. 색

| 값 | 쓰인 곳 |
|---|---|
| `#FFFFFF` | 사이드바, 머리글, 메시지 줄, 입력 칸 배경, 버튼 글자 |
| `#E1E4E8` | 사이드바·머리글·메시지 줄 테두리 |
| `#1F2328` | 본문 글자 |
| `#6A737D` | 흐린 글자(화자, 순번, 문장 ID, 열 제목) |
| `#3B5BDB` | 주 버튼, 고른 탭, 명제식 글자, 고른 대화 |
| `#EDF2FF` | 고른 대화 배경, "묶음"·"풀림" 표시 배경 |
| `#F6F7F9` | 앱 배경, 상태 칸 배경 |
| `#F1F3F5` | "대체됨"·"명제 없음" 표시 배경 |
| `#D0D7DE` | 입력 칸 테두리 |
| `#8C959F` | 입력 칸 안내 글자 |
| `#2F9E44` / `#EBFBEE` | "명제" 표시, 로그인 점 |
| `#E8590C` / `#FFF4E6` | "보류" 표시 |
| `#7048E8` / `#F3F0FF` | "전해 들은 말" 표시 |

### 나. 글자

| 크기 | 글꼴과 굵기 | 쓰인 곳 |
|---|---|---|
| 20 | Noto Sans KR Bold | 대화 이름 |
| 18 | Noto Sans KR Bold | 앱 이름 |
| 14 | Noto Sans KR Regular·Medium·Bold | 원문, 단순 문장, 버튼, 탭, 대화 목록 |
| 14 | JetBrains Mono Regular | 명제식 |
| 12 | Noto Sans KR Regular·Medium | 화자·순번, 표시, 열 제목, 상태 |
| 12 | JetBrains Mono Regular | 문장 ID |

### 다. 간격과 모서리

| 값 | 쓰인 곳 |
|---|---|
| 간격 2 | 표시 위아래 여백, 대화 목록 줄 사이 |
| 간격 4 | 표시·탭 사이, 문장 줄 안 |
| 간격 8 | 버튼·입력 칸 위아래 여백, 문장 사이 |
| 간격 10 | 탭 아래 여백 |
| 간격 12 | 메시지 줄 위아래 여백, 대화 목록 좌우 여백 |
| 간격 16 | 메시지 줄 좌우 여백, 열 사이, 사이드바 여백 |
| 간격 20 | 사이드바 위아래 여백 |
| 간격 24 | 본문 좌우 여백, 탭 묶음 사이 |
| 모서리 4 | 표시 |
| 모서리 6 | 버튼, 입력 칸, 대화 목록 칸 |
| 모서리 8 | 메시지 줄 |

## 2. 확정안

간격은 4의 배수, 글자 크기는 5단계 이내, 모서리는 3단계 이내로 줄인다. 비슷한 값은 더 넓게 쓰인 쪽으로 합친다.

### 가. 색

| 이름 | 값 | 합친 값 |
|---|---|---|
| `color/bg` | `#F6F7F9` | `#F1F3F5` |
| `color/surface` | `#FFFFFF` | |
| `color/border` | `#E1E4E8` | `#D0D7DE` |
| `color/text/default` | `#1F2328` | |
| `color/text/muted` | `#6A737D` | `#8C959F` |
| `color/text/inverse` | `#FFFFFF` | |
| `color/primary` | `#3B5BDB` | |
| `color/primary/subtle` | `#EDF2FF` | |
| `color/true` | `#2F9E44` | |
| `color/true/subtle` | `#EBFBEE` | |
| `color/false` | `#E03131` | (판정 "거짓"과 전제 충돌에 쓰려고 조립 단계에서 더함) |
| `color/false/subtle` | `#FFF5F5` | (위와 같음) |
| `color/held` | `#E8590C` | (보류, 미정) |
| `color/held/subtle` | `#FFF4E6` | |
| `color/hearsay` | `#7048E8` | |
| `color/hearsay/subtle` | `#F3F0FF` | |

### 나. 간격, 모서리, 글자

| 이름 | 값 | 합친 값 |
|---|---|---|
| `space/1` | 4 | 2 |
| `space/2` | 8 | 10 |
| `space/3` | 12 | |
| `space/4` | 16 | |
| `space/5` | 20 | |
| `space/6` | 24 | |
| `radius/sm` | 4 | |
| `radius/md` | 6 | |
| `radius/lg` | 8 | |
| `font/size/sm` | 12 | |
| `font/size/md` | 14 | |
| `font/size/lg` | 18 | |
| `font/size/xl` | 20 | |
| `font/line` | 150% | |

### 다. 글꼴 (6-21)

| 이름 | 글꼴 | 라이선스 | 쓰는 곳 |
|---|---|---|---|
| `font/family/base` | Noto Sans KR (없으면 맑은 고딕) | SIL Open Font License 1.1 | 모든 글자 |
| `font/family/mono` | JetBrains Mono (없으면 Consolas) | SIL Open Font License 1.1 | 명제식, 문장·메시지 ID |
