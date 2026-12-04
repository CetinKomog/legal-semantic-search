"""One-page Turkish cover note for the lawyer who fills a blinded judging sheet.

Reads counts from <run>/key/key.json (never shows any system information) and writes
<run>/for_lawyer/kapak_notu.docx.

Usage: python scripts/make_judging_cover.py --run data/judging/<name>
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from legal_search.docmeta import AUTHOR, patch_docx_core, set_core  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    args = ap.parse_args()
    key = json.loads((args.run / "key" / "key.json").read_text(encoding="utf-8"))
    n_rows, n_q = len(key["pool"]), len(key["queries"])
    per_q = Counter(r["qid"] for r in key["pool"])
    synthetic = key["corpus"]["synthetic"]

    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(11.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.paragraph_format.space_after = Pt(5)
    st.paragraph_format.line_spacing = 1.1

    def para(text: str = "", bold_lead: str = "", color: RGBColor | None = None, size: float | None = None):
        p = d.add_paragraph()
        if bold_lead:
            r = p.add_run(bold_lead)
            r.bold = True
            if color is not None:
                r.font.color.rgb = color
        r = p.add_run(text)
        if size:
            for run in p.runs:
                run.font.size = Pt(size)
        return p

    t = d.add_paragraph()
    r = t.add_run("Değerlendirme formu – nasıl doldurulur?")
    r.bold, r.font.size = True, Pt(16)
    para("Merhaba, yazdığınız sorular için arama sistemi kararlar buldu. Sizden yalnızca, her kararın "
         "sorunuzun konusuyla örtüşüp örtüşmediğine bakmanızı rica ediyorum.")
    if synthetic:
        para(" Bu kararlar SENTETİKTİR (yapay olarak üretilmiştir), gerçek Yargıtay kararı değildir. "
             "Esas/karar numaraları, tarihler ve taraflar uydurmadır. Kararın hukuken doğru olup olmadığını "
             "veya sonucunu değerlendirmenize gerek yok.", bold_lead="Önemli:", color=RGBColor(0xB0, 0, 0))
    para(" Her satırda bir sorunuz ve bir kararın kısa bir parçası var. Satırın 'Puan (0/1/2)' "
         "hücresine şu puanlardan birini yazın:", bold_lead="Ne yapacaksınız?")
    for lead, txt in (("2 = ", "Kararın konusu, sorunuzun konusuyla aynı hukuki mesele."),
                      ("1 = ", "Kısmen örtüşüyor: yakın veya bağlantılı bir mesele, ama tam sorunuzun konusu değil."),
                      ("0 = ", "Farklı bir mesele (kelimeler benzese bile).")):
        p = para(txt, bold_lead=lead)
        p.paragraph_format.left_indent = Cm(0.8)
    para(" Formun içindeki talimatta 'emsal olarak kullanırdım' ifadesi geçer. Kararlar yapay olduğu için "
         "bu formda yukarıdaki konu örtüşmesi tanımlarını esas alın.", bold_lead="Not:")
    para(" Sorularınızdan bazılarının konusu sistemdeki yapay kararlarda hiç bulunmayabilir. O zaman o "
         "sorunun bütün satırlarına 0 vermek doğru cevaptır; bu da sistem için değerli bir bilgidir.",
         bold_lead="Hiç uygun karar yoksa:")
    para(" Kararları hangi yöntemin bulduğu gizlidir ve satırlar karışık sıradadır. Bu bilerek yapıldı; "
         "sıraya veya numaralara anlam yüklemeyin.", bold_lead="Sıra ve gizlilik:")
    para(" Excel dosyasını (degerlendirme_formu.xlsx) doldurmanız en kolayıdır; puan hücresinde 0/1/2 "
         "seçebileceğiniz bir liste var. Word'ü tercih ederseniz degerlendirme_formu.docx dosyasını doldurun. "
         "Yalnızca birini doldurun.", bold_lead="Hangi dosya?")
    para(" Puanı 'İlgili Parça' sütunundaki metne bakarak verebilirsiniz. Emin olmadığınızda kararın "
         "tamamını belgeler.docx dosyasında aynı Belge Kodu ile bulun (Word'de Ctrl+F). Bütün kararları "
         "okumanız gerekmez.", bold_lead="Parça mı, tam metin mi?")
    para(f" Toplam {n_rows} satır, {n_q} soru (soru başına {min(per_q.values())}–{max(per_q.values())} satır). "
         "Tek oturumda bitirmek zorunda değilsiniz; her oturumda 2–3 soru yeterlidir. Aynı karar birden çok "
         "soruda görünebilir; her soru için ayrı puan verin.", bold_lead="Ne kadar iş?")
    para(" Boş satır bırakmayın. Emin değilseniz düşük puanı seçip 'Not' sütununa kısa bir açıklama yazın. "
         "Soru metinlerini değiştirmeyin.", bold_lead="Kurallar:")
    para(" Doldurduğunuz dosyayı bana geri gönderin. Puanlarınız yalnızca bu çalışmanın değerlendirmesinde, "
         "benim bilgisayarımda kullanılır; hiçbir dış servise gönderilmez.", bold_lead="Bitince:")
    para("Katkınız için çok teşekkür ederim.")
    p = para("Çetin")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    out = args.run / "for_lawyer" / "kapak_notu.docx"
    set_core(d, title="Değerlendirme formu – nasıl doldurulur?")
    d.save(str(out))
    print("written:", out)


if __name__ == "__main__":
    main()
