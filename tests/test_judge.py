import json
from pathlib import Path

import pytest

from src.formula.case import parse_case
from src.formula.tree import FormatError
from src.reason.judge import Query, judge, parse_query

MT = Path(__file__).resolve().parents[1] / "examples" / "mt.json"
NOT_SUBIN = {"op": "not", "args": [{"op": "atom", "id": "attend_subin_mt1"}]}


@pytest.fixture
def data():
    return json.loads(MT.read_text(encoding="utf-8"))


def with_subin_m6(case_data, text, replaces):
    """MT 끝에 수빈의 m6 "안 감"을 직접 발언으로 붙인다."""
    case_data["messages"].append({"id": "m6", "said_by": "subin", "text": text})
    case_data["premises"].append(
        {
            "id": "m6.s1",
            "sentence": "수빈이 MT에 안 간다",
            "formula": NOT_SUBIN,
            "said_by": "subin",
            "source": "subin",
            "hearsay": False,
            "evidence": ["m6"],
            "replaces": replaces,
        }
    )
    return parse_case(case_data)


@pytest.mark.parametrize("mode", ["on", "off"])
def test_mt_matches_expected(data, mode):
    result = judge(parse_case(data["case"]), Query(mode)).to_data()
    expected = data["expected"][mode]
    assert result["status"] == expected["status"]
    assert result["active_premise_ids"] == expected["active_premise_ids"]
    for table in ("people", "external"):
        assert result[table] == {
            key: {"value": answer["value"]} for key, answer in expected[table].items()
        }


def test_changed_people_between_on_and_off(data):
    case = parse_case(data["case"])
    on, off = judge(case, Query("on")), judge(case, Query("off"))
    changed = {person for person in on.people if on.people[person] != off.people[person]}
    assert changed == set(data["expected"]["changed_people"])


def test_direct_denial_against_hearsay_conflicts_only_when_on(data):
    # 수빈 "안 감"과 m3·m5(교수 불참이면 수빈 참석)가 켬에서만 부딪힌다.
    case = with_subin_m6(data["case"], "나 안 감", None)
    on = judge(case, Query("on"))
    assert on.status == "conflict"
    assert on.active_premise_ids == ("m2.s1", "m3.s1", "m4.s1", "m5.s1", "m6.s1")
    assert on.people == {} and on.external == {}

    off = judge(case, Query("off"))
    assert off.status == "normal"
    assert off.people == {"minsu": None, "jihyun": None, "subin": False, "junho": None}
    assert off.external == {"attend_prof_mt1": True}


def test_correction_drops_the_replaced_premise(data):
    case = with_subin_m6(data["case"], "아 아까 거 취소, 나 못 감", "m3.s1")
    on = judge(case, Query("on"))
    assert on.status == "normal"
    assert on.active_premise_ids == ("m2.s1", "m4.s1", "m5.s1", "m6.s1")
    assert on.people == {"minsu": None, "jihyun": None, "subin": False, "junho": None}
    assert on.external == {"attend_prof_mt1": False}


@pytest.mark.parametrize(
    ("value", "path"),
    [
        ({}, "query.hearsay"),
        ({"hearsay": "on", "goal": "x"}, "query.goal"),
        ({"hearsay": True}, "query.hearsay"),
        ([], "query"),
    ],
)
def test_parse_query_errors(value, path):
    with pytest.raises(FormatError) as error:
        parse_query(value)
    assert error.value.path == path


def test_parse_query():
    assert parse_query({"hearsay": "off"}) == Query("off")
