import pytest
from test_sentence_structure import empty_read, entry, put

from src.dialogue.measures import magnitude
from src.dialogue.propositions import compile_item
from src.dialogue.stored_tree import inspect_formula
from src.formula.tree import Atom, evaluate
from src.reason.inputs import build_input, expand
from src.reason.lean import Claim, check, lean_command


@pytest.mark.parametrize(
    "dimension,unit,value,cmp,bound,truth",
    [
        ("weekday", "요일", "금요일", "lt", "토요일", True),
        ("date", "일", "2028-02-29", "lt", "2028-02-29", False),
        ("time", "시각", "19:00", "ge", "19:00", True),
        ("quantity", "개", "2", "ge", "3", False),
    ],
)
def test_late_limit(db, dimension, unit, value, cmp, bound, truth):
    fields = dict(event=None, metric="예약", dimension=dimension, unit=unit)
    first = entry(1, "값")
    first["results"] = [dict(fields, kind="measure_value", value=value)]
    put(db, "가람", "값", empty_read([first]))
    assert db.execute("SELECT waiting_for_limit FROM sentences").fetchone()[0] == 1
    second = entry(2, "조건")
    second.update(
        conditions=[dict(fields, kind="measure_limit", cmp=cmp, value=bound)],
        condition_kind="if",
        condition_join="all",
    )
    put(db, "가람", "조건", empty_read([second]))
    calc = build_input(db)
    assert len(calc.premises) == 2
    leaf = next(a.id for a in calc.atoms if bound in a.label)
    assert any(
        evaluate(p.formula, {leaf: truth}) for p in calc.premises if p.sentence.endswith("이다.")
    )
    assert any(
        not evaluate(p.formula, {leaf: not truth})
        for p in calc.premises
        if p.sentence.endswith("이다.")
    )


@pytest.mark.parametrize("k,expected", [("all", False), ("some", True)])
def test_growing_group(k, expected):
    item = entry(
        1, "다 가면 나도 갈게" if k == "all" else "누구 한 명이라도 가면 갈게", predicate="참석"
    )
    item.update(
        conditions=[dict(kind="count", k=k, cmp="ge", include_speaker=False)],
        condition_kind="if",
        condition_join="all",
    )
    tree, _ = compile_item(item, {}, {})
    inspect_formula(tree)
    node = tree["args"][0]
    people = {"p1", "p2", "p3"}
    targets = [("p1", "참석", None, "me"), ("p2", "참석", None, "a")]
    assert evaluate(expand(node, targets, people), {"a": True})
    targets.extend(
        [("p3", "참석", None, "b"), ("x1", "참석", None, "x"), ("p2", "참석", "e1", "other")]
    )
    assert evaluate(expand(node, targets, people), {"a": True, "b": False}) is expected


@pytest.mark.parametrize(
    "dimension,unit,value",
    [
        ("date", "일", "2027-02-29"),
        ("time", "시각", "24:00"),
        ("time", "시각", "12:60"),
        ("weekday", "요일", "내일"),
        ("quantity", "개", "-1"),
        ("date", "개", "2026-12-20"),
    ],
)
def test_invalid_measure(dimension, unit, value):
    with pytest.raises(ValueError):
        magnitude(dict(kind="measure_value", dimension=dimension, unit=unit, value=value))


def test_units_and_items_do_not_mix(db):
    first = entry(1, "사과 3개 이상이면 신청")
    fields = dict(event=None, metric="사과", dimension="quantity", unit="개", value="3")
    first.update(
        conditions=[dict(fields, kind="measure_limit", cmp="ge")],
        condition_kind="if",
        condition_join="all",
    )
    put(db, "가람", first["evidence"][0]["quote"], empty_read([first]))
    for seq, (metric, unit) in enumerate([("사과", "상자"), ("배", "개"), ("사과", "개")], 2):
        text = f"{metric} 3{unit}"
        item = entry(seq, text)
        item["results"] = [dict(fields, kind="measure_value", metric=metric, unit=unit)]
        put(db, "가람", text, empty_read([item]))
    assert [p.id for p in build_input(db).premises] == ["m1.s1", "m4.s1"]


def add_attendance(db, seq, name, text, k=None):
    item = entry(seq, text, speaker=f"p{seq}", predicate="참석")
    if k:
        item.update(
            conditions=[dict(kind="count", k=k, cmp="ge", include_speaker=False)],
            condition_kind="if",
            condition_join="all",
        )
    read = empty_read([item])
    read["new_entities"]["targets"] = [
        dict(
            ref="@t1",
            subject=item["speaker"],
            predicate="참석",
            event=None,
            evidence=item["evidence"],
        )
    ]
    put(db, name, text, read)


def test_empty_all_reopens_when_another_target_appears(db):
    add_attendance(db, 1, "가람", "다 가면 나도 갈게", "all")
    calc = build_input(db)
    assert not calc.premises and calc.dropped[0].reason == "empty_scope"
    add_attendance(db, 2, "나래", "나도 갈게")
    calc = build_input(db)
    assert not calc.dropped and calc.premises[0].formula.args[0].k == 1
    add_attendance(db, 3, "다솜", "갈게")
    assert build_input(db).premises[0].formula.args[0].k == 2


def test_quantifiers_and_time_reach_lean(db):
    if lean_command() is None:
        pytest.skip("lean 명령이 없습니다")
    add_attendance(db, 1, "가람", "다 가면 나도 갈게", "all")
    add_attendance(db, 2, "나래", "누구 한 명이라도 가면 갈게", "some")
    add_attendance(db, 3, "다솜", "갈게")
    fields = dict(event=None, metric="시작", dimension="time", unit="시각", value="19:00")
    item = entry(4, "저녁 7시 이후면 신청", speaker="p1")
    item.update(
        conditions=[dict(fields, kind="measure_limit", cmp="ge")],
        condition_kind="if",
        condition_join="all",
    )
    put(db, "가람", "저녁 7시 이후면 신청", empty_read([item]))
    item = entry(5, "저녁 7시 시작", speaker="p1")
    item["results"] = [dict(fields, kind="measure_value")]
    put(db, "가람", "저녁 7시 시작", empty_read([item]))
    calc = build_input(db)
    premises = tuple(p.formula for p in calc.premises)
    assert len(premises) == 5
    goals = [Atom(a.id) for a in calc.atoms if a.subject == "p1"]
    assert len(goals) == 2
    outcomes, _ = check(
        [Claim(f"goal{i}", "follows", premises, goal=goal) for i, goal in enumerate(goals)]
    )
    assert [o.status for o in outcomes] == ["proved", "proved"]


@pytest.mark.parametrize(
    "k,negated,expected",
    [
        ("all", False, [False, False, True]),
        ("some", False, [False, True, True]),
        ("all", True, [True, True, False]),
        ("some", True, [True, False, False]),
    ],
)
def test_quantified_statement(db, k, negated, expected):
    add_attendance(db, 1, "가람", "갈게")
    add_attendance(db, 2, "나래", "나도 갈게")
    text = {
        ("all", False): "다 가",
        ("some", False): "누군가 가",
        ("all", True): "모두 가는 것은 아니야",
        ("some", True): "아무도 안 가",
    }[k, negated]
    item = entry(3, text)
    item["results"] = [
        dict(
            kind="quantified",
            k=k,
            include_speaker=True,
            negated=negated,
            predicate="참석",
            event=None,
        )
    ]
    put(db, "가람", text, empty_read([item]))
    calc = build_input(db)
    a, b = [a.id for a in calc.atoms]
    tree = calc.premises[-1].formula
    assert [
        evaluate(tree, {a: x, b: y}) for x, y in [(False, False), (True, False), (True, True)]
    ] == expected
