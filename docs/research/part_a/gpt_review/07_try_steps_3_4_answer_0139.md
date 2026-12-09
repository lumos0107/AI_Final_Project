## 1장. 가설 검증

**파트 A의 번역과 함의 판정을 기본값으로 권합니다.** “수빈이 가면 나도 감”은 `수빈 → 나`로 기록합니다. 수빈이 불참해도 내가 다른 이유로 가는 경우는 이 약속과 양립합니다. `나 → 수빈`으로 바꾸면 그 경우를 금지하고, 오히려 수빈만 가는 경우를 허용합니다. **“누가 간다고 결론 낼 수 있나”와 “최대로 몇 명이 함께 갈 수 있나”는 같은 전제에 물을 수 있는 서로 다른 질문**입니다.

참석자 집합을 \(N\), 참석하는 사람들의 집합을 \(S\subseteq N\)이라 하겠습니다. 외부 사실 \(e\)를 고정하고 \(F(S)=\{i:C_i(S,e)\}\)로 둡니다. 아래 1~4의 공통 전제는 **유한한 참석자, 참석자에 대해 단조인 \(F\), 각 행에 명시한 식으로만 구성한 전제**입니다. 단조란 \(S\subseteq S'\)이면 \(F(S)\subseteq F(S')\)라는 뜻입니다. 조건을 `∧`, `∨`, 리터럴로 풀었을 때 참석자 원자가 모두 양수이면 충분합니다. 고정된 외부 사실 `¬교수참석`은 그대로 써도 됩니다. [Tarski 원문, 정리 1](https://msp.org/pjm/1955/5-2/pjm-v5-n2-p11-s.pdf)

| 가설 | 판정 | 증명 또는 반례 |
|---|---|---|
| 1. B의 최대 명단은 gfp이고 유일하다 | **성립** | B의 모형은 정확히 \(S\subseteq F(S)\)인 집합이다. 그 합집합 \(G\)가 최대 고정점이다. 따라서 모든 B 모형이 \(G\)에 포함되고 \(G\) 자체도 모형이다. 참석자 전원을 한 명씩 세면 \(G\)의 진부분집합은 인원이 더 적다. 유일한 최적 명단은 \(G\)다. |
| 2. A의 확실한 참석자는 lfp이고 확실한 불참자는 없다 | **성립** | A의 모형은 정확히 \(F(S)\subseteq S\)인 집합이다. 그 교집합 \(L\)이 최소 고정점이므로 모든 모형에서 참인 참석자는 정확히 \(L\)이다. 전원 참석 \(N\)도 A의 모형이므로 어느 참석자도 거짓으로 강제되지 않는다. |
| 3. 완성식에서 참석 \(=L\), 불참 \(=N\setminus G\), 미정 \(=G\setminus L\) | **성립. A의 결론과는 일부 달라짐** | `xᵢ ↔ Cᵢ`의 모형은 \(F(S)=S\)인 집합이다. 모든 고정점이 \(L\)과 \(G\) 사이에 있고 양 끝이 실제 모형이다. 두 끝에서 값이 다르면 미정이다. 예컨대 \(C_i=\bot\)이면 A에서 \(i\)는 미정이지만 완성하면 불참이다. **A의 확실한 참석자**와 **B의 최대 명단**은 읽어 낼 수 있지만, 완성 후 얻은 불참을 A의 결론으로 표시하면 오류다. |
| 4. 서로를 기다리는 두 사람은 lfp에서 빠지고 gfp에 들어간다 | **성립** | 지수와 민호만 있고 \(F(j,m)=(m,j)\)이면 고정점은 `00`, `11`이다. 사실 없이 `j ← m`, `m ← j`만 둔 양의 논리 프로그램의 유일한 ASP 안정 모형은 `00`이다. `11`도 두 규칙이 서로를 지지하는 *supported model*이다. 공동귀납 해석은 이 최대 고정점을 허용한다. |
| 5. 부정이 있으면 gfp나 최적 명단의 유일성을 잃고 모든 모형을 나열해야 한다 | **앞부분은 가능성으로서 맞고, 전수 나열은 불필요** | \(F(a,b)=(\neg b,a)\)는 고정점이 하나도 없지만 B의 최대 명단은 `{a}` 하나다. \(F(a,b)=(\neg b,\neg a)\)에서는 `{a}`, `{b}`가 모두 최대 1명 명단이고 둘을 포함하는 고정점이 없다. SAT 질의로 확정·가능·동률을 판정할 수 있다. 부정이 있어도 식을 단순화한 결과가 단조일 수 있다. |

1번의 합집합 주장은 짧게 직접 보일 수 있습니다. 모든 후고정점 \(S\)에 대해 \(S\subseteq F(S)\subseteq F(G)\)이므로 \(G\subseteq F(G)\)입니다. 단조성으로 \(F(G)\subseteq F(F(G))\)이므로 \(F(G)\)도 합집합에 들어갑니다. 따라서 \(F(G)\subseteq G\)이고 \(F(G)=G\)입니다. 2번은 포함관계를 뒤집은 교집합 논증입니다. [Apt·van Emden 원문, §2](https://ir.cwi.nl/pub/10272/10272D.pdf)

| 실제 대화에서 생기는 경우 | 적용할 규칙 |
|---|---|
| 교수 참석 여부를 모름 | 교수 참석·불참을 각각 허용한다. **반드시**는 허용된 모든 경우에서, **가능**은 적어도 한 경우에서 판정한다. 전언을 끄면 `¬교수참석`이라는 전제를 제거한다. `교수참석`을 새로 추가할 근거는 없다. 교수는 학생 참석 인원에서 제외한다. |
| 자기 참석에 관해 아무 말도 하지 않음 | 그 사람에 관한 정의를 만들지 않고 자유 원자로 둔다. 고정점 계산에 좌표가 필요하면 \(F_u(S)=S_u\)로 두면 된다. 표준 Clark completion은 정의 규칙이 0개이면 `u ↔ False`를 만들기 때문에, 앱에서 **미응답자를 열린 입력으로 지정**해야 한다. 자유 좌표까지 최대화하면 그 사람도 최대 명단에 들어간다. 반대로 집계에서 빼면 전체 배정의 유일성은 보장되지 않는다. [Clark 원문, 「Data Base Completion」](https://www.doc.ic.ac.uk/~klc/NegAsFailure.pdf#page=10) |
| 한 사람이 충분조건 두 개를 독립적으로 말함 | `C₁ → x`, `C₂ → x`는 `(C₁ ∨ C₂) → x`와 동치다. 참석 사유가 이 둘로 완전하다는 추가 전제가 있으면 `x ↔ (C₁ ∨ C₂)`다. 발언별로 각각 `↔`를 붙이면 과도하게 강해진다. |
| 한 사람이 필요조건 두 개를 말함 | `x → D₁`, `x → D₂`는 `x → (D₁ ∧ D₂)`다. 따라서 **각 발언을 뒤집은 B**와 **충분조건을 OR로 모은 뒤 완성한 안**은 서로 다른 \(F\)를 쓸 수 있다. 가설 3의 비교에는 같은 \(F\)가 필요하다. “둘 다 가면”은 처음부터 본문 하나 `D₁ ∧ D₂`이고, 앞말을 정정했다면 유효한 발언만 남긴다. |
| 확정 발언·배타 조건·정원 제한이 있음 | “난 간다”는 `x`, “난 못 간다”는 `¬x`를 그대로 보존한다. B에서 `x → True`로는 참석을 강제할 수 없다. “철수가 가면 난 안 감”은 `철수 → ¬나`, 곧 `¬(철수 ∧ 나)`다. 철수가 빠졌을 때의 내 참석은 열려 있다. 이런 제약이 섞이면 전체 \(\Gamma\)로 판정한다. |

## 2장. 문헌과 원문 확인

| 제목 | 저자 · 학회·저널 또는 발행처 · 연도 | 확인한 내용과 URL |
|---|---|---|
| *On Invited Inferences* | Michael L. Geis, Arnold M. Zwicky · *Linguistic Inquiry* 2(4) · 1971 | `if p, q`에서 `if not p, not q`를 흔히 추론하는 현상을 conditional perfection으로 설명한다. [게재본 스캔](https://web.stanford.edu/~zwicky/on-invited-inferences.pdf) · [저자들의 작업논문 본문](https://linguistics.osu.edu/sites/default/files/workingpapers/osu_wpl_08.pdf#page=167) |
| *Pragmatics in the Last Quarter Century: The Case of Conditional Perfection* | Johan van der Auwera · *Journal of Pragmatics* 27(3) · 1997 | `if`를 `only if`까지 포함해 받아들이는 문맥과 화용론적 설명을 검토한다. 같은 저자의 같은 해 책 장과 구별했다. [논문 원문](https://web.mit.edu/24.954/www/files/vanderauwera.condperf.pdf#page=1) |
| *Conditional Perfection* | Johan van der Auwera · *On Conditionals Again*, John Benjamins · 1997 | 별도 책 장, 169–190쪽. 서지 확인. 본문 **못 엶**. [출판사 서지](https://benjamins.com/catalog/cilt.143.10auw) |
| *Focus Influences the Presence of Conditional Perfection: Experimental Evidence* | Marie-Christine Farr · *Proceedings of Sinn und Bedeutung 15* · 2011 | 실험 1은 독일어로 진행했다. 프랑크푸르트대 학생 50명 중 2명을 제외한 **48명**을 분석했다. “언제 \(q\)인가” 문맥에서 **89.2%**, “\(p\)이면 어떻게 되나” 문맥에서 **16.3%**가 조건문 답변을 불충분하다고 판단했다. 저자가 이를 완성 추론의 지표로 사용했다. [원문 §§5.1–5.3](https://ojs.ub.uni-konstanz.de/sub/index.php/sub/article/download/374/307/619#page=10) |
| *Conditional Promises and Threats – Cognition and Emotion* | Sieghard Beller · *Proceedings of the Annual Meeting of the Cognitive Science Society* 24 · 2002 | 조건부 약속에서 조건 충족 시 생기는 의무와, 미충족 시에도 자발적으로 행동할 수 있는 허용을 구별한다. “안 와도 내가 갈 수 있음”을 이해하는 데 가까운 연구다. [원문](https://escholarship.org/uc/item/2x99t1zc.pdf#page=2) |
| *A Lattice-Theoretical Fixpoint Theorem and Its Applications* | Alfred Tarski · *Pacific Journal of Mathematics* 5(2) · 1955 | 완비격자의 단조 함수에서 후고정점의 합과 전고정점의 교로 두 극단 고정점을 얻는다. [원문 정리 1](https://msp.org/pjm/1955/5-2/pjm-v5-n2-p11-s.pdf) |
| *Negation as Failure* | K. L. Clark · *Logic and Data Bases*, Plenum · 1978 | 같은 결론의 규칙 본문들을 OR로 묶고 역방향을 더한다. 해당 술어의 규칙이 없을 때 거짓으로 닫는 식도 명시한다. [원문](https://www.doc.ic.ac.uk/~klc/NegAsFailure.pdf#page=10) |
| *Contributions to the Theory of Logic Programming* | K. R. Apt, M. H. van Emden · *Journal of the ACM* 29(3) · 1982 | Horn 프로그램의 연산자와 최소·최대 고정점 의미론을 전개한다. [게재본](https://ir.cwi.nl/pub/10272/10272D.pdf) |
| *Logic Programming for Boolean Networks* | Katsumi Inoue · IJCAI · 2011 | §3.1에 **supported model ⇔ \(T_P\)의 고정점 ⇔ Clark completion의 모형**이 명시돼 있다. 프로젝트의 유한 불리언 식과 직접 연결된다. [원문 §3.1](https://www.ijcai.org/Proceedings/11/Papers/160.pdf#page=2) |
| *The Stable Model Semantics for Logic Programming* | Michael Gelfond, Vladimir Lifschitz · ICLP/SLP · 1988 | 안정 모형을 환원한 프로그램의 최소 모형으로 정의한다. 양의 규칙만 있으면 환원 후에도 같은 프로그램이다. [원문](https://www.cs.utexas.edu/~vl/papers/stable.pdf) |
| *Consistency of Clark’s Completion and Existence of Stable Models* | François Fages · *Methods of Logic in Computer Science* 1 · 1994 | 양의 의존에 저자 정리의 순서 조건이 있으면 완성 모형과 안정 모형이 일치한다. 유한 명제 프로그램에서는 양의 의존 그래프가 비순환이면 충분하다. 지수·민호의 상호 의존은 이 조건을 벗어난다. [원문 정리 3.2](https://lifeware.inria.fr/~fages/Papers/MLCS.pdf) |
| *Coinductive Logic Programming* | Luke Simon, Ajay Mallya, Ajay Bansal, Gopal Gupta · ICLP · 2006 | 출판사 초록에서 gfp로 공동귀납 의미를 준다는 점을 확인했다. 본문 **못 엶**. [출판사 초록](https://link.springer.com/chapter/10.1007/11799573_25) |
| *Co-Logic Programming: Extending Logic Programming with Coinduction* | Luke Simon, Ajay Bansal, Ajay Mallya, Gopal Gupta · ICALP · 2007 | 저자 공개본에서 공동귀납 술어의 gfp와 귀납 술어의 lfp를 확인했다. 저자 순서는 출판사 기준이다. [저자 공개본 §2](https://personal.utdallas.edu/~gupta/cologic.pdf#page=1) · [게재 서지](https://link.springer.com/chapter/10.1007/978-3-540-73420-8_42) |
| *The Private Provision of Public Goods via Dominant Assurance Contracts* | Alexander Tabarrok · *Public Choice* 96 · 1998 | 충분한 인원이 약속하면 사업을 실행한다. 일반 확신 계약과, 미달 시 수락자에게 보상을 주는 지배적 확신 계약을 구별한다. [원문 §§1–2](https://mason.gmu.edu/~atabarro/PrivateProvision.pdf) |
| *PledgeBank – Overview and Options for Member Consideration* | Royal Borough of Windsor and Maidenhead, 책임자 Andrew Elkington, 부록 A mySociety 자료 · Big Society Panel · 2013 | “다른 \(N\)명이 동참하면 하겠다”는 서약, 마감, 실제 서명 수와 목표 달성 사례를 확인했다. **마감까지 동참을 표시한 사람 수**가 기준이다. [보고서와 부록 A](https://rbwm.moderngov.co.uk/Data/Big%20Society%20Panel/201305151900/Agenda/4.%20meetings%20130515%20bsp%20Pledgebank%20report.pdf#page=5) |
| *Stable Invitations* | Hooyeon Lee, Yoav Shoham · AAAI · 2015 | 모임에 꼭 함께 와야 할 사람, 오면 안 되는 사람, 허용 인원을 입력한다. 초대받은 사람의 참석 선호와 빠진 사람의 합류 선호까지 고려한 뒤 최대 초대 명단을 찾는다. B보다 강한 안정성 요건을 둔 실제 연구다. [학회 게재본](https://cdn.aaai.org/ojs/9296/9296-13-12824-1-2-20201228.pdf) |
| *Communication Device with Capability for Handling Conditional Acceptance of Meeting Requests* | David V. MacFarlane, Neil P. Adams, Christopher R. Wormald · 미국 공개특허 US20110295642A1 · 2011 | 초대받은 사람이 다른 초대자의 응답을 자기 수락 조건으로 선택하고, 조건이 판명되면 달력 상태를 갱신하는 설계를 명시한다. [공개 명세서와 그림 5·6](https://patents.google.com/patent/US20110295642A1/en) |

## 3장. 권하는 안과 화면

**첫 화면은 ‘발언으로 확인되는 참석’으로 두고, ‘최대 참석 조합’은 별도 보기로 두는 안**을 권합니다. 누군가의 이름이 최대 명단에 들어갔다는 이유로 그 사람의 응답을 ‘참석 확정’으로 바꾸면, 다음 두 사례 모두에서 잘못된 정보를 전달하게 됩니다.

| 입력 상황 | 화면에 표시할 결과 |
|---|---|
| 파트 A MT, 조교 전언 켬 | **발언상 참석 3명 — 수빈·지현·준호.** 근거를 누르면 `교수 불참(조교 전언) → 수빈 참석 → 지현 참석 → 둘 다 참석하므로 준호 참석`을 보여 준다. 민수의 질문과 조교의 전언에는 각자의 참석 응답이 없다. 두 사람을 명단에 올린다면 ‘자기 참석 미응답’이다. |
| 같은 MT, 전언 끔 | **수빈·지현·준호 모두 미정.** “교수님이 안 오시는 것으로 확인되면 세 사람 참석”이라는 조건부 결과는 보여 줄 수 있다. |
| 파트 B 시험 예, 교수 참석 | **A의 방향**으로 읽으면 네 학생 모두 미정이고, 네 명 모두 가는 것도 가능하다. **B의 식**으로 계산하면 가능한 명단은 정확히 `∅`와 `{지수, 민호}`다. 따라서 **최대 2명**, 서연·하은은 불참, 지수·민호는 미정이다. 같은 조건을 `↔`로 완성해도 이 사례에서는 \(L=\varnothing\), \(G=\{\text{지수, 민호}\}\)다. |
| 같은 시험 예, 교수 불참 | **A**에서는 서연만 반드시 간다. **B**에서는 네 명 전원이 최대 명단이고 빈 명단도 가능하다. `서연 → 교수 불참`만으로 서연의 참석이 강제되지는 않는다. |
| 전제 충돌 | 참석 인원 집계를 멈추고, 충돌하는 발언과 켜진 외부 전제를 함께 보여 준다. 어느 하나를 끄면 해당 충돌이 해소되는지 확인할 수 있게 한다. |

파트 B 문서가 지적한 **전원 참석 문제는 실제로 있습니다.** 결론 자리가 모두 양의 참석 원자인 `Cᵢ → xᵢ`만 최대화하면 전원 참석이 언제나 가능합니다. 다만 지수·민호의 두 발언은 어느 방향으로 일괄 번역해도 전제 집합이 `{j → m, m → j}`로 똑같습니다. 두 사람이 함께 갈 수 있다는 결과는 양쪽에서 다 나옵니다. 번역 방향을 구별하는 시험에는 **서연처럼 외부 조건이 거짓일 수 있는 한쪽짜리 약속**이 적합합니다.

**`↔`는 화자가 조건을 완결했을 때 쓰는 것이 좋습니다.** “수빈이 가면 나도 가. 안 가면 나도 안 가” 또는 “지금 적은 것들이 내가 가는 경우 전부야”가 그 근거입니다. 화면에서는 `조건을 충족하면 참석`, `이 조건일 때만 참석`, `두 방향 모두 확인`을 구별할 수 있습니다. 서로 기다리는 사람에게는 “지수·민호가 함께 수락하면 2명 가능”이라고 보여 주면, 모임을 성사시키는 데도 도움이 됩니다.

Farr와의 관계도 이 구분으로 정리됩니다. **모든 ‘-면’을 자동으로 `↔`로 바꾸는 정책은 Farr가 확인한 문맥 차이를 반영하지 못합니다.** 반면 사용자가 “다른 경우에는 안 간다”까지 확인한 뒤 완성하는 정책은 실험 결과와 양립합니다. PledgeBank식 기능도 마찬가지입니다. “다른 세 명이 신청하면 참여”라고 입력했다면 실제 동참 신청 세 건을 세면 됩니다. 단지 논리적으로 가능한 세 사람을 세어서 서약을 발동시킬 근거는 없습니다. [Farr 실험 1](https://ojs.ub.uni-konstanz.de/sub/index.php/sub/article/download/374/307/619#page=10) · [PledgeBank 결정 규칙](https://rbwm.moderngov.co.uk/Data/Big%20Society%20Panel/201305151900/Agenda/4.%20meetings%20130515%20bsp%20Pledgebank%20report.pdf#page=5)

## 4장. 넘기는 형식과 Lean 한글 이름

**파트 A가 넘기는 기준 형식은 JSON 논리식 나무로 정하는 것이 좋습니다.** LLM은 화자·조건·결론·방향을 채우고, A의 코드가 AST를 한 번 만듭니다. Python과 Lean 출력기가 같은 AST를 읽습니다. B는 질의 종류, 켜진 전제, 집계할 참석자만 지정합니다.

```json
{
  "event": "mt1",
  "source_id": "m2",
  "speaker": "jihyeon",
  "text": "수빈이 가면 나도 감",
  "formula": {
    "op": "imp",
    "left":  {"op": "atom", "id": "attend_subin_mt1"},
    "right": {"op": "atom", "id": "attend_jihyeon_mt1"}
  }
}
```

원자 목록에는 **고유 ID, 한글 표시명, 행사, 참석자·외부 사실 구분**을 둡니다. 동명이인은 ID로 구분합니다. 조교 전언에도 독립적인 `source_id`를 주어 `¬교수참석` 전제 하나를 켜고 끌 수 있게 합니다. 완성을 선택했다면 추가한 역방향에도 근거 ID를 줍니다. 그래야 충돌 화면에서 실제 발언과 추가 가정을 정확히 가리킬 수 있습니다.

**Lean 4.36.0에서는 `variable («지현» : Prop)`처럼 한글 이름을 쓸 수 있습니다. 일반 식별자 `지현`에는 `« »`가 필요합니다.** `isIdFirst`는 ASCII 알파벳, `_`, `isLetterLike`가 열거한 범위를 허용합니다. 한글 음절은 그 범위에 들지 않고 `isIdRest`에도 들어가지 않습니다. 반면 파서는 `«`로 시작하면 `»`까지를 이름 한 부분으로 읽습니다. 따라서 B 문서의 문구는 **“한글 이름은 `«지현»`처럼 이스케이프해서 쓴다”**로 고치면 정확합니다. 생성 코드에는 `attend_subin_mt1` 같은 ASCII ID를 권합니다. Leonardo de Moura·Sebastian Ullrich 등의 *Lean 4 v4.36.0* 공식 소스, 2026. [문자 판정](https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Init/Data/Char/Basic.lean) · [식별자 범위](https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Init/Meta/Defs.lean) · [파서의 이스케이프 분기](https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Parser/Basic.lean)

## 5장. 4단계 구현

**작은 입력은 진리표, 일반 입력은 Z3, 단조인 규칙만 모인 경우는 고정점 반복**이 가장 단순한 구성입니다. 전수 조사 기준은 사람 이름 수보다 **값이 아직 정해지지 않은 독립 불리언 원자 수**로 잡는 편이 정확합니다. 20개면 \(2^{20}=1{,}048{,}576\)개 배정입니다. `itertools.product`로 하나씩 평가하면서 각 원자에서 참과 거짓을 본 적이 있는지만 기록하면 모든 명단을 저장할 필요가 없습니다.

먼저 `SAT(Γ)`를 검사합니다. 모형이 하나라도 있을 때 아래 판정을 적용합니다.

| 질의 | Python에서 판정할 식 | Lean에 넘길 검증 자료 |
|---|---|---|
| 반드시 \(\varphi\) | `Γ ∧ ¬φ`가 UNSAT | 모든 배정에서 `Γ → φ`라는 정리 |
| \(\varphi\)가 가능 | `Γ ∧ φ`가 SAT | 조건을 만족하는 구체적인 배정 하나 |
| 사람 \(p\)의 상태 | `Γ ∧ ¬p`가 UNSAT이면 참석. `Γ ∧ p`가 UNSAT이면 불참. 둘 다 SAT이면 미정 | 미정은 `p=true`, `p=false`인 배정 하나씩으로 검증 |
| 전제 충돌 | `Γ`가 UNSAT | 충돌 전제들의 연언이 거짓이라는 정리. 최소성까지 주장하면 하나씩 뺀 경우의 만족 배정 |
| 최대 \(k\)명 | 지정한 참석자만 세어 최대화 | **\(k\)명인 만족 배정 하나**와 **`Γ ∧ (인원수 > k)`의 UNSAT 증명**. 동률을 조사할 때는 `인원수 = k`를 고정 |
| 열쇠 원자 \(q\) | 다른 외부 전제를 고정하고 `Γ ∧ q`와 `Γ ∧ ¬q`에서 다른 사람의 참석·불참·미정이 달라지는지 비교 | 두 경우가 모두 가능하다는 배정과 달라진 판정의 근거. 한쪽이 모순이면 `q`의 해당 값이 불가능하다고 표시 |

열쇠 원자는 위처럼 **조건을 바꿨을 때 결론이 달라지는 원자**로 정의하는 안입니다. 나머지 사람의 *결론*은 다시 계산해야 합니다. 이 판정이 보여 주는 것은 현재 전제 안에서의 의존 관계입니다.

**SAT 구현.** Z3는 JSON AST의 `not/and/or/imp/iff`를 그대로 옮길 수 있어 첫 구현에 적합합니다. 인원수는 선택한 참석자에 대해서만 `Sum([If(x, 1, 0) for x in counted])`로 만듭니다. PySAT을 쓰면 AST를 Tseitin CNF로 바꾸고, 참석자마다 가중치 1인 소프트 절 `[xᵢ]`를 주어 RC2로 최대화할 수 있습니다. 외부 사실·전제 선택 변수·CNF 보조 변수는 집계에서 제외합니다. 시간 초과나 `unknown`은 ‘미정’과 구별해 ‘계산 미완료’로 표시합니다. [Nikolaj Bjørner 외, *Programming Z3*, Engineering Trustworthy Software Systems, 2019](https://theory.stanford.edu/~nikolaj/programmingz3.html) · [Alexey Ignatiev·Antonio Morgado·Joao Marques-Silva, *PySAT: A Python Toolkit for Prototyping with SAT Oracles*, SAT 2018](https://alexeyignatiev.github.io/assets/pdf/imms-sat18-preprint.pdf) · [PySAT 공식 RC2 문서](https://pysathq.github.io/docs/html/api/examples/rc2.html)

**최소 모순 집합(MUS).** 발언 \(k\)마다 선택 변수 \(a_k\)를 만들고 `aₖ → 발언식ₖ`를 등록합니다. 켜진 전언·외부 전제에도 ID를 줍니다. 선택 변수들을 가정하고 UNSAT이면 다음처럼 처리합니다.

1. 솔버의 불만족 코어를 받습니다. 코어를 제공하지 않으면 켜진 전제 전체로 시작해도 됩니다.
2. 전제 하나를 빼고 다시 풉니다. 여전히 UNSAT이면 그 전제를 버립니다. 남은 각 전제에 대해 반복합니다.
3. 마지막에 남은 것은 **하나라도 빼면 만족 가능해지는** 충돌 집합입니다. 예컨대 `{수빈 참석, 수빈 → 지현, 지현 불참}`입니다. MUS는 여러 개일 수 있고, 이 절차가 가장 적은 개수의 전제를 보장하지는 않습니다.

화면에서는 CNF 절 번호를 발언 ID로 되돌려 보여 줍니다. 완성을 켠 경우에는 “이 사유들이 전부”라는 가정도 충돌 원인으로 표시합니다. MUS를 줄이는 동안에는 판정 대상인 식들을 고정해야 합니다. [Bjørner 외, *Programming Z3*, §4.4](https://theory.stanford.edu/~nikolaj/programmingz3.html) · [PySAT 공식 *A Deletion-Based MUS Extractor*](https://pysathq.github.io/docs/html/api/examples/musx.html)

**lfp·gfp.** 외부 값을 대입하고 참석자에 대한 단조성을 확인한 뒤, lfp는 공집합에서, gfp는 전원 집합에서 시작합니다. 매 단계에 **이전 단계의 같은 배정**으로 모든 \(C_i\)를 평가해 새 집합을 만듭니다. 집합이 같아지면 끝입니다. \(n\)명이라면 각 방향에서 집합이 엄격히 바뀌는 단계는 최대 \(n\)번입니다. Lean에서도 시작점부터 반복 과정을 확인하면 됩니다. `F(S)=S` 하나만 확인하면 그 집합이 고정점이라는 사실까지만 증명됩니다. [Tarski 원문](https://msp.org/pjm/1955/5-2/pjm-v5-n2-p11-s.pdf)

**`bv_decide`는 “Python이 계산하고 Lean이 검증”하는 분업에 맞습니다.** Lean 4.36.0의 SAT 경로는 `Bool`·고정 폭 `BitVec` 목표를 CNF로 바꾸고, 기본 솔버 CaDiCaL에서 얻은 **UNSAT용 LRAT 증명서**를 건전성이 Lean으로 증명된 검사기로 검사합니다. Python이 찾은 SAT 배정은 Lean에서 AST를 직접 평가하고, 함의·모순·최대 인원 상한은 같은 AST에서 만든 Lean 목표로 증명하면 됩니다. 인원수를 `BitVec`로 더할 때는 \(0\)부터 \(n\)까지 표현할 폭을 잡아야 합니다. [Henrik Böving, *Lean.Elab.Tactic.BVDecide*, Lean 4.36.0 공식 소스, 2026](https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Elab/Tactic/BVDecide.lean)

보고서에는 신뢰 범위도 정확히 적을 만합니다. `bv_decide`는 컴파일된 검사 결과를 사용하므로 Lean 컴파일러도 신뢰 기반에 포함됩니다. `bv_check`로 저장된 LRAT를 재검사하려면 그 증명서가 **Lean이 만든 같은 CNF**에 대응해야 합니다. 그래서 첫 구현은 Python 솔버의 인증서를 옮기기보다 **공통 AST와 답을 넘겨 Lean이 해당 주장을 검증**하는 편이 단순합니다. 이 검증의 출발점은 채팅에서 추출한 AST입니다. [Lean 개발팀, *The Lean Language Reference*, SAT Solver Integration](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/Tactic-Reference/#sat-solver-integration)

## 6장. 확인 못 한 것

- **한국어 단톡방에서의 완성 비율**은 확인하지 못했습니다. Farr에서 확인한 것은 독일어 실험 과제의 응답 비율입니다. ‘-면’의 기본 번역, 미응답자의 처리, 두 종류의 화면은 이 프로젝트를 위한 설계 제안입니다.
- van der Auwera의 1997년 책 장과 Simon 등의 ICLP 2006 논문 본문은 **못 엶**입니다. 각각 같은 저자의 학술지 원문과 2007년 후속 논문의 저자 공개본에서 관련 논의를 확인했습니다.
- **PledgeBank 당시 서비스 화면은 못 엶**입니다. 마감과 인원 규칙은 mySociety 자료를 수록한 2013년 보고서에서 확인했습니다. 조건부 회의 수락은 공개특허 명세서에서 확인했고, 그 설계의 상용 배포 여부는 확인하지 못했습니다.
- 두 프로젝트 예시와 부정 반례는 불리언 배정을 전수 계산했습니다. **12월 2일 Lean 웹 편집기의 정확한 빌드와 `expected token` 문구는 독립 재현하지 못했습니다.** 한글 이름과 LRAT에 대한 판정은 지정된 v4.36.0 소스에 근거합니다. 20개 원자라는 전환점도 이 프로젝트의 실행 시간을 실측한 값은 아닙니다.