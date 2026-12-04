# Pre-registration: evaluation with lawyer-written queries and real data

**Written 2026-11-04, BEFORE any real court decision was downloaded and BEFORE any lawyer-written query
or judgment existed.** The commit that adds this file is the freeze point. Any later change is added as a
dated amendment at the end, and results are reported both ways if an amendment changes a rule.

Implementation: `src/legal_search/judging.py` (frozen systems, pooling, metrics, decision helpers),
`scripts/make_judging_sheet.py` (blinded sheet), `scripts/score_judgments.py` (scoring and decisions),
`scripts/hub_reference.py` → `reports/hub_reference_v2.json` (synthetic reference for H4).

## 1. Evaluation settings

| id | queries | documents | role |
|---|---|---|---|
| E1 | written by a lawyer (the expert evaluator), `docs/query_writing_guide.md` | synthetic v2 corpus (336 docs) | secondary; allowed now; still synthetic documents |
| E2 | written by a lawyer, same rules | real sample (`docs/real_data_plan.md`; only after Çetin's approval, terms check and KVKK anonymization) | **primary** |

E1 and E2 are reported separately from each other and from all generator-based synthetic results.

## 2. Frozen systems

All configurations were selected earlier on the synthetic v2 **dev** set (or fixed a priori) and are not
changed after judgments are seen.

| system | definition | origin |
|---|---|---|
| `headline` | RRF (k = 60) of BM25 and e5-small | pre-specified headline (`reports/DECISIONS.md` D6) |
| `bm25` | BM25, whole documents, k1 = 0.9, b = 0.4, 5-character stems, Turkish lowercase + diacritic folding | v2 dev-selected |
| `dense` | `intfloat/multilingual-e5-small`, "query: "/"passage: " prefixes, fixed 100-word chunks (overlap 25), max-pooled | v2 dev-selected |
| `prf_hybrid` | RRF (k = 60) of BM25-PRF (3 feedback docs, 10 terms, λ = 0.5) and dense-PRF (Rocchio, k = 5 chunks, β = 0.5) | dev-selected in `reports/improvements_v2.md` |
| `wrrf_dense2` | 1/(60 + r_BM25) + **2**/(60 + r_dense) | weight 2 fixed a priori for H3, not tuned |

On a real corpus the same code and parameters are used. Only the documents change, and the BM25
statistics and dense index are rebuilt from them.

## 3. Queries and groups

- 10–20 queries per writer, written before looking at any document or the synthetic catalogue
  (`docs/query_writing_guide.md`). Anonymous scenarios only; no client data.
- **The query writer assigns the group before any system is run**, in the query file
  (`docs/query_format.md`):
  - **lay:** `hard_case = "lexical_gap"` or `query_type = "lay_paraphrase"`. The query is written as a
    non-lawyer would describe the problem, without the legal terms of the answer.
  - **trap:** `hard_case = "lexical_trap"`.
  - **other:** everything else.
- The query file is hashed (sha256) into the run key. Queries are not edited after the run.

## 4. Pooling, blinding and judging

- **Pool:** the union of every system's top 10 per query. Each document gets a neutral random code
  (`B-0001`, …), and the rows of each query are shuffled. System names, ranks and scores are not shown.
- **Shown to the judge:**
  - query text;
  - document code, chamber and decision date;
  - a ~120-word excerpt;
  - the full text in `belgeler.docx`.
- **Grades:**
  - 2 = fully relevant (would use it as precedent for this question);
  - 1 = partially relevant;
  - 0 = not relevant.
- **Excerpt bias:** The excerpt is the chunk with the highest e5-small similarity, which could make
  documents look more relevant to a judge who relies only on the excerpt. The instructions ask the judge
  to read the full text when unsure. This is a known limitation, accepted in advance.
- **Single judge:** One judge is planned. If a second lawyer is available, they grade a random 20 % of
  the pairs (seed 0), and Cohen's κ on 0/1/2 is reported (κ computation not implemented yet; to be added before such data exist). Their grades are not used for the decisions.
- **Missing grades:** Missing grades stop the scoring. If the judge cannot grade some rows, they are
  treated as 0, and their number is reported.

## 5. Metrics

- **Primary:** nDCG@10 with gain 2^g − 1 (`legal_search.eval.ndcg_at_k`).
- **Secondary:** pooled Recall@10 (denominator = judged-relevant documents in the pool) and MRR.
- **Exclusions:** Queries with no document graded ≥ 1 are excluded from all metrics and listed.
- **CIs:** 95 % percentile bootstrap over queries, 5000 resamples, seed 0. Paired bootstrap for
  differences.
- **No multiplicity correction.** H1 is the single primary hypothesis; H2–H4 are secondary and are
  reported as such.

## 6. Hypotheses, tests and decision rules

Decision on a paired difference Δ (95 % CI [lo, hi]):
- **supported** if lo > 0;
- **contradicted** if hi < 0;
- otherwise **inconclusive**.

An inconclusive result is a valid outcome and will be reported as such.

Mapping to the hypotheses from the error analysis (`reports/DECISIONS.md`): H1 here = the main
synthetic finding; H2 = DECISIONS H3 (PRF); H3 = DECISIONS H1 (fusion dilution); H4 = DECISIONS H2/H6 (hubs).

### H1 (primary): the headline hybrid beats BM25 on lay-language queries

- **Synthetic evidence:** v2 test lexical_gap +0.143 [+0.066, +0.230]
  [`reports/results_v2.md`]. These queries were written by the same generator as the documents
  (circularity, `reports/circularity_v2.md`), which is why this test exists.
- **Test:** Δ = nDCG@10(headline) − nDCG@10(bm25), paired, on lay queries.
- **Rule:** the three-way rule above. Requires ≥ 10 lay queries with ≥ 1 relevant document; otherwise
  "insufficient", reported descriptively.
- **Power note:** With 10–20 lay queries the CI will likely be wide (±0.15 or more, judging from the
  synthetic CI at n = 34). An inconclusive result is the likely outcome if the true effect is much smaller
  than on synthetic data.

### H2 (secondary): query expansion (PRF) improves the headline

- **Synthetic evidence:** +0.032 [+0.015, +0.049] on all v2 test queries; +0.046 [+0.006, +0.086] on lay
  queries [`reports/improvements_v2.md`]. Suspected to be inflated by homogeneous template clusters.
- **Test:** Δ = nDCG@10(prf_hybrid) − nDCG@10(headline), paired, **all queries**. The lay-only
  difference is reported but not used for the decision.
- **Rule:** the three-way rule. The expectation stated in advance is "not supported" (inconclusive or
  contradicted) on real data. "Supported" would make PRF a candidate for the default.

### H3 (secondary): RRF dilutes dense hits on lay queries

- **Synthetic evidence:** In 8 of 14 headline failures, dense alone ranked the first relevant document
  higher than the hybrid; BM25 alone never did [`reports/error_analysis.md`].
- **H3a (descriptive):** Among headline failures (nDCG@10 < 0.5 or first relevant document below rank
  3), count how many have dense alone ranking the first relevant document higher, and how many have
  BM25 alone doing so. No decision.
- **H3b (test):** Δ_lay = nDCG@10(wrrf_dense2) − nDCG@10(headline) on lay queries, and Δ_all on all
  queries.
- **Rule:**
  - **supported** if lo(Δ_lay) > 0 **and** lo(Δ_all) > −0.02 (the gain on lay queries must not cost
    more than 0.02 overall);
  - **contradicted** if hi(Δ_lay) < 0;
  - else **inconclusive**.
  - Requires ≥ 10 lay queries.

### H4 (secondary, E2 only): hub documents are an artifact of the synthetic templates

- **Synthetic evidence:** Wrong BM25 results for lay queries concentrate on a few long narrative
  documents [`reports/error_analysis.md`, P2/P3].
- **Statistic:** the hub share. Wrong slots are top-10 positions holding a document graded 0. The hub
  share is the fraction of all wrong slots filled by the ⌈0.05·N⌉ documents that fill the most wrong
  slots (N = corpus size). Under uniform spreading it would be about 0.05; it grows with fewer queries.
- **Synthetic reference** (`reports/hub_reference_v2.json`; BM25, v2 test, mean over 500 random subsets
  of n queries):

  | n queries | 10 | 15 | 20 | 25 | 30 | 35 | 40 |
  |---|---|---|---|---|---|---|---|
  | hub share | 0.827 | 0.695 | 0.586 | 0.520 | 0.493 | 0.476 | 0.450 |

  The reference used is the one whose n is closest to the number of judged queries.
- **Rule (BM25, E2 only):**
  - **supported** (hubs are a template artifact) if the real hub share ≤ reference − 0.10;
  - **contradicted** if the real hub share ≥ reference;
  - else **inconclusive**.
  - For E1 (synthetic documents) H4 is "not applicable", and the statistic is reported descriptively.
- **Caveat accepted in advance:** Corpus size differs (N = 336 synthetic vs ~300–500 real). The 0.05·N
  normalization is only approximate.

## 7. What is always reported

- **The full results**, whatever the outcome:
  - all five systems;
  - all groups;
  - all paired differences in `scripts/score_judgments.py`;
  - the decisions;
  - the number of excluded queries and missing grades.
- **Where:** `reports/judged/<run>.md/.json`. These files hold aggregate numbers and neutral codes only,
  no document text.
- **Not allowed after seeing judgments:**
  - changing any system, parameter, pool depth, metric or rule;
  - dropping queries other than by the exclusion rule in §5.
- **New systems** may be evaluated later only as an amendment, on the same judgments, and labeled
  "post hoc".

## 8. Disclosure

After freezing the code and the weight `W_DENSE = 2`, a pipeline smoke test was run on 14 synthetic v2
test queries with the generator's relevance labels filled in automatically. It checked that:
- the three base systems reproduce the saved experiment rankings exactly (14/14);
- Excel and Word sheets give identical scores.

Its numbers were not used for any choice and are not reported as results.

## Amendments

### A1 – 2026-11-04: disclosure of an H4 definition change

**When written:** This amendment was written after the freeze commit (`ce8d5b5`). It was written before
any real court decision was downloaded and before any lawyer-written query or judgment existed. It
discloses a change; it changes no rule.

**What changed:** The H4 hub statistic in §6 had a different first definition.
- **First definition:** single documents that appear in the top 10 of at least 20 % of the queries
  (minimum 3) and are graded 0 in at least 80 % of those appearances.
- **Why it was dropped:** Applied to the synthetic v2 test rankings, it found 0 hubs for both BM25 and
  dense. The error analysis had shown a strong topic-level effect, so the definition missed what it was
  meant to measure.
- **Replacement:** the concentration statistic now in §6 (hub share); the synthetic reference
  (`reports/hub_reference_v2.json`) was recomputed with it.

**Timing of the change itself:** The replacement was made during development, before the freeze commit.
The frozen §6 already contains only the new definition. No real or lawyer data was involved at any point.

### A2 – 2026-11-22: grading instruction for E1 (synthetic documents); first expert query set

**When written:** After the 10 expert queries were received and the systems were run
(`data/judging/expert_queries__v2`), before any judgment existed. No rule, system, pool depth or metric
changes.

**Grading instruction:** In E1 the documents are synthetic and cannot serve as real precedent. The judge is
therefore told (cover note `for_lawyer/kapak_notu.docx`) to grade topic match: 2 = same legal issue as the
question, 1 = related or partly overlapping issue, 0 = different issue. The cover note says this definition
replaces the "would use it as precedent" wording inside the form.

**Groups:** The query writer assigned no `hard_case` and every query has `query_type = "fact_narrative"`,
so by §3 all 10 queries are in the group "other". Assigning groups now, after the systems were run, would
violate §3, so this is not done. Consequences for this set:
- **H1 and H3b:** "insufficient" (0 lay queries, minimum 10).
- **H2:** decided on all queries with ≥ 1 relevant document; it is expected to be inconclusive because the
  number of queries is small.
- **H4:** not applicable (E1).
- **Reporting:** all numbers are reported descriptively.
