import builtins
import io
import json
from copy import deepcopy
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from src import demo
from src import web_input as web
from src.extract.client import ModelCallError
from src.formula.tree import FormatError

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app(tmp_path, monkeypatch):
    # 첫 실행 전 앱과 클라이언트가 같은 임시 설정 경로를 보게 한다.
    env = tmp_path / ".env"
    monkeypatch.setattr(web.openai_client, "_ENV_PATH", env)

    def forbidden(*args, **kwargs):
        pytest.fail("실제 전송 또는 판정 호출")

    monkeypatch.setattr("urllib.request.urlopen", forbidden)
    monkeypatch.setattr("socket.create_connection", forbidden)
    monkeypatch.setattr(demo, "judge", forbidden)
    monkeypatch.setattr("src.reason.judge.judge", forbidden)
    for module in (io, builtins):
        original = module.open

        def guarded(file, *args, _open=original, **kwargs):
            if isinstance(file, (str, Path)) and Path(file).name == ".env":
                assert Path(file).resolve() == env, "실제 설정 파일 접근"
            return _open(file, *args, **kwargs)

        monkeypatch.setattr(module, "open", guarded)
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
    "filename, method, formula",
    [
        ("mt_qwen2_5_7b.json", "칸", "(수빈의 MT 참석 → 지현의 MT 참석)"),
        ("mt_direct_qwen2_5_7b.json", "직접", "(교수의 MT 참석 → 수빈의 MT 참석)"),
        ("api_runs/mt_slots_gpt.json", "칸", "(아님(교수의 MT 옴) → 수빈의 MT 감)"),
        ("api_runs/mt_direct_gpt.json", "직접", "(아님(교수의 MT 참석) → 수빈의 MT 참석)"),
    ],
)
def test_four_saved_sources(app, filename, method, formula):
    app.run()
    choose(app, "saved")
    app.selectbox[1].select(filename).run()
    assert not app.exception and not app.error and not app.button
    assert filename in texts(app) and method + " 방식" in texts(app) and formula in texts(app)
    assert bool([c for c in app.caption if c.value == "직접 방식: 단순 문장 없음"]) == (
        method == "직접"
    )
    assert any("저장 당시 시도" in c.value for c in app.caption)


def test_snapshot_pair_error(app, monkeypatch):
    def mismatch(*args, **kwargs):
        raise FormatError("snapshot.people", "짝 오류")

    monkeypatch.setattr(web, "replay_snapshot", mismatch)
    app.run()
    choose(app, "saved")
    assert "snapshot.people" in app.error[0].value


def test_submit_once_and_restore_input(app, monkeypatch, mt_output, scripted_client):
    other = deepcopy(mt_output)
    other_text = "수빈이 간다면 나도 갈게"
    other["messages"][1]["items"][0]["evidence"][0]["fragments"] = [other_text]
    client = scripted_client(mt_output, other)
    monkeypatch.setattr(web, "make_client", lambda source: client)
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
    monkeypatch.setattr(web, "make_client", lambda source: client)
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
    monkeypatch.setattr(web, "make_client", lambda source: client)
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
    monkeypatch.setattr(web, "make_client", lambda source: client)
    app.run()
    choose(app, "local")
    text = app.text_area[0].value
    app.text_area[0].set_value(bad).run()
    button(app, "분석 실행").click().run()
    assert line in app.error[0].value and not client.calls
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
    monkeypatch.setattr(web, "make_client", lambda source: client)
    app.run()
    choose(app, "local")
    button(app, "분석 실행").click().run()
    assert "people[1].aliases" in app.error[0].value and not client.calls
    monkeypatch.setattr(web, "editor_rows", editor)
    button(app, "공개 MT로 채우기").click().run()
    button(app, "분석 실행").click().run()
    assert len(client.calls) == 1 and not app.exception and not app.error


def test_kakao_pc_continuation(app, monkeypatch, mt_output, scripted_client):
    line = "[민수] [오후 3:00] 갈 사람?\n참고: 내일 3시"
    mt_output["messages"] = mt_output["messages"][:1]
    client = scripted_client(mt_output)
    monkeypatch.setattr(web, "make_client", lambda source: client)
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
    monkeypatch.setattr(web, "make_client", lambda source: client)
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
