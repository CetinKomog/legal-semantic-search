# Legal Semantic Search (Turkish)

A semantic search engine for Turkish Court of Cassation (Yargıtay) decisions. A lawyer types a question in
plain language and gets the most relevant precedent decisions, with the best-matching passage highlighted.

- **What it does:** splits long decisions into chunks, embeds them with a multilingual e5 model, and ranks them
  by cosine similarity. The search is written as plain linear algebra (NumPy matrix product + top-k), checked
  against FAISS. It is combined with a BM25 baseline through reciprocal rank fusion (hybrid search). No external
  search services are used. There is a CLI and a small FastAPI web UI.
- **How it is evaluated:** on a synthetic corpus of 336 decisions and 158 queries with a fixed dev/test split.
  It reports Recall@k, MRR and nDCG@10 with bootstrap 95% confidence intervals, broken down by hard cases
  ("same topic, different words" and "same words, different topic"). Hypotheses for the expert evaluation were
  pre-registered.
- **Main results (synthetic data, test set, n = 110):**
  - nDCG@10: hybrid 0.828 [0.777, 0.874], BM25 0.785, e5-small alone 0.757.
  - Lay-language queries ("same topic, different words"): the hybrid gains +0.143 [+0.066, +0.230] over BM25.
  - Exact NumPy search over 100,000 vectors takes ≈ 2 ms per query on CPU.
  - A lawyer wrote 10 queries independently and graded the results blind. Relevant decisions existed for only
    5 of them; on those, the hybrid scored +0.095 [+0.027, +0.162] over BM25 (descriptive only).
- **How to run:** see [Setup](#setup-windows-powershell) and [Usage](#usage) below, e.g.
  `python scripts/search_cli.py "kiracı aylardır ödeme yapmıyor" --mode hybrid` or `python scripts/web_ui.py`.

> **Limitation:** all scores come from a **synthetic** corpus, which is cleaner and more template-like than real
> decisions. They are not evidence of real-world quality. No real court decisions are used.
> See `PROGRESS.md` for the development log and `reports/` for full results.

## Setup (Windows, PowerShell)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.lock.txt` pins the exact versions used for the recorded experiments.
Embedding models are downloaded from HuggingFace into `models/` (git-ignored); the code sets
`HF_HOME` to that folder automatically.

## Usage

```powershell
# 1. Generate the synthetic corpus (deterministic; v1 and v2 are kept side by side)
.\.venv\Scripts\python.exe scripts\generate_synthetic.py --mode full --version 1
.\.venv\Scripts\python.exe scripts\generate_synthetic.py --mode full --version 2

# 2. Experiments: dev grid -> selection -> test evaluation, then the report
.\.venv\Scripts\python.exe scripts\run_experiments.py --config configs\experiments_v2.yaml
.\.venv\Scripts\python.exe scripts\make_report.py v2
.\.venv\Scripts\python.exe scripts\ablations.py v2          # chunking + hybrid ablations
.\.venv\Scripts\python.exe scripts\bench_faiss.py           # FAISS vs NumPy

# 3. Interactive demo
.\.venv\Scripts\python.exe scripts\search_cli.py
.\.venv\Scripts\python.exe scripts\web_ui.py            # local web UI at http://127.0.0.1:8000
.\.venv\Scripts\python.exe scripts\search_cli.py "kiracı aylardır ödeme yapmıyor, evden çıkarabilir miyim" --mode hybrid

# Tests
.\.venv\Scripts\python.exe -m pytest
```

Expert (lawyer-written) queries: see `docs/query_writing_guide.md` (how to write independent queries, Turkish), `docs/query_format.md` and `queries/expert_queries.template.jsonl`.
Lawyer review of the synthetic content: `docs/catalog_for_review.md` (Turkish; review it *after* writing test queries).
Phase 2 research (no data downloaded): `docs/real_data_plan.md`.
Blinded judging for lawyer-written queries: `scripts/make_judging_sheet.py` → lawyer grades 0/1/2 in Excel or Word → `scripts/score_judgments.py`; hypotheses and decision rules fixed in advance in `docs/preregistration.md`. Decisions: `reports/DECISIONS.md`. Turkish summary: `reports/summary_tr.md`.

## Architecture

![Architecture](reports/figures/architecture.png)

(`scripts/make_architecture_figure.py`; headline system shown. Text version:)

```
corpus.jsonl ─┬─► chunking ──► embedding (e5-small, "passage:") ──► NumPy Q̂·D̂ᵀ ──► max-pool per doc ──┐
              │                                                                                    ├─► RRF (k=60) ──► top-k + best chunk
              └─► tokenizer (Turkish lower, fold, F5) ──► BM25 on whole documents (sparse) ──────────┘
query ──► same encoder ("query:") / same tokenizer
queries.jsonl + split ──► eval (Recall@k, MRR, nDCG, bootstrap CI per hard-case group)
```

| module (`src/legal_search/`) | role |
|---|---|
| `synth/` | synthetic decision generator (catalog of 8 domains / 24 issues, noise, hard cases) |
| `schema.py` | Document / Query dataclasses, JSONL I/O, issue-to-document relevance resolution |
| `text.py` | Turkish lowercasing, diacritic folding, de-hyphenation, F5 truncation stemmer |
| `chunking.py` | whole / fixed-window / paragraph-aware chunking |
| `embedding.py` | sentence-transformer wrapper with per-model prefixes (`query: ` / `passage: `) and caching |
| `index.py` | L2 normalization, brute-force cosine search, argpartition top-k |
| `lexical.py` | BM25 and TF-IDF on `scipy.sparse` |
| `retrieval.py` | retrievers, chunk→document max-pooling |
| `fusion.py` | reciprocal rank fusion |
| `eval.py` | metrics, stratified dev/test split, bootstrap confidence intervals |
| `search.py` | engine facade for the CLI / web UI (best-chunk highlighting, metadata filter) |
| `webapp.py` | FastAPI app: search page, facets, filters, synthetic-data banner |

## Mathematical formulation

- **Embedding:** an encoder f maps text to ℝᵈ. Vectors are L2-normalized: x̂ = x / ‖x‖₂.
- **Cosine similarity as a matrix product:** for normalized query matrix Q̂ (m×d) and chunk
  matrix D̂ (n×d), all similarities are S = Q̂ D̂ᵀ (m×n), since cos(q, d) = q̂·d̂.
- **Top-k:** per row, `argpartition` selects the k largest in O(n), then only those k are sorted.
- **Document score:** score(q, D) = max over chunks c ∈ D of S(q, c).
- **BM25:** score(q, c) = Σ_{t∈q} idf(t) · tf·(k₁+1) / (tf + k₁(1 − b + b·|c|/avgdl)),
  idf(t) = ln(1 + (N − df + 0.5)/(df + 0.5)); computed as a sparse product Q_tf · Wᵀ.
- **Hybrid (RRF):** RRF(d) = Σ_systems 1/(k + rank_s(d)).
- **Metrics:** Recall@k, MRR, nDCG@k with graded gains 2^g − 1; 95% percentile bootstrap CIs
  over queries; paired bootstrap for system differences.

## Project layout

```
data/        corpora (git-ignored; see data/README.md – synthetic!)
models/      HuggingFace model cache (git-ignored)
src/         legal_search package
scripts/     generation, experiments, reports, benchmark, CLI
configs/     experiment grids
queries/     fixed dev/test splits, expert query template
docs/        query format, catalog for lawyer review
reports/     results, ablations, figures
tests/       unit tests
```
