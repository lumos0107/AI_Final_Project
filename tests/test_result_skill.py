"""결과물 Skill(6-16)이 수업의 Skill 형식을 지키고, 서버에 있는 도구만 가리키는지 확인한다."""

import re
from pathlib import Path

from test_mcp_server import TOOLS

SKILL = Path(__file__).parents[1] / "skills" / "dialogue-propositions"


def front_matter(text):
    assert text.startswith("---\n")
    head, body = text[4:].split("\n---\n", 1)
    fields = dict(line.split(": ", 1) for line in head.splitlines())
    return fields, body


def test_front_matter_follows_the_skill_format():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    fields, body = front_matter(text)
    assert set(fields) == {"name", "description"}
    assert fields["name"] == SKILL.name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", fields["name"]) and len(fields["name"]) <= 64
    assert 1 <= len(fields["description"]) <= 1024
    assert "쓴다" in fields["description"]  # 무엇을 하는지와 언제 쓰는지를 모두 적는다
    assert len(text.splitlines()) < 500


def test_links_and_tool_names_point_to_what_exists():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)]+)\)", text):
        assert (SKILL / link).is_file(), link
    mentioned = set(re.findall(r"`([a-z_]+)`", text))
    assert {"add_message", "get_active_premises", "ask", "list_dialogues"} <= mentioned & TOOLS
    called = set(re.findall(r"`([a-z_]+)\(", text)) | set(re.findall(r"→ `([a-z_]+)`", text))
    assert called <= TOOLS, called - TOOLS
