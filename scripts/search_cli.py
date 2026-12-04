"""Interactive search demo.

Usage:
    python scripts/search_cli.py                       # interactive prompt
    python scripts/search_cli.py "kiracı kirayı ödemiyor tahliye"   # one-shot
Options: --mode hybrid|dense|bm25  --k 5  --corpus v1|v2  --no-color
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# Run offline when the default model is already in the project cache (no network calls in the demo).
if (ROOT / "models" / "hub" / "models--intfloat--multilingual-e5-small").exists():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

from legal_search.search import Hit, SearchEngine, highlight_spans, snippet  # noqa: E402

BOLD, YEL, DIM, CYAN, RESET = "\033[1m", "\033[93m", "\033[2m", "\033[96m", "\033[0m"


def paint(text: str, spans: list[tuple[int, int]], color: bool) -> str:
    if not color:
        out, last = [], 0
        for a, b in spans:
            out += [text[last:a], "[", text[a:b], "]"]
            last = b
        return "".join(out) + text[last:]
    out, last = [], 0
    for a, b in spans:
        out += [text[last:a], BOLD + YEL, text[a:b], RESET]
        last = b
    return "".join(out) + text[last:]


def show(hits: list[Hit], query: str, color: bool) -> None:
    c = (lambda s, code: code + s + RESET) if color else (lambda s, code: s)
    for h in hits:
        d = h.doc
        print(c(f"\n#{h.rank}  {d.doc_id}", BOLD) + f"   score {h.score:.4f}")
        print(c(f"    {d.court} | E. {d.esas_no} K. {d.karar_no} | {d.decision_date}", CYAN))
        print(c(f"    mahkeme: {d.first_instance} | alan: {d.domain} | konu (sentetik etiket): {d.primary_issue}"
                + (f" + {', '.join(d.secondary_issues)}" if d.secondary_issues else ""), DIM))
        text = " ".join(h.best_chunk.text.split())
        snip, spans = snippet(text, highlight_spans(text, query))
        print(c(f"    en iyi eşleşen parça (#{h.best_chunk.position}, benzerlik {h.chunk_score:.3f}):", DIM))
        print("    " + paint(snip, spans, color))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query", nargs="*")
    ap.add_argument("--mode", choices=["hybrid", "dense", "bm25"], default="hybrid")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--corpus", default="v2")
    ap.add_argument("--no-color", action="store_true")
    args = ap.parse_args()
    color = not args.no_color and sys.stdout.isatty()
    if color and os.name == "nt":
        os.system("")  # enables ANSI escape processing in Windows consoles
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]

    print("UYARI: Bu demo SENTETİK (yapay) kararlar üzerinde çalışır; gerçek Yargıtay kararı değildir.")
    t0 = time.perf_counter()
    engine = SearchEngine(ROOT / "data" / "synthetic" / args.corpus / "corpus.jsonl")
    print(f"{len(engine.docs)} belge, {len(engine.chunks)} parça yüklendi ({time.perf_counter() - t0:.1f} sn). "
          f"Mod: {args.mode}")

    def run(q: str) -> None:
        t = time.perf_counter()
        hits = engine.search(q, k=args.k, mode=args.mode)
        show(hits, q, color)
        print(f"\n({1000 * (time.perf_counter() - t):.0f} ms)")

    if args.query:
        run(" ".join(args.query))
        return
    print("Sorgunuzu yazın (çıkmak için boş satır).")
    while True:
        try:
            q = input("\nsorgu> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            break
        run(q)


if __name__ == "__main__":
    main()
