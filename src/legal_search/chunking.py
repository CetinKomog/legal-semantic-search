"""Chunking strategies: split documents into retrieval units.

  * whole     : one chunk per document (dense models then see only the first
                max_seq_length tokens - a deliberate baseline).
  * fixed     : sliding window of `size` words with `overlap` words of overlap.
  * paragraph : split on blank lines, merge consecutive paragraphs up to `max_words`,
                split over-long paragraphs with a sliding window.

Document scores are later obtained from chunk scores by max-pooling.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from legal_search.schema import Document
from legal_search.text import clean


@dataclass(frozen=True)
class Chunk:
    """A contiguous piece of one document."""

    chunk_id: str
    doc_id: str
    text: str
    position: int  # index of the chunk within its document


def _windows(words: list[str], size: int, overlap: int) -> list[list[str]]:
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    if len(words) <= size:
        return [words] if words else []
    step = size - overlap
    out = []
    for start in range(0, len(words), step):
        out.append(words[start : start + size])
        if start + size >= len(words):
            break
    return out


def whole_document(doc: Document) -> list[Chunk]:
    """The entire document as one chunk."""
    return [Chunk(f"{doc.doc_id}#0", doc.doc_id, clean(doc.text), 0)]


def fixed_window(doc: Document, size: int = 200, overlap: int = 50) -> list[Chunk]:
    """Sliding windows of `size` words with `overlap` words shared between neighbours."""
    words = clean(doc.text).split()
    return [Chunk(f"{doc.doc_id}#{i}", doc.doc_id, " ".join(w), i)
            for i, w in enumerate(_windows(words, size, overlap))]


def paragraph_chunks(doc: Document, max_words: int = 200, overlap: int = 30) -> list[Chunk]:
    """Paragraph-aware chunks: merge short paragraphs, window long ones."""
    paras = [p.split() for p in clean(doc.text).split("\n\n")]
    paras = [p for p in paras if p]
    pieces: list[list[str]] = []
    current: list[str] = []
    for p in paras:
        if len(p) > max_words:
            if current:
                pieces.append(current)
                current = []
            pieces.extend(_windows(p, max_words, overlap))
        elif len(current) + len(p) > max_words:
            pieces.append(current)
            current = list(p)
        else:
            current.extend(p)
    if current:
        pieces.append(current)
    return [Chunk(f"{doc.doc_id}#{i}", doc.doc_id, " ".join(w), i) for i, w in enumerate(pieces)]


def chunk_corpus(docs: Iterable[Document], strategy: str, **params: int) -> list[Chunk]:
    """Apply one strategy to all documents; chunks of a document stay contiguous."""
    fn = {"whole": whole_document, "fixed": fixed_window, "paragraph": paragraph_chunks}[strategy]
    chunks: list[Chunk] = []
    for d in docs:
        chunks.extend(fn(d, **params))
    return chunks
