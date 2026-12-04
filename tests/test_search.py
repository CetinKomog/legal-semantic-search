"""Tests for result highlighting and snippet extraction."""

from legal_search.fusion import rrf
from legal_search.search import highlight_spans, snippet


def test_highlight_matches_inflected_forms() -> None:
    text = "Kiracının tahliyesine karar verilmiştir; kira bedeli ödenmemiştir."
    spans = highlight_spans(text, "kiracı tahliye")
    words = [text[a:b] for a, b in spans]
    assert words == ["Kiracının", "tahliyesine"]


def test_highlight_ignores_diacritics_and_case() -> None:
    text = "ISCININ KIDEM TAZMINATI"
    assert [text[a:b] for a, b in highlight_spans(text, "işçinin kıdem tazminatı")] == ["ISCININ", "KIDEM", "TAZMINATI"]


def test_snippet_keeps_highlights_aligned() -> None:
    text = "x " * 400 + "hedef kelime burada " + "y " * 400
    spans = highlight_spans(text, "hedef")
    snip, new_spans = snippet(text, spans, max_chars=100)
    assert len(snip) < 140
    assert [snip[a:b] for a, b in new_spans] == ["hedef"]


def test_rrf_prefers_documents_ranked_high_by_both() -> None:
    assert rrf([["a", "b", "c"], ["b", "a", "d"]])[:2] in (["a", "b"], ["b", "a"])
    assert rrf([["a", "b"], ["c", "b"]])[0] == "b"


def test_highlight_skips_function_words() -> None:
    text = "davacının başka konutları bulunduğunu ve ihtiyaç"
    assert [text[a:b] for a, b in highlight_spans(text, "başka konut ve ihtiyaç")] == ["konutları", "ihtiyaç"]
