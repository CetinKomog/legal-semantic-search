"""Build the interim report (ara rapor) as Word, in the layout of the advisor's sample bitirme çalışması.

Source: thesis/ara_rapor.md (syntax described in its header comment); references: thesis/references.md.
Layout taken from the sample (measured from the PDF): A4, 2.5 cm margins, Times New Roman 12 pt, justified,
line spacing 1.15, one empty line between paragraphs, bold upper-case numbered headings, chapters on a new
page, captions "Tablo x.y.z" above tables and "Şekil x.y.z" below figures with the label in bold,
references numbered [n] with italic titles, roman page numbers in the front matter and arabic from Chapter 1.

The tables of contents / tables / figures are Word fields; their page numbers are filled when the document
is opened in Word and fields are updated (scripts/build_ara_rapor.py --update-fields does this via Word on
Windows and also exports a PDF for checking).

Personal data (student number, CV) lives only in the git-ignored thesis/ara_rapor_kisisel.json. The default build
uses placeholders and is safe to commit; --private fills the personal data and writes to the git-ignored
reports/private/ folder.

Usage: python scripts/build_ara_rapor.py [--update-fields] [--private]
       ->  reports/ara_rapor.docx (+ .pdf)   or   reports/private/ara_rapor.docx (+ .pdf)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from legal_search.docmeta import AUTHOR, patch_docx_core, set_core  # noqa: E402
SRC = ROOT / "thesis" / "ara_rapor.md"
REFS = ROOT / "thesis" / "references.md"
OUT = ROOT / "reports" / "ara_rapor.docx"                       # public version (committed)
OUT_PRIVATE = ROOT / "reports" / "private" / "ara_rapor.docx"   # with personal data (git-ignored)
PRIVATE = ROOT / "thesis" / "ara_rapor_kisisel.json"            # personal data (git-ignored)
LOGO = ROOT / "thesis" / "logo.png"                             # YTÜ logo from the hand-edited copy (git-ignored)
FONT = "Times New Roman"
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[@[^\]]+\]|\[YAPILACAK[^\]]*\]|[_^]\{[^}]+\})")

COVER = {
    "university": "YILDIZ TEKNİK ÜNİVERSİTESİ",
    "faculty": "KİMYA-METALÜRJİ FAKÜLTESİ",
    "department": "MATEMATİK MÜHENDİSLİĞİ BÖLÜMÜ",
    "kind": "BİTİRME ÇALIŞMASI",
    "title": "YASAL METİNLER ÜZERİNDE SEMANTİK ARAMA",
    "advisor": "Tez Yöneticisi: PROF. DR. COŞKUN GÜLER",
    "student": "{student_no}, CETINKOMOG",
    "place": "İstanbul, 2026",
}
COPYRIGHT = "© Bu tezin bütün hakları Yıldız Teknik Üniversitesi Matematik Mühendisliği Bölümü'ne aittir."
PUBLIC_PERSONAL = {   # placeholders used in the committed (public) build
    "student_no": "[YAPILACAK: öğrenci no – kişisel sürümde]",
    "cv": [["Ad Soyad", ["CetinKomog"]],
           ["Özgeçmiş", ["[YAPILACAK: kişisel bilgiler yalnızca kişisel sürümde (reports/private/)]"]]],
}


# ------------------------------------------------------------------ references
def load_references() -> dict[str, tuple[str, str]]:
    """{key: (citation markdown, url)} from the tables in thesis/references.md."""
    refs: dict[str, tuple[str, str]] = {}
    for line in REFS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| anahtar") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"[A-Za-z][A-Za-z0-9-]+", cells[0]):
            refs[cells[0]] = (cells[1], cells[2])
    return refs


class Citations:
    """Numbers references in order of first citation."""

    def __init__(self, refs: dict[str, tuple[str, str]]) -> None:
        self.refs, self.order = refs, {}

    def number(self, key: str) -> int:
        if key not in self.refs:
            raise KeyError(f"citation {key!r} is not in thesis/references.md")
        return self.order.setdefault(key, len(self.order) + 1)

    def render(self, token: str) -> str:
        keys = [k.strip().lstrip("@") for k in token[2:-1].split(";")]
        return "[" + ", ".join(str(self.number(k)) for k in keys) + "]"


# ------------------------------------------------------------------ low-level helpers
def set_font(run, size: float = 12, bold: bool | None = None, italic: bool | None = None) -> None:
    run.font.name, run.font.size = FONT, Pt(size)
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_inline(p, text: str, cites: Citations, size: float = 12, bold: bool = False, italic: bool = False) -> None:
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            set_font(p.add_run(text[pos:m.start()]), size, bold, italic)
        tok = m.group(0)
        if tok.startswith("**"):
            add_inline(p, tok[2:-2], cites, size, True, italic)
        elif tok.startswith("[@"):
            set_font(p.add_run(cites.render(tok)), size, bold, italic)
        elif tok.startswith("[YAPILACAK"):
            r = p.add_run(tok)
            set_font(r, size, True, italic)
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        elif tok.startswith("`"):
            set_font(p.add_run(tok[1:-1]), size, bold, italic)
        elif tok[0] in "_^":
            r = p.add_run(tok[2:-1])
            set_font(r, size, bold, italic)
            r.font.subscript, r.font.superscript = tok[0] == "_", tok[0] == "^"
        else:
            add_inline(p, tok[1:-1], cites, size, bold, True)
        pos = m.end()
    if pos < len(text):
        set_font(p.add_run(text[pos:]), size, bold, italic)


def field(p, instr: str, placeholder: str = "") -> None:
    """Insert a complex field (TOC, PAGE, ...)."""
    def fc(kind: str):
        r = p.add_run()
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
        if kind == "begin":
            e.set(qn("w:dirty"), "true")
        r._r.append(e)
        return r
    fc("begin")
    r = p.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r._r.append(it)
    fc("separate")
    if placeholder:
        set_font(p.add_run(placeholder), 12)
    fc("end")


def page_break(doc) -> None:
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def table_borders(table) -> None:
    """Booktabs-like rules: top and bottom of the table, below the header row."""
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side, val in (("top", "single"), ("bottom", "single"), ("left", "nil"), ("right", "nil"),
                      ("insideH", "nil"), ("insideV", "nil")):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), val)
        if val == "single":
            e.set(qn("w:sz"), "8")
            e.set(qn("w:color"), "000000")
        b.append(e)
    tblPr.append(b)
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        cb = OxmlElement("w:tcBorders")
        e = OxmlElement("w:bottom")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:color"), "000000")
        cb.append(e)
        tcPr.append(cb)


# ------------------------------------------------------------------ document setup
def setup(doc) -> None:
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(2.5))
    sec.footer_distance = Cm(1.25)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    # tez: the sample uses single spacing (13.8 pt pitch for 12 pt Times) and one empty line (13.8 pt) between
    # paragraphs; the interim report kept 'multiple 1.15' (15.9 pt pitch)
    LS, GAP = (1.0, Pt(13.8)) if VARIANT == "tez" else (1.15, Pt(12))
    pf.line_spacing, pf.space_after, pf.space_before = LS, GAP, Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name in ("Heading 1", "Heading 2", "Heading 3"):
        h = doc.styles[name]
        rf = h.element.rPr.rFonts if h.element.rPr is not None and h.element.rPr.rFonts is not None else None
        if rf is not None:
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                rf.attrib.pop(qn(a), None)
        h.font.name, h.font.size, h.font.bold, h.font.italic = FONT, Pt(12), True, False
        h.font.color.rgb = None
        h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        h.paragraph_format.space_before = Pt(12 if name != "Heading 1" else 0)
        h.paragraph_format.space_after = GAP
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.line_spacing = LS
    for name in ("TabloBasligi", "SekilBasligi", "OnBaslik"):
        s = doc.styles.add_style(name, 1)
        s.base_style = st
        s.font.name, s.font.size = FONT, Pt(12)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        s.paragraph_format.space_after = Pt(6 if name == "TabloBasligi" else 12)
        s.paragraph_format.keep_with_next = name == "TabloBasligi"
    doc.styles["OnBaslik"].font.bold = True
    doc.styles["OnBaslik"].paragraph_format.space_after = Pt(18)
    for lvl in (1, 2, 3):
        try:
            t = doc.styles[f"TOC {lvl}"]
        except KeyError:
            t = doc.styles.add_style(f"TOC {lvl}", 1)
        t.font.name, t.font.size = FONT, Pt(12)
        t.paragraph_format.left_indent = Cm(0.4 * (lvl - 1))
        t.paragraph_format.space_after = Pt(6)


def footer_page(section, fmt: str, start: int | None, font: str) -> None:
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in list(fp.runs):
        r._r.getparent().remove(r._r)
    field(fp, "PAGE")
    for r in fp.runs:
        r.font.name, r.font.size = font, Pt(12)
    sectPr = section._sectPr
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    sectPr.append(pg)


# ------------------------------------------------------------------ content
def centered(doc, text: str, bold: bool = True, space_after: float = 0, cites: Citations | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    add_inline(p, text, cites or Citations({}), bold=bold)


def cover(doc, personal: dict) -> None:
    c = COVER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(40)
    p.paragraph_format.space_after = Pt(12)
    if LOGO.exists():
        p.add_run().add_picture(str(LOGO), width=Cm(2.0), height=Cm(2.0))   # ~2 cm square, as in the hand-edited copy
    else:
        add_inline(p, "[YAPILACAK: üniversite logosu]", Citations({}), size=10)
    for t in (c["university"], c["faculty"], c["department"]):
        centered(doc, t)
    centered(doc, "", space_after=60)
    centered(doc, c["kind"], space_after=60)
    centered(doc, c["title"], space_after=90)
    centered(doc, c["advisor"], bold=False, space_after=24)
    centered(doc, c["student"].format(student_no=personal["student_no"]), bold=False, space_after=150)
    centered(doc, c["place"], bold=False)


def copyright_page(doc) -> None:
    for _ in range(30):
        doc.add_paragraph().paragraph_format.space_after = Pt(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_inline(p, COPYRIGHT, Citations({}), bold=True)


def list_page(doc, title: str, instr: str, in_toc: bool) -> None:
    if in_toc:
        h = doc.add_heading(title, level=1)
    else:
        h = doc.add_paragraph(title, style="OnBaslik")
    for r in h.runs:
        set_font(r, 12, True)
    p = doc.add_paragraph()
    field(p, instr, "(Sayfa numaraları Word'de alanlar güncellenince oluşur.)")


def md_table(doc, rows: list[list[str]], cites: Citations) -> None:
    n = len(rows[0])
    t = doc.add_table(rows=len(rows), cols=n)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(t)
    tez = VARIANT == "tez"
    ci = re.compile(r"^(\**[^\s\[]+\**) (\[[^\]]+\])$")      # "0.828 [0.777, 0.874]" -> value / CI on two lines
    size = 12 if tez else 8.5 if n >= 5 else 10 if n == 4 else 11   # the sample's tables are 12 pt
    def width_of(v: str) -> int:
        v = re.sub(r"[*`]", "", v)
        m = ci.match(v) if tez else None
        return max(len(m.group(1)), len(m.group(2))) if m else len(v)
    lens = [max(width_of(r[j]) for r in rows) for j in range(n)]
    if n >= 5:
        lens[0] = min(lens[0], 16)          # long row labels may wrap; numeric cells should not
    widths = [max(1.8, 16.0 * w / sum(lens)) for w in lens]
    if tez and n >= 4:
        # 12 pt: give each value column room for its longest line (value or CI), the rest to the label column
        body_lens = [max(width_of(r[j]) for r in rows[1:]) for j in range(n)]
        widths = [0.0] + [max(2.2, 0.21 * body_lens[j]) for j in range(1, n)]
        widths[0] = max(3.0, 16.0 - sum(widths[1:]))
    elif tez:
        # narrow tables: no column narrower than its longest single word (e.g. "fixed200" must not wrap)
        words = [max(len(w) for r in rows for w in re.sub(r"[*`]", "", r[j]).split() or [""]) for j in range(n)]
        mins = [0.24 * w + 0.5 for w in words]
        widths = [max(w, m) for w, m in zip(widths, mins)]
        extra = sum(widths) - 16.0
        if extra > 0:   # take the excess from the widest column
            k = max(range(n), key=lambda j: widths[j] - mins[j])
            widths[k] -= extra
    widths = [w * 16.0 / sum(widths) for w in widths]
    t.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(layout)
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    for row in t.rows:
        for j, w in enumerate(widths):
            row.cells[j].width = Cm(w)
        if tez:   # a row must not break across pages (keeps wrapped rows, and so the table, together)
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.rows[i].cells[j]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = i < len(rows) - 1   # keep the table on one page
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            if tez:   # negative zero ("−0.000") is shown as "0.000"
                val = re.sub(r"[−-](0\.0+)(?!\d)", r"\1", val)
            m = ci.match(val) if tez and i > 0 else None
            if m:
                add_inline(p, m.group(1), cites, size=size)
                p.add_run().add_break()
                add_inline(p, m.group(2), cites, size=size)
            else:
                add_inline(p, val, cites, size=size, bold=(i == 0))
    after = doc.add_paragraph()
    after.paragraph_format.space_after = Pt(6)


def caption(doc, style: str, label: str, text: str, cites: Citations) -> None:
    p = doc.add_paragraph(style=style)
    r = p.add_run(label + " ")
    set_font(r, 12, True)
    add_inline(p, text, cites)


def references_section(doc, cites: Citations) -> None:
    for key, n in sorted(cites.order.items(), key=lambda x: x[1]):
        cit, url = cites.refs[key]
        if VARIANT == "tez":
            cit = author_year_style(cit)
            if key == "Thakur2021":   # acceptance note is not verified (thesis/references.md): cite as arXiv preprint
                cit = re.sub(r"\s*\(NeurIPS[^)]*belirtiliyor\)", "", cit).replace("arXiv:2104.08663", "arXiv ön baskısı, arXiv:2104.08663")
            if cit.startswith("Model kartı:"):
                url = f"{url}. Erişim tarihi: 4 Kasım 2026."
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_inline(p, f"[{n}] {cit} {url}", Citations(cites.refs))


def cv_section(doc, rows: list) -> None:
    """Two columns like the sample: label left, one or more value lines right, no borders, single spacing."""
    t = doc.add_table(rows=len(rows), cols=2)
    t.autofit = False
    for j, w in enumerate((Cm(4.2), Cm(11.8))):
        t.columns[j].width = w
    for i, (label, lines) in enumerate(rows):
        t.rows[i].cells[0].width, t.rows[i].cells[1].width = Cm(4.2), Cm(11.8)
        p = t.rows[i].cells[0].paragraphs[0]
        p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_inline(p, label, Citations({}))
        cell = t.rows[i].cells[1]
        for k, line in enumerate(lines):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_inline(p, line, Citations({}))


def body(doc, md: str, cites: Citations, start_body, cv_rows: list) -> None:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    i, pending_table, chapter_started = 0, None, False
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s.startswith("# ") and not chapter_started:
            start_body()                       # new section with arabic page numbers
            chapter_started = True
        elif s.startswith("# ") or s.startswith("#! "):
            page_break(doc)
        if s.startswith("#! "):
            h = doc.add_heading(s[3:].strip(), level=1)
            i += 1
            continue
        m = re.match(r"^(#{1,3}) (.*)", s)
        if m:
            h = doc.add_heading(level=len(m.group(1)))
            add_inline(h, m.group(2).strip(), cites, bold=True)
            i += 1
            continue
        if s.startswith("::tablo"):
            no, cap = [x.strip() for x in s[len("::tablo"):].split("|", 1)]
            caption(doc, "TabloBasligi", f"Tablo {no}", cap, cites)
            i += 1
            continue
        if s.startswith("::sekil"):
            no, path, cap = [x.strip() for x in s[len("::sekil"):].split("|", 2)]
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_after = Pt(4)
            p.add_run().add_picture(str(ROOT / path), width=Cm(15.0))
            caption(doc, "SekilBasligi", f"Şekil {no}", cap, cites)
            i += 1
            continue
        if s.startswith("::denklem"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(p, s[len("::denklem"):].strip(), cites, italic=True)
            i += 1
            continue
        if s.startswith("::yapilacak"):
            p = doc.add_paragraph()
            r = p.add_run("YAPILACAK: ")
            set_font(r, 12, True)
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            add_inline(p, s[len("::yapilacak"):].strip(), cites)
            for r in p.runs:
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            i += 1
            continue
        if s == "::kaynakca":
            references_section(doc, cites)
            i += 1
            continue
        if s == "::ozgecmis":
            cv_section(doc, cv_rows)
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-+", c) for c in cells):
                    rows.append(cells)
                i += 1
            md_table(doc, rows, cites)
            continue
        lm = re.match(r"^(\s*)(-|\d+\.) (.*)", ln)
        if lm:
            indent, marker, text = len(lm.group(1)), lm.group(2), lm.group(3)
            i += 1
            while i < len(lines) and lines[i].strip() and re.match(r"^\s{2,}\S", lines[i]) \
                    and not re.match(r"^\s*(-|\d+\.) ", lines[i]):
                text += " " + lines[i].strip()
                i += 1
            p = doc.add_paragraph()
            lvl = 1 if indent >= 2 else 0
            p.paragraph_format.left_indent = Cm(0.9 + 0.8 * lvl)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            nxt = lines[i] if i < len(lines) else ""
            p.paragraph_format.space_after = Pt(4) if re.match(r"^\s*(-|\d+\.) ", nxt) else Pt(12)
            set_font(p.add_run(("•" if marker == "-" else ("–" if lvl else marker)) + "  "), 12)
            if marker == "-":
                p.runs[0].text = ("–" if lvl else "•") + "  "
            if VARIANT == "tez":
                # a tab to the hanging indent: justified lines would otherwise stretch the space after the bullet
                p.runs[0].text = p.runs[0].text.rstrip("\u00a0 ") + "\t"
                p.paragraph_format.tab_stops.add_tab_stop(p.paragraph_format.left_indent)
                if p.paragraph_format.space_after == Pt(12):
                    p.paragraph_format.space_after = Pt(13.8)
            add_inline(p, text, cites)
            continue
        buf = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|::|\||\s*(-|\d+\.) )", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        p = doc.add_paragraph()
        text = " ".join(buf)
        if VARIANT == "tez" and re.search(r"(?:src|scripts|docs|configs|queries|reports)/\S", text):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT   # long unbreakable paths (Ek B) would open wide gaps when justified
        add_inline(p, text, cites)


TITLE = {"ara": "Yasal Metinler Üzerinde Semantik Arama – Ara Rapor", "tez": "Yasal Metinler Üzerinde Semantik Arama"}
VARIANT = "ara"   # set in main(): "ara" (interim report, as submitted) or "tez" (final thesis)


def select_variant(md: str, variant: str) -> str:
    """Keep only the lines meant for this variant.

    `::ara-start` … `::ara-end` / `::tez-start` … `::tez-end` mark blocks; a line starting with `::ara ` or
    `::tez ` belongs to that variant only (the prefix is removed). Everything else is shared."""
    out, skip = [], None
    for line in md.splitlines():
        s = line.strip()
        m = re.fullmatch(r"::(ara|tez)-(start|end)", s)
        if m:
            skip = (m.group(1) != variant) if m.group(2) == "start" else None
            continue
        if skip:
            continue
        m = re.match(r"::(ara|tez) (.*)", line)
        if m:
            if m.group(1) == variant:
                out.append(m.group(2))
            continue
        out.append(line)
    return "\n".join(out)


def author_year_style(cit: str) -> str:
    """'First Last, First M. Last. *Title.* Venue, 2020. DOI …' -> 'Last, F., Last, F. M. (2020). *Title.* Venue, 2020. DOI …'
    (sample thesis style: surname first, year in parentheses after the authors). Entries without an author list
    (model cards, repository pages) are returned unchanged."""
    m = re.match(r"^(?P<authors>[^*]+?)\.\s+(?P<title>\*[^*]+\*)\s*(?P<rest>.*)$", cit)
    if not m or ":" in m.group("authors"):
        return cit
    years = re.findall(r"(?<![\d.:/])(19\d\d|20\d\d)(?!\d|\.\d)", m.group("rest"))   # skips arXiv ids like 1901.04085
    names = []
    for a in [x.strip() for x in m.group("authors").split(",") if x.strip()]:
        parts = a.split()
        if len(parts) < 2:
            names.append(a)
            continue
        initials = " ".join(p[:-1] + "." if p.endswith(".") and len(p) <= 4 else
                            "-".join(q[0] + "." for q in p.split("-")) for p in parts[:-1])
        names.append(f"{parts[-1]}, {initials}")
    authors = ", ".join(names)
    if years:
        # the year now stands after the authors; drop the venue's trailing ", 2020" duplicate
        rest = re.sub(rf",\s*{years[0]}(?=[.\s]|$)", "", m.group("rest"))
        return f"{authors} ({years[0]}). {m.group('title')} {rest}".strip()
    return f"{authors.rstrip('.')}. {m.group('title')} {m.group('rest')}".strip()


def build(private: bool) -> Path:
    """Public build (placeholders for personal data) -> OUT; private build (thesis/ara_rapor_kisisel.json) -> OUT_PRIVATE.
    For the 'tez' variant the file name is tez.docx in the same folders."""
    if private:
        if not PRIVATE.exists():
            sys.exit(f"--private needs {PRIVATE.relative_to(ROOT)} (git-ignored personal data)")
        personal = json.loads(PRIVATE.read_text(encoding="utf-8"))
        out = OUT_PRIVATE
    else:
        personal, out = PUBLIC_PERSONAL, OUT
    if VARIANT == "tez":
        out = out.with_name("tez.docx")
    doc = docx.Document()
    setup(doc)
    cites = Citations(load_references())
    cover(doc, personal)
    # front matter (roman numbers)
    front = doc.add_section(WD_SECTION.NEW_PAGE)
    # the sample uses the same font for roman and arabic page numbers; the interim report kept Times for roman
    footer_page(front, "lowerRoman", 1, "Arial" if VARIANT == "tez" else FONT)
    doc.sections[0].footer.is_linked_to_previous = False
    copyright_page(doc)
    page_break(doc)
    list_page(doc, "İÇİNDEKİLER", 'TOC \\o "1-3" \\h \\z \\u', in_toc=False)
    page_break(doc)
    list_page(doc, "TABLO LİSTESİ", 'TOC \\h \\z \\t "TabloBasligi;1"', in_toc=True)
    page_break(doc)
    list_page(doc, "ŞEKİL LİSTESİ", 'TOC \\h \\z \\t "SekilBasligi;1"', in_toc=True)

    def start_body() -> None:
        sec = doc.add_section(WD_SECTION.NEW_PAGE)
        footer_page(sec, "decimal", 1, "Arial")

    md = select_variant(SRC.read_text(encoding="utf-8"), VARIANT)
    # the front-matter text sections (Önsöz, Özet, Abstract) come before chapter 1 in the source
    body(doc, md, cites, start_body, personal["cv"])
    out.parent.mkdir(parents=True, exist_ok=True)
    set_core(doc, title=TITLE[VARIANT])
    doc.save(str(out))
    return out


def update_fields_and_pdf(path: Path) -> Path:
    """Open in Word via PowerShell COM (Windows), update all fields/TOCs, save, export a PDF next to it."""
    import subprocess
    pdf = path.with_suffix(".pdf")
    ps = (
        "$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
        f"$d = $w.Documents.Open('{path}'); "
        "foreach ($t in $d.TablesOfContents) { [void]$t.Update() }; [void]$d.Fields.Update(); "
        "foreach ($t in $d.TablesOfContents) { [void]$t.Update() }; "
        # the sample's table and figure lists are not bold (Word copies the bold caption label into the list)
        + ("for ($i = 2; $i -le $d.TablesOfContents.Count; $i++) { $d.TablesOfContents.Item($i).Range.Font.Bold = 0 }; "
           if VARIANT == "tez" else "") +
        "$d.Save(); "
        f"$d.ExportAsFixedFormat('{pdf}', 17, $false, 0, 0, 1, 1, 0, $true); $d.Close($false); $w.Quit()"
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], check=True)
    patch_docx_core(path, title=TITLE[VARIANT])   # Word sets "last modified by" to the local profile on save
    return pdf


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-fields", action="store_true", help="update fields in Word and export a PDF")
    ap.add_argument("--private", action="store_true",
                    help="fill personal data from thesis/ara_rapor_kisisel.json; write to reports/private/ (git-ignored)")
    ap.add_argument("--variant", choices=["ara", "tez"], default="ara",
                    help="ara = interim report (as submitted); tez = final thesis (ara-only parts removed)")
    args = ap.parse_args()
    global VARIANT
    VARIANT = args.variant
    out = build(args.private)
    print("written:", out)
    if args.update_fields:
        print("pdf:", update_fields_and_pdf(out))


if __name__ == "__main__":
    sys.exit(main())
