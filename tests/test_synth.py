"""Tests for the synthetic generator and the query/qrels schema."""

from pathlib import Path

import pytest

from legal_search.schema import (
    Document,
    Query,
    load_queries,
    resolve_qrels,
    trap_doc_ids,
    validate_query,
    write_jsonl,
)
from legal_search.synth.catalog import DOMAINS, ISSUES, ISSUES_BY_ID, TRAP_PAIRS
from legal_search.synth.generator import (
    SynthConfig,
    generate_corpus,
    generate_queries,
    lexical_gap_violations,
)
from legal_search.synth.noise import strip_diacritics, tr_lower, tr_upper

ROOT = Path(__file__).resolve().parents[1]
SMALL = SynthConfig(seed=7, docs_per_issue=6)


@pytest.fixture(scope="module")
def corpus() -> list[Document]:
    return generate_corpus(SMALL)


# ------------------------------------------------------------------ catalog


def test_catalog_is_consistent() -> None:
    assert len({i.issue_id for i in ISSUES}) == len(ISSUES)
    for issue in ISSUES:
        assert issue.domain in DOMAINS
        assert set(issue.queries) >= {"fact_narrative", "concept", "citation", "lay_paraphrase"}
        assert all(c in ISSUES_BY_ID for c in issue.co_issues)
        if issue.domain == "ceza":
            assert issue.crime, issue.issue_id
    for pair in TRAP_PAIRS:
        assert pair.target_issue in ISSUES_BY_ID and pair.trap_issue in ISSUES_BY_ID
        assert ISSUES_BY_ID[pair.target_issue].domain != ISSUES_BY_ID[pair.trap_issue].domain


def test_lay_queries_avoid_legal_vocabulary() -> None:
    assert lexical_gap_violations() == []


# ---------------------------------------------------------------- generator


def test_generation_is_deterministic(corpus: list[Document]) -> None:
    again = generate_corpus(SMALL)
    assert [d.text for d in corpus] == [d.text for d in again]
    other = generate_corpus(SynthConfig(seed=8, docs_per_issue=6))
    assert [d.text for d in corpus] != [d.text for d in other]


def test_corpus_shape(corpus: list[Document]) -> None:
    assert len(corpus) == len(ISSUES) * SMALL.docs_per_issue
    assert len({d.doc_id for d in corpus}) == len(corpus)
    for d in corpus:
        assert d.primary_issue in ISSUES_BY_ID
        assert all(s in ISSUES_BY_ID[d.primary_issue].co_issues for s in d.secondary_issues)


def test_no_unfilled_placeholders(corpus: list[Document]) -> None:
    for d in corpus:
        assert "{" not in d.text and "}" not in d.text, d.doc_id
        assert "[[" not in d.text and "]]" not in d.text, d.doc_id


def test_corpus_is_messy(corpus: list[Document]) -> None:
    full = [len(d.text.split()) for d in corpus if d.doc_kind == "full"]
    assert min(full) >= SMALL.length_min
    assert max(full) > 1500  # a real share of long documents
    assert any(d.doc_kind == "procedural_short" for d in corpus)
    assert all(d.synthetic for d in corpus)
    assert any(d.noise.get("facts_repeated") for d in corpus)
    assert any(d.trap_for_issues for d in corpus)


# ------------------------------------------------------------------ queries


def test_queries_are_valid_and_unique() -> None:
    queries = generate_queries()
    assert len({q.query_id for q in queries}) == len(queries)
    for q in queries:
        assert validate_query(q) == [], q.query_id
    assert {q.hard_case for q in queries} == {"none", "lexical_gap", "lexical_trap"}
    assert 15 <= sum(q.hard_case == "lexical_trap" for q in queries) <= 18


def test_every_query_has_relevant_docs(corpus: list[Document]) -> None:
    for q in generate_queries():
        assert any(g == 2 for g in resolve_qrels(q, corpus).values()), q.query_id


def test_trap_queries_have_trap_docs(corpus: list[Document]) -> None:
    for q in (q for q in generate_queries() if q.hard_case == "lexical_trap"):
        traps = trap_doc_ids(q, corpus)
        assert traps, q.query_id
        qrels = resolve_qrels(q, corpus)
        assert not set(traps) & set(qrels), "trap docs must not be relevant"


# ------------------------------------------------------------------- schema


def _doc(doc_id: str, primary: str, secondary: list[str] | None = None, kind: str = "full") -> Document:
    return Document(doc_id=doc_id, text="x", domain="is", primary_issue=primary,
                    secondary_issues=secondary or [], doc_kind=kind)


def test_resolve_qrels_grading_rules() -> None:
    docs = [
        _doc("a", "is_kidem"),
        _doc("b", "is_fazlamesai", ["is_kidem"]),
        _doc("c", "is_kidem", kind="procedural_short"),
        _doc("d", "kira_tespit"),
        _doc("e", "kira_tespit"),
    ]
    q = Query(query_id="q", text="t", relevant_issues={"is_kidem": 2}, relevant_docs={"e": 1, "a": 0})
    assert resolve_qrels(q, docs) == {"b": 1, "c": 1, "e": 1}


def test_validate_query_reports_problems() -> None:
    bad = Query(query_id="", text=" ", source="web", query_type="x", hard_case="y",
                relevant_issues={"is_kidem": 5})
    assert len(validate_query(bad)) == 6


def test_jsonl_roundtrip_and_expert_template(tmp_path: Path) -> None:
    queries = generate_queries()[:5]
    path = tmp_path / "q.jsonl"
    write_jsonl(path, queries)
    assert load_queries(path) == queries
    expert = load_queries(ROOT / "queries" / "expert_queries.template.jsonl")
    assert all(q.source == "expert" for q in expert)


# -------------------------------------------------------------------- noise


def test_turkish_text_helpers() -> None:
    assert tr_upper("3. Hukuk Dairesi") == "3. HUKUK DAİRESİ"
    assert tr_lower("İŞÇİ ISPARTA") == "işçi ısparta"
    assert strip_diacritics("Çığ şüpheli öğün") == "Cig supheli ogun"


def test_v2_queries_extend_v1_unchanged() -> None:
    v1, v2 = generate_queries(1), generate_queries(2)
    assert v2[: len(v1)] == v1
    assert sum(q.hard_case == "lexical_gap" for q in v2) >= 40
    assert sum(q.hard_case == "lexical_trap" for q in v2) >= 30
    assert len({q.query_id for q in v2}) == len(v2)


def test_v2_trap_queries_have_trap_docs() -> None:
    corpus = generate_corpus(SynthConfig(seed=7, version=2, docs_per_issue=6))
    for q in (q for q in generate_queries(2) if q.hard_case == "lexical_trap"):
        assert trap_doc_ids(q, corpus), q.query_id
        assert any(g == 2 for g in resolve_qrels(q, corpus).values())
