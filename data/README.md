# data/

> **The corpus in `data/synthetic/` is SYNTHETIC. It is NOT a collection of real court
> decisions.** It was generated from templates by `scripts/generate_synthetic.py`
> (see `src/legal_search/synth/`). Case numbers, dates, parties (initials) and amounts are
> random. Legal content is plausible but has not been reviewed by a lawyer. Every document
> carries `"synthetic": true`. Scores measured on this corpus are not evidence of
> real-world retrieval quality.

Everything in this folder except this file is git-ignored; regenerate with:

```powershell
.\.venv\Scripts\python.exe scripts\generate_synthetic.py --mode full
```

Layout:

- `synthetic/v1/corpus.jsonl` – documents (schema: `legal_search.schema.Document`)
- `synthetic/v1/queries.jsonl` – queries with issue-level relevance labels (`docs/query_format.md`)
- `synthetic/v1/config.json` – generator version and all parameters (seed etc.)
- `synthetic/v1/split.json` – fixed dev/test split of query ids (30/70, stratified by `hard_case`)
- `processed/` – cached embeddings and indexes (regenerable)
- `raw/` – reserved for Phase 2 real decisions (only after explicit approval)
