"""공개 예와 붙여 넣은 대화의 원문, 단순 문장, 명제식을 함께 보여 준다."""

import streamlit as st

from src import web_input as web
from src.formula.tree import FormatError

SOURCES = {
    "manual": "공개 MT 예 (손 칸)",
    "saved": "저장한 모델 출력",
    "local": "붙여 넣은 대화 + 로컬 모델",
    "openai": "붙여 넣은 대화 + OpenAI",
}
COST = (
    "첫 응답이 검사에 실패하면 같은 대화를 한 번 더 보냅니다. "
    "최대 두 번의 API 요청에 비용이 들 수 있습니다"
)
SEND = "공개 MT나 지어낸 대화이며, 이 대화와 사람 목록을 OpenAI에 보내는 데 동의합니다"
EMPTY = {"question": "질문", "greeting": "인사", "other": "범위 밖", "merged": "묶음"}
STATUS = {
    "ok": "검사 완료",
    "all_validation_held": "모든 항목이 검사에서 보류됨",
    "questions_only": "질문만 있는 대화",
    "processing_failed": "처리 실패",
}


def show_view(view):
    h = view.header
    st.subheader(h["source"])
    if h.get("filename"):
        st.text(h["filename"])
    st.text(
        f"{h['method']} 방식 · 요청 모델 {h['requested']} · 응답 모델 {h['response']} "
        f"· 지시문 {h['prompt']}"
    )
    if h["status"]:
        when = "저장 당시" if h.get("filename") else "이번 실행"
        st.caption(f"{STATUS[h['status']]} · {when} 시도 {len(h['attempts'])}회")
        for i, a in enumerate(h["attempts"], 1):
            tokens = ["미제공" if a[k] is None else str(a[k]) for k in ("input", "output")]
            outcome = "응답 전 실패"
            if a["response"] is not None:
                check = "검사 실패" if a["failed"] else "검사 통과"
                outcome = f"응답 받음 · {a['response']} · {check}"
            st.text(
                f"{i}차 · {outcome} · {a['seconds']:.2f}초 · "
                f"입력 토큰 {tokens[0]} · 출력 토큰 {tokens[1]}"
            )
    if view.error:
        st.error(view.error)
    if h["method"] == "직접":
        st.caption("직접 방식: 단순 문장 없음")
    left, _ = st.columns([4, 1])
    with left:
        for row in view.rows:
            original, details = st.columns([1, 1])
            original.text(f"{row['id']} {row['name']}: {row['text']}")
            with details:
                if empty := row["empty"]:
                    st.text(EMPTY[empty["reason"]])
                    if empty["note"]:
                        st.text(empty["note"])
                    if empty["merged_into"]:
                        st.text(f"합친 곳: {empty['merged_into']}")
                for item in row["items"]:
                    if item["kind"] == "premise":
                        if item["sentence"] is not None:
                            st.text(item["sentence"])
                    elif item["kind"] == "held":
                        st.text(f"보류 · {item['reason']}")
                    else:
                        st.text("적용할 금액 문턱 없음")
                    hearsay = "전언" if item["hearsay"] else "전언 아님"
                    st.caption(f"{item['id']} · 근거 {', '.join(item['evidence'])} · {hearsay}")
                    if item["kind"] == "premise":
                        with st.expander(f"{item['id']} 명제식"):
                            st.text(item["formula"])
                for reason in row["row_held"]:
                    st.text(f"메시지 보류 · {reason}")
            st.divider()


def public_input():
    try:
        return web.mt_input()
    except Exception:
        st.error("입력 파일 · 공개 MT 자료를 확인해 주세요.")
        return None


def edit_inputs(previous):
    state = st.session_state
    reset = st.button("공개 MT로 채우기")
    if reset or "draft_rows" not in state:
        pair = public_input()
        if pair is not None:
            state.draft_rows = web.editor_rows(pair["people"])
            state.draft_text = pair["chat_text"]
        elif "draft_rows" not in state:
            state.draft_rows = [dict(id="", name="", aliases="", target=False, external=False)]
            state.draft_text = ""
    if reset or previous not in ("local", "openai") or "editor_base" not in state:
        state.editor_base = state.draft_rows
        state.chat_widget = state.draft_text
        state.editor_version = state.get("editor_version", 0) + 1
    text = st.text_area(
        "대화 원문",
        key="chat_widget",
        height=160,
    )
    st.caption(
        "기본 꼴  지현: 수빈이 가면 나도 감\n\n카카오톡 PC  [지현] [오후 3:00] 수빈이 가면 나도 감"
    )
    st.markdown("**사람 목록**")
    rows = st.data_editor(
        state.editor_base,
        num_rows="dynamic",
        hide_index=True,
        key=f"people_{state.editor_version}",
        column_config={
            "aliases": st.column_config.TextColumn("aliases", help='별명은 ["별명"]처럼 적습니다.'),
            "target": st.column_config.CheckboxColumn("target", default=False),
            "external": st.column_config.CheckboxColumn("external", default=False),
        },
    )
    state.draft_text, state.draft_rows = text, rows
    return text, rows, reset


class InterruptedRun(Exception):
    pass


class SessionClient:
    """첫째와 둘째 요청 직전에 현재 세션의 제출인지 확인한다."""

    def __init__(self, client, key, token):
        self.client = client
        self.model = client.model
        self.key = key
        self.token = token

    def call(self, *, messages, schema):
        if st.session_state.live_runs.get(self.key) is not self.token:
            raise InterruptedRun
        return self.client.call(messages=messages, schema=schema)


def pasted(source, previous):
    state = st.session_state
    runs = state.live_runs
    text, rows, reset = edit_inputs(previous)
    model = web.MODEL if source == "local" else web.API_MODEL
    editing = web.input_key(source, "칸", model, web.PROMPT_VERSION, text, rows)
    if reset or editing != state.get("editing"):
        state.consent_epoch += 1
        state.editing = editing
    key = None
    dialogue = None
    try:
        dialogue, people = web.read_editor_dialogue(text, rows)
        key = web.input_key(source, "칸", model, web.PROMPT_VERSION, text, people)
    except FormatError as error:
        input_error = str(error)
    except Exception:
        # 변환 자체가 실패해도 편집 중인 입력에 실패를 기록한다.
        key = editing
    if key is not None and runs.get(editing):
        key = editing
    entry = runs.get(key)
    status = entry.get("status")
    retry = status in ("failed", "interrupted")
    allowed = True
    if source == "openai":
        cost = st.checkbox(COST, key=f"cost_{state.consent_epoch}")
        send = st.checkbox(SEND, key=f"send_{state.consent_epoch}")
        allowed = cost and send
    elif retry:
        allowed = st.checkbox(
            "이 대화를 로컬 모델로 다시 보냅니다", key=f"retry_{state.consent_epoch}"
        )
    if status == "interrupted":
        st.warning("중단됨 · 이전 실행의 완료를 확인할 수 없습니다.")
    clicked = st.button(
        "다시 시도" if retry else "분석 실행",
        key=f"submit_{state.consent_epoch}",
        type="primary",
        disabled=not allowed or status in ("running", "success"),
    )
    if clicked and allowed and status not in ("running", "success"):
        if key is None:
            st.error("입력을 확인해 주세요.")
            st.text(input_error)
            return
        state.consent_epoch += 1
        token = runs.begin(key, retry)
        if token is None:
            return
        result = {"status": "failed", "error": "제출한 대화를 처리하지 못했습니다."}
        with st.spinner("대화를 분석하고 있습니다"):
            try:
                if dialogue is not None:
                    client = SessionClient(web.make_client(source), key, token)
                    view = web.run_pasted(dialogue, client, source)
                    result = {"status": "failed" if view.error else "success", "view": view}
            except InterruptedRun:
                return
            except Exception:
                pass  # 예외의 원문은 기록하거나 표시하지 않는다.
            # 스피너 종료와 세션 위젯 접근은 중단 지점이므로 그 전에 세션의 결과를 기록한다.
            committed = runs.finish(key, token, result)
        if committed:
            st.rerun()
        return
    if error := entry.get("error"):
        st.error(error)
    if view := entry.get("view"):
        show_view(view)


def main():
    st.set_page_config(page_title="대화 분석", layout="wide")
    st.title("대화 분석")
    state = st.session_state
    state.setdefault("runs", {})
    state.setdefault("consent_epoch", 0)
    state.setdefault("live_runs", web.LiveRuns()).interrupt_running()
    sources = list(SOURCES) if web.api_available() else ["manual", "saved", "local"]
    previous = state.get("source_id")
    if previous == "openai" and "openai" not in sources:
        st.error("OpenAI 설정 파일을 확인해 주세요.")
        state.source_widget = "manual"
    source = st.selectbox("출처", sources, format_func=SOURCES.get, key="source_widget")
    state.source_id = source
    if source in ("local", "openai"):
        pasted(source, previous)
        return
    state.editing = None
    pair = public_input()
    if pair is None:
        return
    saved = st.selectbox("저장본", list(web.SNAPSHOTS)) if source == "saved" else None
    with st.expander("대화 원문과 사람 목록"):
        st.text(pair["chat_text"])
        st.dataframe(web.editor_rows(pair["people"]), hide_index=True)
    method, model, prompt = web.SNAPSHOTS[saved] if saved else ("칸", None, None)
    key = web.input_key(source, method, model, prompt, pair["chat_text"], pair["people"], saved)
    entry = state.runs.get(key)
    if entry is None or entry["status"] == "failed" and st.button("저장본 다시 읽기"):
        try:
            state.runs[key] = {"status": "success", "view": web.load_mt_view(pair, saved)}
        except Exception as error:
            reasons = {
                "snapshot.case_id": "다른 사례의 저장본입니다",
                "snapshot.chat_text": "저장된 원문이 공개 MT와 다릅니다",
                "snapshot.people": "저장된 사람 목록이나 순서가 공개 MT와 다릅니다",
            }
            message = "입력 파일 · 공개 MT 자료를 확인해 주세요."
            if isinstance(error, FormatError) and error.path in reasons:
                message = f"{error.path} · {reasons[error.path]}"
            state.runs[key] = {"status": "failed", "error": message}
            if entry is None:
                st.rerun()
    entry = state.runs[key]
    if entry["status"] == "failed":
        st.error(entry["error"])
    else:
        show_view(entry["view"])


if __name__ == "__main__":
    main()
