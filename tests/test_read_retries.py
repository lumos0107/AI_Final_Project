import json
from contextlib import closing
from copy import deepcopy

import pytest
from test_dialogue_pipeline import mt_messages, mt_reads

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import append_message
from src.dialogue.readers import FakeReader


@pytest.fixture
def conn(tmp_path):
    with closing(create_dialogue(tmp_path / "dialogue", "sample")) as db:
        yield db


@pytest.mark.parametrize("field", ["name", "predicate"])
def test_unstorable_string_is_held_and_raw_is_preserved(conn, field):
    raw = mt_reads()[0]
    declaration = raw["new_entities"]["events" if field == "name" else "targets"][0]
    declaration[field] = "\ud800"
    text = json.dumps(raw)
    row = append_message(conn, **mt_messages()[0], reader=FakeReader([text, text]))
    assert row["read"]["holds"]
    assert [r[0] for r in conn.execute("SELECT raw_text FROM llm_calls ORDER BY attempt")] == [
        text,
        text,
    ]


def test_duplicate_json_field_requests_new_read(conn):
    raw = json.dumps(mt_reads()[0])
    repeated = raw.replace('"kind":', '"kind":"held","kind":', 1)
    row = append_message(conn, **mt_messages()[0], reader=FakeReader([repeated, raw]))
    assert (
        row["status"] == "processed"
        and conn.execute("SELECT count(*) FROM llm_calls").fetchone()[0] == 2
    )


@pytest.mark.parametrize("widen", [False, True])
def test_retry_keeps_omitted_utterance(conn, widen):
    good = mt_reads()[0]
    good["items"][0]["evidence"][0]["quote"] = "갈 사람?"
    bad = deepcopy(good["items"][0])
    bad.update(speaker="p404", evidence=[dict(message="m1", quote="난 못 가")])
    first = dict(good, items=[good["items"][0], bad])
    second = deepcopy(good)
    text = mt_messages()[0]["text"] + " 난 못 가"
    if widen:
        second["items"][0]["evidence"][0]["quote"] = text
    row = append_message(
        conn, mt_messages()[0]["speaker"], text, reader=FakeReader([first, second])
    )
    assert [s["quote"] for h in row["read"]["holds"] for s in h["evidence"]] == ["난 못 가"]


def test_alias_cannot_attach_new_name_to_existing_speaker(conn):
    msg = mt_messages()[0]
    read = mt_reads()[0]
    read["new_entities"]["people"] = [
        dict(
            ref="@p1",
            name="수빈",
            role="human",
            aliases=["민수"],
            evidence=[dict(message="m1", quote="수빈")],
        )
    ]
    row = append_message(conn, "민수", msg["text"] + " 수빈", reader=FakeReader([read, read]))
    assert any(h["owner"] == "new_entities.people[0]" for h in row["read"]["holds"])
