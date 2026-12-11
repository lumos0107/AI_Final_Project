"""공개 사례의 손 전제와 두 방식의 저장본을 오프라인에서 대조한다."""

import argparse
import json
import sys
from collections import Counter

from src.demo import _events, analyze
from src.extract.dialogue import read_dialogue
from src.extract.direct_runs import EXAMPLES, MODEL, case_paths, read_pair, replay_direct
from src.extract.judgment_compare import automatic_text, expected_modes, read_aliases
from src.extract.judgment_report import case_paths as slot_paths
from src.extract.judgment_report import summarize
from src.extract.method_compare import formula_counts, method_alignment, on_hit
from src.extract.regression_report import _table
from src.extract.retry import RunResult
from src.extract.slots import parse_slots
from src.extract.snapshot import replay_snapshot
from src.formula.build import build_case
from src.formula.tree import FormatError


def _execution(run):
    counts = run.counts
    tokens = []
    for attempt in run.attempts:
        usage = attempt.usage or {}
        tokens.append(f"{usage.get('prompt_eval_count', '없음')}/{usage.get('eval_count', '없음')}")
    return (
        f"{run.requested_model_id} / " + ", ".join(a.model_id or "응답 없음" for a in run.attempts),
        len(run.attempts),
        counts["first_validation_failed"],
        counts["retry_count"],
        counts.get("temporary_held_count", "미기록"),
        counts["validation_held_count"],
        counts["meaning_held_count"],
        counts["count_rule_held_count"],
        counts["processing_failed"],
        f"{sum(a.elapsed_seconds for a in run.attempts):.3f}",
        ", ".join(tokens),
    )


def _win_row(case_id, slot_hit, direct_hit):
    label = {
        (True, True): "둘 다",
        (True, False): "칸만",
        (False, True): "직접만",
        (False, False): "둘 다 아님",
    }[slot_hit, direct_hit]
    return case_id, "적중" if slot_hit else "미적중", "적중" if direct_hit else "미적중", label


def render_report(examples=EXAMPLES):
    formulas = {"칸": [], "직접": []}
    judgments, wins, performance, mappings = [], [], [], []
    execution = None
    first_case = None
    saved_slots = dict(slot_paths(examples))
    for path, direct_path in case_paths(examples):
        pair = read_pair(path)
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        people = {"people": pair["people"]}
        dialogue = read_dialogue(pair["chat_text"], people)
        gold = parse_slots(data["slots"])
        gold_case = build_case(gold, dialogue.messages, dialogue.people, _events(data)[1])
        aliases = read_aliases(data, gold)
        expected = expected_modes(data)
        if not {"on", "off"} <= expected.keys():
            raise FormatError(str(path), "판정표에는 켬·끔 정답이 필요합니다")
        slot = replay_snapshot(saved_slots[path], expected_input=pair)
        direct = replay_direct(direct_path, pair)
        if not isinstance(slot, RunResult) or slot.requested_model_id != MODEL:
            raise FormatError(str(saved_slots[path]), "칸 저장본의 방식 또는 요청 모델이 다릅니다")
        if execution is None:
            execution, first_case = direct.execution, path.stem
        for key in ("digest", "options"):
            if direct.execution[key] != execution[key]:
                raise FormatError(
                    f"{path.stem}.{key}", f"직접 실행 조건이 기준 사례 {first_case}와 다릅니다"
                )
        hits = []
        for name, run, model in (("칸", slot, slot.final_slots), ("직접", direct, direct.output)):
            alignment = (
                method_alignment(gold, gold_case, model, run.case, aliases) if model else None
            )
            result = analyze(
                data,
                chat_text=pair["chat_text"],
                people_data=people,
                file_name=path.name,
                input_source="saved",
                run=run,
                alignment=alignment,
            )
            counts = result.get("formula_counts") or formula_counts(gold_case, run.case, alignment)
            formulas[name].append(
                (path.stem, run.status, *("산출 불가" if n is None else n for n in counts))
            )
            hits.append(on_hit(expected["on"], result))
            if name == "직접":
                judgments.append(result)
            else:
                mappings.append(f"{path.stem}: {automatic_text(result['automatic'])}")
        wins.append(_win_row(path.stem, *hits))
        performance.append(
            (
                path.stem,
                *(f"{a} · {b}" for a, b in zip(_execution(slot), _execution(direct), strict=True)),
            )
        )

    outcomes = Counter(row[-1] for row in wins)
    sections = [
        "개발 중 회귀 확인용, 4-5 채점 규칙 아님",
        "정답 식은 손 칸에서 build_case로 만든 것(시험용 대화의 정답 식은 4-7에서 사람이 따로 씀)",
        "직접 방식: 단순 문장 없음",
        _table(
            "실행 기록 (각 칸은 칸 방식 · 직접 방식)",
            (
                "사례",
                "요청 / 시도별 응답 모델",
                "호출",
                "첫 검사 실패",
                "재시도",
                "실패 전 임시 보류",
                "최종 검사 보류",
                "뜻 보류",
                "인원 규칙 보류(칸 계산 · 직접 모델 신고)",
                "처리 실패",
                "시도 초 합",
                "시도별 입력/출력 토큰",
            ),
            performance,
        ),
        "칸 방식 digest 미기록. 기존 호출 옵션: temperature=0, num_ctx=16384, num_predict=6144.",
        f"직접 방식 공통 실행 조건: {json.dumps(execution, ensure_ascii=False, sort_keys=True)}",
    ]
    for name, rows in formulas.items():
        sections.append(
            _table(
                f"손 칸에서 만든 식과의 회귀 일치 · {name} 방식",
                ("사례", "상태", "정답 수", "예측 수", "동치", "불일치", "빠뜨림", "더함"),
                rows,
            )
        )
    sections.extend(
        (
            "칸 방식 사례별 자동 대응\n" + "\n".join(mappings),
            "직접 방식 판정 진단\n\n" + summarize(judgments),
            _table("전언 켬 승패", ("사례", "칸 방식", "직접 방식", "결과"), wins),
            " · ".join(
                f"{key} {outcomes[key]}건" for key in ("둘 다", "칸만", "직접만", "둘 다 아님")
            )
            + f" · 전체 {len(wins)}건",
        )
    )
    return "\n\n".join(sections)


def main(argv=None):
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    try:
        print(render_report())
    except (OSError, ValueError) as error:
        print(f"입력 오류: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
