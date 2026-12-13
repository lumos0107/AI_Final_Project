import json
from contextlib import closing
from copy import deepcopy

import pytest

from src.dialogue.db import InputError, create_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_message, prepare_context
from src.dialogue.readers import ROOT, FakeReader


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "mt")) as conn:
        yield conn


def test_spoken_name_and_mentioned_name_resolve_to_one_participant(db):
    raw = json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf8"))
    msgs = ["이번 주 금요일 MT 갈 사람?", "수빈이 가면 나도 감", "ㅇㅇ 교수님 안 오시면 ㄱㄱ"]
    reader = FakeReader(raw)
    for speaker, txt in zip(["민수", "지현", "수빈"], msgs, strict=True):
        row = append_message(db, speaker, txt, reader=reader)
        assert not row["read"]["holds"]
    people = db.execute("SELECT id,name,evidence FROM participants ORDER BY rowid").fetchall()
    assert [(r["id"], r["name"]) for r in people] == [
        ("p1", "민수"),
        ("p2", "지현"),
        ("p3", "수빈"),
    ]
    assert json.loads(people[2]["evidence"]) == [dict(message="m2", quote="수빈이", start=0, end=3)]
    assert reader.requests[2].context["message"]["speaker_id"] == "p3"


def test_alias_collision_and_role(db):
    apply_user_edit(
        db,
        entity_kind="participant",
        operation="add",
        payload=dict(name="하늘이", aliases=["하늘"], role="human"),
    )
    with pytest.raises(InputError, match="충돌"):
        prepare_context(db, "하늘", "내용", "tool")
    with pytest.raises(ValueError, match="충돌|등록"):
        apply_user_edit(
            db,
            entity_kind="participant",
            operation="add",
            payload=dict(name="하늘", aliases=[], role="llm"),
        )
    ctx, *_ = prepare_context(db, "하늘이", "내용", "human")
    assert ctx["message"]["speaker_id"] == "p1"


def test_duplicate_local_id_holds_all_ambiguous_declarations(db):
    first = json.loads((ROOT / "fixtures/mt_reads_v1.json").read_text(encoding="utf8"))[0]
    first["new_entities"]["events"].append(deepcopy(first["new_entities"]["events"][0]))
    row = append_message(
        db, "민수", "이번 주 금요일 MT 갈 사람?", reader=FakeReader([first, first])
    )
    assert [h["owner"] for h in row["read"]["holds"]] == [
        "new_entities.events[0]",
        "new_entities.events[1]",
        "new_entities.targets[0]",
    ]
    assert len(row["read"]["items"]) == 1
    assert not db.execute("SELECT id FROM events").fetchall()


def test_predicate_list_includes_stored_atom_and_external(db):
    apply_user_edit(
        db,
        entity_kind="external",
        operation="add",
        payload=dict(name="배송사", aliases=[], predicate="집하", event=None),
    )
    db.execute("INSERT INTO atoms VALUES ('paid','입금됨',NULL,'입금 확인',NULL)")
    ctx, *_ = prepare_context(db, "질문자", "지금 어디까지 됐어?", "human")
    assert ctx["known_predicates"] == sorted(["집하", "입금 확인"])
