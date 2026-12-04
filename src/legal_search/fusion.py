"""Rank fusion for hybrid (lexical + dense) retrieval.

Reciprocal Rank Fusion (Cormack et al., 2009):
    RRF(d) = Σ_systems 1 / (k + rank_s(d)),   rank starting at 1; missing docs contribute 0.
"""

from __future__ import annotations

from typing import Sequence


def rrf(rankings: Sequence[Sequence[str]], k: int = 60, depth: int = 100) -> list[str]:
    """Fuse several ranked lists of doc ids into one."""
    score: dict[str, float] = {}
    for ranking in rankings:
        for r, d in enumerate(ranking, start=1):
            score[d] = score.get(d, 0.0) + 1.0 / (k + r)
    return sorted(score, key=lambda d: (-score[d], d))[:depth]
