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


@pytest.fixture
def save_mt(tmp_path, mt_dialogue, scripted_client):
    from src.extract.client import OLLAMA_OPTIONS
    from src.extract.direct_retry import run_direct
    from src.extract.direct_runs import read_pair
    from src.extract.direct_snapshot import save_direct_snapshot

    def save(raw):
        run = run_direct(mt_dialogue, scripted_client(raw))
        path = tmp_path / "sample.json"
        save_direct_snapshot(
            path,
            read_pair(EXAMPLES / "mt.json"),
            run,
            dict(digest="a" * 64, options=OLLAMA_OPTIONS),
        )
        return path

    return save


@pytest.mark.parametrize("reverse", [False, True])
def test_demo_handwritten_mt_uses_formula_equivalence(save_mt, mt_direct, capsys, reverse):
    import json

    raw = json.loads(json.dumps(mt_direct).replace("attend_subin_mt1", "attendee_b"))
    if reverse:
        raw["messages"][1]["items"][0]["formula"]["args"].reverse()
    path = save_mt(raw)
    code = demo.main([str(EXAMPLES / "mt.json"), "--offline", "--snapshot", str(path)])
    text = capsys.readouterr().out
    assert "참고: 원시 Case 차이" in text
    assert ("대조: 불일치" if reverse else "대조: 일치") in text
    assert code == int(reverse)


def test_direct_formula_disambiguates_labels_and_shows_amount_bound_once(mt_direct, save_mt):
    item = mt_direct["messages"][1]["items"][0]
    for atom in mt_direct["atoms"][:2]:
        atom["label"] = "참석"
    mt_direct["atoms"].append(
        dict(
            kind="amount",
            id="bound",
            label="회비",
            amount="fee",
            basis="total",
            event="mt1",
            cmp="le",
            threshold_won=20000,
        )
    )
    item["formula"]["args"][0] = {
        "op": "and",
        "args": [item["formula"]["args"][0], {"op": "atom", "id": "bound"}],
    }
    result = demo.read_analysis(EXAMPLES / "mt.json", snapshot_path=save_mt(mt_direct))
    (line,) = [line for line in demo.render(result).splitlines() if line.startswith("  m2.s1 |")]
    assert (
        line.count("참석 [attend_jihyun_mt1]")
        == line.count("참석 [attend_subin_mt1]")
        == line.count("회비 (≤ 20000원)")
        == 1
    )
    assert line.count(result["case"]["premises"][0]["sentence"]) == 1


def test_count_hold_is_labelled_as_model_reported():
    assert "인원 규칙 보류(칸 계산 · 직접 모델 신고)" in method_report.render_report()


@pytest.mark.parametrize("field", ["options", "digest", "requested_model_id"])
def test_mixed_execution_conditions_exit_two_and_name_case(field, tmp_path, monkeypatch, capsys):
    import json

    pairs = case_paths(EXAMPLES)[:2]
    case, path = pairs[1]
    dest = tmp_path / path.name
    saved = json.loads(path.read_text(encoding="utf8"))
    if field == "options":
        saved["execution"]["options"]["num_ctx"] += 1
    elif field == "digest":
        saved["execution"]["digest"] = "f" * 64
    else:
        saved[field] = "other"
    dest.write_text(json.dumps(saved), encoding="utf8")
    monkeypatch.setattr(method_report, "case_paths", lambda _: [pairs[0], (case, dest)])
    assert method_report.main([]) == 2
    message = capsys.readouterr().err
    assert field in message and case.stem in message


def test_win_table_counts_all_four_handwritten_outcomes():
    from collections import Counter

    from src.extract.method_compare import on_hit

    expected = {"status": "normal", "people": {"a": {"value": True}}}

    def prediction(value):
        return {"same_target": True, "on": {"status": "normal", "people": {"a": {"value": value}}}}

    rows = [
        method_report._win_row(
            str(i), on_hit(expected, prediction(slot)), on_hit(expected, prediction(direct))
        )
        for i, (slot, direct) in enumerate(
            [(True, True), (True, None), (False, True), (False, None)]
        )
    ]
    assert rows == [
        ("0", "적중", "적중", "둘 다"),
        ("1", "적중", "미적중", "칸만"),
        ("2", "미적중", "적중", "직접만"),
        ("3", "미적중", "미적중", "둘 다 아님"),
    ]
    assert Counter(row[-1] for row in rows) == {"둘 다": 1, "칸만": 1, "직접만": 1, "둘 다 아님": 1}
