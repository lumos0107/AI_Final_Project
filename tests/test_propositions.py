import json
import operator
from copy import deepcopy

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st
from test_sentence_structure import anchor, empty_read, entry, put
from test_simple_sentences import FORMS, NAMES

from src.dialogue.propositions import CannotForm, compile_item
from src.dialogue.sentences import simple_sentence
from src.dialogue.stored_tree import inspect_formula
from src.formula.tree import evaluate, parse_tree


def atom(key):
    return {"op": "atom", "id": key}


def op(name, *args):
    return {"op": name, "args": list(args)}


M, J, S, H, X, Y = [
    atom("dlg_" + key + "_attend_e1") for key in ("p1", "p2", "p3", "p4", "x1", "p6")
]
LIMIT = FORMS[14]["conditions"][0]
FEE = atom("dlg_none_ued9a8cebb9842031ec9db8eb8bb92032eba78c20ec9b9020ec9db4ed9598_e1")
RULE = {"from": "targets", "predicate": "참석", "event": "e1", "exclude_subject": "p1"}


@pytest.mark.parametrize(
    "item,want",
    list(
        zip(
            FORMS,
            [
                op("imp", S, J),
                op("imp", J, S),
                op("iff", S, J),
                op("imp", op("and", J, S), H),
                op("imp", op("or", J, S), H),
                op("imp", op("not", X), S),
                op("imp", X, op("not", S)),
                op("imp", op("not", Y), op("not", S)),
                S,
                op("not", X),
                S,
                S,
                S,
                op("imp", dict(op="count", cmp="ge", k=3, rule=RULE), M),
                op("imp", FEE, M),
                FEE,
                op(
                    "imp",
                    atom("dlg_none_uec9e85eab88820ed9995ec9db8_none"),
                    atom("dlg_p8_ship_none"),
                ),
            ],
            strict=True,
        )
    ),
)
def test_read_form_to_tree(item, want):
    tree, _ = compile_item(item, {("e1", "회비", "per_person"): {("le", 20000): LIMIT}}, NAMES)
    assert tree == want


@pytest.mark.parametrize(
    "cmp,k,normalized,bound",
    [("gt", 2, "ge", 3), ("lt", 2, "le", 1), ("le", 0, "le", 0), ("lt", 0, "ge", 0)],
)
def test_count_including_speaker(cmp, k, normalized, bound):
    item = deepcopy(FORMS[13])
    item["conditions"][0].update(include_speaker=True, cmp=cmp, k=k)
    node = dict(op="count", rule=dict(RULE, exclude_subject=None), cmp=normalized, k=bound)
    if cmp == "lt" and k == 0:
        node = op("not", node)
    assert compile_item(item, {}, NAMES)[0] == op("imp", node, M)


@settings(max_examples=100, deadline=None)
@given(
    votes=st.lists(st.booleans(), max_size=12),
    comparison=st.sampled_from(("lt", "le", "gt", "ge")),
    k=st.integers(0, 13) | st.integers(min_value=0),
    include=st.booleans(),
)
@example(votes=[], comparison="lt", k=0, include=True)
@example(votes=[True], comparison="gt", k=0, include=False)
@example(votes=[True, True], comparison="lt", k=2, include=True)
@example(votes=[True, False, True], comparison="gt", k=2, include=True)
def test_compiled_count_preserves_threshold(votes, comparison, k, include):
    item = deepcopy(FORMS[13])
    item["conditions"][0].update(cmp=comparison, k=k, include_speaker=include)
    tree, _ = compile_item(item, {}, NAMES)
    condition = tree["args"][0]
    atoms, (rule,) = inspect_formula(condition)
    assert not atoms
    assert rule == {**RULE, "exclude_subject": None if include else item["speaker"]}

    values = {f"p{i}": vote for i, vote in enumerate(votes, 1)}
    count = condition if condition["op"] == "count" else condition["args"][0]
    del count["rule"]
    count["args"] = [atom(person) for person in values if person != rule["exclude_subject"]]
    present = sum(vote for person, vote in values.items() if include or person != item["speaker"])
    compare = {"lt": operator.lt, "le": operator.le, "gt": operator.gt, "ge": operator.ge}
    assert evaluate(parse_tree(condition), values) is compare[comparison](present, k)


def test_count_scope_must_be_unambiguous():
    item = deepcopy(FORMS[13])
    item["results"].append(dict(item["results"][0], predicate="신청"))
    with pytest.raises(CannotForm):
        compile_item(item, {}, NAMES)


def test_distinct_events_and_conditional_answer():
    item = deepcopy(FORMS[5])
    item["results"][0]["event"] = "e2"
    assert (
        simple_sentence(item, dict(NAMES, e2="강연"))
        == "교수가 MT에 참석 안 하면 수빈이 강연에 참석한다."
    )
    item["evidence"][0]["quote"] = "그럼 갈게"
    item["fills"] = [
        dict(field="content", **{"from": {"message": "m1", "quote": "교수님 안 오시면 갈래?"}})
    ]
    assert compile_item(item, {}, NAMES)[0] == op("imp", op("not", X), atom("dlg_p3_attend_e2"))


def value_item(seq, text):
    item = entry(seq, text)
    item.update(hearsay=True, source="unknown", results=[dict(FORMS[15]["results"][0], event=None)])
    return item


def limit_item(seq, text, **changes):
    item = entry(seq, text)
    item.update(
        conditions=[dict(LIMIT, event=None, **changes)], condition_kind="if", condition_join="all"
    )
    return item


def test_value_before_multiple_limits_and_later_limit(db):
    put(db, "유진", "금액", empty_read([value_item(1, "금액")]))
    assert db.execute("SELECT status,formula FROM sentences").fetchone()[:] == ("held", None)
    put(db, "유진", "총액", empty_read([limit_item(2, "총액", basis="total")]))
    put(db, "유진", "재료비", empty_read([limit_item(3, "재료비", amount="재료비")]))
    assert db.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "held"
    put(
        db,
        "유진",
        "상한과 하한",
        empty_read([limit_item(4, "상한"), limit_item(4, "하한", cmp="gt")]),
    )
    rows = db.execute(
        "SELECT replaced_id,formula,hearsay,spans FROM sentences WHERE replaced_id IS NOT NULL"
    ).fetchall()
    assert len(rows) == 1
    old, raw, heard, spans = rows[0]
    gt = atom("dlg_none_ued9a8cebb9842031ec9db8eb8bb92032eba78c20ec9b9020ecb488eab3bc_none")
    le = atom("dlg_none_ued9a8cebb9842031ec9db8eb8bb92032eba78c20ec9b9020ec9db4ed9598_none")
    assert (old, json.loads(raw), heard, json.loads(spans)[0]["message"]) == (
        "m1.s1",
        op("and", op("not", gt), le),
        1,
        "m1",
    )
    later = limit_item(5, "다른 상한", threshold_won=18000)
    put(db, "유진", "다른 상한", empty_read([later]))
    assert (
        db.execute("SELECT formula FROM sentences WHERE replaced_id='m1.s1'").fetchone()[0] == raw
    )
    new_atom = db.execute(
        "SELECT id FROM atoms WHERE predicate='회비 1인당 18,000원 이하'"
    ).fetchone()[0]
    values = db.execute(
        """
        SELECT s.id,s.formula,s.spans,s.hearsay,s.created_seq FROM sentences s
        JOIN sentence_atoms a ON a.sentence_id=s.id
        WHERE s.message_id='m1' AND s.status='proposition' AND a.atom_id=?""",
        (new_atom,),
    ).fetchall()
    assert len(values) == 1
    key, formula, spans, heard, created = values[0]
    assert (json.loads(spans)[0]["message"], heard, created) == ("m1", 1, 5)
    assert atom(new_atom) in json.loads(formula)["args"]
    put(db, "유진", "같은 상한", empty_read([limit_item(6, "같은 상한", threshold_won=18000)]))
    assert not db.execute("SELECT 1 FROM sentences WHERE replaced_id=?", (key,)).fetchone()


def test_value_and_limit_in_same_message(db):
    put(db, "유진", "금액과 기준", empty_read([value_item(1, "금액"), limit_item(1, "기준")]))
    assert db.execute("SELECT status,formula FROM sentences WHERE id='m1.s1'").fetchone()[:] == (
        "proposition",
        json.dumps(
            atom("dlg_none_ued9a8cebb9842031ec9db8eb8bb92032eba78c20ec9b9020ec9db4ed9598_none"),
            sort_keys=True,
            separators=(",", ":"),
        ),
    )


def test_new_limit_cannot_restore_a_corrected_amount(db):
    put(db, "화자", "기준", empty_read([limit_item(1, "기준")]))
    put(db, "화자", "금액", empty_read([value_item(2, "금액")]))
    cancel = entry(3, "아까 금액 취소")
    cancel.update(
        kind="no_proposition",
        reason="cancellation",
        results=[],
        result_join=None,
        relation=dict(kind="correct", prior=anchor(2, "금액")),
    )
    put(db, "화자", "아까 금액 취소", empty_read([cancel]))
    put(db, "화자", "새 기준", empty_read([limit_item(4, "새 기준", threshold_won=18000)]))
    assert db.execute("SELECT * FROM corrections").fetchone()[:] == ("m3.s1", "m2.s1")
    assert not db.execute("SELECT 1 FROM sentences WHERE replaced_id='m2.s1'").fetchone()


def test_value_from_another_event_waits(db):
    a = value_item(1, "휴가")
    r = empty_read([a])
    a["results"][0]["event"] = "@e1"
    r["new_entities"]["events"] = [dict(ref="@e1", name="휴가", evidence=a["evidence"])]
    put(db, "유진", "휴가", r)
    put(db, "유진", "기준", empty_read([limit_item(2, "기준")]))
    assert db.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "held"


@pytest.mark.parametrize(
    "kind,join,outer", [("only_if", "all", "and"), ("iff", "all", "and"), ("if", "any", "or")]
)
def test_grouped_results_keep_their_scope(kind, join, outer):
    item = deepcopy(FORMS[0])
    item.update(condition_kind=kind, result_join=join)
    item["results"].append(dict(item["results"][0], subject="p4", negation="못"))
    result = op(outer, J, op("not", H))
    want = (
        op("imp", result, S)
        if kind == "only_if"
        else op("iff" if kind == "iff" else "imp", S, result)
    )
    assert compile_item(item, {}, NAMES)[0] == want


def test_unusable_limit_cannot_release_a_value(db):
    value = value_item(1, "금액")
    put(db, "유진", "금액", empty_read([value]))
    candidate = limit_item(2, "회비 기준")
    candidate["conditions"].append(dict(kind="count", k=2, cmp="ge", include_speaker=True))
    candidate["results"] = [dict(candidate["results"][0], subject=None)]
    put(db, "유진", "회비 기준", empty_read([candidate]))
    assert [r[0] for r in db.execute("SELECT status FROM sentences ORDER BY rowid")] == [
        "held",
        "held",
    ]
    assert db.execute("SELECT count(*) FROM atoms").fetchone()[0] == 0
