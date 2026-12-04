# Discussion (draft)

> Scope: everything below is measured on **synthetic** decisions generated from templates
> (v1: 116 queries, v2: 158 queries, 336 documents each). It describes how retrieval methods behave
> on controlled phenomena. It is not evidence about real Yargıtay decisions or real users.
>
> **v1 and v2 are not independent.** v2 contains all 116 v1 queries (with the same dev/test
> assignment) plus 42 new hard-case queries, and both corpora come from the same generator and
> templates. v2 is a larger replication; agreement between v1 and v2 shows stability as the query
> set grows, not an independent confirmation. Roughly half of the v2 test queries in each hard-case
> group are v1 test queries.
>
> **Headline system.** The hybrid quoted throughout is fixed in advance: RRF (k = 60, untuned) of
> BM25 and e5-small, each with its dev-selected configuration. Variants chosen by dev score (other
> dense members, tuned fusion) appear only in the ablation tables.

## What the numbers show

**1. Hybrid retrieval is the most robust choice; neither component alone is.**
The headline hybrid (BM25 + e5-small, untuned RRF) has the highest overall test nDCG@10 on both
query sets: v1 0.839 [0.778, 0.895], v2 0.828 [0.777, 0.874]. The advantage over BM25 is
concentrated in one group (see 2); on standard queries fusion is slightly worse. Paired difference
overall: +0.034 [−0.001, +0.074] (v1), +0.043 [+0.012, +0.076] (v2). Ablation only: on v2, fusing
BM25 with the dev-best dense model (Turkish BERT-NLI) instead gives a similar 0.827.

**2. The clearest effect is on paraphrased (lay-language) queries.**
When the query avoids the legal vocabulary of the relevant decisions (`lexical_gap`), BM25 drops to
0.43 (v1) / 0.56 (v2) nDCG@10. The headline hybrid improves this by +0.229 [+0.118, +0.351] (v1, n=17)
and +0.143 [+0.066, +0.230] (v2, n=34, of which 17 are the v1 test queries). The intervals exclude
zero in both; because v2 reuses v1's queries this is one finding observed on a larger set, not two
independent ones. The size of the gain is uncertain, and the lay-language queries were written by
the same author/generator as the documents, so they are not independent of them (see "Limits",
circularity).

**3. On standard queries, lexical methods are already near the ceiling – on this data.**
BM25 reaches 0.96 nDCG@10 on `none` queries. This is largely an artifact: queries and documents are
generated from the same templates and share vocabulary. Every dense model is lower here (e5-small
0.86–0.90, Turkish BERT 0.81 on v2), and fusion costs a small but consistent amount relative to BM25
(headline hybrid − BM25: −0.017 [−0.031, −0.003] on v1, −0.015 [−0.027, −0.003] on v2).

**4. "Same words, different topic" traps are not solved by any method tested.**
On `lexical_trap` queries no system is reliably better than BM25 (hybrid − BM25: v1 −0.020 [−0.12, +0.09],
v2 +0.024 [−0.04, +0.09]). Dense models do place fewer trap documents in the top 10 (v2 Trap@10:
dense 0.12–0.16 vs BM25 0.22), but this does not translate into better ranking of the relevant documents. With 25
test queries from 10 trap pairs, a moderate effect could still be missed.

**5. No reliable winner among the 512-token models; bigger did not help here.**
Test nDCG@10, v1 / v2: e5-small 0.743 / 0.757, e5-base (278M params) 0.735 / 0.736, Turkish BERT-NLI
0.710 / 0.718, MiniLM-L12 0.582 / 0.542. The ordering of the first three is not stable: on v2 *dev*
Turkish BERT was best (0.717 vs 0.705 / 0.678), on v2 *test* e5-small was. Their CIs overlap; this data
cannot rank them. MiniLM-L12 is clearly worst, plausibly because it reads only 128 tokens (consistent
with it preferring the smallest chunks). On v2, e5-base and Turkish BERT were only run with two
chunkings (compute budget). These results do not show that larger or Turkish-specific models are
useless, only that on this data neither size nor language specialization is the bottleneck.

**6. Chunking matters a lot for dense retrieval and hurts lexical retrieval.**
Embedding whole documents (truncated at 512 tokens) loses most of the document: e5-small whole-document
test nDCG@10 is 0.62 vs 0.74–0.77 with chunking (v1). Fixed 100/200-word windows and paragraph-aware
chunks perform similarly (differences within CIs). BM25 and TF-IDF are best on whole documents
(0.805 vs 0.77–0.79 chunked); a plausible explanation (not tested) is that chunking fragments term
statistics while BM25 length normalization already copes with long documents.

**7. Fusion method and parameters are second-order.**
RRF is insensitive to its constant (k = 30–100 give 0.833–0.839 on v1). Linear score fusion can match
it with a tuned weight, but choosing among 33 hybrid variants on 35–48 dev queries overfits: on v2 the
dev-best variant (linear BM25+MiniLM, α=0.6) scores 0.811 on test, below the untuned headline RRF
(0.828); on v1 the dev-best (linear BM25+e5-small, α=0.7) scores 0.829 vs 0.839. This is why the
headline is a pre-specified, untuned RRF.

**8. Exact search is not a bottleneck at this scale.**
NumPy brute force and FAISS IndexFlatIP return the same top-100 sets for all 116 queries with identical
metrics; order differs for 8 queries, only between items whose scores agree to 5e-7. At ~2,000 chunks a
search takes well under 1 ms either way (matrix product + top-k ≈ 0.6 ms per query in batch); query
*encoding* dominates latency (≈ 7 ms per query for e5-small, ≈ 24 ms for e5-base, batched on CPU).
On structured synthetic vectors up to N = 100,000, exact search stays at 2–3 ms per query (NumPy 2.1,
FAISS Flat 3.2 in this setup – FAISS Flat was not faster than NumPy here), still below encoding time;
HNSW (efSearch = 256) answers in 0.2 ms at recall@10 = 0.97. Approximate indexes are therefore a
scaling option, not a current need (`reports/faiss_v1.md`; the N = 500,000 run was stopped for low memory).

## Limits of the synthetic data

- **Vocabulary leakage.** Templates share phrases between queries and documents. This inflates lexical
  scores on standard queries and makes the dense-vs-lexical comparison look worse for dense methods
  than it may be on real data.
- **Circularity of the lay-language queries.** The `lexical_gap` queries were written by the same
  generator/author as the documents. The generator only forbids each issue's hand-picked legal
  `key_terms`; other distinctive words still leak. In v2, 71 % of lexical_gap queries (35/49) contain
  at least one stem that occurs in ≥ 50 % of their relevant documents and ≤ 5 % of the others (e.g.
  `bisiklet`, `emekli`, `noter`; `reports/circularity_v2.md`). Only about a third (0.34) of a lay
  query's content stems occur in any relevant document at all, so the gap is real, but the remaining
  cues help both BM25 and the dense models. The deeper problem cannot be measured by word counts: the
  same author decided which facts a lay query mentions and which facts the matching documents contain,
  so the lay queries "know" the documents. The lexical_gap result (point 2) is therefore an upper-bound
  style estimate on author-written queries; it has to be re-measured on independently written queries
  (`docs/query_writing_guide.md`).
- **Low diversity.** 24 issues with 1–3 template variants each; real decisions differ in style, length,
  structure and reasoning far more. Models may be learning to match templates, not legal meaning.
- **Relevance by construction.** "Relevant" means "generated from the same latent issue". Real
  relevance is graded by lawyers, depends on the facts, and is often disputed.
- **Small, correlated query sets.** Queries per issue and per trap pair are not independent; bootstrap
  CIs over queries are therefore, if anything, too narrow.
- **Clean metadata.** Every document has a correct domain and issue label; real collections do not.
- **Many comparisons.** Ablations compare dozens of variants; single differences inside the CIs should
  not be reported as findings.

## What real data would likely change

- Standard-query scores for BM25 should drop substantially (no shared templates), so the relative value
  of dense retrieval will probably increase – but this has to be measured, not assumed.
- Documents are longer and more heterogeneous; chunking and pooling choices (max vs. aggregated chunk
  scores, section-aware chunking) will matter more.
- Real queries from practitioners mix citations, facts and doctrine; the query-type groups used here
  are a simplification. The expert query format (`docs/query_format.md`) exists to measure this.
- Relevance judgments will be needed (pooling the top results of several systems and having a lawyer
  grade them); issue-level labels will not exist.
- Personal data in decisions must be anonymized (KVKK) before indexing.
- Domain adaptation (fine-tuning an embedding model on Turkish legal text) becomes possible and is the
  most likely way to improve dense retrieval; it is out of scope for the synthetic phase.

## Not attempted

Outcome prediction is not attempted: outcomes in the synthetic corpus are random by design, and a model
trained on them would learn nothing meaningful. It remains future work for real data.
