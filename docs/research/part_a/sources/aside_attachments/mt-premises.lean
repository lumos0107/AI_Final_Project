/- 3단계 출력 예시: MT1 참석 계획의 지역 가설. 증명·사실 단정이 아니다.
   알파벳 기호는 mt-example.json의 symbols와 같다. -/
section MT1
variable (subin jihyeon junho prof : Prop)
variable (h2 : (subin → jihyeon))  -- u2
variable (h3 : ((¬ prof) → subin))  -- u3
variable (h4 : ((jihyeon ∧ subin) → junho))  -- u4
#check h2
#check h3
#check h4

section AssumeReport
variable (h5_report : (¬ prof))  -- u5: 전언을 채택할 때만
#check h5_report
end AssumeReport
end MT1

/- 별도 예시. 기준 인원/가격이 무엇인지 정해진 경우만. -/
section ThresholdExamples
variable (otherConfirmed feeKRW : Nat) (willAttend canAttend : Prop)
#check (3 ≤ otherConfirmed → willAttend)
#check (feeKRW ≤ 20000 → canAttend)
end ThresholdExamples
