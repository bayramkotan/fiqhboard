"""Colour and layout for the command line, without Qt and without any package beyond the standard library.

Colour is on when the output is a terminal, and off when it is piped or redirected, when NO_COLOR is set
(https://no-color.org), when TERM is "dumb", or with --color never / --no-color. FORCE_COLOR or --color always
turns it on everywhere. The colours of the four schools are the window's.
"""

import os
import shutil
import sys
import textwrap
import unicodedata

_ON = False

RESET = "\033[0m"
_CODES = {
    "bold": "1", "dim": "2", "italic": "3", "under": "4",
    "red": "38;5;167", "green": "38;5;71", "amber": "38;5;178", "blue": "38;5;68", "grey": "38;5;245",
    "gold": "38;5;179", "ink": "38;5;252", "cyan": "38;5;73",
    "hanafi": "38;5;68", "maliki": "38;5;71", "shafii": "38;5;140", "hanbali": "38;5;173",
    "agree": "38;5;71", "differ": "38;5;178",
}


def setup(mode: str | None = None) -> bool:
    """Decide once whether to colour: mode is auto (the default), always or never."""
    global _ON
    mode = mode or "auto"
    if mode == "never":
        _ON = False
    elif mode == "always" or os.environ.get("FORCE_COLOR"):
        _ON = True
    else:
        _ON = (hasattr(sys.stdout, "isatty") and sys.stdout.isatty() and "NO_COLOR" not in os.environ
               and os.environ.get("TERM") != "dumb")
    if _ON and os.name == "nt":
        _windows_vt()
    return _ON


def enabled() -> bool:
    return _ON


def _windows_vt() -> None:
    """Windows 10 and later understand the colour codes once the console is asked to."""
    try:
        import ctypes

        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:          # not a console (a pipe, an IDE): colour stays as decided
        pass


def c(text, *styles: str) -> str:
    """text in the given styles (bold, dim, a colour, a school id, agree/differ), or plain when colour is off."""
    text = str(text)
    if not _ON or not styles or not text:
        return text
    codes = ";".join(_CODES[s] for s in styles if s in _CODES)
    return f"\033[{codes}m{text}{RESET}" if codes else text


def width() -> int:
    """The terminal's width, between 60 and 120 columns (100 when it cannot be told)."""
    try:
        cols = shutil.get_terminal_size((100, 24)).columns
    except (OSError, ValueError):
        cols = 100
    return max(60, min(120, cols))


def cells(text: str) -> int:
    """How many columns text takes on a terminal: wide East Asian letters two, combining marks none."""
    n = 0
    for ch in text:
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def pad(text: str, size: int) -> str:
    """text padded with spaces to size columns (colour codes and Arabic marks do not count)."""
    plain = strip(text)
    return text + " " * max(0, size - cells(plain))


def strip(text: str) -> str:
    """text without colour codes."""
    out, i = [], 0
    while i < len(text):
        if text[i] == "\033":
            j = text.find("m", i)
            i = len(text) if j < 0 else j + 1
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def wrap(text: str, indent: int = 4, first: str | None = None) -> str:
    """Latin text wrapped to the terminal, indented. Arabic is not wrapped: the terminal lays it out itself."""
    if not text:
        return ""
    pre = " " * indent
    if any("\u0600" <= ch <= "\u06ff" for ch in text):
        return (first if first is not None else pre) + text
    return textwrap.fill(text, width() - 1, initial_indent=first if first is not None else pre,
                         subsequent_indent=pre, break_on_hyphens=False)


def bar(part: int, whole: int, size: int = 20, style: str = "green") -> str:
    """A small horizontal bar: part of whole, in size cells."""
    if whole <= 0:
        return " " * size
    full = round(size * part / whole)
    return c("█" * full, style) + c("░" * (size - full), "grey")


def rule(title: str = "", style: str = "gold") -> str:
    """A line across the terminal, with a title at its start."""
    w = width() - 1
    if not title:
        return c("─" * w, "grey")
    return c(title, "bold", style) + " " + c("─" * max(3, w - cells(title) - 1), "grey")


def school(school_id: str, name: str) -> str:
    """A school's name in its own colour."""
    return c(name, school_id, "bold")
