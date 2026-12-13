"""자리 8에서 한 가지씩 어겼을 때 앞 상태와 현재 메시지 효과가 함께 되돌아간다."""

import json

import pytest
from test_dialogue_replay import contents
from test_sentence_structure import empty_read, entry, put

from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader


def failure(db, number, damage, detail=None):
    first = entry(1, "신청")
    first["results"].append(dict(first["results"][0], predicate="발송"))
    read = empty_read([first])
    read["new_entities"]["targets"] = [
        dict(ref="@t1", subject="p1", predicate="참석", event=None, evidence=first["evidence"])
    ]
    put(db, "유진", "신청", read)
    before = contents(db)
    new = entry(2, "아니, 취소", speaker="p2")
    next_read = empty_read([new])

    def hook(conn, msg):
        damage(conn)

    row = append_message(db, "민수", "아니, 취소", reader=FakeReader([next_read]), hook=hook)
    assert row["failure"] and row["failure"]["code"] == "check", row
    assert row["failure"]["reason"].startswith(f"검사 {number} "), row
    if detail:
        assert detail in row["failure"]["reason"]
    after = contents(db)
    for table, previous in before.items():
        if table not in ("messages", "llm_calls", "dialogue_info"):
            assert after[table] == previous, table
    assert after["messages"][:-1] == before["messages"] and after["messages"][-1][6] == "failed"
    assert len(after["llm_calls"]) == 2 and after["dialogue_info"][0][-1] == 2
    assert not db.execute("SELECT name FROM sqlite_temp_master WHERE type='table'").fetchall()


def copy_for_damage(db, table):
    # 시험 연결의 같은 이름 사본에서 SQL 제약보다 뒤의 전체 검사도 직접 거친다.
    db.execute(f"CREATE TEMP TABLE {table} AS SELECT * FROM main.{table} ORDER BY rowid")


def alter(db, table, sql, params=()):
    copy_for_damage(db, table)
    db.execute(sql, params)


def test_missing_reference(db):
    def damage(conn):
        alter(
            conn,
            "sentences",
            "UPDATE sentences SET spans=json_set(spans,'$[0].message','m404') WHERE id='m2.s1'",
        )

    failure(db, 1, damage)


@pytest.mark.parametrize("seq", [1, 3])
def test_duplicate_or_missing_seq(db, seq):
    failure(
        db, 14, lambda c: alter(c, "messages", "UPDATE messages SET seq=? WHERE id='m2'", (seq,))
    )


def test_wrong_origin_fields(db):
    failure(
        db,
        2,
        lambda c: alter(
            c, "sentences", "UPDATE sentences SET parent_id='m1.root' WHERE id='m2.s1'"
        ),
    )


def test_held_sentence_requires_an_original_span(db):
    def damage(c):
        alter(
            c,
            "sentences",
            "UPDATE sentences SET status='held',hold_reason='확인 중',"
            "formula=NULL,simple_text=NULL,spans='[]' WHERE id='m2.s1'",
        )
        alter(c, "sentence_atoms", "DELETE FROM sentence_atoms WHERE sentence_id='m2.s1'")

    failure(db, 2, damage, "원문 구간")


def test_invalid_formula_json_reports_the_sentence(db):
    def damaged(c, msg):
        alter(c, "sentences", "UPDATE sentences SET formula='{' WHERE id='m1.s1'")

    row = append_message(
        db, "화자", "신청", reader=FakeReader([empty_read([entry(1, "신청")])]), hook=damaged
    )
    assert row["failure"]["code"] == "check"
    assert row["failure"]["reason"].startswith("명제식 JSON 오류 (m1.s1)")


def test_forward_sentence_reference(db):
    failure(db, 3, lambda c: c.execute("INSERT INTO fills VALUES ('m1.s1','m2.s1','event')"))


def test_fill_from_own_message(db):
    failure(db, 16, lambda c: c.execute("INSERT INTO fills VALUES ('m1.s2','m1.s1','content')"))


def test_invalid_correction(db):
    def damage(c):
        relation = dict(
            kind="add", prior=dict(message="m1", sentence_id="m1.s1", quote="신청", start=0, end=2)
        )
        alter(
            c,
            "sentences",
            "UPDATE sentences SET read_item=json_set(read_item,'$.relation',json(?)) "
            "WHERE id='m2.s1'",
            (json.dumps(relation),),
        )
        c.execute("INSERT INTO corrections VALUES ('m2.s1','m1.s1')")

    failure(db, 4, damage)


def test_invalid_replacement(db):
    def damage(c):
        alter(
            c,
            "sentences",
            "UPDATE sentences SET origin='rebuilt', replaced_id='m1.s1' WHERE id='m1.s2'",
        )
        c.execute("INSERT INTO sentences SELECT * FROM sentences WHERE id='m1.s2'")
        c.execute("UPDATE sentences SET id='extra' WHERE rowid=last_insert_rowid()")

    failure(db, 5, damage)


def test_wrong_hearsay_speaker(db):
    failure(
        db,
        11,
        lambda c: alter(
            c, "sentences", "UPDATE sentences SET hearsay=1,speaker_id='p1' WHERE id='m2.s1'"
        ),
    )


def test_span_outside_parent(db):
    failure(
        db,
        12,
        lambda c: alter(
            c,
            "sentences",
            "UPDATE sentences SET spans=json_set(spans,'$[0].end',1,'$[0].quote','신') "
            "WHERE id='m1.root'",
        ),
    )


@pytest.mark.parametrize(
    "sources,reason",
    [
        (["m1.s1"], "서로 다른 출처가 둘 이상"),
        (["m1.s1", "m2.s1"], "출처의 화자"),
        (["m1.s1", "m1.s2"], "서로 다른 이웃 메시지"),
    ],
)
def test_invalid_merge_sources(db, sources, reason):
    def damage(c):
        copy_for_damage(c, "sentences")
        copy_for_damage(c, "merge_sources")
        copy_for_damage(c, "sentence_atoms")
        c.execute(
            "INSERT INTO sentence_atoms SELECT 'merged',atom_id FROM sentence_atoms "
            "WHERE sentence_id='m1.s1'"
        )
        c.execute("INSERT INTO sentences SELECT * FROM sentences WHERE id='m1.s1'")
        c.execute(
            "UPDATE sentences SET id='merged',origin='merge',parent_id=NULL,replaced_id='m1.s1' "
            "WHERE rowid=last_insert_rowid()"
        )
        c.execute("UPDATE sentences SET status='replaced' WHERE id='m1.s1'")
        c.executemany("INSERT INTO merge_sources VALUES ('merged',?,?)", enumerate(sources, 1))

    failure(db, 13, damage, reason)


def test_source_id_matches_hearsay_read(db):
    def damage(c):
        alter(
            c,
            "sentences",
            "UPDATE sentences SET hearsay=1,source_id='p1', "
            "read_item=json_set(read_item,'$.hearsay',json('true'),'$.source','unknown') "
            "WHERE id='m2.s1'",
        )

    failure(db, 11, damage)


@pytest.mark.parametrize(
    "kind",
    [
        "mixed_evidence",
        "missing_message",
        "quote_range",
        "fill_sentence",
        "missing_link",
        "extra_link",
    ],
)
def test_integrity_checks_each_evidence_and_fill(db, kind):
    def damage(c):
        if kind in ("mixed_evidence", "missing_message", "quote_range"):
            span = (
                {"message": "m1", "field": "speaker", "edit_seq": 404}
                if kind == "mixed_evidence"
                else {"message": "m1", "quote": "다름", "start": 0, "end": 2}
            )
            if kind == "missing_message":
                c.execute(
                    "INSERT INTO user_edits VALUES (1,1,'participant','p1','set_aliases','{}','[]')"
                )
                span = {"message": "m404", "edit_seq": 1}
            alter(
                c,
                "participants",
                "UPDATE participants SET evidence=? WHERE id='p1'",
                (json.dumps([span]),),
            )
            return
        anchor = dict(sentence_id="m1.s1", message="m1", start=0, end=2, quote="신청")
        if kind == "fill_sentence":
            # 원문 위치는 맞지만 이 잎에는 첫 글자만 들어 있다.
            alter(
                c,
                "sentences",
                "UPDATE sentences SET spans=json_set(spans,'$[0].quote','신',"
                "'$[0].end',1) WHERE id='m1.s1'",
            )
        else:
            copy_for_damage(c, "sentences")
        if kind != "extra_link":
            c.execute(
                "UPDATE sentences SET read_item=json_set(read_item,'$.fills',json(?)) "
                "WHERE id='m2.s1'",
                (json.dumps([{"field": "content", "from": anchor}]),),
            )
        if kind != "missing_link":
            c.execute("INSERT INTO fills VALUES ('m2.s1','m1.s1','content')")

    failure(db, 1, damage)


@pytest.mark.parametrize("include,wrong", [(False, "p1"), (True, "p2")])
def test_count_exclusion_checks_original_speaker(db, include, wrong):
    def damage(c):
        copy_for_damage(c, "sentences")
        [raw] = c.execute("SELECT formula FROM sentences WHERE id='m2.s1'").fetchone()
        fact = dict(kind="count", cmp="ge", k=2, include_speaker=include)
        rule = {"from": "targets", "event": None, "predicate": "신청", "exclude_subject": wrong}
        tree = dict(op="imp", args=[dict(op="count", cmp="ge", k=2, rule=rule), json.loads(raw)])
        c.execute(
            "UPDATE sentences SET formula=?,read_item=json_set(read_item,'$.conditions',"
            "json(?),'$.condition_kind','if','$.condition_join','all') WHERE id='m2.s1'",
            (json.dumps(tree), json.dumps([fact])),
        )

    failure(db, 17, damage)


def test_unfinished_sentence(db):
    failure(
        db,
        15,
        lambda c: alter(c, "sentences", "UPDATE sentences SET status='new' WHERE id='m2.s1'"),
    )


@pytest.mark.parametrize(
    "change",
    [
        "formula=NULL",
        "status='split',formula=NULL,simple_text=NULL",
        "status='held',formula=NULL",
        "status='replaced'",
    ],
)
def test_status_shape_mismatch(db, change):
    failure(
        db, 6, lambda c: alter(c, "sentences", f"UPDATE sentences SET {change} WHERE id='m2.s1'")
    )


@pytest.mark.parametrize(
    "key,status", [("m1.root", "split"), ("m2.s1", "no_proposition"), ("m2.s1", "held")]
)
def test_formula_on_ineligible_sentence(db, key, status):
    failure(
        db,
        7,
        lambda c: alter(
            c,
            "sentences",
            "UPDATE sentences SET status=?,hold_reason='사유',formula='{}' WHERE id=?",
            (status, key),
        ),
    )


@pytest.mark.parametrize(
    "count",
    [
        dict(op="count", args=[], cmp="ge", k=1),
        dict(
            op="count",
            rule={"from": "targets", "predicate": "참석", "event": None, "exclude_subject": None},
            cmp="le",
            k=-1,
        ),
    ],
)
def test_invalid_stored_count(db, count):
    raw = json.dumps(dict(op="not", args=[count]))
    failure(
        db,
        17,
        lambda c: alter(c, "sentences", "UPDATE sentences SET formula=? WHERE id='m2.s1'", (raw,)),
    )


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE atoms SET subject_id='p400' WHERE predicate='신청'",
        "INSERT INTO atoms SELECT * FROM atoms LIMIT 1",
        "UPDATE atoms SET id='rfl' WHERE predicate='신청'",
        "UPDATE atoms SET id='if' WHERE predicate='신청'",
    ],
)
def test_invalid_atom_identity(db, sql):
    failure(db, 9, lambda c: alter(c, "atoms", sql))


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM sentence_atoms WHERE sentence_id='m2.s1'",
        "INSERT INTO sentence_atoms VALUES ('m1.root','dlg_p1_attend_none')",
    ],
)
def test_atom_links_differ_from_tree(db, sql):
    failure(db, 8, lambda c: alter(c, "sentence_atoms", sql))


def test_target_without_atom(db):
    failure(db, 10, lambda c: alter(c, "atoms", "DELETE FROM atoms WHERE predicate='참석'"))


def test_unknown_amount_not_held(db):
    def damage(c):
        amount = dict(
            kind="amount_value", amount="회비", basis="unknown", value_won=5000, event=None
        )
        alter(
            c,
            "sentences",
            "UPDATE sentences SET read_item=json_set(read_item,'$.results[0]',json(?)) "
            "WHERE id='m2.s1'",
            (json.dumps(amount),),
        )

    failure(db, 18, damage)


def test_corrected_sentence_cannot_have_replacement(db):
    first = entry(1, "신청")
    put(db, "유진", "신청", empty_read([first]))
    second = entry(2, "아니, 취소")
    second["relation"] = dict(
        kind="correct", prior=dict(message="m1", quote="신청", sentence_id=None)
    )
    put(db, "유진", "아니, 취소", empty_read([second]))

    def damage(c, msg):
        copy_for_damage(c, "sentences")
        c.execute("INSERT INTO sentences SELECT * FROM sentences WHERE id='m1.s1'")
        c.execute(
            "UPDATE sentences SET id='m1.s2',origin='rebuilt',replaced_id='m1.s1' "
            "WHERE rowid=last_insert_rowid()"
        )

    row = append_message(
        db, "유진", "다음", reader=FakeReader([empty_read([entry(3, "다음")])]), hook=damage
    )
    assert row["failure"]["reason"].startswith("검사 5 ")
    assert db.execute("SELECT count(*) FROM sentences").fetchone()[0] == 2


def test_early_sql_constraint_rolls_back_effects(db):
    def duplicate(c, msg):
        c.execute("INSERT INTO messages SELECT * FROM messages")

    row = append_message(
        db, "유진", "신청", reader=FakeReader([empty_read([entry(1, "신청")])]), hook=duplicate
    )
    assert (
        row["failure"]["code"] == "check"
        and row["failure"]["reason"] == "이미 저장한 원문입니다 (IntegrityError)"
    )
    assert db.execute("SELECT count(*) FROM sentences").fetchone()[0] == 0
    assert db.execute("SELECT count(*) FROM atoms").fetchone()[0] == 0


def test_later_alias_edit_preserves_valid_historical_correction(db):
    from src.dialogue.edits import apply_user_edit

    old = entry(1, "당직자는 안 온대", predicate="참석")
    old.update(hearsay=True, source="unknown")
    old["results"][0].update(subject="@x1", negation="안")
    raw = empty_read([old])
    raw["new_entities"]["external"] = [
        dict(
            ref="@x1",
            name="당직자",
            aliases=["민수"],
            predicate="참석",
            event=None,
            evidence=old["evidence"],
        )
    ]
    put(db, "유진", "당직자는 안 온대", raw)
    new = entry(2, "아니, 나 참석해", speaker="p2", predicate="참석")
    new["relation"] = dict(
        kind="correct", prior=dict(message="m1", quote="안 온대", sentence_id=None)
    )
    put(db, "민수", "아니, 나 참석해", empty_read([new]))
    apply_user_edit(
        db,
        entity_kind="external",
        entity_id="x1",
        operation="set_aliases",
        payload=dict(aliases=[]),
    )
    put(db, "유진", "확인", empty_read([entry(3, "확인")]))
    assert db.execute("SELECT * FROM corrections").fetchone()[:] == ("m2.s1", "m1.s1")
