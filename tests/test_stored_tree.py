from contextlib import closing

import pytest

from src.dialogue.atoms import atom_id
from src.dialogue.db import create_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.stored_tree import inspect_formula
from src.formula.tree import FormatError, parse_tree

RULE = {"from": "targets", "predicate": "참석", "event": "e1", "exclude_subject": "p1"}
COUNT = dict(op="count", rule=RULE, cmp="le", k=3)


def test_stored_and_expanded_counts_have_distinct_shapes():
    leaf = dict(op="atom", id="answer")
    assert inspect_formula(dict(op="imp", args=[COUNT, leaf])) == ({"answer"}, [RULE])
    with pytest.raises(FormatError):
        parse_tree(COUNT)
    with pytest.raises(FormatError):
        inspect_formula(dict(op="count", args=[leaf], cmp="ge", k=1))


@pytest.mark.parametrize(
    "bad",
    [
        dict(k=True),
        dict(k=-1),
        dict(args=[]),
        dict(cmp="gt"),
        dict(rule=dict(RULE, exclude_subject="x1")),
    ],
)
def test_invalid_count_shape(bad):
    with pytest.raises(FormatError):
        inspect_formula(dict(COUNT, **bad))


def test_general_predicate_tokens_and_free_text_names():
    assert atom_id("p1", "참석", "e1") == "dlg_p1_attend_e1"
    assert atom_id("p1", "신청", "e1") == "dlg_p1_apply_e1"
    for word in ("답변에 표를 넣다", "attend", "id", "if", "rfl", "새 서술"):
        assert atom_id("p2", word, None) == "dlg_p2_u" + word.encode().hex() + "_none"


def test_external_and_distinct_target_get_atoms_immediately(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as db:
        subject = apply_user_edit(
            db,
            entity_kind="external",
            operation="add",
            payload=dict(name="교수", aliases=[], predicate="참석", event=None),
        )
        with pytest.raises(FormatError, match="같은 외부 사실"):
            apply_user_edit(
                db,
                entity_kind="target",
                operation="add",
                payload=dict(subject=subject, predicate="참석", event=None),
            )
        apply_user_edit(
            db,
            entity_kind="target",
            operation="add",
            payload=dict(subject=subject, predicate="신청", event=None),
        )
        assert [tuple(row) for row in db.execute("SELECT id,label FROM atoms ORDER BY id")] == [
            ("dlg_x1_apply_none", "교수가 신청한다."),
            ("dlg_x1_attend_none", "교수가 참석한다."),
        ]
