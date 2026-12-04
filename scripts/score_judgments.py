"""Score a filled blinded judging sheet and apply the pre-registered decision rules.

Reads <run>/key/key.json (written by make_judging_sheet.py) and the lawyer's filled sheet (.xlsx or .docx),
turns the 0/1/2 grades into relevance judgments, and computes per system nDCG@10, pooled Recall@10 and MRR
with 95% bootstrap CIs (all queries and per group), paired differences, the hub statistic, and the
decision for each hypothesis in docs/preregistration.md.

Usage:
  python scripts/score_judgments.py --run data/judging/<name> --sheet <filled.xlsx|.docx> [--allow-missing]

Output: reports/judged/<name>.md and .json. Only aggregate numbers and neutral document codes are written
(no document text), so the report can be committed even for real data.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_search import judging as J  # noqa: E402

GROUP_LABELS = {"lay": "lay language (lexical_gap / lay_paraphrase)", "trap": "lexical_trap",
                "standard": "other queries"}
MIN_LAY = 10          # H1/H3 need at least this many judged lay queries (pre-registered)
NONINF_MARGIN = -0.02  # H3: weighted RRF must not lose more than this on all queries
HUB_REF = ROOT / "reports" / "hub_reference_v2.json"


def group_of(q: dict[str, Any]) -> str:
    if q.get("hard_case") == "lexical_gap" or q.get("query_type") == "lay_paraphrase":
        return "lay"
    if q.get("hard_case") == "lexical_trap":
        return "trap"
    return "standard"


def fmt(e: dict[str, float]) -> str:
    if e["n"] == 0 or math.isnan(e["mean"]):
        return "–"
    return f"{e['mean']:.3f} [{e['low']:.3f}, {e['high']:.3f}]"


def fmtd(e: dict[str, float]) -> str:
    if e["n"] == 0 or math.isnan(e["mean"]):
        return "–"
    return f"{e['mean']:+.3f} [{e['low']:+.3f}, {e['high']:+.3f}]"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--sheet", type=Path, required=True)
    ap.add_argument("--allow-missing", action="store_true",
                    help="treat empty grade cells as 0 (reported) instead of stopping")
    args = ap.parse_args()

    key = json.loads((args.run / "key" / "key.json").read_text(encoding="utf-8"))
    grades = J.read_grades(args.sheet)
    pool = key["pool"]
    expected = {(r["qid"], r["code"]): r["doc_id"] for r in pool}
    unknown = sorted(set(grades) - set(expected))
    if unknown:
        sys.exit(f"{len(unknown)} sheet rows are not in this run's pool (wrong sheet?), e.g. {unknown[:3]}")
    missing = sorted(k for k in expected if grades.get(k) is None)
    if missing and not args.allow_missing:
        sys.exit(f"{len(missing)} rows have no grade, e.g. {missing[:5]}; fill them or use --allow-missing")

    qmeta = {q["query_id"]: q for q in key["queries"]}
    qrels: dict[str, dict[str, int]] = {q: {} for q in qmeta}
    for (qid, code), doc_id in expected.items():
        g = grades.get((qid, code)) or 0
        if g > 0:
            qrels[qid][doc_id] = g
    judged = [q for q in qmeta if qrels[q]]
    no_rel = [q for q in qmeta if not qrels[q]]
    groups = {q: group_of(qmeta[q]) for q in judged}
    rk = key["rankings"]

    per_q = {s: {q: J.per_query_metrics(rk[s][q], qrels[q]) for q in judged} for s in J.SYSTEMS}

    def subset(g: str) -> list[str]:
        return [q for q in judged if g == "all" or groups[q] == g]

    table: dict[str, Any] = {}
    for s in J.SYSTEMS:
        table[s] = {g: {m: J.est([per_q[s][q][m] for q in subset(g)]) for m in ("nDCG@10", "Recall@10", "MRR")}
                    for g in ("all", "lay", "trap", "standard")}

    def diff(a: str, b: str, g: str) -> dict[str, float]:
        qs = subset(g)
        return J.paired([per_q[a][q]["nDCG@10"] for q in qs], [per_q[b][q]["nDCG@10"] for q in qs])

    pairs = [("headline", "bm25"), ("dense", "bm25"), ("prf_hybrid", "headline"), ("wrrf_dense2", "headline")]
    diffs = {f"{a} - {b}": {g: diff(a, b, g) for g in ("all", "lay", "trap", "standard")} for a, b in pairs}

    # H3 (a): dilution among headline failures
    fails = [q for q in judged if per_q["headline"][q]["nDCG@10"] < 0.5 or per_q["headline"][q]["first_rel"] > 3]
    dense_better = [q for q in fails if per_q["dense"][q]["first_rel"] < per_q["headline"][q]["first_rel"]]
    bm25_better = [q for q in fails if per_q["bm25"][q]["first_rel"] < per_q["headline"][q]["first_rel"]]

    codes = key["codes"]
    hubs = {}
    for s in ("bm25", "dense"):
        h = J.hub_stats({q: rk[s][q] for q in judged}, {q: qrels[q] for q in judged}, n_docs=key["corpus"]["n_docs"])
        h["top"] = {codes.get(d, "(outside pool)"): n for d, n in h["top"].items()}
        hubs[s] = h
    hub_ref = json.loads(HUB_REF.read_text(encoding="utf-8")) if HUB_REF.exists() else None

    n_lay = len(subset("lay"))
    decisions: dict[str, str] = {}
    h1 = diffs["headline - bm25"]["lay"]
    decisions["H1"] = J.ci_rule(h1) if n_lay >= MIN_LAY else f"insufficient (lay queries {n_lay} < {MIN_LAY})"
    decisions["H2"] = J.ci_rule(diffs["prf_hybrid - headline"]["all"])
    w_lay, w_all = diffs["wrrf_dense2 - headline"]["lay"], diffs["wrrf_dense2 - headline"]["all"]
    if n_lay < MIN_LAY:
        decisions["H3b"] = f"insufficient (lay queries {n_lay} < {MIN_LAY})"
    elif w_lay["low"] > 0 and w_all["low"] > NONINF_MARGIN:
        decisions["H3b"] = "supported"
    elif w_lay["high"] < 0:
        decisions["H3b"] = "contradicted"
    else:
        decisions["H3b"] = "inconclusive"
    if key["corpus"]["synthetic"]:
        decisions["H4"] = "not applicable (synthetic corpus; H4 is decided on the real sample only)"
    elif hub_ref is None:
        decisions["H4"] = "no synthetic reference found (reports/hub_reference_v2.json)"
    else:
        by_n = {int(n): v for n, v in hub_ref["bm25"]["by_n_queries"].items()}
        ref = by_n[min(by_n, key=lambda n: abs(n - len(judged)))]   # reference at a similar query count
        got = hubs["bm25"]["hub_share"]
        decisions["H4"] = ("supported" if got <= ref - 0.10 else "contradicted" if got >= ref else "inconclusive")

    name = args.run.name
    out = {
        "run": name, "sheet": str(args.sheet), "corpus": key["corpus"], "queries_file": key["queries_file"],
        "n_queries": len(qmeta), "n_judged_with_relevant": len(judged), "queries_without_relevant": no_rel,
        "missing_grades_treated_as_0": len(missing), "groups": {g: len(subset(g)) for g in ("lay", "trap", "standard")},
        "systems": J.SYSTEM_DESCRIPTIONS, "table": table, "paired_nDCG@10": diffs,
        "dilution": {"headline_failures": fails, "dense_alone_better": dense_better, "bm25_alone_better": bm25_better},
        "hubs": hubs, "hub_reference_synthetic": hub_ref, "decisions": decisions,
    }
    rep = ROOT / "reports" / "judged"
    rep.mkdir(parents=True, exist_ok=True)
    (rep / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    synth = key["corpus"]["synthetic"]
    L = [f"# Judged evaluation – {name}", ""]
    L.append("> **Corpus: SYNTHETIC.** Lawyer-judged queries on synthetic documents: this measures the systems "
             "on independent queries, but the documents are still template-generated; not real-world evidence."
             if synth else
             "> **Corpus: REAL sample** (not marked synthetic). Report separately from all synthetic results.")
    L += ["", f"- Queries: {len(qmeta)} (`{key['queries_file']['path']}`); with ≥ 1 relevant judged document: "
          f"{len(judged)}; without any (excluded from metrics): {len(no_rel)}.",
          f"- Groups: lay {len(subset('lay'))}, trap {len(subset('trap'))}, other {len(subset('standard'))}.",
          f"- Pool: union of the top {J.POOL_DEPTH} of {len(J.SYSTEMS)} systems; {len(pool)} judged pairs; "
          f"missing grades treated as 0: {len(missing)}.",
          "- Recall@10 is *pooled* recall: the denominator is the number of judged-relevant documents in the pool.",
          f"- CIs: 95% percentile bootstrap over queries ({J.N_BOOT} resamples, seed {J.BOOT_SEED}); paired for "
          "differences.", "- Systems: " + "; ".join(f"`{s}` = {d}" for s, d in J.SYSTEM_DESCRIPTIONS.items()), ""]
    L += ["## Decisions (pre-registered rules, docs/preregistration.md)", "", "| hypothesis | decision |", "|---|---|"]
    L += [f"| {h} | {d} |" for h, d in decisions.items()]
    L += ["", "## nDCG@10 by group", "", "| system | all | lay | trap | other |", "|---|---|---|---|---|"]
    for s in J.SYSTEMS:
        L.append(f"| {s} | " + " | ".join(fmt(table[s][g]["nDCG@10"]) for g in ("all", "lay", "trap", "standard")) + " |")
    L += ["", "## Pooled Recall@10 and MRR (all queries)", "", "| system | Recall@10 | MRR |", "|---|---|---|"]
    for s in J.SYSTEMS:
        L.append(f"| {s} | {fmt(table[s]['all']['Recall@10'])} | {fmt(table[s]['all']['MRR'])} |")
    L += ["", "## Paired differences, nDCG@10", "", "| difference | all | lay | trap | other |", "|---|---|---|---|---|"]
    for k, v in diffs.items():
        L.append(f"| {k} | " + " | ".join(fmtd(v[g]) for g in ("all", "lay", "trap", "standard")) + " |")
    L += ["", "## Fusion dilution (H3a, descriptive)", "",
          f"Headline failures (nDCG@10 < 0.5 or first relevant below rank 3): {len(fails)}; dense alone ranks the "
          f"first relevant document higher in {len(dense_better)}, BM25 alone in {len(bm25_better)}.", "",
          "## Hub documents (H4)", ""]
    for s, h in hubs.items():
        L.append(f"- {s}: hub share {h['hub_share']:.3f} = share of the {h['wrong_slots']} wrong top-10 slots filled "
                 f"by the {h['top_docs']} most frequent wrong documents (of {h['n_docs']}); most frequent: {h['top']}")
    if hub_ref:
        n_ref = min((int(n) for n in hub_ref["bm25"]["by_n_queries"]), key=lambda n: abs(n - len(judged)))
        L.append(f"- Synthetic reference (v2 test, same definition, mean over random subsets of {n_ref} queries): "
                 f"BM25 {hub_ref['bm25']['by_n_queries'][str(n_ref)]:.3f}, "
                 f"dense {hub_ref['dense']['by_n_queries'][str(n_ref)]:.3f}")
    (rep / f"{name}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12]))
    print(f"... written to {rep / name}.md")


if __name__ == "__main__":
    main()
