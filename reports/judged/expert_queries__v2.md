# Judged evaluation – expert_queries__v2

> **Corpus: SYNTHETIC.** Lawyer-judged queries on synthetic documents: this measures the systems on independent queries, but the documents are still template-generated; not real-world evidence.

- Queries: 10 (`queries\expert_queries.jsonl`); with ≥ 1 relevant judged document: 5; without any (excluded from metrics): 5.
- Groups: lay 0, trap 0, other 5.
- Pool: union of the top 10 of 5 systems; 200 judged pairs; missing grades treated as 0: 2.
- Recall@10 is *pooled* recall: the denominator is the number of judged-relevant documents in the pool.
- CIs: 95% percentile bootstrap over queries (5000 resamples, seed 0); paired for differences.
- Systems: `headline` = RRF(k=60) of BM25 + e5-small (pre-specified headline); `bm25` = BM25 alone (k1=0.9, b=0.4, 5-char stems, whole documents); `dense` = e5-small alone (fixed100 chunks, max-pooled); `prf_hybrid` = RRF(k=60) of BM25-PRF (3 docs, 10 terms, λ=0.5) + dense-PRF (k=5, β=0.5); `wrrf_dense2` = weighted RRF: 1/(60+r_bm25) + 2/(60+r_dense)

## Decisions (pre-registered rules, docs/preregistration.md)

| hypothesis | decision |
|---|---|
| H1 | insufficient (lay queries 0 < 10) |
| H2 | contradicted |
| H3b | insufficient (lay queries 0 < 10) |
| H4 | not applicable (synthetic corpus; H4 is decided on the real sample only) |

## nDCG@10 by group

| system | all | lay | trap | other |
|---|---|---|---|---|
| headline | 0.698 [0.342, 0.937] | – | – | 0.698 [0.342, 0.937] |
| bm25 | 0.603 [0.296, 0.854] | – | – | 0.603 [0.296, 0.854] |
| dense | 0.634 [0.395, 0.872] | – | – | 0.634 [0.395, 0.872] |
| prf_hybrid | 0.644 [0.309, 0.914] | – | – | 0.644 [0.309, 0.914] |
| wrrf_dense2 | 0.693 [0.342, 0.939] | – | – | 0.693 [0.342, 0.939] |

## Pooled Recall@10 and MRR (all queries)

| system | Recall@10 | MRR |
|---|---|---|
| headline | 0.648 [0.315, 0.864] | 0.817 [0.450, 1.000] |
| bm25 | 0.565 [0.282, 0.814] | 0.817 [0.450, 1.000] |
| dense | 0.748 [0.533, 0.933] | 0.722 [0.367, 1.000] |
| prf_hybrid | 0.648 [0.315, 0.864] | 0.683 [0.317, 1.000] |
| wrrf_dense2 | 0.648 [0.315, 0.864] | 0.818 [0.455, 1.000] |

## Paired differences, nDCG@10

| difference | all | lay | trap | other |
|---|---|---|---|---|
| headline - bm25 | +0.095 [+0.027, +0.162] | – | – | +0.095 [+0.027, +0.162] |
| dense - bm25 | +0.030 [-0.198, +0.223] | – | – | +0.030 [-0.198, +0.223] |
| prf_hybrid - headline | -0.054 [-0.119, -0.003] | – | – | -0.054 [-0.119, -0.003] |
| wrrf_dense2 - headline | -0.004 [-0.086, +0.059] | – | – | -0.004 [-0.086, +0.059] |

## Fusion dilution (H3a, descriptive)

Headline failures (nDCG@10 < 0.5 or first relevant below rank 3): 1; dense alone ranks the first relevant document higher in 1, BM25 alone in 0.

## Hub documents (H4)

- bm25: hub share 0.680 = share of the 25 wrong top-10 slots filled by the 17 most frequent wrong documents (of 336); most frequent: {'B-0099': 1, 'B-0106': 1, 'B-0015': 1, 'B-0062': 1, 'B-0056': 1, 'B-0110': 1, 'B-0049': 1, 'B-0026': 1, 'B-0063': 1, 'B-0120': 1}
- dense: hub share 1.000 = share of the 24 wrong top-10 slots filled by the 17 most frequent wrong documents (of 336); most frequent: {'B-0036': 3, 'B-0107': 2, 'B-0057': 2, 'B-0071': 2, 'B-0009': 2, 'B-0140': 2, 'B-0058': 1, 'B-0022': 1, 'B-0110': 1, 'B-0047': 1}
- Synthetic reference (v2 test, same definition, mean over random subsets of 10 queries): BM25 0.827, dense 0.798
