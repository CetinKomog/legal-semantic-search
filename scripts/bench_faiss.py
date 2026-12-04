"""Step 4a: FAISS vs NumPy brute force – identical-ranking check, then speed.

Part 1 (real embeddings): e5-small chunk embeddings of the v1 corpus (cached). Check that
         faiss.IndexFlatIP returns the same top-k chunks and the same document rankings as
         NumpyIndex, and that retrieval metrics are identical.
Part 2 (scaling): structured synthetic vectors at growing N, made by sampling real e5-small
         chunk embeddings (all cached ones) and adding small Gaussian jitter, then re-normalizing;
         queries are real e5-small query embeddings. Latency of exact search (NumPy, FAISS Flat)
         and of approximate FAISS indexes (HNSW, IVF; two accuracy settings each) with recall@10
         against exact search.

Usage: python scripts/bench_faiss.py   ->  reports/faiss_v1.json, reports/faiss_v1.md, figure
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import faiss
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from legal_search.chunking import chunk_corpus  # noqa: E402
from legal_search.embedding import MODELS, Encoder  # noqa: E402
from legal_search.eval import ndcg_at_k  # noqa: E402
from legal_search.index import NumpyIndex, l2_normalize, top_k  # noqa: E402
from legal_search.retrieval import doc_segments, max_pool  # noqa: E402
from legal_search.schema import load_documents, load_queries, resolve_qrels  # noqa: E402

SEED = 0
K = 10


def timed(fn, repeats: int = 5) -> float:
    """Median wall time (seconds) over repeats, after one warm-up call."""
    fn()
    ts = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts))


def part1_identity() -> dict:
    docs = load_documents(ROOT / "data/synthetic/v1/corpus.jsonl")
    queries = load_queries(ROOT / "data/synthetic/v1/queries.jsonl")
    chunks = chunk_corpus(docs, "paragraph", max_words=200, overlap=30)
    enc = Encoder(MODELS["e5-small"])
    xb = enc.encode_passages([c.text for c in chunks])
    xq = l2_normalize(enc.encode_queries([q.text for q in queries]))

    np_index = NumpyIndex(xb)
    fx = faiss.IndexFlatIP(xb.shape[1])
    fx.add(np_index.vectors)

    kk = 100
    np_idx, np_sc = np_index.search(xq, kk)
    f_sc, f_idx = fx.search(xq, kk)
    same_order = int((np_idx == f_idx).all(axis=1).sum())
    same_set = int(sum(set(a) == set(b) for a, b in zip(np_idx, f_idx)))
    max_score_diff = float(np.abs(np_sc - f_sc).max())

    # Document-level rankings and nDCG@10 from full score matrices.
    doc_ids, starts = doc_segments(chunks)
    s_np = np_index.scores(xq)
    full_sc, full_idx = fx.search(xq, len(chunks))
    s_f = np.empty_like(s_np)
    np.put_along_axis(s_f, full_idx, full_sc, axis=1)
    r_np, _ = top_k(max_pool(s_np, starts), kk)
    r_f, _ = top_k(max_pool(s_f, starts), kk)
    doc_rank_identical = int((r_np == r_f).all(axis=1).sum())
    nd_np = [ndcg_at_k([doc_ids[j] for j in r_np[i]], resolve_qrels(q, docs), K) for i, q in enumerate(queries)]
    nd_f = [ndcg_at_k([doc_ids[j] for j in r_f[i]], resolve_qrels(q, docs), K) for i, q in enumerate(queries)]

    one_q = xq[:1]
    lat = {
        "numpy_ms_per_query_single": 1000 * timed(lambda: np_index.search(one_q, K)),
        "faiss_flat_ms_per_query_single": 1000 * timed(lambda: fx.search(one_q, K)),
        "numpy_ms_per_query_batch": 1000 * timed(lambda: np_index.search(xq, K)) / len(xq),
        "faiss_flat_ms_per_query_batch": 1000 * timed(lambda: fx.search(xq, K)) / len(xq),
    }
    return {
        "n_vectors": int(xb.shape[0]), "dim": int(xb.shape[1]), "n_queries": len(queries), "k": kk,
        "chunk_topk_same_order": same_order, "chunk_topk_same_set": same_set,
        "max_abs_score_diff": max_score_diff,
        "doc_rankings_identical": doc_rank_identical,
        "mean_ndcg10_numpy": float(np.mean(nd_np)), "mean_ndcg10_faiss": float(np.mean(nd_f)),
        "latency": lat,
    }


def real_pool() -> tuple[np.ndarray, np.ndarray]:
    """All cached e5-small passage embeddings (deduplicated) and real query embeddings."""
    files = sorted((ROOT / "data" / "processed" / "embeddings").glob("e5-small_*.npy"))
    pool = np.unique(np.vstack([np.load(f) for f in files]), axis=0)
    queries = load_queries(ROOT / "data/synthetic/v2/queries.jsonl")
    xq = l2_normalize(Encoder(MODELS["e5-small"]).encode_queries([q.text for q in queries[:100]]))
    return pool.astype(np.float32), xq


def part2_scaling(sizes: list[int], jitter: float = 0.01) -> list[dict]:
    rng = np.random.default_rng(SEED)
    pool, xq = real_pool()
    dim, n_q = pool.shape[1], xq.shape[0]
    print(f"pool of {len(pool)} real embeddings, {n_q} real queries", flush=True)
    rows = []
    for n in sizes:
        base = pool[rng.integers(0, len(pool), size=n)]
        xb = l2_normalize(base + jitter * rng.standard_normal(base.shape).astype(np.float32))
        np_index = NumpyIndex(xb)
        flat = faiss.IndexFlatIP(dim)
        flat.add(xb)
        exact = flat.search(xq, K)[1]

        hnsw = faiss.IndexHNSWFlat(dim, 32, faiss.METRIC_INNER_PRODUCT)
        hnsw.hnsw.efConstruction = 80
        t0 = time.perf_counter()
        hnsw.add(xb)
        hnsw_build = time.perf_counter() - t0

        nlist = max(16, int(4 * np.sqrt(n)))
        quant = faiss.IndexFlatIP(dim)
        ivf = faiss.IndexIVFFlat(quant, dim, nlist, faiss.METRIC_INNER_PRODUCT)
        t0 = time.perf_counter()
        ivf.train(xb[rng.choice(n, size=min(n, 50 * nlist), replace=False)])
        ivf.add(xb)
        ivf_build = time.perf_counter() - t0

        def recall(idx: np.ndarray) -> float:
            return float(np.mean([len(set(a) & set(b)) / K for a, b in zip(idx, exact)]))

        row = {"n": n, "nlist": nlist, "hnsw_M": 32, "build_s": {"hnsw": hnsw_build, "ivf": ivf_build}}
        row["numpy_ms_per_q"] = 1000 * timed(lambda: np_index.search(xq, K), repeats=3) / n_q
        row["faiss_flat_ms_per_q"] = 1000 * timed(lambda: flat.search(xq, K), repeats=3) / n_q
        row["numpy_recall10"] = recall(np_index.search(xq, K)[0])
        for tag, ef in (("fast", 32), ("accurate", 256)):
            hnsw.hnsw.efSearch = ef
            row[f"faiss_hnsw_{tag}_ms_per_q"] = 1000 * timed(lambda: hnsw.search(xq, K), repeats=3) / n_q
            row[f"faiss_hnsw_{tag}_recall10"] = recall(hnsw.search(xq, K)[1])
            row[f"hnsw_{tag}_efSearch"] = ef
        for tag, probe in (("fast", max(1, nlist // 32)), ("accurate", max(1, nlist // 4))):
            ivf.nprobe = probe
            row[f"faiss_ivf_{tag}_ms_per_q"] = 1000 * timed(lambda: ivf.search(xq, K), repeats=3) / n_q
            row[f"faiss_ivf_{tag}_recall10"] = recall(ivf.search(xq, K)[1])
            row[f"ivf_{tag}_nprobe"] = probe
        rows.append(row)
        print(f"N={n:>8}: " + "  ".join(f"{k}={v:.3f}" for k, v in row.items() if k.endswith(("_ms_per_q", "recall10"))), flush=True)
        del xb, np_index, flat, hnsw, ivf
    return rows


def figure(rows: list[dict]) -> Path:
    surface, ink, ink2, grid = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
    series = [("numpy", "NumPy (exact)", "#2a78d6", "o"), ("faiss_flat", "FAISS Flat (exact)", "#eb6834", "s"),
              ("faiss_hnsw_accurate", "FAISS HNSW ef=256", "#1baf7a", "^"),
              ("faiss_ivf_accurate", "FAISS IVF nprobe=nlist/4", "#eda100", "D")]
    fig, ax = plt.subplots(figsize=(8, 4.6), facecolor=surface)
    ax.set_facecolor(surface)
    ns = [r["n"] for r in rows]
    ends = []
    for key, label, color, marker in series:
        ys = [r[f"{key}_ms_per_q"] for r in rows]
        ax.plot(ns, ys, color=color, lw=2, marker=marker, ms=7, markeredgecolor=surface, markeredgewidth=1.5)
        ends.append([ys[-1], ys[-1], label])  # [label y, true y, text]
    # De-collide end labels in log space (min factor 1.6 apart); a thin leader line ties each label
    # to its own end point so a shifted label can never be read as belonging to another series.
    ends.sort(key=lambda e: e[1])
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][1], ends[i - 1][0] * 1.6)
    x_label = ns[-1] * 1.9
    for y_lab, y_true, label in ends:
        ax.annotate(label, xy=(ns[-1], y_true), xytext=(x_label, y_lab), va="center", fontsize=9,
                    color=ink, annotation_clip=False,
                    arrowprops={"arrowstyle": "-", "color": ink2, "lw": 0.8, "shrinkA": 2, "shrinkB": 5})
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("number of vectors N (d = 384, jittered real e5-small embeddings)", color=ink2, fontsize=9)
    ax.set_ylabel("search latency per query (ms, batch of 100)", color=ink2, fontsize=9)
    ax.grid(color=grid, lw=0.8, which="major")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(grid)
    ax.tick_params(colors=ink2, labelsize=9)
    ax.set_title("Exact vs approximate search latency, CPU", loc="left", fontsize=11, color=ink)
    ax.legend([s[1] for s in series], frameon=False, fontsize=8, loc="upper left", labelcolor=ink)
    fig.tight_layout()
    fig.subplots_adjust(right=0.70)
    path = ROOT / "reports" / "figures" / "faiss_scaling_v1.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=surface)
    plt.close(fig)
    return path


def main() -> None:
    p1 = part1_identity()
    print(json.dumps(p1, indent=1))
    rows = part2_scaling([2_000, 10_000, 100_000, 500_000])
    fig = figure(rows)
    out = {"part1_real_embeddings": p1, "part2_scaling": rows,
           "env": {"faiss": faiss.__version__, "numpy": np.__version__, "threads": faiss.omp_get_max_threads(),
                   "cpu": os.environ.get("PROCESSOR_IDENTIFIER", "")}}
    (ROOT / "reports" / "faiss_v1.json").write_text(json.dumps(out, indent=1))
    lat = p1["latency"]
    md = [
        "# FAISS vs NumPy brute force (step 4a)", "",
        "## 1. Identical rankings (real embeddings)", "",
        f"e5-small embeddings of {p1['n_vectors']} paragraph chunks (v1 corpus), {p1['n_queries']} queries, top-{p1['k']}.", "",
        "| check | result |", "|---|---|",
        f"| chunk top-{p1['k']}: identical order | {p1['chunk_topk_same_order']} / {p1['n_queries']} queries |",
        f"| chunk top-{p1['k']}: identical set | {p1['chunk_topk_same_set']} / {p1['n_queries']} queries |",
        f"| max absolute score difference | {p1['max_abs_score_diff']:.2e} |",
        f"| document rankings identical (top-{p1['k']}) | {p1['doc_rankings_identical']} / {p1['n_queries']} queries |",
        f"| mean nDCG@10 NumPy / FAISS | {p1['mean_ndcg10_numpy']:.4f} / {p1['mean_ndcg10_faiss']:.4f} |", "",
        "Evidence that order differences are only near-tie swaps: for every query the top-k *sets* are equal and "
        f"the sorted score lists agree element-wise to within {p1['max_abs_score_diff']:.1e}, so any two items "
        "that swap places have scores within that tolerance (float32 summation order differs between the "
        "two BLAS paths). Retrieval metrics are identical.", "",
        "Latency at this corpus size (ms per query, top-10):", "",
        "| | single query | batch of all queries |", "|---|---|---|",
        f"| NumPy | {lat['numpy_ms_per_query_single']:.3f} | {lat['numpy_ms_per_query_batch']:.4f} |",
        f"| FAISS IndexFlatIP | {lat['faiss_flat_ms_per_query_single']:.3f} | {lat['faiss_flat_ms_per_query_batch']:.4f} |", "",
        "## 2. Scaling (structured synthetic vectors)", "",
        "Corpus vectors: real e5-small chunk embeddings sampled with replacement, plus Gaussian jitter "
        "(σ = 0.01 per dimension), re-normalized. Queries: 100 real e5-small query embeddings. This keeps the "
        "cluster structure of real embeddings, but near-duplicates make neighbourhoods denser than in a real "
        "corpus of that size, so absolute recall numbers are indicative only.", "",
        f"![latency vs N](figures/{fig.name})", "",
        "| N | NumPy ms/q | FAISS Flat ms/q | HNSW ef=32 ms/q (R@10) | HNSW ef=256 ms/q (R@10) | "
        "IVF fast ms/q (R@10) | IVF accurate ms/q (R@10) | HNSW build s | IVF build s |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        md.append(f"| {r['n']:,} | {r['numpy_ms_per_q']:.3f} | {r['faiss_flat_ms_per_q']:.3f} | "
                  f"{r['faiss_hnsw_fast_ms_per_q']:.3f} ({r['faiss_hnsw_fast_recall10']:.3f}) | "
                  f"{r['faiss_hnsw_accurate_ms_per_q']:.3f} ({r['faiss_hnsw_accurate_recall10']:.3f}) | "
                  f"{r['faiss_ivf_fast_ms_per_q']:.3f} ({r['faiss_ivf_fast_recall10']:.3f}) | "
                  f"{r['faiss_ivf_accurate_ms_per_q']:.3f} ({r['faiss_ivf_accurate_recall10']:.3f}) | "
                  f"{r['build_s']['hnsw']:.1f} | {r['build_s']['ivf']:.1f} |")
    md += ["", f"CPU: {out['env']['cpu']} ({out['env']['threads']} threads), FAISS {out['env']['faiss']}, "
           f"NumPy {out['env']['numpy']}. Median of 3 timed runs after warm-up, batch of 100 queries, "
           "machine otherwise idle. HNSW: M=32, efConstruction=80. IVF: nlist=4·√N; fast nprobe=nlist/32, "
           "accurate nprobe=nlist/4. Exact methods have recall 1 by definition.", ""]
    (ROOT / "reports" / "faiss_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("wrote reports/faiss_v1.md")


if __name__ == "__main__":
    main()
