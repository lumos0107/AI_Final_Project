# 1. 결론 요약

**12/16 기능 PR의 중심은 ‘확정·불참·미정 판정, 짧은 충분조건 찾기, 그 결과의 Lean 검증’으로 잡는 것을 권합니다.** 파트 A와 B가 우선 맞춰야 할 것은 `→`의 방향과 사용자가 말한 ‘필요하다’의 뜻입니다. 둘 다 뒤집어도 Lean은 주어진 식을 정확히 증명할 수 있습니다.

| 항목 | 추천 |
|---|---|
| 1. 최대 참석 | 기본 화면에는 확정 인원과 미정 명단을 냅니다. ‘고친 최대’의 **집계 대상 제한·외부 사실별 분리**는 채택합니다. ‘서로 약속한 조건 안에서 함께 갈 수 있는 최대’는 추가 가정이 있는 별도 질의로 미룹니다. |
| 2. 최소 조건 | 목표 자신을 제외한 원자에서 **리터럴 수가 가장 적은 충분조건**을 찾습니다. 첫 판은 길이 2까지 완전탐색하고, 동률은 모두 보존합니다. |
| 3. 관계 그래프 | Python에서 만족하는 진리표 행을 한 번 구해 네 종류 관계를 모두 계산합니다. 화면에는 확정 명단을 먼저, 선택한 사람과 관련된 관계를 다음에 보여 줍니다. |
| 4. 한국어 요청 | 정해진 질문과 사람 선택을 기본으로 하고, 짧은 한국어 표현을 같은 질의로 연결합니다. **“준호가 가려면 뭐가 필요해?”에는 필요조건과 충분조건 두 선택지**를 보여 줍니다. |
| 5. Lean | Windows에서 팀이 이미 시험한 **Lean 4.36.0 + 파일 단위 호출**을 씁니다. 일반 Bool 정리는 `bv_decide`, 구체적인 참석 명단 검사는 `decide`가 맞습니다. |
| 6. 한 명의 범위 | 4단계 담당자 한 명이 진리표·질의·Lean 출력을 소유합니다. 그래프는 관계표나 간단한 화살표까지 넣고, 자유 질의 LLM·MCP·상시 Lean 서버·최대 최적화는 후순위로 둡니다. |

# 2. 항목별 조사

## 1) ‘다 같이 가면 몇 명까지’에는 세 가지 서로 다른 답이 있다

근거 4의 대화를 **팀이 채택한 방향**으로 다시 쓰면 지수와 민호는 서로를 따라가고, 교수님이 안 오면 서연이 가고, 서연과 민호가 모두 가면 하은이 갑니다. 기호를 각각 `지, 민, 서, 하, 교`로 줄이면 다음과 같습니다.

`Γ = (민 → 지) ∧ (지 → 민) ∧ (¬교 → 서) ∧ ((서 ∧ 민) → 하)`

아래는 네 발언자만 세어 **손으로 계산한 값**입니다. 마지막 열에는 ‘가는 사람마다 자기 참석을 뒷받침하는 발언 조건이 하나 이상 충족되어야 한다’는 가정을 추가했습니다.

| 외부 사실 | Γ만으로 확정 참석 | Γ와 양립하는 최대 | 발언 조건이 충족된 사람들로 꾸리는 최대 |
|---|---|---:|---:|
| 교수님이 옴 | 없음 | **4명** | **2명**, 지수·민호 |
| 교수님이 안 옴 | 서연 | **4명** | **4명**, 지수·민호·서연·하은 |

첫 줄이 두 파트의 차이를 가릅니다. 교수님이 오면 `¬교 → 서`의 앞부분이 거짓이므로 서연이 가도 발언을 어기지 않습니다. 네 사람이 모두 가면 나머지 세 조건도 지킵니다. 반면 마지막 열에서는 서연의 발언 조건이 충족되지 않고, 이어서 하은의 조건도 충족되지 않습니다. **근거 4에서 Lean이 증명한 ‘최대 2명’은 그 파일의 필요조건식에서는 맞습니다. 같은 숫자를 A안의 정리로 옮길 수는 없습니다.** [팀 사전 시험 §1다 및 실제 Lean 식](https://github.com/lumos0107/AI_Final_Project/blob/35b4517be4b72d24dd9abdc3f095a8a02531fc39/docs/ideation/04_pretest.md)

**‘고친 최대’의 두 수정은 타당합니다.** 참석 의사를 밝힌 대상만 세면 질문만 한 민수가 인원에 끼어드는 일을 막습니다. 교수님이 오는 경우와 안 오는 경우를 나누면 계산기가 인원이 많은 쪽을 몰래 고르는 일도 막습니다. 다만 두 수정만 적용한 결과는 표의 **세 번째 열**입니다. 네 번째 열을 원하면 추가 가정을 화면과 Lean 목표에 함께 적어야 합니다. 명시적 불참 `¬나`나 정원 제한이 있으면 세 번째 열도 달라집니다. 또 질문만 한 민수가 다른 사람의 조건에 등장한다면, 집계에서는 빼더라도 그의 참석 원자는 자유롭게 두고 그 값에 따라 달라지는 결과를 표시해야 합니다.

첫 판 이후에 추가할 질의로는 다음 두 가지가 쓸 만합니다.

- **“누가 한 명 먼저 확답하면 몇 명까지 확정돼?”** 가능한 시작자 한 명을 `s`라 하고, `Γ ∧ s`가 가능한 경우에만 그 전제에서 반드시 가는 사람 수를 셉니다. 시작자마다 비교한 최댓값을 보여 줍니다. 지수·민호가 서로에게만 조건을 건 예에서는 처음 확정 인원이 0명이고, 어느 한 명이 먼저 확답하면 본인을 포함해 2명입니다. 이 질문은 저장한 `X → 나`를 그대로 씁니다.
- **“각자 말한 조건이 맞는 사람들끼리 가장 크게 모이면?”** 외부 사실을 고정하고 각 사람의 충분조건들을 `Cᵢ`로 묶습니다. 조건 없이 간다는 발언은 `Cᵢ = 참`입니다. 긍정 참석 약속만 있고 사람에 대한 조건이 단조인 범위에서 `F(S) = {i | 명단 S에서 Cᵢ가 참}`이라 하면, A안은 `F(S) ⊆ S`를 요구합니다. 참석자마다 발언상 근거까지 요구하면 `S ⊆ F(S)`가 추가됩니다. 이때 전체 명단에서 `F`를 반복해 줄이면 가장 큰 고정점이 나옵니다. 이는 **함께 수락한다는 시나리오**입니다. 아무 말도 안 한 사람이나 필요조건만 말한 사람에게 자동으로 ‘불참’을 부여해서는 안 됩니다. [Inoue §3.1](https://www.ijcai.org/Proceedings/11/Papers/160.pdf)

선행 연구도 이 구분을 뒷받침합니다.

- **최소 모형과 안정 모형.** 긍정 규칙 `지 ← 민`, `민 ← 지`에는 시작 사실이 없습니다. 빈 집합에서 규칙을 적용한 최소 모형은 `∅`이고, 이 긍정 프로그램의 유일한 안정 모형도 `∅`입니다. 한편 둘 다 가는 집합도 고정점입니다. 따라서 ‘서로 조건을 충족할 수 있다’와 ‘지금 누군가 반드시 간다’에는 다른 답이 나옵니다. 기본 화면에서 두 사람은 **미정**입니다. [van Emden·Kowalski §§6–7](https://www.doc.ic.ac.uk/~rak/papers/kowalski-van_emden.pdf) · [Gelfond·Lifschitz §2, 정리 1](https://www.cs.utexas.edu/~vl/papers/stable.pdf)
- **조건부 약속과 PledgeBank.** Beller는 약속의 조건이 성립하면 이행 의무가 생기고, 조건이 성립하지 않아도 자발적으로 해 줄 수 있다고 분석합니다. PledgeBank는 실제로 등록한 동참자를 셌습니다. 가령 가구점 재건 모금은 목표 1,000명에 1,038명이 등록했습니다. Tabarrok의 확신 계약도 수락자 수가 문턱에 도달하는지를 다룹니다. 이 자료들은 `확답한 사람`, `조건이 맞으면 가겠다고 한 사람`, `논리상 갈 수 있는 사람`을 화면에서 구별할 근거입니다. [Beller, deontic level](https://escholarship.org/uc/item/2x99t1zc.pdf) · [PledgeBank 보고서 §§17.3–17.5](https://rbwm.moderngov.co.uk/Data/Big%20Society%20Panel/201305151900/Agenda/4.%20meetings%20130515%20bsp%20Pledgebank%20report.pdf#page=5) · [Tabarrok §§1–2, 표 3](https://mason.gmu.edu/~atabarro/PrivateProvision.pdf)
- **Stable Invitations.** Lee·Shoham에서 초대된 사람은 필요한 동석자·피하고 싶은 사람·인원 선호를 모두 만족해야 합니다. 이것이 *개인 합리성*입니다. 논문의 기본 *안정성*에는 **명단 밖 사람도 혼자 추가 합류하기를 선호하지 않아야 한다**는 조건이 더 있습니다. 근거 4의 `나 → 내 조건`은 개인 합리성 쪽과 닮았습니다. 논문 표 1에서는 수락·거부 집합 크기 상한이 각각 1인 경우에도 지정 크기의 안정 초대장이 있는지 판정하는 문제가 NP-완전입니다. 첫 판에서 이 선호 체계 전체를 구현할 이유는 작습니다. [Lee·Shoham §4.1 정의 5–6, §4.3 표 1](https://cdn.aaai.org/ojs/9296/9296-13-12824-1-2-20201228.pdf)

## 2) ‘가장 작은 ψ’는 가설의 범위와 최소의 기준부터 정해야 한다

파트 B의 식은 **충분조건을 찾는 명제논리 귀추**로 쓰기에 적합합니다. 목표가 `φ`일 때 설명 `ψ`는 두 검사를 통과해야 합니다.

1. `Γ ∧ ψ`를 만족하는 경우가 하나 이상 있다.
2. `Γ ∧ ψ ∧ ¬φ`를 만족하는 경우가 하나도 없다.

첫 판에서 `ψ`는 **허용한 원자들의 긍정·부정 리터럴을 AND로 이은 식**으로 제한하는 것이 좋습니다. 가령 `수빈 참석 ∧ 교수 불참`입니다. 목표가 준호 참석이면 준호 원자 자체와 그 부정을 후보에서 뺍니다. 그래야 “준호가 가면 준호가 간다”가 답으로 나오지 않습니다. 외부 사실을 허용할 때는 ‘권할 수 있는 행동’과 구분해 ‘가정할 상황’으로 표시합니다. 목표가 불참이면 `φ`를 `¬준호`로 바꾸면 됩니다. [Eiter·Gottlob 정의 2.1–2.3](https://www.dbai.tuwien.ac.at/staff/pichler/complexity/eiter1995.pdf)

**포함 최소와 길이 최소는 다릅니다.** 예를 들어 다음 세 발언이 있다고 합시다.

| 근거 발언 | 준호 참석에 충분한 조건 |
|---|---|
| #3 수빈이 가면 준호가 간다 | 수빈 참석 |
| #5 지현이 가면 준호가 간다 | 지현 참석 |
| #8 민호와 하은이 둘 다 가면 준호가 간다 | 민호 참석 ∧ 하은 참석 |

세 줄 모두 **포함 최소**입니다. 셋째 줄에서 하은을 빼면 민호만 가고 준호는 안 가는 반례가 생깁니다. **길이 최소**인 답은 첫째와 둘째, 두 개입니다. 또 다른 네 사람이 모두 안 가고 준호만 가도 세 발언을 지킵니다. 따라서 수빈도 지현도 준호 참석에 반드시 필요한 사람으로 표시할 수 없습니다.

소수 함의항(*prime implicant*)과도 정확히 연결됩니다. `ψ`가 `¬Γ ∨ φ`를 보장하고 어느 리터럴도 더 뺄 수 없으면 소수 함의항입니다. 여기에 첫 번째 검사인 `Γ ∧ ψ`의 만족 가능성을 요구해야, 전제와 충돌해서 무엇이든 증명되는 가짜 설명이 사라집니다. Ignatiev 등의 알고리즘 1은 조건을 하나씩 빼며 포함 최소를 구하고, 알고리즘 2는 원소 수가 가장 작은 설명을 별도로 구합니다. [Ignatiev·Narodytska·Marques-Silva, 알고리즘 1–2](https://cdn.aaai.org/ojs/3964/3964-13-7023-1-10-20190703.pdf)

**10개 안팎이면 팀에는 완전탐색이 맞습니다.** 일반 명제 귀추에서 설명 존재 판정은 `Σ₂ᴾ`-완전입니다. 하지만 여기서는 문제 크기와 설명 길이를 모두 압니다. 총 자유 원자가 10개면 진리표는 1,024행입니다. 목표를 빼고 가설 원자 `h=9`개에 양·음 부호를 허용하면, 길이 2 이하의 후보는 빈 조건까지 `1 + 2×9 + 4×(9×8÷2) = 163`개입니다. 길이 제한을 없애면 각 원자가 ‘생략·참·거짓’ 중 하나여서 `3⁹ = 19,683`개입니다. **10명에 교수 원자가 따로 있으면** 진리표는 `2¹¹ = 2,048`행입니다. 이 숫자는 손계산한 탐색량이고 실행 시간은 실측하지 않았습니다. [Eiter·Gottlob §4, 정리 4.2](https://www.dbai.tuwien.ac.at/staff/pichler/complexity/eiter1995.pdf)

구현은 `Γ`를 만족하는 행만 저장한 뒤, 빈 조건 → 한 리터럴 → 두 리터럴 순서로 검사하면 됩니다. 처음 답이 나온 길이를 **끝까지** 검사해야 동률을 빠뜨리지 않습니다. `Γ`만으로 목표가 확정이면 “추가 조건 없음”, `Γ ∧ φ` 자체가 불가능하면 “현재 전제에서는 불가능”, 길이 2까지 실패하면 “두 조건 이내에서 찾지 못함”입니다.

화면에는 위 예에서 **“다음 중 하나면 준호 참석이 확정됩니다”** 아래에 `수빈 참석 · #3`, `지현 참석 · #5`를 한 줄씩 두는 것이 좋습니다. 대안은 ‘또는’, 한 대안 안의 조건은 ‘그리고’로 읽힙니다. 동률이 많으면 처음 3개, 전체 개수, ‘더 보기’를 제공합니다. 자동차 대출 대안 연구에서는 분석 대상 750명에게 1·3·7개 선택지를 제시했고, 7개일 때 다양한 대안 묶음이 비슷한 대안 묶음보다 인지 부담이 컸습니다. **처음 3개는 이번 화면의 설계값**입니다. 한국어 참석 대화에서 최적인 개수는 확인하지 못했습니다. [Tominaga·Yamashita·Kurashima, 표 2·그림 3·§§4.1–4.2](https://ijcai.org/proceedings/2026/854)

## 3) 원자 사이 관계는 모든 모형을 두 칸씩 읽으면 된다

먼저 `Γ`를 만족하는 행이 있는지 확인합니다. **0행이면 ‘전제 충돌’에서 멈춥니다.** 그 후 `φ`가 모든 행에서 참이면 반드시 참, 모든 행에서 거짓이면 반드시 거짓, 두 종류 행이 모두 있으면 미정입니다. 모든 모형에서 같은 값을 갖는 원자의 부호 있는 리터럴이 *백본*입니다. 따라서 기본 참석·불참 명단 자체가 백본 계산 결과입니다. [Marques-Silva·Janota·Lynce, 정의 3·§3.1](https://sat.inesc-id.pt/~mikolas/ecai10.pdf#page=2)

서로 다른 두 사람 `p,q`를 고르고, 둘의 값 `00, 01, 10, 11` 중 어떤 것이 만족 행에 실제로 나타나는지만 기록합니다. 첫 숫자가 `p`입니다.

| 표시할 관계 | 반드시 참이 되는 기준 |
|---|---|
| `p → q` | `10`이 없다 |
| `q → p` | `01`이 없다 |
| `p ↔ q` | `10`, `01`이 모두 없다 |
| 둘 다 참일 수 없음 `¬(p ∧ q)` | `11`이 없다 |
| 적어도 한 명 참석 `p ∨ q` | `00`이 없다 |

마지막 두 관계가 모두 성립하면 정확히 한 명이 갑니다. 반대로 `p → q`를 깨는 `10`이 하나 나왔다는 사실만으로 그 함의가 ‘반드시 거짓’이 되는 것은 아닙니다. `10`과 함께 `00`도 나타나면 함의의 판정은 미정입니다.

**판정 수.** 사람 `n`명의 원자 판정은 `n`개, 순서 없는 쌍마다 양방향 함의 두 개와 대칭 관계 세 개를 세면 `5 × n(n−1)/2`개입니다. `n=10`이면 **원자 10개 + 관계 후보 225개 = 235개**입니다. 전제 검사 1회와 후보마다 양·음 SAT 질의 2회를 독립적으로 하면 최대 471회입니다. 위의 네 값 조합을 쓰면 쌍에 필요한 존재 검사는 `4×45=180`개이고, Python에서는 같은 1,024행에서 모두 읽을 수 있습니다. 후보마다 Lean 프로세스를 띄울 필요가 없습니다.

**그래프는 계산보다 표시에서 줄이는 편이 좋습니다.**

- `지수 → 민호`, `민호 → 수빈`이면 `지수 → 수빈`도 따라옵니다. 기본 그림에는 `지수 → 민호 → 수빈`을 그리고, 지수와 수빈을 선택하면 “민호를 거쳐 따라옴”을 보여 줍니다. 양방향 함의인 사람들을 강연결요소로 먼저 묶고, 그 뒤의 방향성 비순환 그래프에 **추이 축약**을 적용하면 도달 가능성이 보존됩니다. 배타·적어도 하나 관계는 별도 선으로 유지합니다. 원문에 직접 나온 발언은 축약 후에도 근거 목록에서 볼 수 있어야 합니다. [Aho·Garey·Ullman, 정리 1](https://www.cs.tufts.edu/comp/150FP/archive/al-aho/transitive-reduction.pdf#page=2)
- `p`가 확정 불참이면 모든 `p → q`가 참이고, `q`가 확정 참석이어도 모든 `p → q`가 참입니다. 이런 선을 기본 화면에서 접고, 선택한 사람의 미정 원자 사이 관계를 우선 보여 주면 ‘누구 때문에 간다’는 오독이 줄어듭니다. `p ∧ q → r`처럼 세 사람이 걸린 발언은 원문 식으로 남겨야 합니다. 이 발언 하나만 있을 때 모든 두 사람 조합은 가능하므로, 쌍 그래프만으로는 내용을 복원할 수 없습니다.
- **2-SAT 함의 그래프**는 입력 자체가 2-CNF일 때 쓰는 알고리즘입니다. 절 `(a ∨ b)`를 `¬a → b`, `¬b → a`로 바꾸고, 어떤 원자와 그 부정이 같은 강연결요소에 있으면 모순입니다. 팀의 `(p ∧ q) → r`는 3리터럴 절입니다. 일반식에서도 위 진리표 방식으로 **의미상 따라오는 관계**를 그릴 수 있습니다. [Aspvall·Plass·Tarjan, pp. 121–122, 정리 1](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf)

## 4) 한국어 요청은 ‘질문 종류·행사·대상·극성’으로 바꾼다

| 한국어 질문 | 실행할 질의 |
|---|---|
| “누가 확실히 가?” | 해당 행사의 각 사람 `p`에 대해 `Γ ⊨ p` 검사 |
| “준호가 갈 수도 있어?” | `Γ ∧ 준호`의 만족 행 하나 찾기. 준호의 상태가 ‘확정 참석’이나 ‘미정’이면 가능 |
| “어떤 조건이면 준호 참석이 확정돼?” | `Γ ∧ ψ`가 가능하고 `Γ ∧ ψ ⊨ 준호`인 짧은 `ψ` 찾기 |
| “준호가 간다면 누가 반드시 같이 가?” | `Γ ∧ 준호`가 가능한지 먼저 확인한 뒤 `Γ ∧ 준호 ⊨ p`인 다른 사람 찾기 |
| “무엇이 확실해?” | 원자·관계 후보를 판정하고, 먼저 확정 명단을 표시 |
| “준호가 가려면 뭐가 필요해?” | “준호가 가면 **꼭 성립하는 조건**”과 “이것만 알면 **준호 참석이 확정되는 조건**” 중 선택 |

예컨대 전제가 `수빈 → 준호` 하나면 **수빈은 충분조건**입니다. 그러나 `(수빈 불참, 준호 참석)`도 가능하므로 수빈은 필요조건이 아닙니다. 필요조건 화면에서 다른 참석자 원자만 검사했다면 “반드시 함께 가는 **사람은** 없음”이라고 답해야 합니다. `준호 → (수빈 ∨ 지현)`처럼, 어느 한 사람도 필수는 아니지만 둘 중 하나가 필요한 식까지 배제한 것은 아니기 때문입니다.

첫 판에서는 질문 버튼과 짧은 표현 사전이 동일한 질의 객체를 만들게 하세요. 예를 들어 `{ "kind": "sufficient", "event": "mt1", "target": "junho", "polarity": true }`입니다. 이름은 행사별 원자 표에서만 고르고, 동명이인·생략된 행사·불분명한 질문 방향은 선택지로 돌려줍니다. 1단계에서 LLM이 대화를 읽더라도, 5단계 요청마다 다시 LLM을 호출할 필요는 없습니다.

| 비교 근거 | 이 프로젝트에서 읽을 수 있는 결과 |
|---|---|
| 제한된 의미 파싱 | PRECISE의 영어 DB 질문 중 처리 가능 비율은 지리 77.5%, 구인 88%, 식당 97%였습니다. **답을 낸 질문**의 정밀도는 세 영역 모두 100%였습니다. 팀도 지원 범위와, 답한 요청의 정확도를 따로 재는 편이 좋습니다. [Popescu 등 §6, 표 1·그림 5](https://www.cs.virginia.edu/~rmw7my/papers/popescu-etzioni-kautz.pdf) |
| 한국어 의도·대상 추출 | MASSIVE의 한국어 `ko-KR`, 전체 다국어 학습 XLM-R에서 의도 정확도 **86.5%**, 슬롯 F1 **77.8%**, 의도와 슬롯 전체 정확 일치 **67.5%**였습니다. “참석 질문으로 분류함”만으로 대상까지 맞았다고 볼 수 없습니다. [FitzGerald 등 표 7–9](https://aclanthology.org/2023.acl-long.235.pdf#page=20) |
| LLM 함수 호출 | BFCL 표 1에서 `gpt-4o-2024-11-20 (FC)`의 여러 후보 함수 중 하나를 고르는 `Multiple` AST 점수는 단일 턴 **93.5%**, 실제 사용자 제공 질의를 모은 범주에서는 **78.8%**였습니다. 나중에 LLM을 붙이면 허용된 함수와 인자를 검사하고, 팀 질문으로 다시 평가할 근거입니다. [Patil 등 §5.1, 표 1](https://proceedings.mlr.press/v267/patil25a.html) |
| 자연어에서 Lean까지 | LeanReasoner 표 1의 GPT-4 기본 설정은 영어 ProofWriter 100문제에서 형식화 **94%**, 증명 **15%**, FOLIO 40문제에서 형식화 **60%**, 증명 **10%**였습니다. 팀이 자연어 매핑 정확도와 Lean 통과율을 따로 발표해야 하는 이유입니다. [Jiang·Fonseca·Cohen 표 1](https://aclanthology.org/2024.naacl-long.416.pdf#page=6) |

함수 호출을 도입한다면 LLM에는 `kind`와 등록된 ID만 선택하게 하고, 실제 `φ`는 코드가 만드세요. MCP는 도구 이름·`inputSchema`를 알리고 `tools/list`, `tools/call`로 호출하는 **연결 규약**입니다. 지금처럼 같은 Python 프로그램 안에서 네댓 종류 함수를 호출할 때는 직접 호출로 충분합니다. `형식에 맞는 JSON`과 `의도에 맞는 질의`는 평가 항목을 따로 둡니다. [MCP 2025-06-18, Protocol Messages·Data Types](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

## 5) Python에서 Lean 4로 보낼 것은 풀이 과정 전체보다 검증할 주장이다

| 연결 방법 | 장점 | 이번 프로젝트의 비용과 판단 |
|---|---|---|
| **`lean Query.lean`** | Python이 UTF-8 파일 하나를 생성하고 종료 상태와 진단을 받을 수 있습니다. 같은 파일을 팀원이 그대로 열어 볼 수 있습니다. | 프로세스를 시작하는 비용이 있습니다. **한 대화의 정리·증인을 한 파일로 묶는 방식**을 추천합니다. `--run`은 파일의 `main`을 호출하는 옵션이므로 정리 검사에는 `lean 파일명`이면 됩니다. [Lean 4.36.0 CLI 소스](https://github.com/leanprover/lean4/blob/v4.36.0/src/Lean/Shell.lean) |
| **Lean REPL** | 표준 입출력 JSON으로 명령을 주고받고, `env`를 재사용해 이미 읽은 선언에 질의를 추가할 수 있습니다. | Lean 판에 맞는 REPL 빌드와 세션 관리가 필요합니다. `v4.36.0` 대응 태그가 있고, 명령은 빈 줄로 구분합니다. 반복 질의 지연이 실제 문제가 될 때의 두 번째 선택입니다. [REPL v4.36.0 README, Command mode](https://raw.githubusercontent.com/leanprover-community/repl/v4.36.0/README.md) |
| **LeanInteract** | Python용 REPL 래퍼가 명령·응답·환경 관리를 제공합니다. | Python 3.10 이상과 Git이 필요합니다. 문서는 Windows 지원과 긴 경로 문제를 명시하며, 첫 실행에는 REPL 다운로드·빌드가 들어갈 수 있습니다. Windows에서 경로 오류가 나면 짧은 작업 경로부터 시험할 수 있습니다. [LeanInteract 설치 문서](https://augustepoiroux.github.io/LeanInteract/dev/user-guide/installation/) · [저장소 Troubleshooting](https://github.com/augustepoiroux/LeanInteract) |
| **Pantograph / PyPantograph** | 전술 한 단계 실행, 목표 상태 접근, 결합된 하위 목표 처리, 증명 탐색에 적합합니다. | Python 설치 안내는 `uv`, `elan`을 사용합니다. 프로젝트가 정해진 전술로 완성된 정리만 검사한다면 이 기능을 쓸 자리가 작습니다. 팀의 Windows·Lean 4.36.0 조합에서의 설치 성공과 지연 시간은 확인하지 못했습니다. [Pantograph §4·그림 2](https://link.springer.com/chapter/10.1007/978-3-031-90643-5_6) · [PyPantograph 설치](https://github.com/stanford-centaur/PyPantograph#installation) |

**Windows에서는** 프로젝트의 `lean-toolchain`을 `leanprover/lean4:v4.36.0`으로 고정하는 것을 권합니다. 공식 설치 경로는 Git·curl과 `elan`을 사용합니다. 이 판의 `bv_decide` 소스에는 배포된 `lean` 옆의 CaDiCaL을 찾는 순서가 명시돼 있습니다. Python에서는 파일을 닫은 뒤 `["lean", 파일경로]`와 프로젝트 작업 디렉터리를 넘기면, 공백이 있는 경로와 도구판 선택을 함께 처리할 수 있습니다. [Windows 설치 안내](https://lean-lang.org/install/manual/) · [Elan §25.2.1.2](https://lean-lang.org/doc/reference/4.36.0/Build-Tools-and-Distribution/Managing-Toolchains-with-Elan/) · [4.36.0 BVDecide 소스의 Options](https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Elab/Tactic/BVDecide.lean)

**전술은 목표 모양으로 고릅니다.**

- **`bv_decide`**는 임의의 `Bool` 변수에 대한 명제식과 고정 폭 `BitVec` 관계에 적합합니다. `import Std.Tactic.BVDecide`를 사용하고, 생성한 식의 정의를 필요하면 펼칩니다. SAT 풀이기가 불만족 증명서(LRAT)를 만들면 Lean 쪽에서 검사합니다. 기본 방식은 컴파일된 검사 결과를 신뢰하므로 Lean 컴파일러도 신뢰 범위에 들어갑니다. [Lean §14.5.18.1](https://lean-lang.org/doc/reference/4.36.0/Tactic-Proofs/Tactic-Reference/) · [BVDecide의 Architecture·Axioms](https://lean-lang.org/doc/api/Lean/Elab/Tactic/BVDecide.html)
- **`decide`**는 결정 가능한 닫힌 목표, 특히 Python이 제시한 구체적인 값에 좋습니다. **`simp_all`**은 확정 사실을 대입해 사슬이 풀릴 때 편리합니다. 단순화가 멈춰도 남은 명제의 참·거짓은 별도로 판정해야 합니다. 인원수 `Nat` 상한을 나중에 넣으면 작은 닫힌 전칭식에는 팀 시험처럼 `decide`를 쓰거나, 10명을 셀 때 합이 넘치지 않는 4비트 카운터로 옮겨 `bv_decide`를 쓸 수 있습니다. [Lean 전술 문서 `decide`, `simp_all`](https://lean-lang.org/doc/reference/4.36.0/Tactic-Proofs/Tactic-Reference/)

아래는 **실행하지 않은 생성 예시**입니다. 손으로 보면 수빈이 참석했을 때 준호가 불참인 배정만 `g`를 어깁니다. 수빈이 불참이면 준호의 두 값이 모두 가능합니다.

```lean
import Std.Tactic.BVDecide

def g (subin junho : Bool) : Bool := (!subin || junho)

example (s j : Bool) (h : g s j = true) (hs : s = true) : j = true := by
  unfold g at h
  bv_decide

example : ∃ s j : Bool, g s j = true ∧ j = false :=
  ⟨false, false, by decide⟩

example : ∃ s j : Bool, g s j = true ∧ j = true :=
  ⟨false, true, by decide⟩
```

사람에게는 마지막 두 줄을 **“수빈 불참·준호 불참도 가능 / 수빈 불참·준호 참석도 가능 → 준호 미정”**으로 보여 주면 됩니다. `bv_decide`가 틀린 정리에 대해 내놓는 반례도 원래 JSON 식에 다시 대입한 뒤 이름을 붙이는 편이 좋습니다. 시간 초과·문법 오류·지원하지 않는 식은 `검증 실패`입니다. **논리적 미정은 참인 증인과 거짓인 증인을 모두 확보한 경우**에만 붙입니다.

| 화면의 주장 | Lean에 남길 검증 |
|---|---|
| 확정 참석·불참 | `Γ`의 만족 증인 하나와 `Γ → φ` 또는 `Γ → ¬φ` |
| 미정 | `Γ ∧ φ`와 `Γ ∧ ¬φ`의 구체적인 증인 각 하나 |
| 충분조건 `ψ` | `Γ ∧ ψ`의 증인과 `(Γ ∧ ψ) → φ` |
| `ψ`가 최단 | 더 짧은 허용 후보마다 전제 충돌 증명 또는 목표를 깨는 증인. 이것을 Python에서만 검사했다면 화면에도 `최단성은 Python 완전탐색`으로 표시 |
| 전제 충돌 | 충돌 묶음 `K → False`. 하나씩 뺄 때마다 만족 증인이 있으면 **포함 최소** 충돌 묶음까지 확인 |
| 최대 `k`명 | 같은 집계 대상·외부 사실·추가 가정 아래 `k`명인 증인 하나와 `모든 허용 명단의 인원 ≤ k` |

**실행 시간은 팀의 사전 시험이 가장 직접적인 근거입니다.** PR #31의 `scale.py`는 사슬 조건마다 별도의 `lean` 프로세스를 호출해 경과 시간을 쟀습니다.

| 전술 | 팀이 기록한 Windows·Lean 4.36.0 결과 |
|---|---|
| `decide` | 10명 1.0초, 14명 3.3초, 18명 기본 heartbeat 한도 초과 |
| `simp_all` | 18명 3.9초, 100명 1.2초, 300명 1.6초 |
| `bv_decide` | 10명·30명·100명 각각 1.2초, 300명 1.4초 |

이 시간은 **사슬 목표 한 개와 프로세스 시작을 포함한 값**입니다. 235개 관계를 묶은 파일, 귀추 질의 전체, 네 연결 도구 간 속도 비교에는 적용할 수 없습니다. 저는 명령을 실행하거나 시간을 재지 않았습니다. [팀 사전 시험 §1나–다](https://github.com/lumos0107/AI_Final_Project/blob/35b4517be4b72d24dd9abdc3f095a8a02531fc39/docs/ideation/04_pretest.md) · [측정 코드](https://github.com/lumos0107/AI_Final_Project/blob/35b4517be4b72d24dd9abdc3f095a8a02531fc39/experiments/lean-check/scale.py)

## 6) 12/16까지 한 명이 맡을 범위

| 날짜 | 4·5단계 담당자가 끝낼 일 | 완료를 확인할 예 |
|---|---|---|
| **12/5–6** | A와 원자 ID·행사·사람/외부 사실·근거 메시지 ID·조건 방향을 고정. 대화 하나를 JSON → Python → Lean까지 연결 | “수빈이 가면 준호도 간다”에서 `수빈 불참·준호 참석`이 허용됨. 반대 방향으로 바꾸면 이 시험이 실패해야 함 |
| **12/7–10** | 전제 충돌 우선 처리, 원자 3값 판정과 증인, 길이 2 이하 충분조건, 네 종류 관계 계산. 정해진 한국어 질문 연결 | 서로 조건, 명시적 불참, 질문만 한 사람, 외부 사실 미정, 동률 설명, 모순을 각각 구별 |
| **12/11–13** | 근거 메시지와 Lean 검증 표기를 연결. 팀의 정답 대화 20~25개 또는 기존 확보분에서 단계별 채점 | 요청의 `종류·행사·대상·극성` 전체 일치, 지원 질문 비율, 판정 정답 수, Lean 통과 수를 분리해 기록 |
| **12/14–16** | 두 PC에서 같은 도구판으로 대표 대화를 확인하고 기능 PR. 같은 대화의 목표는 한 파일로 묶어 시간 기록 | 한 화면에서 `준호 미정 → 양쪽 증인 → 수빈이 가면 확정 → #근거 발언 → Lean 결과`를 따라갈 수 있음 |
| **12/17–20 및 12/23** | 코드 마감까지 통합 오류와 잘못 붙은 근거를 수정. 발표에서는 같은 대화의 가능·확정·충분조건을 나란히 시연 | “왜 준호는 미정인데 수빈 참석은 충분조건인가”를 관객이 두 배정만으로 확인 |

**일정이 밀리면 그래프 꾸미기와 최대 인원부터 뺍니다.** 관계표는 네 종류를 이미 보여 줄 수 있고, 최대는 의미 합의가 추가로 필요합니다. 전언 켬·끔 비교, 자유형 LLM 분류와 MCP, 상시 REPL, 사람의 불참을 조건으로 한 상호 약속의 고정점 분석도 후순위입니다. 명시적 `못 가`는 첫 판부터 `¬참석`으로 받습니다. 근거 메시지가 여럿이면, 결론이 계속 성립하는 한 하나씩 빼서 줄인 뒤 남은 메시지 번호를 보여 주면 됩니다. [파트 B의 12/4 제안 원문](https://github.com/lumos0107/AI_Final_Project/issues/32#issuecomment-7414372765) · [파트 A의 일정·정답 작성안](https://github.com/lumos0107/AI_Final_Project/issues/32#issuecomment-7388498920)

# 3. 출처 목록

## 원문에서 확인한 연구와 사례

| 저자·연도·발표처 | 제목, 확인한 위치와 활용 사실 |
|---|---|
| M. H. van Emden, R. A. Kowalski, 1976, *Journal of the ACM* 23(4) | *The Semantics of Predicate Logic as a Programming Language*. §§6–7에서 긍정 규칙의 모형과 최소 고정점을 연결합니다. [원문](https://www.doc.ic.ac.uk/~rak/papers/kowalski-van_emden.pdf) |
| Michael Gelfond, Vladimir Lifschitz, 1988, International Conference and Symposium on Logic Programming, MIT Press | *The Stable Model Semantics for Logic Programming*. §2에서 환원한 프로그램의 최소 모형으로 안정성을 정의하고, 정리 1에서 안정 모형의 최소성을 보입니다. [저자 원문](https://www.cs.utexas.edu/~vl/papers/stable.pdf) |
| Katsumi Inoue, 2011, IJCAI | *Logic Programming for Boolean Networks*. §3.1에서 지지 모형, `T_P`의 고정점, Clark 완성의 모형 간 대응을 명시합니다. [원문](https://www.ijcai.org/Proceedings/11/Papers/160.pdf) |
| Sieghard Beller, 2002, 제24회 Cognitive Science Society 학술대회 | *Conditional Promises and Threats – Cognition and Emotion*. 이론 분석의 “(3) The deontic level”과 실험 Part II에서 조건부 의무와 자발적 행동을 구분합니다. 실험 언어는 독일어입니다. [원문](https://escholarship.org/uc/item/2x99t1zc.pdf) |
| Alexander Tabarrok, 1998, *Public Choice* 96 | *The Private Provision of Public Goods via Dominant Assurance Contracts*. §1 표 3은 전원 기여와 비기여 균형을, §2는 수락자 `K`명이라는 문턱과 실패 시 보상 계약을 다룹니다. [저자 원문](https://mason.gmu.edu/~atabarro/PrivateProvision.pdf) |
| Royal Borough of Windsor and Maidenhead, 2013, Big Society Panel. 담당 Andrew Elkington, 부록 mySociety | *PledgeBank – Overview and Options for Member Consideration*. §§17.3–17.5에서 마감·동참 등록과 목표 1,000명에 1,038명 등록 사례를 확인했습니다. [위원회 원문](https://rbwm.moderngov.co.uk/Data/Big%20Society%20Panel/201305151900/Agenda/4.%20meetings%20130515%20bsp%20Pledgebank%20report.pdf) |
| Hooyeon Lee, Yoav Shoham, 2015, AAAI | *Stable Invitations*. §4.1 정의 5–6은 개인 합리성과 배제된 사람의 합류 선호를 구분합니다. §4.3 표 1은 수락·거부 집합 크기에 따른 복잡도표입니다. [학회 원문](https://cdn.aaai.org/ojs/9296/9296-13-12824-1-2-20201228.pdf) |
| Thomas Eiter, Georg Gottlob, 1995, *Journal of the ACM* 42(1) | *The Complexity of Logic-Based Abduction*. 정의 2.1–2.3은 설명·일관성·선호 기준을, 정리 4.2는 일반 명제 귀추의 설명 존재 복잡도를 제시합니다. [공개 원문](https://www.dbai.tuwien.ac.at/staff/pichler/complexity/eiter1995.pdf) |
| Alexey Ignatiev, Nina Narodytska, João Marques-Silva, 2019, AAAI | *Abduction-Based Explanations for Machine Learning Models*. 알고리즘 1·2는 포함 최소와 크기 최소를 구분합니다. 그림 1b·2b는 설명에 남긴 특징을 시각적으로 표시합니다. [학회 원문](https://cdn.aaai.org/ojs/3964/3964-13-7023-1-10-20190703.pdf) |
| Tomu Tominaga, Naomi Yamashita, Takeshi Kurashima, 2026, IJCAI | *Psychological Benefits and Costs of Diversifying Algorithmic Recourse*. 표 2, 그림 3, §§4.1–4.2. 분석 대상 750명, 대안 1·3·7개 조건에서 선택지 다양성과 인지 부담을 비교했습니다. [학회 원문](https://ijcai.org/proceedings/2026/854) |
| João Marques-Silva, Mikoláš Janota, Inês Lynce, 2010, ECAI | *On Computing Backbones of Propositional Theories*. 정의 3이 백본, §3.1 알고리즘 1이 만족 모형 열거를 이용한 계산입니다. [원문](https://sat.inesc-id.pt/~mikolas/ecai10.pdf#page=2) |
| Bengt Aspvall, Michael F. Plass, Robert E. Tarjan, 1979, *Information Processing Letters* 8(3) | *A Linear-Time Algorithm for Testing the Truth of Certain Quantified Boolean Formulas*. pp. 121–122, 정리 1에 2-CNF의 리터럴 그래프와 강연결요소 판정이 나옵니다. [원문](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf) |
| A. V. Aho, M. R. Garey, J. D. Ullman, 1972, *SIAM Journal on Computing* 1(2) | *The Transitive Reduction of a Directed Graph*. 정리 1은 유한 방향성 비순환 그래프의 추이 축약이 유일함을 보입니다. [원문](https://www.cs.tufts.edu/comp/150FP/archive/al-aho/transitive-reduction.pdf#page=2) |
| Ana-Maria Popescu, Oren Etzioni, Henry Kautz, 2003, ACM IUI | *Towards a Theory of Natural Language Interfaces to Databases*. §6 표 1과 그림 5에서 처리 가능 범위와 응답 정밀도의 분모를 구별합니다. [원문](https://www.cs.virginia.edu/~rmw7my/papers/popescu-etzioni-kautz.pdf) |
| Jack FitzGerald 외 15명, 2023, ACL | *MASSIVE: A 1M-Example Multilingual Natural Language Understanding Dataset with 51 Typologically-Diverse Languages*. 부록 표 7·8·9의 `ko-KR`, `XLM-R Full` 열이 각각 전체 일치 67.5%, 의도 86.5%, 슬롯 F1 77.8%입니다. [학회 원문](https://aclanthology.org/2023.acl-long.235.pdf#page=20) |
| Shishir G. Patil, Huanzhi Mao, Fanjia Yan, Charlie Cheng-Jie Ji, Vishnu Suresh, Ion Stoica, Joseph E. Gonzalez, 2025, ICML | *The Berkeley Function Calling Leaderboard (BFCL): From Tool Use to Agentic Evaluation of Large Language Models*. §3.1은 함수 호출 유형, §5.1 표 1은 모델·유형별 정확도입니다. [학회 원문](https://proceedings.mlr.press/v267/patil25a.html) |
| Dongwei Jiang, Marcio Fonseca, Shay B. Cohen, 2024, NAACL | *LeanReasoner: Boosting Complex Logical Reasoning with Lean*. 표 1이 형식화·증명·최종 선택 정확도를 분리합니다. 팀의 단계별 평가에 가장 직접적인 비교입니다. [학회 원문](https://aclanthology.org/2024.naacl-long.416.pdf#page=6) |
| Liangming Pan, Alon Albalak, Xinyi Wang, William Yang Wang, 2023, Findings of EMNLP | *Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning*. 그림 1과 표 1에서 자연어 형식화와 풀이기를 나누고 5개 데이터셋에 사용한 표현을 제시합니다. [학회 원문](https://aclanthology.org/2023.findings-emnlp.248.pdf) |
| Xi Ye, Qiaochu Chen, Isil Dillig, Greg Durrett, 2023, NeurIPS | *SatLM: Satisfiability-Aided Language Models Using Declarative Prompting*. §§3.1–3.2는 선언적 제약을 만든 뒤 Z3로 풉니다. 논문의 제약에는 일차논리와 산술도 들어갑니다. [학회 원문](https://proceedings.neurips.cc/paper_files/paper/2023/hash/8e9c7d4a48bdac81a58f983a64aaf42b-Abstract-Conference.html) |

## 확인한 도구 문서와 팀 자료

| 저자·연도·저장소 | 제목, 확인한 위치와 활용 사실 |
|---|---|
| Model Context Protocol 프로젝트, 2025-06-18 사양 | *Tools*. “Listing Tools”, “Calling Tools”, “Tool”에 `tools/list`, `tools/call`, `inputSchema`가 정의돼 있습니다. [공식 사양](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) |
| Lean 프로젝트, 2026, Lean 4.36.0 공식 매뉴얼·`leanprover/lean4` | *The Lean Language Reference*, §14.5 및 §25.2. Henrik Böving의 *BVDecide* 모듈 “Options”, “Architecture”, “Axioms”에 SAT 실행·증명서·신뢰 범위가 있습니다. [전술 매뉴얼](https://lean-lang.org/doc/reference/4.36.0/Tactic-Proofs/Tactic-Reference/) · [버전 고정 소스](https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Elab/Tactic/BVDecide.lean) |
| Lean 프로젝트, 공식 설치 문서. 독립 발행연도 미표기 | *Install Lean*, Windows 절. Git·curl 확인과 `elan` 설치, 설치 후 터미널을 다시 여는 절차를 명시합니다. [공식 문서](https://lean-lang.org/install/manual/) |
| Lean community, Lean 4.36.0 대응판, GitHub `leanprover-community/repl` | *A read-eval-print-loop for Lean 4*. “Command mode”, “File mode”, “Tactic mode”. 환경 번호, 진단 메시지, JSON 전송 방식을 확인했습니다. [버전 고정 README](https://raw.githubusercontent.com/leanprover-community/repl/v4.36.0/README.md) |
| Auguste Poiroux, Viktor Kuncak, Antoine Bosselut, 2025, GitHub·PyPI | *LeanInteract: A Python Interface for Lean 4*. “Installation / Prerequisites”, “Windows”, “Troubleshooting”에 Python 버전, 경로 길이, 첫 빌드 비용이 나옵니다. [저장소](https://github.com/augustepoiroux/LeanInteract) · [설치 문서](https://augustepoiroux.github.io/LeanInteract/dev/user-guide/installation/) |
| Leni Aniva, Chuyue Sun, Brando Miranda, Clark Barrett, Sanmi Koyejo, 2025, TACAS·GitHub | *Pantograph: A Machine-to-Machine Interaction Interface for Advanced Theorem Proving, High Level Reasoning, and Data Extraction in Lean 4*. §4와 그림 2는 시스템 구조, Python 저장소의 “Installation”은 설치 경로입니다. [논문](https://link.springer.com/chapter/10.1007/978-3-031-90643-5_6) · [Python 저장소](https://github.com/stanford-centaur/PyPantograph) |
| lgosoup·lumos0107, 2026, 팀 GitHub 및 제공 메모 | PR #31의 *파트 B 조사*, *사전 시험* §1, 측정 스크립트와 #32의 두 댓글을 확인했습니다. 파트 A의 *3·4단계 해 보기와 파트 B 맞추기 준비* §§2–3은 질문에 붙인 12/4 본문을 사용했습니다. [PR #31](https://github.com/lumos0107/AI_Final_Project/pull/31) · [이슈 #32](https://github.com/lumos0107/AI_Final_Project/issues/32) |

## 확인하지 못한 것

- **한국어 단톡의 실제 표현 빈도와 질의 정확도.** “가면 갈게”를 참여자가 양방향으로 이해하는 비율, “가려면”을 필요조건과 충분조건 중 어느 쪽으로 묻는 비율, 팀의 질문 목록이 실제 요청을 얼마나 덮는지는 확인하지 못했습니다. MASSIVE·BFCL·LeanReasoner 수치는 각각 다른 과제에서 얻은 값입니다.
- **팀 환경의 종단 실행 시간.** 팀이 기록한 Windows 사슬 시험과 파트 A가 보고한 웹 Lean 시험은 이번 조사에서 재실행하지 않았습니다. 동일 PC에서 CLI·REPL·LeanInteract·Pantograph를 같은 참석식으로 비교한 수치, 235개 후보 일괄 검증 시간, PyPantograph의 해당 Windows 조합 설치 결과도 확인하지 못했습니다.
- **화면 설계의 최적값.** 설명 길이 2, 처음 표시할 대안 3개, 12/16 이후로 최대 질의를 미루는 결정은 팀 규모와 마감에 맞춘 추천입니다. 발표에서 직접 검증한 결과로 제시할 수 있는 것은 **팀 정답 대화에서의 정확도, 실제 검사한 Lean 목표, 같은 PC에서 측정한 시간**입니다.
