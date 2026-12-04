"""Local web UI (FastAPI) on top of SearchEngine.

Routes:
    GET /              single-page UI (HTML/CSS/JS inline, no external resources)
    GET /api/facets    filter values present in the corpus
    GET /api/search    q, mode, k, chamber_type, chamber, first_instance, date_from, date_to

Intended to run on localhost only (see scripts/web_ui.py). The UI user interface text is Turkish
because its users are Turkish legal professionals.
"""

from __future__ import annotations

import re
import time
from collections import Counter
from collections.abc import Callable
from datetime import date

from legal_search.schema import Document

_NUM_PREFIX = re.compile(r"^.*?\d+\.\s*")


def parse_date(s: str) -> date | None:
    """'dd.mm.yyyy' (corpus format) or 'yyyy-mm-dd' (HTML date input) -> date; None if empty/invalid."""
    s = (s or "").strip()
    try:
        if re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", s):
            d, m, y = map(int, s.split("."))
            return date(y, m, d)
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return date.fromisoformat(s)
    except ValueError:
        return None
    return None


def chamber_type(chamber: str) -> str:
    """'3. Hukuk Dairesi' -> 'Hukuk'; '13. Ceza Dairesi' -> 'Ceza'; otherwise 'Diğer'."""
    return "Hukuk" if "Hukuk" in chamber else "Ceza" if "Ceza" in chamber else "Diğer"


def first_instance_type(first_instance: str) -> str:
    """'Konya 17. Asliye Hukuk Mahkemesi' -> 'Asliye Hukuk Mahkemesi' (city and number removed)."""
    return _NUM_PREFIX.sub("", first_instance).strip() or first_instance


def _chamber_key(c: str) -> tuple[str, int]:
    m = re.match(r"(\d+)\.", c)
    return (chamber_type(c), int(m.group(1)) if m else 0)


def facets(docs: list[Document]) -> dict[str, object]:
    """Distinct filter values with counts, and the date range of the corpus."""
    dates = [d for d in (parse_date(x.decision_date) for x in docs) if d]
    return {
        "chamber_types": sorted(Counter(chamber_type(d.court) for d in docs).items()),
        "chambers": sorted(Counter(d.court for d in docs).items(), key=lambda kv: _chamber_key(kv[0])),
        "first_instance_types": sorted(Counter(first_instance_type(d.first_instance) for d in docs).items()),
        "date_min": min(dates).isoformat() if dates else None,
        "date_max": max(dates).isoformat() if dates else None,
        "n_docs": len(docs),
    }


def make_filter(chamber_type_: str = "", chamber: str = "", first_instance: str = "",
                date_from: str = "", date_to: str = "") -> Callable[[Document], bool] | None:
    """Build a document predicate from the UI filter values; None if no filter is active."""
    lo, hi = parse_date(date_from), parse_date(date_to)
    if not any([chamber_type_, chamber, first_instance, lo, hi]):
        return None

    def keep(d: Document) -> bool:
        if chamber_type_ and chamber_type(d.court) != chamber_type_:
            return False
        if chamber and d.court != chamber:
            return False
        if first_instance and first_instance_type(d.first_instance) != first_instance:
            return False
        dd = parse_date(d.decision_date)
        if (lo or hi) and dd is None:
            return False
        if lo and dd < lo:  # type: ignore[operator]
            return False
        return not (hi and dd > hi)  # type: ignore[operator]

    return keep


def create_app(engine):  # type: ignore[no-untyped-def]
    """FastAPI app bound to an already loaded SearchEngine."""
    from fastapi import FastAPI, Query
    from fastapi.responses import HTMLResponse

    from legal_search.search import highlight_spans, snippet

    app = FastAPI(title="Hukuk Arama (sentetik veri)", docs_url=None, redoc_url=None)
    fac = facets(engine.docs)

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return PAGE

    @app.get("/api/facets")
    def api_facets() -> dict[str, object]:
        return fac

    @app.get("/api/search")
    def api_search(q: str = Query("", max_length=1000), mode: str = "hybrid", k: int = Query(5, ge=1, le=20),
                   chamber_type: str = "", chamber: str = "", first_instance: str = "",
                   date_from: str = "", date_to: str = "") -> dict[str, object]:
        if mode not in ("hybrid", "dense", "bm25"):
            mode = "hybrid"
        q = q.strip()
        if not q:
            return {"query": q, "results": [], "ms": 0}
        flt = make_filter(chamber_type, chamber, first_instance, date_from, date_to)
        t = time.perf_counter()
        hits = engine.search(q, k=k, mode=mode, doc_filter=flt)
        ms = 1000 * (time.perf_counter() - t)
        results = []
        for h in hits:
            d = h.doc
            text = " ".join(h.best_chunk.text.split())
            snip, spans = snippet(text, highlight_spans(text, q), max_chars=420)
            results.append({
                "rank": h.rank, "doc_id": d.doc_id, "score": round(h.score, 4),
                "court": d.court, "chamber_type": chamber_type_of(d.court),
                "esas_no": d.esas_no, "karar_no": d.karar_no, "decision_date": d.decision_date,
                "first_instance": d.first_instance, "domain": d.domain, "outcome": d.outcome,
                "primary_issue": d.primary_issue, "secondary_issues": list(d.secondary_issues),
                "chunk_position": h.best_chunk.position, "chunk_score": round(h.chunk_score, 3),
                "snippet": snip, "spans": spans, "synthetic": d.synthetic,
            })
        return {"query": q, "mode": mode, "filtered": flt is not None, "results": results, "ms": round(ms)}

    return app


chamber_type_of = chamber_type  # alias used inside the route (the parameter name shadows the function)


PAGE = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hukuk Arama – sentetik prototip</title>
<style>
  :root { --bg:#f7f7f5; --card:#fff; --ink:#1b1b1b; --muted:#5f5f5a; --line:#e2e1dc; --accent:#1f4e79;
          --mark:#ffe58a; --warn-bg:#fff1d6; --warn-ink:#7a4b00; --btn-ink:#ffffff; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#151515; --card:#1f1f1f; --ink:#ececec; --muted:#a5a5a0; --line:#333; --accent:#8cb8e6;
            --mark:#6b5600; --warn-bg:#3a2a07; --warn-ink:#ffd48a; --btn-ink:#0b1a2a; } }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.5 system-ui, "Segoe UI", Arial, sans-serif; }
  .banner { background:var(--warn-bg); color:var(--warn-ink); padding:10px 16px; font-weight:600;
            border-bottom:1px solid var(--line); position:sticky; top:0; z-index:2; }
  main { max-width:980px; margin:0 auto; padding:16px; }
  h1 { font-size:22px; margin:8px 0 12px; color:var(--accent); }
  form.search { display:flex; gap:8px; flex-wrap:wrap; }
  input[type=text] { flex:1 1 420px; padding:10px 12px; font-size:16px; border:1px solid var(--line);
                     border-radius:6px; background:var(--card); color:var(--ink); }
  button { padding:10px 18px; font-size:15px; border:0; border-radius:6px; background:var(--accent); color:var(--btn-ink); font-weight:600; cursor:pointer; }
  fieldset { border:1px solid var(--line); border-radius:6px; margin:12px 0; padding:8px 12px;
             display:flex; flex-wrap:wrap; gap:10px 16px; background:var(--card); }
  legend { color:var(--muted); font-size:13px; padding:0 4px; }
  label { font-size:13px; color:var(--muted); display:flex; flex-direction:column; gap:2px; }
  select, input[type=date] { padding:5px 6px; border:1px solid var(--line); border-radius:4px;
                             background:var(--card); color:var(--ink); font-size:14px; }
  .status { color:var(--muted); font-size:13px; margin:8px 0; min-height:1.2em; }
  .hit { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px 14px; margin:10px 0; }
  .hit h2 { font-size:16px; margin:0 0 4px; }
  .meta { font-size:13px; color:var(--muted); }
  .meta b { color:var(--ink); font-weight:600; }
  .snip { margin-top:8px; padding:8px 10px; border-left:3px solid var(--accent); background:var(--bg); }
  .snip-label { font-size:12px; color:var(--muted); margin-top:8px; }
  mark { background:var(--mark); color:inherit; padding:0 1px; border-radius:2px; }
  .tag { display:inline-block; font-size:12px; border:1px solid var(--line); border-radius:10px; padding:0 8px; margin-left:6px; }
  footer { color:var(--muted); font-size:12px; margin:24px 0; }
</style>
</head>
<body>
<div class="banner" role="alert">⚠ SENTETİK VERİ: Bu prototipteki bütün kararlar yapay olarak üretilmiştir;
gerçek Yargıtay kararı değildir, hukuki görüş veya emsal olarak kullanılamaz.</div>
<main>
  <h1>Hukuk metinlerinde anlamsal arama</h1>
  <form class="search" id="f">
    <input type="text" id="q" placeholder="Sorunuzu doğal dille yazın, ör. kiracı aylardır ödeme yapmıyor, evden çıkarabilir miyim?" autofocus>
    <button type="submit">Ara</button>
  </form>
  <fieldset>
    <legend>Filtreler</legend>
    <label>Daire türü <select id="chamber_type"><option value="">Tümü</option></select></label>
    <label>Daire <select id="chamber"><option value="">Tümü</option></select></label>
    <label>İlk derece mahkemesi <select id="first_instance"><option value="">Tümü</option></select></label>
    <label>Karar tarihi (başlangıç) <input type="date" id="date_from"></label>
    <label>Karar tarihi (bitiş) <input type="date" id="date_to"></label>
    <label>Yöntem <select id="mode">
      <option value="hybrid">Hibrit (BM25 + anlamsal)</option>
      <option value="dense">Yalnız anlamsal (e5-small)</option>
      <option value="bm25">Yalnız kelime (BM25)</option></select></label>
    <label>Sonuç sayısı <select id="k"><option>5</option><option>10</option><option>20</option></select></label>
  </fieldset>
  <div class="status" id="status" aria-live="polite"></div>
  <div id="results"></div>
  <footer>Yerel prototip · sonuçlar sentetik derlem üzerindedir · konu etiketleri üreticiden gelir, bir hukukçu değerlendirmesi değildir.</footer>
</main>
<script>
const $ = (id) => document.getElementById(id);
const FILTERS = ["chamber_type", "chamber", "first_instance", "date_from", "date_to", "mode", "k"];

function opt(sel, value, label) { const o = document.createElement("option"); o.value = value; o.textContent = label; sel.appendChild(o); }

const facetsReady = fetch("/api/facets").then(r => r.json()).then(f => {
  f.chamber_types.forEach(([v, n]) => opt($("chamber_type"), v, `${v} (${n})`));
  f.chambers.forEach(([v, n]) => opt($("chamber"), v, `${v} (${n})`));
  f.first_instance_types.forEach(([v, n]) => opt($("first_instance"), v, `${v} (${n})`));
  for (const id of ["date_from", "date_to"]) { $(id).min = f.date_min; $(id).max = f.date_max; }
  $("status").textContent = `${f.n_docs} sentetik karar yüklendi.`;
});

function highlighted(text, spans) {
  const frag = document.createDocumentFragment(); let last = 0;
  for (const [a, b] of spans) {
    frag.appendChild(document.createTextNode(text.slice(last, a)));
    const m = document.createElement("mark"); m.textContent = text.slice(a, b); frag.appendChild(m); last = b;
  }
  frag.appendChild(document.createTextNode(text.slice(last))); return frag;
}

function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }

async function search(ev) {
  if (ev) ev.preventDefault();
  const q = $("q").value.trim(); if (!q) return;
  const p = new URLSearchParams({ q }); FILTERS.forEach(id => { if ($(id).value) p.set(id, $(id).value); });
  $("status").textContent = "Aranıyor…";
  const r = await fetch("/api/search?" + p.toString()); const data = await r.json();
  const box = $("results"); box.replaceChildren();
  $("status").textContent = data.results.length
    ? `${data.results.length} sonuç · ${data.ms} ms${data.filtered ? " · filtre uygulandı" : ""}`
    : "Sonuç bulunamadı (filtreleri gevşetmeyi deneyin).";
  for (const h of data.results) {
    const card = el("article", "hit");
    const title = el("h2", null, `#${h.rank}  ${h.court} · E. ${h.esas_no} K. ${h.karar_no}`);
    title.appendChild(el("span", "tag", "sentetik")); card.appendChild(title);
    const meta = el("div", "meta");
    meta.append("Karar tarihi: ", el("b", null, h.decision_date), " · İlk derece: ", el("b", null, h.first_instance),
                " · Sonuç: ", el("b", null, h.outcome));
    card.appendChild(meta);
    card.appendChild(el("div", "meta", `Konu (sentetik etiket): ${h.primary_issue}` +
      (h.secondary_issues.length ? " + " + h.secondary_issues.join(", ") : "") + ` · skor ${h.score}`));
    card.appendChild(el("div", "snip-label", `En iyi eşleşen parça (#${h.chunk_position}, benzerlik ${h.chunk_score})`));
    const s = el("div", "snip"); s.appendChild(highlighted(h.snippet, h.spans)); card.appendChild(s);
    box.appendChild(card);
  }
}
$("f").addEventListener("submit", search);
FILTERS.forEach(id => $(id).addEventListener("change", () => { if ($("q").value.trim()) search(); }));
// Shareable searches: /?q=...&chamber_type=...  runs the search on load.
const initial = new URLSearchParams(location.search);
FILTERS.forEach(id => { if (initial.get(id) && !["chamber", "first_instance", "chamber_type"].includes(id)) $(id).value = initial.get(id); });
if (initial.get("q")) { $("q").value = initial.get("q"); facetsReady.then(() => {
  ["chamber", "first_instance", "chamber_type"].forEach(id => { if (initial.get(id)) $(id).value = initial.get(id); });
  search(); }); }
</script>
</body>
</html>
"""
