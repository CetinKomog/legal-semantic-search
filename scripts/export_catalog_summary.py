"""Short Word summary of the synthetic catalogue for the lawyer: 8 legal areas, 24 issues, one Turkish line each.

Source: docs/catalog_for_review.md (area headings "## ..." and issue headings "### `id` – title").
Output: reports/katalog.docx

Usage: python scripts/export_catalog_summary.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from legal_search.docmeta import AUTHOR, patch_docx_core, set_core  # noqa: E402


def main() -> None:
    md = (ROOT / "docs" / "catalog_for_review.md").read_text(encoding="utf-8")
    areas: list[tuple[str, list[str]]] = []
    for line in md.splitlines():
        if line.startswith("## ") and not line.startswith("## İnceleme") and not line.startswith("## Tuzak"):
            areas.append((line[3:].strip(), []))
        m = re.match(r"^### `[a-z_]+` – (.*)$", line)
        if m and areas:
            t = m.group(1).strip()
            areas[-1][1].append(t[0].upper() + t[1:])
    areas = [(a, items) for a, items in areas if items]
    n_issues = sum(len(i) for _, i in areas)
    assert len(areas) == 8 and n_issues == 24, (len(areas), n_issues)

    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.3)
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(11.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.paragraph_format.space_after = Pt(3)

    t = d.add_paragraph()
    r = t.add_run("Sistemdeki konular (8 hukuk alanı, 24 konu)")
    r.bold, r.font.size = True, Pt(15)
    p = d.add_paragraph()
    r = p.add_run("Bu liste, arama sisteminin denendiği SENTETİK (yapay) kararların konularıdır; gerçek Yargıtay "
                  "kararları değildir. Bir sorunun konusu bu listede yoksa, sistemin o soru için uygun karar "
                  "bulması beklenmez.")
    r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    p.paragraph_format.space_after = Pt(10)
    for area, items in areas:
        h = d.add_paragraph()
        h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(8), Pt(2)
        hr = h.add_run(area)
        hr.bold = True
        for it in items:
            q = d.add_paragraph(f"•  {it}")
            q.paragraph_format.left_indent = Cm(0.6)
    out = ROOT / "reports" / "katalog.docx"
    set_core(d, title="Sistemdeki konular")
    d.save(str(out))
    print("written:", out, f"({len(areas)} areas, {n_issues} issues)")


if __name__ == "__main__":
    main()
