import Std.Tactic.BVDecide

-- 틀린 목표를 주면 무엇을 보여 주는지
-- "A 가면 나도 갈게"만 있을 때 "나는 간다"는 증명되지 않아야 함 (아무도 안 가도 조건을 지킴)

example : ∀ a m : Bool, (!a || m) = true → m = true := by decide

example (a m : Bool) (h : (!a || m) = true) : m = true := by bv_decide
