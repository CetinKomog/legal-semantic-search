"""Synthetic reference value for the hub-document hypothesis (H4 in docs/preregistration.md).

Applies `legal_search.judging.hub_stats` (the exact definition used later on judged real data) to the saved
v2 TEST rankings of BM25 and e5-small with the synthetic relevance labels. Output:
reports/hub_reference_v2.json. Synthetic data only.

Usage: python scripts/hub_reference.py
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from legal_search.judging import hub_stats  # noqa: E402
from run_experiments import Runner  # noqa: E402


def main() -> None:
    conf = yaml.safe_load((ROOT / "configs" / "experiments_v2.yaml").read_text(encoding="utf-8"))
    r = Runner(conf)
    run_dir = ROOT / "reports" / "runs" / "experiments_v2"
    out = {"note": "SYNTHETIC v2 test queries (all groups), synthetic issue-derived relevance labels",
           "n_test_queries": len(r.test)}
    for name, file in (("bm25", "rankings_bm25.json"), ("dense", "rankings_dense-e5-small.json")):
        rk = json.loads((run_dir / file).read_text())
        h = hub_stats({q: rk[q] for q in r.test}, {q: r.qrels[q] for q in r.test}, n_docs=len(r.docs))
        lay = [q for q in r.test if r.groups[q] == "lexical_gap"]
        h["lay_only"] = hub_stats({q: rk[q] for q in lay}, {q: r.qrels[q] for q in lay},
                                  n_docs=len(r.docs))["hub_share"]
        rng = random.Random(0)
        h["by_n_queries"] = {}
        for n in range(10, 45, 5):                         # judged sets will be ~10-40 queries
            vals = [hub_stats({q: rk[q] for q in qs}, {q: r.qrels[q] for q in qs}, n_docs=len(r.docs))["hub_share"]
                    for qs in (rng.sample(sorted(r.test), n) for _ in range(500))]
            h["by_n_queries"][n] = float(np.mean(vals))
        out[name] = h
        print(f"{name}: hub share {h['hub_share']:.3f} (top {h['top_docs']} of {h['n_docs']} docs, "
              f"{h['wrong_slots']} wrong slots); lay only {h['lay_only']:.3f}; by n: "
              + ", ".join(f"{n}: {v:.3f}" for n, v in h["by_n_queries"].items()))
    (ROOT / "reports" / "hub_reference_v2.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
