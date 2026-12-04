"""Text normalization and tokenization for Turkish legal text."""

from __future__ import annotations

import re

_TR_ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_TOKEN_RE = re.compile(r"\w+", re.UNICODE)
_HYPHEN_BREAK_RE = re.compile(r"(\w)-\n(\w)")
_WS_RE = re.compile(r"[ \t]+")


def tr_lower(text: str) -> str:
    """Lowercase with Turkish dotted/dotless i rules."""
    return text.replace("I", "ı").replace("İ", "i").lower()


def clean(text: str) -> str:
    """Undo PDF-style hyphenated line breaks and collapse runs of spaces."""
    return _WS_RE.sub(" ", _HYPHEN_BREAK_RE.sub(r"\1\2", text))


# Rule-based Turkish suffix stripper (inflectional suffixes only; longest match first, repeated).
# Deliberately small: case, plural, possessive and common copula endings, on diacritic-bearing text.
_SUFFIXES = sorted({
    "larının", "lerinin", "larını", "lerini", "larına", "lerine", "larında", "lerinde", "larından",
    "lerinden", "ların", "lerin", "ları", "leri", "lar", "ler",
    "ının", "inin", "unun", "ünün", "nın", "nin", "nun", "nün", "ın", "in", "un", "ün",
    "sının", "sinin", "sını", "sini", "sına", "sine", "sında", "sinde", "sı", "si", "su", "sü",
    "ndan", "nden", "dan", "den", "tan", "ten", "nda", "nde", "da", "de", "ta", "te",
    "yla", "yle", "la", "le", "ya", "ye", "na", "ne", "yı", "yi", "yu", "yü", "nı", "ni", "nu", "nü",
    "dır", "dir", "dur", "dür", "tır", "tir", "tur", "tür", "mış", "miş", "muş", "müş",
}, key=len, reverse=True)


def strip_suffixes(word: str, min_stem: int = 4) -> str:
    """Repeatedly remove the longest matching inflectional suffix while the stem stays >= min_stem."""
    changed = True
    while changed:
        changed = False
        for suf in _SUFFIXES:
            if word.endswith(suf) and len(word) - len(suf) >= min_stem:
                word, changed = word[: -len(suf)], True
                break
    return word


_SNOWBALL = None


def _snowball_stem(words: list[str]) -> list[str]:
    global _SNOWBALL
    if _SNOWBALL is None:
        import snowballstemmer  # optional dependency, only for the stemming comparison

        _SNOWBALL = snowballstemmer.stemmer("turkish")
    return _SNOWBALL.stemWords(words)


def tokenize(text: str, fold_diacritics: bool = True, stem_prefix: int | None = 5, min_len: int = 2,
             stemmer: str | None = None) -> list[str]:
    """Lowercase, optionally stem, optionally fold diacritics, split on non-word chars, optionally truncate.

    stem_prefix=5 is the "F5" truncation stemmer, a strong simple baseline for
    agglutinative Turkish (kira, kiracı, kiracının -> kirac / kira).
    stemmer: None, "suffix" (rule-based `strip_suffixes`) or "snowball" (Snowball Turkish);
    applied before diacritic folding, and before stem_prefix truncation if both are set.
    """
    t = tr_lower(clean(text))
    tokens = [w for w in _TOKEN_RE.findall(t) if len(w) >= min_len]
    if stemmer == "suffix":
        tokens = [strip_suffixes(w) for w in tokens]
    elif stemmer == "snowball":
        tokens = _snowball_stem(tokens)
    elif stemmer is not None:
        raise ValueError(f"unknown stemmer {stemmer!r}")
    if fold_diacritics:
        tokens = [w.translate(_TR_ASCII) for w in tokens]
    if stem_prefix:
        tokens = [w[:stem_prefix] for w in tokens]
    return tokens
