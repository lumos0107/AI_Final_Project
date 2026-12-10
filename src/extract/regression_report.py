"""저장한 회귀 대화에서 칸 비교표와 꼴 출현 표를 출력한다."""

import json
import re
from collections import defaultdict
from pathlib import Path

from src.extract.compare import _pairs, _units, compare_slots
from src.extract.dialogue import read_dialogue
from src.extract.regression_forms import observed_forms
from src.extract.slots import parse_slots, validate_slot_links
from src.extract.snapshot import replay_snapshot
from src.formula.case import Event

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
MODEL = "qwen2.5:7b"
COUNTERS = ("first_validation_failed", "retry_count", "validation_held_count", "processing_failed")


def coverage_sites(path):
    sites = defaultdict(list)
    known = {case.stem for case in path.parent.glob("*.json")}
    seen = set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = tuple(value.strip() for value in line.strip("|").split("|"))
        if cells == ("꼴", "사례", "메시지 또는 항목") or all(
            re.fullmatch(r":?-{3,}:?", c) for c in cells
        ):
            continue
        if len(cells) != 3:
            raise ValueError(f"{path.name}:{number} 꼴·사례·위치 세 칸이 필요합니다")
        label, case_id, ref = cells
        if label == "전언 켬에서만 충돌":
            label = "전언 포함 반대 단정 쌍"
        if case_id not in known:
            raise ValueError(f"{path.name}:{number} 미등록 사례 {case_id}")
        site = (label, case_id, ref)
        if site in seen:
            raise ValueError(f"{path.name}:{number} 중복 자리 {cells}")
        seen.add(site)
        sites[label].append((case_id, ref))
    return sites


def paired_forms(gold, run, messages, aliases):
    if run.final_slots is None:
        return {}, {}
    found = observed_forms(run.final_slots, aliases, run.validation_held_ids)
    gold_empty, gold_items = _units(gold)
    empty, items = _units(run.final_slots)
    # 칸 비교기가 쓰는 짝짓기를 그대로 사용한다. 빈 행은 메시지 ID로 대응한다.
    pairs = _pairs(gold_items, items, messages)
    pairs.update((ref, ref) for ref in gold_empty.keys() & empty.keys())
    return found, pairs


def _table(heading, columns, rows):
    def line(values):
        return "| " + " | ".join(map(str, values)) + " |"

    return "\n".join(
        [
            f"### {heading}",
            "",
            line(columns),
            line(["---"] * len(columns)),
            *(line(row) for row in rows),
        ]
    )


def _ids(refs):
    if refs is None:
        return "비교 불가", "비교 불가"
    return len(refs), ", ".join(refs) or "없음"


def _ref_order(ref):
    message, _, number = ref[1:].partition(".s")
    return int(message), int(number or 0)


def form_rows(sites, observed, paired):
    for label, references in sites.items():
        locations = [
            (key, ref)
            for key, forms in observed.items()
            for ref in sorted(forms.get(label, ()), key=_ref_order)
        ]
        present = set(locations)
        hits = sum((key, paired[key].get(ref)) in present for key, ref in references)
        yield (
            label,
            len(locations),
            hits,
            len(references),
            ", ".join(f"{key}/{ref}" for key, ref in locations) or "없음",
            "관측" if locations else "어디서도 안 나옴",
            "관측" if hits else "정답 자리에서는 안 나옴",
        )


def render_report(examples: Path = EXAMPLES) -> str:
    cases = examples / "regression"
    runs = examples / "regression_runs" / "qwen2_5_7b"
    paths = sorted(cases.glob("*.json"))
    if not paths or {p.name for p in paths} != {p.name for p in runs.glob("*.json")}:
        raise ValueError("사례와 저장본의 파일 목록이 다릅니다")
    sites = coverage_sites(cases / "coverage.md")
    statuses, fields, unmatched = [], [], []
    totals = defaultdict(lambda: [0, 0])
    observed, paired = {}, {}
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        saved = runs / path.name
        snapshot = json.loads(saved.read_text(encoding="utf-8"))
        key = path.stem
        if (
            key != data["case_id"]
            or snapshot["requested_model_id"] != MODEL
            or any(snapshot[k] != data[k] for k in ("case_id", "chat_text", "people"))
        ):
            raise ValueError(f"{key} 저장본의 사례·모델·입력이 일치하지 않습니다")
        dialogue = read_dialogue(data["chat_text"], {"people": data["people"]})
        messages = dialogue.messages
        aliases = data["id_aliases"]
        gold = parse_slots(data["slots"])
        events = tuple(Event(**event) for event in data["events"])
        validate_slot_links(gold, messages, dialogue.people, events)
        run = replay_snapshot(saved)
        comparison = compare_slots(
            gold,
            run.final_slots,
            messages=messages,
            id_aliases=aliases,
            failure=run.failure,
            gold_events=events,
            final_events=run.events,
        )
        statuses.append(
            (
                key,
                run.status,
                *(run.counts[c] for c in COUNTERS),
                run.failure.code if run.failure else "없음",
            )
        )
        unmatched.append(
            (key, *_ids(comparison.missing), *_ids(comparison.extra), comparison.processing_failed)
        )
        for name, score in sorted(comparison.fields.items()):
            fields.append((key, name, score.matched, score.denominator))
            totals[name][0] += score.matched
            totals[name][1] += score.denominator
        observed[key], paired[key] = paired_forms(gold, run, messages, aliases)
    fields.extend(("합계", name, *scores) for name, scores in sorted(totals.items()))
    return "\n\n".join(
        (
            _table(
                "사례별 실행",
                (
                    "사례",
                    "상태",
                    "첫 검사 실패",
                    "다시 부름",
                    "검사로 보류",
                    "처리 실패",
                    "실패 사유",
                ),
                statuses,
            ),
            _table(
                "빠짐과 더함",
                ("사례", "빠진 수", "빠진 ID", "더한 수", "더한 ID", "처리 실패"),
                unmatched,
            ),
            _table(
                "꼴 출현",
                (
                    "꼴 (금액 기준 불명 보류는 어휘 추정)",
                    "전체 출현",
                    "정답 자리 출현",
                    "정답 자리 수",
                    "관측 사례/행·항목",
                    "전체 표시",
                    "정답 자리 표시",
                ),
                form_rows(sites, observed, paired),
            ),
            _table("칸별 비교", ("사례", "칸", "일치", "분모"), fields),
        )
    )


if __name__ == "__main__":
    print(render_report())
