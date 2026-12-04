"""Retrieval metrics, query splits and bootstrap confidence intervals.

Definitions (per query; `ranking` is the ranked list of doc ids, `qrels` maps doc id -> grade):
  Recall@k = |relevant ∩ top-k| / |relevant|          (relevant = grade >= 1)
  RR       = 1 / rank of the first relevant document  (0 if none retrieved)
  nDCG@k   = DCG@k / IDCG@k,  DCG@k = sum_{i=1..k} (2^{g_i} - 1) / log2(i + 1)
Means over queries give Recall@k, MRR and nDCG@k.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Callable, Iterable, Sequence

import numpy as np

from legal_search.schema import Query


# ------------------------------------------------------------------ metrics


def recall_at_k(ranking: Sequence[str], qrels: dict[str, int], k: int) -> float:
    """Fraction of relevant docs (grade >= 1) found in the top k."""
    relevant = {d for d, g in qrels.items() if g > 0}
    if not relevant:
        return 0.0
    return len(relevant.intersection(ranking[:k])) / len(relevant)


def reciprocal_rank(ranking: Sequence[str], qrels: dict[str, int], k: int | None = None) -> float:
    """1/rank of the first relevant doc within the top k (all ranks if k is None)."""
    for i, d in enumerate(ranking[:k] if k else ranking, start=1):
        if qrels.get(d, 0) > 0:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranking: Sequence[str], qrels: dict[str, int], k: int) -> float:
    """Normalized DCG with exponential gain 2^g - 1."""
    gains = np.array([2.0 ** qrels.get(d, 0) - 1.0 for d in ranking[:k]])
    discounts = 1.0 / np.log2(np.arange(2, len(gains) + 2))
    dcg = float(gains @ discounts) if len(gains) else 0.0
    ideal = np.sort(np.array([2.0 ** g - 1.0 for g in qrels.values() if g > 0]))[::-1][:k]
    idcg = float(ideal @ (1.0 / np.log2(np.arange(2, len(ideal) + 2)))) if len(ideal) else 0.0
    return dcg / idcg if idcg > 0 else 0.0


MetricFn = Callable[[Sequence[str], dict[str, int]], float]


def default_metrics(ks: Iterable[int] = (1, 5, 10, 20)) -> dict[str, MetricFn]:
    """Metric name -> function(ranking, qrels)."""
    m: dict[str, MetricFn] = {"MRR": lambda r, q: reciprocal_rank(r, q)}
    for k in ks:
        m[f"Recall@{k}"] = lambda r, q, k=k: recall_at_k(r, q, k)
    m["nDCG@10"] = lambda r, q: ndcg_at_k(r, q, 10)
    return m


def per_query_scores(
    rankings: dict[str, list[str]],
    qrels: dict[str, dict[str, int]],
    metrics: dict[str, MetricFn],
) -> dict[str, dict[str, float]]:
    """{query_id: {metric: value}} for every query that has judgments."""
    return {
        qid: {name: fn(rankings.get(qid, []), qrels[qid]) for name, fn in metrics.items()}
        for qid in qrels
        if qrels[qid]
    }


# ---------------------------------------------------------------- bootstrap


@dataclass
class Estimate:
    """Mean with a percentile-bootstrap confidence interval."""

    mean: float
    low: float
    high: float
    n: int

    def fmt(self, digits: int = 3) -> str:
        return f"{self.mean:.{digits}f} [{self.low:.{digits}f}, {self.high:.{digits}f}]"


def bootstrap_ci(values: Sequence[float], n_boot: int = 2000, alpha: float = 0.05, seed: int = 0) -> Estimate:
    """Percentile bootstrap CI of the mean, resampling queries with replacement."""
    x = np.asarray(values, dtype=float)
    if len(x) == 0:
        return Estimate(float("nan"), float("nan"), float("nan"), 0)
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), size=(n_boot, len(x)))].mean(axis=1)
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return Estimate(float(x.mean()), float(lo), float(hi), len(x))


def paired_bootstrap_diff(a: Sequence[float], b: Sequence[float], n_boot: int = 2000, seed: int = 0) -> Estimate:
    """CI of mean(a - b) over the same queries (system A vs system B)."""
    return bootstrap_ci(np.asarray(a) - np.asarray(b), n_boot=n_boot, seed=seed)


def grouped_estimates(
    scores: dict[str, dict[str, float]],
    groups: dict[str, str],
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, dict[str, Estimate]]:
    """{group: {metric: Estimate}}, plus an 'all' group. `groups` maps query_id -> group."""
    buckets: dict[str, list[str]] = defaultdict(list)
    for qid in scores:
        buckets["all"].append(qid)
        buckets[groups.get(qid, "unknown")].append(qid)
    out: dict[str, dict[str, Estimate]] = {}
    for g, qids in buckets.items():
        metric_names = scores[qids[0]].keys()
        out[g] = {m: bootstrap_ci([scores[q][m] for q in qids], n_boot, seed=seed) for m in metric_names}
    return out


# -------------------------------------------------------------------- split


def stratified_split(
    queries: Sequence[Query], dev_fraction: float = 0.3, seed: int = 2024, key: str = "hard_case"
) -> dict[str, list[str]]:
    """Fixed dev/test split of query ids, stratified by `key` (default hard_case)."""
    rng = np.random.default_rng(seed)
    strata: dict[str, list[str]] = defaultdict(list)
    for q in queries:
        strata[str(getattr(q, key))].append(q.query_id)
    dev: list[str] = []
    test: list[str] = []
    for name in sorted(strata):
        ids = sorted(strata[name])
        perm = [ids[int(i)] for i in rng.permutation(len(ids))]
        n_dev = int(round(dev_fraction * len(ids)))
        dev += perm[:n_dev]
        test += perm[n_dev:]
    return {"dev": sorted(dev), "test": sorted(test)}


def extend_split(
    previous: dict[str, list[str]], queries: Sequence[Query], dev_fraction: float = 0.3,
    seed: int = 2025, key: str = "hard_case",
) -> dict[str, list[str]]:
    """Extend an existing split to new queries without moving any existing query.

    Per stratum, new queries are shuffled and assigned to dev until the stratum's dev
    share reaches round(dev_fraction * stratum size); the rest go to test.
    """
    rng = np.random.default_rng(seed)
    dev, test = set(previous["dev"]), set(previous["test"])
    strata: dict[str, list[str]] = defaultdict(list)
    for q in queries:
        strata[str(getattr(q, key))].append(q.query_id)
    for name in sorted(strata):
        ids = strata[name]
        new = sorted(q for q in ids if q not in dev and q not in test)
        target = int(round(dev_fraction * len(ids)))
        need = max(0, target - sum(q in dev for q in ids))
        perm = [new[int(i)] for i in rng.permutation(len(new))]
        dev.update(perm[:need])
        test.update(perm[need:])
    return {"dev": sorted(dev), "test": sorted(test)}
