import pytest
from test_dialogue_replay import contents
from test_sentence_structure import empty_read, entry, put

from src.dialogue.db import InputError
from src.dialogue.edits import apply_user_edit
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader
from src.formula.tree import FormatError


def person(name, *aliases):
    return dict(name=name, aliases=list(aliases), role="human")


def add(db, kind, payload, **kwargs):
    return apply_user_edit(db, entity_kind=kind, operation="add", payload=payload, **kwargs)


def reject(db, reason, kind, op, key, payload, *, evidence=None, error=InputError):
    before = contents(db)
    with pytest.raises(error, match=reason):
        apply_user_edit(
            db, entity_kind=kind, operation=op, entity_id=key, payload=payload, evidence=evidence
        )
    assert contents(db) == before


@pytest.mark.parametrize(
    ("evidence", "reason"),
    [
        ({"message": "m1", "quote": "신청"}, "근거 목록"),
        ([{"message": "m2", "quote": "신청"}], "아직 없는 메시지"),
        ([{"message": "m1", "quote": "취소"}], "인용 위치"),
        ([{"message": "m1", "quote": "신청"}], "인용 위치"),
    ],
)
def test_edit_needs_one_real_quote(db, evidence, reason):
    text = "신청, 지금 신청할게"
    put(db, "가", text, empty_read([entry(1, text)]))
    reject(db, reason, "participant", "rename", "p1", {"name": "나"}, evidence=evidence)


@pytest.mark.parametrize(
    ("kind", "op", "key", "payload", "reason"),
    [
        ("speaker", "add", None, person("나"), "종류와 내용"),
        ("participant", "rename", "p1", None, "종류와 내용"),
        ("participant", "add", None, person("가"), "이미 등록"),
        ("target", "add", None, dict(subject="p9", event=None, predicate="참석"), "ID가 없습니다"),
        ("target", "add", None, dict(subject="p1", event="e9", predicate="참석"), "ID가 없습니다"),
        ("target", "add", "t8", dict(subject="p1", event=None, predicate="신청"), "ID가 순서"),
        ("participant", "rename", "p9", {"name": "다"}, "고칠 ID"),
        ("target", "rename", "t1", {"name": "변경"}, "고칠 이름"),
        ("participant", "rename", "p1", {"name": "나"}, "다른 항목과 겹칩니다"),
        ("participant", "set_aliases", "p1", {"aliases": ["가"]}, "이름·별명"),
        ("participant", "exclude", "p1", {}, "허용하지 않는 고침"),
    ],
)
def test_invalid_edit_rolls_back_every_table(db, kind, op, key, payload, reason):
    add(db, "participant", person("가"))
    add(db, "participant", person("나"))
    add(db, "target", dict(subject="p1", event=None, predicate="참석"))
    reject(db, reason, kind, op, key, payload)


@pytest.mark.parametrize(
    ("payload", "reason"),
    [
        (person("다", "다"), "이름·별명이 겹칩니다"),
        (person("가", "나"), "같은 이름으로 가리킬 수 있는 항목이 여럿"),
    ],
)
def test_ambiguous_person_declaration(db, payload, reason):
    add(db, "participant", person("가"))
    add(db, "participant", person("나"))
    reject(db, reason, "participant", "add", None, payload, error=FormatError)


def test_excluded_fact_cannot_be_duplicated_or_restored_over_another(db):
    fact = dict(name="안내자", aliases=[], event=None, predicate="참석")
    key = add(db, "external", fact)
    apply_user_edit(db, entity_kind="external", operation="exclude", entity_id=key, payload={})
    reject(db, "사용자가 제외한", "external", "add", None, fact, error=FormatError)
    add(db, "external", dict(fact, predicate="발송"))
    reject(db, "같은 이름으로 등록된", "external", "include", key, {})


@pytest.mark.parametrize(
    ("speaker", "role", "text", "reason"),
    [
        (" ", "human", "안녕", "화자 이름과 역할"),
        ("가", "observer", "안녕", "화자 이름과 역할"),
        ("가", "human", "  ", "메시지 원문"),
        ("나", "tool", "안녕", "이미 확인된 참여자와 충돌"),
    ],
)
def test_invalid_message_is_rejected_before_reading(db, speaker, role, text, reason):
    put(db, "가", "나 팀원과 신청할게", empty_read([entry(1, "나 팀원과 신청할게")]))
    add(db, "participant", person("나"), evidence=[dict(message="m1", quote="나 팀원")])
    before = contents(db)
    reader = FakeReader([])
    with pytest.raises(InputError, match=reason):
        append_message(db, speaker, text, role=role, reader=reader)
    assert not reader.requests
    assert contents(db) == before
