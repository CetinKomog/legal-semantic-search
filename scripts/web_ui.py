"""Run the local web UI.

Usage:
    python scripts/web_ui.py                 # http://127.0.0.1:8000  (localhost only)
    python scripts/web_ui.py --port 8080 --corpus v1
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# No network calls when the default model is already in the project cache.
if (ROOT / "models" / "hub" / "models--intfloat--multilingual-e5-small").exists():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

from legal_search.search import SearchEngine  # noqa: E402
from legal_search.webapp import create_app  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", default="v2")
    ap.add_argument("--host", default="127.0.0.1", help="keep 127.0.0.1 unless you know why not")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    import uvicorn

    engine = SearchEngine(ROOT / "data" / "synthetic" / args.corpus / "corpus.jsonl")
    print(f"{len(engine.docs)} documents loaded (SYNTHETIC). Open http://{args.host}:{args.port}")
    uvicorn.run(create_app(engine), host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
