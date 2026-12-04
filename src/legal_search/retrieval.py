"""Retrievers: chunk-level scoring followed by chunk→document max-pooling.

    score(q, doc) = max_{c ∈ chunks(doc)} score(q, c)

All retrievers expose `fit(chunks)` and `chunk_scores(queries) -> (n_q × n_chunks)`;
`rank_documents` turns chunk scores into ranked document id lists.
"""

from __future__ import annotations

import time
from typing import Protocol, Sequence

import numpy as np

from legal_search.chunking import Chunk
from legal_search.embedding import Encoder
from legal_search.index import NumpyIndex, top_k
from legal_search.lexical import BM25, TfIdf


class Retriever(Protocol):
    def fit(self, chunks: Sequence[Chunk]) -> "Retriever": ...
    def chunk_scores(self, queries: Sequence[str]) -> np.ndarray: ...


class LexicalRetriever:
    """Wraps BM25 or TF-IDF."""

    def __init__(self, model: BM25 | TfIdf) -> None:
        self.model = model

    def fit(self, chunks: Sequence[Chunk]) -> "LexicalRetriever":
        self.model.fit([c.text for c in chunks])
        return self

    def chunk_scores(self, queries: Sequence[str]) -> np.ndarray:
        return self.model.scores(queries)


class DenseRetriever:
    """Embeds chunks once, then exact cosine search with the NumPy index."""

    def __init__(self, encoder: Encoder) -> None:
        self.encoder = encoder
        self.last_query_seconds: float = 0.0
        self.last_search_seconds: float = 0.0

    def fit(self, chunks: Sequence[Chunk]) -> "DenseRetriever":
        self.index = NumpyIndex(self.encoder.encode_passages([c.text for c in chunks]))
        return self

    def chunk_scores(self, queries: Sequence[str]) -> np.ndarray:
        t0 = time.perf_counter()
        q = self.encoder.encode_queries(queries)
        t1 = time.perf_counter()
        s = self.index.scores(q)
        self.last_query_seconds, self.last_search_seconds = t1 - t0, time.perf_counter() - t1
        return s


def doc_segments(chunks: Sequence[Chunk]) -> tuple[list[str], np.ndarray]:
    """Distinct doc ids in chunk order and the start offset of each doc's chunk run."""
    doc_ids: list[str] = []
    starts: list[int] = []
    for i, c in enumerate(chunks):
        if not doc_ids or c.doc_id != doc_ids[-1]:
            doc_ids.append(c.doc_id)
            starts.append(i)
    if len(set(doc_ids)) != len(doc_ids):
        raise ValueError("chunks of a document must be contiguous")
    return doc_ids, np.asarray(starts)


def max_pool(chunk_scores: np.ndarray, starts: np.ndarray) -> np.ndarray:
    """(n_q × n_chunks) → (n_q × n_docs) by taking the max over each doc's chunks."""
    return np.maximum.reduceat(chunk_scores, starts, axis=1)


def rank_documents(chunk_scores: np.ndarray, chunks: Sequence[Chunk], k: int = 100) -> list[list[str]]:
    """Ranked document ids (best first) for every query row."""
    doc_ids, starts = doc_segments(chunks)
    idx, _ = top_k(max_pool(chunk_scores, starts), k)
    return [[doc_ids[j] for j in row] for row in idx]


def doc_score_matrix(chunk_scores: np.ndarray, chunks: Sequence[Chunk]) -> tuple[list[str], np.ndarray]:
    """Document ids and the pooled (n_q × n_docs) score matrix (used for hybrid fusion)."""
    doc_ids, starts = doc_segments(chunks)
    return doc_ids, max_pool(chunk_scores, starts)
