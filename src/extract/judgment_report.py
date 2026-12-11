"""공개 MT와 회귀 대화의 저장본 판정을 손 정답과 대조한다."""

import argparse
import sys
from collections import Counter
from pathlib import Path

from src.demo import read_analysis
from src.extract.judgment_compare import automatic_text
from src.extract.regression_report import EXAMPLES, MODEL, _table
from src.formula.tree import FormatError

MODES = {"on": "켬", "off": "끔"}
METRICS = {"status": "상태", "active": "활성 전제", "people": "사람", "external": "외부"}


def case_paths(examples):
    cases = sorted((examples / "regression").glob("*.json"))
    runs = examples / "regression_runs" / "qwen2_5_7b"
    if len(cases) != 14 or {p.name for p in cases} != {p.name for p in runs.glob("*.json")}:
        raise FormatError(str(runs), "회귀 대화와 저장본 14쌍이 필요합니다")
    return [
        (examples / "mt.json", examples / "mt_qwen2_5_7b.json"),
        *((p, runs / p.name) for p in cases),
    ]


def _fraction(score):
    return f"{score[0]}/{score[1]}"


def summarize(results):
    rows = []
    mappings = []
    totals = {(mode, metric): [0, 0] for mode in MODES for metric in METRICS}
    skipped = Counter()
    excluded = Counter()
    for res in results:
        status = res["snapshot_status"]
        count = res["premise_count"]
        row = [res["case_id"], status, count if count is not None else "산출 불가"]
        if res["comparison"]["status"] == "skipped":
            skipped[status] += 1
            for mode in MODES:
                excluded[mode] += res["expected_people"][mode]
            row.extend(["생략"] * len(totals))
        else:
            for (mode, metric), total in totals.items():
                score = res["scores"][mode][metric]
                if score is None:
                    row.append("해당 없음")
                    continue
                total[0] += score[0]
                total[1] += score[1]
                label = "판정 대상 다름 " if metric == "people" and not res["same_target"] else ""
                row.append(label + _fraction(score))
        note = " · 판정 생략" if res["comparison"]["status"] == "skipped" else ""
        mappings.append(f"{res['case_id']}: {automatic_text(res['automatic'])}{note}")
        rows.append(row)
    count = len(rows)
    omitted = skipped.total()
    rows.append(["합계", "", "", *(_fraction(s) for s in totals.values())])
    columns = [
        "사례",
        "저장본 상태",
        "전제 수",
        *(f"{m} {k}" for m in MODES.values() for k in METRICS.values()),
    ]
    return "\n".join(
        [
            _table(f"저장본 판정 대조 ({MODEL})", columns, rows),
            "",
            f"전체 {count}건, 판정 {count - omitted}건, "
            f"처리 실패로 생략 {skipped['processing_failed']}건, "
            f"모든 항목 검사 보류로 생략 {skipped['all_validation_held']}건.",
            *(
                f"전언 {name}에서 빠진 설정 {omitted}개, 빠진 기대 사람값 {excluded[mode]}개."
                for mode, name in MODES.items()
            ),
            "",
            "사례별 자동 대응",
            *mappings,
        ]
    )


def render_report(examples: Path = EXAMPLES) -> str:
    results = []
    for case, saved in case_paths(examples):
        result = read_analysis(case, snapshot_path=saved)
        if result["requested_model_id"] != MODEL:
            raise FormatError(
                f"{saved.name}.requested_model_id", f"판정표의 요청 모델은 {MODEL}입니다"
            )
        if result["case_id"] != case.stem:
            raise FormatError(str(case), "사례 ID가 파일 이름과 다릅니다")
        for mode in MODES:
            if mode not in result["expected_people"]:
                raise FormatError(
                    f"{case.name}.expected.{mode}", "판정표에 필요한 기대 설정이 없습니다"
                )
        results.append(result)
    return summarize(results)


def main(argv=None) -> int:
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    try:
        print(render_report())
    except FormatError as error:
        print(f"입력 오류: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
