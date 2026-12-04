"""Error analysis of the headline hybrid (BM25 + e5-small, RRF k=60) on v2 TEST hard-case queries.

Rebuilds the headline fusion from the saved member rankings, and for every lexical_gap / lexical_trap
test query records: nDCG@10, rank of the first relevant document, what the top 5 were (issue labels),
and where each member system placed the first relevant document. Output: reports/error_analysis.json
(raw) – the narrative is in reports/error_analysis.md.

Usage: python scripts/error_analysis.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from legal_search.eval import ndcg_at_k  # noqa: E402
from legal_search.fusion import rrf  # noqa: E402
from run_experiments import Runner  # noqa: E402

FAIL_NDCG = 0.5  # a query "fails" if nDCG@10 < 0.5 ...
FAIL_RANK = 3    # ... or its first relevant document is below rank 3


def first_rel(ranking: list[str], qrels: dict[str, int]) -> int | None:
    return next((i + 1 for i, d in enumerate(ranking) if qrels.get(d, 0) > 0), None)


def main() -> None:
    conf = yaml.safe_load((ROOT / "configs" / "experiments_v2.yaml").read_text(encoding="utf-8"))
    r = Runner(conf)
    run_dir = ROOT / "reports" / "runs" / "experiments_v2"
    bm = json.loads((run_dir / "rankings_bm25.json").read_text())
    de = json.loads((run_dir / "rankings_dense-e5-small.json").read_text())
    docs = {d.doc_id: d for d in r.docs}
    queries = {q.query_id: q for q in r.queries}
    rows = []
    for qid in sorted(r.test):
        g = r.groups[qid]
        if g not in ("lexical_gap", "lexical_trap"):
            continue
        q, qr = queries[qid], r.qrels[qid]
        hy = rrf([bm[qid], de[qid]], k=conf["hybrid"]["rrf_k"], depth=conf["rank_depth"])
        nd = ndcg_at_k(hy, qr, 10)
        fr = first_rel(hy, qr)
        top5 = [{"doc_id": d, "grade": qr.get(d, 0), "trap": d in r.traps[qid],
                 "primary_issue": docs[d].primary_issue, "doc_kind": docs[d].doc_kind,
                 "domain": docs[d].domain} for d in hy[:5]]
        top10 = hy[:10]
        rows.append({
            "query_id": qid, "group": g, "text": q.text, "query_type": q.query_type,
            "relevant_issues": q.relevant_issues, "trap_issues": q.trap_issues,
            "ndcg10": nd, "first_rel_hybrid": fr,
            "first_rel_bm25": first_rel(bm[qid], qr), "first_rel_dense": first_rel(de[qid], qr),
            "n_rel_top10": sum(qr.get(d, 0) > 0 for d in top10),
            "n_trap_top10": sum(d in r.traps[qid] for d in top10),
            "wrong_issues_top10": Counter(docs[d].primary_issue for d in top10 if qr.get(d, 0) == 0).most_common(),
            "wrong_domain_top10": sum(docs[d].domain != q.domain for d in top10 if qr.get(d, 0) == 0),
            "top5": top5,
            "failed": nd < FAIL_NDCG or fr is None or fr > FAIL_RANK,
        })
    out = {"criteria": {"ndcg10_below": FAIL_NDCG, "first_rel_rank_above": FAIL_RANK}, "queries": rows}
    (ROOT / "reports" / "error_analysis.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                          encoding="utf-8")
    for g in ("lexical_gap", "lexical_trap"):
        rs = [x for x in rows if x["group"] == g]
        f = [x for x in rs if x["failed"]]
        print(f"\n== {g}: {len(f)}/{len(rs)} failed")
        for x in sorted(f, key=lambda x: x["ndcg10"]):
            print(f"{x['query_id']} nDCG={x['ndcg10']:.2f} first(h/b/d)={x['first_rel_hybrid']}/"
                  f"{x['first_rel_bm25']}/{x['first_rel_dense']} rel10={x['n_rel_top10']} "
                  f"trap10={x['n_trap_top10']} wrongdom={x['wrong_domain_top10']} rel={x['relevant_issues']}")
            print("    Q:", x["text"])
            print("    top5:", [(t["primary_issue"], t["grade"], "T" if t["trap"] else "") for t in x["top5"]])


if __name__ == "__main__":
    main()
