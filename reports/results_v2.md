# Results v2 – synthetic corpus

> **All numbers below are measured on a SYNTHETIC corpus generated from templates.** They show how methods compare on controlled phenomena (lexical gap, lexical traps, long noisy documents); they are **not** evidence of real-world retrieval quality.

## Setup

- Corpus: 336 documents (`data/synthetic/v2`, generator seed 42).
- **v2 is a larger replication, not an independent confirmation.** v2 contains all 116 v1 queries (same split assignments) plus 42 new lexical_gap/lexical_trap queries, and its corpus comes from the same generator and templates. Agreement between v1 and v2 shows the result is stable when the query set grows; it is not a second, independent test.
- Queries: 48 dev / 110 test, fixed split stratified by `hard_case` (`queries/split_v2.json`).
- Protocol: full grid evaluated on **dev only**; one configuration per family selected by dev nDCG@10; selected configurations evaluated once on **test**.
- Metrics: nDCG@10 (graded: 2 = primary issue, 1 = secondary issue / short procedural), MRR, Recall@10; Each query has ~14-19 relevant documents, so Recall@10 is capped near 0.6 by construction; Recall@20 is also shown. Trap@10 = share of the top 10 that are trap documents (lexical_trap queries only, lower is better).
- CIs: 95% percentile bootstrap over test queries (5000 resamples, seed 0).
- **Headline hybrid (pre-specified):** `hybrid-rrf` = RRF (k = 60, untuned) of BM25 and e5-small, each with its dev-selected configuration. The dense member was fixed in advance, not chosen by score; variants with other members or tuned fusion are ablations only (see below and [ablations_v2.md](ablations_v2.md)).
- Compute shortcut: e5-base and Turkish BERT-NLI were run only with the fixed100 and para200 chunkings (the best dense chunkings on v1 dev); see `reports/DECISIONS.md` D4.
- Hardware: CPU only (Intel64 Family 6 Model 165 Stepping 2, GenuineIntel), Python 3.13.7.

## Selected configurations (chosen on dev)

| system | selected configuration | dev nDCG@10 |
|---|---|---|
| hybrid-rrf | members=['bm25', 'dense-e5-small'], rrf_k=60, pre_specified=True | 0.784 |
| bm25 | chunking=whole, k1=0.9, b=0.4, stem_prefix=5 | 0.756 |
| tfidf | chunking=whole, stem_prefix=5 | 0.701 |
| dense-e5-small | model=e5-small, chunking=fixed100 | 0.678 |
| dense-e5-base | model=e5-base, chunking=fixed100 | 0.705 |
| dense-bert-tr-nli | model=bert-tr-nli, chunking=fixed100 | 0.717 |
| dense-minilm-l12 | model=minilm-l12, chunking=fixed100 | 0.580 |

## Test results by query group

![nDCG@10 by group](figures/ndcg_by_group_v2.png)

### All queries – n = 110

| system | nDCG@10 | MRR | Recall@10 | Recall@20 |
|---|---|---|---|---|
| hybrid-rrf | 0.828 [0.777, 0.874] | 0.920 [0.873, 0.963] | 0.543 [0.507, 0.577] | 0.787 [0.749, 0.825] |
| bm25 | 0.785 [0.718, 0.847] | 0.850 [0.785, 0.909] | 0.513 [0.466, 0.557] | 0.767 [0.714, 0.816] |
| tfidf | 0.772 [0.708, 0.829] | 0.846 [0.782, 0.901] | 0.527 [0.483, 0.567] | 0.800 [0.748, 0.847] |
| dense-e5-small | 0.757 [0.701, 0.807] | 0.877 [0.823, 0.926] | 0.500 [0.461, 0.535] | 0.713 [0.668, 0.756] |
| dense-e5-base | 0.736 [0.680, 0.791] | 0.836 [0.777, 0.891] | 0.490 [0.452, 0.527] | 0.717 [0.672, 0.760] |
| dense-bert-tr-nli | 0.718 [0.667, 0.768] | 0.872 [0.819, 0.921] | 0.462 [0.429, 0.495] | 0.659 [0.619, 0.697] |
| dense-minilm-l12 | 0.542 [0.483, 0.601] | 0.751 [0.678, 0.817] | 0.333 [0.297, 0.369] | 0.525 [0.476, 0.572] |

### Standard (none) – n = 51

| system | nDCG@10 | MRR | Recall@10 | Recall@20 |
|---|---|---|---|---|
| hybrid-rrf | 0.950 [0.905, 0.979] | 0.983 [0.948, 1.000] | 0.627 [0.590, 0.659] | 0.879 [0.840, 0.913] |
| bm25 | 0.964 [0.919, 0.992] | 0.981 [0.943, 1.000] | 0.640 [0.601, 0.673] | 0.896 [0.848, 0.933] |
| tfidf | 0.941 [0.895, 0.973] | 0.981 [0.942, 1.000] | 0.643 [0.604, 0.676] | 0.938 [0.890, 0.971] |
| dense-e5-small | 0.899 [0.852, 0.939] | 0.977 [0.941, 1.000] | 0.596 [0.556, 0.632] | 0.818 [0.775, 0.856] |
| dense-e5-base | 0.891 [0.839, 0.934] | 0.975 [0.933, 1.000] | 0.590 [0.549, 0.628] | 0.826 [0.778, 0.868] |
| dense-bert-tr-nli | 0.811 [0.753, 0.861] | 0.972 [0.930, 1.000] | 0.520 [0.478, 0.559] | 0.731 [0.691, 0.770] |
| dense-minilm-l12 | 0.614 [0.531, 0.694] | 0.823 [0.731, 0.906] | 0.381 [0.328, 0.433] | 0.581 [0.510, 0.651] |

### Same topic, different words (lexical_gap) – n = 34

| system | nDCG@10 | MRR | Recall@10 | Recall@20 |
|---|---|---|---|---|
| hybrid-rrf | 0.698 [0.589, 0.800] | 0.857 [0.746, 0.953] | 0.459 [0.387, 0.527] | 0.673 [0.590, 0.751] |
| bm25 | 0.555 [0.413, 0.692] | 0.673 [0.523, 0.813] | 0.359 [0.265, 0.452] | 0.576 [0.460, 0.687] |
| tfidf | 0.583 [0.451, 0.710] | 0.689 [0.549, 0.818] | 0.399 [0.307, 0.488] | 0.615 [0.506, 0.723] |
| dense-e5-small | 0.604 [0.491, 0.716] | 0.753 [0.625, 0.871] | 0.397 [0.320, 0.474] | 0.582 [0.491, 0.670] |
| dense-e5-base | 0.623 [0.523, 0.718] | 0.749 [0.632, 0.853] | 0.422 [0.356, 0.484] | 0.637 [0.562, 0.712] |
| dense-bert-tr-nli | 0.611 [0.498, 0.719] | 0.748 [0.625, 0.863] | 0.399 [0.329, 0.467] | 0.583 [0.494, 0.667] |
| dense-minilm-l12 | 0.500 [0.393, 0.605] | 0.690 [0.557, 0.817] | 0.317 [0.251, 0.382] | 0.489 [0.411, 0.567] |

### Same words, different topic (lexical_trap) – n = 25

| system | nDCG@10 | MRR | Recall@10 | Recall@20 | Trap@10 ↓ |
|---|---|---|---|---|---|
| hybrid-rrf | 0.756 [0.644, 0.857] | 0.879 [0.758, 0.980] | 0.484 [0.404, 0.562] | 0.754 [0.678, 0.824] | 0.196 [0.104, 0.300] |
| bm25 | 0.733 [0.599, 0.856] | 0.823 [0.680, 0.963] | 0.464 [0.374, 0.553] | 0.762 [0.680, 0.834] | 0.216 [0.100, 0.348] |
| tfidf | 0.684 [0.560, 0.799] | 0.783 [0.647, 0.907] | 0.466 [0.388, 0.539] | 0.771 [0.686, 0.848] | 0.172 [0.080, 0.280] |
| dense-e5-small | 0.674 [0.577, 0.767] | 0.842 [0.720, 0.950] | 0.444 [0.375, 0.511] | 0.676 [0.590, 0.760] | 0.160 [0.080, 0.252] |
| dense-e5-base | 0.573 [0.431, 0.709] | 0.672 [0.519, 0.820] | 0.380 [0.287, 0.470] | 0.602 [0.487, 0.713] | 0.144 [0.072, 0.228] |
| dense-bert-tr-nli | 0.676 [0.568, 0.778] | 0.835 [0.712, 0.948] | 0.431 [0.357, 0.504] | 0.614 [0.526, 0.697] | 0.124 [0.060, 0.204] |
| dense-minilm-l12 | 0.453 [0.333, 0.568] | 0.685 [0.529, 0.837] | 0.259 [0.193, 0.323] | 0.461 [0.359, 0.559] | 0.124 [0.052, 0.212] |

## Paired differences vs BM25 on test (nDCG@10)

Mean of per-query differences with 95% paired bootstrap CI. An interval that excludes 0 indicates a difference that is robust to query resampling (on this synthetic set).

| system | all | none | lexical_gap | lexical_trap |
|---|---|---|---|---|
| dense-e5-small − bm25 | -0.028 [-0.078, +0.024] | -0.065 [-0.108, -0.028] | +0.049 [-0.079, +0.177] | -0.059 [-0.181, +0.073] |
| hybrid-rrf − bm25 | +0.043 [+0.012, +0.076] | -0.015 [-0.027, -0.003] | +0.143 [+0.066, +0.230] | +0.024 [-0.036, +0.090] |

## Ablation only: hybrid with the dev-best dense member

On this corpus the dense family with the best dev score is `dense-bert-tr-nli`, not e5-small. RRF of BM25 with `dense-bert-tr-nli` is shown here for completeness; it is **not** the headline, because choosing the member by dev score is one more selection step on a small dev set (the same overfitting risk that made the dev-best linear fusion score lower on test, see the ablations report).

| variant | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap |
|---|---|---|---|---|---|
| rrf(bm25+bert-tr-nli) | 0.816 | 0.827 [0.778, 0.872] | 0.928 [0.883, 0.961] | 0.738 [0.625, 0.838] | 0.742 [0.640, 0.840] |
| − bm25 (paired) | | +0.042 [+0.003, +0.085] | -0.036 [-0.053, -0.021] | +0.183 [+0.083, +0.292] | +0.009 [-0.062, +0.083] |

## Chunking (dev, best configuration per chunking)

| family | whole | fixed200 | fixed100 | para200 |
|---|---|---|---|---|
| bm25 | 0.756 | 0.680 | 0.670 | 0.679 |
| tfidf | 0.701 | 0.663 | 0.631 | 0.660 |
| dense-e5-small | 0.540 | 0.666 | 0.678 | 0.671 |
| dense-minilm-l12 | 0.185 | 0.535 | 0.580 | 0.501 |
| dense-e5-base | – | – | 0.705 | 0.673 |
| dense-bert-tr-nli | – | – | 0.717 | 0.667 |

Dev numbers only (48 queries); differences of a few hundredths are within noise.

## Cost (selected configurations, CPU)

| system | chunks | index build (s) | query encode (ms/q) | search (ms/q) |
|---|---|---|---|---|
| bm25 | 336 | 0.8 | – | 0.036 |
| tfidf | 336 | 0.9 | – | 0.062 |
| dense-e5-small | 4865 | 287.9 | 6.6 | 0.417 |
| dense-e5-base | 4865 | 887.1 | 24.3 | 0.430 |
| dense-bert-tr-nli | 4865 | 791.3 | 18.8 | 0.627 |
| dense-minilm-l12 | 4865 | 140.1 | 6.5 | 0.416 |

Dense index build time includes passage encoding (or loading cached embeddings when re-run).

## Limitations

- Synthetic documents are built from a limited set of templates; real decisions are far more varied. Query and document templates share vocabulary, which favors lexical methods on the `none` group.
- Relevance is defined by latent issue labels, not by human judgment.
- Circularity: lay-language (lexical_gap) queries were written by the same generator/author as the documents; ~70% still contain a distinctive fact word of their answer documents (`reports/circularity_v2.md`). The lexical_gap gain must be re-measured on independently written queries (`docs/query_writing_guide.md`).
- The test set is small (especially lexical_trap); CIs are wide and should be read as such.
- Legal content has not yet been reviewed by a lawyer (`docs/catalog_for_review.md`).
- Outcome labels are random and are not used; no outcome prediction is attempted.

## Discussion

See [discussion.md](discussion.md) (covers v1 and v2), [ablations_v2.md](ablations_v2.md) and [faiss_v1.md](faiss_v1.md).
