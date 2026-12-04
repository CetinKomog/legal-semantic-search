"""Cheap retrieval improvements on top of the headline hybrid (v2, SYNTHETIC).

Families (each: all variants on dev and test; ONE variant per family selected by dev nDCG@10 of the
resulting system; that variant's test result is compared with the unchanged headline):

  A. BM25 Turkish stemming variants (k1, b fixed to the headline's dev-selected values)
  B. Query expansion by pseudo-relevance feedback (BM25 RM3-style; dense Rocchio)
  C. Cross-encoder reranking of the headline's top documents (small multilingual model, CPU)

A hand-written lay→legal synonym lexicon is deliberately NOT tested: it would be written by the same
author as the templates (circularity, see reports/circularity_v2.md).

Usage: python scripts/improvements.py [--skip-rerank]  ->  reports/improvements_v2.md / .json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from ablations import Ablator, fmt  # noqa: E402
from legal_search.eval import paired_bootstrap_diff  # noqa: E402
from legal_search.fusion import rrf  # noqa: E402
from legal_search.index import l2_normalize  # noqa: E402
from legal_search.lexical import BM25  # noqa: E402

GROUPS = ["all", "none", "lexical_gap", "lexical_trap"]
METRIC = "nDCG@10"
CE_MODEL = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"


class Bench:
    def __init__(self) -> None:
        self.A = Ablator("v2")
        self.r = self.A.r
        cfg = self.A.bm25_cfg
        self.k1, self.b = cfg["k1"], cfg["b"]
        res = json.loads((ROOT / "reports" / "results_v2.json").read_text())
        self.dense_chunking = res["families"]["dense-e5-small"]["selected_config"]["chunking"]
        self.chunks = self.r.chunks(self.dense_chunking)
        enc = self.r.encoder("e5-small")
        self.P = l2_normalize(enc.encode_passages([c.text for c in self.chunks]))
        self.Q = l2_normalize(enc.encode_queries(self.r.qtext))
        self.bm25_base = self.bm25_scores(stem_prefix=5)
        self.dense_base = self.A._pool(self.Q @ self.P.T, self.chunks)
        self.rank_bm25 = self.rank(self.bm25_base)
        self.rank_dense = self.rank(self.dense_base)
        self.headline = self.hybrid(self.rank_bm25, self.rank_dense)

    # -- helpers ------------------------------------------------------------------------
    def rank(self, s: np.ndarray) -> dict[str, list[str]]:
        return self.A.rankings_from_scores(s)

    def hybrid(self, a: dict[str, list[str]], b: dict[str, list[str]]) -> dict[str, list[str]]:
        return {q: rrf([a[q], b[q]], k=60, depth=100) for q in self.r.qids}

    def fit_bm25(self, **tok: Any) -> BM25:
        m = BM25(k1=self.k1, b=self.b, **tok)
        m.fit([d.text for d in self.r.docs])  # whole documents, aligned with doc_order
        return m

    def bm25_scores(self, **tok: Any) -> np.ndarray:
        return self.fit_bm25(**tok).scores(self.r.qtext)

    def evaluate(self, rankings: dict[str, list[str]]) -> dict[str, Any]:
        return self.A.evaluate(rankings)

    def paired_vs(self, rk: dict[str, list[str]], base: dict[str, list[str]]) -> dict[str, Any]:
        a, b = self.r.scores(rk, self.r.test), self.r.scores(base, self.r.test)
        bs = self.A.conf["bootstrap"]
        out = {}
        for g in GROUPS:
            qs = sorted(q for q in a if g == "all" or self.r.groups[q] == g)
            out[g] = vars(paired_bootstrap_diff([a[q][METRIC] for q in qs], [b[q][METRIC] for q in qs],
                                                bs["n_boot"], bs["seed"]))
        return out


# -- A. stemming ------------------------------------------------------------------------------
STEM_VARIANTS = {
    "prefix5 (headline)": {"stem_prefix": 5},
    "no stemming": {"stem_prefix": None},
    "prefix4": {"stem_prefix": 4},
    "prefix6": {"stem_prefix": 6},
    "prefix7": {"stem_prefix": 7},
    "suffix-strip": {"stem_prefix": None, "stemmer": "suffix"},
    "suffix-strip + prefix6": {"stem_prefix": 6, "stemmer": "suffix"},
    "snowball": {"stem_prefix": None, "stemmer": "snowball"},
    "snowball + prefix6": {"stem_prefix": 6, "stemmer": "snowball"},
}


def family_stemming(B: Bench) -> dict[str, Any]:
    rows = {}
    for name, tok in STEM_VARIANTS.items():
        rk = B.rank(B.bm25_scores(**tok))
        rows[name] = {"bm25": B.evaluate(rk), "hybrid": B.evaluate(B.hybrid(rk, B.rank_dense)),
                      "_rk": rk}
        print(f"[stem] {name:26s} dev hybrid {rows[name]['hybrid']['dev']['all'][METRIC]['mean']:.3f}", flush=True)
    return rows


# -- B. query expansion -----------------------------------------------------------------------
def bm25_prf(B: Bench, fb_docs: int, fb_terms: int, lam: float) -> np.ndarray:
    """RM3-style: mix the original (L1-normalized) query with the top terms of the feedback documents."""
    m = B.fit_bm25(stem_prefix=5)
    q0 = m.query_matrix(B.r.qtext).astype(np.float32).tocsr()
    s0 = m.score_matrix(q0)
    tf = m.tf.tocsr().astype(np.float32)
    lens = np.asarray(tf.sum(axis=1)).ravel()
    p_td = sparse.diags(1 / np.maximum(lens, 1)) @ tf                     # P(t|d)
    df = np.bincount(tf.indices, minlength=tf.shape[1]) / tf.shape[0]
    allowed = df <= 0.3                                                   # drop near-stopwords
    rows = []
    for i in range(q0.shape[0]):
        top = np.argsort(-s0[i])[:fb_docs]
        w = s0[i, top] / max(s0[i, top].sum(), 1e-9)                      # P(d|q) ∝ score
        pt = (sparse.csr_matrix(w) @ p_td[top]).toarray().ravel() * allowed
        keep = np.argsort(-pt)[:fb_terms]
        exp = np.zeros(tf.shape[1], np.float32)
        exp[keep] = pt[keep] / max(pt[keep].sum(), 1e-9)
        orig = q0[i].toarray().ravel()
        orig = orig / max(orig.sum(), 1e-9)
        rows.append(lam * orig + (1 - lam) * exp)
    return m.score_matrix(sparse.csr_matrix(np.vstack(rows)))


def dense_prf(B: Bench, k: int, beta: float) -> np.ndarray:
    """Rocchio: q' = normalize(q + beta · mean of the top-k chunk vectors)."""
    s = B.Q @ B.P.T
    top = np.argsort(-s, axis=1)[:, :k]
    q2 = l2_normalize(B.Q + beta * B.P[top].mean(axis=1))
    return B.A._pool(q2 @ B.P.T, B.chunks)


def family_expansion(B: Bench) -> dict[str, Any]:
    rows: dict[str, Any] = {}
    for fd in (3, 5, 10):
        for ft in (10, 20):
            for lam in (0.5, 0.7):
                name = f"BM25-PRF docs={fd} terms={ft} λ={lam}"
                rk = B.rank(bm25_prf(B, fd, ft, lam))
                rows[name] = {"bm25": B.evaluate(rk), "hybrid": B.evaluate(B.hybrid(rk, B.rank_dense)), "_rk": rk,
                              "_kind": "bm25"}
                print(f"[qe] {name:36s} dev hybrid {rows[name]['hybrid']['dev']['all'][METRIC]['mean']:.3f}", flush=True)
    for k in (3, 5, 10):
        for beta in (0.5, 1.0):
            name = f"dense-PRF k={k} β={beta}"
            rk = B.rank(dense_prf(B, k, beta))
            rows[name] = {"dense": B.evaluate(rk), "hybrid": B.evaluate(B.hybrid(B.rank_bm25, rk)), "_rk": rk,
                          "_kind": "dense"}
            print(f"[qe] {name:36s} dev hybrid {rows[name]['hybrid']['dev']['all'][METRIC]['mean']:.3f}", flush=True)

    def best(kind: str) -> str:
        return max((n for n in rows if rows[n]["_kind"] == kind),
                   key=lambda n: rows[n]["hybrid"]["dev"]["all"][METRIC]["mean"])
    bb, bd = best("bm25"), best("dense")
    rk = B.hybrid(rows[bb]["_rk"], rows[bd]["_rk"])
    rows[f"both: [{bb}] + [{bd}]"] = {"hybrid": B.evaluate(rk), "_rk_h": rk, "_kind": "both"}
    return rows


# -- C. cross-encoder reranking ---------------------------------------------------------------
def family_rerank(B: Bench, depth_max: int = 20) -> dict[str, Any]:
    import legal_search.embedding  # noqa: F401  (sets HF_HOME to the project cache)
    from sentence_transformers import CrossEncoder

    ce = CrossEncoder(CE_MODEL, max_length=256, device="cpu")
    chunk_scores = B.Q @ B.P.T
    by_doc: dict[str, list[int]] = {}
    for j, c in enumerate(B.chunks):
        by_doc.setdefault(c.doc_id, []).append(j)
    ce_scores: dict[str, dict[str, float]] = {}
    t0 = time.perf_counter()
    for i, q in enumerate(B.r.qids):
        cand = B.headline[q][:depth_max]
        passages = [B.chunks[max(by_doc[d], key=lambda j: chunk_scores[i, j])].text for d in cand]
        s = ce.predict([(B.r.qtext[i], p) for p in passages], batch_size=depth_max)
        ce_scores[q] = dict(zip(cand, map(float, s)))
    ms_per_q = 1000 * (time.perf_counter() - t0) / len(B.r.qids)
    print(f"[rerank] cross-encoder: {ms_per_q:.0f} ms/query for top {depth_max}", flush=True)
    rows: dict[str, Any] = {}
    for depth in (10, 20):
        for mode in ("ce-only", "rrf(hybrid, ce)"):
            rk = {}
            for q in B.r.qids:
                head, tail = B.headline[q][:depth], B.headline[q][depth:]
                ce_order = sorted(head, key=lambda d: -ce_scores[q][d])
                new = ce_order if mode == "ce-only" else rrf([head, ce_order], k=60, depth=depth)
                rk[q] = new + tail
            name = f"rerank top{depth} {mode}"
            rows[name] = {"hybrid": B.evaluate(rk), "_rk_h": rk, "ms_per_query": ms_per_q * depth / depth_max}
            print(f"[rerank] {name:30s} dev {rows[name]['hybrid']['dev']['all'][METRIC]['mean']:.3f}", flush=True)
    return rows


# -- report -----------------------------------------------------------------------------------
def table(rows: dict[str, Any], key: str, selected: str, extra: str | None = None) -> list[str]:
    head = "| variant | dev nDCG@10 | " + " | ".join(f"test {g}" for g in GROUPS) + " |"
    L = [head, "|---|---|" + "---|" * len(GROUPS)]
    for name, r in rows.items():
        if key not in r:
            continue
        e = r[key]
        cell = f"**{name}**" if name == selected else name
        L.append(f"| {cell} | {e['dev']['all'][METRIC]['mean']:.3f} | " +
                 " | ".join(fmt(e["test"][g][METRIC]) for g in GROUPS) + " |")
    return L


def diff_row(name: str, d: dict[str, Any]) -> str:
    return f"| {name} | " + " | ".join(
        f"{d[g]['mean']:+.3f} [{d[g]['low']:+.3f}, {d[g]['high']:+.3f}]" for g in GROUPS) + " |"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-rerank", action="store_true")
    args = ap.parse_args()
    B = Bench()
    head_eval = B.evaluate(B.headline)
    print(f"headline check: test nDCG@10 {head_eval['test']['all'][METRIC]['mean']:.3f}", flush=True)
    fams = {"A. BM25 stemming": family_stemming(B), "B. Query expansion (PRF)": family_expansion(B)}
    if not args.skip_rerank:
        fams["C. Cross-encoder reranking"] = family_rerank(B)

    out: dict[str, Any] = {"headline": head_eval, "families": {}}
    L = ["# Cheap retrieval improvements – v2 (SYNTHETIC)", "",
         "> Synthetic corpus; tested against the **unchanged pre-specified headline** (BM25 + e5-small, "
         "untuned RRF). Improvements are reported separately and do not replace the headline.", "",
         "Protocol: within each family every variant is scored on dev and test; **bold** = the single "
         "variant selected by dev nDCG@10 of the resulting hybrid system; only that variant's test "
         "difference to the headline (paired bootstrap, 95% CI) is the family's result. Other rows are "
         "for context; differences inside the CIs should not be read as real. BM25 k1/b stay at the "
         f"headline's dev-selected values (k1={B.k1}, b={B.b}); dense = e5-small, {B.dense_chunking} chunks.",
         "",
         f"Headline (reference): dev {head_eval['dev']['all'][METRIC]['mean']:.3f}, test "
         + " | ".join(f"{g} {fmt(head_eval['test'][g][METRIC])}" for g in GROUPS), "",
         "A hand-written lay→legal synonym lexicon was not tested: it would be written by the same author "
         "as the templates (circularity, `reports/circularity_v2.md`).", ""]
    summary = ["## Summary: selected variant per family vs headline (test, paired difference)", "",
               "| family: selected variant | " + " | ".join(GROUPS) + " |", "|---|" + "---|" * len(GROUPS)]
    for fam, rows in fams.items():
        sel = max(rows, key=lambda n: rows[n]["hybrid"]["dev"]["all"][METRIC]["mean"])
        rk_sel = rows[sel].get("_rk_h") or (B.hybrid(rows[sel]["_rk"], B.rank_dense)
                                            if rows[sel].get("_kind", "bm25") != "dense" else
                                            B.hybrid(B.rank_bm25, rows[sel]["_rk"]))
        d = B.paired_vs(rk_sel, B.headline)
        summary.append(diff_row(f"{fam}: {sel}", d))
        L += [f"## {fam}", "", "System = hybrid with the variant plugged in.", ""] + table(rows, "hybrid", sel) + [""]
        if fam.startswith("A"):
            L += ["BM25 alone with each stemming variant:", ""] + table(rows, "bm25", "") + [""]
        if fam.startswith("C"):
            ms = next(iter(rows.values()))["ms_per_query"]
            L += [f"Cost: cross-encoder `{CE_MODEL}` (118M params, multilingual, trained on mMARCO – not on "
                  f"legal text) scores each candidate's best e5 chunk; ≈ {ms * 2:.0f} ms per query for the top 20 "
                  "on this CPU (i7-10750H), i.e. ~1–2 s added latency – usable for a demo, slow for interactive "
                  "use.", ""]
        out["families"][fam] = {"selected": sel, "paired_vs_headline_test": d,
                                "variants": {n: {k: v for k, v in r.items() if not k.startswith("_")}
                                             for n, r in rows.items()}}
    L[len(L):] = [""] + summary + ["", "An interval that excludes 0 is a difference robust to query resampling "
                                     "on this synthetic set; it is still not evidence for real data.", ""]
    (ROOT / "reports" / "improvements_v2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "reports" / "improvements_v2.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
