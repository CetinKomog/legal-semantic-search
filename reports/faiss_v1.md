# FAISS vs NumPy brute force (step 4a)

## 1. Identical rankings (real embeddings)

e5-small embeddings of 2104 paragraph chunks (v1 corpus), 116 queries, top-100.

| check | result |
|---|---|
| chunk top-100: identical order | 108 / 116 queries |
| chunk top-100: identical set | 116 / 116 queries |
| max absolute score difference | 5.36e-07 |
| document rankings identical (top-100) | 108 / 116 queries |
| mean nDCG@10 NumPy / FAISS | 0.7577 / 0.7577 |

Any order differences come from float32 summation order on near-ties (score differences ~1e-7).

Latency at this corpus size (ms per query, top-10):

| | single query | batch of all queries |
|---|---|---|
| NumPy | 0.238 | 0.0563 |
| FAISS IndexFlatIP | 0.247 | 0.0364 |

## 2. Scaling (structured synthetic vectors)

Corpus vectors: real e5-small chunk embeddings (pool of 19,329 distinct vectors) sampled with replacement, plus Gaussian jitter (σ = 0.01 per dimension), re-normalized. Queries: 100 real e5-small query embeddings. This keeps the cluster structure of real embeddings, but near-duplicates make neighbourhoods denser than in a real corpus of that size, so absolute recall numbers are indicative only.

**Run status:** measured on an otherwise idle machine; the run was stopped by the system for low memory while building N = 500,000, so only N ≤ 100,000 is reported. (An earlier run used random vectors and overlapped with other jobs; it has been discarded.)

![latency vs N](figures/faiss_scaling_v1.png)

| N | NumPy ms/q | FAISS Flat ms/q | HNSW ef=32 ms/q (R@10) | HNSW ef=256 ms/q (R@10) | IVF fast ms/q (R@10) | IVF accurate ms/q (R@10) |
|---|---|---|---|---|---|---|
| 2,000 | 0.044 | 0.029 | 0.007 (0.945) | 0.042 (0.999) | 0.005 (0.703) | 0.011 (0.946) |
| 10,000 | 0.127 | 0.133 | 0.014 (0.909) | 0.070 (0.999) | 0.010 (0.898) | 0.049 (0.989) |
| 100,000 | 2.121 | 3.182 | 0.051 (0.785) | 0.205 (0.968) | 0.277 (0.969) | 2.224 (0.999) |

Median of 3 timed runs after warm-up, batch of 100 queries, 12 threads (i7-10750H). HNSW: M=32, efConstruction=80. IVF: nlist=4·√N; fast nprobe=nlist/32, accurate nprobe=nlist/4. Exact methods have recall 1 by definition.
