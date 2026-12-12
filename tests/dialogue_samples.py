import json

from hypothesis import strategies as st

from src.dialogue.pipeline import append_dialogue
from src.dialogue.readers import ROOT, FakeReader
from src.dialogue.session import load_session


def load_demo(name):
    _, messages = load_session(ROOT.parents[1] / "examples/demo" / f"{name}.json")
    path = ROOT / "fixtures" / f"{name}_reads_v1.json"
    return messages, json.loads(path.read_text(encoding="utf-8"))


DEMOS = {name: load_demo(name) for name in ("mt", "pottery_fee", "table_instruction")}


@st.composite
def demo_prefixes(draw, min_size=0):
    name = draw(st.sampled_from(tuple(DEMOS)))
    return name, draw(st.integers(min_size, len(DEMOS[name][0])))


def append_prefix(db, name, size):
    messages, replies = DEMOS[name]
    reader = FakeReader(replies[:size])
    rows = append_dialogue(db, messages[:size], reader=reader)
    assert [row["status"] for row in rows] == ["processed"] * size
    reader.finish()


def calls_through(db, size):
    return [
        tuple(row)
        for row in db.execute(
            """SELECT last_seq,attempt,request_hash,context_ids,raw_text FROM llm_calls
               WHERE last_seq<=? ORDER BY last_seq,attempt""",
            (size,),
        )
    ]
