"""Synthetic corpus and query generator.

Design:
  * Every document is written around one primary issue (the latent legal question),
    optionally with secondary issues; relevance labels derive from these issue labels.
  * Messiness is deliberate: boilerplate paragraphs, repeated passages, length
    variation, citation-style variation, diacritics-stripped documents, PDF-style
    hyphenation, and short procedural decisions with almost no substance.
  * Hard cases are explicit and labeled:
      - lexical_gap  : lay-language queries that avoid the issue's legal vocabulary
                       ("same topic, different words");
      - lexical_trap : queries whose salient words also occur, in another sense, in
                       documents of a different issue ("same words, different topic").

All randomness flows from one numpy Generator, so (seed, config) fully determine output.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from legal_search.schema import Document, Query
from legal_search.synth import noise
from legal_search.synth.catalog import (
    CRIMINAL_DOMAINS,
    ISSUES,
    ISSUES_BY_ID,
    TRAP_PAIRS,
    TRAP_PAIRS_V2_NEW,
    V2_EXTRA_TRAP_QUERIES,
    V2_LAY_QUERIES,
    Issue,
    trap_pairs,
)
from legal_search.synth.laws import render_citations

GENERATOR_VERSION = "0.2.0"  # 0.2.0 adds corpus/query version 2; version 1 output is unchanged

CITIES = ("İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Konya", "Adana", "Kayseri",
          "Samsun", "Eskişehir", "Trabzon", "Gaziantep", "Denizli", "Manisa", "Sakarya")
JOBS = ("depo sorumlusu", "forklift operatörü", "muhasebe elemanı", "satış temsilcisi",
        "güvenlik görevlisi", "aşçı", "makine operatörü", "şoför", "temizlik görevlisi")
# (genitive, accusative) forms for template grammar
PRODUCTS = (("cep telefonunun", "cep telefonunu"), ("buzdolabının", "buzdolabını"),
            ("dizüstü bilgisayarın", "dizüstü bilgisayarı"),
            ("çamaşır makinesinin", "çamaşır makinesini"), ("televizyonun", "televizyonu"),
            ("kulaklığın", "kulaklığı"))
INITIAL_LETTERS = "ABCDEFGHİKLMNOPRSTUVYZ"


@dataclass
class SynthConfig:
    """All knobs of the generator; saved alongside the data for reproducibility."""

    seed: int = 42
    version: int = 1  # corpus/query set version (1 or 2)
    docs_per_issue: int = 14
    secondary_issue_prob: float = 0.35
    procedural_short_prob: float = 0.08
    trap_injection_prob: float = 0.6
    diacritics_strip_prob: float = 0.07
    hyphenation_prob: float = 0.15
    repeat_facts_prob: float = 0.5
    min_noise_paragraphs: int = 1
    max_noise_paragraphs: int = 9
    # Target length (words) of full documents ~ lognormal, clipped to [min, max].
    length_median: int = 850
    length_sigma: float = 0.7
    length_min: int = 300
    length_max: int = 3000


# ------------------------------------------------------------------- helpers


def _initials(rng: np.random.Generator) -> str:
    a, b = rng.choice(list(INITIAL_LETTERS), size=2)
    return f"{a}.{b}."


def _date(rng: np.random.Generator, y0: int = 2015, y1: int = 2024) -> str:
    return f"{int(rng.integers(1, 29)):02d}.{int(rng.integers(1, 13)):02d}.{int(rng.integers(y0, y1 + 1))}"


def _money(rng: np.random.Generator, lo: int, hi: int) -> str:
    value = int(rng.integers(lo, hi)) // 10 * 10
    return f"{value:,}".replace(",", ".") + ",00"


def _slots(rng: np.random.Generator) -> dict[str, str]:
    """Random values for template slots, drawn once per document."""
    product = PRODUCTS[int(rng.integers(len(PRODUCTS)))]
    year = int(rng.integers(2016, 2024))
    return {
        "city": noise.pick(rng, CITIES),
        "n": str(int(rng.integers(1, 19))),
        "years": str(int(rng.integers(2, 16))),
        "months": str(int(rng.integers(2, 14))),
        "amount": _money(rng, 15_000, 950_000),
        "small": _money(rng, 200, 9_000),
        "wage": _money(rng, 17_000, 60_000),
        "pct": str(int(rng.integers(5, 61))),
        "h1": f"0{int(rng.integers(7, 9))}.00",
        "h2": f"{int(rng.integers(19, 23))}.00",
        "job": noise.pick(rng, JOBS),
        "product_gen": product[0],
        "product_acc": product[1],
        "deceased": _initials(rng),
        "date": _date(rng),
        "start_date": _date(rng, 2008, 2014),
        "end_date": _date(rng, 2019, 2023),
        "esas": f"{year}/{int(rng.integers(100, 9999))}",
    }


def _fill(template: str, slots: dict[str, str], rng: np.random.Generator) -> str:
    return render_citations(template.format_map(slots), rng)


def _header(issue: Issue, slots: dict[str, str], meta: dict[str, str], rng: np.random.Generator) -> str:
    criminal = issue.domain in CRIMINAL_DOMAINS
    style = int(rng.integers(3))
    party_line = (
        f"SANIK : {_initials(rng)}\nKATILAN : {_initials(rng)}"
        if criminal
        else f"DAVACI : {_initials(rng)} vekili Av. {_initials(rng)}\nDAVALI : {_initials(rng)}"
    )
    kind_line = f"SUÇ : {issue.crime}" if criminal else f"DAVA TÜRÜ : {issue.subject}"
    if style == 0:
        return (f"T.C.\nYARGITAY\n{noise.tr_upper(meta['court'])}\nE. {meta['esas_no']}\nK. {meta['karar_no']}\n\n"
                f"MAHKEMESİ : {meta['first_instance']}\n{kind_line}\n{party_line}")
    if style == 1:
        return f"Yargıtay {meta['court']}  Esas No: {meta['esas_no']}  Karar No: {meta['karar_no']}  Tarih: {meta['decision_date']}"
    return f"{meta['court']} {meta['esas_no']} E. , {meta['karar_no']} K.\n\n\"İçtihat Metni\"\n\nMAHKEMESİ : {meta['first_instance']}"


def _section(title: str, rng: np.random.Generator, style: int) -> str:
    """Section headers appear in different styles, or not at all."""
    if style == 0:
        return noise.tr_upper(title)
    if style == 1:
        return f"{title}:"
    return ""


def _target_length(rng: np.random.Generator, cfg: SynthConfig) -> int:
    """Sample a document length in words (lognormal, clipped)."""
    raw = rng.lognormal(mean=np.log(cfg.length_median), sigma=cfg.length_sigma)
    return int(np.clip(raw, cfg.length_min, cfg.length_max))


def _hearing_log(criminal: bool, slots: dict[str, str], rng: np.random.Generator) -> str:
    actors = noise.CRIMINAL_ACTORS if criminal else noise.CIVIL_ACTORS
    actions = noise.CRIMINAL_ACTIONS if criminal else noise.CIVIL_ACTIONS
    dates = sorted((_date(rng) for _ in range(int(rng.integers(2, 6)))),
                   key=lambda s: tuple(reversed(s.split("."))))
    lines = [f"{d} tarihli celsede {noise.pick(rng, actors)} {noise.pick(rng, actions)}" for d in dates]
    return "; ".join(lines) + "."


def _witness(criminal: bool, slots: dict[str, str], rng: np.random.Generator) -> str:
    who = noise.pick(rng, noise.CRIMINAL_WITNESS_ROLES if criminal else noise.CIVIL_WITNESS_ROLES)
    frags = noise.CRIMINAL_WITNESS_FRAGMENTS if criminal else noise.CIVIL_WITNESS_FRAGMENTS
    chosen = [frags[int(i)] for i in rng.permutation(len(frags))[: int(rng.integers(2, 5))]]
    return f"{who} {_initials(rng)} beyanında; " + ", ".join(chosen).format_map(slots) + " beyan etmiştir."


def _restatement(issue: Issue, slots: dict[str, str], rng: np.random.Generator) -> str:
    source = noise.pick(rng, (issue.facts, issue.defenses, issue.reasoning))
    prefix = noise.pick(rng, noise.CRIMINAL_RESTATE_PREFIXES if issue.domain in CRIMINAL_DOMAINS
                        else noise.CIVIL_RESTATE_PREFIXES)
    return prefix + noise.lower_first(_fill(noise.pick(rng, source), slots, rng))


def _filler_block(issue: Issue, slots: dict[str, str], rng: np.random.Generator) -> str:
    """One filler paragraph; weights roughly mimic what makes real decisions long."""
    criminal = issue.domain in CRIMINAL_DOMAINS
    kind = rng.choice(["hearing", "witness", "expert", "restate", "boiler"], p=[0.25, 0.25, 0.15, 0.15, 0.20])
    if kind == "hearing":
        return _hearing_log(criminal, slots, rng)
    if kind == "witness":
        return _witness(criminal, slots, rng)
    if kind == "expert":
        filler = noise.CRIMINAL_LONG_FILLER if criminal else noise.CIVIL_LONG_FILLER
        return _fill(noise.pick(rng, filler), slots | {"amount": _money(rng, 5_000, 900_000),
                                                       "small": _money(rng, 200, 9_000),
                                                       "date": _date(rng)}, rng)
    if kind == "restate":
        return _restatement(issue, slots, rng)
    return _fill(noise.pick(rng, noise.CRIMINAL_BOILERPLATE if criminal else noise.CIVIL_BOILERPLATE), slots, rng)


# ------------------------------------------------------------------ documents


def generate_document(
    doc_id: str,
    issue: Issue,
    rng: np.random.Generator,
    cfg: SynthConfig,
    force_kind: str | None = None,
    force_trap_for: str | None = None,
) -> Document:
    """Generate one messy synthetic decision about `issue`."""
    criminal = issue.domain in CRIMINAL_DOMAINS
    slots = _slots(rng)
    decision_year = int(rng.integers(2019, 2025))
    meta = {
        "court": noise.pick(rng, issue.chambers),
        "first_instance": noise.pick(rng, issue.first_instance).format_map(slots),
        "esas_no": f"{decision_year - int(rng.integers(0, 3))}/{int(rng.integers(100, 19999))}",
        "karar_no": f"{decision_year}/{int(rng.integers(100, 19999))}",
        "decision_date": _date(rng, decision_year, decision_year),
    }
    outcomes = noise.CRIMINAL_OUTCOMES if criminal else noise.CIVIL_OUTCOMES
    outcome = noise.pick(rng, list(outcomes))
    kind = force_kind or ("procedural_short" if rng.random() < cfg.procedural_short_prob else "full")
    boiler = noise.CRIMINAL_BOILERPLATE if criminal else noise.CIVIL_BOILERPLATE
    sec_style = int(rng.integers(3))
    paras: list[str] = [_header(issue, slots, meta, rng)]

    if kind == "procedural_short":
        # Mentions the topic in one sentence but contains no substantive reasoning.
        paras.append(_fill(noise.pick(rng, noise.CRIMINAL_INTRO if criminal else noise.CIVIL_INTRO), slots, rng))
        if not criminal:
            paras.append(f"Dava, {issue.subject} istemine ilişkindir.")
        elif issue.crime == issue.subject:
            paras.append(f"Sanık hakkında {issue.crime} suçundan kurulan hükmün temyizi üzerine yapılan incelemede;")
        else:
            paras.append(f"Sanık hakkında {issue.crime} suçundan kurulan hükmün temyizi üzerine, {issue.subject} yönünden yapılan incelemede;")
        paras.append("Temyiz dilekçesinin yasal süre geçtikten sonra verildiği anlaşıldığından, temyiz isteminin süre yönünden REDDİNE, "
                     f"{meta['decision_date']} tarihinde oy birliğiyle karar verildi.")
        return Document(doc_id=doc_id, text="\n\n".join(paras), domain=issue.domain,
                        primary_issue=issue.issue_id, doc_kind=kind, outcome="sure_red",
                        noise={"procedural_short": True}, **meta)

    secondary: list[str] = []
    if issue.co_issues and rng.random() < cfg.secondary_issue_prob:
        secondary.append(noise.pick(rng, issue.co_issues))

    body: list[str] = [_fill(noise.pick(rng, noise.CRIMINAL_INTRO if criminal else noise.CIVIL_INTRO), slots, rng)]
    if not criminal and rng.random() < 0.6:
        body.append(f"Dava, {issue.subject} istemine ilişkindir.")

    body.append(_section("İddia" if criminal else "I. Dava", rng, sec_style))
    facts = _fill(noise.pick(rng, issue.facts), slots, rng)
    body.append(facts)
    for sec_id in secondary:
        sec = ISSUES_BY_ID[sec_id]
        prefix = "Ayrıca; " if not criminal else "Dosya kapsamında ayrıca; "
        body.append(prefix + noise.lower_first(_fill(noise.pick(rng, sec.facts), slots, rng)))

    if rng.random() < 0.85:
        body.append(_section("Savunma" if criminal else "II. Cevap", rng, sec_style))
        body.append(_fill(noise.pick(rng, issue.defenses), slots, rng))

    # Irrelevant procedural paragraphs, scattered; drawn without replacement.
    n_noise = int(rng.integers(cfg.min_noise_paragraphs, cfg.max_noise_paragraphs + 1))
    picked = [boiler[int(i)] for i in rng.permutation(len(boiler))[: min(n_noise, len(boiler))]]
    noise_paras = [_fill(p, slots, rng) for p in picked]

    body.append(_section("Mahkeme Kararı" if not criminal else "Hüküm", rng, sec_style))
    body.append(noise.pick(rng, noise.FIRST_INSTANCE_RULINGS_CRIMINAL if criminal else noise.FIRST_INSTANCE_RULINGS_CIVIL))
    repeated = False
    if rng.random() < cfg.repeat_facts_prob:
        body.append(noise.pick(rng, noise.REPEAT_PREFIXES) + noise.lower_first(facts))
        repeated = True

    trap_for: list[str] = []
    pairs = [p for p in trap_pairs(cfg.version) if p.trap_issue == issue.issue_id]
    if force_trap_for:
        pairs = [p for p in pairs if p.target_issue == force_trap_for]
    for pair in pairs:
        if force_trap_for or rng.random() < cfg.trap_injection_prob:
            body.append(_fill(noise.pick(rng, pair.injection), slots, rng))
            trap_for.append(pair.target_issue)

    body.append(_section("Gerekçe", rng, sec_style))
    reasons = list(issue.reasoning)
    rng.shuffle(reasons)
    n_reasons = int(rng.integers(1, min(2, len(reasons)) + 1))
    body.extend(_fill(r, slots, rng) for r in reasons[:n_reasons])
    for sec_id in secondary:
        body.append(_fill(noise.pick(rng, ISSUES_BY_ID[sec_id].reasoning), slots, rng))

    # Interleave noise paragraphs at random positions after the intro.
    for p in noise_paras:
        pos = int(rng.integers(1, len(body) + 1))
        body.insert(pos, p)

    # Grow the document to a sampled target length with filler blocks (hearing logs,
    # witness statements, expert-report excerpts, restatements across court stages).
    target = _target_length(rng, cfg)
    n_words = sum(len(p.split()) for p in body)
    n_filler = 0
    while n_words < target:
        block = _filler_block(issue, slots, rng)
        body.insert(int(rng.integers(1, len(body) + 1)), block)
        n_words += len(block.split())
        n_filler += 1
    n_noise = len(noise_paras) + n_filler

    body.append(_section("Sonuç", rng, sec_style))
    closing = noise.CRIMINAL_CLOSING if criminal else noise.CIVIL_CLOSING
    if outcome != "onama":  # the fee line refers to an affirmed judgment
        closing = tuple(c for c in closing if "onanan hükme" not in c)
    for c in rng.permutation(len(closing))[: int(rng.integers(1, len(closing) + 1))]:
        body.append(_fill(closing[int(c)], slots, rng))
    body.append(outcomes[outcome].format(date=meta["decision_date"]))

    paras.extend(p for p in body if p)
    text = "\n\n".join(paras)

    stripped = rng.random() < cfg.diacritics_strip_prob
    hyphen = rng.random() < cfg.hyphenation_prob
    if hyphen:
        text = noise.hyphenate_randomly(text, rng)
    if stripped:
        text = noise.strip_diacritics(text)

    return Document(
        doc_id=doc_id, text=text, domain=issue.domain, primary_issue=issue.issue_id,
        secondary_issues=secondary, doc_kind="full", outcome=outcome, trap_for_issues=trap_for,
        noise={"diacritics_stripped": stripped, "hyphenated": hyphen, "facts_repeated": repeated,
               "noise_paragraphs": n_noise, "filler_blocks": n_filler, "target_words": target},
        **meta,
    )


def generate_corpus(cfg: SynthConfig) -> list[Document]:
    """Generate the full corpus: cfg.docs_per_issue documents for every issue, shuffled."""
    rng = np.random.default_rng(cfg.seed)
    plan = [issue for issue in ISSUES for _ in range(cfg.docs_per_issue)]
    order = rng.permutation(len(plan))
    return [generate_document(f"syn-d-{i + 1:04d}", plan[j], rng, cfg) for i, j in enumerate(order)]


# -------------------------------------------------------------------- queries


def generate_queries(version: int = 1) -> list[Query]:
    """All catalog query templates plus trap queries, labeled by issue.

    Deterministic (no randomness). Version 2 = the exact version 1 list (same ids and
    order) followed by the v2 additions, so earlier ids and split assignments stay valid.
    """
    queries: list[Query] = []

    def add(**kw: object) -> None:
        queries.append(Query(query_id=f"syn-q-{len(queries) + 1:04d}", **kw))  # type: ignore[arg-type]

    for issue in ISSUES:
        for qtype, templates in issue.queries.items():
            for text in templates:
                add(text=text, domain=issue.domain, query_type=qtype,
                    hard_case="lexical_gap" if qtype == "lay_paraphrase" else "none",
                    relevant_issues={issue.issue_id: 2})
    for pair in TRAP_PAIRS:
        for text in pair.queries:
            add(text=text, domain=ISSUES_BY_ID[pair.target_issue].domain, query_type="concept",
                hard_case="lexical_trap", relevant_issues={pair.target_issue: 2},
                trap_issues=[pair.trap_issue],
                notes=f"Salient words overlap with '{pair.trap_issue}' documents.")
    if version == 1:
        return queries

    def add_trap(target: str, trap: str, text: str) -> None:
        add(text=text, domain=ISSUES_BY_ID[target].domain, query_type="concept",
            hard_case="lexical_trap", relevant_issues={target: 2}, trap_issues=[trap],
            notes=f"Salient words overlap with '{trap}' documents.")

    for issue in ISSUES:
        add(text=V2_LAY_QUERIES[issue.issue_id], domain=issue.domain, query_type="lay_paraphrase",
            hard_case="lexical_gap", relevant_issues={issue.issue_id: 2})
    for (target, trap), text in V2_EXTRA_TRAP_QUERIES.items():
        add_trap(target, trap, text)
    for pair in TRAP_PAIRS_V2_NEW:
        for text in pair.queries:
            add_trap(pair.target_issue, pair.trap_issue, text)
    return queries


def lexical_gap_violations() -> list[tuple[str, str]]:
    """(issue_id, term) pairs where a lay_paraphrase query contains a legal key term."""
    bad: list[tuple[str, str]] = []
    for issue in ISSUES:
        for text in issue.queries.get("lay_paraphrase", ()) + (V2_LAY_QUERIES[issue.issue_id],):
            low = noise.tr_lower(text)
            bad.extend((issue.issue_id, t) for t in issue.key_terms if noise.tr_lower(t) in low)
    return bad


def config_dict(cfg: SynthConfig) -> dict[str, object]:
    """Configuration record saved next to generated data."""
    return {"generator_version": GENERATOR_VERSION, **asdict(cfg)}
