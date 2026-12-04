"""Tests for similarity, top-k, chunking, lexical scoring, prefixes and max-pooling."""

import numpy as np
import pytest

from legal_search.chunking import chunk_corpus, fixed_window, paragraph_chunks, whole_document
from legal_search.embedding import Encoder, ModelSpec
from legal_search.index import NumpyIndex, cosine_similarity, l2_normalize, top_k
from legal_search.lexical import BM25, TfIdf
from legal_search.retrieval import DenseRetriever, LexicalRetriever, max_pool, rank_documents
from legal_search.schema import Document
from legal_search.text import clean, tokenize


def _doc(doc_id: str, text: str) -> Document:
    return Document(doc_id=doc_id, text=text, domain="is", primary_issue=None)


# ---------------------------------------------------------------- similarity


def test_l2_normalize_and_cosine() -> None:
    x = np.array([[3.0, 4.0], [0.0, 0.0]])
    n = l2_normalize(x)
    assert np.allclose(n[0], [0.6, 0.8]) and np.allclose(n[1], 0)
    q, d = np.array([[1.0, 0.0]]), np.array([[2.0, 0.0], [0.0, 5.0], [1.0, 1.0]])
    assert np.allclose(cosine_similarity(q, d), [[1.0, 0.0, 1 / np.sqrt(2)]], atol=1e-6)


def test_cosine_is_scale_invariant() -> None:
    rng = np.random.default_rng(0)
    q, d = rng.normal(size=(3, 8)), rng.normal(size=(10, 8))
    assert np.allclose(cosine_similarity(q, d), cosine_similarity(5 * q, 0.1 * d), atol=1e-6)


# --------------------------------------------------------------------- top-k


def test_top_k_matches_full_sort() -> None:
    rng = np.random.default_rng(1)
    s = rng.normal(size=(4, 1000)).astype(np.float32)
    idx, vals = top_k(s, 10)
    ref = np.argsort(-s, axis=1)[:, :10]
    assert np.array_equal(idx, ref)
    assert np.all(np.diff(vals, axis=1) <= 0)


def test_top_k_ties_and_k_larger_than_n() -> None:
    s = np.array([[1.0, 2.0, 2.0, 0.5]])
    idx, _ = top_k(s, 2)
    assert idx.tolist() == [[1, 2]]
    idx, _ = top_k(s, 10)
    assert idx.tolist() == [[1, 2, 0, 3]]


def test_numpy_index_finds_itself() -> None:
    rng = np.random.default_rng(2)
    v = rng.normal(size=(50, 16))
    idx, sc = NumpyIndex(v).search(v[[7, 21]], k=1)
    assert idx.ravel().tolist() == [7, 21] and np.allclose(sc, 1, atol=1e-5)


# ------------------------------------------------------------------ chunking


def test_fixed_window_covers_all_words_with_overlap() -> None:
    words = [f"w{i}" for i in range(23)]
    chunks = fixed_window(_doc("d", " ".join(words)), size=10, overlap=3)
    assert [c.text.split()[0] for c in chunks] == ["w0", "w7", "w14"]
    assert chunks[-1].text.split()[-1] == "w22"
    assert set(" ".join(c.text for c in chunks).split()) == set(words)
    assert all(len(c.text.split()) <= 10 for c in chunks)


def test_fixed_window_short_doc_and_invalid_params() -> None:
    assert len(fixed_window(_doc("d", "a b c"), size=10, overlap=2)) == 1
    with pytest.raises(ValueError):
        fixed_window(_doc("d", "a b c"), size=5, overlap=5)


def test_paragraph_chunks_merge_and_split() -> None:
    text = "a b c\n\nd e\n\n" + " ".join(f"x{i}" for i in range(25)) + "\n\nf g"
    chunks = paragraph_chunks(_doc("d", text), max_words=10, overlap=2)
    sizes = [len(c.text.split()) for c in chunks]
    assert chunks[0].text == "a b c d e"
    assert max(sizes) <= 10 and chunks[-1].text.endswith("f g")
    assert all(c.doc_id == "d" for c in chunks)


def test_chunk_corpus_keeps_docs_contiguous_and_ids_unique() -> None:
    docs = [_doc("d1", "a " * 30), _doc("d2", "b " * 5)]
    chunks = chunk_corpus(docs, "fixed", size=10, overlap=0)
    assert [c.doc_id for c in chunks] == ["d1", "d1", "d1", "d2"]
    assert len({c.chunk_id for c in chunks}) == len(chunks)
    assert len(whole_document(docs[0])) == 1


def test_clean_undoes_hyphenation() -> None:
    assert clean("tazmi-\nnatı  ve") == "tazminatı ve"


# ------------------------------------------------------------------- lexical


def test_tokenize_turkish() -> None:
    assert tokenize("KİRACININ Tahliyesi", stem_prefix=None) == ["kiracinin", "tahliyesi"]
    assert tokenize("Kiracının tahliyesi", stem_prefix=5) == ["kirac", "tahli"]
    assert tokenize("Kiracının", fold_diacritics=False, stem_prefix=None) == ["kiracının"]


def test_bm25_hand_computed() -> None:
    texts = ["kira kira tahliye", "nafaka", "kira nafaka nafaka nafaka"]
    bm = BM25(k1=1.2, b=0.75, stem_prefix=None).fit(texts)
    s = bm.scores(["kira"])[0]
    n, df = 3, 2
    idf = np.log1p((n - df + 0.5) / (df + 0.5))
    avg = (3 + 1 + 4) / 3
    exp0 = idf * 2 * 2.2 / (2 + 1.2 * (1 - 0.75 + 0.75 * 3 / avg))
    exp2 = idf * 1 * 2.2 / (1 + 1.2 * (1 - 0.75 + 0.75 * 4 / avg))
    assert s == pytest.approx([exp0, 0.0, exp2], rel=1e-5)


def test_tfidf_is_cosine_and_ignores_unknown_terms() -> None:
    tf = TfIdf(stem_prefix=None).fit(["kira tahliye", "nafaka boşanma"])
    s = tf.scores(["kira tahliye", "bilinmeyen"])
    assert s[0, 0] == pytest.approx(1.0, abs=1e-5) and s[0, 1] == 0
    assert np.all(s[1] == 0)


# ------------------------------------------------------------- dense + pooling


class _FakeModel:
    """Records inputs; embeds by bag of characters 'a'/'b' so results are predictable."""

    def __init__(self) -> None:
        self.seen: list[str] = []

    def encode(self, sentences, batch_size, normalize_embeddings, show_progress_bar, convert_to_numpy):
        self.seen.extend(sentences)
        v = np.array([[s.count("a") + 1e-3, s.count("b") + 1e-3] for s in sentences], dtype=np.float32)
        return l2_normalize(v)


def test_encoder_applies_prefixes() -> None:
    fake = _FakeModel()
    enc = Encoder(ModelSpec("t", "t", "query: ", "passage: "), model=fake, cache_dir=None)
    enc.encode_queries(["q1"])
    enc.encode_passages(["p1"])
    assert fake.seen == ["query: q1", "passage: p1"]


def test_encoder_cache_roundtrip(tmp_path) -> None:
    fake = _FakeModel()
    enc = Encoder(ModelSpec("t", "t"), model=fake, cache_dir=tmp_path)
    a = enc.encode_passages(["aa", "bb"])
    b = enc.encode_passages(["aa", "bb"])
    assert np.array_equal(a, b) and len(fake.seen) == 2  # second call served from cache


def test_max_pool_and_rank_documents() -> None:
    docs = [_doc("d1", "x " * 20), _doc("d2", "y " * 5), _doc("d3", "z " * 12)]
    chunks = chunk_corpus(docs, "fixed", size=10, overlap=0)  # d1:2, d2:1, d3:2 chunks
    scores = np.array([[0.1, 0.9, 0.5, 0.2, 0.3]])
    assert max_pool(scores, np.array([0, 2, 3]))[0].tolist() == pytest.approx([0.9, 0.5, 0.3])
    assert rank_documents(scores, chunks, k=3) == [["d1", "d2", "d3"]]


def test_end_to_end_retrievers_rank_obvious_match_first() -> None:
    docs = [_doc("d1", "aaaa aaaa"), _doc("d2", "bbbb bbbb")]
    chunks = chunk_corpus(docs, "whole")
    dense = DenseRetriever(Encoder(ModelSpec("t", "t"), model=_FakeModel(), cache_dir=None)).fit(chunks)
    assert rank_documents(dense.chunk_scores(["bbb"]), chunks, k=2) == [["d2", "d1"]]
    lex = LexicalRetriever(BM25(stem_prefix=None)).fit(chunks)
    assert rank_documents(lex.chunk_scores(["aaaa"]), chunks, k=2)[0][0] == "d1"
