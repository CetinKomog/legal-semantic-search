"""Tests for blinded judging: fusion, pooling/blinding, sheet reading, hub statistic, decision rule."""

from __future__ import annotations

from pathlib import Path

import pytest

from legal_search import judging as J
from legal_search.fusion import rrf


def test_weighted_rrf_with_unit_weights_equals_rrf() -> None:
    a, b = ["d1", "d2", "d3", "d4"], ["d3", "d5", "d1"]
    assert J.weighted_rrf([a, b], [1, 1]) == rrf([a, b], k=60, depth=100)


def test_weighted_rrf_weight_moves_dense_hit_up() -> None:
    bm25, dense = ["x", "y"], ["y", "x"]
    assert J.weighted_rrf([bm25, dense], [1, 1])[0] == "x"     # tie -> doc id order
    assert J.weighted_rrf([bm25, dense], [1, 2])[0] == "y"


def _rankings() -> dict[str, dict[str, list[str]]]:
    return {"headline": {"q1": ["a", "b", "c"], "q2": ["c", "d", "e"]},
            "bm25": {"q1": ["b", "f", "a"], "q2": ["d", "c", "g"]}}


def test_pool_contains_union_of_top_depth_and_is_blinded() -> None:
    rows, codes = J.build_pool(_rankings(), ["q1", "q2"], depth=2, seed=0)
    by_q = {q: {r.doc_id for r in rows if r.qid == q} for q in ("q1", "q2")}
    assert by_q == {"q1": {"a", "b", "f"}, "q2": {"c", "d"}}
    assert len(set(codes.values())) == len(codes)                       # one code per document
    assert all(r.code == codes[r.doc_id] for r in rows)
    assert all(c.startswith("B-") and r not in c for r, c in codes.items())   # codes do not contain ids


def test_pool_is_deterministic_per_seed() -> None:
    assert J.build_pool(_rankings(), ["q1", "q2"], 3, seed=5) == J.build_pool(_rankings(), ["q1", "q2"], 3, seed=5)


def test_read_grades_xlsx(tmp_path: Path) -> None:
    openpyxl = pytest.importorskip("openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Değerlendirme"
    ws.append(J.COLUMNS)
    ws.append(["exp-1", "sorgu", "B-0001", "", "", "", 2, ""])
    ws.append(["exp-1", "sorgu", "B-0002", "", "", "", "0", ""])
    ws.append(["exp-2", "sorgu", "B-0001", "", "", "", None, ""])
    p = tmp_path / "s.xlsx"
    wb.save(p)
    assert J.read_grades(p) == {("exp-1", "B-0001"): 2, ("exp-1", "B-0002"): 0, ("exp-2", "B-0001"): None}


def test_read_grades_docx(tmp_path: Path) -> None:
    docx = pytest.importorskip("docx")
    d = docx.Document()
    for q, code, g in (("exp-1", "B-0003", "1"), ("exp-2", "B-0004", " 2 ")):
        t = d.add_table(rows=2, cols=3)
        for i, h in enumerate(["Sorgu No", "Belge Kodu", J.GRADE_HEADER]):
            t.rows[0].cells[i].text = h
        for i, v in enumerate([q, code, g]):
            t.rows[1].cells[i].text = v
    p = tmp_path / "s.docx"
    d.save(str(p))
    assert J.read_grades(p) == {("exp-1", "B-0003"): 1, ("exp-2", "B-0004"): 2}


def test_invalid_grade_is_rejected() -> None:
    with pytest.raises(ValueError):
        J._parse_grade("3")
    assert J._parse_grade("1,0") == 1


def test_hub_stats() -> None:
    rankings = {"q1": ["h", "a"], "q2": ["h", "b"], "q3": ["h", "c"]}
    qrels = {"q1": {"a": 2}, "q2": {"b": 2}, "q3": {}}
    h = J.hub_stats(rankings, qrels, n_docs=20, depth=2, top_frac=0.05)   # 1 top document
    assert h["wrong_slots"] == 4 and h["top"] == {"h": 3} and h["hub_share"] == pytest.approx(0.75)


def test_ci_rule() -> None:
    assert J.ci_rule({"low": 0.01, "high": 0.2}) == "supported"
    assert J.ci_rule({"low": -0.2, "high": -0.01}) == "contradicted"
    assert J.ci_rule({"low": -0.1, "high": 0.1}) == "inconclusive"
