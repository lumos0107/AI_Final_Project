"""앱 화면 스크립트(app.js)가 대화를 바꾸는 사이에 늦게 온 응답을 어디에 넣는지 확인한다."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
CHECK = Path(__file__).parent / "data" / "app_screen_check.js"
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node 명령이 없습니다")


@needs_node
def test_late_replies_stay_with_the_dialogue_that_asked():
    done = subprocess.run(
        [shutil.which("node"), str(CHECK), str(ROOT / "src/app/web/app.js")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == dict(
        result_shown_on_other_dialogue=None,
        current="B",
        view="B",
        result_on_same_dialogue="B",
    )
