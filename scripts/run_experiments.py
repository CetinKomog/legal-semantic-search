"""Run the dev grid, select one configuration per family, evaluate selections on test.

Usage:
    python scripts/run_experiments.py --config configs/experiments_v1.yaml [--families bm25 tfidf]

Outputs:
    reports/runs/<config-name>/dev_grid.json   every dev result (git-ignored, regenerable)
    reports/results_v1.json                    selections, dev+test metrics with CIs, timings
Re-running with --families merges into the existing results file.
"""

from __future__ import annotations

import argparse
import itertools
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_search.chunking import Chunk, chunk_corpus  # noqa: E402
from legal_search.embedding import MODELS, Encoder  # noqa: E402
from legal_search.eval import default_metrics, grouped_estimates, paired_bootstrap_diff, per_query_scores  # noqa: E402
from legal_search.fusion import rrf  # noqa: E402
from legal_search.lexical import BM25, TfIdf  # noqa: E402
from legal_search.retrieval import DenseRetriever, LexicalRetriever, rank_documents  # noqa: E402
from legal_search.schema import load_documents, load_queries, resolve_qrels, trap_doc_ids  # noqa: E402

METRICS = default_metrics()


def expand(family: dict[str, Any]) -> list[dict[str, Any]]:
    """Cartesian product of all list-valued keys of a family spec."""
    keys = [k for k, v in family.items() if isinstance(v, list)]
    fixed = {k: v for k, v in family.items() if not isinstance(v, list)}
    return [fixed | dict(zip(keys, combo)) for combo in itertools.product(*(family[k] for k in keys))]


def config_name(cfg: dict[str, Any]) -> str:
    return ",".join(f"{k}={v}" for k, v in sorted(cfg.items()) if k != "type")


class Runner:
    def __init__(self, conf: dict[str, Any]) -> None:
        self.conf = conf
        data = ROOT / conf["data_dir"]
        self.docs = load_documents(data / "corpus.jsonl")
        self.queries = load_queries(data / "queries.jsonl")
        split = json.loads((ROOT / conf["split_file"]).read_text(encoding="utf-8"))
        self.dev, self.test = set(split["dev"]), set(split["test"])
        self.qtext = [q.text for q in self.queries]
        self.qids = [q.query_id for q in self.queries]
        self.qrels = {q.query_id: resolve_qrels(q, self.docs) for q in self.queries}
        self.groups = {q.query_id: q.hard_case for q in self.queries}
        self.traps = {q.query_id: set(trap_doc_ids(q, self.docs)) for q in self.queries}
        self._chunks: dict[str, list[Chunk]] = {}
        self._encoders: dict[str, Encoder] = {}

    def chunks(self, name: str) -> list[Chunk]:
        if name not in self._chunks:
            params = dict(self.conf["chunkings"][name])
            self._chunks[name] = chunk_corpus(self.docs, params.pop("strategy"), **params)
        return self._chunks[name]

    def encoder(self, key: str) -> Encoder:
        if key not in self._encoders:
            self._encoders[key] = Encoder(MODELS[key])
        return self._encoders[key]

    def run(self, cfg: dict[str, Any]) -> tuple[dict[str, list[str]], dict[str, float]]:
        """Rank all queries with one configuration; return rankings and timings."""
        chunks = self.chunks(cfg["chunking"])
        t0 = time.perf_counter()
        if cfg["type"] == "bm25":
            r = LexicalRetriever(BM25(k1=cfg["k1"], b=cfg["b"], stem_prefix=cfg["stem_prefix"]))
        elif cfg["type"] == "tfidf":
            r = LexicalRetriever(TfIdf(stem_prefix=cfg["stem_prefix"]))
        else:
            r = DenseRetriever(self.encoder(cfg["model"]))
        r.fit(chunks)
        t1 = time.perf_counter()
        scores = r.chunk_scores(self.qtext)
        t2 = time.perf_counter()
        ranked = rank_documents(scores, chunks, k=self.conf["rank_depth"])
        t3 = time.perf_counter()
        n_q = len(self.qtext)
        timing = {"n_chunks": len(chunks), "index_build_s": t1 - t0,
                  "query_total_ms_per_q": 1000 * (t2 - t1) / n_q,
                  "ranking_ms_per_q": 1000 * (t3 - t2) / n_q}
        if isinstance(r, DenseRetriever):
            timing["query_encode_ms_per_q"] = 1000 * r.last_query_seconds / n_q
            timing["matmul_ms_per_q"] = 1000 * r.last_search_seconds / n_q
        return dict(zip(self.qids, ranked)), timing

    def scores(self, rankings: dict[str, list[str]], subset: set[str]) -> dict[str, dict[str, float]]:
        per_q = per_query_scores(rankings, {q: self.qrels[q] for q in subset}, METRICS)
        for qid in per_q:  # trap rate: share of top-10 that are trap documents (lexical_trap only)
            if self.traps[qid]:
                per_q[qid]["Trap@10"] = len(self.traps[qid].intersection(rankings[qid][:10])) / 10
        return per_q

    def estimates(self, per_q: dict[str, dict[str, float]]) -> dict[str, dict[str, dict[str, float]]]:
        bs = self.conf["bootstrap"]
        out: dict[str, dict[str, dict[str, float]]] = {}
        groups = {q: self.groups[q] for q in per_q}
        # Trap@10 only exists for trap queries; estimate it separately.
        base = {q: {m: v for m, v in s.items() if m != "Trap@10"} for q, s in per_q.items()}
        for g, ms in grouped_estimates(base, groups, bs["n_boot"], bs["seed"]).items():
            out[g] = {m: vars(e) for m, e in ms.items()}
        trap_q = {q: {"Trap@10": s["Trap@10"]} for q, s in per_q.items() if "Trap@10" in s}
        if trap_q:
            est = grouped_estimates(trap_q, {q: "lexical_trap" for q in trap_q}, bs["n_boot"], bs["seed"])
            out.setdefault("lexical_trap", {})["Trap@10"] = vars(est["lexical_trap"]["Trap@10"])
        return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, default=ROOT / "configs" / "experiments_v1.yaml")
    ap.add_argument("--families", nargs="*", default=None)
    ap.add_argument("--hybrid-only", action="store_true",
                    help="skip family runs; recompute hybrids from saved rankings")
    args = ap.parse_args()
    conf = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    runner = Runner(conf)
    sel_metric = conf["selection_metric"]
    run_dir = ROOT / "reports" / "runs" / args.config.stem
    run_dir.mkdir(parents=True, exist_ok=True)
    grid_path, out_path = run_dir / "dev_grid.json", ROOT / conf.get("results_file", "reports/results_v1.json")
    grid: dict[str, Any] = json.loads(grid_path.read_text()) if grid_path.exists() else {}
    results: dict[str, Any] = json.loads(out_path.read_text()) if out_path.exists() else {"families": {}}
    families = [] if args.hybrid_only else (args.families or list(conf["families"]))
    test_rankings: dict[str, dict[str, list[str]]] = {}

    for fam in families:
        best: tuple[float, dict[str, Any], dict[str, list[str]], dict[str, float]] | None = None
        for cfg in expand(conf["families"][fam]):
            rankings, timing = runner.run(cfg)
            dev_q = runner.scores(rankings, runner.dev)
            dev_mean = {m: float(np.mean([s[m] for s in dev_q.values()])) for m in METRICS}
            grid.setdefault(fam, {})[config_name(cfg)] = {"config": cfg, "dev": dev_mean, "timing": timing}
            print(f"[{fam}] {config_name(cfg):55s} dev {sel_metric}={dev_mean[sel_metric]:.3f}  "
                  f"MRR={dev_mean['MRR']:.3f}  ({timing['n_chunks']} chunks, {timing['index_build_s']:.1f}s)",
                  flush=True)
            if best is None or dev_mean[sel_metric] > best[0]:
                best = (dev_mean[sel_metric], cfg, rankings, timing)
            grid_path.write_text(json.dumps(grid, indent=1))
        assert best is not None
        _, cfg, rankings, timing = best
        test_rankings[fam] = rankings
        dev_q, test_q = runner.scores(rankings, runner.dev), runner.scores(rankings, runner.test)
        results["families"][fam] = {
            "selected_config": cfg, "timing": timing,
            "dev": runner.estimates(dev_q), "test": runner.estimates(test_q),
            "test_per_query": test_q,
        }
        (run_dir / f"rankings_{fam}.json").write_text(json.dumps(rankings))
        out_path.write_text(json.dumps(results, indent=1))
        print(f"==> {fam}: selected {config_name(cfg)}  test {sel_metric}="
              f"{results['families'][fam]['test']['all'][sel_metric]['mean']:.3f}", flush=True)

    # Headline hybrid: PRE-SPECIFIED members (bm25 + the dense family named in the config, default
    # e5-small), untuned RRF (k fixed in the config). Each member uses its own dev-selected config.
    # The variant with the dev-best dense member is computed as an ablation only, never as headline.
    fams = results["families"]
    hyb = conf["hybrid"]
    bs = conf["bootstrap"]
    headline_dense = hyb.get("dense_member", "dense-e5-small")
    dense = [f for f in fams if f.startswith("dense-")]

    def fuse(member: str) -> dict[str, Any]:
        rk = {f: json.loads((run_dir / f"rankings_{f}.json").read_text()) for f in ("bm25", member)}
        fused = {q: rrf([rk["bm25"][q], rk[member][q]], k=hyb["rrf_k"], depth=conf["rank_depth"])
                 for q in runner.qids}
        dev_q, test_q = runner.scores(fused, runner.dev), runner.scores(fused, runner.test)
        return {"selected_config": {"type": "rrf", "members": ["bm25", member], "rrf_k": hyb["rrf_k"],
                                    "pre_specified": member == headline_dense},
                "dev": runner.estimates(dev_q), "test": runner.estimates(test_q), "test_per_query": test_q}

    def paired(a: dict[str, Any]) -> dict[str, Any]:
        b, out = fams["bm25"]["test_per_query"], {}
        for g in ["all", "none", "lexical_gap", "lexical_trap"]:
            qs = sorted(q for q in a if g == "all" or runner.groups[q] == g)
            out[g] = vars(paired_bootstrap_diff([a[q][sel_metric] for q in qs], [b[q][sel_metric] for q in qs],
                                                bs["n_boot"], bs["seed"]))
        return out

    if "bm25" in fams and headline_dense in fams:
        fams["hybrid-rrf"] = fuse(headline_dense)
        diffs = {f: paired(fams[f]["test_per_query"]) for f in [headline_dense, "hybrid-rrf"]}
        results["paired_diff_vs_bm25"] = {"metric": sel_metric, "headline_dense": headline_dense, "diffs": diffs}
        dev_best = max(dense, key=lambda f: fams[f]["dev"]["all"][sel_metric]["mean"])
        results.pop("ablation_hybrid_dev_best_dense", None)
        if dev_best != headline_dense:
            abl = fuse(dev_best)
            abl["paired_diff_vs_bm25"] = paired(abl.pop("test_per_query"))
            results["ablation_hybrid_dev_best_dense"] = abl

    results["meta"] = {
        "config_file": args.config.resolve().relative_to(ROOT).as_posix(), "selection_metric": sel_metric,
        "n_docs": len(runner.docs), "n_dev": len(runner.dev), "n_test": len(runner.test),
        "python": platform.python_version(), "machine": platform.processor() or platform.machine(),
        "note": "SYNTHETIC corpus - scores are not evidence of real-world performance.",
    }
    out_path.write_text(json.dumps(results, indent=1))
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
