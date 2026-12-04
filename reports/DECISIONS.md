# Decision log

Each entry: decision, reason, date (and where it is implemented or measured). Newest decisions do not
silently replace older ones; superseded decisions are marked. All measurements cited are on the
**synthetic** corpus.

| # | Decision | Date |
|---|---|---|
| D1 | e5-small is the default dense model | 2026-11-03 |
| D2 | Chunking: dense on ~100–200-word chunks with max-pooling; lexical on whole documents | 2026-11-03 |
| D3 | Fixed 30/70 dev/test split, stratified by `hard_case`; tune on dev, report test once | 2026-11-03 |
| D4 | v2 compute shortcut: base-size models run with two chunkings only | 2026-11-03 |
| D5 | NumPy brute force is the default index; FAISS kept for comparison and scaling | 2026-11-03 |
| D6 | Headline hybrid = pre-specified, untuned RRF of BM25 + e5-small | 2026-11-03 (revised 22:10) |
| D7 | Outcome prediction is deferred | 2026-11-03 |
| D8 | Smaller supporting decisions (data, tooling) | 2026-11-03 |
| H1–H6 | Hypotheses from the error analysis (to test, not decisions) | 2026-11-03 |

## D1 – e5-small is the default dense model

- **Decision:** `intfloat/multilingual-e5-small` (118M params, 384-dim, 512 tokens) is the default dense
  model in the search engine/CLI and the dense member of the headline hybrid.
- **Reason:** Among the four models compared, no 512-token model is reliably better: test nDCG@10
  e5-small 0.743 / 0.757, e5-base 0.735 / 0.736, Turkish BERT-NLI 0.710 / 0.718 (v1 / v2), CIs overlap and
  the dev and test orderings disagree (`reports/discussion.md`, point 5). e5-small is the cheapest
  (≈ 7 ms vs ≈ 24 ms per query for e5-base on CPU), fits the CPU-only environment and the future 4 GB GPU,
  and is multilingual (useful if non-Turkish sources are added). MiniLM-L12 was clearly worse
  (128-token limit). Large models (e.g. bge-m3) were excluded by instruction.
- **Note:** e5 needs `"query: "` / `"passage: "` prefixes; they are applied inside `Encoder`
  (`src/legal_search/embedding.py`) and recorded in the run config.
- **Revisit when:** real data is available; a model ranking may then exist.

## D2 – Chunking

- **Decision:** Dense retrieval works on chunks (fixed 100- or 200-word windows with overlap, or
  paragraph-aware chunks ≤ 200 words with 30-word overlap); a document's score is the maximum over its
  chunks (`np.maximum.reduceat`). BM25/TF-IDF work on whole documents. The exact chunking per dense family
  is selected on dev (v1 e5-small: para200; v2 e5-small: fixed100). The CLI uses para200 (paragraph chunks
  are more readable as the highlighted "best chunk").
- **Reason:** Whole-document embeddings are truncated at 512 tokens and lose most of a long decision:
  e5-small whole-document 0.62 vs 0.74–0.77 chunked (v1 test). Fixed and paragraph chunkings are within CIs
  of each other. Lexical methods are best on whole documents (BM25 0.805 vs 0.77–0.79 chunked)
  (`reports/ablations_v1.md`, `_v2.md`). Max-pooling is the simplest pooling that lets one relevant
  section decide; aggregated pooling is untested.
- **Revisit when:** real decisions (section structure: olay / gerekçe / hüküm) allow section-aware chunking.

## D3 – Dev/test protocol

- **Decision:** Queries are split once, 30 % dev / 70 % test, stratified by `hard_case`
  (`queries/split_v1.json`, seed 2024). v2 extends the split (`queries/split_v2.json`, seed 2025) and keeps
  every v1 assignment. All grid search and selection uses dev nDCG@10; each selected configuration is
  evaluated once on test. Per-group results have 95 % percentile bootstrap CIs (5000 resamples, seed 0);
  differences vs BM25 use a paired bootstrap.
- **Reason:** Prevents tuning on the numbers that are reported. A large test share (70 %) because the
  groups are small (v2 test: 51 / 34 / 25 queries). Keeping v1 assignments means no v1 test query was ever
  used for tuning on v2.
- **Consequence:** v2 contains all v1 queries, so v2 is a larger replication, not an independent
  confirmation (stated in all reports since 22:10).

## D4 – v2 compute shortcut

- **Decision:** On v2, e5-base and Turkish BERT-NLI were run only with the `fixed100` and `para200`
  chunkings (e5-small and MiniLM ran with all four).
- **Reason:** CPU budget: base-size models are ~3–4× slower to encode, and these two chunkings were the
  best for dense models on v1 *dev* (no test information used). Selection between the two still used v2
  dev only.
- **Cost:** If another chunking were better for these two models on v2, their numbers are slightly
  understated. Stated in `configs/experiments_v2.yaml`, `results_v2.md` and the discussion.

## D5 – NumPy vs FAISS

- **Decision:** The default index is brute-force NumPy (normalize, `Q̂·D̂ᵀ`, `argpartition` top-k).
  FAISS `IndexFlatIP` is kept as a verified equivalent; HNSW/IVF are documented as scaling options only.
- **Reason:** FAISS Flat returns the same top-100 sets for 116/116 queries with identical metrics (order
  differs only between scores equal to 5e-7). At the current size (~2k chunks) search is < 1 ms per query
  and query encoding (≈ 7 ms) dominates; up to 100k vectors exact NumPy is 2.1 ms/q vs FAISS Flat 3.2 ms/q
  in this setup. HNSW (ef = 256) is 0.2 ms/q at recall@10 0.97 – only needed at much larger scale
  (`reports/faiss_v1.md`). NumPy keeps the linear algebra explicit, which the project brief asks for.
- **Open:** The N = 500,000 benchmark was stopped by the system for low memory and not restarted.

## D6 – Headline hybrid: pre-specified, untuned RRF of BM25 + e5-small

- **Decision:** The hybrid quoted as the result is RRF with k = 60 (common default, not tuned) of the
  dev-selected BM25 configuration and the dev-selected e5-small configuration. Variants chosen by dev score
  (other dense members, other k, TF-IDF member, linear score fusion with tuned α, three-way RRF) are
  reported only in ablation tables.
- **Reason:** (1) RRF uses only ranks, so BM25 and cosine scores need no calibration; (2) it is
  insensitive to k (0.833–0.839 for k = 30–100 on v1); (3) selecting among 33 fusion variants on 35–48 dev
  queries overfits: the dev-best variant scored *below* untuned RRF on test (v2: 0.811 vs 0.828; v1: 0.829
  vs 0.839). Fixing the member in advance removes one more selection step.
- **Superseded:** Until 22:10 the runner fused BM25 with the dense family that was best on dev; on v2 that
  was Turkish BERT-NLI (test 0.827). It is now an ablation section in `results_v2.md`.
- **Headline numbers:** v1 0.839 [0.778, 0.895], v2 0.828 [0.777, 0.874] test nDCG@10.

## D7 – Outcome prediction deferred

- **Decision:** No outcome-prediction model is trained; it stays a design note / future work.
- **Reason:** In the synthetic corpus outcomes (ONAMA, BOZMA, …) are assigned at random and do not depend
  on the facts, so any model would learn noise and any score would be meaningless or misleading. The
  project brief prioritizes search (Phases 1–2) and forbids training on synthetic outcomes. On real data
  this becomes a separate research question (label definition, leakage from the hüküm section, ethics).

## D8 – Smaller supporting decisions

- **Synthetic data first; real data only after approval.** Ground truth must be known for measurement;
  real-data terms of use and KVKK are unresolved (`docs/real_data_plan.md`).
- **v2 written next to v1, never over it.** `generate_synthetic.py` refuses to overwrite; v1 regenerates
  byte-identically from seed 42.
- **BM25 implemented on `scipy.sparse`** (Lucene idf), Turkish-aware tokenizer (Turkish lowercase,
  diacritic folding, de-hyphenation, optional 5-character prefix stemming chosen on dev). No search
  services (Elasticsearch etc.), per the brief.
- **Model cache inside the project** (`HF_HOME=models/`) so nothing is written outside the folder.
- **Relevance grades:** primary issue = 2, secondary issue = 1, short procedural decisions capped at 1;
  nDCG gain 2^g − 1.

## Hypotheses to test (from `reports/error_analysis.md`, 2026-11-03)

These are not decisions; they are what the v2 test error analysis (14 failures among 59 hard-case
queries, synthetic) suggests. Each needs a test that is fixed before looking at its result.

- **H1 – Fusion dilution.** In 8/14 failures dense alone ranks the first relevant document higher than
  the hybrid (BM25 alone never does). A dense-weighted fusion might recover these. *Not tuned on the
  synthetic dev set* (D6 overfitting risk); to be pre-registered and tested on real data.
- **H2 – Lexical hubs.** BM25's wrong results for lay queries are dominated by long narrative
  documents (ceza_dolandiricilik, 52 of the wrong top-10 slots). Better stemming / length
  normalization might reduce this. **Tested (synthetic): stemming variants give no gain** (dev-selected prefix6 −0.016 [−0.039, +0.007] on test); length normalization not re-tuned. Still open.
- **H3 – Vocabulary mismatch in lay queries** (e.g. inheritance: "annem vefat etti" vs "tenkis").
  Pseudo-relevance feedback might add the missing legal terms. **Tested (synthetic): PRF (BM25 RM3-style + dense Rocchio) +0.032 [+0.015, +0.049] overall, +0.046 [+0.006, +0.086] on lay queries** – likely inflated by homogeneous synthetic topic clusters; candidate for a pre-registered real-data test, headline unchanged.
- **H4 – Sibling-issue confusion** (kira_tespit vs kira_temerrut, ayıplı mal vs cayma). A
  cross-encoder reranker might separate them. **Tested (synthetic): no overall gain** (+0.001; trap −0.042 [−0.080, −0.010]), ≈ 1.3 s/query on CPU; general mMARCO model, not legal. Not adopted.
- **H5 – Trap labels.** 4/5 trap failures are the nafaka vs haczedilmezlik pair, where the overlap is
  partly real law; some trap documents may deserve grade 1. Needs the lawyer review.
- **H6 – Hubs are template artifacts.** Check whether hub documents also appear on real data.
