import subprocess
from pathlib import Path
from runpy import run_path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1] / ".claude/skills/dev-stage-check/scripts/check_stage.py"
)


@pytest.fixture(scope="module")
def history(tmp_path_factory):
    repo = tmp_path_factory.mktemp("stage-history")

    def git(*args):
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgSign=false",
                *args,
            ],
            cwd=repo,
            check=True,
            capture_output=True,
        )

    git("init", "-q", "-b", "base")
    docs = repo / "docs"
    docs.mkdir()
    (docs / "base-only.md").write_text("old-marker\n", encoding="utf-8")
    git("add", "docs")
    git("commit", "-qm", "common")
    git("branch", "target")

    (docs / "base-only.md").write_text("base updated\n", encoding="utf-8")
    git("commit", "-qam", "modify only on base")
    git("switch", "target")
    git("commit", "--allow-empty", "-qm", "target without document changes")
    git("tag", "clean-target")
    (docs / "approved.md").write_text("target-marker\n", encoding="utf-8")
    (docs / "pending.md").write_text("other change\n", encoding="utf-8")
    git("add", "docs")
    git("commit", "-qm", "add target documents")
    return repo


@pytest.fixture
def compare(history, capsys):
    checker = run_path(str(SCRIPT))

    def compare_changes(target, **options):
        results = checker["Results"]()
        checker["check_changes"](
            history, "base", target, ["old-marker", "target-marker"], results, **options
        )
        return capsys.readouterr().out.splitlines()

    return compare_changes


def test_base_only_change_is_absent_from_both_checks(compare):
    assert compare("clean-target") == [
        "[통과] 손정답·데모 대화·문서 변경 | 0개",
        "[통과] 추가된 줄의 금지 낱말 | 0줄",
    ]


@pytest.mark.parametrize(
    ("allowed_paths", "expected"),
    [
        ([], "[실패] 손정답·데모 대화·문서 변경 | docs/approved.md, docs/pending.md"),
        (
            ["docs/approved.md", "docs/", "docs/*.md", "./docs/pending.md", "docs/missing.md"],
            "[실패] 손정답·데모 대화·문서 변경 | docs/pending.md | 허용 docs/approved.md",
        ),
        (
            ["docs/approved.md", "docs/pending.md"],
            "[통과] 손정답·데모 대화·문서 변경 | 허용 docs/approved.md, docs/pending.md",
        ),
    ],
)
def test_target_paths_and_forbidden_lines(compare, allowed_paths, expected):
    assert compare("target", allowed_paths=allowed_paths) == [
        expected,
        "[실패] 추가된 줄의 금지 낱말 | 1줄",
    ]
