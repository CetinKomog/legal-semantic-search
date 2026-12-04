# Per-query results – expert_queries__v2 (descriptive)

> **Corpus: SYNTHETIC.** One lawyer's grades on synthetic decisions; small n. No decisions are made here; see `expert_queries__v2.md` for the pre-registered summary.

Grade cells: 200 rows; graded 0: 162, 1: 9, 2: 27 (total graded 198); empty: 2 (counted as 0). Documents are shown by neutral codes only.

| query | rows | grade 2 | grade 1 | headline nDCG@10 / R@10 / MRR | bm25 nDCG@10 / R@10 / MRR | dense nDCG@10 / R@10 / MRR | prf_hybrid nDCG@10 / R@10 / MRR | wrrf_dense2 nDCG@10 / R@10 / MRR |
|---|---|---|---|---|---|---|---|---|
| exp-0001 | 11 | 11 | 0 | 1.00 / 0.91 / 1.00 | 1.00 / 0.91 / 1.00 | 1.00 / 0.91 / 1.00 | 1.00 / 0.91 / 1.00 | 1.00 / 0.91 / 1.00 |
| exp-0002 | 17 | 0 | 6 | 0.71 / 0.67 / 1.00 | 0.53 / 0.50 / 1.00 | 0.75 / 0.83 / 1.00 | 0.54 / 0.83 / 0.33 | 0.81 / 0.83 / 1.00 |
| exp-0003 | 27 | 0 | 0 | – | – | – | – | – |
| exp-0004 | 17 | 10 | 2 | 0.91 / 0.83 / 1.00 | 0.75 / 0.58 / 1.00 | 0.81 / 0.67 / 1.00 | 0.89 / 0.83 / 1.00 | 0.94 / 0.83 / 1.00 |
| exp-0005 | 31 | 0 | 0 | – | – | – | – | – |
| exp-0006 | 21 | 5 | 1 | 0.87 / 0.83 / 1.00 | 0.73 / 0.83 / 1.00 | 0.31 / 0.33 / 0.50 | 0.78 / 0.67 / 1.00 | 0.71 / 0.67 / 1.00 |
| exp-0007 | 25 | 0 | 0 | – | – | – | – | – |
| exp-0008 | 12 | 1 | 0 | 0.00 / 0.00 / 0.08 | 0.00 / 0.00 / 0.08 | 0.30 / 1.00 / 0.11 | 0.00 / 0.00 / 0.08 | 0.00 / 0.00 / 0.09 |
| exp-0009 | 21 | 0 | 0 | – | – | – | – | – |
| exp-0010 | 18 | 0 | 0 | – | – | – | – | – |

"–": no document graded ≥ 1, so the query is excluded from metrics (pre-registration §5).

## Which systems had the relevant documents in their top 10

**exp-0001**

- B-0004 (grade 2, synthetic issue miras_muvazaa): headline 4, bm25 5, dense 4, prf_hybrid 3, wrrf_dense2 4
- B-0025 (grade 2, synthetic issue miras_muvazaa): headline 7, bm25 6, dense 7, prf_hybrid 7, wrrf_dense2 7
- B-0029 (grade 2, synthetic issue miras_muvazaa): headline 8, bm25 7, dense 9, prf_hybrid 5, wrrf_dense2 8
- B-0037 (grade 2, synthetic issue miras_muvazaa): headline 10, bm25 9
- B-0055 (grade 2, synthetic issue miras_muvazaa): headline 9, dense 8, prf_hybrid 9, wrrf_dense2 9
- B-0066 (grade 2, synthetic issue miras_muvazaa): headline 5, bm25 4, dense 6, prf_hybrid 6, wrrf_dense2 5
- B-0072 (grade 2, synthetic issue miras_muvazaa): bm25 10, dense 10, prf_hybrid 8, wrrf_dense2 10
- B-0075 (grade 2, synthetic issue miras_muvazaa): headline 6, bm25 8, dense 5, prf_hybrid 10, wrrf_dense2 6
- B-0083 (grade 2, synthetic issue miras_muvazaa): headline 3, bm25 3, dense 2, prf_hybrid 4, wrrf_dense2 3
- B-0087 (grade 2, synthetic issue miras_muvazaa): headline 1, bm25 2, dense 1, prf_hybrid 2, wrrf_dense2 1
- B-0141 (grade 2, synthetic issue miras_muvazaa): headline 2, bm25 1, dense 3, prf_hybrid 1, wrrf_dense2 2

**exp-0002**

- B-0065 (grade 1, synthetic issue is_kidem): headline 2, bm25 4, dense 7, prf_hybrid 8, wrrf_dense2 2
- B-0076 (grade 1, synthetic issue is_fazlamesai): headline 7, dense 5, prf_hybrid 7, wrrf_dense2 4
- B-0081 (grade 1, synthetic issue is_kidem): headline 5, bm25 1, prf_hybrid 6, wrrf_dense2 9
- B-0086 (grade 1, synthetic issue is_kidem): headline 1, bm25 7, dense 1, prf_hybrid 3, wrrf_dense2 1
- B-0100 (grade 1, synthetic issue is_iseiade): dense 4, prf_hybrid 10, wrrf_dense2 8
- B-0121 (grade 1, synthetic issue is_fazlamesai): dense 8

**exp-0004**

- B-0013 (grade 2, synthetic issue trafik_bedensel): headline 4, bm25 4, dense 7, prf_hybrid 5, wrrf_dense2 4
- B-0018 (grade 2, synthetic issue trafik_bedensel): headline 5, bm25 3, prf_hybrid 7, wrrf_dense2 9
- B-0024 (grade 2, synthetic issue trafik_destek): bm25 7
- B-0031 (grade 2, synthetic issue trafik_bedensel): dense 5, prf_hybrid 8, wrrf_dense2 10
- B-0040 (grade 2, synthetic issue trafik_bedensel): headline 3, bm25 5, dense 3, prf_hybrid 3, wrrf_dense2 2
- B-0077 (grade 2, synthetic issue trafik_bedensel): headline 1, bm25 1, dense 2, prf_hybrid 1, wrrf_dense2 1
- B-0111 (grade 2, synthetic issue trafik_bedensel): headline 10, dense 1, prf_hybrid 6, wrrf_dense2 7
- B-0126 (grade 2, synthetic issue trafik_bedensel): headline 2, bm25 2, dense 6, prf_hybrid 2, wrrf_dense2 3
- B-0133 (grade 2, synthetic issue trafik_bedensel): headline 7, prf_hybrid 9, wrrf_dense2 8
- B-0139 (grade 2, synthetic issue trafik_bedensel): headline 6, dense 8, wrrf_dense2 6
- B-0052 (grade 1, synthetic issue trafik_bedensel): headline 9, bm25 6, prf_hybrid 10
- B-0108 (grade 1, synthetic issue trafik_bedensel): headline 8, dense 4, prf_hybrid 4, wrrf_dense2 5

**exp-0006**

- B-0008 (grade 2, synthetic issue tuketici_ayipli): headline 5, bm25 4, prf_hybrid 4, wrrf_dense2 6
- B-0045 (grade 2, synthetic issue tuketici_ayipli): headline 6, bm25 7, prf_hybrid 7, wrrf_dense2 7
- B-0105 (grade 2, synthetic issue tuketici_ayipli): headline 10
- B-0135 (grade 2, synthetic issue tuketici_ayipli): headline 2, bm25 1, dense 7, prf_hybrid 2, wrrf_dense2 3
- B-0136 (grade 2, synthetic issue tuketici_ayipli): headline 1, bm25 5, dense 2, prf_hybrid 1, wrrf_dense2 1
- B-0123 (grade 1, synthetic issue tuketici_ayipli): bm25 9

**exp-0008**

- B-0039 (grade 2, synthetic issue trafik_arac): dense 9

## Synthetic issues of the pooled documents (counts per query)

- exp-0001: miras_muvazaa 11
- exp-0002: is_kidem 11, is_fazlamesai 4, is_iseiade 2
- exp-0003: icra_itirazin_iptali 10, aile_bosanma 6, icra_haczedilmezlik 2, icra_menfi_tespit 2, aile_velayet 2, is_kidem 1, is_fazlamesai 1, tuketici_ayipli 1, tuketici_cayma 1, trafik_bedensel 1
- exp-0004: trafik_bedensel 11, trafik_destek 4, trafik_arac 2
- exp-0005: ceza_dolandiricilik 8, miras_red 8, aile_velayet 4, icra_menfi_tespit 3, miras_muvazaa 2, tuketici_cayma 2, tuketici_kredi 1, ceza_tutukluluk 1, is_kidem 1, icra_itirazin_iptali 1
- exp-0006: tuketici_ayipli 11, trafik_arac 6, trafik_bedensel 1, ceza_tutukluluk 1, tuketici_cayma 1, kira_tespit 1
- exp-0007: icra_itirazin_iptali 10, trafik_destek 8, is_kidem 3, trafik_bedensel 1, is_iseiade 1, trafik_arac 1, aile_nafaka 1
- exp-0008: trafik_arac 12
- exp-0009: aile_bosanma 10, ceza_dolandiricilik 5, icra_menfi_tespit 2, aile_velayet 2, aile_nafaka 1, miras_tenkis 1
- exp-0010: is_iseiade 7, is_kidem 7, icra_itirazin_iptali 3, is_fazlamesai 1
