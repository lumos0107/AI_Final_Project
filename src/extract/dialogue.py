"""대화 원문에 메시지 번호와 사람 목록의 화자 ID를 붙인다."""

import re
from dataclasses import dataclass, replace

from src.formula.case import Message, Person
from src.formula.tree import FormatError, english_id, require_fields


@dataclass(frozen=True)
class Dialogue:
    messages: tuple[Message, ...]
    people: tuple[Person, ...]
    source_text: str


_KOREAN_DATE = r"\d{4}년 \d{1,2}월 \d{1,2}일"
_KOREAN_TIME = r"오[전후] \d{1,2}:\d{2}"
_DOT_DATE = r"\d{4}\. \d{1,2}\. \d{1,2}\."
_DOT_TIME = r"\d{1,2}:\d{2}"
_KAKAO = {
    "pc": re.compile(rf"\[([^\]]+)\] \[{_KOREAN_TIME}\] ?(.*)"),
    "mobile": re.compile(rf"{_KOREAN_DATE} {_KOREAN_TIME}, (.+?) : ?(.*)"),
    "dot": re.compile(rf"{_DOT_DATE} {_DOT_TIME}, (.+?) : ?(.*)"),
}
_TITLE = re.compile(r"(?:.+? ?(?:님과의?|와의?|과의?) )?카카오톡 대화(?:방)?|.+ 카카오톡 대화")
_SAVED = re.compile(r"저장한 날짜 *: *\d{4}[-년.].*")
_DATE_LINE = re.compile(
    rf"(?:-+ )?{_KOREAN_DATE}(?: [월화수목금토일]요일)?(?: {_KOREAN_TIME})?(?: -+)?"
    rf"|{_DOT_DATE}(?: [월화수목금토일]요일)?"
)
_NOTICE = re.compile(
    rf"(?:(?:{_KOREAN_DATE} {_KOREAN_TIME}, |{_DOT_DATE} {_DOT_TIME}[:,] ))?"
    r"[^:\[\]]+?님이 (?:들어왔습니다|나갔습니다|퇴장했습니다|.+?님을 초대했습니다)\."
)
_BASIC = re.compile(r"(.+?):[ \t](.*)")


def _read_people(data):
    rows = require_fields(data, ("people",), "input")["people"]
    if not isinstance(rows, list):
        raise FormatError("people", "사람 배열이 필요합니다")
    people = {}
    names = {}
    for i, value in enumerate(rows):
        path = f"people[{i}]"
        row = require_fields(value, ("id", "name", "aliases", "target", "external"), path)
        person_id = english_id(row["id"], f"{path}.id")
        if person_id == "unknown" or person_id in people:
            raise FormatError(f"{path}.id", f"예약되거나 중복된 사람 ID {person_id!r}입니다")
        for field in ("target", "external"):
            if type(row[field]) is not bool:
                raise FormatError(f"{path}.{field}", "참·거짓 값이 필요합니다")
        if row["target"] and row["external"]:
            raise FormatError(f"{path}.external", "판정할 사람과 외부 사람을 겸할 수 없습니다")
        if not isinstance(row["aliases"], list):
            raise FormatError(f"{path}.aliases", "별명 배열이 필요합니다")
        labels = [("name", row["name"])]
        labels.extend((f"aliases[{j}]", name) for j, name in enumerate(row["aliases"]))
        for field, name in labels:
            if not isinstance(name, str) or not name.strip() or name.splitlines() != [name]:
                raise FormatError(f"{path}.{field}", "한 줄 이름이 필요합니다")
            if any(token in name for token in (" : ", "[", "]")):
                raise FormatError(f"{path}.{field}", "메시지 머리 구분자를 이름에 쓸 수 없습니다")
            if names.setdefault(name, person_id) != person_id:
                raise FormatError(f"{path}.{field}", f"{name!r}이 다른 사람에게도 쓰였습니다")
        people[person_id] = Person(
            person_id,
            row["name"],
            tuple(row["aliases"]),
            False,
            row["target"],
            row["external"],
            None,
        )
    return people, names


def _message_text(lines):
    end = len(lines)
    while end and not lines[end - 1].strip(" \t"):
        end -= 1
    return "\n".join(lines[:end])


def read_dialogue(text: str, people_data: object) -> Dialogue:
    """첫 메시지의 꼴로 대화를 읽고, 오류에는 원문의 행 번호를 붙인다."""
    people, names = _read_people(people_data)
    alternatives = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    registered = re.compile(rf"({alternatives}):[ \t](.*)") if names else None
    mode = None
    messages = []
    speakers = set()
    body = []
    speaker = None
    header_line = 0

    def finish_message():
        content = _message_text(body)
        if not content.strip():
            raise FormatError(f"line[{header_line}]", "메시지 본문이 비었습니다")
        messages.append(Message(f"m{len(messages) + 1}", speaker, content))

    for number, line in enumerate(text.removeprefix("\ufeff").splitlines(), 1):
        path = f"line[{number}]"
        for header_kind, pattern in _KAKAO.items():
            if match := pattern.fullmatch(line):
                kind = header_kind
                break
        else:
            kind = "basic"
            match = registered.fullmatch(line) if registered and mode in (None, "basic") else None
            if not match:
                if mode is None and (_TITLE.fullmatch(line) or _SAVED.fullmatch(line)):
                    continue
                if mode != "basic" and (_DATE_LINE.fullmatch(line) or _NOTICE.fullmatch(line)):
                    continue
                if mode in (None, "basic"):
                    match = _BASIC.fullmatch(line)
        if match:
            if mode is not None and kind != mode:
                raise FormatError(path, "대화 머리 꼴이 섞였습니다")
            name, first_line = match.groups()
            if name not in names:
                raise FormatError(path, f"미등록 화자 {name!r}입니다")
            if speaker is not None:
                finish_message()
            header_line = number
            mode = kind
            speaker = names[name]
            speakers.add(speaker)
            body = [first_line]
        elif speaker is not None:
            body.append(line)
        elif line.strip():
            raise FormatError(path, "첫 메시지 앞에서 알아볼 수 없는 줄입니다")
    if speaker is None:
        raise FormatError("line[1]", "대화에 메시지가 없습니다")
    finish_message()
    return Dialogue(
        tuple(messages), tuple(replace(p, speaker=p.id in speakers) for p in people.values()), text
    )
