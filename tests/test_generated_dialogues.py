"""생성한 대화의 저장·재생 결과와 가능한 모든 배정에서 나온 판정을 비교한다."""

import json
from contextlib import closing
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from dialogue_generators import Turn, dialogues, make_dialogue
from dialogue_samples import calls_through
from hypothesis import example, given, settings
from test_dialogue_replay import contents

from src.dialogue.db import create_dialogue, open_dialogue
from src.dialogue.pipeline import append_dialogue
from src.dialogue.readers import FakeReader
from src.dialogue.replay import rebuild_dialogue, replay_messages
from src.reason.inputs import build_input
from src.reason.judge import judge


def expected_formula(turn, targets):
    """가짜 읽기와 저장된 식을 거치지 않고 발언의 뜻을 식으로 옮긴다."""

    def attends(person):
        return dict(op="atom", id=targets[f"p{person}"])

    speaker = attends(turn.speaker)
    match turn.kind:
        case "yes":
            return speaker
        case "no":
            return dict(op="not", args=[speaker])
        case "if" | "if_not":
            condition = attends(turn.argument)
            if turn.kind == "if_not":
                condition = dict(op="not", args=[condition])
        case "count":
            rule = {
                "from": "targets",
                "predicate": "참석",
                "event": "e1",
                "exclude_subject": f"p{turn.speaker}",
            }
            condition = dict(op="count", rule=rule, cmp="ge", k=turn.argument)
        case "report":
            return attends(turn.argument)
        case "cancel":
            return None
        case _:
            raise AssertionError(turn)
    return dict(op="imp", args=[condition, speaker])


def evaluate(node, values, targets):
    """기대 식에서 한 사건의 참석 원자를 직접 세고 한 배정의 참·거짓을 구한다."""
    match node["op"]:
        case "atom":
            return values[node["id"]]
        case "not":
            return not evaluate(node["args"][0], values, targets)
        case "imp":
            left, right = node["args"]
            return not evaluate(left, values, targets) or evaluate(right, values, targets)
        case "count":
            rule = node["rule"]
            assert (rule["from"], rule["predicate"], rule["event"]) == ("targets", "참석", "e1")
            assert node["cmp"] == "ge"
            count = sum(
                values[key] for person, key in targets.items() if person != rule["exclude_subject"]
            )
            return count >= node["k"]
        case op:
            raise AssertionError(op)


def models(formulas, targets):
    keys = list(targets.values())
    for combination in product((False, True), repeat=len(keys)):
        values = dict(zip(keys, combination, strict=True))
        satisfied = {key for key, formula in formulas.items() if evaluate(formula, values, targets)}
        yield values, satisfied


def check_conditions(answers, goal, keys, possible, supporting):
    # 목표 자신은 조건 후보에서 뺀다. 모순되는 가정으로는 결론을 낼 수 없다.
    expected = {}
    for key in keys - {goal}:
        for value in (True, False):
            given = [v for v in possible if v[key] is value]
            if given and all(v[goal] for v in given):
                atom = dict(op="atom", id=key)
                expected[key, value] = atom if value else dict(op="not", args=[atom])
    assert len(answers) == len(expected)
    for (key, value), formula in expected.items():
        (answer,) = [a for a in answers if a["formula"] == formula]
        proof = [v for v in supporting(answer) if v[key] is value]
        assert proof and all(v[goal] for v in proof)


def check_judgment(calc, mode, active, assignments):
    result = judge(calc, hearsay=mode)
    assert result["hearsay"] == mode and result["active_premise_ids"] == active
    keys = {a.id for a in calc.atoms}

    def satisfying(ids):
        required = set(ids)
        return [values for values, satisfied in assignments if required <= satisfied]

    def supporting(answer):
        ids = answer["premise_ids"]
        assert len(set(ids)) == len(ids) and set(ids) <= set(active)
        # 생성한 발언은 한 메시지에 한 문장이고 사건 채움은 근거에 넣지 않는다.
        assert answer["evidence"] == [mid.split(".")[0] for mid in active if mid in ids]
        return satisfying(ids)

    possible = satisfying(active)
    if not possible:
        assert result["status"] == "conflict" and result["judgments"] == {}
        conflict = result["conflict"]
        assert not supporting(conflict)
        group = set(conflict["premise_ids"])
        for premise in group:
            assert satisfying(group - {premise})
        return

    assert result["status"] == "normal"
    assert result["judgments"].keys() == keys
    for key, answer in result["judgments"].items():
        options = {v[key] for v in possible}
        expected = next(iter(options)) if len(options) == 1 else None
        assert answer["value"] is expected
        if expected is not None:
            proof = supporting(answer)
            assert proof and all(v[key] is expected for v in proof)
            assert not answer.get("conditions")
            continue
        for field, value in (("when_true", True), ("when_false", False)):
            witness = answer[field]
            assert all(type(v) is bool for v in witness.values())
            assert witness in possible and witness[key] is value
        check_conditions(answer["conditions"], key, keys, possible, supporting)


def compare_with_all_assignments(db, size, turns):
    targets = dict(
        db.execute("""SELECT t.subject_id,a.id FROM targets t JOIN atoms a
                              ON (t.subject_id,t.predicate,t.event_id) =
                                 (a.subject_id,a.predicate,a.event_id)""")
    )
    assert set(targets) == {f"p{i}" for i in range(1, size + 1)}
    sentences = {
        row["id"]: row for row in db.execute("SELECT id,status,hearsay,formula FROM sentences")
    }
    formulas = {}
    for seq, turn in enumerate(turns, 2):
        key = f"m{seq}.s1"
        row = sentences[key]
        expected = expected_formula(turn, targets)
        assert row["hearsay"] == (turn.kind == "report")
        if expected is None:
            assert row["status"] == "no_proposition" and row["formula"] is None
            continue
        assert row["status"] == "proposition"
        assert json.loads(row["formula"]) == expected, (key, turn)
        formulas[key] = expected

    calc = build_input(db)
    assert len(calc.atoms) == size and all(a.kind == "target" for a in calc.atoms)
    assert {a.id for a in calc.atoms} == set(targets.values())
    assignments = list(models(formulas, targets))
    cancelled = {turn.argument for turn in turns if turn.kind == "cancel"}
    for mode in ("on", "off"):
        active = [
            f"m{seq}.s1"
            for seq, turn in enumerate(turns, 2)
            if seq not in cancelled
            and turn.kind != "cancel"
            and (mode == "on" or turn.kind != "report")
        ]
        assert set(active) <= formulas.keys()
        check_judgment(calc, mode, active, assignments)


def append_checked(db, messages, replies):
    reader = FakeReader(replies)
    rows = append_dialogue(db, messages, reader=reader)
    reader.finish()
    assert [row["status"] for row in rows] == ["processed"] * len(messages)
    for row in rows:
        assert not row["read"]["holds"] and not row["read"]["processing_notes"]
    return rows


@settings(max_examples=40, deadline=None)
@given(case=dialogues())
@example(case=(2, [Turn(2, "if", 1)], 1))
@example(case=(2, [Turn(2, "count", 1)], 1))
@example(case=(3, [Turn(2, "if", 1), Turn(3, "if", 2), Turn(1, "yes")], 2))
@example(case=(3, [Turn(2, "yes"), Turn(3, "no"), Turn(1, "count", 1)], 3))
@example(case=(2, [Turn(2, "no"), Turn(1, "report", 2), Turn(2, "cancel", 2)], 3))
@example(case=(2, [Turn(2, "no"), Turn(1, "report", 2)], 2))
@example(case=(6, [Turn(i, "if_not", i - 1) for i in range(2, 7)], 1))
@example(
    case=(
        6,
        [Turn(i, "yes") for i in range(2, 7)]
        + [
            Turn(1, "count", 5),
            Turn(2, "cancel", 2),
            Turn(2, "no"),
            Turn(2, "cancel", 9),
            Turn(3, "report", 2),
            Turn(1, "no"),
        ],
        11,
    )
)
def test_generated_dialogue_history_replay_and_judgment(case):
    size, turns, cut = case
    messages, replies = make_dialogue(size, turns)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source, rebuilt = root / "original", root / "rebuilt"
        with closing(create_dialogue(source, "d")) as db:
            rows = append_checked(db, messages, replies)
            expected = contents(db)
            assert len(expected) == 14
            compare_with_all_assignments(db, size, turns)
            with closing(create_dialogue(root / "prefix", "d")) as prefix:
                append_checked(prefix, messages[:cut], replies[:cut])
                calls = calls_through(prefix, cut)
                assert len(calls) == cut
                assert calls == calls_through(db, cut)
            with closing(create_dialogue(root / "replayed", "d")) as replayed:
                assert list(replay_messages(db, replayed, messages)) == rows
                assert contents(replayed) == expected
        rebuild_dialogue(source, rebuilt)
        with closing(open_dialogue(rebuilt, readonly=True)) as copy:
            assert contents(copy) == expected
