"""Brute-force vector index with NumPy: normalization, matrix product, top-k selection.

For L2-normalized rows, cosine similarity is a plain inner product:
    cos(q, d) = q·d / (|q| |d|) = q̂·d̂,   so   S = Q̂ D̂ᵀ   (n_queries × n_vectors).
Top-k per row uses argpartition (O(n)) followed by sorting only the k candidates.
"""

from __future__ import annotations

import numpy as np


def l2_normalize(x: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Row-wise L2 normalization (zero rows stay zero)."""
    x = np.asarray(x, dtype=np.float32)
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.maximum(norms, eps)


def cosine_similarity(q: np.ndarray, d: np.ndarray) -> np.ndarray:
    """Cosine similarity matrix between rows of q and rows of d."""
    return l2_normalize(q) @ l2_normalize(d).T


def top_k(scores: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Indices and values of the k largest entries per row, sorted descending.

    Ties are broken by lower index first (stable), which keeps results reproducible.
    """
    scores = np.atleast_2d(scores)
    n = scores.shape[1]
    k = min(k, n)
    if k == n:
        idx = np.argsort(-scores, axis=1, kind="stable")
    else:
        part = np.argpartition(-scores, k - 1, axis=1)[:, :k]
        part.sort(axis=1)  # index order so the stable sort below breaks ties by index
        vals = np.take_along_axis(scores, part, axis=1)
        order = np.argsort(-vals, axis=1, kind="stable")
        idx = np.take_along_axis(part, order, axis=1)
    return idx, np.take_along_axis(scores, idx, axis=1)


class NumpyIndex:
    """Exact cosine-similarity index over a dense matrix of vectors."""

    def __init__(self, vectors: np.ndarray) -> None:
        self.vectors = l2_normalize(vectors)

    def __len__(self) -> int:
        return self.vectors.shape[0]

    def scores(self, queries: np.ndarray, batch_size: int = 1024) -> np.ndarray:
        """Full similarity matrix S = Q̂ D̂ᵀ, computed in query batches."""
        q = l2_normalize(np.atleast_2d(queries))
        out = np.empty((q.shape[0], len(self)), dtype=np.float32)
        for s in range(0, q.shape[0], batch_size):
            out[s : s + batch_size] = q[s : s + batch_size] @ self.vectors.T
        return out

    def search(self, queries: np.ndarray, k: int = 10) -> tuple[np.ndarray, np.ndarray]:
        """(indices, scores) of the k nearest vectors for each query."""
        return top_k(self.scores(queries), k)
