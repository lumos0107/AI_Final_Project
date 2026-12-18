from contextlib import closing
from itertools import chain, pairwise
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from dialogue_samples import DEMOS
from hypothesis import example, given, settings
from hypothesis import strategies as st
from test_dialogue_replay import contents

from src.dialogue.db import create_dialogue, open_dialogue
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import CallFailure, FakeReader
from src.interface import core

CASES = (*DEMOS, "retry_and_failure")


def dialogue_case(name):
    if name == "retry_and_failure":
        messages, replies = DEMOS["mt"]
        # 넷째 메시지의 조건에 나오는 두 참여자는 둘째 메시지에서 이미 등록된다.
        groups = [[replies[0]], ["{", replies[1]], [CallFailure("응답 없음")], [replies[3]]]
        return messages[:4], groups, ["processed", "processed", "failed", "processed"]

    messages, replies = DEMOS[name]
    assert len(messages) == len(replies)
    return messages, [[reply] for reply in replies], ["processed"] * len(messages)


def dump_db(path, statuses):
    with closing(open_dialogue(path, readonly=True)) as db:
        rows = db.execute("SELECT status FROM messages ORDER BY seq")
        assert [row["status"] for row in rows] == statuses
        schema = [
            tuple(row)
            for row in db.execute("SELECT type, name, sql FROM sqlite_master ORDER BY type, name")
        ]
        tables = contents(db)
        assert tables.keys() == {name for kind, name, _ in schema if kind == "table"}
        return schema, tables


def test_dump_db_distinguishes_text_after_nul(tmp_path):
    for suffix in ("A", "B"):
        with closing(create_dialogue(tmp_path / suffix, "nul")) as db:
            # 요청 해시까지 달라지지 않도록 읽기 전의 원문만 저장한다.
            db.execute(
                """INSERT INTO messages(id, seq, speaker_name, role, text, status)
                   VALUES ('m1', 1, '화자', 'human', ?, 'pending')""",
                (f"앞\x00뒤{suffix}",),
            )
    assert dump_db(tmp_path / "A", ["pending"]) != dump_db(tmp_path / "B", ["pending"])


def append_batch(db, messages, groups, statuses):
    reader = FakeReader(chain.from_iterable(groups))
    rows = append_dialogue(db, messages, reader=reader)
    assert [row["status"] for row in rows] == statuses
    reader.finish()


def whole_dump(path, name):
    messages, groups, statuses = dialogue_case(name)
    with closing(create_dialogue(path, name)) as db:
        append_batch(db, messages, groups, statuses)
    return dump_db(path, statuses)


@pytest.mark.parametrize("name", CASES)
def test_whole_and_each_give_same_db(tmp_path, name):
    expected = whole_dump(tmp_path / "whole", name)
    messages, groups, statuses = dialogue_case(name)
    path = tmp_path / "each"
    create_dialogue(path, name).close()
    for message, replies, status in zip(messages, groups, statuses, strict=True):
        with closing(open_dialogue(path)) as db:
            reader = FakeReader(replies)
            row = append_message(db, **message, reader=reader)
            assert row["status"] == status
            reader.finish()
    assert dump_db(path, statuses) == expected


def add_with_core(path, message, replies, status):
    reader = FakeReader(replies)
    row = core.add_message(path, **message, reader=reader)
    assert row["status"] == status
    reader.finish()


@pytest.mark.parametrize("name", CASES)
def test_core_add_message_after_any_prefix_matches_whole(tmp_path, name):
    expected = whole_dump(tmp_path / "whole", name)
    messages, groups, statuses = dialogue_case(name)
    steps = list(zip(messages, groups, statuses, strict=True))
    # 앞부분이 비면 처음부터 앱과 MCP의 공통 함수로 한 건씩 넣는다.
    for cut in range(len(messages) + 1):
        path = tmp_path / f"prefix-{cut}"
        core.create(path, name)
        if cut:
            with closing(open_dialogue(path)) as db:
                append_batch(db, messages[:cut], groups[:cut], statuses[:cut])
        for message, replies, status in steps[cut:]:
            add_with_core(path, message, replies, status)
        assert dump_db(path, statuses) == expected, cut


def test_core_add_message_preserves_surrounding_whitespace(tmp_path):
    messages, groups, statuses = dialogue_case("mt")
    text = f"  {messages[0]['text']}\t\n"
    path = tmp_path / "spaces"
    core.create(path, "mt")
    add_with_core(path, dict(messages[0], text=text), groups[0], statuses[0])
    assert core.messages(path)[0]["text"] == text


@st.composite
def dialogue_splits(draw):
    name = draw(st.sampled_from(CASES))
    messages, _, _ = dialogue_case(name)
    cuts = draw(st.sets(st.integers(1, len(messages) - 1)))
    return name, sorted(cuts)


@settings(max_examples=20, deadline=None)
@given(split=dialogue_splits())
@example(split=("mt", []))
@example(split=("pottery_fee", [1, 2, 3]))
@example(split=("table_instruction", [2, 4]))
@example(split=("retry_and_failure", [2, 3]))
def test_any_split_gives_same_db(split):
    name, cuts = split
    messages, groups, statuses = dialogue_case(name)
    with TemporaryDirectory() as tmp:
        expected = whole_dump(Path(tmp) / "whole", name)
        path = Path(tmp) / "split"
        create_dialogue(path, name).close()
        for start, end in pairwise([0, *cuts, len(messages)]):
            with closing(open_dialogue(path)) as db:
                append_batch(db, messages[start:end], groups[start:end], statuses[start:end])
        assert dump_db(path, statuses) == expected
