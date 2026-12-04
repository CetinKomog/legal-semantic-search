"""Search engine facade used by the CLI (and later the web UI).

Hybrid by default: BM25 over whole documents + dense (e5-small) over paragraph chunks,
fused with RRF. For every hit it returns the best-matching chunk (highest dense score
within the document) so the UI can show *why* the document was retrieved.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from legal_search.chunking import Chunk, chunk_corpus
from legal_search.embedding import MODELS, Encoder
from legal_search.fusion import rrf
from legal_search.index import NumpyIndex
from legal_search.lexical import BM25
from legal_search.retrieval import doc_segments, max_pool
from legal_search.schema import Document, load_documents
from legal_search.text import tokenize

_WORD_RE = re.compile(r"\w+", re.UNICODE)
# Highlighting only (retrieval is unaffected): common Turkish function words, F5-stemmed, folded.
_STOP = {w[:5] for w in tokenize(
    "ve ile ama fakat bir bu şu o diye için gibi daha çok az de da mi mı mu mü başka olan olarak kadar "
    "sonra önce her hiç ben sen biz siz onlar benim beni bana bizim sizin ne nasıl neden kim hangi "
    "var yok değil ise eğer veya hem ya", stem_prefix=None)}


@dataclass
class Hit:
    """One search result."""

    rank: int
    doc: Document
    score: float
    best_chunk: Chunk
    chunk_score: float


def highlight_spans(text: str, query: str, stem_prefix: int = 5) -> list[tuple[int, int]]:
    """Character spans of words in `text` that match a query word (same F5 stem, diacritics folded)."""
    q_stems = {t for t in tokenize(query, stem_prefix=stem_prefix) if len(t) >= 3 and t not in _STOP}
    spans = []
    for m in _WORD_RE.finditer(text):
        toks = tokenize(m.group(0), stem_prefix=stem_prefix)
        if toks and toks[0] in q_stems:
            spans.append((m.start(), m.end()))
    return spans


def snippet(text: str, spans: list[tuple[int, int]], max_chars: int = 420) -> tuple[str, list[tuple[int, int]]]:
    """A window of `text` around the densest cluster of highlights, with spans re-based."""
    if len(text) <= max_chars:
        return text, spans
    if spans:
        centers = np.array([(a + b) / 2 for a, b in spans])
        counts = [(np.abs(centers - c) < max_chars / 2).sum() for c in centers]
        center = centers[int(np.argmax(counts))]
    else:
        center = max_chars / 2
    start = int(max(0, min(len(text) - max_chars, center - max_chars / 2)))
    start = text.rfind(" ", 0, start) + 1 if start > 0 else 0
    end = min(len(text), start + max_chars)
    end = text.find(" ", end) if text.find(" ", end) != -1 else len(text)
    piece = text[start:end]
    new_spans = [(a - start, b - start) for a, b in spans if a >= start and b <= end]
    return ("… " if start > 0 else "") + piece + (" …" if end < len(text) else ""), \
        [(a + (2 if start > 0 else 0), b + (2 if start > 0 else 0)) for a, b in new_spans]


class SearchEngine:
    """Loads a corpus once and answers queries with BM25, dense or hybrid retrieval."""

    def __init__(self, corpus_path: Path, model_key: str = "e5-small",
                 bm25_params: dict | None = None, rrf_k: int = 60) -> None:
        self.docs = load_documents(corpus_path)
        self.by_id = {d.doc_id: d for d in self.docs}
        self.chunks = chunk_corpus(self.docs, "paragraph", max_words=200, overlap=30)
        self.doc_ids, self.starts = doc_segments(self.chunks)
        self.encoder = Encoder(MODELS[model_key])
        self.index = NumpyIndex(self.encoder.encode_passages([c.text for c in self.chunks]))
        self.bm25 = BM25(**(bm25_params or {"k1": 1.2, "b": 0.4, "stem_prefix": 5}))
        self.bm25.fit([d.text for d in self.docs])
        self.rrf_k = rrf_k

    def search(self, query: str, k: int = 5, mode: str = "hybrid",
               doc_filter: Callable[[Document], bool] | None = None) -> list[Hit]:
        """Top-k documents for one query. mode: 'hybrid' | 'dense' | 'bm25'.

        doc_filter (optional) keeps only documents for which it returns True. Ranking is done over the
        whole corpus first and filtered afterwards, so a document's rank among the survivors is the same
        as without the filter. Without a filter the behaviour is exactly the unfiltered top-100 fusion.
        """
        depth = 100 if doc_filter is None else len(self.docs)
        chunk_scores = self.index.scores(self.encoder.encode_queries([query]))[0]
        dense_doc = max_pool(chunk_scores[None, :], self.starts)[0]
        bm25_doc = self.bm25.scores([query])[0]
        dense_rank = [self.doc_ids[i] for i in np.argsort(-dense_doc, kind="stable")[:depth]]
        bm25_rank = [self.docs[i].doc_id for i in np.argsort(-bm25_doc, kind="stable")[:depth]]
        if mode == "dense":
            ranked, score_of = dense_rank, dict(zip(self.doc_ids, dense_doc.tolist()))
        elif mode == "bm25":
            ranked, score_of = bm25_rank, {d.doc_id: float(s) for d, s in zip(self.docs, bm25_doc)}
        else:
            ranked = rrf([bm25_rank, dense_rank], k=self.rrf_k, depth=depth)
        if doc_filter is not None:
            ranked = [d for d in ranked if doc_filter(self.by_id[d])]
        if mode == "hybrid":
            score_of = {d: sum(1 / (self.rrf_k + r.index(d) + 1) for r in (bm25_rank, dense_rank) if d in r)
                        for d in ranked[:k]}
        hits = []
        pos = {d: i for i, d in enumerate(self.doc_ids)}
        for rank, doc_id in enumerate(ranked[:k], start=1):
            i = pos[doc_id]
            lo = self.starts[i]
            hi = self.starts[i + 1] if i + 1 < len(self.starts) else len(self.chunks)
            j = lo + int(np.argmax(chunk_scores[lo:hi]))
            hits.append(Hit(rank, self.by_id[doc_id], float(score_of[doc_id]), self.chunks[j], float(chunk_scores[j])))
        return hits
