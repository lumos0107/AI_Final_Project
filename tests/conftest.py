from contextlib import closing

import pytest

from src.dialogue.db import create_dialogue


@pytest.fixture
def db(tmp_path):
    with closing(create_dialogue(tmp_path / "d", "d")) as conn:
        yield conn
