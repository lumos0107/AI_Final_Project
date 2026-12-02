import Std.Tactic.BVDecide

-- 1) 기본: A는 간다, "A 가면 나도 갈게"(A → 나)  ⇒  나는 간다
example : ∀ a m : Bool, a = true → (!a || m) = true → m = true := by decide

example (a m : Bool) (h1 : a = true) (h2 : (!a || m) = true) : m = true := by bv_decide

-- 2) 서로 조건: A → B, B → A 이면 "둘 다 감"과 "둘 다 안 감"이 모두 조건을 지킨다
def mutual2 (a b : Bool) : Bool := (!a || b) && (!b || a)

example : mutual2 true true = true := by decide
example : mutual2 false false = true := by decide

-- 3) 모순 확인: 조건을 지키는 경우가 하나라도 있나
--    A: "B 안 가면 갈게"(¬B → A),  B: "A 가면 안 갈게"(A → ¬B),  "A는 꼭 안 감"(¬A)
def cond3 (a b : Bool) : Bool := (b || a) && (!a || !b) && !a

example : ∃ a b : Bool, cond3 a b = true := by decide       -- 맞는 경우가 있음 (a=false, b=true)

-- 4) 모순 예: A ↔ ¬A 꼴
def contra (a : Bool) : Bool := (!a || !a) && (a || a)
example : ¬ ∃ a : Bool, contra a = true := by decide

-- 5) 확실히 가는 사람: cond3을 지키는 모든 경우에 B는 간다
example : ∀ a b : Bool, cond3 a b = true → b = true := by decide
