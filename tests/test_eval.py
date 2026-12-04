"""Tests for retrieval metrics, bootstrap CIs and the stratified split."""

import math

import pytest

from legal_search.eval import (
    bootstrap_ci,
    grouped_estimates,
    ndcg_at_k,
    reciprocal_rank,
    recall_at_k,
    stratified_split,
)
from legal_search.schema import Query


def test_recall_at_k() -> None:
    qrels = {"a": 2, "b": 1, "c": 2}
    assert recall_at_k(["a", "x", "b", "c"], qrels, 2) == pytest.approx(1 / 3)
    assert recall_at_k(["a", "x", "b", "c"], qrels, 4) == 1.0
    assert recall_at_k(["x"], {}, 5) == 0.0


def test_reciprocal_rank() -> None:
    assert reciprocal_rank(["x", "y", "a"], {"a": 1}) == pytest.approx(1 / 3)
    assert reciprocal_rank(["x", "y"], {"a": 1}) == 0.0
    assert reciprocal_rank(["x", "y", "a"], {"a": 1}, k=2) == 0.0


def test_ndcg_hand_computed() -> None:
    qrels = {"a": 2, "b": 1}
    # ranking b, a: DCG = 1/log2(2) + 3/log2(3); IDCG = 3/log2(2) + 1/log2(3)
    expected = (1 + 3 / math.log2(3)) / (3 + 1 / math.log2(3))
    assert ndcg_at_k(["b", "a"], qrels, 10) == pytest.approx(expected)
    assert ndcg_at_k(["a", "b"], qrels, 10) == pytest.approx(1.0)
    assert ndcg_at_k(["x"], qrels, 10) == 0.0


def test_bootstrap_ci_contains_mean_and_is_reproducible() -> None:
    values = [0.0, 1.0] * 50
    e1, e2 = bootstrap_ci(values, seed=3), bootstrap_ci(values, seed=3)
    assert e1 == e2
    assert e1.low <= e1.mean == 0.5 <= e1.high
    assert 0.35 < e1.low < 0.5 < e1.high < 0.65
    const = bootstrap_ci([0.7] * 10)
    assert const.low == const.high == pytest.approx(0.7)


def test_grouped_estimates_has_all_group() -> None:
    scores = {"q1": {"MRR": 1.0}, "q2": {"MRR": 0.0}, "q3": {"MRR": 0.5}}
    groups = {"q1": "none", "q2": "lexical_gap", "q3": "none"}
    out = grouped_estimates(scores, groups, n_boot=200)
    assert set(out) == {"all", "none", "lexical_gap"}
    assert out["all"]["MRR"].n == 3 and out["none"]["MRR"].mean == pytest.approx(0.75)


def test_stratified_split_is_fixed_and_proportional() -> None:
    qs = [Query(query_id=f"q{i}", text="t", hard_case=h)
          for i, h in enumerate(["none"] * 70 + ["lexical_gap"] * 20 + ["lexical_trap"] * 10)]
    s1, s2 = stratified_split(qs), stratified_split(qs)
    assert s1 == s2
    assert not set(s1["dev"]) & set(s1["test"])
    assert len(s1["dev"]) + len(s1["test"]) == 100
    by_id = {q.query_id: q.hard_case for q in qs}
    dev_trap = sum(by_id[q] == "lexical_trap" for q in s1["dev"])
    assert dev_trap == 3


def test_extend_split_keeps_previous_and_stays_stratified() -> None:
    from legal_search.eval import extend_split

    old = [Query(query_id=f"o{i}", text="t", hard_case="lexical_gap") for i in range(10)]
    new = [Query(query_id=f"n{i}", text="t", hard_case="lexical_gap") for i in range(10)]
    prev = stratified_split(old)
    ext = extend_split(prev, old + new)
    assert set(prev["dev"]) <= set(ext["dev"]) and set(prev["test"]) <= set(ext["test"])
    assert len(ext["dev"]) == 6 and len(ext["dev"]) + len(ext["test"]) == 20
