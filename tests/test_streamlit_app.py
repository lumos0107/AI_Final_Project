import io
import json
from copy import deepcopy
from pathlib import Path
from threading import Event, Thread

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest
from streamlit.testing.v1.errors import AppTestError

from src import web_input as web
from src.extract.client import ModelCallError

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app(web_guard):
    return AppTest.from_file(ROOT / "streamlit_app.py", default_timeout=15)


def choose(at, source):
    at.selectbox(key="source_widget").set_value(source).run()
    assert not at.exception


def button(at, label):
    return next(b for b in at.button if b.label == label)


def texts(at):
    return "\n".join(t.value for t in at.text)


def test_default_manual_mt(app):
    app.run()
    assert not app.exception and not app.error
    assert app.subheader[0].value == "손으로 쓴 칸"
    assert "수빈이 MT에 가면 지현이 MT에 간다" in texts(app)
    assert "모델 해당 없음" in texts(app)
    assert not app.text_area and not app.button


@pytest.mark.parametrize(
    "filename,method,message,formula,held",
    [
        (
            "mt_qwen2_5_7b.json",
            "칸",
            "m4",
            "(참인 수(민수의 MT 참석, 지현의 MT 참석, 수빈의 MT 참석)가 2명 이상 → 준호의 MT 참석)",
            ("m3", "채움은 첫 근거보다 앞선 메시지만 가리킵니다"),
        ),
        (
            "mt_direct_qwen2_5_7b.json",
            "직접",
            "m3",
            "(교수의 MT 참석 → 수빈의 MT 참석)",
            ("m5", "항목 상태와 결과 대상이 다릅니다"),
        ),
        ("api_runs/mt_slots_gpt.json", "칸", "m3", "(아님(교수의 MT 옴) → 수빈의 MT 감)", None),
        (
            "api_runs/mt_direct_gpt.json",
            "직접",
            "m3",
            "(아님(교수의 MT 참석) → 수빈의 MT 참석)",
            None,
        ),
    ],
)
def test_four_saved_sources(app, filename, method, message, formula, held):
    app.run()
    choose(app, "saved")
    app.selectbox[1].select(filename).run()
    assert not app.exception and not app.error and not app.button
    assert filename in texts(app) and method + " 방식" in texts(app)
    rows = {}
    for block in app.get("flex_container"):
        if len(block.children) == 2 and block[0].type == "column" and block[0][0].type == "text":
            rows[block[0][0].value.split()[0]] = block[1]
    (expander,) = rows[message].expander
    assert expander.label == f"{message}.s1 명제식" and expander.text[0].value == formula
    if held:
        row, reason = held
        assert (
            not rows[row].expander and "보류 ·" in texts(rows[row]) and reason in texts(rows[row])
        )
    assert bool([c for c in app.caption if c.value == "직접 방식: 단순 문장 없음"]) == (
        method == "직접"
    )
    assert any("저장 당시 시도" in c.value for c in app.caption)


@pytest.mark.parametrize("field", ["case_id", "chat_text", "people"])
def test_snapshot_pair_error(app, monkeypatch, field):
    app.run()
    pair = web.mt_input()
    if field == "people":
        pair["people"][0], pair["people"][1] = pair["people"][1], pair["people"][0]
    else:
        pair[field] += "가"
    monkeypatch.setattr(web, "mt_input", lambda: pair)
    choose(app, "saved")
    assert app.error[0].value.startswith(f"snapshot.{field} ·")


def test_submit_once_and_restore_input(app, monkeypatch, mt_output, scripted_client):
    other = deepcopy(mt_output)
    other_text = "수빈이 간다면 나도 갈게"
    other["messages"][1]["items"][0]["evidence"][0]["fragments"] = [other_text]
    client = scripted_client(mt_output, other)
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    assert len(client.calls) == 0
    original = app.text_area[0].value
    button(app, "분석 실행").click().run()
    assert not app.exception and button(app, "분석 실행").disabled and len(client.calls) == 1
    app.run()
    assert len(client.calls) == 1
    changed = original.replace("수빈이 가면 나도 감", other_text)
    app.text_area[0].set_value(changed).run()
    assert "로컬 Ollama" not in [s.value for s in app.subheader]
    button(app, "분석 실행").click().run()
    assert len(client.calls) == 2 and not app.exception
    app.text_area[0].set_value(original).run()
    assert button(app, "분석 실행").disabled and len(client.calls) == 2
    choose(app, "manual")
    choose(app, "local")
    assert app.text_area[0].value == original and button(app, "분석 실행").disabled


def test_validation_retry_and_explicit_resubmit(app, monkeypatch, mt_output, scripted_client):
    client = scripted_client(ModelCallError("private http body"), "{", mt_output)
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    button(app, "분석 실행").click().run()
    assert len(client.calls) == 1 and not app.exception
    assert "attempts[0]" in app.error[0].value and "private" not in str(app.error[0].value)
    assert button(app, "다시 시도").disabled
    app.run()
    assert len(client.calls) == 1
    app.checkbox[0].check().run()
    button(app, "다시 시도").click().run()
    assert not app.exception and len(client.calls) == 3 and not app.error
    assert any("이번 실행 시도 2회" in c.value for c in app.caption)


def test_api_visibility_and_consent(app, monkeypatch, mt_output, scripted_client):
    app.run()
    assert not any("OpenAI" in v for v in app.selectbox[0].options)
    web.openai_client._ENV_PATH.write_text("OPENAI_API_KEY=fixture", encoding="utf8")
    client = scripted_client(mt_output)
    monkeypatch.setattr(web.openai_client.OpenAIClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "openai")
    assert button(app, "분석 실행").disabled
    app.checkbox[0].check().run()
    assert button(app, "분석 실행").disabled
    app.checkbox[1].check().run()
    assert not button(app, "분석 실행").disabled and not client.calls
    text = app.text_area[0].value
    app.text_area[0].set_value(text + "\n").run()
    assert not any(c.value for c in app.checkbox) and button(app, "분석 실행").disabled
    app.checkbox[0].check().run()
    choose(app, "local")
    choose(app, "openai")
    assert not any(c.value for c in app.checkbox)
    app.checkbox[0].check().run()
    app.checkbox[1].check().run()
    button(app, "분석 실행").click().run()
    assert len(client.calls) == 1 and not app.exception


def test_safe_configuration_failure_and_removed_file(app):
    env = web.openai_client._ENV_PATH
    env.write_text("OPENAI_API_KEY=", encoding="utf8")
    app.run()
    choose(app, "openai")
    app.checkbox[0].check().run()
    app.checkbox[1].check().run()
    button(app, "분석 실행").click().run()
    assert app.error[0].value == "attempts[0] · OpenAI 설정과 연결을 확인해 주세요"
    assert not app.exception and not any(c.value for c in app.checkbox)
    assert button(app, "다시 시도").disabled
    env.unlink()
    app.run()
    assert not app.exception and not any("OpenAI" in v for v in app.selectbox[0].options)
    assert "설정 파일" in app.error[0].value


def test_people_edit_clears_api_consent(app):
    """편집기 상태 주입은 서버 쪽 표 변환과 동의 초기화를 확인한다."""
    web.openai_client._ENV_PATH.write_text("OPENAI_API_KEY=fixture", encoding="utf8")
    app.run()
    choose(app, "openai")
    for i in range(2):
        app.checkbox[i].check().run()
    editor = app.data_editor[0]
    assert editor.editing_mode == "dynamic"
    app.session_state[editor.key] = {
        "edited_rows": {0: {"aliases": '["민"]'}},
        "added_rows": [],
        "deleted_rows": [],
    }
    app.run()
    assert app.session_state["draft_rows"][0]["aliases"] == '["민"]'
    assert not any(c.value for c in app.checkbox) and button(app, "분석 실행").disabled


@pytest.mark.parametrize("bad,line", [("", "line[1]"), ("누리: 갈게", "line[1]")])
def test_invalid_input_can_be_corrected(app, monkeypatch, mt_output, scripted_client, bad, line):
    client = scripted_client(mt_output)
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    text = app.text_area[0].value
    app.text_area[0].set_value(bad).run()
    button(app, "분석 실행").click().run()
    assert app.error and line in texts(app) and not client.calls
    app.text_area[0].set_value(text).run()
    button(app, "분석 실행").click().run()
    assert len(client.calls) == 1 and not app.error and not app.exception


def test_invalid_initial_editor_row_can_be_corrected(app, monkeypatch, mt_output, scripted_client):
    editor = web.editor_rows

    def broken(people):
        rows = editor(people)
        rows[1]["aliases"] = "별명"
        return rows

    monkeypatch.setattr(web, "editor_rows", broken)
    client = scripted_client(mt_output)
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    button(app, "분석 실행").click().run()
    assert app.error and "people[1].aliases" in texts(app) and not client.calls
    monkeypatch.setattr(web, "editor_rows", editor)
    button(app, "공개 MT로 채우기").click().run()
    button(app, "분석 실행").click().run()
    assert len(client.calls) == 1 and not app.exception and not app.error


def test_kakao_pc_continuation(app, monkeypatch, mt_output, scripted_client):
    line = "[민수] [오후 3:00] 갈 사람?\n참고: 내일 3시"
    mt_output["messages"] = mt_output["messages"][:1]
    client = scripted_client(mt_output)
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    app.text_area[0].set_value(line).run()
    button(app, "분석 실행").click().run()
    assert not app.exception and len(client.calls) == 1
    sent = json.loads(client.calls[0][0][-1]["content"])
    assert sent["messages"] == [dict(id="m1", said_by="minsu", text="갈 사람?\n참고: 내일 3시")]
    assert "m1 민수: 갈 사람?\n참고: 내일 3시" in texts(app)


def test_interrupted_run_requires_explicit_retry_and_new_consent(
    app, monkeypatch, mt_output, scripted_client
):
    web.openai_client._ENV_PATH.write_text("OPENAI_API_KEY=fixture", encoding="utf8")
    next_client = scripted_client(mt_output)
    calls = []

    class Client:
        model = web.API_MODEL

        def call(self, **kwargs):
            calls.append(1)
            if len(calls) == 1:
                st.rerun()
            return next_client.call(**kwargs)

    client = Client()
    monkeypatch.setattr(web.openai_client.OpenAIClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "openai")
    app.checkbox[0].check().run()
    app.checkbox[1].check().run()
    button(app, "분석 실행").click().run()
    assert not app.exception and "중단됨" in app.warning[0].value
    assert not any(c.value for c in app.checkbox) and button(app, "다시 시도").disabled
    app.run()
    choose(app, "manual")
    choose(app, "openai")
    assert len(calls) == 1 and "중단됨" in app.warning[0].value
    app.checkbox[0].check().run()
    assert button(app, "다시 시도").disabled
    app.checkbox[1].check().run()
    button(app, "다시 시도").click().run()
    assert len(calls) == 2 and not app.warning and not app.exception


@pytest.mark.parametrize("cost,send", [(False, False), (True, False), (False, True), (True, True)])
def test_real_clients_and_consent_combinations(app, monkeypatch, mt_output, web_guard, cost, send):
    web.openai_client._ENV_PATH.write_text("OPENAI_API_KEY=fixture", encoding="utf8")
    calls = []
    raw = json.dumps(mt_output)

    def transport(req, *, timeout):
        body = json.loads(req.data)
        calls.append((req.full_url, body["model"]))
        if req.full_url == "http://localhost:11434/api/chat":
            envelope = {"model": "local-model", "message": {"content": raw}}
        else:
            assert req.full_url == "https://api.openai.com/v1/responses"
            part = {"type": "output_text", "text": raw}
            envelope = dict(
                status="completed",
                model="api-model",
                output=[dict(type="message", role="assistant", content=[part])],
            )
        return io.BytesIO(json.dumps(envelope).encode())

    monkeypatch.setattr("urllib.request.urlopen", transport)
    app.run()
    assert not calls and not web_guard
    choose(app, "openai")
    assert not calls and not web_guard
    app.checkbox[0].set_value(cost).run()
    app.checkbox[1].set_value(send).run()
    assert not calls and not web_guard
    submit = button(app, "분석 실행")
    assert submit.disabled == (not (cost and send))
    if submit.disabled:
        with pytest.raises(AppTestError, match="disabled button"):
            submit.click()
        app.run()
    else:
        submit.click().run()
    expected = [("https://api.openai.com/v1/responses", web.API_MODEL)] if cost and send else []
    assert calls == expected and len(web_guard) == len(expected)
    assert not app.exception and not app.error
    choose(app, "local")
    button(app, "분석 실행").click().run()
    assert calls == expected + [("http://localhost:11434/api/chat", web.MODEL)]
    assert len(web_guard) == len(expected) and not app.exception and not app.error


def test_unexpected_submit_failure_is_private(app, monkeypatch, caplog, capsys):
    calls = []
    marker = "private-unexpected-detail"

    def broken(*args):
        calls.append(1)
        raise RuntimeError(marker)

    monkeypatch.setattr(web, "run_pasted", broken)
    app.run()
    choose(app, "local")
    button(app, "분석 실행").click().run()
    app.run()
    assert calls == [1] and button(app, "다시 시도").disabled
    assert not app.exception and app.error[0].value == "제출한 대화를 처리하지 못했습니다."
    captured = capsys.readouterr()
    assert marker not in str(app) + caplog.text + captured.out + captured.err


def test_reply_id_and_attempt_outcomes(app, monkeypatch, scripted_client, caplog, capsys):
    marker = "private reply detail"
    client = scripted_client("{", ModelCallError(marker))
    client.model = marker
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    button(app, "분석 실행").click().run()
    assert "1차 · 응답 받음 · 알 수 없는 모델 ID · 검사 실패" in texts(app)
    assert "2차 · 응답 전 실패" in texts(app)
    assert "출력 토큰 12" in texts(app) and not app.exception
    captured = capsys.readouterr()
    assert marker not in str(app) + caplog.text + captured.out + captured.err


def test_input_is_literal_and_dialogue_receives_widget_text(app, monkeypatch):
    seen = []
    reader = web.read_dialogue

    def spy(text, people):
        seen.append(text)
        return reader(text, people)

    monkeypatch.setattr(web, "read_dialogue", spy)
    app.run()
    choose(app, "local")
    text = "\n  \n**누리**: 갈게  \n \t\n"
    app.text_area[0].set_value(text).run()
    seen.clear()
    button(app, "분석 실행").click().run()
    assert seen == [app.text_area[0].value] == [text]
    assert "line[3]: 미등록 화자 '**누리**'입니다" in texts(app)
    assert "**누리**" not in app.error[0].value and not app.exception


def test_mt_read_error_and_existing_draft(app, monkeypatch, caplog):
    app.run()
    choose(app, "local")
    draft = "민수: 반가워"
    app.text_area[0].set_value(draft).run()
    reads = []

    def missing():
        reads.append(1)
        raise OSError("private-mt-file")

    monkeypatch.setattr(web, "mt_input", missing)
    app.run()
    assert not reads and app.text_area[0].value == draft
    choose(app, "manual")
    assert reads == [1] and app.error[0].value == "입력 파일 · 공개 MT 자료를 확인해 주세요."
    assert "private-mt-file" not in str(app) + caplog.text
    choose(app, "local")
    assert reads == [1] and app.text_area[0].value == draft and not app.error
    button(app, "공개 MT로 채우기").click().run()
    assert len(reads) == 2 and app.text_area[0].value == draft and app.error


@pytest.mark.parametrize("valid_response", [True, False], ids=["finished", "before-retry"])
def test_queued_rerun_during_blocked_transport(app, monkeypatch, mt_output, valid_response):
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    from streamlit.runtime.scriptrunner_utils.script_requests import RerunData

    from src.extract.client import ModelAttempt

    waiting, release = Event(), Event()
    requests = []
    accepted = []

    def transport(self, **kwargs):
        requests.append(get_script_run_ctx().script_requests)
        waiting.set()
        assert release.wait(8)
        raw = json.dumps(mt_output) if valid_response else "{"
        return ModelAttempt(raw, "local-response", 0.5, {})

    def queue_rerun():
        if waiting.wait(8):
            accepted.append(requests[0].request_rerun(RerunData()))
        release.set()

    monkeypatch.setattr(web.OllamaClient, "call", transport)
    app.run()
    choose(app, "local")
    thread = Thread(target=queue_rerun)
    thread.start()
    try:
        button(app, "분석 실행").click().run()
    finally:
        release.set()
        thread.join()
    assert accepted == [True] and len(requests) == 1
    assert not app.exception and not app.error
    if valid_response:
        assert not app.warning and "로컬 Ollama" in [s.value for s in app.subheader]
        assert button(app, "분석 실행").disabled
    else:
        assert "중단됨" in app.warning[0].value and button(app, "다시 시도").disabled


def test_unexpected_input_error_is_retained_until_retry(
    app, monkeypatch, mt_output, scripted_client, caplog
):
    client = scripted_client(mt_output)
    monkeypatch.setattr(web.OllamaClient, "call", staticmethod(client.call))
    app.run()
    choose(app, "local")
    original = web.read_editor_dialogue

    def broken(*args):
        raise RuntimeError("private-input-detail")

    monkeypatch.setattr(web, "read_editor_dialogue", broken)
    button(app, "분석 실행").click().run()
    assert app.error[0].value == "제출한 대화를 처리하지 못했습니다." and not app.exception
    assert "private-input-detail" not in str(app) + caplog.text
    monkeypatch.setattr(web, "read_editor_dialogue", original)
    app.run()
    assert not client.calls and button(app, "다시 시도").disabled
    app.checkbox[0].check().run()
    button(app, "다시 시도").click().run()
    assert len(client.calls) == 1 and not app.error and not app.exception


def test_unreadable_http_error_is_safe_on_screen(app, unreadable_http_error, caplog, capsys):
    app.run()
    choose(app, "local")
    button(app, "분석 실행").click().run()
    assert not app.exception
    assert app.error[0].value == "attempts[0] · 모델 연결과 설정을 확인해 주세요"
    assert "1차 · 응답 전 실패" in texts(app) and button(app, "다시 시도").disabled
    captured = capsys.readouterr()
    assert unreadable_http_error not in str(app) + caplog.text + captured.out + captured.err
