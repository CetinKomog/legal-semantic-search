"""Build reports/results_v1.md and figures from reports/results_v1.json.

Usage: python scripts/make_report.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"
RESULTS = ROOT / "reports" / f"results_{VERSION}.json"
GRID = ROOT / "reports" / "runs" / f"experiments_{VERSION}" / "dev_grid.json"
OUT_MD = ROOT / "reports" / f"results_{VERSION}.md"
FIG_DIR = ROOT / "reports" / "figures"

GROUPS = ["all", "none", "lexical_gap", "lexical_trap"]
GROUP_LABEL = {"all": "All queries", "none": "Standard (none)",
               "lexical_gap": "Same topic, different words (lexical_gap)",
               "lexical_trap": "Same words, different topic (lexical_trap)"}
# Chart tokens (reference palette, light mode)
SURFACE, INK, INK2, GRID_C, SERIES = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6"


def ci(e: dict, d: int = 3) -> str:
    return f"{e['mean']:.{d}f} [{e['low']:.{d}f}, {e['high']:.{d}f}]"


def cfg_str(c: dict) -> str:
    return ", ".join(f"{k}={v}" for k, v in c.items() if k != "type")


def order_systems(fams: dict) -> list[str]:
    return sorted(fams, key=lambda f: fams[f]["test"]["all"]["nDCG@10"]["mean"], reverse=True)


def figure(fams: dict, systems: list[str], metric: str = "nDCG@10") -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, len(GROUPS), figsize=(13, 0.42 * len(systems) + 1.6), sharey=True,
                             facecolor=SURFACE)
    ys = list(range(len(systems)))[::-1]
    for ax, g in zip(axes, GROUPS):
        ax.set_facecolor(SURFACE)
        for y, s in zip(ys, systems):
            e = fams[s]["test"][g][metric]
            ax.plot([e["low"], e["high"]], [y, y], color=SERIES, lw=2, solid_capstyle="round", zorder=2)
            ax.scatter([e["mean"]], [y], s=64, color=SERIES, edgecolor=SURFACE, linewidth=2, zorder=3)
        n = fams[systems[0]]["test"][g][metric]["n"]
        ax.set_title(f"{GROUP_LABEL[g].split(' (')[0]}\n(n={n} test queries)", fontsize=10, color=INK, loc="left")
        ax.set_xlim(0, 1)
        ax.grid(axis="x", color=GRID_C, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID_C)
        ax.tick_params(colors=INK2, labelsize=9, length=0)
    axes[0].set_yticks(ys, systems)
    fig.supxlabel(f"{metric} on TEST (dot = mean, line = 95% bootstrap CI)", fontsize=9, color=INK2)
    fig.suptitle(f"Retrieval quality by query group – SYNTHETIC corpus {VERSION}", fontsize=12, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    path = FIG_DIR / f"ndcg_by_group_{VERSION}.png"
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    return path


def main() -> None:
    r = json.loads(RESULTS.read_text())
    grid = json.loads(GRID.read_text()) if GRID.exists() else {}
    fams, meta = r["families"], r.get("meta", {})
    systems = order_systems(fams)
    fig = figure(fams, systems)
    L: list[str] = []
    L += [f"# Results {VERSION} – synthetic corpus", "",
          "> **All numbers below are measured on a SYNTHETIC corpus generated from templates.** "
          "They show how methods compare on controlled phenomena (lexical gap, lexical traps, "
          "long noisy documents); they are **not** evidence of real-world retrieval quality.", "",
          "## Setup", "",
          f"- Corpus: {meta.get('n_docs', '?')} documents (`data/synthetic/{VERSION}`, generator seed 42).",
          *(["- **v2 is a larger replication, not an independent confirmation.** v2 contains all 116 v1 queries "
             "(same split assignments) plus 42 new lexical_gap/lexical_trap queries, and its corpus comes from "
             "the same generator and templates. Agreement between v1 and v2 shows the result is stable when "
             "the query set grows; it is not a second, independent test."] if VERSION != "v1" else
            ["- v2 (`results_v2.md`) extends this query set; it is a larger replication on the same generator, "
             "not an independent confirmation."]),
          f"- Queries: {meta.get('n_dev', '?')} dev / {meta.get('n_test', '?')} test, fixed split stratified by `hard_case` (`queries/split_{VERSION}.json`).",
          f"- Protocol: full grid evaluated on **dev only**; one configuration per family selected by dev "
          f"{meta.get('selection_metric', 'nDCG@10')}; selected configurations evaluated once on **test**.",
          "- Metrics: nDCG@10 (graded: 2 = primary issue, 1 = secondary issue / short procedural), MRR, Recall@10; "
          "Each query has ~14-19 relevant documents, so Recall@10 is capped near 0.6 by construction; Recall@20 is also shown. "
          "Trap@10 = share of the top 10 that are trap documents (lexical_trap queries only, lower is better).",
          "- CIs: 95% percentile bootstrap over test queries (5000 resamples, seed 0).",
          "- **Headline hybrid (pre-specified):** `hybrid-rrf` = RRF (k = 60, untuned) of BM25 and e5-small, each "
          "with its dev-selected configuration. The dense member was fixed in advance, not chosen by score; "
          "variants with other members or tuned fusion are ablations only (see below and "
          f"[ablations_{VERSION}.md](ablations_{VERSION}.md)).",
          *(["- Compute shortcut: e5-base and Turkish BERT-NLI were run only with the fixed100 and para200 "
             "chunkings (the best dense chunkings on v1 dev); see `reports/DECISIONS.md` D4."] if VERSION != "v1" else []),
          f"- Hardware: CPU only ({meta.get('machine', '?')}), Python {meta.get('python', '?')}.", "",
          "## Selected configurations (chosen on dev)", "",
          "| system | selected configuration | dev nDCG@10 |", "|---|---|---|"]
    for s in systems:
        L.append(f"| {s} | {cfg_str(fams[s]['selected_config'])} | {fams[s]['dev']['all']['nDCG@10']['mean']:.3f} |")
    L += ["", "## Test results by query group", "", f"![nDCG@10 by group]({fig.relative_to(ROOT / 'reports').as_posix()})", ""]
    for g in GROUPS:
        n = fams[systems[0]]["test"][g]["MRR"]["n"]
        L += [f"### {GROUP_LABEL[g]} – n = {n}", "", "| system | nDCG@10 | MRR | Recall@10 | Recall@20 |"
              + (" Trap@10 ↓ |" if g == "lexical_trap" else ""), "|---|---|---|---|---|" + ("---|" if g == "lexical_trap" else "")]
        for s in systems:
            t = fams[s]["test"][g]
            row = f"| {s} | {ci(t['nDCG@10'])} | {ci(t['MRR'])} | {ci(t['Recall@10'])} | {ci(t['Recall@20'])} |"
            if g == "lexical_trap":
                row += f" {ci(t['Trap@10'])} |" if "Trap@10" in t else " – |"
            L.append(row)
        L.append("")
    pd = r.get("paired_diff_vs_bm25")
    if pd:
        L += [f"## Paired differences vs BM25 on test ({pd['metric']})", "",
              "Mean of per-query differences with 95% paired bootstrap CI. An interval that excludes 0 "
              "indicates a difference that is robust to query resampling (on this synthetic set).", "",
              "| system | " + " | ".join(GROUPS) + " |", "|---|" + "---|" * len(GROUPS)]
        for s, d in pd["diffs"].items():
            L.append(f"| {s} − bm25 | " + " | ".join(f"{d[g]['mean']:+.3f} [{d[g]['low']:+.3f}, {d[g]['high']:+.3f}]" for g in GROUPS) + " |")
        L.append("")
    abl = r.get("ablation_hybrid_dev_best_dense")
    if abl:
        m = abl["selected_config"]["members"][1]
        d = abl["paired_diff_vs_bm25"]
        L += ["## Ablation only: hybrid with the dev-best dense member", "",
              f"On this corpus the dense family with the best dev score is `{m}`, not e5-small. RRF of BM25 with "
              f"`{m}` is shown here for completeness; it is **not** the headline, because choosing the member by "
              "dev score is one more selection step on a small dev set (the same overfitting risk that made the "
              "dev-best linear fusion score lower on test, see the ablations report).", "",
              "| variant | dev nDCG@10 | " + " | ".join(f"test {g}" for g in GROUPS) + " |",
              "|---|---|" + "---|" * len(GROUPS),
              f"| rrf(bm25+{m.removeprefix('dense-')}) | {abl['dev']['all']['nDCG@10']['mean']:.3f} | "
              + " | ".join(ci(abl["test"][g]["nDCG@10"]) for g in GROUPS) + " |",
              f"| − bm25 (paired) | | " + " | ".join(f"{d[g]['mean']:+.3f} [{d[g]['low']:+.3f}, {d[g]['high']:+.3f}]" for g in GROUPS) + " |",
              ""]
    if grid:
        chunkings = ["whole", "fixed200", "fixed100", "para200"]
        L += ["## Chunking (dev, best configuration per chunking)", "",
              "| family | " + " | ".join(chunkings) + " |", "|---|" + "---|" * len(chunkings)]
        for f, runs in grid.items():
            best = {c: max((v["dev"]["nDCG@10"] for v in runs.values() if v["config"]["chunking"] == c), default=None)
                    for c in chunkings}
            L.append(f"| {f} | " + " | ".join("–" if best[c] is None else f"{best[c]:.3f}" for c in chunkings) + " |")
        L += ["", f"Dev numbers only ({meta.get('n_dev', '?')} queries); differences of a few hundredths are within noise.", ""]
    L += ["## Cost (selected configurations, CPU)", "",
          "| system | chunks | index build (s) | query encode (ms/q) | search (ms/q) |", "|---|---|---|---|---|"]
    for s in systems:
        t = fams[s].get("timing")
        if not t:
            continue
        enc = f"{t['query_encode_ms_per_q']:.1f}" if "query_encode_ms_per_q" in t else "–"
        search = t.get("matmul_ms_per_q", t["query_total_ms_per_q"])
        L.append(f"| {s} | {t['n_chunks']} | {t['index_build_s']:.1f} | {enc} | {search:.3f} |")
    L += ["", "Dense index build time includes passage encoding (or loading cached embeddings when re-run).", "",
          "## Limitations", "",
          "- Synthetic documents are built from a limited set of templates; real decisions are far more varied. "
          "Query and document templates share vocabulary, which favors lexical methods on the `none` group.",
          "- Relevance is defined by latent issue labels, not by human judgment.",
          "- Circularity: lay-language (lexical_gap) queries were written by the same generator/author as the "
          "documents; ~70% still contain a distinctive fact word of their answer documents "
          f"(`reports/circularity_{VERSION}.md`). The lexical_gap gain must be re-measured on independently "
          "written queries (`docs/query_writing_guide.md`).",
          "- The test set is small (especially lexical_trap); CIs are wide and should be read as such.",
          "- Legal content has not yet been reviewed by a lawyer (`docs/catalog_for_review.md`).",
          "- Outcome labels are random and are not used; no outcome prediction is attempted.", ""]
    L += ["## Discussion", "", "See [discussion.md](discussion.md) (covers v1 and v2), "
          f"[ablations_{VERSION}.md](ablations_{VERSION}.md) and [faiss_v1.md](faiss_v1.md).", ""]
    OUT_MD.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {OUT_MD} and {fig}")


if __name__ == "__main__":
    sys.exit(main())
