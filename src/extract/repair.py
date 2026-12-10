"""둘째 응답에서 오류의 주인이 분명한 칸 하나를 보류로 바꾼다."""

import re

from src.extract.dialogue import Dialogue
from src.extract.slots import read_item_id
from src.formula.tree import FormatError


class CannotHold(Exception):
    def __init__(self, code: str, path: str, reason: str):
        self.code = code
        self.path = path
        self.reason = reason
        super().__init__(f"{path}: {reason}")


def _entries(value):
    return value if isinstance(value, list) else []


def _fragments(item, msg):
    fragments = []
    for evidence in _entries(item.get("evidence")):
        if not isinstance(evidence, dict) or evidence.get("message") != msg.id:
            continue
        for part in _entries(evidence.get("fragments")):
            if isinstance(part, str) and any(c.isalnum() for c in part):
                start = msg.text.find(part)
                if start >= 0 and msg.text.find(part, start + 1) < 0:
                    fragments.append((start, part))
    return fragments


def _held_evidence(row, item, msg, path):
    lower, upper = 0, len(msg.text)
    number = int(item["id"].split(".s")[1])
    for sibling in row["items"]:
        if sibling is item:
            continue
        positions = _fragments(sibling, msg)
        if positions:
            anchor = min(pos for pos, _ in positions)
            if int(sibling["id"].split(".s")[1]) < number:
                lower = max(lower, anchor)
            else:
                upper = min(upper, anchor)
    # 항목 번호의 순서는 조각 목록 중 가장 앞선 위치로 정한다.
    usable = [(pos, part) for pos, part in _fragments(item, msg) if pos >= lower]
    if usable and min(pos for pos, _ in usable) <= upper:
        return [part for _, part in usable]
    if lower == 0 and any(c.isalnum() for c in msg.text):
        return [msg.text]
    raise CannotHold(
        "evidence_order", path, "글자가 있는 근거와 같은 줄의 항목 순서를 지킬 수 없습니다"
    )


class RepairItems:
    """메시지 행과 항목 ID의 일대일 대응을 확인한 뒤 둘째 출력만 수정한다."""

    def __init__(self, output, dialogue: Dialogue):
        self.rows = output.get("messages")
        self.messages = {msg.id: msg for msg in dialogue.messages}
        self.order = {msg.id: i for i, msg in enumerate(dialogue.messages)}
        self.people = {person.id for person in dialogue.people}
        self.items = {}
        seen = set()
        if not isinstance(self.rows, list):
            raise CannotHold("unmapped", "slots.messages", "메시지 행 배열이 필요합니다")
        for i, row in enumerate(self.rows):
            path = f"slots.messages[{i}]"
            owner = row.get("message") if isinstance(row, dict) else None
            if not isinstance(owner, str) or owner not in self.messages or owner in seen:
                raise CannotHold(
                    "unmapped", f"{path}.message", "메시지 ID가 잘못되었거나 중복되었습니다"
                )
            seen.add(owner)
            if not isinstance(row.get("items"), list):
                raise CannotHold("unmapped", f"{path}.items", "항목 목록을 읽을 수 없습니다")
            for j, item in enumerate(row["items"]):
                key = item.get("id") if isinstance(item, dict) else None
                id_path = f"{path}.items[{j}].id"
                try:
                    read_item_id(key, id_path)
                except FormatError as error:
                    raise CannotHold("unmapped", id_path, "항목 ID 형식이 맞지 않습니다") from error
                if key.partition(".s")[0] != owner or key in self.items:
                    raise CannotHold(
                        "unmapped", f"{path}.items[{j}].id", "항목의 고유 ID를 정할 수 없습니다"
                    )
                self.items[key] = row, item
        for msg_id in self.messages:
            if msg_id not in seen:
                raise CannotHold("unmapped", "slots.messages", f"{msg_id}의 메시지 줄이 빠졌습니다")
        self.held_ids = []

    def _locate(self, path):
        match = re.fullmatch(r"slots\.messages\[(\d+)\]\.items\[(\d+)\](?:\..*)?", path)
        if match:
            i, j = map(int, match.groups())
            if i < len(self.rows) and j < len(self.rows[i]["items"]):
                return self.rows[i]["items"][j]["id"]
        row_match = re.fullmatch(r"slots\.messages\[(\d+)\](?:\.empty(?:\..*)?)?", path)
        if row_match and int(row_match[1]) < len(self.rows):
            row = self.rows[int(row_match[1])]
            if not row["items"]:
                owners = [
                    key
                    for key, (last, item) in self.items.items()
                    if self.order[row["message"]] < self.order[last["message"]]
                    and any(
                        isinstance(ev, dict) and ev.get("message") == row["message"]
                        for ev in _entries(item.get("evidence"))[:-1]
                    )
                ]
                if len(owners) == 1:
                    return owners[0]
        if path in self.items:
            return path
        if path in self.messages:
            candidates = [key for key, (row, _) in self.items.items() if row["message"] == path]
            if len(candidates) == 1:
                return candidates[0]
        raise CannotHold("unmapped", path, "오류를 원문의 항목 하나에 이을 수 없습니다")

    def _can_drop_relation(self, key, relation):
        if relation is None:
            return True
        if not isinstance(relation, dict) or relation.keys() != {"kind", "item"}:
            return False
        ref = relation["item"]
        if relation["kind"] != "add" or not isinstance(ref, str) or ref not in self.items:
            return False

        def position(item_id):
            message, number = item_id.split(".s")
            return self.order[message], int(number)

        return position(ref) < position(key)

    def hold(self, error: FormatError):
        key = self._locate(error.path)
        row, item = self.items[key]
        if item.get("status") == "correction_only":
            raise CannotHold("pure_cancellation", error.path, "순수 취소 미지원")
        if "relation" not in item or not self._can_drop_relation(key, item["relation"]):
            raise CannotHold(
                "correction_would_be_lost",
                error.path,
                f"{key}를 보류하면 앞 전제를 고친 관계가 사라집니다",
            )
        if key in self.held_ids or len(self.held_ids) >= len(self.items):
            raise CannotHold(
                "no_progress", error.path, "같은 항목이 다시 실패했거나 변환 상한에 이르렀습니다"
            )
        msg = self.messages[row["message"]]
        fragments = _held_evidence(row, item, msg, error.path)
        hearsay = item.get("hearsay") is True
        source = item.get("source")
        if not hearsay:
            source = msg.said_by
        elif not isinstance(source, str) or source not in self.people:
            source = "unknown"
        earlier_evidence = {
            ev["message"]
            for ev in _entries(item.get("evidence"))
            if isinstance(ev, dict) and isinstance(ev.get("message"), str)
        }
        item.clear()
        item.update(
            id=key,
            status="held",
            evidence=[{"message": msg.id, "fragments": fragments}],
            said_by=msg.said_by,
            hearsay=hearsay,
            source=source,
            results=[],
            conditions=[],
            condition_kind=None,
            join=None,
            fills=[],
            relation=None,
            hold_reason=f"모델 출력 검사 실패 ({error})",
        )
        row["empty"] = None
        for earlier in self.rows:
            empty = earlier.get("empty")
            if (
                self.order[earlier["message"]] < self.order[msg.id]
                and earlier["message"] in earlier_evidence
                and not earlier["items"]
                and isinstance(empty, dict)
                and empty.get("reason") == "merged"
                and empty.get("merged_into") == key
            ):
                earlier["empty"] = {
                    "reason": "other",
                    "note": f"{key} 보류로 묶음을 풀었습니다",
                    "merged_into": None,
                }
        self.held_ids.append(key)
