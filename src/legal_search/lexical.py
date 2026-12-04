"""Lexical baselines implemented directly with sparse linear algebra (no search library).

Term-frequency matrix  TF ∈ R^{n_chunks × |V|}  (scipy CSR).

BM25 (Robertson/Spärck Jones, Lucene-style idf):
    idf(t)   = ln(1 + (N - df_t + 0.5) / (df_t + 0.5))
    w(c, t)  = idf(t) · tf·(k1 + 1) / (tf + k1·(1 - b + b·|c|/avg|c|))
    score(q, c) = Σ_{t∈q} qtf(t) · w(c, t)       ⇒  S = Q_tf · Wᵀ

TF-IDF cosine:
    x(c, t) = (1 + ln tf) · (ln((1 + N)/(1 + df_t)) + 1),  rows L2-normalized
    score(q, c) = x̂_q · x̂_c                      ⇒  S = X̂_Q X̂ᵀ
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
from scipy import sparse

from legal_search.text import tokenize


class _Vocab:
    def __init__(self) -> None:
        self.index: dict[str, int] = {}

    def counts(self, docs_tokens: Sequence[list[str]], grow: bool) -> sparse.csr_matrix:
        rows, cols, vals = [], [], []
        for r, toks in enumerate(docs_tokens):
            local: dict[int, int] = {}
            for t in toks:
                j = self.index.get(t)
                if j is None:
                    if not grow:
                        continue
                    j = self.index[t] = len(self.index)
                local[j] = local.get(j, 0) + 1
            rows += [r] * len(local)
            cols += list(local)
            vals += list(local.values())
        shape = (len(docs_tokens), len(self.index))
        return sparse.csr_matrix((np.asarray(vals, np.float32), (rows, cols)), shape=shape)


class _LexicalBase:
    def __init__(self, fold_diacritics: bool = True, stem_prefix: int | None = 5,
                 stemmer: str | None = None) -> None:
        self.fold_diacritics = fold_diacritics
        self.stem_prefix = stem_prefix
        self.stemmer = stemmer
        self.vocab = _Vocab()

    def _tok(self, texts: Sequence[str]) -> list[list[str]]:
        return [tokenize(t, self.fold_diacritics, self.stem_prefix, stemmer=self.stemmer) for t in texts]


class BM25(_LexicalBase):
    """Okapi BM25 over chunks."""

    def __init__(self, k1: float = 1.2, b: float = 0.75, **tok: object) -> None:
        super().__init__(**tok)  # type: ignore[arg-type]
        self.k1, self.b = k1, b

    def fit(self, texts: Sequence[str]) -> "BM25":
        tf = self.vocab.counts(self._tok(texts), grow=True).tocsr()
        n = tf.shape[0]
        df = np.bincount(tf.indices, minlength=tf.shape[1])
        self.idf = np.log1p((n - df + 0.5) / (df + 0.5)).astype(np.float32)
        lengths = np.asarray(tf.sum(axis=1)).ravel()
        norm = self.k1 * (1 - self.b + self.b * lengths / max(lengths.mean(), 1e-9))
        w = tf.copy()
        row_of = np.repeat(np.arange(n), np.diff(tf.indptr))
        w.data = self.idf[w.indices] * w.data * (self.k1 + 1) / (w.data + norm[row_of])
        self.weights = w.tocsr()
        self.tf = tf
        return self

    def query_matrix(self, queries: Sequence[str]) -> sparse.csr_matrix:
        """Query term counts over the fitted vocabulary (unknown terms dropped)."""
        return self.vocab.counts(self._tok(queries), grow=False)

    def score_matrix(self, q: sparse.spmatrix) -> np.ndarray:
        """Scores for (possibly weighted) query vectors: S = Q · Wᵀ."""
        return np.asarray((q @ self.weights.T).todense(), dtype=np.float32)

    def scores(self, queries: Sequence[str]) -> np.ndarray:
        return self.score_matrix(self.query_matrix(queries))


class TfIdf(_LexicalBase):
    """TF-IDF with sublinear tf and cosine similarity."""

    def fit(self, texts: Sequence[str]) -> "TfIdf":
        tf = self.vocab.counts(self._tok(texts), grow=True)
        n = tf.shape[0]
        df = np.bincount(tf.indices, minlength=tf.shape[1])
        self.idf = (np.log((1 + n) / (1 + df)) + 1).astype(np.float32)
        self.matrix = self._weight(tf)
        return self

    def _weight(self, tf: sparse.csr_matrix) -> sparse.csr_matrix:
        x = tf.copy().astype(np.float32)
        x.data = (1 + np.log(x.data)) * self.idf[x.indices]
        norms = np.sqrt(np.asarray(x.multiply(x).sum(axis=1)).ravel())
        return sparse.diags(1 / np.maximum(norms, 1e-12)) @ x

    def scores(self, queries: Sequence[str]) -> np.ndarray:
        q = self._weight(self.vocab.counts(self._tok(queries), grow=False))
        return np.asarray((q @ self.matrix.T).todense(), dtype=np.float32)
