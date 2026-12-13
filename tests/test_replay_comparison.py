from contextlib import closing
from copy import deepcopy
from dataclasses import replace

import pytest
from test_dialogue_replay import contents, data

from src.dialogue import pipeline
from src.dialogue.db import InputError, create_dialogue, open_dialogue
from src.dialogue.edits import apply_user_edit
from src.dialogue.readers import CallFailure, FakeReader
from src.dialogue.replay import rebuild_dialogue, replay_messages


@pytest.mark.parametrize("difference", ["read", "failure_reason", "failure_code", "status"])
def test_replay_rejects_only_the_changed_message(tmp_path, monkeypatch, difference):
    messages, replies = data()
    messages = messages[:2]
    reader = FakeReader(replies[:2])
    original = pipeline.validate_read

    def changed_read(*args):
        if difference == "failure_code":
            raise RuntimeError("같은 사유")
        checked = original(*args)
        checked.new_predicates.append("기록된 서술")
        return checked

    def stop(reason):
        def hook(db, message):
            if message["seq"] == 2:
                raise RuntimeError(reason)

        return hook

    path = tmp_path / "dest"
    with (
        closing(create_dialogue(tmp_path / "source", "d")) as source,
        closing(create_dialogue(path, "d")) as dest,
    ):
        pipeline.append_message(source, **messages[0], reader=reader)
        with monkeypatch.context() as patch:
            if difference in ("read", "failure_code"):
                patch.setattr(pipeline, "validate_read", changed_read)
            saved = pipeline.append_message(
                source,
                **messages[1],
                reader=reader,
                hook=(stop("원래 사유") if difference in ("status", "failure_reason") else None),
            )
        assert saved["status"] == ("processed" if difference == "read" else "failed")
        hook = None if difference in ("read", "status") else stop("같은 사유")
        replay = replay_messages(source, dest, messages, hook=hook)
        assert next(replay)["status"] == "processed"
        before = contents(dest)
        with pytest.raises(InputError, match="m2"):
            next(replay)
        with closing(open_dialogue(path, readonly=True)) as reopened:
            assert contents(reopened) == before


@pytest.mark.parametrize(
    "variant", ["key", "quote", "speaker", "repeat", "call", "length", "validator"]
)
def test_rebuild_preserves_changed_reads_and_last_edit(tmp_path, monkeypatch, variant):
    messages, replies = data()
    first = deepcopy(replies[0])
    item = first["items"][0]
    if variant == "key":
        del item["reason"]
    elif variant == "quote":
        item["evidence"][0]["quote"] = "다른 원문"
    elif variant in ("speaker", "repeat"):
        item["speaker"] = "p404"
    elif variant == "call":
        first = CallFailure("응답 중단")
    elif variant == "validator":

        def interrupted(*args):
            raise LookupError("검사 중단")

        monkeypatch.setattr(pipeline, "validate_read", interrupted)
    attempts = (
        [first]
        if variant in ("call", "validator")
        else [first, first if variant == "repeat" else replies[0]]
    )
    reader = FakeReader(attempts)
    if variant == "length":
        original = reader.read
        reader.read = lambda req: replace(original(req), truncated=req.attempt == 1)
    path, copy = tmp_path / "source", tmp_path / "rebuilt"
    with closing(create_dialogue(path, "d")) as db:
        row = pipeline.append_message(db, **messages[0], reader=reader)
        reader.finish()
        assert row["status"] == ("failed" if variant in ("call", "validator") else "processed")
        if variant == "repeat":
            assert row["read"]["holds"]
        apply_user_edit(db, entity_kind="event", operation="add", payload={"name": "다음 모임"})
        expected = contents(db)
    rebuild_dialogue(path, copy)
    with closing(open_dialogue(copy)) as rebuilt:
        assert contents(rebuilt) == expected
