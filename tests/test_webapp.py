"""Tests for the web UI's filter helpers (no model or server needed)."""

from datetime import date

from legal_search.schema import Document
from legal_search.webapp import chamber_type, facets, first_instance_type, make_filter, parse_date


def doc(court: str, first: str, when: str) -> Document:
    return Document(doc_id=f"d-{court}-{when}", text="x", domain="kira", primary_issue="kira_temerrut",
                    secondary_issues=[], doc_kind="full", court=court, first_instance=first,
                    esas_no="2022/1", karar_no="2023/2", decision_date=when, outcome="ONAMA")


DOCS = [doc("3. Hukuk Dairesi", "Konya 17. Asliye Hukuk Mahkemesi", "09.12.2021"),
        doc("13. Ceza Dairesi", "Ankara 2. Asliye Ceza Mahkemesi", "14.06.2024")]


def test_parse_date_formats() -> None:
    assert parse_date("09.12.2021") == date(2021, 12, 9)
    assert parse_date("2021-12-09") == date(2021, 12, 9)
    assert parse_date("") is None and parse_date("31.02.2021") is None


def test_types() -> None:
    assert chamber_type("13. Ceza Dairesi") == "Ceza"
    assert first_instance_type("Konya 17. Asliye Hukuk Mahkemesi") == "Asliye Hukuk Mahkemesi"


def test_make_filter() -> None:
    assert make_filter() is None
    keep = make_filter(chamber_type_="Hukuk")
    assert [keep(d) for d in DOCS] == [True, False]
    keep = make_filter(date_from="2022-01-01")
    assert [keep(d) for d in DOCS] == [False, True]
    keep = make_filter(first_instance="Asliye Ceza Mahkemesi", date_to="2024-06-14")
    assert [keep(d) for d in DOCS] == [False, True]


def test_facets() -> None:
    f = facets(DOCS)
    assert f["date_min"] == "2021-12-09" and f["date_max"] == "2024-06-14"
    assert dict(f["chamber_types"]) == {"Ceza": 1, "Hukuk": 1}
