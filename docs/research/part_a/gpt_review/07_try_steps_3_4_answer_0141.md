## 1장. 가설 검증

**발언은 A안의 방향으로 옮기고, “누가 가나”의 기본 답은 전제에서 확정되는 참석자 명단으로 두는 것을 권합니다.** “가장 많이 가면 몇 명인가”는 별도 질문으로 계산할 수 있습니다. 지수·민호 예에서 두 사람이 함께 가는 안은 가능하지만, 두 사람 중 누구의 참석도 확정되지 않습니다.

참석자 집합을 \(X\), 외부 사실을 \(e\), 조건이 성립한 사람들의 집합을 \(F(X)=\{i:C_i(X,e)\}\)라 하겠습니다. 아래 1~4번은 \(e\)를 고정하고 참가자가 유한하며, \(X\subseteq Y\)이면 \(F(X)\subseteq F(Y)\)인 경우입니다. 참여자 원자를 `∧`, `∨`로만 조합하면 이 단조성이 보장됩니다. `→`까지 조건 안에 허용한다면 그 왼쪽의 참여자 원자는 부정 위치이므로 별도로 살펴야 합니다.

단조일 때 최소 고정점 \(L\)과 최대 고정점 \(G\)는 다음과 같습니다. [Tarski, 정리 1](https://people.csail.mit.edu/carroll/probSem/Documents/Tarski.pdf#page=1)

\[
L=\bigcap\{X:F(X)\subseteq X\},\qquad
G=\bigcup\{X:X\subseteq F(X)\}.
\]

| 가설 | 판정 | 증명 또는 반례 |
|---|---|---|
| 1. B안의 최대 인원 배정은 \(G\) 하나 | **맞음.** 전제가 정확히 `xᵢ → Cᵢ`이고 모든 참여자를 한 명씩 셀 때입니다. | B의 모형은 \(X\subseteq F(X)\)인 집합입니다. \(G\)는 이들을 모두 포함하고, 자신도 고정점이어서 B의 모형입니다. 다른 모형은 \(G\)의 진부분집합이므로 인원이 더 적습니다. 외부 원자와 SAT 보조변수는 인원에서 뺍니다. |
| 2. A안의 확정 참석은 \(L\), 확정 불참은 없음 | **맞음.** 전제가 `Cᵢ → xᵢ` 꼴뿐일 때입니다. | A의 모형은 \(F(X)\subseteq X\)인 집합입니다. 이들의 교집합이 \(L\)이므로 모든 모형에서 참석하는 사람은 정확히 \(L\)입니다. 전원 참석도 모형이므로 확정 불참자는 없습니다. 명시적 불참 등 추가 전제가 들어오면 다시 판정해야 합니다. |
| 3. 완성 `xᵢ ↔ Cᵢ`에서 참석 \(L\), 불참 \(G\) 밖, 미정 \(G\setminus L\) | **완성한 이론에 대해 맞음.** | 완성의 모형은 정확히 고정점입니다. \(L,G\)도 모형이고 모든 고정점은 그 사이에 있습니다. 따라서 \(G\setminus L\)의 원자는 \(L\)에서 거짓, \(G\)에서 참입니다. **A와 같아지는 것은 확정 참석뿐**입니다. 예컨대 \(C_s=\bot\)이면 A의 `⊥ → s`는 \(s\)를 미정으로 두지만, 완성한 `s ↔ ⊥`는 불참을 확정합니다. |
| 4. 지수·민호의 상호 조건에서 \(L=\varnothing,\ G=\{지수,민호\}\) | **맞음.** 별도의 참석 사실이 없는 경우입니다. | `지수 ← 민호`, `민호 ← 지수`의 고정점은 `00`, `11`입니다. 이 양의 규칙 프로그램의 유일한 ASP 안정 모형은 최소 모형 `00`입니다. `11`도 각자의 참을 상대 규칙이 뒷받침하는 *supported model*입니다. 공동귀납 논리 프로그래밍은 \(G\) 쪽 의미론을 다룹니다. [Inoue, §3.1](https://ijcai.org/proceedings/2011/160) · [Gupta 외, §1–2](https://personal.utdallas.edu/~gupta/iclp07paper.pdf) |
| 5. 참여자 부정이 있으면 고정점·유일성이 깨질 수 있고 모든 모형을 나열해야 함 | **앞부분은 맞고, 전수 나열은 선택입니다.** | \(F(a,b)=(\neg b,\neg a)\)의 고정점은 `10`, `01`입니다. 둘을 포함하는 최대 고정점은 없고 B의 최대 인원도 1명 동률입니다. \(F(a,b)=(b,\neg a)\)는 고정점이 아예 없지만 B에는 유일한 최대 배정 `01`이 있습니다. 원자별 결론과 동률 여부는 SAT 질의로 판정할 수 있습니다. |

3번의 ‘미정’은 사람별 판정입니다. 지수와 민호는 각각 미정이지만, **한 사람만 가는 조합은 불가능**합니다. 또 “철수가 가면 난 안 감”의 직접 번역은 `철수 → ¬나`, 즉 `¬(철수 ∧ 나)`입니다. 이 말에서 “철수가 빠지면 나는 간다”까지 나오지는 않습니다.

| 경계 사례 | 두 파트가 공유할 처리 규칙 |
|---|---|
| 교수 참석 등 외부 사실 | `교수 불참`을 채택하면 \(p=0\)으로 고정합니다. 전언을 끄면 그 전제를 제거합니다. 다른 정보가 없으면 \(p=0,1\) 양쪽이 열립니다. 외부 사실이 미정일 때의 확정 결론은 가능한 모든 경우에 공통인 결론입니다. |
| 아무 말도 안 한 사람 | **자유 원자**로 둡니다. 고정점을 계산할 때는 자유 입력으로 빼거나, 좌표를 유지해야 하면 \(F_u(X)=X_u\)로 둡니다. 반면 표준 Clark 완성은 정의 대상 원자의 규칙이 0개이면 `u ↔ False`를 만듭니다. 침묵한 사람에게 이 규칙을 적용하면 오답입니다. 자유 참가자까지 인원에 넣으면 단조 B의 최대안에는 그 사람도 들어갑니다. [Clark, ‘Data Base Completion’](https://www.doc.ic.ac.uk/~klc/NegAsFailure.pdf#page=1) |
| 한 사람이 조건을 두 번 말함 | 독립적인 **충분조건** `C₁ → i`, `C₂ → i`는 `(C₁ ∨ C₂) → i`입니다. 이 두 규칙이 모든 참석 사유라고 확인했을 때의 완성은 `i ↔ (C₁ ∨ C₂)`입니다. 독립적인 **필요조건** `i → C₁`, `i → C₂`는 `i → (C₁ ∧ C₂)`입니다. 충분조건과 필요조건이 섞이면 각각 보존합니다. 뒤 발언이 앞 발언의 정정이면 정정된 발언만 활성화합니다. |
| 무조건 참석·불참 | “난 무조건 가”는 사실 `i`, “난 못 가”는 사실 `¬i`로 넘깁니다. B에서 `i → True`만 만들면 불참 배정도 통과합니다. A에서 `False → i`만 만들어도 불참을 표현하지 못합니다. |

검산으로, 세 사람이 각각 다른 두 사람에 대한 단조 조건을 갖는 \(6^3=216\)개 조합을 전수 확인했습니다. 모두 1~3번의 식과 일치했습니다.

## 2장. 문헌과 원문 확인

| 제목 | 저자 | 학회·저널·발행처, 연도 | 원문에서 확인한 내용과 URL |
|---|---|---|---|
| *On Invited Inferences* | Michael L. Geis, Arnold M. Zwicky | *Linguistic Inquiry* 2(4), 1971 | 조건부 약속에서 `¬C → ¬x`까지 듣는 현상을 설명합니다. 저자들은 원래 약속과 거기서 유도되는 추론을 구별합니다. [저자 공개 원문](https://web.stanford.edu/~zwicky/on-invited-inferences.pdf) |
| *Pragmatics in the Last Quarter Century: The Case of Conditional Perfection* | Johan van der Auwera | *Journal of Pragmatics* 27(3), 1997 | 다른 충분조건의 존재가 대화에서 배제되는 문맥으로 `only if` 해석을 설명합니다. [논문 원문](https://web.mit.edu/24.954/www/files/vanderauwera.condperf.pdf#page=1) |
| *Focus Influences the Presence of Conditional Perfection: Experimental Evidence* | Marie-Christine Farr | *Proceedings of Sinn und Bedeutung* 15, 2011 | **실험 1**은 독일어로 진행됐고 프랑크푸르트대 학생 50명 중 48명을 분석했습니다. “언제 \(q\)인가”에서 **89.2%**, “\(p\)이면 무슨 일이 일어나는가”에서 **16.3%**가 제시된 답을 **불충분하다**고 판단했습니다. 저자는 이를 조건문 완성의 지표로 사용했습니다. [원문 §5.1–5.3](https://ojs.ub.uni-konstanz.de/sub/index.php/sub/article/download/374/307/619#page=10) |
| *A Lattice-Theoretical Fixpoint Theorem and Its Applications* | Alfred Tarski | *Pacific Journal of Mathematics* 5, 1955 | 완비격자 위 단조 함수에 대한 고정점 정리와 양 끝점의 공식을 확인했습니다. [원문 정리 1](https://people.csail.mit.edu/carroll/probSem/Documents/Tarski.pdf#page=1) |
| *Negation as Failure* | Keith L. Clark | *Logic and Data Bases*, Plenum Press, 1978 | 같은 머리를 갖는 규칙 몸체들의 **논리합**으로 정의를 완성합니다. 규칙이 없는 정의 대상의 처리도 명시합니다. [저자 공개 원문](https://www.doc.ic.ac.uk/~klc/NegAsFailure.pdf#page=1) |
| *Contributions to the Theory of Logic Programming* | Krzysztof R. Apt, M. H. van Emden | *Journal of the ACM* 29(3), 1982 | Horn 프로그램의 연산자와 최소·최대 고정점을 다룹니다. 일반적인 무한 프로그램에는 위에서 유한 번씩 반복한 결과의 교집합을 곧바로 gfp로 볼 수 없는 경우도 설명합니다. 이 프로젝트의 유한 부울 격자에서는 반복이 종료됩니다. [CWI 원문](https://ir.cwi.nl/pub/10272/10272D.pdf) |
| *Logic Programming for Boolean Networks* | Katsumi Inoue | IJCAI, 2011 | §3.1에 `규칙 모형 ⇔ Tₚ(I) ⊆ I`, `supported model ⇔ Tₚ(I)=I ⇔ 완성의 모형`이 명시돼 있습니다. [학회 원문](https://ijcai.org/proceedings/2011/160) |
| *Consistency of Clark’s Completion and Existence of Stable Models* | François Fages | *Methods of Logic in Computer Science* 1, 1994 | 양의 의존 관계에 적절한 순위를 줄 수 있으면 완성의 모형과 안정 모형이 일치합니다. 유한 명제 프로그램의 양의 상호 순환은 이 충분조건을 충족하지 않습니다. [저자 공개본](https://lifeware.inria.fr/~fages/Papers/MLCS.pdf) |
| *Coinductive Logic Programming* | Luke Simon, Ajay Mallya, Ajay Bansal, Gopal Gupta | ICLP, LNCS 4079, 2006 | 출판사 초록에서 최대 고정점 의미론과 공동귀납적 증명 탐색을 확인했습니다. **원문 본문은 못 엶.** [출판사 초록](https://link.springer.com/chapter/10.1007/11799573_25) |
| *Coinductive Logic Programming and Its Applications* | Gopal Gupta, Ajay Bansal, Richard Min, Luke Simon, Ajay Mallya | ICLP, LNCS 4670, 2007 | 귀납과 lfp, 공동귀납과 gfp의 대응 및 공동귀납적 실행 방법을 설명합니다. [저자 공개 원문](https://personal.utdallas.edu/~gupta/iclp07paper.pdf#page=1) |
| *The Private Provision of Public Goods via Dominant Assurance Contracts* | Alexander Tabarrok | *Public Choice* 96, 1998 | 서명 인원 \(K\)를 기준으로 계약 성공·실패를 결정합니다. 논문의 지배적 확신 계약은 실패 시 수락자에게 보너스도 지급합니다. [저자 공개 원문](https://mason.gmu.edu/~atabarro/PrivateProvision.pdf) |
| *PledgeBank – Overview and Options for Member Consideration* | Andrew Green, 부록 서비스 설명 mySociety | Royal Borough of Windsor and Maidenhead, Big Society Panel, 2013 | 개설자가 **다른 사람**의 목표 수와 기한을 정하고 실제 서명 수로 성패를 판단했습니다. 서명 기준 달성과 약속한 행동의 실제 이행은 별개입니다. [보고서 §17.1–17.5 및 부록](https://rbwm.moderngov.co.uk/Data/Big%20Society%20Panel/201305151900/Agenda/4.%20meetings%20130515%20bsp%20Pledgebank%20report.pdf#page=5) |
| *Stable Invitations* | Hooyeon Lee, Yoav Shoham | AAAI, 2015 | **특정 친구들이 오고, 기피하는 사람은 오지 않고, 인원도 맞아야 참석**하는 선호를 모형화했습니다. 주최자는 초대받은 사람의 참여 의사와 제외된 사람의 합류 유인을 고려해 안정적인 최대 초대 집합을 찾습니다. B안에 가까운 연구 선례입니다. [학회 원문](https://ojs.aaai.org/index.php/AAAI/article/download/9296/9155#page=1) |
| *Communication Device with Capability for Handling Conditional Acceptance of Meeting Requests* | David V. MacFarlane, Neil P. Adams, Christopher R. Wormald | 미국 공개특허출원 US20110295642A1, 2011 | 회의 초대에서 특정인이 수락하는지에 따라 다른 사람의 응답을 갱신하는 사례가 있습니다. 확인한 자료의 성격은 공개 설계 명세입니다. [공개명세서](https://patents.google.com/patent/US20110295642A1/en) |

PledgeBank를 앱에 적용할 때 특히 중요한 점은 **세는 대상**입니다. “다른 5명이 서명하면 나도 참여”라면 기한까지 들어온 다른 사람의 **서명**을 셉니다. 가능한 참석 배정을 최대화해 5명을 만들어 내는 방식과 결정 절차가 다릅니다. [PledgeBank 운영 자료](https://rbwm.moderngov.co.uk/Data/Big%20Society%20Panel/201305151900/Agenda/4.%20meetings%20130515%20bsp%20Pledgebank%20report.pdf#page=5)

## 3장. 권하는 안과 화면

**권고.** “수빈이 가면 나도 감”은 `수빈 → 지현`, “수빈이 갈 때만 감”은 `지현 → 수빈`으로 저장합니다. 방향을 가르는 가장 좋은 시험값은 **수빈 불참·지현 참석**입니다. 첫 발언은 이 경우를 열어 두고, 두 번째 발언은 이를 금지합니다. `↔`는 두 방향을 명시했거나 당사자가 등록한 조건이 전부라고 확인했을 때 사용합니다.

| 화면 | 보여 줄 내용 |
|---|---|
| **현재 발언으로 확정** | `참석 확정`, `불참 확정`, `미정`을 표시합니다. 사람을 누르면 근거 발언을 보여 줍니다. 미정 중 본인이 응답하지 않은 사람에게는 `본인 응답 없음`을 덧붙입니다. |
| **조건을 바꾸어 보기** | `조교 전언 반영` 같은 스위치로 어떤 결론이 바뀌는지 보여 줍니다. 사용자가 임시로 가정한 사실과 원래 발언을 구별해 표시합니다. |
| **최대 참석안** | 사용자가 요청하면 원래 전제를 만족하는 최대 인원과 명단을 보여 줍니다. 동률이면 대표 명단과 다른 가능한 명단을 표시합니다. 참가자들이 참석 사유 전체를 확인한 경우에는 `등록 조건으로 가능한 최대안`도 계산할 수 있습니다. |
| **전제 충돌** | 참석 집계 대신 함께 성립할 수 없는 원문 발언 묶음을 표시합니다. 조교 전언이 충돌에 관여했다면 같은 화면에서 그 전언을 끄고 결과를 확인할 수 있게 합니다. |

**두 예의 계산 결과**는 다음과 같습니다. 교수는 외부 원자로 두었습니다.

| 대화와 채택한 전제 | 기본 화면 | 최대안 또는 근거 |
|---|---|---|
| 파트 A의 MT, 조교 전언 **켬** | **수빈·지현·준호 참석 확정** | 교수 불참 → 수빈 참석 → 지현 참석 → 지현과 수빈이 모두 가므로 준호 참석. 민수의 질문과 조교의 전언은 두 사람 자신의 참석 약속을 만들지 않습니다. |
| 같은 MT, 조교 전언 **끔** | 수빈·지현·준호 모두 **미정** | 교수 불참이면 셋 다 갑니다. 교수 참석이면 원래 발언만으로는 셋 모두 불참하는 경우와 셋 모두 참석하는 경우가 가능합니다. |
| 파트 B의 네 학생, 교수 참석, **B식** | 지수·민호 **미정**, 서연·하은 **불참 확정** | 가능한 학생 명단은 `∅`와 `{지수, 민호}`뿐입니다. **최대 2명**은 정확한 최적화 결과입니다. |
| 같은 네 발언과 교수 참석, **A식** | 네 학생 모두 **미정** | 전원 참석도 허용되어 **최대 4명**입니다. “교수님 안 오시면 갈게”만으로 교수 참석 시 서연 불참이 확정되지 않기 때문입니다. |

따라서 B 문서의 “최대화하면 A식에서 전원 참석이 나온다”는 지적은 해당 규칙에 대해 맞습니다. 다만 A식도 `조건 참·화자 불참`인 배정은 배제합니다. 특히 지수·민호 두 문장을 함께 뒤집으면 `{j → m, m → j}`라는 **같은 전제 집합**이 남습니다. 두 사람 예는 번역 방향을 판별하는 시험으로 사용할 수 없습니다.

**Farr와의 관계.** 일반 발화마다 `↔`를 자동 부여하면 문맥에 따라 해석이 달라진다는 실험 결과를 반영하기 어렵습니다. 반면 “여기에 등록한 참석 사유가 전부”라는 입력을 당사자가 별도로 확인하면, `↔`는 그 확인까지 담은 식입니다. 한국어 단톡방에서 어느 해석이 얼마나 흔한지는 별도의 실증 문제입니다. [Farr, 실험 1](https://ojs.ub.uni-konstanz.de/sub/index.php/sub/article/download/374/307/619#page=10)

## 4장. 넘기는 형식과 Lean 한글 이름

**파트 A는 버전이 있는 JSON 논리식 나무를 넘기고, Python과 Lean이 같은 나무를 읽도록 하는 편이 좋습니다.** LLM은 화자·조건·방향·근거 발언을 채우고, 코드가 AST를 만듭니다. 예를 들어 다음은 지현 발언 하나의 전달값입니다.

```json
{
  "version": 1,
  "event": "mt1",
  "utterance": "u2",
  "speaker": "jihyeon",
  "text": "수빈이 가면 나도 감",
  "formula": {
    "op": "imp",
    "left":  {"op": "atom", "id": "attend_subin_mt1"},
    "right": {"op": "atom", "id": "attend_jihyeon_mt1"}
  }
}
```

원자 표에는 `id`, 한국어 표시 이름, `참여자/외부`, 집계 대상 여부를 둡니다. 발언 표에는 전언 여부와 활성 상태를 둡니다. 파트 B의 `확정 판정`, `가능성`, `최대 인원`은 별도 질의 필드입니다. 그러면 질문을 바꾸거나 전언을 꺼도 발언의 화살표를 다시 만들 필요가 없습니다.

**Lean 4.36.0에서는 `지현`을 일반 식별자로 바로 쓸 수 없고, `«지현»`은 인용 식별자로 쓸 수 있습니다.** `isIdFirst`는 ASCII 알파벳, `_`, `isLetterLike`가 허용하는 문자를 받습니다. `isIdRest`에도 한글 음절 범위가 없습니다. `지`는 `U+C9C0`, `현`은 `U+D604`이고 둘 다 허용 범위 밖입니다. 파서는 `«`를 만나면 `»`까지 인용 식별자로 읽습니다. 파트 A의 관찰과 소스가 일치합니다. 파트 B 문구는 **“한글 이름은 `«지현»`처럼 인용해 쓸 수 있다”**로 고치면 정확합니다. [Lean 4 개발팀, *Init.Meta.Defs*, v4.36.0, 2026](https://github.com/leanprover/lean4/blob/v4.36.0/src/Init/Meta/Defs.lean#L90-L130) · [*Init.Data.Char.Basic*](https://github.com/leanprover/lean4/blob/v4.36.0/src/Init/Data/Char/Basic.lean#L93-L113) · [*Lean.Parser.Basic*](https://github.com/leanprover/lean4/blob/v4.36.0/src/Lean/Parser/Basic.lean#L900-L931)

## 5장. 4단계 구현과 Lean 검증

**전수 조사 기준은 사람 수보다 미고정 부울 원자 수로 잡으세요.** 미고정 원자 20개면 \(2^{20}=1{,}048{,}576\)개 배정입니다. 작은 입력은 Python `itertools.product`나 비트마스크로 한 번 순회하면 됩니다. 모형들의 참석자 **교집합**이 확정 참석, **합집합 밖**이 확정 불참입니다. 모형 수가 0이면 먼저 `전제 충돌`을 반환합니다.

| 기능 | 구현 방법 |
|---|---|
| 큰 입력 | AST를 바로 번역하기 쉬운 **z3**로 시작하는 것을 권합니다. 이미 CNF 변환이 있으면 **PySAT**도 적합합니다. 모형과 인원수는 원래 참여자 원자로만 읽습니다. 작은 입력에서 전수 조사 결과와 대조할 수 있습니다. |
| 원자별 함의와 가능성 | 먼저 `SAT(Γ)`를 확인합니다. 일관된 Γ에서 `UNSAT(Γ ∧ ¬p)`이면 **참석 확정**, `UNSAT(Γ ∧ p)`이면 **불참 확정**, 둘 다 SAT이면 **미정**입니다. 일반 목표 \(\varphi\)에도 같은 검사를 씁니다. `참일 수 있음`은 `SAT(Γ ∧ φ)`입니다. |
| 충돌 전제 한 묶음 | 발언별로 선택 변수 \(s_k\)를 두고 `sₖ → 발언식ₖ`를 추가합니다. 활성 발언을 가정해 UNSAT 코어를 얻은 뒤, 한 발언을 빼도 여전히 UNSAT이면 그 발언을 버립니다. 마지막 묶음이 **포함관계상 최소인 MUS**입니다. 발언 수가 가장 작은 묶음이라는 보장은 없습니다. 전언도 선택 가능한 전제로 두어야 원문에 충돌 원인을 표시할 수 있습니다. |
| lfp·gfp | 단조 조건 모드에서 빈 집합으로 시작해 `X = F(X)`가 될 때까지 **모든 좌표를 동시에** 갱신하면 lfp입니다. 전원 집합으로 시작하면 gfp입니다. \(n\)명일 때 각 방향에서 값이 바뀌는 단계는 최대 \(n\)번입니다. 부정·혼합 제약이 있는 일반 AST는 SAT로 처리합니다. |
| 최대 인원·동률 | `Γ ∧ (참석수 ≥ k)`의 SAT 여부로 가장 큰 \(k\)를 찾습니다. `참석수 = k`를 고정하고 첫 명단의 **참여자 배정**을 막아 다시 SAT이면 다른 최적 명단이 있습니다. 전체 모형을 나열할 필요가 없습니다. |
| 열쇠 원자 | 앱에서는 **“이 원자의 값을 가정하면 다른 사람의 확정 상태가 달라짐”**으로 정의하는 것을 권합니다. `Γ ∧ a`와 `Γ ∧ ¬a`가 모두 가능한지 확인하고 다른 사람의 3값 상태를 다시 계산합니다. 다른 모든 사람의 값까지 고정하고 \(a\)만 뒤집으면 그 사람들의 참석값은 정의상 그대로입니다. |

PySAT의 공식 예제에서도 UNSAT 코어를 발언 삭제 방식으로 줄이는 데 쓸 수 있는 알고리즘을 확인했습니다. [Alexey Ignatiev, Antonio Morgado, Joao Marques-Silva, *PySAT: A Python Toolkit for Prototyping with SAT Oracles*, SAT 2018](https://alexeyignatiev.github.io/assets/pdf/imms-sat18-preprint.pdf) · [PySAT 개발팀, *A Deletion-Based MUS Extractor*, 공식 API 문서, 발행연도 미표기](https://pysathq.github.io/docs/html/api/examples/musx.html) · [Nikolaj Bjørner, Leonardo de Moura, Lev Nachmanson, Christoph M. Wintersteiger, *Programming Z3*, SETSS 강의록, 2019](https://theory.stanford.edu/~nikolaj/programmingz3.html)

**“Python이 계산하고 Lean이 검증”하는 분업은 가능합니다.** 가장 단순한 구성은 Python이 결론·예시 배정·최적값을 제시하고, Lean이 같은 AST에서 검증할 명제를 만드는 것입니다.

| Python 결과 | Lean이 확인할 것 |
|---|---|
| 참석 확정 또는 전제 충돌 | 각각 모든 배정에서 `Γ → p` 또는 `Γ → False` |
| 참석 가능 또는 미정 | 가능은 `Γ ∧ p`를 만족하는 구체적 배정 하나. 미정은 `p=true`, `p=false` 각각에 대한 구체적 모형 하나씩 |
| 최대 \(k\)명 | 실제 \(k\)명인 모형 하나와, 모든 모형의 참석수가 \(k\) 이하라는 증명 |
| MUS | 그 발언 묶음의 UNSAT 증명과, 각 발언을 하나씩 뺐을 때의 SAT 증인 |

Lean 4.36.0의 `bv_decide`는 `Bool`·고정 폭 `BitVec` 목표를 처리합니다. 외부 SAT 솔버가 생성한 **LRAT 불만족 증명서**를 Lean에서 건전성이 증명된 검사기로 확인합니다. 기본 경로에서는 컴파일된 검사 결과를 사용하므로 **Lean 컴파일러도 신뢰 범위에 포함**됩니다. 프로젝트에서는 참여자별 `Bool`로 목표를 생성하고, 구체적 SAT 증인은 해당 배정에서 식을 직접 평가하면 됩니다. Python 솔버가 만든 임의의 증명서를 넘길 필요는 없습니다. 저장한 LRAT를 `bv_check`로 다시 읽는 경우에는 Lean이 생성한 같은 CNF에 대응해야 합니다. [Lean 4 개발팀, *Lean.Elab.Tactic.BVDecide*, v4.36.0, 2026](https://github.com/leanprover/lean4/blob/v4.36.0/src/Lean/Elab/Tactic/BVDecide.lean#L18-L61) · [*The Lean Language Reference*, v4.36.0, Tactic Reference](https://lean-lang.org/doc/reference/4.36.0/Tactic-Proofs/Tactic-Reference/)

## 6장. 확인 못 한 것

| 항목 | 확인 범위 |
|---|---|
| 한국어 단톡방의 실제 해석 비율 | Farr의 독일어 실험 수치는 원문에서 확인했습니다. 한국어 MT 대화의 “가면 갈게”가 어느 비율로 `↔`로 해석되는지 직접 측정한 자료는 이번 조사에서 확인하지 못했습니다. A안을 기본값으로 삼는 것은 이 프로젝트의 설계 권고입니다. |
| 공동귀납 LP | Simon 외 2006년 ICLP 논문의 본문은 **못 엶**. 출판사 초록과 같은 연구진의 2007년 논문 본문을 확인했습니다. |
| 실제 일정 서비스 | PledgeBank의 당시 서비스 FAQ는 **못 엶**. 목표 인원·기한 규칙은 2013년 보고서와 운영자 설명에서 확인했습니다. 특정인의 참석을 조건으로 삼은 학회 연구와 회의 초대 설계 명세도 확인했습니다. 이 명세가 상용 캘린더에 배포됐는지는 확인하지 못했습니다. |
| Lean 재실행과 성능 | 한글 이름과 LRAT는 **v4.36.0 태그의 소스**로 확인했습니다. 12월 2일의 웹 편집기 실행은 재현하지 않았습니다. 예시 진리표와 216개 단조 조합은 직접 검산했고, 20원자 기준은 실행시간을 실측한 경계가 아닌 구현 시작값입니다. |
