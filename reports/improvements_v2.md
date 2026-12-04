# Cheap retrieval improvements – v2 (SYNTHETIC)

> Synthetic corpus; tested against the **unchanged pre-specified headline** (BM25 + e5-small, untuned RRF). Improvements are reported separately and do not replace the headline.

Protocol: within each family every variant is scored on dev and test; **bold** = the single variant selected by dev nDCG@10 of the resulting hybrid system; only that variant's test difference to the headline (paired bootstrap, 95% CI) is the family's result. Other rows are for context; differences inside the CIs should not be read as real. BM25 k1/b stay at the headline's dev-selected values (k1=0.9, b=0.4); dense = e5-small, fixed100 chunks.

Headline (reference): dev 0.784, test all 0.828 [0.776, 0.877] | none 0.950 [0.904, 0.979] | lexical_gap 0.698 [0.591, 0.803] | lexical_trap 0.756 [0.646, 0.857]

A hand-written lay→legal synonym lexicon was not tested: it would be written by the same author as the templates (circularity, `reports/circularity_v2.md`).

## A. BM25 stemming

System = hybrid with the variant plugged in.

| variant | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap |
|---|---|---|---|---|---|
| prefix5 (headline) | 0.784 | 0.828 [0.776, 0.877] | 0.950 [0.904, 0.979] | 0.698 [0.591, 0.803] | 0.756 [0.646, 0.857] |
| no stemming | 0.729 | 0.761 [0.697, 0.820] | 0.944 [0.895, 0.975] | 0.572 [0.439, 0.704] | 0.643 [0.532, 0.750] |
| prefix4 | 0.793 | 0.818 [0.761, 0.870] | 0.948 [0.903, 0.978] | 0.672 [0.550, 0.787] | 0.751 [0.641, 0.854] |
| **prefix6** | 0.802 | 0.812 [0.755, 0.864] | 0.948 [0.901, 0.978] | 0.675 [0.563, 0.786] | 0.720 [0.600, 0.830] |
| prefix7 | 0.775 | 0.803 [0.744, 0.857] | 0.949 [0.905, 0.978] | 0.656 [0.538, 0.777] | 0.706 [0.586, 0.814] |
| suffix-strip | 0.757 | 0.775 [0.710, 0.835] | 0.944 [0.895, 0.975] | 0.583 [0.449, 0.714] | 0.693 [0.575, 0.809] |
| suffix-strip + prefix6 | 0.782 | 0.797 [0.738, 0.852] | 0.947 [0.899, 0.978] | 0.641 [0.519, 0.759] | 0.703 [0.584, 0.819] |
| snowball | 0.748 | 0.788 [0.729, 0.844] | 0.947 [0.903, 0.975] | 0.582 [0.461, 0.706] | 0.742 [0.631, 0.847] |
| snowball + prefix6 | 0.772 | 0.801 [0.742, 0.855] | 0.949 [0.904, 0.977] | 0.610 [0.492, 0.730] | 0.760 [0.646, 0.865] |

BM25 alone with each stemming variant:

| variant | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap |
|---|---|---|---|---|---|
| prefix5 (headline) | 0.756 | 0.785 [0.717, 0.847] | 0.964 [0.919, 0.992] | 0.555 [0.420, 0.692] | 0.733 [0.598, 0.854] |
| no stemming | 0.652 | 0.684 [0.607, 0.757] | 0.957 [0.908, 0.987] | 0.423 [0.287, 0.568] | 0.482 [0.339, 0.630] |
| prefix4 | 0.784 | 0.789 [0.722, 0.852] | 0.960 [0.915, 0.988] | 0.590 [0.458, 0.720] | 0.709 [0.559, 0.855] |
| prefix6 | 0.775 | 0.773 [0.703, 0.837] | 0.963 [0.917, 0.990] | 0.600 [0.469, 0.730] | 0.621 [0.459, 0.773] |
| prefix7 | 0.693 | 0.767 [0.695, 0.833] | 0.961 [0.915, 0.989] | 0.581 [0.445, 0.721] | 0.626 [0.465, 0.782] |
| suffix-strip | 0.683 | 0.726 [0.650, 0.798] | 0.959 [0.912, 0.987] | 0.445 [0.304, 0.593] | 0.633 [0.475, 0.790] |
| suffix-strip + prefix6 | 0.749 | 0.770 [0.697, 0.835] | 0.961 [0.916, 0.988] | 0.561 [0.420, 0.702] | 0.665 [0.510, 0.816] |
| snowball | 0.694 | 0.737 [0.664, 0.808] | 0.957 [0.911, 0.987] | 0.431 [0.301, 0.565] | 0.703 [0.555, 0.845] |
| snowball + prefix6 | 0.764 | 0.764 [0.694, 0.831] | 0.965 [0.920, 0.991] | 0.474 [0.339, 0.618] | 0.749 [0.608, 0.878] |

## B. Query expansion (PRF)

System = hybrid with the variant plugged in.

| variant | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap |
|---|---|---|---|---|---|
| BM25-PRF docs=3 terms=10 λ=0.5 | 0.823 | 0.837 [0.779, 0.890] | 0.960 [0.915, 0.987] | 0.699 [0.574, 0.820] | 0.775 [0.649, 0.887] |
| BM25-PRF docs=3 terms=10 λ=0.7 | 0.820 | 0.829 [0.771, 0.881] | 0.953 [0.908, 0.982] | 0.691 [0.567, 0.813] | 0.762 [0.641, 0.870] |
| BM25-PRF docs=3 terms=20 λ=0.5 | 0.819 | 0.832 [0.773, 0.885] | 0.954 [0.907, 0.984] | 0.693 [0.566, 0.815] | 0.771 [0.645, 0.883] |
| BM25-PRF docs=3 terms=20 λ=0.7 | 0.817 | 0.835 [0.778, 0.886] | 0.954 [0.907, 0.983] | 0.705 [0.586, 0.822] | 0.768 [0.649, 0.875] |
| BM25-PRF docs=5 terms=10 λ=0.5 | 0.806 | 0.839 [0.780, 0.892] | 0.960 [0.915, 0.987] | 0.694 [0.568, 0.816] | 0.791 [0.663, 0.900] |
| BM25-PRF docs=5 terms=10 λ=0.7 | 0.805 | 0.835 [0.776, 0.888] | 0.959 [0.915, 0.986] | 0.689 [0.566, 0.812] | 0.781 [0.661, 0.887] |
| BM25-PRF docs=5 terms=20 λ=0.5 | 0.800 | 0.838 [0.779, 0.890] | 0.960 [0.916, 0.987] | 0.693 [0.567, 0.817] | 0.787 [0.660, 0.894] |
| BM25-PRF docs=5 terms=20 λ=0.7 | 0.805 | 0.836 [0.778, 0.887] | 0.955 [0.911, 0.982] | 0.696 [0.573, 0.816] | 0.782 [0.662, 0.888] |
| BM25-PRF docs=10 terms=10 λ=0.5 | 0.791 | 0.825 [0.765, 0.880] | 0.960 [0.916, 0.987] | 0.680 [0.552, 0.806] | 0.747 [0.613, 0.871] |
| BM25-PRF docs=10 terms=10 λ=0.7 | 0.784 | 0.826 [0.768, 0.879] | 0.956 [0.910, 0.984] | 0.688 [0.562, 0.811] | 0.750 [0.625, 0.866] |
| BM25-PRF docs=10 terms=20 λ=0.5 | 0.797 | 0.825 [0.764, 0.880] | 0.959 [0.914, 0.986] | 0.683 [0.550, 0.812] | 0.746 [0.614, 0.868] |
| BM25-PRF docs=10 terms=20 λ=0.7 | 0.794 | 0.826 [0.767, 0.879] | 0.955 [0.911, 0.983] | 0.692 [0.566, 0.815] | 0.745 [0.620, 0.863] |
| dense-PRF k=3 β=0.5 | 0.797 | 0.847 [0.795, 0.895] | 0.963 [0.918, 0.990] | 0.707 [0.599, 0.809] | 0.801 [0.687, 0.900] |
| dense-PRF k=3 β=1.0 | 0.792 | 0.842 [0.788, 0.891] | 0.961 [0.917, 0.988] | 0.698 [0.586, 0.805] | 0.795 [0.672, 0.903] |
| dense-PRF k=5 β=0.5 | 0.800 | 0.847 [0.795, 0.893] | 0.960 [0.915, 0.988] | 0.713 [0.613, 0.812] | 0.796 [0.678, 0.899] |
| dense-PRF k=5 β=1.0 | 0.797 | 0.844 [0.790, 0.892] | 0.962 [0.918, 0.990] | 0.699 [0.592, 0.805] | 0.799 [0.674, 0.907] |
| dense-PRF k=10 β=0.5 | 0.793 | 0.848 [0.797, 0.895] | 0.958 [0.913, 0.987] | 0.729 [0.628, 0.826] | 0.786 [0.667, 0.892] |
| dense-PRF k=10 β=1.0 | 0.792 | 0.852 [0.800, 0.898] | 0.960 [0.914, 0.988] | 0.734 [0.637, 0.827] | 0.794 [0.672, 0.899] |
| **both: [BM25-PRF docs=3 terms=10 λ=0.5] + [dense-PRF k=5 β=0.5]** | 0.834 | 0.860 [0.805, 0.909] | 0.967 [0.922, 0.992] | 0.744 [0.631, 0.852] | 0.798 [0.667, 0.910] |

## C. Cross-encoder reranking

System = hybrid with the variant plugged in.

| variant | dev nDCG@10 | test all | test none | test lexical_gap | test lexical_trap |
|---|---|---|---|---|---|
| rerank top10 ce-only | 0.775 | 0.823 [0.771, 0.871] | 0.949 [0.905, 0.978] | 0.705 [0.604, 0.804] | 0.724 [0.611, 0.831] |
| rerank top10 rrf(hybrid, ce) | 0.781 | 0.827 [0.775, 0.875] | 0.949 [0.904, 0.978] | 0.706 [0.603, 0.806] | 0.742 [0.629, 0.848] |
| rerank top20 ce-only | 0.758 | 0.803 [0.753, 0.850] | 0.932 [0.893, 0.962] | 0.726 [0.628, 0.819] | 0.644 [0.529, 0.755] |
| **rerank top20 rrf(hybrid, ce)** | 0.790 | 0.829 [0.778, 0.876] | 0.949 [0.907, 0.978] | 0.733 [0.633, 0.830] | 0.714 [0.592, 0.827] |

Cost: cross-encoder `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` (118M params, multilingual, trained on mMARCO – not on legal text) scores each candidate's best e5 chunk; ≈ 1333 ms per query for the top 20 on this CPU (i7-10750H), i.e. ~1–2 s added latency – usable for a demo, slow for interactive use.


## Summary: selected variant per family vs headline (test, paired difference)

| family: selected variant | all | none | lexical_gap | lexical_trap |
|---|---|---|---|---|
| A. BM25 stemming: prefix6 | -0.016 [-0.039, +0.007] | -0.001 [-0.008, +0.005] | -0.023 [-0.089, +0.039] | -0.037 [-0.084, +0.008] |
| B. Query expansion (PRF): both: [BM25-PRF docs=3 terms=10 λ=0.5] + [dense-PRF k=5 β=0.5] | +0.032 [+0.015, +0.049] | +0.017 [+0.007, +0.030] | +0.046 [+0.006, +0.086] | +0.042 [+0.000, +0.084] |
| C. Cross-encoder reranking: rerank top20 rrf(hybrid, ce) | +0.001 [-0.014, +0.016] | -0.000 [-0.011, +0.010] | +0.035 [-0.000, +0.071] | -0.042 [-0.080, -0.010] |

An interval that excludes 0 is a difference robust to query resampling on this synthetic set; it is still not evidence for real data.

## Interpretation (draft, synthetic only)

- **Stemming (H2): no gain.** The dev-selected variant (6-character prefix) is *below* the headline on
  test (−0.016 [−0.039, +0.007]); Snowball and the rule-based suffix stripper are worse than simple
  prefix truncation on dev. The 5-character prefix stays. Hub documents (P2) are not a stemming problem.
- **Pseudo-relevance feedback (H3): the only family with a test gain whose CI excludes 0**
  (+0.032 [+0.015, +0.049] overall; lay queries +0.046 [+0.006, +0.086]). Strong caveat: each
  synthetic issue has ~14–19 near-template documents, so the top 3–5 documents are very likely to be
  the right cluster and their vocabulary is exactly the cluster's template vocabulary. PRF is known to
  help much less (or hurt) when the top results are mixed, as they will be on real data. It was also
  selected among 18 + 1 variants on 48 dev queries. Treat it as a candidate for the real-data test,
  not as an improvement.
- **Cross-encoder reranking (H4): no overall gain, slower.** Fusing the reranker with the hybrid
  (top 20) gives +0.001 overall; lay queries +0.035 [−0.000, +0.071] but trap queries
  −0.042 [−0.080, −0.010]; pure reranking is worse. The model is a general-purpose mMARCO model,
  not trained on legal Turkish, and costs ≈ 1.3 s per query on this CPU. Not adopted.
- Only one of three families shows a CI that excludes 0, after many variants: this is consistent
  with a real but data-specific effect, and also with selection luck. Neither changes the headline.
