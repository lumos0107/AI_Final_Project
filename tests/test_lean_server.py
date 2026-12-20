"""올려 두는 Lean 검증 서버와, 그 서버에 검증을 맡기는 실행기(RemoteLean)를 확인한다."""

import random
import socket
import threading
import time
from contextlib import closing

import pytest
import uvicorn
from dialogue_samples import DEMOS, append_prefix
from hypothesis import given, settings
from hypothesis import strategies as st
from test_reason_lean import needs_lean
from test_reason_rules import random_tree

from src.dialogue.db import create_dialogue
from src.formula.tree import Atom, Count, Operation
from src.interface import core
from src.lean_server.server import MAX_SOURCE, PATH, http_app, make_server, refusal
from src.reason.lean import END, Claim, lean_source, run_lean
from src.reason.lean_mcp import McpLean
from src.reason.lean_remote import RemoteLean


def serve(lean):
    """서버를 빈 포트에 띄운다. (주소, 끄는 함수)를 돌려준다."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    app = http_app(make_server(lean))
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    assert server.started

    def stop():
        server.should_exit = True
        thread.join(10)

    return f"http://127.0.0.1:{port}{PATH}", stop


@pytest.fixture
def remote():
    """받은 Lean 파일을 적어 두고 정해 둔 출력을 돌려주는 서버."""
    seen, answer, stops = [], dict(output="lean output"), []

    def lean(source, timeout):
        seen.append(source)
        return answer["output"]

    url, stop = serve(lean)
    stops.append(stop)
    yield url, seen, answer
    stop()


def unused(source, timeout):
    raise AssertionError("이 PC의 Lean을 부르면 안 됩니다")


def a(name):
    return Atom(name)


SOURCE = lean_source(
    [
        Claim(
            "t1",
            "follows",
            (Operation("imp", (a("dlg_p1_go_e1"), a("x"))), a("dlg_p1_go_e1")),
            a("x"),
        ),
        Claim("t2", "clash", (a("x"), Operation("not", (a("x"),))), about="둘을 모두 지킬 수 없다"),
        Claim(
            "t3", "holds", (Operation("or", (a("x"), a("y"))), a("x")), values=dict(x=True, y=False)
        ),
        Claim(
            "t4",
            "follows",
            (Count((a("x"), a("y"), a("z")), "ge", 2),),
            Operation("iff", (a("x"), a("x"))),
        ),
        Claim("t5", "holds", ()),
    ]
)[0]


def test_generated_source_is_accepted():
    assert refusal(SOURCE) is None


IDS = st.from_regex(r"[a-z][a-z0-9_]{0,12}", fullmatch=True)
ABOUT = st.text(st.characters(exclude_characters="\r\n", exclude_categories=["Cs"]), max_size=40)


@settings(max_examples=300, deadline=None)
@given(
    seed=st.integers(0, 2**32),
    names=st.lists(IDS, min_size=1, max_size=6, unique=True),
    abouts=st.lists(ABOUT, min_size=4, max_size=4),
)
def test_no_file_this_project_can_make_is_refused(seed, names, abouts):
    """원자 ID, 식, 확인 종류, 설명 글이 무엇이든 lean_source가 만든 파일은 받는다."""
    rng = random.Random(seed)
    claims = []
    for i, about in enumerate(abouts):
        premises = tuple(random_tree(rng, names, 3) for _ in range(rng.randint(0, 3)))
        kind = rng.choice(["holds", "follows", "clash"])
        if kind == "holds":
            values = {n: rng.random() < 0.5 for n in names}
            claims.append(
                Claim(f"on_{names[0]}_{i + 1}", kind, premises, values=values, about=about)
            )
        else:
            goal = random_tree(rng, names, 3) if kind == "follows" else None
            claims.append(Claim(f"off_{i + 1}", kind, premises, goal=goal, about=about))
    source = lean_source(claims)[0]
    assert len(source) > MAX_SOURCE or refusal(source) is None, source


@pytest.mark.parametrize("name", DEMOS)
def test_every_file_made_for_the_demos_is_accepted(tmp_path, name):
    sources = []

    def lean(source, timeout=None):
        sources.append(source)
        return None

    path = tmp_path / "demo"
    messages, _ = DEMOS[name]
    with closing(create_dialogue(path, name)) as db:
        append_prefix(db, name, len(messages))
    core.judge(path, lean)
    for atom in core.active(path)["atoms"]:
        core.condition(path, atom["id"], lean)
    assert sources
    assert [refusal(source) for source in sources] == [None] * len(sources)


@pytest.mark.parametrize(
    "line",
    [
        '#eval IO.FS.readFile "/etc/passwd"',
        "run_cmd Lean.logInfo (toString 1)",
        "import Lean",
        "open IO in",
        "theorem unlock_limits",
        "    (x set_library_suggestions : Bool)",
        "theorem t (x : Bool) : x = true := by exact?",
        "    (H1 : IO.getEnv = true)",
        '    (H1 : "a" = true)',
        "def f : IO Unit := pure ()",
        "initialize pure ()",
        "/- comment",
    ],
)
def test_other_lean_code_is_refused(line):
    lines = SOURCE.split("\n")
    assert refusal("\n".join(lines[:-1] + [line, lines[-1]])) is not None


@pytest.mark.parametrize(
    ("names", "formula"),
    [
        (
            "x «open» «IO» «in» «run_cmd» «bind» «currentDir» «println»",
            "(x) open IO in run_cmd bind currentDir println",
        ),
        ("«axiom»", ": axiom = true := by bv_decide"),
    ],
)
def test_quoted_names_cannot_be_used_unquoted(names, formula):
    lines = SOURCE.split("\n")
    lines[-1:-1] = ["theorem T", f"    ({names} : Bool)", f"    {formula}"]
    assert refusal("\n".join(lines)) is not None


@pytest.mark.parametrize(
    "inserted",
    [
        "x #eval 1",
        "#eval 1",
        "x open IO in x",
        "(set_option maxHeartbeats 0 in x)",
        "(by native_decide)",
        "(dlg_p1_go_e1 || run_cmd)",
        "(x || 1#2eval)",
        "(fun dlg_p1_go_e1 => dlg_p1_go_e1)",
    ],
)
def test_commands_inside_a_formula_line_are_refused(inserted):
    """식 줄 안에 명령이나 선언하지 않은 이름을 끼워 넣으면 받지 않는다."""
    lines = SOURCE.split("\n")
    index = next(i for i, line in enumerate(lines) if line.startswith("    (H1 : "))
    lines[index] = f"    (H1 : {inserted} = true)"
    assert refusal("\n".join(lines)) is not None


def test_names_must_be_declared_in_the_same_theorem():
    lines = SOURCE.split("\n")
    index = next(i for i, line in enumerate(lines) if line.startswith("    (H1 : "))
    lines[index] = "    (H1 : other_name = true)"
    assert refusal("\n".join(lines)) is not None


def test_changed_head_end_or_size_is_refused():
    lines = SOURCE.split("\n")
    assert refusal("\n".join(["import Lean"] + lines[1:])) is not None
    assert refusal("\n".join(lines[:-1] + ['#eval "done"'])) is not None
    assert refusal(SOURCE.replace("\n", "\r\n")) is not None
    assert refusal("\n".join(lines[:-1] + ["-- " + "가" * MAX_SOURCE, lines[-1]])) is not None
    assert refusal(None) is not None
    assert END in lines[-1]


def test_remote_runner_gets_the_server_output(remote):
    url, seen, _ = remote
    assert RemoteLean(url, fallback=unused)(SOURCE) == "lean output"
    assert seen == [SOURCE]


def test_remote_timeout_comes_back_as_none(remote):
    url, _, answer = remote
    answer["output"] = None
    assert RemoteLean(url, fallback=unused)(SOURCE) is None


def test_refused_file_is_not_run_and_falls_back(remote, capsys):
    url, seen, _ = remote
    bad = SOURCE.replace("#eval Lean.versionString", '#eval IO.getEnv "HOME"')
    assert RemoteLean(url, fallback=lambda source, timeout: "local")(bad) == "local"
    assert seen == []
    assert "Lean 검증 서버를 쓰지 못해" in capsys.readouterr().err


def test_unreachable_server_falls_back(capsys):
    url, stop = serve(unused)
    stop()
    assert RemoteLean(url, fallback=lambda source, timeout: "local")(SOURCE) == "local"
    assert "Lean 검증 서버를 쓰지 못해" in capsys.readouterr().err


def test_runner_is_remote_when_an_address_is_given():
    remote = core.lean_runner("https://example.invalid/mcp")
    assert isinstance(remote, RemoteLean)
    # 서버에 닿지 못하면 이 PC에서도 lean-lsp-mcp를 먼저 쓴다.
    assert isinstance(remote.fallback, McpLean)
    assert core.lean_choice("https://example.invalid/mcp") == "https://example.invalid/mcp"
    assert core.lean_choice("mcp") == "mcp"
    with pytest.raises(ValueError):
        core.lean_choice("ftp://example.invalid")


@needs_lean
def test_judgment_through_the_server_matches_the_local_one(tmp_path):
    """Lean을 서버 쪽에서만 실행해도 판정과 검증 결과가 같다. 대화 DB는 서버로 가지 않는다."""
    path = tmp_path / "demo"
    messages, _ = DEMOS["pottery_fee"]
    with closing(create_dialogue(path, "pottery_fee")) as db:
        append_prefix(db, "pottery_fee", len(messages))
    url, stop = serve(run_lean)
    try:
        through = core.judge(path, RemoteLean(url, fallback=unused))
    finally:
        stop()
    assert through == core.judge(path, run_lean)
    assert through["status"] == "answered" and through["lean"]["status"] == "passed"
