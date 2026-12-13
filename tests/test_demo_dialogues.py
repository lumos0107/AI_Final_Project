"""데모 원문, 가짜 읽기 응답, 손정답의 형식과 참조를 확인한다."""

import json
from contextlib import closing

import pytest

from src.dialogue.__main__ import main
from src.dialogue.db import open_dialogue
from src.dialogue.readers import ROOT, SCHEMA
from src.dialogue.session import load_session
from src.dialogue.validation import shape
from src.formula.tree import Atom, Operation, atom_ids, parse_tree

DEMOS = ROOT.parents[1] / "examples" / "demo"
NAMES = ("pottery_fee", "table_instruction", "mt")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def responses(name):
    return ROOT / "fixtures" / f"{name}_reads_v1.json"


def expected(name):
    return read_json(DEMOS / f"{name}_expected.json")


@pytest.mark.parametrize("name", NAMES)
def test_fake_command_processes_every_message_once(name, tmp_path, capsys):
    session = DEMOS / f"{name}.json"
    key, messages = load_session(session)
    assert key == name
    dest = tmp_path / f"{name}.db"
    args = [str(session), "--db", str(dest), "--model", "fake", "--responses", str(responses(name))]
    assert main(args) == 0
    rows = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    ids = [f"m{i}" for i in range(1, len(messages) + 1)]
    assert [row["message"] for row in rows] == ids
    assert all(row["status"] == "processed" and row["read"]["holds"] == [] for row in rows)
    with closing(open_dialogue(dest)) as db:
        assert db.execute("SELECT last_seq FROM dialogue_info").fetchone()[0] == len(messages)
        saved = db.execute("SELECT speaker_name AS speaker, role, text FROM messages ORDER BY seq")
        assert [dict(row) for row in saved] == messages
        calls = db.execute("SELECT * FROM llm_calls ORDER BY last_seq, attempt").fetchall()
        assert [c["message_id"] for c in calls] == ids
        assert all(c["attempt"] == 1 and json.loads(c["errors"]) == [] for c in calls)
        assert [c["message_id"] for c in calls if c["final_held"]] == (
            ["m2", "m3"] if name == "pottery_fee" else []
        )
        assert [json.loads(c["raw_text"]) for c in calls] == read_json(responses(name))
        if name == "table_instruction":
            facts = [json.loads(c["final_read"])["items"][0]["results"][0] for c in calls[:3]]
            assert [(f["subject"], f["predicate"], f["negation"]) for f in facts] == [
                ("p2", "답변에 표를 넣다", "안"),
                ("p2", "답변에 표를 넣다", None),
                ("p2", "답변에 표를 넣다", "안"),
            ]


@pytest.mark.parametrize("name", NAMES)
def test_reads_have_the_stage_one_schema(name):
    raw = read_json(responses(name))
    assert len(raw) == len(load_session(DEMOS / f"{name}.json")[1])
    for seq, reply in enumerate(raw, 1):
        shape(reply, SCHEMA, f"{name}.m{seq}")


def check_evidence(evidence, messages):
    assert evidence == [message for message in messages if message in evidence]


def check_judgment(atom, result, atoms, assignments, messages):
    check_evidence(result["evidence"], messages)
    if result["value"] is not None:
        assert type(result["value"]) is bool and result["evidence"]
        assert "conditions" not in result
        return
    assert result["evidence"] == []
    for field, value in (("when_true", True), ("when_false", False)):
        assignment = assignments[result[field]]
        assert assignment.keys() == atoms.keys()
        assert all(type(bit) is bool for bit in assignment.values())
        assert assignment[atom] is value
    if atoms[atom]["kind"] != "target":
        return
    for condition in result["conditions"]:
        literal = parse_tree(condition["formula"])
        if isinstance(literal, Operation):
            assert literal.op == "not"
            (literal,) = literal.args
        assert isinstance(literal, Atom) and literal.id != atom
        if atoms[literal.id]["kind"] == "external":
            assert condition["label"] == "가정할 상황"
        else:
            assert "label" not in condition
        check_evidence(condition["evidence"], messages)


@pytest.mark.parametrize("name", NAMES)
def test_expected_trees_and_checkpoint_references(name):
    data = expected(name)
    key, messages = load_session(DEMOS / f"{name}.json")
    assert data["dialogue_id"] == key
    ids = [f"m{i}" for i in range(1, len(messages) + 1)]
    for atom in data["atoms"].values():
        assert (
            atom["label"] and atom["predicate"] and atom["kind"] in {"amount", "external", "target"}
        )
        assert 1 <= atom["first_seq"] <= len(messages)
    for premise in data["premises"].values():
        seq = premise["first_seq"]
        assert 1 <= seq <= len(messages)
        assert premise["sentence"] and premise["evidence"] and type(premise["hearsay"]) is bool
        check_evidence(premise["evidence"], ids[:seq])
        for atom in atom_ids(parse_tree(premise["formula"])):
            assert data["atoms"][atom]["first_seq"] <= seq

    seqs = [point["last_seq"] for point in data["checkpoints"]]
    assert seqs == sorted(set(seqs)) and seqs[0] >= 1 and seqs[-1] == len(messages)
    for point in data["checkpoints"]:
        seq = point["last_seq"]
        atoms = {k: v for k, v in data["atoms"].items() if v["first_seq"] <= seq}
        assert all(atoms[key]["kind"] == "target" for key in point["changed_targets"])
        for excluded in point["excluded"]:
            assert excluded["message"] in ids[:seq] and excluded["detail"]
            assert excluded["reason"] in {"held", "replaced", "corrected", "no_proposition"}
            if excluded["reason"] in {"corrected", "replaced"}:
                assert excluded["by"] in ids[ids.index(excluded["message"]) + 1 : seq]
        for mode in ("on", "off"):
            answer = point[mode]
            active = answer["active_premise_ids"]
            assert len(active) == len(set(active))
            for key in active:
                premise = data["premises"][key]
                assert premise["first_seq"] <= seq and (mode == "on" or not premise["hearsay"])
            if answer["status"] == "conflict":
                assert answer["judgments"] == {}
                clash = answer["conflict"]
                assert clash["premise_ids"] and set(clash["premise_ids"]) <= set(active)
                assert clash["evidence"]
                check_evidence(clash["evidence"], ids[:seq])
            else:
                assert answer["status"] == "normal" and answer["judgments"].keys() == atoms.keys()
                for atom, result in answer["judgments"].items():
                    check_judgment(atom, result, atoms, data["assignments"], ids[:seq])


def test_features_cover_the_six_required_forms():
    assert {f for name in NAMES for f in expected(name)["features"]} == {
        "correction",
        "hearsay",
        "merge",
        "release_hold",
        "no_event",
        "llm_session",
    }


def test_pottery_has_merge_hearsay_and_release_of_held_amount():
    assert set(expected("pottery_fee")["features"]) == {"merge", "release_hold", "hearsay"}
    first, second, third, fourth = read_json(responses("pottery_fee"))
    (merge,) = second["revisions"]
    assert merge["kind"] == "merge" and merge["prior"]["message"] == "m1"
    combined = merge["replacement"]
    assert combined["speaker"] == first["items"][0]["speaker"]
    assert [q["message"] for q in combined["evidence"]] == ["m1", "m2"]
    (held,) = third["items"]
    assert held["kind"] == "held" and held["results"][0]["basis"] == "unknown"
    (release,) = fourth["revisions"]
    assert release["kind"] == "release_hold" and release["prior"]["message"] == "m3"
    fixed = release["replacement"]
    assert fixed["kind"] == "claim" and fixed["results"][0]["basis"] == "per_person"
    assert fixed["hearsay"] and held["hearsay"] and fixed["speaker"] == held["speaker"]
    assert [q["message"] for q in fixed["evidence"]] == ["m3", "m4"]
    assert [p["last_seq"] for p in expected("pottery_fee")["checkpoints"]] == [1, 2, 3, 4]


def test_llm_retracts_own_answer_before_compact():
    name = "table_instruction"
    replies = read_json(responses(name))
    assert all(r["new_entities"]["events"] == [] for r in replies)
    original, answer, repeated, retraction, question = [r["items"][0] for r in replies]
    assert original["speaker"] == repeated["speaker"] != answer["speaker"]
    assert repeated["relation"] is None and retraction["speaker"] == answer["speaker"]
    assert retraction["reason"] == "cancellation" and retraction["relation"]["kind"] == "correct"
    assert retraction["relation"]["prior"]["message"] == "m2" and question["reason"] == "question"
    _, messages = load_session(DEMOS / f"{name}.json")
    assert [m["role"] for m in messages] == ["human", "llm", "human", "llm", "human"]
    data = expected(name)
    assert set(data["features"]) == {"correction", "no_event", "llm_session"}
    assert all(atom["event"] is None for atom in data["atoms"].values())
    assert data["compact_after_seq"] == 4
    points = data["checkpoints"]
    assert [p["last_seq"] for p in points] == [1, 2, 3, 4, 5]
    for mode in ("on", "off"):
        assert points[1][mode]["status"] == points[2][mode]["status"] == "conflict"
        assert points[1][mode]["conflict"]["premise_ids"] == ["p1", "p2"]
        assert points[2][mode]["conflict"]["premise_ids"] == ["p2", "p3"]
        for point in points[3:]:
            active = point[mode]["active_premise_ids"]
            assert [data["premises"][p]["evidence"] for p in active] == [["m1"], ["m3"]]


def test_mt_preserves_public_messages_and_marks_reported_speech():
    assert load_session(DEMOS / "mt.json") == load_session(DEMOS.parent / "mt.json")
    replies = read_json(responses("mt"))
    assert [r["items"][0]["hearsay"] for r in replies] == [False, False, False, False, True]
    data = expected("mt")
    assert data["features"] == ["hearsay"]
    point = data["checkpoints"][-1]
    changed = point["changed_targets"]
    assert [data["atoms"][atom]["subject"] for atom in changed] == ["수빈", "지현", "준호"]
    for atom in changed:
        assert point["on"]["judgments"][atom]["value"] is True
        assert point["off"]["judgments"][atom]["value"] is None
