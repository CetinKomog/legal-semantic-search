"""Draw the system architecture diagram for the presentation: reports/figures/architecture.png.

Shows the headline pipeline (BM25 + e5-small, RRF k=60) and the evaluation path.
Usage: python scripts/make_architecture_figure.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "figures" / "architecture.png"

INK, MUTED, EDGE = "#1f2328", "#57606a", "#8c959f"
DENSE, LEX, SHARED, EVAL = "#dbe9f7", "#f7e7d4", "#e8e8e8", "#e3f1e3"


def box(ax, x: float, y: float, w: float, h: float, title: str, sub: str, fill: str) -> None:
    """Rounded box with a bold title and a smaller subtitle, centred at (x, y)."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fill, ec=EDGE, lw=1.0))
    ax.text(x, y + 0.13, title, ha="center", va="center", fontsize=10, weight="bold", color=INK)
    ax.text(x, y - 0.17, sub, ha="center", va="center", fontsize=8, color=MUTED, linespacing=1.3)


def arrow(ax, x0: float, y0: float, x1: float, y1: float) -> None:
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.2, shrinkA=0, shrinkB=0))


def main() -> None:
    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.set_xlim(0, 13.3)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    w, h = 1.9, 0.8

    # inputs
    box(ax, 1.2, 3.4, w, h, "Corpus", "synthetic decisions\n(JSONL)", SHARED)
    box(ax, 1.2, 1.0, w, h, "Query", "natural language\n(Turkish)", SHARED)

    # dense branch (top)
    box(ax, 3.5, 4.3, w, h, "Chunking", "fixed 100-word windows\n/ paragraphs ≤ 200", DENSE)
    box(ax, 5.8, 4.3, w, h, "Embedding", "e5-small, d = 384\n\"query:\" / \"passage:\"", DENSE)
    box(ax, 8.1, 4.3, w, h, "Cosine (NumPy)", "S = Q̂ D̂ᵀ, top-k\nmax over chunks", DENSE)

    # lexical branch (bottom)
    box(ax, 3.5, 2.5, w, h, "Tokenizer", "Turkish lowercase,\nfold, 5-char stems", LEX)
    box(ax, 5.8, 2.5, w, h, "BM25 (sparse)", "whole documents\nk₁ = 0.9, b = 0.4", LEX)
    box(ax, 8.1, 2.5, w, h, "BM25 ranking", "scores = Q_tf · Wᵀ", LEX)

    # fusion + output
    box(ax, 10.2, 3.4, w, h, "RRF fusion", "Σ 1 / (60 + rank)\nuntuned, pre-specified", SHARED)
    box(ax, 12.25, 3.4, 1.6, h, "Top-k", "+ best chunk\n(CLI / web UI)", SHARED)

    # evaluation
    box(ax, 10.2, 1.0, 3.4, h, "Evaluation", "dev / test split, nDCG@10, Recall, MRR,\nbootstrap 95% CI per hard-case group",
        EVAL)

    arrow(ax, 2.15, 3.6, 2.55, 4.15)
    arrow(ax, 2.15, 3.2, 2.55, 2.65)
    for y in (4.3, 2.5):
        arrow(ax, 4.45, y, 4.85, y)
        arrow(ax, 6.75, y, 7.15, y)
    arrow(ax, 9.05, 4.15, 9.25, 3.6)
    arrow(ax, 9.05, 2.65, 9.25, 3.2)
    arrow(ax, 11.15, 3.4, 11.45, 3.4)
    # the query goes through the same tokenizer (lexical) and encoder (dense, "query:" prefix)
    ax.plot([2.15, 4.65], [1.0, 1.0], color=MUTED, lw=1.2)
    ax.plot([4.65, 4.65], [1.0, 3.65], color=MUTED, lw=1.2, ls=(0, (3, 2)))
    arrow(ax, 4.65, 3.65, 4.85, 3.95)
    arrow(ax, 4.65, 1.9, 4.85, 2.2)
    ax.text(3.4, 0.82, "query → same tokenizer / encoder", fontsize=7.5, color=MUTED, ha="center")
    arrow(ax, 10.2, 3.0, 10.2, 1.4)

    ax.text(6.9, 5.05, "Dense retrieval (semantic)", fontsize=9, color=MUTED, ha="center", style="italic")
    ax.text(6.9, 3.05, "Lexical retrieval (keyword)", fontsize=9, color=MUTED, ha="center", style="italic")
    ax.text(0.1, 0.15, "All results so far are on SYNTHETIC data; no real court decisions are used.",
            fontsize=8, color=MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160, bbox_inches="tight", facecolor="white")
    print(OUT)


if __name__ == "__main__":
    main()
