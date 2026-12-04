"""Blinded relevance judging for expert-written (or real) queries.

Workflow (see docs/preregistration.md):
  1. `Systems` runs the FROZEN headline system and the pre-registered alternatives on new queries.
  2. `build_pool` takes the union of every system's top `POOL_DEPTH` documents per query, gives every
     document a neutral code, and shuffles the rows, so the judge cannot tell which system found what.
  3. The judge fills a 0/1/2 grade per (query, document) row in Excel or Word.
  4. `read_grades` reads the filled sheet back; `score_runs` computes metrics with bootstrap CIs and
     `hub_stats` the hub-document statistic; `decide` applies the pre-registered decision rules.

Configurations are frozen here (copied from the dev-selected v2 configuration) so the systems cannot be
re-tuned after seeing judgments.
"""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy import sparse

from legal_search.chunking import Chunk, chunk_corpus
from legal_search.eval import (Estimate, bootstrap_ci, ndcg_at_k, paired_bootstrap_diff, recall_at_k,
                               reciprocal_rank)
from legal_search.index import l2_normalize
from legal_search.lexical import BM25
from legal_search.retrieval import doc_segments, max_pool
from legal_search.schema import Document

# ---------------------------------------------------------------- frozen configuration
BM25_PARAMS = {"k1": 0.9, "b": 0.4, "stem_prefix": 5}          # v2 dev-selected (results_v2.md)
DENSE_MODEL = "e5-small"
DENSE_CHUNKING = {"strategy": "fixed", "size": 100, "overlap": 25}  # v2 dev-selected (fixed100)
RRF_K = 60
W_DENSE = 2.0            # weighted RRF for H3: fixed a priori, never evaluated on any data before freezing
PRF_BM25 = {"fb_docs": 3, "fb_terms": 10, "lam": 0.5}        # dev-selected in reports/improvements_v2.md
PRF_DENSE = {"k": 5, "beta": 0.5}
RANK_DEPTH = 100
POOL_DEPTH = 10
N_BOOT, BOOT_SEED = 5000, 0

SYSTEMS = ("headline", "bm25", "dense", "prf_hybrid", "wrrf_dense2")
SYSTEM_DESCRIPTIONS = {
    "headline": "RRF(k=60) of BM25 + e5-small (pre-specified headline)",
    "bm25": "BM25 alone (k1=0.9, b=0.4, 5-char stems, whole documents)",
    "dense": "e5-small alone (fixed100 chunks, max-pooled)",
    "prf_hybrid": "RRF(k=60) of BM25-PRF (3 docs, 10 terms, λ=0.5) + dense-PRF (k=5, β=0.5)",
    "wrrf_dense2": "weighted RRF: 1/(60+r_bm25) + 2/(60+r_dense)",
}


def weighted_rrf(rankings: Sequence[Sequence[str]], weights: Sequence[float], k: int = RRF_K,
                 depth: int = RANK_DEPTH) -> list[str]:
    """RRF with per-system weights: score(d) = Σ_s w_s / (k + rank_s(d)); ties broken by doc id.

    With all weights 1 this is identical to `legal_search.fusion.rrf` (the headline fusion)."""
    score: dict[str, float] = {}
    for ranking, w in zip(rankings, weights):
        for r, d in enumerate(ranking, start=1):
            score[d] = score.get(d, 0.0) + w / (k + r)
    return sorted(score, key=lambda d: (-score[d], d))[:depth]


class Systems:
    """Runs all pre-registered systems on arbitrary query texts over one corpus."""

    def __init__(self, docs: list[Document], encoder: Any) -> None:
        self.docs = docs
        self.doc_order = [d.doc_id for d in docs]
        self.encoder = encoder
        self.bm25 = BM25(**BM25_PARAMS)
        self.bm25.fit([d.text for d in docs])
        params = {k: v for k, v in DENSE_CHUNKING.items() if k != "strategy"}
        self.chunks: list[Chunk] = chunk_corpus(docs, DENSE_CHUNKING["strategy"], **params)
        self.P = l2_normalize(encoder.encode_passages([c.text for c in self.chunks]))
        ids, self.starts = doc_segments(self.chunks)
        pos = {d: i for i, d in enumerate(ids)}
        self._cols = [pos[d] for d in self.doc_order]

    # -- scores aligned with self.doc_order ------------------------------------------------
    def _pool(self, chunk_scores: np.ndarray) -> np.ndarray:
        return max_pool(chunk_scores, self.starts)[:, self._cols]

    def _rank(self, s: np.ndarray) -> list[list[str]]:
        return [[self.doc_order[j] for j in np.argsort(-row, kind="stable")[:RANK_DEPTH]] for row in s]

    def _bm25_prf(self, texts: Sequence[str]) -> np.ndarray:
        """RM3-style expansion (same procedure as scripts/improvements.py)."""
        m = self.bm25
        q0 = m.query_matrix(list(texts)).astype(np.float32).tocsr()
        s0 = m.score_matrix(q0)
        tf = m.tf.tocsr().astype(np.float32)
        lens = np.asarray(tf.sum(axis=1)).ravel()
        p_td = sparse.diags(1 / np.maximum(lens, 1)) @ tf
        allowed = (np.bincount(tf.indices, minlength=tf.shape[1]) / tf.shape[0]) <= 0.3
        rows = []
        for i in range(q0.shape[0]):
            top = np.argsort(-s0[i])[:PRF_BM25["fb_docs"]]
            w = s0[i, top] / max(s0[i, top].sum(), 1e-9)
            pt = (sparse.csr_matrix(w) @ p_td[top]).toarray().ravel() * allowed
            keep = np.argsort(-pt)[:PRF_BM25["fb_terms"]]
            exp = np.zeros(tf.shape[1], np.float32)
            exp[keep] = pt[keep] / max(pt[keep].sum(), 1e-9)
            orig = q0[i].toarray().ravel()
            orig = orig / max(orig.sum(), 1e-9)
            rows.append(PRF_BM25["lam"] * orig + (1 - PRF_BM25["lam"]) * exp)
        return m.score_matrix(sparse.csr_matrix(np.vstack(rows)))

    def run(self, texts: Sequence[str]) -> dict[str, list[list[str]]]:
        """{system: [ranking per query]} (top RANK_DEPTH document ids)."""
        Q = l2_normalize(self.encoder.encode_queries(list(texts)))
        cs = Q @ self.P.T
        r_bm25 = self._rank(self.bm25.scores(list(texts)))
        r_dense = self._rank(self._pool(cs))
        top = np.argsort(-cs, axis=1)[:, :PRF_DENSE["k"]]
        Q2 = l2_normalize(Q + PRF_DENSE["beta"] * self.P[top].mean(axis=1))
        r_dprf = self._rank(self._pool(Q2 @ self.P.T))
        r_bprf = self._rank(self._bm25_prf(texts))
        return {
            "headline": [weighted_rrf([a, b], [1, 1]) for a, b in zip(r_bm25, r_dense)],
            "bm25": r_bm25,
            "dense": r_dense,
            "prf_hybrid": [weighted_rrf([a, b], [1, 1]) for a, b in zip(r_bprf, r_dprf)],
            "wrrf_dense2": [weighted_rrf([a, b], [1, W_DENSE]) for a, b in zip(r_bm25, r_dense)],
        }


# ---------------------------------------------------------------- pooling and blinding
@dataclass
class PoolRow:
    """One row of the judging sheet."""

    qid: str
    code: str      # neutral document code shown to the judge, e.g. "B-0137"
    doc_id: str    # hidden; only in the key file


def build_pool(rankings: dict[str, dict[str, list[str]]], qids: Sequence[str], depth: int = POOL_DEPTH,
               seed: int = 0) -> tuple[list[PoolRow], dict[str, str]]:
    """Union of each system's top-`depth` per query, shuffled; neutral codes per unique document.

    rankings: {system: {qid: ranking}}. Returns (rows in sheet order, {doc_id: code}).
    Codes are assigned in random order, so they carry no information about rank or system.
    """
    rng = random.Random(seed)
    pooled: dict[str, list[str]] = {}
    for q in qids:
        seen: dict[str, None] = {}
        for s in sorted(rankings):
            for d in rankings[s][q][:depth]:
                seen.setdefault(d, None)
        docs = sorted(seen)          # drop any order information first
        rng.shuffle(docs)
        pooled[q] = docs
    unique = sorted({d for ds in pooled.values() for d in ds})
    rng.shuffle(unique)
    codes = {d: f"B-{i + 1:04d}" for i, d in enumerate(unique)}
    rows = [PoolRow(q, codes[d], d) for q in qids for d in pooled[q]]
    return rows, codes


# ---------------------------------------------------------------- reading the filled sheet
GRADE_HEADER = "Puan (0/1/2)"
COLUMNS = ["Sorgu No", "Sorgu", "Belge Kodu", "Daire", "Karar Tarihi", "İlgili Parça", GRADE_HEADER, "Not"]


def _parse_grade(v: Any) -> int | None:
    if v is None:
        return None
    s = str(v).strip().replace(",", ".")
    if s == "":
        return None
    try:
        g = float(s)
    except ValueError as e:
        raise ValueError(f"grade {v!r} is not 0, 1 or 2") from e
    if g not in (0, 1, 2):
        raise ValueError(f"grade {v!r} is not 0, 1 or 2")
    return int(g)


def read_grades(path: Path) -> dict[tuple[str, str], int | None]:
    """{(query no, document code): grade or None} from a filled .xlsx or .docx judging sheet."""
    rows: list[list[Any]] = []
    if path.suffix.lower() == ".xlsx":
        import openpyxl
        ws = openpyxl.load_workbook(path, data_only=True)["Değerlendirme"]
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
    elif path.suffix.lower() == ".docx":
        import docx
        doc = docx.Document(str(path))
        for t in doc.tables:
            for r in t.rows:
                rows.append([c.text for c in r.cells])
    else:
        raise ValueError("judging sheet must be .xlsx or .docx")
    header_i = next(i for i, r in enumerate(rows) if r and "Belge Kodu" in [str(c).strip() for c in r if c])
    header = [str(c).strip() if c is not None else "" for c in rows[header_i]]
    iq, ic, ig = header.index("Sorgu No"), header.index("Belge Kodu"), header.index(GRADE_HEADER)
    out: dict[tuple[str, str], int | None] = {}
    for r in rows[header_i + 1:]:
        if not r or r[ic] in (None, "") or str(r[ic]).strip() == "Belge Kodu":
            continue
        out[(str(r[iq]).strip(), str(r[ic]).strip())] = _parse_grade(r[ig])
    return out


# ---------------------------------------------------------------- scoring
def per_query_metrics(ranking: Sequence[str], qrels: dict[str, int]) -> dict[str, float]:
    """nDCG@10, pooled Recall@10 (denominator = judged-relevant documents in the pool), MRR, first rel rank."""
    first = next((i + 1 for i, d in enumerate(ranking) if qrels.get(d, 0) > 0), None)
    return {"nDCG@10": ndcg_at_k(ranking, qrels, 10), "Recall@10": recall_at_k(ranking, qrels, 10),
            "MRR": reciprocal_rank(ranking, qrels), "first_rel": float(first) if first else float("inf")}


def est(values: Sequence[float]) -> dict[str, float]:
    e: Estimate = bootstrap_ci(values, N_BOOT, seed=BOOT_SEED)
    return vars(e)


def paired(a: Sequence[float], b: Sequence[float]) -> dict[str, float]:
    return vars(paired_bootstrap_diff(a, b, N_BOOT, seed=BOOT_SEED))


def hub_stats(rankings: dict[str, list[str]], qrels: dict[str, dict[str, int]], n_docs: int,
              depth: int = 10, top_frac: float = 0.05) -> dict[str, Any]:
    """Hubness of the wrong results.

    Wrong slots = top-`depth` positions filled by a document graded 0 for that query. The statistic is the
    share of all wrong slots filled by the ceil(top_frac · n_docs) documents that fill the most wrong slots
    (uniform spreading gives roughly top_frac). Needs no topic labels, so it is computed the same way on
    synthetic and on judged real data.
    """
    qs = [q for q in rankings if q in qrels]
    wrong: Counter[str] = Counter()
    for q in qs:
        for d in rankings[q][:depth]:
            if qrels[q].get(d, 0) == 0:
                wrong[d] += 1
    total = sum(wrong.values())
    m = max(1, int(np.ceil(top_frac * n_docs)))
    top = wrong.most_common(m)
    return {"n_queries": len(qs), "n_docs": n_docs, "top_docs": m, "wrong_slots": total,
            "hub_share": (sum(c for _, c in top) / total) if total else 0.0,
            "top": dict(top[:10])}


def ci_rule(e: dict[str, float]) -> str:
    """Pre-registered three-way decision on a paired difference CI."""
    if e["low"] > 0:
        return "supported"
    if e["high"] < 0:
        return "contradicted"
    return "inconclusive"
