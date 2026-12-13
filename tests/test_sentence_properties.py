import json
import string
import unicodedata
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from dialogue_samples import append_prefix, demo_prefixes
from hypothesis import example, given, settings
from hypothesis import strategies as st

from src.dialogue import pipeline
from src.dialogue.db import create_dialogue
from src.dialogue.readers import ROOT
from src.dialogue.sentences import particle

ENDINGS = st.one_of(
    st.characters(min_codepoint=ord("가"), max_codepoint=ord("힣")),
    st.sampled_from(string.ascii_letters + string.digits),
)
PARTICLES = (("이", "가"), ("은", "는"), ("을", "를"), ("과", "와"))


@settings(max_examples=100, deadline=None)
@given(name=st.builds(str.__add__, st.text(max_size=16), ENDINGS), pair=st.sampled_from(PARTICLES))
@example(name="가", pair=("이", "가"))
@example(name="힣", pair=("은", "는"))
@example(name="각A", pair=("을", "를"))
@example(name="각0", pair=("과", "와"))
def test_particle_matches_final_jamo(name, pair):
    # 완성형 음절은 초성·중성으로 분해되고, 받침이 있으면 종성이 하나 더 붙는다.
    has_final = len(unicodedata.normalize("NFD", name[-1])) == 3
    consonant, vowel = pair
    assert particle(name, consonant, vowel) == name + (consonant if has_final else vowel)


@settings(max_examples=20, deadline=None)
@given(prefix=demo_prefixes())
@example(prefix=("mt", 0))
@example(prefix=("mt", 1))
@example(prefix=("pottery_fee", 2))
@example(prefix=("pottery_fee", 4))
@example(prefix=("table_instruction", 4))
def test_prefix_integrity_after_revisions(prefix):
    name, size = prefix
    path = ROOT.parents[1] / "examples/demo" / f"{name}_expected.json"
    points = json.loads(path.read_text(encoding="utf-8"))["checkpoints"]
    excluded = next((point["excluded"] for point in points if point["last_seq"] == size), [])
    with (
        TemporaryDirectory() as tmp,
        closing(create_dialogue(Path(tmp) / "db", name)) as db,
        patch.object(pipeline, "check_message", wraps=pipeline.check_message) as check,
    ):
        append_prefix(db, name, size)
        assert [call.args[1]["seq"] for call in check.call_args_list] == list(range(1, size + 1))
        corrections = db.execute("""
            SELECT later.message_id, earlier.message_id FROM corrections c
            JOIN sentences later ON later.id=c.later_sentence_id
            JOIN sentences earlier ON earlier.id=c.earlier_sentence_id
        """)
        assert sorted(map(tuple, corrections)) == sorted(
            (entry["by"], entry["message"]) for entry in excluded if entry["reason"] == "corrected"
        )
        replacements = db.execute("""
            SELECT old.message_id, old.status FROM sentences successor
            JOIN sentences old ON old.id=successor.replaced_id
        """)
        assert sorted(map(tuple, replacements)) == sorted(
            (entry["message"], "replaced") for entry in excluded if entry["reason"] == "replaced"
        )
