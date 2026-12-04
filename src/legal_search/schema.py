"""Data schemas for corpus documents and queries, plus JSONL I/O and qrels resolution.

The same query schema is used for generator-made queries and for queries written by
legal experts, so expert queries can be dropped into the evaluation without code changes.
See docs/query_format.md for the human-facing description.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Iterator

QUERY_TYPES = {"fact_narrative", "concept", "citation", "lay_paraphrase", "other"}
HARD_CASES = {"none", "lexical_gap", "lexical_trap"}
QUERY_SOURCES = {"synthetic", "expert"}
MAX_GRADE = 2


@dataclass
class Document:
    """A single court decision (synthetic or real)."""

    doc_id: str
    text: str
    domain: str
    primary_issue: str | None
    secondary_issues: list[str] = field(default_factory=list)
    doc_kind: str = "full"  # "full" | "procedural_short"
    court: str = ""
    first_instance: str = ""
    esas_no: str = ""
    karar_no: str = ""
    decision_date: str = ""
    outcome: str = ""  # stored for future work only; never used to train a predictor
    trap_for_issues: list[str] = field(default_factory=list)
    noise: dict[str, Any] = field(default_factory=dict)
    synthetic: bool = True


@dataclass
class Query:
    """A search query with graded relevance labels.

    Relevance can be given at two levels:
      * relevant_issues: {issue_id: grade} - resolved against corpus issue labels
        (convenient for the synthetic corpus and for expert-written queries);
      * relevant_docs:   {doc_id: grade}   - explicit document judgments, which
        override issue-derived grades.
    Grades: 2 = fully relevant, 1 = partially relevant, 0 = not relevant.
    """

    query_id: str
    text: str
    source: str = "synthetic"
    author: str = "generator"
    domain: str | None = None
    query_type: str = "other"
    hard_case: str = "none"
    relevant_issues: dict[str, int] = field(default_factory=dict)
    relevant_docs: dict[str, int] = field(default_factory=dict)
    trap_issues: list[str] = field(default_factory=list)
    notes: str = ""


def validate_query(q: Query) -> list[str]:
    """Return a list of human-readable problems with a query (empty if valid)."""
    problems: list[str] = []
    if not q.query_id:
        problems.append("query_id is empty")
    if not q.text.strip():
        problems.append("text is empty")
    if q.source not in QUERY_SOURCES:
        problems.append(f"source must be one of {sorted(QUERY_SOURCES)}")
    if q.query_type not in QUERY_TYPES:
        problems.append(f"query_type must be one of {sorted(QUERY_TYPES)}")
    if q.hard_case not in HARD_CASES:
        problems.append(f"hard_case must be one of {sorted(HARD_CASES)}")
    for label_map in (q.relevant_issues, q.relevant_docs):
        for key, grade in label_map.items():
            if not isinstance(grade, int) or not 0 <= grade <= MAX_GRADE:
                problems.append(f"grade for {key!r} must be an int in 0..{MAX_GRADE}")
    return problems


def resolve_qrels(query: Query, corpus: Iterable[Document]) -> dict[str, int]:
    """Turn a query's issue/doc labels into {doc_id: grade} for the given corpus.

    Issue-level rule: a document whose primary issue is labeled gets that grade,
    except short procedural decisions, which are capped at 1 (they mention the topic
    but carry no substantive reasoning). A document where the issue is only secondary
    gets grade 1. Explicit relevant_docs entries override everything.
    """
    qrels: dict[str, int] = {}
    for doc in corpus:
        grade = 0
        if doc.primary_issue in query.relevant_issues:
            grade = query.relevant_issues[doc.primary_issue]
            if doc.doc_kind == "procedural_short":
                grade = min(grade, 1)
        if any(i in query.relevant_issues for i in doc.secondary_issues):
            grade = max(grade, 1)
        if doc.doc_id in query.relevant_docs:
            grade = query.relevant_docs[doc.doc_id]
        if grade > 0:
            qrels[doc.doc_id] = grade
    return qrels


def trap_doc_ids(query: Query, corpus: Iterable[Document]) -> list[str]:
    """Documents deliberately built to lexically mislead this query (all grade 0)."""
    return [
        d.doc_id
        for d in corpus
        if d.primary_issue in query.trap_issues
        and any(i in query.relevant_issues for i in d.trap_for_issues)
    ]


# ---------------------------------------------------------------- JSONL I/O


def write_jsonl(path: Path, records: Iterable[Any]) -> None:
    """Write dataclass instances (or dicts) as UTF-8 JSON lines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            obj = asdict(r) if hasattr(r, "__dataclass_fields__") else r
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def _read_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{line_no}: invalid JSON ({e})") from e


def load_documents(path: Path) -> list[Document]:
    """Load a corpus JSONL file."""
    return [Document(**obj) for obj in _read_jsonl(path)]


def load_queries(path: Path, strict: bool = True) -> list[Query]:
    """Load a query JSONL file; with strict=True, raise on any invalid query."""
    queries: list[Query] = []
    for obj in _read_jsonl(path):
        q = Query(**obj)
        problems = validate_query(q)
        if problems and strict:
            raise ValueError(f"query {q.query_id!r}: " + "; ".join(problems))
        queries.append(q)
    return queries
