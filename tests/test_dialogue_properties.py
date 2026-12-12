import json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from dialogue_samples import DEMOS, append_prefix, calls_through, demo_prefixes
from hypothesis import example, given, settings
from hypothesis import strategies as st
from test_dialogue_replay import contents

from src.dialogue import pipeline
from src.dialogue.db import create_dialogue, open_dialogue
from src.dialogue.readers import FakeReader
from src.dialogue.replay import rebuild_dialogue


@settings(max_examples=20, deadline=None)
@given(prefix=demo_prefixes())
@example(prefix=("mt", 0))
@example(prefix=("mt", 1))
@example(prefix=("pottery_fee", 4))
@example(prefix=("table_instruction", 5))
def test_prefix_calls_are_independent_of_later_messages(prefix):
    name, size = prefix
    messages, _ = DEMOS[name]
    with (
        TemporaryDirectory() as tmp,
        closing(create_dialogue(Path(tmp) / "prefix", name)) as partial,
        closing(create_dialogue(Path(tmp) / "full", name)) as full,
    ):
        append_prefix(partial, name, size)
        append_prefix(full, name, len(messages))
        calls = calls_through(partial, size)
        assert [seq for seq, attempt, *_ in calls if attempt == 1] == list(range(1, size + 1))
        assert calls == calls_through(full, size)


@settings(max_examples=20, deadline=None)
@given(prefix=demo_prefixes())
@example(prefix=("mt", 0))
@example(prefix=("pottery_fee", 1))
@example(prefix=("pottery_fee", 3))
@example(prefix=("table_instruction", 5))
def test_rebuild_preserves_prefix(prefix):
    name, size = prefix
    with TemporaryDirectory() as tmp:
        source, destination = Path(tmp) / "source", Path(tmp) / "rebuilt"
        with closing(create_dialogue(source, name)) as db:
            append_prefix(db, name, size)
            expected = contents(db)
        rebuild_dialogue(source, destination)
        with closing(open_dialogue(destination, readonly=True)) as rebuilt:
            assert contents(rebuilt) == expected


STEPS = {
    "entities": "insert_entity",
    "sentences": "make_sentences",
    "propositions": "make_propositions",
    "corrections": "apply_corrections",
    "reprocess": "reprocess_sentences",
}


@st.composite
def interruptions(draw):
    name, size = draw(demo_prefixes(min_size=1))
    # 첫 화자는 반드시 신규 참여자로 쓰이므로 개체 쓰기 직후에도 중단할 수 있다.
    stages = [stage for stage in STEPS if stage != "entities" or size == 1]
    return name, size, draw(st.sampled_from([*stages, "check"]))


@settings(max_examples=30, deadline=None)
@given(case=interruptions())
@example(case=("mt", 1, "entities"))
@example(case=("pottery_fee", 1, "sentences"))
@example(case=("mt", 2, "propositions"))
@example(case=("table_instruction", 4, "corrections"))
@example(case=("pottery_fee", 4, "reprocess"))
@example(case=("pottery_fee", 2, "check"))
def test_interrupted_message_rolls_back_effects(case):
    name, size, stage = case
    messages, replies = DEMOS[name]
    message, reply = messages[size - 1], replies[size - 1]
    mid, reason = f"m{size}", "처리 중단 시험"

    def stop(*args):
        raise RuntimeError(reason)

    with TemporaryDirectory() as tmp, closing(create_dialogue(Path(tmp) / "db", name)) as db:
        append_prefix(db, name, size - 1)
        expected = contents(db)
        reader = FakeReader([reply])
        if stage == "check":
            row = pipeline.append_message(db, **message, reader=reader, hook=stop)
        else:
            function = getattr(pipeline, STEPS[stage])

            def interrupt_after(*args):
                function(*args)
                raise RuntimeError(reason)

            with patch.object(pipeline, STEPS[stage], interrupt_after):
                row = pipeline.append_message(db, **message, reader=reader)
        reader.finish()
        reason = f"{reason} (RuntimeError)"
        assert row["status"] == "failed" and row["failure"] == {"code": stage, "reason": reason}

        (call,) = db.execute("SELECT * FROM llm_calls WHERE message_id=?", (mid,)).fetchall()
        assert (call["attempt"], call["last_seq"], call["requested_model"]) == (
            1,
            size,
            reader.model,
        )
        assert json.loads(call["raw_text"]) == reply
        (info,) = expected["dialogue_info"]
        assert info[-1] == size - 1
        expected["dialogue_info"] = [(*info[:-1], size)]
        expected["messages"].append(
            (
                mid,
                size,
                message["speaker"],
                message["role"],
                message["text"],
                None,
                "failed",
                stage,
                reason,
            )
        )
        expected["llm_calls"].append(tuple(call))
        assert contents(db) == expected
