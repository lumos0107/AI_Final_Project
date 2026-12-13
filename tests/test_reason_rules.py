"""4단계 규칙: 빠진 문장 거르기, 인원 펼치기, 표 계산, 판정, 충돌, 근거, 조건 찾기."""

import json
import random
import sqlite3
from itertools import product

import pytest

from src.dialogue.db import InputError
from src.dialogue.readers import ROOT
from src.formula.tree import Atom, Count, Operation, evaluate
from src.reason.active import read_premises
from src.reason.inputs import AtomInfo, CalcInput, CalcPremise, build_input, input_to_data
from src.reason.judge import compare_hearsay, find_conditions, judge, judge_formula
from src.reason.tables import LIMIT, Space, TooManyAtoms


def atom(key):
    return Atom(key)


def op(name, *args):
    return Operation(name, tuple(args))


def calc_of(premises, kinds):
    """premises: (식, 근거 메시지들, 전해 들은 말 여부). kinds: 원자 ID → 종류."""
    return CalcInput(
        dialogue_id="d",
        last_seq=len(premises),
        atoms=tuple(AtomInfo(k, k, kind, None, k, None) for k, kind in kinds.items()),
        premises=tuple(
            CalcPremise(f"s{i}", f"문장 {i}", formula, "p1", hearsay, tuple(evidence))
            for i, (formula, evidence, hearsay) in enumerate(premises, 1)
        ),
    )


def random_tree(rng, names, depth):
    if depth == 0 or rng.random() < 0.25:
        return atom(rng.choice(names))
    kind = rng.choice(["not", "and", "or", "imp", "iff", "count"])
    if kind == "count":
        members = rng.sample(names, rng.randint(0, len(names)))
        return Count(tuple(atom(m) for m in members), rng.choice(["ge", "le"]), rng.randint(0, 5))
    size = {"not": 1, "imp": 2, "iff": 2}.get(kind) or rng.randint(2, 3)
    return op(kind, *(random_tree(rng, names, depth - 1) for _ in range(size)))


def test_table_agrees_with_one_assignment_at_a_time():
    rng = random.Random(4)
    names = ["a", "b", "c", "d", "e"]
    space = Space(names)
    for _ in range(300):
        tree = random_tree(rng, names, 3)
        table = space.table(tree)
        assert 0 <= table <= space.full
        for index, bits in enumerate(product([False, True], repeat=len(names))):
            values = dict(zip(names, reversed(bits), strict=True))
            index = sum(values[n] << i for i, n in enumerate(names))
            assert bool(table >> index & 1) == evaluate(tree, values)


def test_space_refuses_more_atoms_than_the_limit():
    Space([f"a{i}" for i in range(LIMIT)])
    with pytest.raises(TooManyAtoms):
        Space([f"a{i}" for i in range(LIMIT + 1)])


def test_judgment_evidence_drops_premises_that_are_not_needed():
    calc = calc_of(
        [
            (op("imp", atom("a"), atom("b")), ["m1"], False),
            (atom("c"), ["m2"], False),
            (atom("a"), ["m3"], False),
            (atom("b"), ["m4"], False),
        ],
        dict(a="target", b="target", c="target", d="target"),
    )
    result = judge(calc)
    assert result["status"] == "normal"
    assert {k: v["value"] for k, v in result["judgments"].items()} == dict(
        a=True, b=True, c=True, d=None
    )
    # 원문 순서로 빼 보므로 뒤에 다시 단정한 m4만 남는다.
    assert result["judgments"]["b"]["evidence"] == ["m4"]
    assert result["judgments"]["a"]["premise_ids"] == ["s3"]
    free = result["judgments"]["d"]
    assert free["conditions"] == [] and free["when_true"]["d"] and not free["when_false"]["d"]
    for model in (free["when_true"], free["when_false"]):
        assert all(evaluate(p.formula, model) for p in calc.premises)


def test_conflict_reports_one_clashing_group_instead_of_judgments():
    calc = calc_of(
        [
            (atom("c"), ["m1"], False),
            (op("imp", atom("a"), atom("b")), ["m2"], False),
            (atom("a"), ["m3"], False),
            (op("not", atom("b")), ["m4"], False),
        ],
        dict(a="target", b="target", c="target"),
    )
    result = judge(calc)
    assert result["status"] == "conflict" and result["judgments"] == {}
    assert result["conflict"] == dict(premise_ids=["s2", "s3", "s4"], evidence=["m2", "m3", "m4"])
    assert find_conditions(calc, atom("c"))["status"] == "conflict"
    assert judge_formula(calc, atom("c"))["status"] == "conflict"


def test_hearsay_off_removes_reported_premises_and_reports_one_sided_conflict():
    calc = calc_of(
        [
            (atom("a"), ["m1"], False),
            (op("not", atom("a")), ["m2"], True),
            (op("imp", atom("a"), atom("b")), ["m3"], False),
        ],
        dict(a="target", b="target"),
    )
    result = compare_hearsay(calc)
    assert result["on"]["status"] == "conflict" and result["off"]["status"] == "normal"
    assert result["off"]["active_premise_ids"] == ["s1", "s3"]
    assert result["state"] == dict(on="conflict", off="normal")
    assert result["changed_targets"] == []
    with pytest.raises(InputError):
        judge(calc, "maybe")


def test_changed_targets_lists_only_targets_whose_value_differs():
    calc = calc_of(
        [
            (op("imp", atom("x"), atom("a")), ["m1"], False),
            (atom("x"), ["m2"], True),
            (atom("b"), ["m3"], False),
        ],
        dict(a="target", b="target", x="external"),
    )
    result = compare_hearsay(calc)
    assert result["changed_targets"] == ["a"] and result["state"] is None
    off = result["off"]["judgments"]
    assert "conditions" not in off["x"]
    assert off["a"]["conditions"] == [
        dict(
            formula={"op": "atom", "id": "x"},
            evidence=["m1"],
            premise_ids=["s1"],
            label="가정할 상황",
        )
    ]


def test_find_conditions_reports_states_and_negative_literals():
    calc = calc_of(
        [
            (op("imp", op("not", atom("a")), atom("b")), ["m1"], False),
            (op("imp", atom("c"), atom("b")), ["m2"], False),
            (atom("d"), ["m3"], False),
            (op("not", atom("e")), ["m4"], False),
        ],
        dict(a="target", b="target", c="target", d="target", e="target", f="target"),
    )
    found = find_conditions(calc, atom("b"))
    assert found["status"] == "found"
    assert [(c["formula"], c["evidence"]) for c in found["conditions"]] == [
        ({"op": "not", "args": [{"op": "atom", "id": "a"}]}, ["m1"]),
        ({"op": "atom", "id": "c"}, ["m2"]),
    ]
    assert find_conditions(calc, atom("d"))["status"] == "already_true"
    assert find_conditions(calc, atom("e"))["status"] == "already_false"
    assert find_conditions(calc, atom("f")) == dict(status="not_found", conditions=[])
    both = find_conditions(calc, op("and", atom("b"), atom("d")))
    assert [c["formula"]["op"] for c in both["conditions"]] == ["not", "atom"]
    with pytest.raises(InputError):
        find_conditions(calc, atom("zz"))


def test_judge_formula_decides_a_compound_goal_with_evidence():
    calc = calc_of(
        [
            (op("or", atom("a"), atom("b")), ["m1"], False),
            (op("not", atom("a")), ["m2"], False),
            (atom("c"), ["m3"], False),
        ],
        dict(a="target", b="target", c="target", d="target"),
    )
    yes = judge_formula(calc, op("and", atom("b"), op("not", atom("a"))))
    assert (yes["status"], yes["value"], yes["evidence"]) == ("normal", True, ["m1", "m2"])
    no = judge_formula(calc, op("iff", atom("a"), atom("c")))
    assert (no["value"], no["evidence"]) == (False, ["m2", "m3"])
    open_goal = judge_formula(calc, op("or", atom("a"), atom("d")))
    assert open_goal["value"] is None
    assert open_goal["when_true"]["d"] and not open_goal["when_false"]["d"]


def count_rule(k, exclude):
    rule = {"from": "targets", "predicate": "신청", "event": None, "exclude_subject": exclude}
    return {"op": "count", "rule": rule, "cmp": "ge", "k": k}


def memory_db(sentences, *, people=3, merges=(), corrections=(), edits=()):
    """검사 트리거 없이 표만 만든 DB. sentences: (id, 메시지, 부모, 대신한 문장, 상태, 식, 전언)."""
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    db.execute("INSERT INTO dialogue_info VALUES (1,'d',3,'r','p',?)", (9,))
    for i in range(1, people + 1):
        db.execute("INSERT INTO participants VALUES (?,?,'[]','human','[]')", (f"p{i}", f"사람{i}"))
        db.execute("INSERT INTO targets VALUES (?,?,'신청',NULL,'[]')", (f"t{i}", f"p{i}"))
        db.execute(
            "INSERT INTO atoms VALUES (?,?,?,'신청',NULL)",
            (f"apply_p{i}", f"사람{i} 신청", f"p{i}"),
        )
    db.execute("INSERT INTO external_facts VALUES ('x1','강사','[]','승인',NULL,'[]')")
    db.execute("INSERT INTO atoms VALUES ('approve_x1','강사 승인','x1','승인',NULL)")
    for seq in range(1, 10):
        db.execute(
            "INSERT INTO messages VALUES (?,?,'사람1','human','원문','p1','processed',NULL,NULL)",
            (f"m{seq}", seq),
        )
    for key, message, parent, replaced, status, formula, hearsay in sentences:
        span = message or f"m{key[1]}"
        db.execute(
            "INSERT INTO sentences VALUES (?,?,?,?,?,'p1',?,?,?,?,'p1',?,NULL,NULL,0,9)",
            (
                key,
                "merge"
                if key in dict(merges)
                else "split"
                if parent
                else "rebuilt"
                if replaced
                else "message",
                message,
                parent,
                replaced,
                json.dumps([dict(message=span, start=int(key[-1]), end=9, quote="원문")]),
                "문장" if formula else None,
                json.dumps(formula) if formula else None,
                int(hearsay),
                status,
            ),
        )
    for merged, parts in merges:
        for position, part in enumerate(parts, 1):
            db.execute("INSERT INTO merge_sources VALUES (?,?,?)", (merged, position, part))
    for later, earlier in corrections:
        db.execute("INSERT INTO corrections VALUES (?,?)", (later, earlier))
    for i, (kind, key, operation) in enumerate(edits, 1):
        db.execute("INSERT INTO user_edits VALUES (?,9,?,?,?,'{}','[]')", (i, kind, key, operation))
    return db


def leaf(i):
    return {"op": "atom", "id": f"apply_p{i}"}


def test_dropped_sentences_and_inherited_hearsay_and_evidence():
    db = memory_db(
        [
            ("m1.s1", "m1", None, None, "split", None, True),
            ("m1.s2", None, "m1.s1", None, "proposition", leaf(1), False),
            ("m1.s3", None, "m1.s1", None, "proposition", leaf(2), False),
            ("m2.s1", "m2", None, None, "split", None, False),
            ("m2.s2", None, "m2.s1", None, "proposition", leaf(1), False),
            ("m3.s1", "m3", None, None, "no_proposition", None, False),
            ("m4.s1", "m4", None, None, "replaced", leaf(3), False),
            ("m5.p1", "m5", None, None, "no_proposition", None, False),
            ("m5.s1", None, None, "m4.s1", "proposition", leaf(3), False),
            ("m6.s1", "m6", None, None, "proposition", leaf(2), False),
            ("m7.s1", "m7", None, None, "held", None, False),
        ],
        merges=[("m5.s1", ["m4.s1", "m5.p1"])],
        corrections=[("m3.s1", "m2.s1"), ("m7.s1", "m6.s1")],
    )
    premises, dropped = read_premises(db)
    assert [(p.id, p.hearsay, p.evidence) for p in premises] == [
        ("m1.s2", True, ("m1",)),  # 부모가 전해 들은 말이면 조각도 그렇다
        ("m1.s3", True, ("m1",)),
        ("m5.s1", False, ("m4", "m5")),  # 자기가 대신한 출처 때문에 빠지지 않는다
    ]
    assert [(d.id, d.reason, d.by) for d in dropped] == [
        ("m2.s2", "dependency", "m2.s1"),  # 부모가 정정됨
        ("m4.s1", "replaced", "m5.s1"),
        ("m6.s1", "corrected", "m7.s1"),
    ]
    calc = build_input(db)
    assert [a.kind for a in calc.atoms] == ["target", "target", "target", "external"]
    assert judge(calc, "off")["active_premise_ids"] == ["m5.s1"]
    data = input_to_data(calc)
    assert data["premises"][2]["evidence"] == ["m4", "m5"] and len(data["dropped"]) == 3


def test_rebuilt_merged_sentence_stays_and_inherits_hearsay_from_its_source():
    # 묶은 문장이 보류였다가 풀리면 다시 만든 문장이 같은 묶음 출처를 물려받는다.
    db = memory_db(
        [
            ("m1.s1", "m1", None, None, "replaced", leaf(1), True),
            ("m2.p1", "m2", None, None, "no_proposition", None, False),
            ("m2.s1", None, None, "m1.s1", "replaced", None, False),
            ("m2.s2", None, None, "m2.s1", "proposition", leaf(1), False),
        ],
        merges=[("m2.s1", ["m1.s1", "m2.p1"]), ("m2.s2", ["m1.s1", "m2.p1"])],
    )
    premises, dropped = read_premises(db)
    assert [(p.id, p.hearsay, p.evidence) for p in premises] == [("m2.s2", True, ("m1", "m2"))]
    assert [(d.id, d.reason, d.by) for d in dropped] == [("m1.s1", "replaced", "m2.s1")]


def test_premises_follow_message_order_not_creation_order():
    db = memory_db(
        [
            ("m3.s1", "m3", None, None, "proposition", leaf(3), False),
            ("m1.s2", "m1", None, None, "proposition", leaf(2), False),
            ("m1.s1", "m1", None, None, "proposition", leaf(1), False),
        ]
    )
    assert [p.id for p in read_premises(db)[0]] == ["m1.s1", "m1.s2", "m3.s1"]


def test_count_rule_expands_with_current_targets_and_respects_exclusions():
    counted = {"op": "imp", "args": [count_rule(2, "p1"), leaf(1)]}
    rows = [
        ("m1.s1", "m1", None, None, "proposition", counted, False),
        ("m2.s1", "m2", None, None, "proposition", leaf(2), False),
        ("m3.s1", "m3", None, None, "proposition", leaf(3), False),
    ]
    calc = build_input(memory_db(rows))
    members = calc.premises[0].formula.args[0]
    assert [a.id for a in members.args] == ["apply_p2", "apply_p3"] and members.k == 2
    assert judge(calc)["judgments"]["apply_p1"]["value"] is True

    # 판정할 대상이 늘면 저장된 식은 그대로이고 셀 사람만 늘어난다.
    wider = build_input(memory_db(rows[:2], people=4))
    assert [a.id for a in wider.premises[0].formula.args[0].args] == [
        "apply_p2",
        "apply_p3",
        "apply_p4",
    ]
    answer = judge(wider)["judgments"]["apply_p1"]
    assert answer["value"] is None
    assert [c["formula"]["id"] for c in answer["conditions"]] == ["apply_p3", "apply_p4"]

    # 사용자가 판정할 대상에서 뺀 것은 세지 않고 판정할 대상으로도 보지 않는다.
    edited = build_input(memory_db(rows, edits=[("target", "t3", "exclude")]))
    assert [a.id for a in edited.premises[0].formula.args[0].args] == ["apply_p2"]
    assert [a.kind for a in edited.atoms] == ["target", "target", "other", "external"]
    assert judge(edited)["judgments"]["apply_p1"]["value"] is None

    with_speaker = {"op": "imp", "args": [count_rule(3, None), leaf(1)]}
    whole = build_input(
        memory_db([("m1.s1", "m1", None, None, "proposition", with_speaker, False)])
    )
    assert len(whole.premises[0].formula.args[0].args) == 3


def test_count_rule_skips_external_fact_even_when_it_is_a_target():
    # 04 문서 3장: 외부 사실(강사)은 판정할 대상으로 넣어도 인원에 세지 않는다.
    rule = {"op": "imp", "args": [count_rule(1, "p1"), leaf(1)]}
    db = memory_db([("m1.s1", "m1", None, None, "proposition", rule, False)])
    db.execute("INSERT INTO targets VALUES ('t9','x1','신청',NULL,'[]')")
    db.execute("INSERT INTO atoms VALUES ('apply_x1','강사 신청','x1','신청',NULL)")
    calc = build_input(db)
    members = calc.premises[0].formula.args[0]
    assert [a.id for a in members.args] == ["apply_p2", "apply_p3"]
    assert judge(calc)["judgments"]["apply_p1"]["value"] is None


def test_command_prints_judgment_input_and_condition(tmp_path, capsys):
    from contextlib import closing

    from test_stage_two_demos import demo_input

    from src.dialogue.db import create_dialogue
    from src.dialogue.pipeline import append_message
    from src.reason.__main__ import main

    path = tmp_path / "mt.sqlite"
    with closing(create_dialogue(path, "mt")) as db:
        messages, reader = demo_input("mt")
        for message in messages:
            append_message(db, **message, reader=reader)
    assert main([str(path)]) == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["on"]["status"] == "normal" and len(shown["changed_targets"]) == 3
    assert main([str(path), "--input"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [p["id"] for p in data["premises"]] == ["m2.s1", "m3.s1", "m4.s1", "m5.s1"]
    junho = data["atoms"][-1]["id"]
    assert main([str(path), "--condition", junho, "--hearsay", "off"]) == 0
    found = json.loads(capsys.readouterr().out)
    assert found["status"] == "found" and [c.get("label") for c in found["conditions"]] == [
        None,
        "가정할 상황",
    ]
    assert main([str(path), "--condition", "none"]) == 2
    assert "없는 원자" in capsys.readouterr().err
    assert main([str(tmp_path / "missing.sqlite")]) == 2


def test_command_writes_utf8_on_cp949_streams(tmp_path):
    import os
    import subprocess
    import sys
    from contextlib import closing
    from pathlib import Path

    from test_stage_two_demos import demo_input

    from src.dialogue.db import create_dialogue
    from src.dialogue.pipeline import append_message

    path = tmp_path / "mt.sqlite"
    with closing(create_dialogue(path, "mt😢")) as db:
        messages, reader = demo_input("mt")
        for message in messages:
            append_message(db, **message, reader=reader)
    result = subprocess.run(
        [sys.executable, "-m", "src.reason", str(path), "--input"],
        capture_output=True,
        cwd=Path(__file__).parents[1],
        env={**os.environ, "PYTHONIOENCODING": "cp949"},
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert "😢" in result.stdout.decode("utf-8")


def test_condition_is_one_atom_and_two_atom_answers_are_not_searched():
    # 04 문서 12장 마 5): 조건은 길이 1. 두 원자가 함께 있어야 하면 "찾지 못함".
    calc = calc_of(
        [
            (op("imp", op("and", atom("a"), atom("x")), atom("b")), ["m1"], False),
            (op("imp", atom("c"), atom("a")), ["m2"], False),
        ],
        dict(a="target", b="target", c="target", x="external"),
    )
    assert find_conditions(calc, atom("b")) == dict(status="not_found", conditions=[])
    assert find_conditions(calc, atom("a"))["conditions"][0]["formula"] == {"op": "atom", "id": "c"}


def test_condition_search_on_conflict_gives_the_clashing_premises():
    # 판정과 같은 충돌 근거를 조건 찾기도 준다.
    rows = [
        ("m1.s1", "m1", None, None, "proposition", leaf(1), False),
        ("m2.s1", "m2", None, None, "proposition", {"op": "not", "args": [leaf(1)]}, False),
    ]
    calc = build_input(memory_db(rows))
    found = find_conditions(calc, Atom("apply_p2"))
    assert found["status"] == "conflict" and found["conditions"] == []
    assert found["conflict"] == judge(calc)["conflict"]
    assert found["conflict"] == {"premise_ids": ["m1.s1", "m2.s1"], "evidence": ["m1", "m2"]}
