"""Per-query view of a judged run (descriptive; no decisions).

For every query: number of documents graded 2 and 1, and per system nDCG@10, pooled Recall@10 and MRR.
For every relevant document: which systems had it in their top 10 (and at which rank). Documents are shown
only by their neutral codes. Output: reports/judged/<run>_per_query.md/.json.

Usage: python scripts/judged_per_query.py --run data/judging/<name> --sheet <filled.xlsx|.docx> [--allow-missing]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_search import judging as J  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--sheet", type=Path, required=True)
    ap.add_argument("--allow-missing", action="store_true", help="empty grade cells count as 0 (reported)")
    args = ap.parse_args()

    key = json.loads((args.run / "key" / "key.json").read_text(encoding="utf-8"))
    grades = J.read_grades(args.sheet)
    pool = {(r["qid"], r["code"]): r["doc_id"] for r in key["pool"]}
    missing = sorted(k for k in pool if grades.get(k) is None)
    if missing and not args.allow_missing:
        sys.exit(f"{len(missing)} rows have no grade; use --allow-missing to count them as 0")
    codes = key["codes"]
    rk = key["rankings"]
    # synthetic issue labels of the pooled documents (synthetic corpus only; shown as counts, no document ids)
    corpus = Path(key["corpus"]["path"])
    if not corpus.is_absolute():   # stored relative to the repo root
        corpus = ROOT / corpus
    issue = {}
    if key["corpus"]["synthetic"] and corpus.exists():
        from legal_search.schema import load_documents
        issue = {d.doc_id: d.primary_issue for d in load_documents(corpus)}
    raw = {k: grades.get(k) for k in pool}
    dist = {"0": sum(v == 0 for v in raw.values()), "1": sum(v == 1 for v in raw.values()),
            "2": sum(v == 2 for v in raw.values()), "empty": sum(v is None for v in raw.values())}
    qrels: dict[str, dict[str, int]] = {q["query_id"]: {} for q in key["queries"]}
    for (q, c), d in pool.items():
        g = grades.get((q, c)) or 0
        if g > 0:
            qrels[q][d] = g

    out: dict[str, dict] = {}
    for q in sorted(qrels):
        rel = qrels[q]
        sysm = {s: (J.per_query_metrics(rk[s][q], rel) if rel else None) for s in J.SYSTEMS}
        found = {codes[d]: {"grade": g, "synthetic_issue": issue.get(d),
                            "top10_rank": {s: rk[s][q].index(d) + 1 for s in J.SYSTEMS if d in rk[s][q][:10]}}
                 for d, g in sorted(rel.items(), key=lambda x: (-x[1], codes[x[0]]))}
        pooled_issues: dict[str, int] = {}
        for (qq, _), d in pool.items():
            if qq == q and issue:
                pooled_issues[issue[d]] = pooled_issues.get(issue[d], 0) + 1
        out[q] = {"n_rows": sum(1 for (qq, _) in pool if qq == q), "n_grade2": sum(g == 2 for g in rel.values()),
                  "n_grade1": sum(g == 1 for g in rel.values()),
                  "pooled_synthetic_issues": dict(sorted(pooled_issues.items(), key=lambda x: -x[1])),
                  "metrics": {s: (None if m is None else {k: m[k] for k in ("nDCG@10", "Recall@10", "MRR")})
                              for s, m in sysm.items()},
                  "relevant_found_by": found}

    name = args.run.name
    rep = ROOT / "reports" / "judged"
    rep.mkdir(parents=True, exist_ok=True)
    (rep / f"{name}_per_query.json").write_text(json.dumps({"missing_grades_treated_as_0": len(missing),
                                                            "grade_distribution": dist,
                                                            "queries": out}, ensure_ascii=False, indent=1),
                                                encoding="utf-8")
    L = [f"# Per-query results – {name} (descriptive)", "",
         "> **Corpus: SYNTHETIC.** One lawyer's grades on synthetic decisions; small n. No decisions are made here; "
         f"see `{name}.md` for the pre-registered summary.", "",
         f"Grade cells: {len(pool)} rows; graded 0: {dist['0']}, 1: {dist['1']}, 2: {dist['2']} "
         f"(total graded {dist['0'] + dist['1'] + dist['2']}); empty: {dist['empty']} (counted as 0). "
         "Documents are shown by neutral codes only.", "",
         "| query | rows | grade 2 | grade 1 | " + " | ".join(f"{s} nDCG@10 / R@10 / MRR" for s in J.SYSTEMS) + " |",
         "|---|---|---|---|" + "---|" * len(J.SYSTEMS)]
    for q, r in out.items():
        cells = ["–" if r["metrics"][s] is None else
                 f"{r['metrics'][s]['nDCG@10']:.2f} / {r['metrics'][s]['Recall@10']:.2f} / {r['metrics'][s]['MRR']:.2f}"
                 for s in J.SYSTEMS]
        L.append(f"| {q} | {r['n_rows']} | {r['n_grade2']} | {r['n_grade1']} | " + " | ".join(cells) + " |")
    L += ["", "\"–\": no document graded ≥ 1, so the query is excluded from metrics (pre-registration §5).", "",
          "## Which systems had the relevant documents in their top 10", ""]
    for q, r in out.items():
        if not r["relevant_found_by"]:
            continue
        L.append(f"**{q}**")
        L.append("")
        for code, v in r["relevant_found_by"].items():
            ranks = ", ".join(f"{s} {k}" for s, k in v["top10_rank"].items()) or "none"
            iss = f", synthetic issue {v['synthetic_issue']}" if v.get("synthetic_issue") else ""
            L.append(f"- {code} (grade {v['grade']}{iss}): {ranks}")
        L.append("")
    if issue:
        L += ["## Synthetic issues of the pooled documents (counts per query)", ""]
        for q, r in out.items():
            L.append(f"- {q}: " + ", ".join(f"{k} {n}" for k, n in r["pooled_synthetic_issues"].items()))
        L.append("")
    (rep / f"{name}_per_query.md").write_text("\n".join(L), encoding="utf-8")
    print("written:", rep / f"{name}_per_query.md")


if __name__ == "__main__":
    main()
