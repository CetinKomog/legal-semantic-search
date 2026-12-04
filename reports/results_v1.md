# Results v1 – synthetic corpus

> **All numbers below are measured on a SYNTHETIC corpus generated from templates.** They show how methods compare on controlled phenomena (lexical gap, lexical traps, long noisy documents); they are **not** evidence of real-world retrieval quality.

## Setup

- Corpus: 336 documents (`data/synthetic/v1`, generator seed 42).
- v2 (`results_v2.md`) extends this query set; it is a larger replication on the same generator, not an independent confirmation.
- Queries: 35 dev / 81 test, fixed split stratified by `hard_case` (`queries/split_v1.json`).
- Protocol: full grid evaluated on **dev only**; one configuration per family selected by dev nDCG@10; selected configurations evaluated once on **test**.
- Metrics: nDCG@10 (graded: 2 = primary issue, 1 = secondary issue / short procedural), MRR, Recall@10; Each query has ~14-19 relevant documents, so Recall@10 is capped near 0.6 by construction; Recall@20 is also shown. Trap@10 = share of the top 10 that are trap documents (lexical_trap queries only, lower is better).
- CIs: 95% percentile bootstrap over test queries (5000 resamples, seed 0).
- **Headline hybrid (pre-specified):** `hybrid-rrf` = RRF (k = 60, untuned) of BM25 and e5-small, each with its dev-selected configuration. The dense member was fixed in advance, not chosen by score; variants with other members or tuned fusion are ablations only (see below and [ablations_v1.md](ablations_v1.md)).
- Hardware: CPU only (Intel64 Family 6 Model 165 Stepping 2, GenuineIntel), Python 3.13.7.

## Selected configurations (chosen on dev)

| system | selected configuration | dev nDCG@10 |
|---|---|---|
| hybrid-rrf | members=['bm25', 'dense-e5-small'], rrf_k=60, pre_specified=True | 0.850 |
| bm25 | chunking=whole, k1=1.2, b=0.4, stem_prefix=5 | 0.829 |
| tfidf | chunking=whole, stem_prefix=5 | 0.801 |
| dense-e5-small | model=e5-small, chunking=para200 | 0.793 |
| dense-e5-base | model=e5-base, chunking=para200 | 0.787 |
| dense-bert-tr-nli | model=bert-tr-nli, chunking=fixed100 | 0.739 |
| dense-minilm-l12 | model=minilm-l12, chunking=fixed100 | 0.644 |

## Test results by query group

![nDCG@10 by group](figures/ndcg_by_group_v1.png)

### All queries – n = 81

| system | nDCG@10 | MRR | Recall@10 | Recall@20 |
|---|---|---|---|---|
| hybrid-rrf | 0.839 [0.778, 0.895] | 0.904 [0.844, 0.957] | 0.542 [0.497, 0.583] | 0.796 [0.746, 0.841] |
| bm25 | 0.805 [0.728, 0.874] | 0.854 [0.776, 0.921] | 0.517 [0.463, 0.566] | 0.788 [0.724, 0.845] |
| tfidf | 0.794 [0.721, 0.861] | 0.883 [0.813, 0.945] | 0.522 [0.470, 0.570] | 0.803 [0.742, 0.858] |
| dense-e5-small | 0.743 [0.678, 0.802] | 0.888 [0.825, 0.943] | 0.481 [0.435, 0.525] | 0.715 [0.660, 0.768] |
| dense-e5-base | 0.735 [0.675, 0.791] | 0.896 [0.839, 0.948] | 0.481 [0.439, 0.522] | 0.721 [0.669, 0.771] |
| dense-bert-tr-nli | 0.710 [0.646, 0.772] | 0.870 [0.803, 0.930] | 0.448 [0.405, 0.490] | 0.672 [0.621, 0.721] |
| dense-minilm-l12 | 0.582 [0.509, 0.654] | 0.771 [0.691, 0.845] | 0.357 [0.311, 0.404] | 0.538 [0.478, 0.597] |

### Standard (none) – n = 51

| system | nDCG@10 | MRR | Recall@10 | Recall@20 |
|---|---|---|---|---|
| hybrid-rrf | 0.948 [0.904, 0.976] | 0.983 [0.950, 1.000] | 0.621 [0.584, 0.654] | 0.894 [0.854, 0.926] |
| bm25 | 0.965 [0.920, 0.990] | 0.981 [0.943, 1.000] | 0.628 [0.587, 0.661] | 0.921 [0.873, 0.956] |
| tfidf | 0.936 [0.888, 0.971] | 0.981 [0.942, 1.000] | 0.628 [0.588, 0.662] | 0.929 [0.881, 0.964] |
| dense-e5-small | 0.861 [0.807, 0.910] | 0.964 [0.920, 1.000] | 0.571 [0.530, 0.609] | 0.823 [0.776, 0.868] |
| dense-e5-base | 0.843 [0.788, 0.894] | 0.984 [0.951, 1.000] | 0.564 [0.519, 0.606] | 0.823 [0.774, 0.869] |
| dense-bert-tr-nli | 0.805 [0.745, 0.860] | 0.967 [0.918, 1.000] | 0.507 [0.465, 0.550] | 0.741 [0.692, 0.789] |
| dense-minilm-l12 | 0.641 [0.557, 0.722] | 0.848 [0.760, 0.926] | 0.394 [0.340, 0.449] | 0.579 [0.508, 0.648] |

### Same topic, different words (lexical_gap) – n = 17

| system | nDCG@10 | MRR | Recall@10 | Recall@20 |
|---|---|---|---|---|
| hybrid-rrf | 0.657 [0.490, 0.804] | 0.741 [0.556, 0.902] | 0.445 [0.334, 0.548] | 0.639 [0.515, 0.752] |
| bm25 | 0.428 [0.249, 0.608] | 0.567 [0.345, 0.784] | 0.285 [0.167, 0.406] | 0.474 [0.318, 0.623] |
| tfidf | 0.521 [0.342, 0.698] | 0.681 [0.467, 0.889] | 0.335 [0.213, 0.457] | 0.540 [0.393, 0.683] |
| dense-e5-small | 0.538 [0.376, 0.705] | 0.726 [0.537, 0.902] | 0.338 [0.230, 0.446] | 0.518 [0.383, 0.653] |
| dense-e5-base | 0.603 [0.483, 0.724] | 0.818 [0.665, 0.941] | 0.383 [0.312, 0.461] | 0.603 [0.489, 0.720] |
| dense-bert-tr-nli | 0.541 [0.374, 0.713] | 0.672 [0.488, 0.840] | 0.363 [0.263, 0.469] | 0.570 [0.429, 0.708] |
| dense-minilm-l12 | 0.452 [0.308, 0.606] | 0.661 [0.470, 0.841] | 0.293 [0.202, 0.392] | 0.497 [0.370, 0.621] |

### Same words, different topic (lexical_trap) – n = 13

| system | nDCG@10 | MRR | Recall@10 | Recall@20 | Trap@10 ↓ |
|---|---|---|---|---|---|
| hybrid-rrf | 0.654 [0.477, 0.814] | 0.805 [0.600, 1.000] | 0.360 [0.255, 0.469] | 0.617 [0.515, 0.724] | 0.292 [0.115, 0.477] |
| bm25 | 0.673 [0.451, 0.887] | 0.728 [0.515, 0.931] | 0.387 [0.249, 0.530] | 0.672 [0.551, 0.799] | 0.292 [0.085, 0.500] |
| tfidf | 0.592 [0.377, 0.796] | 0.763 [0.545, 0.949] | 0.352 [0.219, 0.487] | 0.651 [0.525, 0.784] | 0.308 [0.115, 0.515] |
| dense-e5-small | 0.545 [0.413, 0.673] | 0.805 [0.605, 1.000] | 0.313 [0.235, 0.403] | 0.550 [0.446, 0.656] | 0.238 [0.108, 0.392] |
| dense-e5-base | 0.481 [0.317, 0.640] | 0.658 [0.438, 0.856] | 0.283 [0.190, 0.385] | 0.473 [0.362, 0.594] | 0.208 [0.108, 0.323] |
| dense-bert-tr-nli | 0.562 [0.382, 0.736] | 0.750 [0.537, 0.936] | 0.323 [0.210, 0.444] | 0.530 [0.412, 0.649] | 0.254 [0.100, 0.423] |
| dense-minilm-l12 | 0.519 [0.310, 0.716] | 0.611 [0.389, 0.815] | 0.295 [0.171, 0.418] | 0.435 [0.265, 0.602] | 0.231 [0.069, 0.423] |

## Paired differences vs BM25 on test (nDCG@10)

Mean of per-query differences with 95% paired bootstrap CI. An interval that excludes 0 indicates a difference that is robust to query resampling (on this synthetic set).

| system | all | none | lexical_gap | lexical_trap |
|---|---|---|---|---|
| dense-e5-small − bm25 | -0.063 [-0.125, +0.001] | -0.103 [-0.152, -0.061] | +0.110 [-0.084, +0.311] | -0.129 [-0.329, +0.085] |
| hybrid-rrf − bm25 | +0.034 [-0.001, +0.074] | -0.017 [-0.031, -0.003] | +0.229 [+0.118, +0.351] | -0.020 [-0.122, +0.093] |

## Chunking (dev, best configuration per chunking)

| family | whole | fixed200 | fixed100 | para200 |
|---|---|---|---|---|
| bm25 | 0.829 | 0.745 | 0.735 | 0.759 |
| tfidf | 0.801 | 0.752 | 0.722 | 0.746 |
| dense-e5-small | 0.624 | 0.783 | 0.779 | 0.793 |
| dense-e5-base | 0.663 | 0.773 | 0.786 | 0.787 |
| dense-minilm-l12 | 0.237 | 0.558 | 0.644 | 0.572 |
| dense-bert-tr-nli | 0.595 | 0.696 | 0.739 | 0.702 |

Dev numbers only (35 queries); differences of a few hundredths are within noise.

## Cost (selected configurations, CPU)

| system | chunks | index build (s) | query encode (ms/q) | search (ms/q) |
|---|---|---|---|---|
| bm25 | 336 | 0.9 | – | 0.039 |
| tfidf | 336 | 0.8 | – | 0.036 |
| dense-e5-small | 2104 | 250.2 | 6.8 | 0.578 |
| dense-e5-base | 2104 | 747.4 | 24.4 | 0.570 |
| dense-bert-tr-nli | 4905 | 798.6 | 17.9 | 0.857 |
| dense-minilm-l12 | 4905 | 145.3 | 6.3 | 0.560 |

Dense index build time includes passage encoding (or loading cached embeddings when re-run).

## Limitations

- Synthetic documents are built from a limited set of templates; real decisions are far more varied. Query and document templates share vocabulary, which favors lexical methods on the `none` group.
- Relevance is defined by latent issue labels, not by human judgment.
- Circularity: lay-language (lexical_gap) queries were written by the same generator/author as the documents; ~70% still contain a distinctive fact word of their answer documents (`reports/circularity_v1.md`). The lexical_gap gain must be re-measured on independently written queries (`docs/query_writing_guide.md`).
- The test set is small (especially lexical_trap); CIs are wide and should be read as such.
- Legal content has not yet been reviewed by a lawyer (`docs/catalog_for_review.md`).
- Outcome labels are random and are not used; no outcome prediction is attempted.

## Discussion

See [discussion.md](discussion.md) (covers v1 and v2), [ablations_v1.md](ablations_v1.md) and [faiss_v1.md](faiss_v1.md).
