"""End-to-end latency of the local web UI's search API (SYNTHETIC corpus).

Starts the FastAPI app on 127.0.0.1 in a background thread (same engine as scripts/web_ui.py), sends every
v2 test query text over HTTP to /api/search (hybrid, k=10) with and without a metadata filter, and writes
reports/webui_latency.md/.json. Latency includes HTTP, query encoding, BM25, dense search, fusion, filtering
and snippet/highlight generation; it excludes model loading (done once at start).

Usage: python scripts/bench_webui.py [--port 8765] [--repeats 3]
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("HF_HOME", str(ROOT / "models"))
if (ROOT / "models" / "hub" / "models--intfloat--multilingual-e5-small").exists():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

import uvicorn  # noqa: E402

from legal_search.schema import load_queries  # noqa: E402
from legal_search.search import SearchEngine  # noqa: E402
from legal_search.webapp import create_app  # noqa: E402


def percentile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    return s[min(len(s) - 1, int(round(q * (len(s) - 1))))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()

    data = ROOT / "data" / "synthetic" / "v2"
    engine = SearchEngine(data / "corpus.jsonl")
    server = uvicorn.Server(uvicorn.Config(create_app(engine), host="127.0.0.1", port=args.port, log_level="warning"))
    th = threading.Thread(target=server.run, daemon=True)
    th.start()
    while not server.started:
        time.sleep(0.05)

    split = json.loads((ROOT / "queries" / "split_v2.json").read_text())
    texts = [q.text for q in load_queries(data / "queries.jsonl") if q.query_id in set(split["test"])]
    base = f"http://127.0.0.1:{args.port}/api/search?"

    def run(extra: dict[str, str]) -> list[float]:
        out = []
        for _ in range(args.repeats):
            for t in texts:
                url = base + urllib.parse.urlencode({"q": t, "k": 10, "mode": "hybrid", **extra})
                t0 = time.perf_counter()
                with urllib.request.urlopen(url) as r:
                    r.read()
                out.append((time.perf_counter() - t0) * 1000)
        return out

    run({})                                   # warm-up pass (not recorded)
    results = {}
    for name, extra in (("no_filter", {}), ("filter_chamber_type_Hukuk", {"chamber_type": "Hukuk"})):
        ms = run(extra)
        results[name] = {"n_requests": len(ms), "median_ms": statistics.median(ms), "p90_ms": percentile(ms, 0.9),
                         "mean_ms": statistics.fmean(ms), "max_ms": max(ms)}
    server.should_exit = True
    th.join(timeout=10)

    meta = {"corpus": "data/synthetic/v2 (SYNTHETIC, 336 documents)", "queries": f"{len(texts)} v2 test queries",
            "repeats": args.repeats, "endpoint": "/api/search?mode=hybrid&k=10", "cpu": platform.processor(),
            "python": platform.python_version(), "note": "single client, sequential requests, after one warm-up pass"}
    (ROOT / "reports" / "webui_latency.json").write_text(json.dumps({"meta": meta, "results": results}, indent=1),
                                                         encoding="utf-8")
    lines = ["# Web UI search latency (SYNTHETIC corpus)", "",
             f"- {meta['queries']}, {args.repeats} repeats each, sequential HTTP requests from one client after a "
             "warm-up pass; endpoint `/api/search?mode=hybrid&k=10` on 127.0.0.1.",
             "- Includes HTTP, query encoding (e5-small), BM25, dense search, RRF, filtering and snippet "
             "highlighting; excludes one-time model and index loading.",
             f"- CPU: {meta['cpu']}; Python {meta['python']}. Produced by `scripts/bench_webui.py`.", "",
             "| condition | requests | median ms | p90 ms | mean ms | max ms |", "|---|---|---|---|---|---|"]
    for name, r in results.items():
        lines.append(f"| {name} | {r['n_requests']} | {r['median_ms']:.1f} | {r['p90_ms']:.1f} | {r['mean_ms']:.1f} | "
                     f"{r['max_ms']:.1f} |")
    (ROOT / "reports" / "webui_latency.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
