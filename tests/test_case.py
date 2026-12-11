import json
import re
from pathlib import Path

import pytest

from src.formula.case import parse_case, validate_links
from src.formula.tree import FormatError

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def case_data():
    return json.loads((ROOT / "examples/mt.json").read_text(encoding="utf-8"))["case"]


def test_mt_structure_and_readme(case_data):
    case = parse_case(case_data)
    validate_links(case)
    people = {p.id: p for p in case.people}
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("## 2.", 1)[1].split("## 3.", 1)[0]
    rows = re.findall(r"^\| (m\d+) \| ([^|]+) \| ([^|\n]+) \|$", section, re.MULTILINE)
    assert len(rows) == 5
    assert [(m.id, people[m.said_by].name, m.text) for m in case.messages] == rows
    assert {p.id for p in case.people if p.target} == {"minsu", "jihyun", "subin", "junho"}
    assert people["minsu"].target_atom_id == "attend_minsu_mt1"
    assert people["ta"].speaker and not people["ta"].target
    assert people["prof"].external and not people["prof"].speaker
    assert not any(p.id.startswith("m1.") for p in case.premises)
    assert [p.sentence for p in case.premises] == [
        "수빈이 MT에 가면 지현이 MT에 간다",
        "교수가 MT에 안 오면 수빈이 MT에 간다",
        "지현과 수빈이 둘 다 MT에 가면 준호가 MT에 간다",
        "교수가 MT에 못 온다",
    ]
    assert (case.premises[-1].hearsay, case.premises[-1].source) == (True, "unknown")


@pytest.mark.parametrize(
    ("table", "index", "field", "bad_value", "path"),
    [
        ("events", 0, "name", "", "events[0].name"),
        ("people", 0, "aliases", "민", "people[0].aliases"),
        ("people", 0, "speaker", 1, "people[0].speaker"),
        ("people", 0, "target_atom_id", None, "people[0].target_atom_id"),
        ("people", 0, "target_atom_id", "missing", "people[0].target_atom_id"),
        ("people", 0, "target_atom_id", "attend_subin_mt1", "people[0].target_atom_id"),
        ("atoms", 0, "person", "nobody", "atoms[0].person"),
        ("atoms", 0, "event", "mt2", "atoms[0].event"),
        ("messages", 0, "id", "m2", "messages[1].id"),
        ("messages", 0, "said_by", "nobody", "messages[0].said_by"),
        ("messages", 0, "said_by", "prof", "messages[0].said_by"),
        ("premises", 0, "said_by", "nobody", "premises[0].said_by"),
        ("premises", 0, "said_by", "subin", "premises[0].said_by"),
        ("premises", 0, "evidence", [], "premises[0].evidence"),
        ("premises", 0, "evidence", ["m99"], "premises[0].evidence[0]"),
        ("premises", 0, "evidence", ["m3"], "premises[0].evidence"),
        ("premises", 0, "replaces", "m1.s1", "premises[0].replaces"),
        ("premises", 0, "replaces", "m5.s1", "premises[0].replaces"),
        ("premises", 0, "replaces", "m2.s1", "premises[0].replaces"),
        ("premises", 3, "source", "nobody", "premises[3].source"),
    ],
)
def test_bad_case_reports_field(case_data, table, index, field, bad_value, path):
    case_data[table][index][field] = bad_value
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == path


@pytest.mark.parametrize("bad_version", [2, True, "1"])
def test_bad_version(case_data, bad_version):
    case_data["version"] = bad_version
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == "case.version"


def test_expected_results_belong_outside_case(case_data):
    case_data["expected"] = {}
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == "case.expected"


@pytest.mark.parametrize(("key", "value"), [("id", "unlisted"), ("op", "xor")])
def test_nested_formula_path(case_data, key, value):
    case_data["premises"][1]["formula"]["args"][0]["args"][0][key] = value
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == f"premises[1].formula.args[0].args[0].{key}"


def test_correction_cycle(case_data):
    case_data["premises"][0]["replaces"] = "m3.s1"
    case_data["premises"][1]["replaces"] = "m2.s1"
    with pytest.raises(FormatError, match="고리") as error:
        parse_case(case_data)
    assert error.value.path == "premises[1].replaces"


def test_correction_and_held_and_personless_fact(case_data):
    case_data["messages"].append({"id": "m6", "said_by": "jihyun", "text": "아 그냥 갈게"})
    case_data["premises"].append(
        {
            **case_data["premises"][0],
            "id": "m6.s1",
            "evidence": ["m6"],
            "formula": {"op": "atom", "id": "attend_jihyun_mt1"},
            "sentence": "지현이 MT에 간다",
            "replaces": "m2.s1",
        }
    )
    case_data["messages"].append({"id": "m7", "said_by": "ta", "text": "2만 원이에요"})
    case_data["held"].append({"message": "m7", "reason": "1인당인지 총액인지 모름"})
    case_data["atoms"].append(
        {
            "id": "fee_le_20000_mt1",
            "label": "1인당 회비가 2만 원 이하",
            "person": None,
            "event": "mt1",
        }
    )
    case = parse_case(case_data)
    assert case.premises[-1].replaces == "m2.s1"
    assert case.held[0].message == "m7"
    assert case.atoms[-1].person is None


@pytest.mark.parametrize(
    ("item", "path"),
    [
        ({"message": "m99", "reason": "모호함"}, "held[0].message"),
        ({"message": "m1", "reason": "  "}, "held[0].reason"),
        ({"message": "m1", "reason": "모호함", "formula": {}}, "held[0].formula"),
    ],
)
def test_invalid_held(case_data, item, path):
    case_data["held"].append(item)
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == path


def test_count_members_are_target_atoms(case_data):
    args = [{"op": "atom", "id": p["target_atom_id"]} for p in case_data["people"] if p["target"]]
    case_data["premises"][0]["formula"] = {"op": "count", "args": args, "cmp": "ge", "k": 1}
    parse_case(case_data)
    args[0]["id"] = "attend_prof_mt1"
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == "premises[0].formula.args[0].id"


@pytest.mark.parametrize(
    ("members", "valid"),
    [
        (["minsu", "jihyun", "subin", "junho"], True),
        (["minsu", "jihyun", "subin"], True),
        (["minsu", "jihyun"], False),
        (["jihyun", "minsu", "subin"], False),
        (["jihyun", "subin", "junho"], False),
    ],
)
def test_count_population_and_order(case_data, members, valid):
    p = case_data["premises"][2]
    p["formula"]["args"][0] = {
        "op": "count",
        "cmp": "ge",
        "k": 2,
        "args": [{"op": "atom", "id": f"attend_{name}_mt1"} for name in members],
    }
    if valid:
        parse_case(case_data)
    else:
        with pytest.raises(FormatError) as error:
            parse_case(case_data)
        assert error.value.path == "premises[2].formula.args[0].args"


@pytest.mark.parametrize(
    ("speaker", "earlier", "valid"),
    [
        ("subin", "m2.s1", False),
        ("jihyun", "m2.s1", True),
        ("ta", "m5.s1", True),
        ("prof", "m5.s1", True),
        ("subin", "m5.s1", False),
    ],
)
def test_who_can_replace_premise(case_data, speaker, earlier, valid):
    next(p for p in case_data["people"] if p["id"] == speaker)["speaker"] = True
    case_data["messages"].append(dict(id="m6", said_by=speaker, text="아니다, 방금 말 취소"))
    case_data["premises"].append(
        {
            **case_data["premises"][0],
            "id": "m6.s1",
            "said_by": speaker,
            "source": speaker,
            "evidence": ["m6"],
            "replaces": earlier,
        }
    )
    if valid:
        parse_case(case_data)
    else:
        with pytest.raises(FormatError) as error:
            parse_case(case_data)
        assert error.value.path == "premises[4].replaces"


@pytest.mark.parametrize(
    ("evidence", "valid"),
    [
        (["m6", "m7", "m8"], True),
        (["m8", "m9"], False),
        (["m8", "m8"], False),
        (["m6", "m8"], False),
        (["m7", "m6", "m8"], False),
        (["m5", "m6", "m7", "m8"], False),
    ],
)
def test_evidence_is_contiguous_and_same_speaker(case_data, evidence, valid):
    for n in range(6, 10):
        case_data["messages"].append(dict(id=f"m{n}", said_by="jihyun", text="이어 보낸 말"))
    case_data["premises"].append({**case_data["premises"][0], "id": "m8.s1", "evidence": evidence})
    if valid:
        parse_case(case_data)
    else:
        with pytest.raises(FormatError) as error:
            parse_case(case_data)
        assert error.value.path.startswith("premises[4].evidence")


def test_target_and_external_roles(case_data):
    parse_case(case_data)
    prof = next(p for p in case_data["people"] if p["id"] == "prof")
    prof.update(target=True, target_atom_id="attend_prof_mt1")
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == "people[5].target"


def test_duplicate_atom_meaning(case_data):
    copy = {**case_data["atoms"][2], "id": "s_copy"}
    case_data["atoms"].append(copy)
    case_data["premises"][1]["formula"]["args"][1]["id"] = "s_copy"
    with pytest.raises(FormatError) as error:
        parse_case(case_data)
    assert error.value.path == "atoms[5].label"
    copy["label"] = "수빈의 MT 회비 납부"
    parse_case(case_data)
