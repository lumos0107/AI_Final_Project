import Std.Tactic.BVDecide

/-
대화 예
  지수: "민호 가면 갈게"            j → m   (지수가 가려면 민호가 가야 함)
  민호: "지수 가면 갈게"            m → j
  서연: "교수님 안 오시면 갈게"     s → ¬p
  하은: "서연이랑 민호 둘 다 가면 갈게"  h → (s ∧ m)
  p: 교수님이 오시는지
요청: "누가 가?" = 조건을 지키면서 가장 많이 가는 경우
-/
def rule (j m s h p : Bool) : Bool :=
  (!j || m) && (!m || j) && (!s || !p) && (!h || (s && m))

def cnt (j m s h : Bool) : Nat := j.toNat + m.toNat + s.toNat + h.toNat

-- 교수님이 안 오시면: 넷 다 가는 경우가 조건을 지킴 (4명이 최대)
example : rule true true true true false = true := by decide

-- 교수님이 오시면: 지수·민호만 가는 경우가 조건을 지키고,
example : rule true true false false true = true := by decide
-- 조건을 지키는 어떤 경우도 2명을 넘지 못함 (최대 2명)
example : ∀ j m s h : Bool, rule j m s h true = true → cnt j m s h ≤ 2 := by decide

-- 열쇠: 교수님이 오시면 서연과 하은은 어떤 경우에도 못 감
example : ∀ j m s h : Bool, rule j m s h true = true → s = false ∧ h = false := by decide

-- 같은 것을 SAT 풀이기로
example (j m s h : Bool) (hc : rule j m s h true = true) : s = false ∧ h = false := by
  unfold rule at hc
  bv_decide
