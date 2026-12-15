from contextlib import closing
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from dialogue_samples import DEMOS, append_prefix
from hypothesis import example, given, settings
from hypothesis import strategies as st

from src.dialogue.db import create_dialogue, open_dialogue
from src.dialogue.pipeline import append_dialogue, append_message
from src.dialogue.readers import FakeReader


def dump_db(path, size):
    with closing(open_dialogue(path, readonly=True)) as db:
        rows = db.execute("SELECT status FROM messages ORDER BY seq")
        assert [row["status"] for row in rows] == ["processed"] * size
        return list(db.iterdump())


def whole_dump(path, name):
    messages, replies = DEMOS[name]
    assert len(messages) == len(replies)
    with closing(create_dialogue(path, name)) as db:
        append_prefix(db, name, len(messages))
    return dump_db(path, len(messages))


@pytest.mark.parametrize("name", DEMOS)
def test_whole_and_each_give_same_db(tmp_path, name):
    expected = whole_dump(tmp_path / "whole", name)
    messages, replies = DEMOS[name]
    path = tmp_path / "each"
    create_dialogue(path, name).close()
    for i, message in enumerate(messages):
        with closing(open_dialogue(path)) as db:
            reader = FakeReader(replies[i : i + 1])
            row = append_message(db, **message, reader=reader)
            assert row["status"] == "processed"
            reader.finish()
    assert dump_db(path, len(messages)) == expected


@st.composite
def demo_splits(draw):
    name = draw(st.sampled_from(tuple(DEMOS)))
    messages, _ = DEMOS[name]
    cuts = draw(st.sets(st.integers(1, len(messages) - 1)))
    return name, sorted(cuts)


@settings(max_examples=20, deadline=None)
@given(split=demo_splits())
@example(split=("mt", []))
@example(split=("pottery_fee", [1, 2, 3]))
@example(split=("table_instruction", [2, 4]))
def test_any_split_gives_same_db(split):
    name, cuts = split
    messages, replies = DEMOS[name]
    with TemporaryDirectory() as tmp:
        expected = whole_dump(Path(tmp) / "whole", name)
        path = Path(tmp) / "split"
        create_dialogue(path, name).close()
        for start, end in pairwise([0, *cuts, len(messages)]):
            with closing(open_dialogue(path)) as db:
                reader = FakeReader(replies[start:end])
                rows = append_dialogue(db, messages[start:end], reader=reader)
                assert [row["status"] for row in rows] == ["processed"] * (end - start)
                reader.finish()
        assert dump_db(path, len(messages)) == expected
