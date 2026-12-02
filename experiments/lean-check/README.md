# 린 검증 시험

조건부 참석 대화의 조건(전제)으로 목표 명제를 린에서 증명해 보는 시험입니다. 결과는 [사전 시험](../../docs/ideation/04_pretest.md) 1장에 있습니다.

## 1. 파일

| 파일 | 내용 |
|---|---|
| `Test1.lean` | 기본 예: 확실히 가는 사람, 서로 조건, 모순 확인 |
| `Test2_false.lean` | 틀린 목표를 주었을 때 `decide`와 `bv_decide`가 보여 주는 것 (일부러 오류가 남) |
| `Test3_example.lean` | 4명 + 교수님 대화: 최대 인원과 열쇠인 사람 |
| `scale.py` | 사람 수를 늘려 `decide`, `simp_all`, `bv_decide`의 증명 시간을 잼 |

## 2. 설치

1) [린 설치 안내](https://lean-lang.org/install/manual)대로 elan을 설치합니다. Windows는 [elan 릴리스](https://github.com/leanprover/elan/releases)의 `elan-x86_64-pc-windows-msvc.zip`을 받아 `elan-init.exe -y --default-toolchain stable`로 설치할 수 있습니다.
2) 새 터미널에서 `lean --version`으로 확인합니다. 시험은 린 4.36.0에서 했습니다.

## 3. 실행

```bash
cd experiments/lean-check
lean Test1.lean          # 아무것도 안 나오면 모두 증명된 것
lean Test2_false.lean    # 거짓 판정과 반례가 오류로 나옴
lean Test3_example.lean
python scale.py
```
