"""Claude Code 플러그인 설정이 저장소에 있는 Skill과 실행 이름을 가리키는지 확인한다."""

import json
import tomllib
from pathlib import Path
from types import SimpleNamespace

from test_result_skill import front_matter

from src.interface.core import lean_choice

ROOT = Path(__file__).parents[1]
PLUGIN = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
MARKET = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_marketplace_lists_this_plugin_from_the_repository_root():
    (listed,) = MARKET["plugins"]
    assert listed["name"] == PLUGIN["name"] == MARKET["name"]
    assert listed["source"] == "./"
    assert listed["version"] == PLUGIN["version"] == PROJECT["project"]["version"]


def test_every_skill_in_the_plugin_follows_the_skill_format():
    folder = ROOT / PLUGIN["skills"]
    names = sorted(path.name for path in folder.iterdir() if path.is_dir())
    assert names == ["dialogue-propositions", "setup"]
    for name in names:
        fields, _ = front_matter((folder / name / "SKILL.md").read_text(encoding="utf-8"))
        assert fields["name"] == name
        assert 1 <= len(fields["description"]) <= 1024


def test_mcp_server_entry_runs_a_name_this_project_installs():
    (server,) = PLUGIN["mcpServers"].values()
    assert server["command"] == "uvx"
    args = server["args"]
    assert args[:2] == ["--from", "${CLAUDE_PLUGIN_ROOT}"]
    assert args[2] in PROJECT["project"]["scripts"]
    # 대화 DB는 쓰는 사람의 홈 폴더 아래에 둔다. Claude Code를 연 폴더마다 흩어지지 않는다.
    assert args[args.index("--dir") + 1].startswith("~/")
    # Lean 검증은 올려 둔 서버에 먼저 맡긴다. 닿지 않으면 이 PC의 Lean으로 돌아간다.
    assert lean_choice(args[args.index("--lean") + 1]).startswith("https://")


def test_dir_under_home_is_read_from_the_home_folder(tmp_path, monkeypatch):
    from src.mcp_server import __main__ as entry

    seen = []
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr(entry, "lean_runner", lambda name: name)
    monkeypatch.setattr(
        entry, "make_server", lambda folder, lean: seen.append(folder) or SimpleNamespace(run=int)
    )
    entry.main(["--dir", "~/.dialogue-propositions/dialogues", "--lean", "direct"])
    assert seen == [(tmp_path / ".dialogue-propositions" / "dialogues").resolve()]
    assert seen[0].is_dir()
