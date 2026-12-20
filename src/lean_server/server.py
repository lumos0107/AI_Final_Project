"""올려 두고 쓰는 Lean 검증 MCP 서버. 대화도 열쇠도 받지 않는다.

도구는 하나다. 대화 명제 분석 MCP 서버가 만든 Lean 파일 글을 받아 실행하고 Lean 출력을 돌려준다.
대화 DB는 쓰는 사람의 PC에 남고, 여기로 오는 것은 원자 ID로 적힌 식뿐이다.
아무 Lean 코드나 실행하지 않도록, 우리 서버가 만드는 꼴의 파일만 받는다.
"""

import re

import anyio
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from src.reason.lean import END, TIMEOUT, run_lean

PATH = "/mcp"
TOOL = "verify_lean"
MAX_SOURCE = 400_000
GUIDE = """Lean 검증만 하는 서버. 대화 명제 분석 MCP 서버(dialogue-propositions)가 --lean 옵션에
이 주소를 받아 부른다. 사람이나 에이전트가 직접 부를 도구는 없다."""

WORD = r"[A-Za-z_][A-Za-z0-9_]*"
NAME = rf"(?:{WORD}|«[A-Za-z0-9_]+»)"
# 식은 낱말 단위로만 받는다. 이름, 숫자, 비트벡터 숫자(1#2), 괄호와 Bool·비트벡터 연산 기호다.
# #은 비트벡터 숫자 안에만 온다. 점, 따옴표, 명령(#eval 등)은 올 수 없다.
TOKEN = rf"(?:{NAME}|[0-9]+#[0-9]+|[0-9]+|&&|\|\||==|[()!≤+])"
EXPR = rf"{TOKEN}(?: ?{TOKEN})*"
# 식에 올 수 있는 낱말은 이것과 그 정리에서 선언한 원자 이름뿐이다.
EXPR_WORDS = frozenset(("true", "false", "bif", "then", "else", "decide"))
# 정리와 원자 이름으로 쓰면 Lean이 명령이나 예약어로 읽을 수 있는 낱말.
RESERVED = EXPR_WORDS | frozenset(
    """open import set_option namespace section end def theorem lemma example abbrev instance
    structure class inductive axiom variable universe macro macro_rules syntax elab elab_rules
    notation infix infixl infixr prefix postfix attribute initialize builtin_initialize run_cmd
    run_elab run_meta mutual deriving private protected noncomputable partial unsafe opaque export
    in at by do fun let have show match with from if where local scoped omit include exact calc
    nomatch nofun native_decide bv_decide dbg_trace implemented_by extern sorry Bool False True
    Type Prop Sort
    assert_not_exists assert_not_imported binder_predicate builtin_cbv_simproc
    builtin_cbv_simproc_decl builtin_dsimproc builtin_dsimproc_decl builtin_grind_propagator
    builtin_simproc builtin_simproc_decl cbv_simproc cbv_simproc_decl coinductive
    declare_bitwise_int_theorems declare_bitwise_uint_theorems declare_decidable_int_quantifiers
    declare_decidable_uint_quantifiers declare_int_theorems declare_simp_like_tactic
    declare_syntax_cat declare_uint_theorems deprecated_module deprecated_syntax docs_to_verso
    dsimproc dsimproc_decl grind_annotated grind_pattern grind_propagator init_grind_norm
    init_quot meta nonrec norm_cast_add_elim public recall recommended_spelling
    register_error_explanation register_sym_dsimp register_sym_simp register_tactic_tag seal
    set_library_suggestions simproc simproc_decl tactic_extension unif_hint unlock_limits unseal
    with_weak_namespace""".split()
)
HEAD = ("import Std.Tactic.BVDecide", "", "#eval Lean.versionString", "")
COMMENT = re.compile(r"(?:-- [^\r]*)?")
THEOREM = re.compile(rf"theorem (?P<name>{WORD})(?: :)?")
BINDER = re.compile(rf"    \((?P<names>{NAME}(?: {NAME})*) : Bool\)")
FORMULAS = [
    re.compile(pattern)
    for pattern in (
        rf"    \(H[0-9]+ : (?P<expr>{EXPR}) = true\)",
        rf"    : (?:False|(?P<expr>{EXPR}) = true) := by bv_decide",
        rf"    (?:\(|&& )(?P<expr>{EXPR})(?:\) = true := by decide)?",
    )
]


def accepted(line, declared):
    """받는 꼴의 줄이면 그 정리에서 쓸 수 있는 원자 이름 묶음을, 아니면 None을 돌려준다."""
    if COMMENT.fullmatch(line):
        return declared
    if match := THEOREM.fullmatch(line):
        return set() if match["name"] not in RESERVED else None
    if match := BINDER.fullmatch(line):
        # «open»을 선언해도 식에서 open을 쓸 수 없도록 «»까지 그대로 비교한다.
        names = set(match["names"].split())
        return names if names.isdisjoint(RESERVED) else None
    for pattern in FORMULAS:
        if (match := pattern.fullmatch(line)) and all(
            name in declared or name in EXPR_WORDS for name in re.findall(NAME, match["expr"] or "")
        ):
            return declared
    return None


def refusal(source):
    """받을 수 없는 Lean 파일이면 까닭을, 받을 수 있으면 None을 돌려준다."""
    if not isinstance(source, str) or len(source) > MAX_SOURCE:
        return "Lean 파일이 너무 깁니다"
    lines = source.split("\n")
    if tuple(lines[: len(HEAD)]) != HEAD or lines[-1] != f'#eval "{END}"':
        return "이 서버가 받는 꼴의 Lean 파일이 아닙니다"
    declared = set()
    for number, line in enumerate(lines[len(HEAD) : -1], len(HEAD) + 1):
        declared = accepted(line, declared)
        if declared is None:
            return f"이 서버가 받는 꼴의 Lean 파일이 아닙니다({number}번째 줄)"
    return None


def make_server(lean=run_lean):
    mcp = MCPServer("dialogue-lean", instructions=GUIDE)
    one_at_a_time = anyio.Lock()

    @mcp.tool(name=TOOL)
    async def verify_lean(source: str) -> dict:
        """대화 명제 분석 서버가 만든 Lean 파일 글을 실행하고 Lean 출력(JSON 줄)을 돌려준다.

        timed_out이 true면 Lean이 시간 안에 끝나지 않은 것이고 output은 비어 있다.
        """
        problem = refusal(source)
        if problem:
            raise ToolError(problem)
        async with one_at_a_time:
            output = await anyio.to_thread.run_sync(lean, source, TIMEOUT)
        return dict(output=output or "", timed_out=output is None)

    return mcp


def http_app(server):
    """서버를 ASGI 앱으로 만든다. /healthz는 살아 있는지만 답한다."""
    # 요청마다 따로 답한다(세션과 흘려보내기 없음).
    # 바깥 주소로 받으므로 로컬 개발용 Host 검사는 끈다.
    inner = server.streamable_http_app(
        streamable_http_path=PATH,
        json_response=True,
        stateless_http=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )

    async def alive(request):
        return JSONResponse(dict(status="ok"))

    return Starlette(
        routes=[Route("/healthz", alive), Mount("/", app=inner)],
        lifespan=inner.router.lifespan_context,
    )
