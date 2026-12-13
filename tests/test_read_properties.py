import json
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from dialogue_samples import DEMOS, append_prefix, demo_prefixes
from hypothesis import example, given, settings
from hypothesis import strategies as st

from src.dialogue.db import create_dialogue
from src.dialogue.pipeline import prepare_context
from src.dialogue.validation import validate_read


def scalar_fields(value, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from scalar_fields(child, (*path, key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from scalar_fields(child, (*path, index))
    else:
        yield path, value


@st.composite
def edited_reads(draw):
    name, size = draw(demo_prefixes(min_size=1))
    fields = list(scalar_fields(DEMOS[name][1][size - 1]))
    path, original = draw(st.sampled_from(fields))
    replacement = draw(
        st.one_of(
            st.just(original),
            st.sampled_from([value for _, value in fields]),
            st.none(),
            st.booleans(),
            st.integers(),
            st.floats(allow_nan=False, allow_infinity=False),
            st.text(max_size=30),
            st.just([]),
            st.just({}),
        )
    )
    return name, size, path, replacement


@settings(max_examples=60, deadline=None)
@given(edit=edited_reads())
@example(edit=("mt", 1, ("items", 0, "speaker"), "p1"))
@example(edit=("mt", 1, ("new_entities", "events", 0, "ref"), []))
@example(edit=("table_instruction", 4, ("items", 0, "evidence", 0, "quote"), ""))
@example(edit=("pottery_fee", 4, ("revisions", 0, "prior", "message"), {}))
def test_validate_read_accounts_for_each_entry(edit):
    name, size, path, replacement = edit
    messages, replies = DEMOS[name]
    read = deepcopy(replies[size - 1])
    parent = read
    for key in path[:-1]:
        parent = parent[key]
    original = parent[path[-1]]
    parent[path[-1]] = replacement
    with TemporaryDirectory() as tmp, closing(create_dialogue(Path(tmp) / "db", name)) as db:
        append_prefix(db, name, size - 1)
        context, groups, _, _ = prepare_context(db, **messages[size - 1])
        checked = validate_read(json.dumps(read), context, groups)

    assert checked.errors == [{"path": h["path"], "reason": h["reason"]} for h in checked.holds]
    for hold in checked.holds:
        assert hold["message"] == f"m{size}" and hold["reason"]
        assert hold["path"].startswith(hold["owner"])
    for group, accepted in (("items", checked.items), ("revisions", checked.revisions)):
        rejected = sum(hold["owner"].startswith(group + "[") for hold in checked.holds)
        assert len(accepted) + rejected == len(read[group])

    if type(original) is type(replacement) and original == replacement:
        assert not checked.errors
    if isinstance(replacement, (list, dict)):
        # 고정 응답의 스칼라 칸에는 배열이나 객체가 올 수 없다.
        owner = (
            f"new_entities.{path[1]}[{path[2]}]"
            if path[0] == "new_entities"
            else f"{path[0]}[{path[1]}]"
        )
        assert owner in [hold["owner"] for hold in checked.holds]
