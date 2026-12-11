"""손으로 쓴 칸에서 계산 입력을 만들고 전언 켬·끔 판정을 대조한다."""

import argparse
import json
import sys
from collections import defaultdict
from itertools import zip_longest
from pathlib import Path

from src.extract.dialogue import read_dialogue
from src.extract.json_input import read_json
from src.extract.slots import parse_slots
from src.formula.build import build_case
from src.formula.case import Event, case_to_data
from src.formula.tree import FormatError, english_id, require_fields
from src.reason.judge import Query, judge

_MISSING = object()


def _object(value, path):
    if not isinstance(value, dict):
        raise FormatError(path, "객체가 필요합니다")
    return value


def _field(data, key, path=""):
    if key not in data:
        raise FormatError(f"{path}.{key}" if path else key, "필수 칸이 없습니다")
    return data[key]


def _read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise FormatError(str(path), f"파일을 읽을 수 없습니다 ({error})") from error


def _read_hand_case(path):
    data = _object(read_json(_read_text(path), str(path)), str(path))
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
    return analyze(
        data, chat_text=chat, people_data=people, file_name=path.name, input_source="manual"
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


def _diff(path, expected, actual):
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(expected.keys() | actual.keys()):
            yield from _diff(
                f"{path}.{key}", expected.get(key, _MISSING), actual.get(key, _MISSING)
            )
    elif isinstance(expected, list) and isinstance(actual, list):
        for i, (left, right) in enumerate(zip_longest(expected, actual, fillvalue=_MISSING)):
            yield from _diff(f"{path}[{i}]", left, right)
    elif type(expected) is not type(actual) or expected != actual:
        difference = {"path": path}
        if expected is not _MISSING:
            difference["expected"] = expected
        if actual is not _MISSING:
            difference["actual"] = actual
        yield difference


def _ids(value, path):
    if not isinstance(value, list) or not all(isinstance(key, str) for key in value):
        raise FormatError(path, "ID 배열이 필요합니다")
    return value


def _answer_values(table, path):
    values = {}
    for key, answer in _object(table, path).items():
        at = f"{path}.{key}"
        value = _field(_object(answer, at), "value", at)
        if value is not None and type(value) is not bool:
            raise FormatError(f"{at}.value", "참·거짓 또는 null이 필요합니다")
        values[key] = {"value": value}
    return values


def _compare_mode(expected, actual, path):
    _object(expected, path)
    status = _field(expected, "status", path)
    if status not in ("normal", "conflict"):
        raise FormatError(f"{path}.status", "normal 또는 conflict가 필요합니다")
    active = _ids(_field(expected, "active_premise_ids", path), f"{path}.active_premise_ids")
    yield from _diff(f"{path}.status", status, actual["status"])
    yield from _diff(f"{path}.active_premise_ids", active, actual["active_premise_ids"])
    if status == "normal":
        for key in ("people", "external"):
            if key == "external" and key not in expected:
                continue
            values = _answer_values(_field(expected, key, path), f"{path}.{key}")
            if actual["status"] == "normal":
                actual_values = {k: {"value": row["value"]} for k, row in actual[key].items()}
                yield from _diff(f"{path}.{key}", values, actual_values)


def _expected(data):
    expected = _object(data.get("expected", {}), "expected")
    for key in expected:
        if key not in ("on", "off", "changed_people", "sources", "conditions", "wrong_goal"):
            raise FormatError(f"expected.{key}", "알 수 없는 정답 칸입니다")
    if "changed_people" in expected:
        for i, key in enumerate(_ids(expected["changed_people"], "expected.changed_people")):
            english_id(key, f"expected.changed_people[{i}]")
    return expected


def _comparison(data, case_data, on, off, changed):
    expected = _expected(data)
    if "case" not in data and not ({"on", "off"} & expected.keys()):
        return {"status": "absent", "differences": []}
    differences = []
    if "case" in data:
        differences.extend(_diff("case", data["case"], case_data))
    both_normal = changed is not None
    for mode, actual in (("on", on), ("off", off)):
        if mode in expected:
            differences.extend(_compare_mode(expected[mode], actual, f"expected.{mode}"))
            both_normal = both_normal and expected[mode]["status"] == "normal"
    if both_normal and "changed_people" in expected:
        ids = expected["changed_people"]
        if set(ids) != set(changed):
            differences.append(
                {"path": "expected.changed_people", "expected": ids, "actual": changed}
            )
    return {"status": "mismatch" if differences else "match", "differences": differences}


def analyze(
    data: dict, *, chat_text: str, people_data: dict, file_name: str, input_source: str
) -> dict:
    """칸과 대화에서 두 설정을 판정하고 화면에서 함께 쓸 JSON 자료를 돌려준다."""
    if not isinstance(chat_text, str):
        raise FormatError("chat_text", "대화 문자열이 필요합니다")
    dialogue = read_dialogue(chat_text, people_data)
    event_source, events = _events(data)
    slots = parse_slots(_field(data, "slots"))
    case = build_case(slots, dialogue.messages, dialogue.people, events)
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
    return {
        "file_name": file_name,
        "input_source": input_source,
        "event_source": event_source,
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
        "comparison": _comparison(data, case_data, on, off, changed),
    }


def _formula_text(node, labels):
    op = node["op"]
    if op == "atom":
        return labels[node["id"]]
    args = [_formula_text(child, labels) for child in node["args"]]
    if op == "not":
        return f"아님({args[0]})"
    if op == "count":
        bound = "이상" if node["cmp"] == "ge" else "이하"
        return f"참인 수({', '.join(args) or '대상 없음'})가 {node['k']}명 {bound}"
    symbol = {"and": " ∧ ", "or": " ∨ ", "imp": " → ", "iff": " ↔ "}[op]
    return f"({symbol.join(args)})"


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
            p["sentence"],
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
    attendance = result["target_predicate"] == "attend"
    for p in result["case"]["people"]:
        if p["target"]:
            name = p["name"] if attendance else labels[p["target_atom_id"]]
            yield f"  {name} {_value_text(answer['people'][p['id']]['value'], attendance)}"
    for atom in result["case"]["atoms"]:
        key = atom["id"]
        if key in answer["external"]:
            who = atom["person"]
            target_attendance = attendance and key == f"attend_{who}_{result['target_event']}"
            name = names[who] if target_attendance else atom["label"]
            value = _value_text(answer["external"][key]["value"], target_attendance)
            yield f"  외부 사실: {name} {value}"


def _difference_text(difference):
    def show(key):
        return json.dumps(difference[key], ensure_ascii=False) if key in difference else "누락"

    return f"  {difference['path']} | 기대 {show('expected')} | 계산 {show('actual')}"


def render(result: dict) -> str:
    case = result["case"]
    names = {p["id"]: p["name"] for p in case["people"]}
    labels = {a["id"]: a["label"] for a in case["atoms"]}
    source = result["input_source"]
    lines = [
        f"입력: {'손으로 쓴 칸' if source == 'manual' else source}",
        f"파일: {result['file_name']}",
        f"사건 표: 사례 파일 {result['event_source']}",
        *_message_lines(result, names, labels),
        *_judgment_lines(result, "on", "켬", names, labels),
        *_judgment_lines(result, "off", "끔", names, labels),
    ]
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
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("case_file", type=Path, metavar="사례파일")
    parser.add_argument("--offline", action="store_true", help="파일에 든 손 칸을 사용합니다")
    args = parser.parse_args(argv)
    if not args.offline:
        print("지금은 --offline만 됩니다", file=sys.stderr)
        return 2
    try:
        result = _read_hand_case(args.case_file)
    except FormatError as error:
        print(f"입력 오류: {error}", file=sys.stderr)
        return 2
    print(render(result))
    return int(result["comparison"]["status"] == "mismatch")


if __name__ == "__main__":
    raise SystemExit(main())
