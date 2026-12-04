"""Circularity check for the synthetic lay-language (lexical_gap) queries.

The lay queries and the documents are written by the same generator/author. This script measures
how much *distinctive* document vocabulary still leaks into lay queries, beyond the author-chosen
`key_terms` that the generator explicitly forbids.

For every query and every content stem s (5-char prefix, stopwords removed):
    df_rel(s)   = share of the query's relevant documents (grade >= 1) that contain s
    df_other(s) = share of all other documents that contain s
A stem is a *leaked cue* if df_rel >= 0.5 and df_other <= 0.05: common in the answer documents,
rare elsewhere, i.e. a word that by itself points at the right issue.

Usage: python scripts/circularity_check.py v2   ->  reports/circularity_v2.md / .json
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_search.schema import load_documents, load_queries, resolve_qrels  # noqa: E402
from legal_search.search import _STOP  # noqa: E402
from legal_search.text import tokenize  # noqa: E402

REL_MIN, OTHER_MAX = 0.5, 0.05


def content_stems(text: str) -> set[str]:
    return {t for t in tokenize(text, stem_prefix=5) if len(t) >= 3 and t not in _STOP}


def main() -> None:
    v = sys.argv[1] if len(sys.argv) > 1 else "v2"
    data = ROOT / "data" / "synthetic" / v
    docs = load_documents(data / "corpus.jsonl")
    queries = load_queries(data / "queries.jsonl")
    doc_stems = {d.doc_id: content_stems(d.text) for d in docs}
    per_group: dict[str, list[dict]] = {}
    for q in queries:
        rel = {d for d, g in resolve_qrels(q, docs).items() if g >= 1}
        other = [d for d in doc_stems if d not in rel]
        qs = content_stems(q.text)
        cues, in_rel = [], 0
        for s in sorted(qs):
            r = sum(s in doc_stems[d] for d in rel) / len(rel)
            o = sum(s in doc_stems[d] for d in other) / len(other)
            in_rel += r > 0
            if r >= REL_MIN and o <= OTHER_MAX:
                cues.append(s)
        per_group.setdefault(q.hard_case, []).append({
            "query_id": q.query_id, "text": q.text, "n_stems": len(qs),
            "share_in_relevant": in_rel / max(len(qs), 1), "leaked_cues": cues})
    summary = {}
    for g, rows in per_group.items():
        n = len(rows)
        summary[g] = {"n": n,
                      "mean_stems": sum(r["n_stems"] for r in rows) / n,
                      "mean_share_in_relevant": sum(r["share_in_relevant"] for r in rows) / n,
                      "share_with_cue": sum(bool(r["leaked_cues"]) for r in rows) / n,
                      "mean_cues": sum(len(r["leaked_cues"]) for r in rows) / n}
    out = {"version": v, "thresholds": {"rel_min": REL_MIN, "other_max": OTHER_MAX},
           "summary": summary, "queries": per_group}
    (ROOT / "reports" / f"circularity_{v}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                             encoding="utf-8")
    gap = per_group.get("lexical_gap", [])
    common = Counter(c for r in gap for c in r["leaked_cues"]).most_common(15)
    L = [f"# Circularity check – lay-language queries ({v}, SYNTHETIC)", "",
         "The lay-language (`lexical_gap`) queries were written by the same generator/author as the "
         "documents. The generator only forbids the issue's hand-picked legal `key_terms`; this check "
         "measures how much other distinctive document vocabulary still appears in the queries.", "",
         f"Leaked cue = query stem present in ≥ {REL_MIN:.0%} of the query's relevant documents and in "
         f"≤ {OTHER_MAX:.0%} of all other documents (5-character stems, stopwords removed).", "",
         "| group | queries | content stems / query | share of stems found in a relevant doc | "
         "queries with ≥ 1 leaked cue | leaked cues / query |", "|---|---|---|---|---|---|"]
    for g in ("none", "lexical_gap", "lexical_trap"):
        if g in summary:
            s = summary[g]
            L.append(f"| {g} | {s['n']} | {s['mean_stems']:.1f} | {s['mean_share_in_relevant']:.2f} | "
                     f"{s['share_with_cue']:.2f} | {s['mean_cues']:.2f} |")
    L += ["", "Most frequent leaked cues in lexical_gap queries: "
          + ", ".join(f"`{c}` ({n})" for c, n in common) + ".", "",
          "Examples (lexical_gap queries with the most leaked cues):", ""]
    for r in sorted(gap, key=lambda r: -len(r["leaked_cues"]))[:6]:
        L.append(f"- `{r['query_id']}` – {r['text']} → cues: {', '.join(r['leaked_cues'])}")
    L += ["", "Interpretation and limits: see `reports/discussion.md` (Limits → circularity). A stem "
          "count cannot detect the deeper form of circularity: the same author chose which facts a lay "
          "query mentions and which facts the documents contain.", ""]
    (ROOT / "reports" / f"circularity_{v}.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[7:12]))


if __name__ == "__main__":
    main()
