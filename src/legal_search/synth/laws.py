"""Statute names and citation formatting with realistic surface variation.

Templates mark citations as [[LAW ARTICLE]], e.g. [[TBK 315]] or [[IK 25/II]].
Each occurrence is rendered with a randomly chosen citation style, mimicking the
inconsistent citation formats found in real decisions.
"""

from __future__ import annotations

import re

import numpy as np

# key -> (full name with number, abbreviation, abbreviation with dots, genitive suffix of abbrev)
LAWS: dict[str, tuple[str, str, str, str]] = {
    "TBK": ("6098 sayılı Türk Borçlar Kanunu", "TBK", "T.B.K.", "'nın"),
    "TMK": ("4721 sayılı Türk Medeni Kanunu", "TMK", "T.M.K.", "'nın"),
    "IK": ("4857 sayılı İş Kanunu", "İş Kanunu", "4857 s. İş K.", "'nun"),
    "IK1475": ("1475 sayılı İş Kanunu", "1475 sayılı Kanun", "1475 s. Yasa", "'un"),
    "KTK": ("2918 sayılı Karayolları Trafik Kanunu", "KTK", "K.T.K.", "'nın"),
    "TKHK": ("6502 sayılı Tüketicinin Korunması Hakkında Kanun", "6502 sayılı Kanun", "TKHK", "'un"),
    "IIK": ("2004 sayılı İcra ve İflas Kanunu", "İİK", "İ.İ.K.", "'nın"),
    "TCK": ("5237 sayılı Türk Ceza Kanunu", "TCK", "T.C.K.", "'nın"),
    "CMK": ("5271 sayılı Ceza Muhakemesi Kanunu", "CMK", "C.M.K.", "'nın"),
    "HMK": ("6100 sayılı Hukuk Muhakemeleri Kanunu", "HMK", "H.M.K.", "'nın"),
}

_CITE_RE = re.compile(r"\[\[(\w+) ([\w/.]+)\]\]")


def format_citation(law: str, article: str, rng: np.random.Generator) -> str:
    """Render one citation in one of several styles seen in practice."""
    full, abbr, dotted, gen = LAWS[law]
    full_gen = "'nun" if full.endswith("Kanunu") else "'un"
    styles = [
        f"{abbr}{gen} {article}. maddesi",
        f"{full}{full_gen} {article}. maddesi",
        f"{abbr} m. {article}",
        f"{dotted} {article}. md.",
        f"{full}{full_gen} {article}. maddesi hükmü",
    ]
    return styles[int(rng.integers(len(styles)))]


def render_citations(text: str, rng: np.random.Generator) -> str:
    """Replace every [[LAW ARTICLE]] marker in text with a formatted citation."""
    return _CITE_RE.sub(lambda m: format_citation(m.group(1), m.group(2), rng), text)
