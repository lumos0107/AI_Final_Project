# 3·4단계 시험 (12/4)

[07 3·4단계 해 보기](../../docs/research/part_a/07_try_steps_3_4.md)의 시험 코드와 출력입니다.

## 1. 파일

| 파일 | 내용 |
|---|---|
| `logic34.py` | 발화 JSON을 세 가지(A안 `X → 나`, B안 `나 → X`, 완성안 `↔`)로 옮기고 확실한 것, 최대, 고친 최대, 고정점, 최소 모순 집합을 계산. Lean 파일과 전제 JSON도 찍음 |
| `results.md` | `logic34.py` 출력 |
| `split_check.py` | 완성안 결론이 A안 "감"과 B안 "안 감"으로 나뉘는지 |
| `fixpoint_216.py` | 세 사람 단조 조건 216개 조합 검산 |
| `mt_A.lean`, `mt_C.lean` | MT 예의 A안, 완성안 Lean 파일 |
| `mt_A_with_wrong.lean`, `mt_C_with_wrong.lean` | 위 파일에 일부러 틀린 정리를 하나 넣은 판 |
| `mt_lean_test.lean` | 두 판을 한 파일로 묶어 Lean 웹(live.lean-lang.org, v4.37.0-rc2)에서 돌린 파일 |
| `mt_A_premises.json` | A안 전제 JSON(07 4장 넘기는 형식의 예) |
| `kiwi_hearsay.py`, `kiwi_results.txt` | Kiwi 전언 표지 규칙과 직접 만든 25문장 결과 |
| `kiwi_tides.py`, `kiwi_tides_judgments.md` | TIDES 채팅 전체에 전언 표지 규칙을 돌린 결과와 표본 판정(번호와 판정만) |
| `gap_check.py` | 같은 사람이 이어 보낸 메시지 사이 간격 |

## 2. 실행

```bash
cd experiments/step34-check
python -I -X utf8 logic34.py results.md        # 3·4단계 시험
python -I -X utf8 logic34.py lean mt_A.lean A   # Lean 파일 찍기
python -I -X utf8 split_check.py
python -I -X utf8 fixpoint_216.py
python -I -X utf8 kiwi_hearsay.py               # kiwipiepy 0.25.1 필요
python -I -X utf8 gap_check.py <TIDES_dataset>
python -I -X utf8 kiwi_tides.py <TIDES_dataset> <표본 출력 파일>
```

1) `gap_check.py`와 `kiwi_tides.py`는 `../part-a-checks/tides/parse_chat.py`를 불러 씁니다. TIDES 받는 법은 [part-a-checks](../part-a-checks/README.md) 2장에 있습니다.
2) Lean 파일은 Lean 웹에서 돌렸고, 로컬 Lean에서는 돌려 보지 않았습니다.

## 3. 올리지 않은 것

1) `kiwi_tides.py`가 쓰는 표본 파일: TIDES 채팅 원문이 들어 있습니다.
2) Lean 웹 주소 파일 4개: `.lean` 파일과 같은 코드를 웹 주소로 담은 것이라 뺐습니다.
