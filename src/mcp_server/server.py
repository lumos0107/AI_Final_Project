"""대화 명제 분석 MCP 서버. LLM을 부르지 않는다.

메시지 읽기와 식 세우기는 연결한 에이전트가 한다. 도구가 "need_read"나 "need_formulation"을
돌려주면, 에이전트는 함께 온 지시문과 입력을 읽고 출력 형식(schema)에 맞는 JSON을 만들어
같은 도구를 다시 부를 때 reads나 formulations 끝에 더해 낸다. 서버는 그것을 앱과 같은
규칙으로 검사하고, 처리하고, LLM 기록에 남긴다.
"""

import functools
import inspect
import json
import sqlite3
from contextvars import ContextVar
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError

from src.dialogue.db import InputError
from src.interface import core
from src.interface.core import DIALOGUE_ID
from src.interface.scripted import NeedReply, ScriptedReader, request_data
from src.mcp_server.http import user_of
from src.reason.lean import run_lean
from src.reason.tables import TooManyAtoms

GUIDE = """대화(여러 사람이 주고받은 말, LLM 세션 포함)를 메시지마다 명제로 저장하고,
명제 계산과 Lean 검증으로 무엇이 정해졌는지 근거 메시지와 함께 알려 준다.
순서: create_dialogue → add_message(메시지마다) → get_active_premises / judge_dialogue / ask.
add_message와 ask가 need_read·need_formulation을 돌려주면 instructions와 input을 읽고
schema에 맞는 JSON을 만들어, 같은 인자에 reads·formulations와 받은 request_id를 더해 다시 부른다.
stale이 true로 오면 그 사이 대화가 바뀐 것이니, 앞 답을 버리고 새 input으로 다시 읽는다.
결론은 직접 짓지 말고 도구가 돌려준 판정과 근거 메시지를 그대로 전한다."""


def need(kind, error):
    req = request_data(error.request)
    system, user, *rest = req["messages"]
    return dict(
        status=kind,
        request_id=req["request_id"],
        stale=error.stale,
        attempt=req["attempt"],
        instructions=system["content"],
        input=json.loads(user["content"]),
        retry=[dict(role=m["role"], content=m["content"]) for m in rest],
        schema=req["schema"],
    )


def without_source(result):
    if isinstance(result.get("lean"), dict):
        result["lean"].pop("source", None)
    return result


def explained(func):
    """입력이나 DB 때문에 못 한 일은 까닭을 그대로 에이전트에게 알린다."""

    @functools.wraps(func)
    def run(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (InputError, TooManyAtoms, OSError, ValueError, sqlite3.Error) as error:
            raise ToolError(str(error)) from error

    return run


def make_server(folder: Path, lean=run_lean, users=None):
    """users(이름 → 열쇠)를 주면 요청의 열쇠로 사람을 가려, 저마다 folder 아래 자기 폴더만 쓴다."""
    base = Path(folder)
    mcp = MCPServer("dialogue-propositions", instructions=GUIDE)
    mcp.users = users
    here = ContextVar("dialogue_folder")

    def tool(func):
        """도구를 부를 때마다 그 요청이 쓸 대화 폴더를 정해 둔다."""

        @explained
        @functools.wraps(func)
        def inner(*args, ctx, **kwargs):
            mark = here.set(folder_for(ctx))
            try:
                return func(*args, **kwargs)
            finally:
                here.reset(mark)

        # 요청 정보(ctx)를 받는다고 밝혀 둔다. 도구의 인자 목록에는 나오지 않는다.
        def run(*args, **kwargs):
            return inner(*args, **kwargs)

        functools.update_wrapper(run, func)

        shown = inspect.signature(func)
        extra = inspect.Parameter("ctx", inspect.Parameter.KEYWORD_ONLY, annotation=Context)
        run.__signature__ = shown.replace(parameters=[*shown.parameters.values(), extra])
        run.__annotations__ = func.__annotations__ | dict(ctx=Context)
        return mcp.tool()(run)

    def folder_for(ctx):
        if users is None:
            return base
        name = user_of(ctx.headers, users)
        if name is None:
            raise InputError("열쇠가 없거나 틀립니다")
        mine = base / name
        mine.mkdir(parents=True, exist_ok=True)
        return mine

    def db_path(dialogue):
        if not isinstance(dialogue, str) or not DIALOGUE_ID.fullmatch(dialogue):
            raise InputError("대화 이름은 영문, 숫자, _, - 로 64자까지 씁니다")
        return here.get() / f"{dialogue}.sqlite"

    def existing(dialogue):
        path = db_path(dialogue)
        if not path.is_file():
            raise InputError(f"없는 대화입니다: {dialogue}. create_dialogue로 먼저 만드세요")
        return path

    @tool
    def list_dialogues() -> list[dict]:
        """대화 폴더에 있는 대화 목록과 메시지 수를 돌려준다.

        다른 도구의 dialogue에는 name(파일 이름)을 넘긴다. dialogue_id는 DB 안에 적힌 ID다.
        """
        found = []
        for path in sorted(here.get().glob("*.sqlite")):
            try:
                row = core.summary(path)
            except InputError, OSError, sqlite3.Error:
                continue
            row.pop("path")
            found.append(dict(name=path.stem) | row)
        return found

    @tool
    def create_dialogue(dialogue: str) -> dict:
        """새 대화를 만든다. dialogue는 대화 이름(영문, 숫자, _, -)이다."""
        result = core.create(db_path(dialogue), dialogue)
        result.pop("path")
        return result

    @tool
    def add_message(
        dialogue: str,
        speaker: str,
        text: str,
        role: str = "human",
        reads: list[dict | str] | None = None,
        request_id: str | None = None,
        model: str = "agent",
    ) -> dict:
        """대화 끝에 메시지 하나를 넣는다. role은 human(사람), llm(LLM 답변), tool(도구 출력).

        처음에는 reads 없이 부른다. status가 need_read이면 instructions(읽는 규칙)와
        input(메시지와 앞 문맥)을 읽고 schema에 맞는 JSON을 만들어, 같은 인자에 reads=[그 JSON]과
        받은 request_id를 더해 다시 부른다. retry가 있으면 앞 답의 오류이니 고친 JSON을 reads 끝에
        더하고 request_id는 새로 받은 것을 넘긴다. stale이 true면 그 사이 대화가 바뀌어 낸 답을
        쓰지 않은 것이니, reads를 비우고 새 input으로 다시 읽는다.
        model에는 읽은 모델의 이름을 적는다. 결과의 status가 processed면 넣기가 끝난 것이다.
        """
        reader = ScriptedReader(reads or [], model, request_id)
        try:
            return core.add_message(existing(dialogue), speaker, text, reader=reader, role=role)
        except NeedReply as error:
            return need("need_read", error)

    @tool
    def get_messages(dialogue: str, from_seq: int = 1) -> list[dict]:
        """메시지마다 원문과 그 자리의 문장, 단순 문장, 명제식, 빌려 온 곳, 보류를 돌려준다."""
        return [m for m in core.messages(existing(dialogue)) if m["seq"] >= from_seq]

    @tool
    def get_active_premises(dialogue: str) -> dict:
        """지금 유효한 활성 명제(정정, 묶음, 풀린 보류 반영)를 근거 메시지와 함께 돌려준다.

        세션이 요약(compact)된 뒤 앞에서 정한 것과 바로잡은 것을 다시 꺼낼 때 쓴다.
        dropped는 빠진 문장과 까닭(corrected 정정됨, replaced 대체됨, dependency 기댄 문장이 빠짐),
        atoms는 원자 ID와 한글 뜻의 대응표다.
        """
        return core.active(existing(dialogue))

    @tool
    def judge_dialogue(dialogue: str) -> dict:
        """요청 없이 판정할 대상을 모두 판정한다(확정 참, 확정 거짓, 미정).

        전해 들은 말을 넣은 결과(on)와 뺀 결과(off), 바뀐 대상(changed_targets),
        근거 메시지, Lean 검증 결과와 반례를 함께 돌려준다. Lean 검증이 통과하지 못하면
        status가 verification_failed이고 판정은 돌려주지 않는다.
        """
        return without_source(core.judge(existing(dialogue), lean))

    @tool
    def ask(
        dialogue: str,
        request: str,
        formulations: list[dict | str] | None = None,
        request_id: str | None = None,
        model: str = "agent",
    ) -> dict:
        """요청 문장(예: "결국 누가 가?")을 식으로 세워 계산하고 Lean으로 검증한다.

        처음에는 formulations 없이 부른다. status가 need_formulation이면 instructions와
        input(요청, 원자 목록, 활성 명제)을 읽고 schema에 맞는 식 JSON을 만들어, 같은 인자에
        formulations=[그 식]과 받은 request_id를 더해 다시 부른다. retry가 있으면 앞 식이 검사나
        Lean에서 떨어진 것이니 고친 식을 formulations 끝에 더하고 request_id는 새로 받은 것을
        넘긴다. stale이 true면 그 사이 대화가 바뀐 것이니 formulations를 비우고 다시 세운다.
        결과의 formulation_text는 세운 식을 쉬운 문장으로 적은 것이니 사용자에게 함께 보여 준다.
        """
        formulator = ScriptedReader(formulations or [], model, request_id)
        try:
            return without_source(
                core.ask(existing(dialogue), request, formulator=formulator, runner=lean)
            )
        except NeedReply as error:
            return need("need_formulation", error)

    @tool
    def check_formula(dialogue: str, formulation: dict) -> dict:
        """세운 식을 직접 넣어 계산하고 Lean으로 검증한다. 형식은 ask의 schema와 같다."""
        return without_source(core.formula(existing(dialogue), formulation, lean))

    @tool
    def find_condition(dialogue: str, atom: str) -> dict:
        """미정인 원자가 참으로 확정되려면 무엇이 더 정해져야 하는지 근거 메시지와 함께 찾는다."""
        return without_source(core.condition(existing(dialogue), atom, lean))

    return mcp
