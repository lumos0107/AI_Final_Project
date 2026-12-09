import Std.Tactic.BVDecide

namespace ModeA

-- p1=m2; p2=m3; p3=m4; p4=m5
def rule (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) : Bool :=
  (!attend_subin_mt1 || attend_jihyun_mt1) && (!(!attend_prof_mt1) || attend_subin_mt1) && (!(attend_jihyun_mt1 && attend_subin_mt1) || attend_junho_mt1) && (!attend_prof_mt1)

theorem goes_attend_jihyun_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (!attend_subin_mt1 || attend_jihyun_mt1) = true) (h_p2 : (!(!attend_prof_mt1) || attend_subin_mt1) = true) (h_p3 : (!(attend_jihyun_mt1 && attend_subin_mt1) || attend_junho_mt1) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_jihyun_mt1 = true := by bv_decide
theorem goes_attend_junho_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (!attend_subin_mt1 || attend_jihyun_mt1) = true) (h_p2 : (!(!attend_prof_mt1) || attend_subin_mt1) = true) (h_p3 : (!(attend_jihyun_mt1 && attend_subin_mt1) || attend_junho_mt1) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_junho_mt1 = true := by bv_decide
example : rule true true true false true = true := by decide  -- 미정 attend_minsu_mt1: yes
example : rule true true false false true = true := by decide  -- 미정 attend_minsu_mt1: no
theorem not_attend_prof_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (!attend_subin_mt1 || attend_jihyun_mt1) = true) (h_p2 : (!(!attend_prof_mt1) || attend_subin_mt1) = true) (h_p3 : (!(attend_jihyun_mt1 && attend_subin_mt1) || attend_junho_mt1) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_prof_mt1 = false := by bv_decide
theorem goes_attend_subin_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (!attend_subin_mt1 || attend_jihyun_mt1) = true) (h_p2 : (!(!attend_prof_mt1) || attend_subin_mt1) = true) (h_p3 : (!(attend_jihyun_mt1 && attend_subin_mt1) || attend_junho_mt1) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_subin_mt1 = true := by bv_decide
end ModeA

namespace ModeC

-- p1=m2; p2=m3; p3=m4; p4=m5
def rule (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) : Bool :=
  (attend_jihyun_mt1 == attend_subin_mt1) && (attend_subin_mt1 == (!attend_prof_mt1)) && (attend_junho_mt1 == (attend_jihyun_mt1 && attend_subin_mt1)) && (!attend_prof_mt1)

theorem goes_attend_jihyun_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (attend_jihyun_mt1 == attend_subin_mt1) = true) (h_p2 : (attend_subin_mt1 == (!attend_prof_mt1)) = true) (h_p3 : (attend_junho_mt1 == (attend_jihyun_mt1 && attend_subin_mt1)) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_jihyun_mt1 = true := by bv_decide
theorem goes_attend_junho_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (attend_jihyun_mt1 == attend_subin_mt1) = true) (h_p2 : (attend_subin_mt1 == (!attend_prof_mt1)) = true) (h_p3 : (attend_junho_mt1 == (attend_jihyun_mt1 && attend_subin_mt1)) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_junho_mt1 = true := by bv_decide
example : rule true true true false true = true := by decide  -- 미정 attend_minsu_mt1: yes
example : rule true true false false true = true := by decide  -- 미정 attend_minsu_mt1: no
theorem not_attend_prof_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (attend_jihyun_mt1 == attend_subin_mt1) = true) (h_p2 : (attend_subin_mt1 == (!attend_prof_mt1)) = true) (h_p3 : (attend_junho_mt1 == (attend_jihyun_mt1 && attend_subin_mt1)) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_prof_mt1 = false := by bv_decide
theorem goes_attend_subin_mt1 (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h_p1 : (attend_jihyun_mt1 == attend_subin_mt1) = true) (h_p2 : (attend_subin_mt1 == (!attend_prof_mt1)) = true) (h_p3 : (attend_junho_mt1 == (attend_jihyun_mt1 && attend_subin_mt1)) = true) (h_p4 : (!attend_prof_mt1) = true) : attend_subin_mt1 = true := by bv_decide
end ModeC

-- 일부러 틀린 줄: A안 전제로 민수가 간다
theorem wrong_minsu (attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 : Bool) (h : ModeA.rule attend_jihyun_mt1 attend_junho_mt1 attend_minsu_mt1 attend_prof_mt1 attend_subin_mt1 = true) : attend_minsu_mt1 = true := by
  unfold ModeA.rule at h
  bv_decide
