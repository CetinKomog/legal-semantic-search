"""Convert the lawyer-facing Markdown documents to plainly formatted Word files.

For a non-technical reader:
- inline code and file paths become plain text (known paths get a plain description);
- the English note for developers is dropped;
- in the catalogue, issue ids such as `kira_temerrut` are replaced by their Turkish titles;
- "> İnceleme notu:" lines become empty, bordered boxes to write in.

The Markdown files stay the source of truth; this script only renders them.

Usage: python scripts/md_to_docx.py   ->  reports/sorgu_yazma_rehberi.docx, reports/konu_katalogu_inceleme.docx
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from legal_search.docmeta import AUTHOR, patch_docx_core, set_core  # noqa: E402

PLAIN_PATHS = {
    "docs/catalog_for_review.md": "Konu kataloğu (ayrı Word dosyası)",
    "reports/circularity_v2.md": "proje raporları",
    "queries/expert_queries.template.jsonl": "sorgu dosyası şablonu",
    "docs/preregistration.md": "önceden kayıt belgesi",
    "docs/query_format.md": "sorgu biçimi belgesi",
    "src/legal_search/synth/catalog.py": "projenin konu kataloğu",
}
INK, ACCENT = RGBColor(0x1F, 0x23, 0x28), RGBColor(0x1F, 0x4E, 0x79)
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


def plain_code(t: str, titles: dict[str, str]) -> str:
    if t in PLAIN_PATHS:
        return PLAIN_PATHS[t]
    if t in titles:
        return titles[t]
    return t


def add_runs(p, text: str, titles: dict[str, str], bold: bool = False, italic: bool = False) -> None:
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            r.bold, r.italic = bold, italic
        tok = m.group(0)
        if tok.startswith("**"):
            add_runs(p, tok[2:-2], titles, bold=True, italic=italic)
        elif tok.startswith("`"):
            r = p.add_run(plain_code(tok[1:-1], titles))
            r.bold, r.italic = bold, italic
        else:
            add_runs(p, tok[1:-1], titles, bold=bold, italic=True)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        r.bold, r.italic = bold, italic


def shade_box(p, fill: str = "FFF8E1", border: str = "C9A227") -> None:
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)
    bdr = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "4")
        e.set(qn("w:color"), border)
        bdr.append(e)
    ppr.append(bdr)


def new_document():
    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for m in ("left_margin", "right_margin"):
        setattr(sec, m, Cm(2.3))
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles["Normal"]
    st.font.name, st.font.size, st.font.color.rgb = "Calibri", Pt(12), INK
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.15
    for name, size in (("Title", 22), ("Heading 1", 16), ("Heading 2", 13.5), ("Heading 3", 12.5)):
        h = d.styles[name]
        h.font.name, h.font.size, h.font.bold, h.font.color.rgb = "Calibri", Pt(size), True, ACCENT
        h.paragraph_format.space_before = Pt(14 if name != "Title" else 0)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
    # footer page number
    fp = sec.footer.paragraphs[0]
    fp.alignment = 1
    for code, text in (("begin", None), (None, "PAGE"), ("end", None)):
        r = fp.add_run()
        if code:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), code)
            r._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = text
            r._r.append(it)
    return d


def page_break(d) -> None:
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def convert(md: str, out: Path, titles: dict[str, str], break_before: tuple[str, ...] = (),
            break_before_h2_after_first: bool = False, drop_english_note: bool = True) -> None:
    d = new_document()
    lines = md.replace("\r\n", "\n").split("\n")
    i, h2_seen = 0, 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if drop_english_note and s.startswith("*(English note"):
            while i < len(lines) and lines[i].strip():
                i += 1
            continue
        if s.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                p = d.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.8)
                p.paragraph_format.space_after = Pt(2)
                add_runs(p, re.sub(r"\s{2,}", "   ", lines[i].strip()), titles)
                i += 1
            i += 1
            continue
        m = re.match(r"^(#{1,3}) (.*)", ln)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 2:
                h2_seen += 1
                if any(text.startswith(b) for b in break_before) or (break_before_h2_after_first and h2_seen > 1):
                    page_break(d)
            text = humanize_heading(text, titles)
            p = d.add_heading(level=0 if level == 1 else level - 1)
            add_runs(p, text, titles)
            i += 1
            continue
        if s.startswith(">"):
            body = s.lstrip(">").strip()
            p = d.add_paragraph()
            add_runs(p, body, titles, bold=True)
            if body.startswith("İnceleme notu"):
                for _ in range(3):
                    p.add_run().add_break()
            shade_box(p)
            i += 1
            continue
        lm = re.match(r"^(\s*)(-|\d+\.) (.*)", ln)
        if lm:
            indent, marker, text = len(lm.group(1)), lm.group(2), lm.group(3)
            i += 1
            while i < len(lines) and lines[i].strip() and re.match(r"^\s{2,}\S", lines[i]) \
                    and not re.match(r"^\s*(-|\d+\.) ", lines[i]):
                text += " " + lines[i].strip()
                i += 1
            p = d.add_paragraph()
            lvl = 1 if indent >= 2 else 0
            p.paragraph_format.left_indent = Cm(0.9 + 0.8 * lvl)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(4)
            p.add_run(("•" if marker == "-" else marker) + "  ")
            add_runs(p, text, titles)
            continue
        buf = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|>|```|\s*(-|\d+\.) )", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        p = d.add_paragraph()
        add_runs(p, " ".join(buf), titles)
    set_core(d, title=out.stem.replace("_", " ").capitalize())
    d.save(str(out))


def humanize_heading(text: str, titles: dict[str, str]) -> str:
    """'`is_kidem` – kıdem ...' -> 'Kıdem ... (is_kidem)'; trap headings get titles instead of ids."""
    m = re.match(r"^`([a-z_]+)` – (.*)$", text)
    if m:
        t = m.group(2)
        return f"{t[0].upper()}{t[1:]} (konu kodu: {m.group(1)})"
    return re.sub(r"`([a-z_]+)`", lambda mm: f"“{titles.get(mm.group(1), mm.group(1))}”", text)


def catalog_titles(md: str) -> dict[str, str]:
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^### `([a-z_]+)` – (.*)$", md, re.M)}


def main() -> None:
    out_dir = ROOT / "reports"
    guide = (ROOT / "docs" / "query_writing_guide.md").read_text(encoding="utf-8")
    catalog = (ROOT / "docs" / "catalog_for_review.md").read_text(encoding="utf-8")
    titles = catalog_titles(catalog)
    catalog = re.sub(r"^(- \*\*Birlikte görülebilen konular:\*\* )(.*)$",
                     lambda m: m.group(1) + "; ".join(titles.get(x.strip(), x.strip()) for x in m.group(2).split(",")),
                     catalog, flags=re.M)
    convert(guide, out_dir / "sorgu_yazma_rehberi.docx", {}, break_before=("Neden bu rehber var",))
    convert(catalog, out_dir / "konu_katalogu_inceleme.docx", titles, break_before_h2_after_first=True)
    print("written:", out_dir / "sorgu_yazma_rehberi.docx", out_dir / "konu_katalogu_inceleme.docx", sep="\n  ")


if __name__ == "__main__":
    sys.exit(main())
