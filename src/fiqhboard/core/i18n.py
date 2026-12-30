"""The interface in the reader's language — the same system as isnady's (its core/i18n.py, trimmed).

Every text the window shows is written in English in the code and passed through t():

    t("Glossary")                                  → "Sözlük" in Turkish
    t("{n} questions", n=7)                        → the template translated, then filled

The English text IS the key: a catalog is one JSON file per language in fiqhboard/assets/i18n/<code>.json,
{"English text": "translation"}. A text a catalog does not have yet is shown in English, so a half-translated
language still works (coverage() says how much is done).

Two languages, as in isnady (and nineteen interface languages): the interface (this module; menus, pages, buttons) and the content (the questions,
answers, notes and definitions of the data, in English, Turkish or Arabic: config "content.language").

What is never translated: the Arabic of the sources, the titles of the works, a school's own terms (farḍ, wājib,
sharṭ …) — they are explained in the reader's language, the term itself kept.

Qt-free: the window and the command line read the same catalogs.
Tools: python tools/i18n.py extract (every t("…") in the code → assets/i18n/en.json),
       python tools/i18n.py check (what each language still lacks).
"""

from __future__ import annotations

import json
import string
from functools import lru_cache
from pathlib import Path

I18N_DIR = Path(__file__).resolve().parent.parent / "assets" / "i18n"

# code → (its own name, its English name, written right to left)
LANGUAGES: dict[str, tuple[str, str, bool]] = {          # the interface languages of isnady
    "en": ("English", "English", False),
    "tr": ("Türkçe", "Turkish", False),
    "ar": ("العربية", "Arabic", True),
    "fa": ("فارسی", "Persian", True),
    "ur": ("اردو", "Urdu", True),
    "de": ("Deutsch", "German", False),
    "fr": ("Français", "French", False),
    "es": ("Español", "Spanish", False),
    "pt": ("Português", "Portuguese", False),
    "ru": ("Русский", "Russian", False),
    "id": ("Bahasa Indonesia", "Indonesian", False),
    "ms": ("Bahasa Melayu", "Malay", False),
    "az": ("Azərbaycanca", "Azerbaijani", False),
    "uz": ("Oʻzbekcha", "Uzbek", False),
    "bn": ("বাংলা", "Bengali", False),
    "bs": ("Bosanski", "Bosnian", False),
    "sq": ("Shqip", "Albanian", False),
    "kk": ("Қазақша", "Kazakh", False),
    "sw": ("Kiswahili", "Swahili", False),
}

_current = "en"


@lru_cache(maxsize=None)
def catalog(code: str) -> dict[str, str]:
    """The translations of one language ({} for English or a language without a file)."""
    if code == "en":
        return {}
    try:
        data = json.loads((I18N_DIR / f"{code}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, str) and v and not k.startswith("@")}


@lru_cache(maxsize=1)
def source() -> tuple[str, ...]:
    """Every English text of the interface (assets/i18n/en.json, written by tools/i18n.py extract)."""
    try:
        data = json.loads((I18N_DIR / "en.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ()
    return tuple(k for k in data if not k.startswith("@"))


def coverage(code: str) -> float:
    """The share of the interface translated into a language (1.0 for English)."""
    if code == "en":
        return 1.0
    keys = source()
    if not keys:
        return 0.0
    have = catalog(code)
    return sum(1 for k in keys if k in have) / len(keys)


def set_language(code: str) -> None:
    global _current
    _current = code if code in LANGUAGES else "en"


def language() -> str:
    return _current


def rtl(code: str | None = None) -> bool:
    return LANGUAGES.get(code or _current, ("", "", False))[2]


class _Keep(dict):
    """A template's {name} the caller did not give stays as it is, never an error."""

    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def _fill(text: str, values: dict) -> str | None:
    if not values:
        return text
    try:
        return string.Formatter().vformat(text, (), _Keep(values))
    except (ValueError, IndexError, KeyError, TypeError, AttributeError):
        return None


def t(text: str, /, **values) -> str:
    """text in the interface language, its {fields} filled from values. A translation that does not fill is
    shown in English."""
    translated = catalog(_current).get(text) if _current != "en" else None
    if translated:
        out = _fill(translated, values)
        if out is not None:
            return out
    out = _fill(text, values)
    return text if out is None else out


tr = t          # the name the window uses: "t" is often a local name there


def n_(one: str, many: str, n: int, /, **values) -> str:
    """The singular or the plural template by n (n is passed to the template as {n})."""
    return t(one if n == 1 else many, n=n, **values)


def N_(text: str, /) -> str:
    """Marks a text for the catalog where it is defined (a table at module level), translated where it is shown."""
    return text
