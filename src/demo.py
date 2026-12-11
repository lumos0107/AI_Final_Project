"""손 칸이나 저장한 모델 출력에서 계산 입력을 만들고 전언 켬·끔 판정을 대조한다."""

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path

from src.extract.dialogue import read_dialogue
from src.extract.direct_case import display_labels
from src.extract.direct_retry import DirectRun
from src.extract.json_input import read_json
from src.extract.judgment_compare import (
    _answer_values,
    _diff,
    _field,
    _object,
    automatic_text,
    expected_modes,
    judgment_alignment,
    read_aliases,
    score_mode,
)
from src.extract.method_compare import formula_counts, method_alignment
from src.extract.retry import RunResult
from src.extract.slots import parse_slots
from src.extract.snapshot import check_snapshot_pair, replay_snapshot
from src.formula.build import build_case
from src.formula.case import Event, case_to_data
from src.formula.display import formula_text as _formula_text
from src.formula.tree import FormatError, english_id, require_fields
from src.reason.judge import Query, judge


def _read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise FormatError(str(path), f"파일을 읽을 수 없습니다 ({error})") from error


def read_analysis(path: Path, *, snapshot_path: Path | None = None) -> dict:
    data = _object(read_json(_read_text(path), str(path)), str(path))
    if snapshot_path is None:
        slots = _object(_field(data, "slots"), "slots")
        if _field(slots, "origin", "slots") != "manual":
            raise FormatError("slots.origin", "손 칸 파일에는 manual이 필요합니다")
    if "chat_text" in data or "people" in data:
        chat = _field(data, "chat_text")
        people = {"people": _field(data, "people")}
    else:
        chat = _read_text(path.with_name(f"{path.stem}_chat.txt"))
        people_path = path.with_name(f"{path.stem}_people.json")
        people = read_json(_read_text(people_path), str(people_path))
    run = None
    if snapshot_path is not None:
        pair = {
            "case_id": _field(data, "case_id"),
            "chat_text": chat,
            "people": _field(_object(people, "people"), "people"),
        }
        run = replay_snapshot(snapshot_path, expected_input=pair)
    return analyze(
        data,
        chat_text=chat,
        people_data=people,
        file_name=path.name,
        input_source="manual" if run is None else "saved",
        run=run,
    )


def _events(data):
    if "events" in data:
        source, rows = "events", data["events"]
    else:
        case = _object(data.get("case", {}), "case")
        source, rows = "case.events", _field(case, "events", "case")
    if not isinstance(rows, list):
        raise FormatError(source, "사건 배열이 필요합니다")
    events = []
    for i, row in enumerate(rows):
        path = f"{source}[{i}]"
        require_fields(row, ("id", "name"), path)
        events.append(Event(english_id(row["id"], f"{path}.id"), row["name"]))
    return source, events


def _comparison(data, modes, case_data, on, off, changed, alignment, direct_counts=None):
    if direct_counts is None and "case" not in data and not modes:
        return {"status": "absent", "differences": []}, {}
    differences = []
    scores = {}
    raw_differences = []
    if "case" in data:
        raw_differences = list(_diff("case", data["case"], case_data))
    if direct_counts is None:
        differences.extend(raw_differences)
    else:
        for name, count in zip(("불일치", "빠뜨림", "더함"), direct_counts[3:], strict=True):
            differences.extend(_diff(f"식.{name}", 0, count))
    for mode, actual in (("on", on), ("off", off)):
        if mode not in modes:
            continue
        expected = modes[mode]
        path = f"expected.{mode}"
        if alignment is not None:
            scores[mode], errors = score_mode(expected, actual, alignment, path)
            differences.extend(errors)
        else:
            for key, value in expected.items():
                if key in ("people", "external") and actual["status"] != "normal":
                    continue
                observed = actual[key]
                if key in ("people", "external"):
                    observed = _answer_values(observed, f"{path}.{key}")
                differences.extend(_diff(f"{path}.{key}", value, observed))
    expected = data.get("expected", {})
    if (
        direct_counts is None
        and changed is not None
        and all(m["status"] == "normal" for m in modes.values())
    ):
        if "changed_people" in expected:
            ids = expected["changed_people"]
            if set(ids) != set(changed):
                differences.append(
                    {"path": "expected.changed_people", "expected": ids, "actual": changed}
                )
    status = "mismatch" if differences else "match"
    comparison = {"status": status, "differences": differences}
    if direct_counts is not None:
        comparison["raw_case_differences"] = raw_differences
    return comparison, scores


def analyze(
    data: dict,
    *,
    chat_text: str,
    people_data: dict,
    file_name: str,
    input_source: str,
    run: RunResult | DirectRun | None = None,
    alignment: dict | None = None,
) -> dict:
    """칸과 대화에서 두 설정을 판정하고 화면에서 함께 쓸 JSON 자료를 돌려준다."""
    if not isinstance(chat_text, str):
        raise FormatError("chat_text", "대화 문자열이 필요합니다")
    if run is not None:
        pair = {
            "case_id": _field(data, "case_id"),
            "chat_text": chat_text,
            "people": _field(_object(people_data, "input"), "people"),
        }
        check_snapshot_pair(run.snapshot_input, pair)
    dialogue = read_dialogue(chat_text, people_data)
    event_source, events = _events(data)
    gold = parse_slots(_field(data, "slots"))
    if run is not None and gold.origin != "manual":
        raise FormatError("slots.origin", "정답 칸에는 manual이 필요합니다")
    gold_case = build_case(gold, dialogue.messages, dialogue.people, events)
    modes = expected_modes(data)
    slots, case = gold, gold_case
    result = {"file_name": file_name, "input_source": input_source, "event_source": event_source}
    if run is not None:
        aliases = read_aliases(data, gold)
        direct = isinstance(run, DirectRun)
        slots, case = run.output if direct else run.final_slots, run.case
        if direct:
            result["method"] = "direct"
        result.update(
            case_id=data["case_id"],
            snapshot_status=run.status,
            requested_model_id=run.requested_model_id,
            model_id=run.model_id,
            prompt_version=run.prompt_version,
            event_source="run.events",
            events=[asdict(e) for e in run.events] if run.events is not None else None,
            premise_count=len(case.premises) if case is not None else None,
            failure=asdict(run.failure) if run.failure else None,
            expected_people={mode: len(row.get("people", {})) for mode, row in modes.items()},
        )
        if slots is not None:
            if alignment is None:
                alignment = (
                    method_alignment(gold, gold_case, slots, case, aliases)
                    if direct
                    else judgment_alignment(gold, gold_case, run, aliases)
                )
            result["same_target"] = alignment["same_target"]
        result["automatic"] = alignment["automatic"] if alignment else None
        if run.status in ("processing_failed", "all_validation_held"):
            return {
                **result,
                "case": case_to_data(case) if case is not None else None,
                "on": None,
                "off": None,
                "changed_people": None,
                "scores": {},
                "comparison": {"status": "skipped", "differences": []},
            }
    on = judge(case, Query("on")).to_data()
    off = judge(case, Query("off")).to_data()
    # Todo 2-6의 켬·끔 차이 함수가 생기면 이 계산을 교체한다.
    changed = None
    if on["status"] == off["status"] == "normal":
        changed = [
            p.id
            for p in case.people
            if p.target and on["people"][p.id]["value"] != off["people"][p.id]["value"]
        ]
    case_data = case_to_data(case)
    direct_counts = None
    if isinstance(run, DirectRun):
        direct_counts = formula_counts(gold_case, case, alignment)
        result["formula_labels"] = display_labels(run.output)
        result["formula_counts"] = direct_counts
    comparison, scores = _comparison(
        data, modes, case_data, on, off, changed, alignment, direct_counts
    )
    if run is not None:
        result["scores"] = scores
    return {
        **result,
        "attendance": alignment["attendance"] if alignment else slots.target.predicate == "attend",
        "target_predicate": slots.target.predicate,
        "target_event": slots.target.event,
        "case": case_data,
        "empty_by_message": {
            row.message: {"reason": row.empty.reason, "merged_into": row.empty.merged_into}
            for row in slots.messages
            if row.empty
        },
        "on": on,
        "off": off,
        "changed_people": changed,
        "comparison": comparison,
    }


def _message_lines(result, names, labels):
    case = result["case"]
    details = defaultdict(list)
    for msg_id, empty in result["empty_by_message"].items():
        if empty["reason"] == "question":
            details[msg_id].append("질문")
        elif empty["reason"] == "merged":
            details[msg_id].append(f"합친 곳: {empty['merged_into']}")
    for p in case["premises"]:
        evidence = p["evidence"]
        fields = [
            p["id"],
            f"근거 {', '.join(evidence)}",
            *([] if result.get("method") == "direct" else [p["sentence"]]),
            _formula_text(p["formula"], labels),
            "전언" if p["hearsay"] else "전언 아님",
        ]
        if p["replaces"] is not None:
            fields.append(f"replaces={p['replaces']}")
        details[evidence[-1]].append(" | ".join(fields))
    for held in case["held"]:
        details[held["message"]].append(f"보류: {held['reason']}")
    for message in case["messages"]:
        yield f"{message['id']} {names[message['said_by']]}: {message['text']}"
        for line in details[message["id"]]:
            yield f"  {line}"


def _value_text(value, attendance):
    if value is None:
        return "미정"
    if attendance:
        return "확정 참석" if value else "확정 불참"
    return "확정 참" if value else "확정 거짓"


def _judgment_lines(result, mode, title, names, labels):
    answer = result[mode]
    normal = answer["status"] == "normal"
    ids = ", ".join(answer["active_premise_ids"]) or "없음"
    yield f"전언 {title} · {'정상' if normal else '전제 충돌'} | 활성 전제 {ids}"
    if not normal:
        return
    attendance = result["attendance"]
    for p in result["case"]["people"]:
        if p["target"]:
            name = p["name"] if attendance else labels[p["target_atom_id"]]
            yield f"  {name} {_value_text(answer['people'][p['id']]['value'], attendance)}"
    for atom in result["case"]["atoms"]:
        key = atom["id"]
        if key in answer["external"]:
            who = atom["person"]
            target_attendance = (
                attendance and key == f"{result['target_predicate']}_{who}_{result['target_event']}"
            )
            name = names[who] if target_attendance else atom["label"]
            value = _value_text(answer["external"][key]["value"], target_attendance)
            yield f"  외부 사실: {name} {value}"


def _difference_text(difference):
    if "unmapped_atom" in difference:
        reason = (
            f"정답 원자 {difference['target']}에 중복" if difference["target"] else "정답 원자 없음"
        )
        return f"  {difference['path']} | 대응 불가({difference['unmapped_atom']}) | {reason}"

    def show(key):
        return json.dumps(difference[key], ensure_ascii=False) if key in difference else "누락"

    return f"  {difference['path']} | 기대 {show('expected')} | 계산 {show('actual')}"


def render(result: dict) -> str:
    if "snapshot_status" in result:
        lines = [
            "입력: 저장한 모델 출력",
            f"파일: {result['file_name']}",
            f"요청 모델 ID: {result['requested_model_id'] or '기록 없음'}",
            f"응답 모델 ID: {result['model_id'] or '응답 전 실패'}",
            f"지시문 판: {result['prompt_version']}",
            f"저장본 상태: {result['snapshot_status']}",
        ]
        if result.get("method") == "direct":
            lines.extend(("방식: 직접 방식", "직접 방식: 단순 문장 없음"))
        count = result["premise_count"]
        lines.append(f"전제 수: {count if count is not None else '산출 불가'}")
        lines.append(f"자동 대응: {automatic_text(result['automatic'])}")
        if result["failure"]:
            issue = result["failure"]
            lines.append(f"처리 실패: {issue['path']} | {issue['reason']}")
            return "\n".join(lines)
        lines.append("사건 표: 저장본 run.events")
        if result["snapshot_status"] == "all_validation_held":
            lines.append("모든 항목이 검사에서 보류됨")
            return "\n".join(lines)
    else:
        source = result["input_source"]
        lines = [
            f"입력: {'손으로 쓴 칸' if source == 'manual' else source}",
            f"파일: {result['file_name']}",
            f"사건 표: 사례 파일 {result['event_source']}",
        ]
    case = result["case"]
    names = {p["id"]: p["name"] for p in case["people"]}
    labels = result.get("formula_labels") or {a["id"]: a["label"] for a in case["atoms"]}
    lines.extend(_message_lines(result, names, labels))
    lines.extend(_judgment_lines(result, "on", "켬", names, labels))
    lines.extend(_judgment_lines(result, "off", "끔", names, labels))
    changed = result["changed_people"]
    if changed is None:
        states = {"conflict": "충돌", "normal": "정상"}
        lines.append(f"켬 {states[result['on']['status']]}·끔 {states[result['off']['status']]}")
    else:
        lines.append("바뀐 사람: " + (", ".join(names[i] for i in changed) or "없음"))
    comparison = result["comparison"]
    status = {"match": "일치", "mismatch": "불일치", "absent": "기대값 없음"}
    lines.append(f"대조: {status[comparison['status']]}")
    lines.extend(_difference_text(diff) for diff in comparison["differences"])
    if comparison.get("raw_case_differences"):
        lines.append("참고: 원시 Case 차이")
        lines.extend(_difference_text(diff) for diff in comparison["raw_case_differences"])
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("case_file", type=Path, metavar="사례파일")
    parser.add_argument("--offline", action="store_true", help="파일에 든 손 칸을 사용합니다")
    parser.add_argument(
        "--snapshot", type=Path, metavar="저장본", help="저장한 모델 출력을 재생합니다"
    )
    args = parser.parse_args(argv)
    if not args.offline:
        print("지금은 --offline만 됩니다", file=sys.stderr)
        return 2
    try:
        result = read_analysis(args.case_file, snapshot_path=args.snapshot)
    except FormatError as error:
        print(f"입력 오류: {error}", file=sys.stderr)
        return 2
    print(render(result))
    if result["comparison"]["status"] == "skipped":
        return 3
    return int(result["comparison"]["status"] == "mismatch")


if __name__ == "__main__":
    raise SystemExit(main())
