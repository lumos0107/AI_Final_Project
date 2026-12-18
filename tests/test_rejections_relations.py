import json
from copy import deepcopy

import pytest
from test_propositions import limit_item, value_item
from test_sentence_structure import anchor, change, conditional, empty_read, entry, put

from src.dialogue.edits import apply_user_edit


def check_note(db, read, prior, reason, path="revisions[0]"):
    assert read["processing_notes"] == [dict(path=path, prior=prior, reason=reason)]
    final = db.execute("SELECT final_read FROM llm_calls ORDER BY rowid DESC LIMIT 1").fetchone()
    assert json.loads(final[0])["processing_notes"] == read["processing_notes"]
    assert not db.execute("SELECT 1 FROM sentences WHERE replaced_id=?", (prior,)).fetchone()
    assert not db.execute(
        "SELECT 1 FROM corrections WHERE earlier_sentence_id=?", (prior,)
    ).fetchone()


@pytest.mark.parametrize("hearsay", [False, True])
def test_alternative_results_do_not_authorize_correction(db, hearsay):
    first = entry(1, "신청하거나 참석할 거래" if hearsay else "신청할게")
    second = entry(2, "신청하거나 참석할게", speaker="p2" if hearsay else "p1")
    first.update(hearsay=hearsay, source="unknown" if hearsay else "p1")
    if hearsay:
        first["results"].append(dict(first["results"][0], subject="p2", predicate="참석"))
        first["result_join"] = "any"
        apply_user_edit(
            db,
            entity_kind="participant",
            operation="add",
            payload=dict(name="가", aliases=[], role="human"),
        )
        apply_user_edit(
            db,
            entity_kind="participant",
            operation="add",
            payload=dict(name="나", aliases=[], role="human"),
        )
        reason = "같은 화자 또는 전언의 당사자가 아닙니다"
    else:
        second["results"].append(dict(second["results"][0], predicate="참석"))
        second["result_join"] = "any"
        reason = "앞말을 분명히 거두는 표현이 없습니다"
    old = first["evidence"][0]["quote"]
    put(db, "가", old, empty_read([first]))
    second["relation"] = dict(kind="correct", prior=anchor(1, old))
    read = put(db, "나" if hearsay else "가", "신청하거나 참석할게", empty_read([second]))
    check_note(db, read, "m1.s1", reason, "items[0].relation")


@pytest.mark.parametrize(
    ("problem", "reason"),
    [
        ("held", "새 칸으로 단순 문장을 만들 수 없습니다"),
        ("quote", "변경 제안이 앞 문장의 원문 범위를 벗어났습니다"),
        ("added", "보류 당시 이미 정해진 칸이 달라졌습니다"),
        ("kind", "보류 당시 이미 정해진 칸이 달라졌습니다"),
        ("amount", "보류 당시 이미 정해진 칸이 달라졌습니다"),
        ("split", "현재 조각을 하나로 정할 수 없습니다"),
    ],
)
def test_release_cannot_change_original_or_use_an_ambiguous_source(db, problem, reason):
    old, new = "신청한대", "신청한 건 나야"
    first = conditional(1, old) if problem == "kind" else entry(1, old)
    first.update(kind="held", reason="주체 미정")
    first["results"][0]["subject"] = None
    put(db, "가", "아마 " + old, empty_read([first]))
    replacement = conditional(2, new) if problem in ("added", "kind") else entry(2, new)
    current = []
    if problem == "held":
        replacement.update(kind="held", reason="아직 미정")
    elif problem == "kind":
        replacement["condition_kind"] = "only_if"
    elif problem == "amount":
        replacement["results"] = value_item(2, new)["results"]
    elif problem == "split":
        item = entry(2, new)
        item["results"].append(dict(item["results"][0], predicate="참석"))
        current.append(item)
    revision = change("release_hold", old, new, replacement)
    if problem == "quote":
        revision["replacement"]["evidence"][0]["quote"] = "아마 " + old
    read = put(db, "가", new, empty_read(current, [revision]))
    check_note(db, read, "m1.s1", reason)
    assert db.execute("SELECT status FROM sentences WHERE id='m1.s1'").fetchone()[0] == "held"
    if problem == "split":
        assert (
            db.execute("SELECT count(*) FROM sentences WHERE status='proposition'").fetchone()[0]
            == 2
        )
    else:
        assert not db.execute("SELECT 1 FROM atoms").fetchone()


def test_retarget_cannot_add_a_result_to_a_filled_sentence(db):
    put(db, "가", "신청", empty_read([entry(1, "신청")]))
    old, new = "나도", "발송도 할게"
    prior = entry(2, old)
    prior["fills"] = [{"field": "content", "from": anchor(1, "신청")}]
    put(db, "가", old, empty_read([prior]))
    replacement = deepcopy(prior)
    replacement["results"].append(dict(replacement["results"][0], predicate="발송"))
    rev = change("retarget", old, new, replacement, seq=3, prior_seq=2)
    read = put(db, "가", new, empty_read(revisions=[rev]))
    check_note(db, read, "m2.s1", "앞 채움 대상의 변경이 아닙니다")
    assert [tuple(r) for r in db.execute("SELECT * FROM fills")] == [("m2.s1", "m1.s1", "content")]
    assert [r[0] for r in db.execute("SELECT predicate FROM atoms")] == ["신청"]


@pytest.mark.parametrize("problem", ["unresolved", "changed", "remainder"])
def test_merge_preserves_both_fragments(db, problem):
    old, new = "갈게", "신청하면"
    prior = entry(1, old, predicate="참석")
    combined = conditional(2, new)
    current = dict(combined, kind="held", reason="결과 없음", results=[], result_join=None)
    reason = "결과 없는 조건 조각과 결과 발언 한 쌍이 아닙니다"
    if problem == "unresolved":
        prior.update(kind="held", reason="참석 대상 미정")
    elif problem == "changed":
        combined["results"][0]["negation"] = "안"
    else:
        combined["conditions"] = [dict(current["conditions"][0], predicate="발송")]
        reason = "현재 발언이 묶음에서 앞 칸을 뺀 나머지와 다릅니다"
    put(db, "가", old, empty_read([prior]))
    before = list(db.execute("SELECT * FROM atoms"))
    read = put(db, "가", new, empty_read([current], [change("merge", old, new, combined)]))
    check_note(db, read, "m1.s1", reason)
    assert not db.execute("SELECT 1 FROM merge_sources").fetchone()
    assert list(db.execute("SELECT * FROM atoms")) == before
    row = db.execute("SELECT status,hold_reason FROM sentences WHERE created_seq=2").fetchone()
    assert tuple(row) == ("held", "묶음을 확인할 수 없는 조각")


def test_unusable_limit_cannot_supply_a_second_amount(db):
    old, new = "참가비가 낮으면 재료비는 만 원", "참가비는 만 원"
    first = limit_item(1, old)
    first["results"] = [dict(value_item(1, old)["results"][0], amount="재료비")]
    put(db, "가", old, empty_read([first]))
    value = value_item(2, new)
    rev = change("release_hold", old, new, entry(2, new))
    read = put(db, "가", new, empty_read([value], [rev]))
    check_note(db, read, "m1.s1", "비교 기준을 기다리는 금액은 저장한 칸으로 다시 계산합니다")
    held = db.execute("SELECT status,hold_reason FROM sentences ORDER BY rowid")
    assert [tuple(r) for r in held] == [("held", "비교할 금액 기준이 없습니다")] * 2
    assert not db.execute("SELECT 1 FROM atoms").fetchone()


def test_later_speaker_cannot_undo_a_correction_by_the_original_source(db):
    text = "안내자가 신청한대"
    item = entry(1, text)
    item.update(hearsay=True, source="@x1")
    item["results"][0]["subject"] = "@x1"
    first = empty_read([item])
    first["new_entities"]["external"] = [
        dict(
            ref="@x1",
            name="안내자",
            aliases=[],
            event=None,
            predicate="신청",
            evidence=item["evidence"],
        )
    ]
    put(db, "가", text, first)
    correction = entry(2, "아니, 취소", speaker="p2")
    correction["relation"] = dict(kind="correct", prior=anchor(1, text))
    put(db, "안내자", "아니, 취소", empty_read([correction]))
    apply_user_edit(db, entity_kind="event", operation="add", payload=dict(name="모임"))
    other = entry(3, "취소할게", speaker="p3")
    other["relation"] = dict(kind="correct", prior=anchor(1, text))
    read = put(db, "나", "취소할게", empty_read([other]))
    assert read["processing_notes"] == [
        dict(
            path="items[0].relation",
            prior="m1.s1",
            reason="같은 화자 또는 전언의 당사자가 아닙니다",
        )
    ]
    assert [tuple(r) for r in db.execute("SELECT * FROM corrections")] == [("m2.s1", "m1.s1")]


def test_rebuilt_amount_keeps_both_sources_of_the_held_merge(db):
    old, new = "참가비가 이만 원이래", "신청하면"
    value = value_item(1, old)
    put(db, "가", old, empty_read([value]))
    whole = conditional(2, new)
    whole.update(results=value["results"], hearsay=True, source="unknown")
    part = dict(whole, kind="held", reason="결과 없음", results=[], result_join=None)
    rev = change("merge", old, new, whole)
    read = put(db, "가", new, empty_read([part], [rev]))
    assert not read["processing_notes"]
    merged, reason = db.execute(
        "SELECT id,hold_reason FROM sentences WHERE origin='merge'"
    ).fetchone()
    assert reason == "비교할 금액 기준이 없습니다"
    assert not db.execute("SELECT 1 FROM atoms").fetchone()
    limit = "참가비가 이만 원 이하면 신청"
    put(db, "가", limit, empty_read([limit_item(3, limit)]))
    rebuilt, status = db.execute(
        "SELECT id,status FROM sentences WHERE replaced_id=?", (merged,)
    ).fetchone()
    assert status == "proposition"
    for key in (merged, rebuilt):
        sources = db.execute(
            "SELECT source_sentence_id FROM merge_sources WHERE merged_id=? ORDER BY position",
            (key,),
        )
        assert [r[0] for r in sources] == ["m1.s1", "m2.part1"]


def test_two_retargeted_predicates_cannot_define_one_count_scope(db):
    put(db, "가", "갈게", empty_read([entry(1, "갈게", predicate="참석")]))
    put(db, "나", "나도 갈게", empty_read([entry(2, "나도 갈게", speaker="p2", predicate="참석")]))
    apply_user_edit(
        db,
        entity_kind="target",
        operation="add",
        payload=dict(subject="p1", predicate="참석", event=None),
    )
    old, new = "한 명 이상이면 나도 그렇게 할게", "앞은 신청이고 뒤는 발송이야"
    item = conditional(3, old)
    item["conditions"] = [
        dict(kind="count", k=1, cmp="ge", include_speaker=False),
        dict(item["results"][0], subject="p2"),
    ]
    item["fills"] = [
        {"field": "content", "from": anchor(1, "갈게")},
        {"field": "content", "from": anchor(2, "나도 갈게")},
    ]
    put(db, "가", old, empty_read([item]))
    replacement = deepcopy(item)
    replacement["conditions"][1]["predicate"] = "신청"
    replacement["results"][0]["predicate"] = "발송"
    rev = change("retarget", old, new, replacement, seq=4, prior_seq=3)
    read = put(db, "가", new, empty_read(revisions=[rev]))
    assert not read["processing_notes"]
    row = db.execute("SELECT status,hold_reason,formula FROM sentences WHERE replaced_id='m3.s1'")
    assert tuple(row.fetchone()) == (
        "held",
        "인원 조건에서 셀 대상의 서술과 사건을 하나로 정할 수 없습니다",
        None,
    )
    assert {r[0] for r in db.execute("SELECT predicate FROM atoms")} == {"참석"}
