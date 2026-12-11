import json
from dataclasses import replace
from pathlib import Path

import pytest

from src.extract.dialogue import read_dialogue
from src.formula.case import Message, parse_case
from src.formula.tree import FormatError


@pytest.fixture
def people():
    return {
        "people": [
            {
                "id": "ha",
                "name": "하늘",
                "aliases": ["하: 늘", "하"],
                "target": True,
                "external": False,
            },
            {"id": "sol", "name": "솔", "aliases": [], "target": False, "external": True},
        ]
    }


@pytest.mark.parametrize(
    "header",
    [
        "하: 늘: 본문: 3시",
        "[하: 늘] [오후 3:01] 본문: 3시",
        "2026년 12월 11일 오후 3:01, 하: 늘 : 본문: 3시",
        "2026. 12. 11. 15:01, 하: 늘 : 본문: 3시",
    ],
)
def test_headers_aliases_continuation(header, people):
    text = f"{header}\n  이어지는 줄\n\n마지막 줄\n"
    result = read_dialogue(text, people)
    assert result.messages == (Message("m1", "ha", "본문: 3시\n  이어지는 줄\n\n마지막 줄"),)
    assert [(p.id, p.speaker, p.target_atom_id) for p in result.people] == [
        ("ha", True, None),
        ("sol", False, None),
    ]


@pytest.mark.parametrize(
    "header",
    [
        "[하] [오후 3:01] 시작",
        "2026년 12월 11일 오후 3:01, 하 : 시작",
        "2026. 12. 11. 15:01, 하 : 시작",
    ],
)
def test_colon_lines_after_kakao_are_body(header, people):
    text = f"{header}\n참고: 내일 3시\n솔: 이 줄도 본문"
    assert read_dialogue(text, people).messages == (
        Message("m1", "ha", "시작\n참고: 내일 3시\n솔: 이 줄도 본문"),
    )


def test_trim_blank_lines_only_at_each_message_end(people):
    text = "하: 첫 문단\n\n다음 문단  \n \t\n\n솔: 알겠어\n\n\t\n"
    assert read_dialogue(text, people).messages == (
        Message("m1", "ha", "첫 문단\n\n다음 문단  "),
        Message("m2", "sol", "알겠어"),
    )


def test_recognized_metadata_only(people):
    text = (
        "하늘 님과 카카오톡 대화\n저장한 날짜 : 2026-12-11 16:00\n"
        "--------------- 2026년 12월 11일 금요일 ---------------\n"
        "[하] [오후 3:01] 첫 줄\n2026년 12월 11일 금요일\n"
        "2026년 12월 11일 오후 3:02, 솔님이 하늘님을 초대했습니다.\n"
        "[솔] [오후 3:04] 하늘님이 나갔습니다.\n끝"
    )
    assert read_dialogue(text, people).messages == (
        Message("m1", "ha", "첫 줄"),
        Message("m2", "sol", "하늘님이 나갔습니다.\n끝"),
    )


@pytest.mark.parametrize(
    ("text", "number", "reason"),
    [
        ("", 1, "메시지"),
        ("\n2026년 12월 11일", 1, "메시지"),
        ("\n설명 한 줄\n하: 처음", 2, "첫 메시지"),
        ("하: 시작\n참고: 내일 3시", 2, "미등록 화자 '참고'"),
        ("하: 시작\n[밖] [오전 8:00] 안녕", 2, "섞였"),
        ("[하] [오전 8:00] 시작\n2026년 12월 11일 오후 3:01, 하 : 끝", 2, "섞였"),
        ("2026. 12. 11. 15:01, 하 : 시작\n[하] [오전 8:00] 끝", 2, "섞였"),
        ("2026년 12월 11일 오후 3:01, 하 : 시작\n2026. 12. 11. 15:01, 하 : 끝", 2, "섞였"),
        ("[하] [오전 8:00] 시작\n[밖] [오전 8:10] 끝", 2, "미등록 화자 '밖'"),
        ("밖: 처음", 1, "미등록 화자 '밖'"),
    ],
)
def test_line_errors(people, text, number, reason):
    with pytest.raises(FormatError, match=reason) as error:
        read_dialogue(text, people)
    assert error.value.path == f"line[{number}]"


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"id": "ha"}, "id"),
        ({"id": "unknown"}, "id"),
        ({"target": True}, "external"),
        ({"name": "하"}, "name"),
        ({"aliases": ["하늘"]}, "aliases[0]"),
        ({"id": "UP"}, "id"),
        ({"external": 1}, "external"),
        ({"aliases": "솔이"}, "aliases"),
    ],
)
def test_reject_people_before_reading(people, changes, field):
    people["people"][1].update(changes)
    with pytest.raises(FormatError) as error:
        read_dialogue("", people)
    assert error.value.path == f"people[1].{field}"


def test_public_mt_matches_case_inputs():
    examples = Path(__file__).resolve().parents[1] / "examples"
    case = parse_case(json.loads((examples / "mt.json").read_text(encoding="utf-8"))["case"])
    dialogue = read_dialogue(
        (examples / "mt_chat.txt").read_text(encoding="utf-8"),
        json.loads((examples / "mt_people.json").read_text(encoding="utf-8")),
    )
    assert dialogue.messages == case.messages
    assert dialogue.people == tuple(replace(p, target_atom_id=None) for p in case.people)


def test_basic_preserves_title_dates_notices(people):
    text = (
        "하늘: 카카오톡 대화\n솔: 가능한 날은\n2026년 12월 11일\n솔님이 들어왔습니다.\n그날로 하자"
    )
    assert [m.text for m in read_dialogue(text, people).messages] == [
        "카카오톡 대화",
        "가능한 날은\n2026년 12월 11일\n솔님이 들어왔습니다.\n그날로 하자",
    ]


def test_blank_message_reports_header(people):
    for text in ("\n솔: ", "\n솔: \n \t\n하늘: 다음"):
        with pytest.raises(FormatError) as exc:
            read_dialogue(text, people)
        assert exc.value.path == "line[2]"
    assert read_dialogue("솔: \n이어짐", people).messages[0].text == "\n이어짐"


@pytest.mark.parametrize("bad", ["솔\n", "솔\r", "솔\u0085", "솔\u2028봄", "솔 : 봄", "[솔", "솔]"])
@pytest.mark.parametrize("field", ["name", "aliases"])
def test_ambiguous_speaker_labels(people, field, bad):
    people["people"][1][field] = [bad] if field == "aliases" else bad
    with pytest.raises(FormatError) as exc:
        read_dialogue("하늘: 안녕", people)
    assert exc.value.path == ("people[1].aliases[0]" if field == "aliases" else "people[1].name")
