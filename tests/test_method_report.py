import pytest

from src import demo
from src.extract import method_report
from src.extract.direct_runs import EXAMPLES, case_paths


def test_report_is_offline_and_uses_all_pairs(monkeypatch):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    report = method_report.render_report()
    assert "개발 중 회귀 확인용" in report and "4-7에서 사람이 따로 씀" in report
    for title in ("칸 방식", "직접 방식"):
        block = report.split("손 칸에서 만든 식과의 회귀 일치 · " + title, 1)[1].split("\n\n", 2)[1]
        rows = block.splitlines()[2:]
        assert len(rows) == 15
        for row in rows:
            _, _, g, p, e, d, m, x = row.strip("|").strip().split(" | ")
            assert int(g) == int(e) + int(d) + int(m)
            if p != "산출 불가":
                assert int(p) == int(e) + int(d) + int(x)
    assert "전체 15건" in report
    assert (
        len([r for r in report.split("### 전언 켬 승패")[1].splitlines() if r.startswith("| ")])
        == 17
    )


@pytest.mark.parametrize(("case", "saved"), case_paths(EXAMPLES), ids=lambda p: p.stem)
def test_demo_direct_saved_results(case, saved, monkeypatch):
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    result = demo.read_analysis(case, snapshot_path=saved)
    text = demo.render(result)
    assert "방식: 직접 방식" in text and "직접 방식: 단순 문장 없음" in text
    assert result["method"] == "direct" and result["requested_model_id"] == "qwen2.5:7b"
    if result["snapshot_status"] in ("processing_failed", "all_validation_held"):
        assert result["comparison"]["status"] == "skipped"
    elif result["case"]["premises"]:
        assert result["case"]["premises"][0]["sentence"] in text


def test_demo_readable_error_for_mispair(monkeypatch, capsys):
    pairs = case_paths(EXAMPLES)
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **kw: pytest.fail("연결"))
    assert demo.main([str(pairs[0][0]), "--offline", "--snapshot", str(pairs[1][1])]) == 2
    assert "snapshot.case_id" in capsys.readouterr().err
