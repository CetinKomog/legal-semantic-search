"""Export the issue catalog as a readable Turkish document for lawyer review.

Usage: python scripts/export_catalog_review.py  ->  docs/catalog_for_review.md
The output is generated from src/legal_search/synth/catalog.py, so it always matches
what the generator actually uses. (This file is Turkish on purpose: its reader is a lawyer.)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_search.synth.catalog import DOMAINS, ISSUES, TRAP_PAIRS  # noqa: E402
from legal_search.synth.laws import LAWS  # noqa: E402

DOMAIN_TR = {"is": "İş Hukuku", "kira": "Kira Hukuku", "aile": "Aile Hukuku",
             "trafik": "Trafik Kazası Tazminatı", "tuketici": "Tüketici Hukuku",
             "icra": "İcra ve İflas Hukuku", "ceza": "Ceza Hukuku", "miras": "Miras Hukuku"}
QTYPE_TR = {"fact_narrative": "Olay anlatımı", "concept": "Kavram", "citation": "Madde atıflı",
            "lay_paraphrase": "Halk dili (hukuki terim içermez)"}
CITE_RE = re.compile(r"\[\[(\w+) ([\w/.]+)\]\]")
PLAIN_CITE_RE = re.compile(r"(6502 sayılı Kanun'un \d+\. maddesi|\d{2}\.\d{2}\.\d{4} tarihli ve [\d/]+ sayılı İçtihadı Birleştirme Kararı)")


def citations(texts: list[str]) -> list[str]:
    found: list[str] = []
    for t in texts:
        for law, art in CITE_RE.findall(t):
            found.append(f"{LAWS[law][0]} m. {art}")
        found += PLAIN_CITE_RE.findall(t)
    return sorted(set(found))


def readable(t: str) -> str:
    return CITE_RE.sub(lambda m: f"{LAWS[m.group(1)][1]} m. {m.group(2)}", t)


def main() -> None:
    out: list[str] = [
        "# Konu kataloğu – hukukçu incelemesi için",
        "",
        "Bu belge, sentetik (yapay) karar üreticisinin kullandığı hukuki içeriğin okunabilir özetidir. "
        "`src/legal_search/synth/catalog.py` dosyasından otomatik üretilir.",
        "",
        "**Belgeler gerçek Yargıtay kararı değildir.** Esas/karar numaraları, tarihler, taraf baş harfleri ve "
        "tutarlar rastgeledir. Şablonlardaki `{şehir}`, `{tutar}` gibi alanlar üretim sırasında doldurulur.",
        "",
        "## İnceleme sırasında özellikle bakılması rica edilen noktalar",
        "",
        "1. Kanun maddesi atıfları doğru mu, güncel mi? (madde numarası, fıkra)",
        "2. Gerekçe metinleri hukuken doğru ve Yargıtay üslubuna uygun mu?",
        "3. Daire ve ilk derece mahkemesi eşleştirmeleri makul mü? (Daire iş bölümü yıllara göre değiştiği için basitleştirildi.)",
        "4. Sorgular bir hukukçunun gerçekten yazacağı türden mi? Eksik/yapay olanlar hangileri?",
        "5. Her konunun 'ilgili belge' tanımı doğru mu? (Aynı konudaki karar = tam ilgili; konu yalnızca ikincil ise = kısmen ilgili)",
        "6. 'Tuzak' eşleşmeleri (aynı kelime, farklı anlam) gerçekte karşılaşılan karışıklıkları yansıtıyor mu?",
        "",
        "Notlarınızı doğrudan bu dosyaya, ilgili konunun altına yazabilirsiniz.",
        "",
        f"Toplam: {len(DOMAINS)} alan, {len(ISSUES)} konu, {len(TRAP_PAIRS)} tuzak eşleşmesi.",
        "",
    ]
    for domain in DOMAINS:
        out += [f"## {DOMAIN_TR[domain]}", ""]
        for issue in (i for i in ISSUES if i.domain == domain):
            texts = list(issue.facts + issue.defenses + issue.reasoning)
            out += [
                f"### `{issue.issue_id}` – {issue.subject}",
                "",
                f"- **Yargıtay dairesi:** {', '.join(issue.chambers)}",
                f"- **İlk derece mahkemesi:** {', '.join(f.replace('{city} {n}. ', '') for f in issue.first_instance)}",
            ]
            if issue.crime:
                out.append(f"- **Suç (başlıkta):** {issue.crime}")
            out += [
                f"- **Atıf yapılan hükümler:** {'; '.join(citations(texts)) or '—'}",
                f"- **Birlikte görülebilen konular:** {', '.join(issue.co_issues) or '—'}",
                "",
                "**Olay (dava dilekçesi) varyantları:**",
                "",
                *[f"{n}. {readable(t)}" for n, t in enumerate(issue.facts, 1)],
                "",
                "**Savunma varyantları:**",
                "",
                *[f"{n}. {readable(t)}" for n, t in enumerate(issue.defenses, 1)],
                "",
                "**Gerekçe paragrafları:**",
                "",
                *[f"{n}. {readable(t)}" for n, t in enumerate(issue.reasoning, 1)],
                "",
                "**Sorgular:**",
                "",
            ]
            for qtype, qs in issue.queries.items():
                out += [f"- *{QTYPE_TR[qtype]}:* {q}" for q in qs]
            out += ["", "> İnceleme notu: ", ""]
    out += ["## Tuzak eşleşmeleri (aynı kelimeler, farklı konu)", "",
            "Aşağıdaki sorgular **hedef konu** ile ilgilidir; ancak kelimeleri **tuzak konudaki** kararlarda da "
            "(başka anlamda) geçer. Tuzak kararlar ilgisiz kabul edilir.", ""]
    for p in TRAP_PAIRS:
        out += [f"### Hedef: `{p.target_issue}` – Tuzak: `{p.trap_issue}`", "", "Sorgular:", "",
                *[f"- {q}" for q in p.queries], "",
                "Tuzak kararlara eklenen paragraf(lar):", "",
                *[f"- {readable(t)}" for t in p.injection], "", "> İnceleme notu: ", ""]
    path = ROOT / "docs" / "catalog_for_review.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
