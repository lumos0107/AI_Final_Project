"""판정과 근거는 방송 대화의 발언을 보고 직접 정했다."""

from contextlib import closing
from copy import deepcopy
from dataclasses import replace

import pytest

from experiments.time_change.demo import CHANGES, example, put, slices, timeline
from src.dialogue.atoms import atom_id
from src.dialogue.db import create_dialogue
from src.reason.ask import judge_all
from src.reason.inputs import build_input

BROADCAST = atom_id("p1", "방송", None)
RECORD = atom_id("p2", "녹음", None)
UNKNOWN = (None, [])
FIRST = ((True, ["m1"]), UNKNOWN)
LIVE = ((True, ["m1"]), (True, ["m1", "m2"]))
STOPPED = ((False, ["m3"]), (False, ["m2", "m3"]))


def check_times(db, changes, expected):
    for seq, ((t, result), want) in enumerate(zip(timeline(db, changes), expected, strict=True), 1):
        assert t == seq
        assert result["status"] == "answered"
        assert result["lean"]["status"] == "passed" and result["lean"]["claims"]
        for mode in ("on", "off"):
            side = result[mode]
            if isinstance(want, list):
                assert side["status"] == "conflict" and not side["judgments"]
                assert side["conflict"]["evidence"] == want
            else:
                assert side["status"] == "normal", (t, side.get("conflict"))
                for key, pair in zip((BROADCAST, RECORD), want, strict=True):
                    answer = side["judgments"][key]
                    assert (answer["value"], answer["evidence"]) == pair, (t, key)
    return result


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "demo", "broadcast")) as conn:
        yield conn


def test_unmarked_ends_in_the_same_conflict_as_main(db):
    put(db, *example())
    clash = ["m1", "m3"]
    last = check_times(db, [], [FIRST, LIVE, clash, clash])
    baseline = judge_all(build_input(db))
    assert baseline["lean"]["status"] == "passed"
    for mode in ("on", "off"):
        assert last[mode] == baseline[mode]


def test_change_switches_both_facts_at_the_boundary(db):
    put(db, *example())
    check_times(db, CHANGES, [FIRST, LIVE, STOPPED, STOPPED])


def test_correction_removes_the_first_claim_even_in_the_past(db):
    messages, reads = example()
    prior = dict(message="m1", sentence_id="m1.s1", quote=messages[0]["text"])
    reads[2]["items"][0]["relation"] = dict(kind="correct", prior=prior)
    put(db, messages, reads)
    assert [tuple(row) for row in db.execute("SELECT * FROM corrections")] == [("m3.s1", "m1.s1")]
    before = (UNKNOWN, UNKNOWN)
    check_times(db, [], [before, before, STOPPED, STOPPED])


def test_unrelated_overlapping_claims_still_conflict(db):
    messages, reads = example()
    # 같은 형식으로 셋째 화자가 자기 방송에 대해 상반된 말을 한다.
    for seq, source in enumerate((0, 2), 5):
        messages.append(dict(messages[source], speaker="눈꽃별"))
        reply = deepcopy(reads[source])
        reply["new_entities"]["targets"] = []
        item = reply["items"][0]
        item["speaker"] = item["source"] = item["results"][0]["subject"] = "p3"
        item["evidence"][0]["message"] = f"m{seq}"
        reads.append(reply)
    put(db, messages, reads)
    check_times(db, CHANGES, [FIRST, LIVE, STOPPED, STOPPED, STOPPED, ["m5", "m6"]])


@pytest.mark.parametrize("marks", [[("m1.s1", "m3.s1")], [("m4.s1", "m1.s1")], CHANGES * 2])
def test_change_needs_two_active_claims_in_order_and_one_end(db, marks):
    put(db, *example())
    with pytest.raises(ValueError):
        list(timeline(db, marks))


def test_start_waits_for_both_the_last_evidence_and_the_finished_sentence(db):
    put(db, *example())
    calc = build_input(db)
    first, rule, _ = calc.premises
    first = replace(first, evidence=("m1", "m3"))
    # m1·m3을 합친 말은 m3부터, 근거는 m2지만 보류가 m4에 풀린 말은 m4부터다.
    calc = replace(calc, premises=(first, rule))
    created = {first.id: 1, rule.id: 4}
    rows = [part.premises for t, part in slices(calc, created, [])]
    assert rows == [(), (), (first,), (first, rule)]
