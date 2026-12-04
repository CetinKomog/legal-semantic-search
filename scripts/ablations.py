"""Step 4b/4c: chunking-strategy comparison and hybrid-search ablations.

Unlike run_experiments.py (which only evaluates dev-selected configurations on test),
ablations report every variant on both dev and test so the effect of one factor can be
seen. The configuration that would be chosen on dev is marked; it is the one to quote.

Usage: python scripts/ablations.py v1 [--models e5-small minilm-l12]
Outputs: reports/ablations_<v>.json, reports/ablations_<v>.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_experiments import Runner  # noqa: E402

from legal_search.chunking import Chunk  # noqa: E402
from legal_search.embedding import MODELS  # noqa: E402
from legal_search.eval import grouped_estimates  # noqa: E402
from legal_search.fusion import rrf  # noqa: E402
from legal_search.index import NumpyIndex, top_k  # noqa: E402
from legal_search.lexical import BM25, TfIdf  # noqa: E402
from legal_search.retrieval import doc_segments, max_pool  # noqa: E402

GROUPS = ["all", "none", "lexical_gap", "lexical_trap"]
METRIC = "nDCG@10"


class Ablator:
    def __init__(self, version: str) -> None:
        conf = yaml.safe_load((ROOT / "configs" / f"experiments_{version}.yaml").read_text(encoding="utf-8-sig"))
        self.version, self.conf = version, conf
        self.r = Runner(conf)
        self.doc_order = [d.doc_id for d in self.r.docs]
        res = json.loads((ROOT / conf["results_file"]).read_text())
        self.bm25_cfg = res["families"]["bm25"]["selected_config"]

    # -- score matrices aligned to self.doc_order --------------------------------------
    def _pool(self, chunk_scores: np.ndarray, chunks: list[Chunk]) -> np.ndarray:
        ids, starts = doc_segments(chunks)
        pooled = max_pool(chunk_scores, starts)
        pos = {d: i for i, d in enumerate(ids)}
        return pooled[:, [pos[d] for d in self.doc_order]]

    def lexical(self, kind: str, chunking: str, **p: Any) -> np.ndarray:
        chunks = self.r.chunks(chunking)
        m = BM25(**p) if kind == "bm25" else TfIdf(**p)
        m.fit([c.text for c in chunks])
        return self._pool(m.scores(self.r.qtext), chunks)

    def dense(self, model: str, chunking: str) -> np.ndarray:
        chunks = self.r.chunks(chunking)
        enc = self.r.encoder(model)
        idx = NumpyIndex(enc.encode_passages([c.text for c in chunks]))
        return self._pool(idx.scores(enc.encode_queries(self.r.qtext)), chunks)

    # -- evaluation ---------------------------------------------------------------------
    def rankings_from_scores(self, s: np.ndarray) -> dict[str, list[str]]:
        idx, _ = top_k(s, self.conf["rank_depth"])
        return {q: [self.doc_order[j] for j in row] for q, row in zip(self.r.qids, idx)}

    def evaluate(self, rankings: dict[str, list[str]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for part, subset in (("dev", self.r.dev), ("test", self.r.test)):
            per_q = self.r.scores(rankings, subset)
            base = {q: {METRIC: s[METRIC], "MRR": s["MRR"]} for q, s in per_q.items()}
            est = grouped_estimates(base, {q: self.r.groups[q] for q in base},
                                    self.conf["bootstrap"]["n_boot"], self.conf["bootstrap"]["seed"])
            out[part] = {g: {m: vars(e) for m, e in est[g].items()} for g in GROUPS if g in est}
            traps = [s["Trap@10"] for s in per_q.values() if "Trap@10" in s]
            out[part]["trap10"] = float(np.mean(traps)) if traps else None
        return out


def minmax(s: np.ndarray) -> np.ndarray:
    lo, hi = s.min(axis=1, keepdims=True), s.max(axis=1, keepdims=True)
    return (s - lo) / np.maximum(hi - lo, 1e-12)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("version", nargs="?", default="v1")
    ap.add_argument("--models", nargs="*", default=["e5-small", "minilm-l12"])
    ap.add_argument("--md-only", action="store_true", help="rewrite the markdown from the saved json")
    args = ap.parse_args()
    if args.md_only:
        write_md(json.loads((ROOT / "reports" / f"ablations_{args.version}.json").read_text()), args.version)
        return
    A = Ablator(args.version)
    chunkings = list(A.conf["chunkings"])
    results: dict[str, Any] = {"chunking": {}, "hybrid": {}, "bm25_config": A.bm25_cfg}
    b = {k: A.bm25_cfg[k] for k in ("k1", "b", "stem_prefix")}

    # ---- 4b chunking: every chunking for BM25 (selected params), TF-IDF and each dense model
    mats: dict[str, np.ndarray] = {}
    for ch in chunkings:
        print(f"chunking {ch} ...", flush=True)
        systems = {"bm25": A.lexical("bm25", ch, **b), "tfidf": A.lexical("tfidf", ch, stem_prefix=5)}
        for m in args.models:
            systems[f"dense-{m}"] = A.dense(m, ch)
        for name, s in systems.items():
            mats[f"{name}|{ch}"] = s
            results["chunking"].setdefault(name, {})[ch] = A.evaluate(A.rankings_from_scores(s))

    def best_chunking(name: str) -> str:
        return max(chunkings, key=lambda c: results["chunking"][name][c]["dev"]["all"][METRIC]["mean"])

    # ---- 4c hybrid ablations ------------------------------------------------------------
    bm25_s = mats[f"bm25|{best_chunking('bm25')}"]
    tfidf_s = mats[f"tfidf|{best_chunking('tfidf')}"]
    H = results["hybrid"]
    for m in args.models:
        name = f"dense-{m}"
        dense_s = mats[f"{name}|{best_chunking(name)}"]
        d_rank, b_rank = A.rankings_from_scores(dense_s), A.rankings_from_scores(bm25_s)
        t_rank = A.rankings_from_scores(tfidf_s)
        for k in (10, 30, 60, 100):  # RRF constant
            fused = {q: rrf([b_rank[q], d_rank[q]], k=k) for q in A.r.qids}
            H[f"rrf(bm25+{m}),k={k}"] = A.evaluate(fused)
        fused = {q: rrf([t_rank[q], d_rank[q]], k=60) for q in A.r.qids}
        H[f"rrf(tfidf+{m}),k=60"] = A.evaluate(fused)
        for alpha in np.round(np.linspace(0, 1, 11), 1):  # linear fusion of min-max normalized scores
            s = alpha * minmax(dense_s) + (1 - alpha) * minmax(bm25_s)
            H[f"linear(bm25+{m}),alpha={alpha}"] = A.evaluate(A.rankings_from_scores(s))
    if len(args.models) > 1:
        ranks = [A.rankings_from_scores(bm25_s)] + [
            A.rankings_from_scores(mats[f"dense-{m}|{best_chunking(f'dense-{m}')}"]) for m in args.models]
        H[f"rrf(bm25+{'+'.join(args.models)}),k=60"] = A.evaluate(
            {q: rrf([r[q] for r in ranks], k=60) for q in A.r.qids})
    sel = max(H, key=lambda h: H[h]["dev"]["all"][METRIC]["mean"])
    results["hybrid_selected_on_dev"] = sel
    results["best_chunking_on_dev"] = {n: best_chunking(n) for n in results["chunking"]}

    (ROOT / "reports" / f"ablations_{args.version}.json").write_text(json.dumps(results, indent=1))
    write_md(results, args.version)


HEADLINE = "rrf(bm25+e5-small),k=60"


def fmt(e: dict) -> str:
    return f"{e['mean']:.3f} [{e['low']:.3f}, {e['high']:.3f}]"


def write_md(res: dict[str, Any], v: str) -> None:
    L = [f"# Ablations {v} – chunking and hybrid search (SYNTHETIC corpus)", "",
         "Every variant is shown on dev and test. Test cells: nDCG@10 with 95% bootstrap CI. "
         "**Bold** = the variant a dev-score selection would pick; the other rows show how much the factor "
         "matters. These tables are ablations: the number quoted as the result is always the "
         f"**pre-specified headline hybrid**, `{HEADLINE}` (BM25 + e5-small, untuned RRF; see "
         f"`results_{v}.md`), marked ★ below.", "",
         "## Chunking strategies", "",
         "Documents are scored by the maximum score over their chunks. BM25 uses the dev-selected "
         f"parameters ({', '.join(f'{k}={res['bm25_config'][k]}' for k in ('k1', 'b', 'stem_prefix'))}).", "",
         "| system | chunking | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap |",
         "|---|---|---|---|---|---|---|"]
    for name, by in res["chunking"].items():
        best = res["best_chunking_on_dev"][name]
        for ch, r in by.items():
            cell = f"**{ch}**" if ch == best else ch
            L.append(f"| {name} | {cell} | {r['dev']['all'][METRIC]['mean']:.3f} | " +
                     " | ".join(fmt(r["test"][g][METRIC]) for g in GROUPS) + " |")
    L += ["", "## Hybrid search", "",
          "Dense members use their dev-best chunking. RRF fuses ranks; linear fusion mixes per-query "
          "min-max normalized scores: α·dense + (1−α)·BM25 (α=0 is BM25 alone, α=1 dense alone).", "",
          "| variant | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap | test Trap@10 ↓ |",
          "|---|---|---|---|---|---|---|"]
    for name, r in res["hybrid"].items():
        cell = f"**{name}**" if name == res["hybrid_selected_on_dev"] else name
        cell += " ★" if name == HEADLINE else ""
        trap = f"{r['test']['trap10']:.3f}" if r["test"]["trap10"] is not None else "–"
        L.append(f"| {cell} | {r['dev']['all'][METRIC]['mean']:.3f} | " +
                 " | ".join(fmt(r["test"][g][METRIC]) for g in GROUPS) + f" | {trap} |")
    L += ["", f"Dev selection picked `{res['hybrid_selected_on_dev']}`. Choosing among this many variants on "
          "a small dev set overfits: when the dev-best variant scores below the untuned headline on test, "
          "that is the expected selection effect, not a property of the method.",
          "Many variants are compared here; differences within the CIs should not be read as real.", ""]
    (ROOT / "reports" / f"ablations_{v}.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote reports/ablations_{v}.md")


if __name__ == "__main__":
    main()
