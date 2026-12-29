"""The books themselves: the full Arabic text of every work a position or a scholar's link quotes, to read in its own
order — book, chapter, volume and page — and to open at the page a position cites.

The texts come from the Open Islamic Repo (openislamicrepo.com), which keeps them byte for byte as they came from
OpenITI's release v2025.1.9; fiqhboard-data keeps the same files under sources/<work>/<file>, with their SHA-256 and
their place in the Open Islamic Repo in sources/sources.json. fiqhboard does not carry them: a book is downloaded the first time it is opened
(Radd al-Muḥtār alone is 23 MB), checked against its SHA-256 and kept in <data folder>/books/<work>/, where the
next opening reads it without the network. Where it is read from, in order:
  1. the fiqhboard-data mirrors of core.sync (FIQHBOARD_DATA_URL, when set, is the only one asked)
  2. the Open Islamic Repo, at the commit sources.json names
  3. OpenITI's own release, at the tag the checksum was taken from

The file is OpenITI mARkdown. A line "PageV02P135" closes page 135 of volume 2 (it may also stand inside a line);
"### | title" is a heading, one "|" per level; "# " opens a paragraph and "~~" continues it; "ms12" marks are
milestones of the digitisation, not of the edition, and are dropped. The first opening writes a small index beside
the text (each page's place in the file, and the headings), so later openings jump straight to a page.

Qt-free: the window downloads in a thread; `fqb book` reads, searches and downloads from the command line.
"""

from __future__ import annotations

import bisect
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from fiqhboard.core import normalize as _norm

INDEX_FORMAT = 2
SOURCES = "sources/sources.json"
OPENITI_TREE = "https://github.com/OpenITI/RELEASE/tree/"
OPENITI_RAW = "https://raw.githubusercontent.com/OpenITI/RELEASE/"
OIR_BLOB = "https://github.com/openislamicrepo/openislamicrepo/blob/"
OIR_RAW = "https://raw.githubusercontent.com/openislamicrepo/openislamicrepo/"
TIMEOUT = 30
CHUNK = 1 << 16
REFRESH_SECONDS = 7 * 24 * 3600     # the list of books is asked for again after a week
_PAGE = re.compile(r"PageV(\d+)P(\d+)")
_MILESTONE = re.compile(r"\s*\bms\d+\b")
_HEADER_END = "#META#Header#End#"
_TAG = re.compile(r"</?[a-zA-Z][^>]*>")


# ---------------------------------------------------------------- where
def folder() -> Path:
    """Downloaded books: <data folder>/books."""
    from fiqhboard import config

    return config.data_dir() / "books"


def _get(url: str, progress=None) -> bytes:
    from fiqhboard import __version__

    req = urllib.request.Request(url, headers={"User-Agent": f"fiqhboard/{__version__}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:     # noqa: S310 — https URLs from the mirrors only
        total = int(r.headers.get("Content-Length") or 0)
        parts, done = [], 0
        while True:
            chunk = r.read(CHUNK)
            if not chunk:
                break
            parts.append(chunk)
            done += len(chunk)
            if progress:
                progress(done, total)
        return b"".join(parts)


# ---------------------------------------------------------------- which books
@dataclass(frozen=True)
class Entry:
    id: str
    version: str                # the OpenITI file name
    sha256: str
    bytes: int
    title_ar: str
    volumes: str
    openiti: str                # the release's web address for the text
    release: str
    oir: str = ""               # the work's Open Islamic Repo id (openislamicrepo.com), when sources.json has it
    oir_text: str = ""          # the text's file in the Open Islamic Repo, at a pinned commit


def catalog(refresh: bool = False) -> dict[str, Entry]:
    """The books there are, from fiqhboard-data's sources.json: the copy kept in the books folder, else the
    network (and then kept). Without either: {}. FIQHBOARD_NO_SYNC (tests, screenshots) keeps it off the network,
    unless FIQHBOARD_DATA_URL names the place to ask."""
    from fiqhboard.core import sync

    kept = folder() / "sources.json"
    raw = None
    offline = bool(os.environ.get("FIQHBOARD_NO_SYNC")) and not os.environ.get("FIQHBOARD_DATA_URL")
    fresh = kept.is_file() and time.time() - kept.stat().st_mtime < REFRESH_SECONDS
    if (fresh and not refresh) or offline:
        raw = kept.read_text(encoding="utf-8") if kept.is_file() else None
    else:
        for base in sync.remotes():
            try:
                raw = _get(base + SOURCES).decode("utf-8")
                json.loads(raw)
            except (urllib.error.URLError, OSError, ValueError):
                raw = None
                continue
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_text(raw, encoding="utf-8")
            break
        if raw is None and kept.is_file():
            raw = kept.read_text(encoding="utf-8")
    if raw is None:
        return {}
    works = json.loads(raw).get("works", {})
    return {wid: Entry(wid, w["version"], w["sha256"], int(w.get("bytes") or 0), w.get("title", ""),
                       str(w.get("volumes", "")), w.get("openiti", ""), w.get("release", ""), w.get("oir", ""),
                       w.get("oir_text", ""))
            for wid, w in works.items()}


def path_of(entry: Entry) -> Path:
    return folder() / entry.id / entry.version


def downloaded(entry: Entry) -> bool:
    return path_of(entry).is_file()


def download(entry: Entry, progress=None) -> Path:
    """Fetch the text, check it against its SHA-256 and keep it. Raises OSError when no mirror gives the right
    bytes."""
    from fiqhboard.core import sync

    urls = [f"{base}sources/{entry.id}/{entry.version}" for base in sync.remotes()]
    if not os.environ.get("FIQHBOARD_DATA_URL"):
        if entry.oir_text.startswith(OIR_BLOB):
            urls.append(OIR_RAW + entry.oir_text[len(OIR_BLOB):])
        if entry.openiti.startswith(OPENITI_TREE):
            urls.append(OPENITI_RAW + entry.openiti[len(OPENITI_TREE):].rstrip("/") + "/" + entry.version)
    errors = []
    for url in urls:
        try:
            body = _get(url, progress)
        except (urllib.error.URLError, OSError) as e:
            errors.append(f"{url}: {e}")
            continue
        if hashlib.sha256(body).hexdigest() != entry.sha256:
            errors.append(f"{url}: the text does not match its checksum")
            continue
        target = path_of(entry)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".part")
        tmp.write_bytes(body)
        tmp.replace(target)
        index_path(target).unlink(missing_ok=True)
        return target
    raise OSError("; ".join(errors) or "no mirror to download from")


def remove(entry: Entry) -> None:
    path_of(entry).unlink(missing_ok=True)
    index_path(path_of(entry)).unlink(missing_ok=True)


# ---------------------------------------------------------------- reading
@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    page: int                   # the index of the page it stands on


@dataclass
class Book:
    id: str
    text: str                                   # the body, after the metadata
    pages: list = field(default_factory=list)   # [(vol, page, start, end), ...] in reading order
    toc: list = field(default_factory=list)     # [Heading, ...]
    meta: dict = field(default_factory=dict)

    # ---- where things are
    def find_page(self, vol: int | None, page: int) -> int | None:
        """The index of volume/page (vol None or 0: the first volume that has that page — the edition's volumes
        before the front matter some texts number as volume 0)."""
        if vol:
            return next((i for i, (v, p, _s, _e) in enumerate(self.pages) if v == vol and p == page), None)
        found = [i for i, (v, p, _s, _e) in enumerate(self.pages) if p == page]
        return next((i for i in found if self.pages[i][0] > 0), found[0] if found else None)

    def page_of_offset(self, offset: int) -> int:
        starts = [s for _v, _p, s, _e in self.pages]
        return max(0, bisect.bisect_right(starts, offset) - 1)

    def label(self, index: int) -> str:
        v, p, _s, _e = self.pages[index]
        return f"{v}/{p}"

    def volumes(self) -> list[int]:
        return sorted({v for v, _p, _s, _e in self.pages})

    def several_volumes(self) -> bool:
        """More than one volume of the edition (volume 0, the front matter of some texts, does not count)."""
        return len([v for v in self.volumes() if v > 0]) > 1

    def chapter_of(self, index: int) -> list[Heading]:
        """The headings above a page: the book, the chapter, the section …"""
        trail: list[Heading] = []
        for h in self.toc:
            if h.page > index:
                break
            trail = [t for t in trail if t.level < h.level] + [h]
        return trail

    # ---- what is there
    def raw_page(self, index: int) -> str:
        _v, _p, start, end = self.pages[index]
        return self.text[start:end]

    def page_blocks(self, index: int) -> list[tuple[str, str]]:
        """A page as ('heading' | 'para', text) blocks, the paragraphs joined back from their lines."""
        return blocks(self.raw_page(index))

    def page_text(self, index: int) -> str:
        return "\n\n".join(text for _kind, text in self.page_blocks(index))

    def search(self, query: str, limit: int = 200) -> list[tuple[int, str]]:
        """(page index, the text around it) for each place the words occur, harakat, alef forms and the like
        ignored; at most limit, in reading order."""
        words = _norm.normalize(query).split()
        if not words:
            return []
        hits: list[tuple[int, str]] = []
        for i in range(len(self.pages)):
            text = self.page_text(i)
            folded, index_map = _norm.normalize_with_map(text)
            at = folded.find(words[0])
            while at >= 0:
                if all(w in folded[at:at + 400] for w in words[1:]):
                    a = index_map[max(0, at - 60)] if at >= 60 else 0
                    b = index_map[min(len(index_map) - 1, at + len(words[0]) + 80)]
                    hits.append((i, text[a:b + 1].replace("\n", " ")))
                    if len(hits) >= limit:
                        return hits
                at = folded.find(words[0], at + 1)
        return hits

    def locate(self, quote: str, near: int | None = None) -> tuple[int, int, int] | None:
        """(page index, start, end) of a quoted passage in page_text, harakat and spacing ignored — looked for on
        the page `near` and the pages either side of it first, then everywhere."""
        # a quote may leave words out ("…"): its first stretch is what is looked for, at most eight words of it
        stretch = next((part for part in re.split(r"…|\.\.\.", quote) if part.strip()), "")
        want = " ".join(_squeeze(_norm.normalize(stretch))[0].split()[:8])
        if not want:
            return None
        order = list(range(len(self.pages)))
        if near is not None:
            close = [i for i in (near, near - 1, near + 1, near - 2, near + 2) if 0 <= i < len(self.pages)]
            order = close + [i for i in order if i not in close]
        for i in order:
            text = self.page_text(i)
            # a passage may run over onto the next page: look in this page and the next together, keep what
            # starts on this one
            both = text + ("\n\n" + self.page_text(i + 1) if i + 1 < len(self.pages) else "")
            folded, index_map = _norm.normalize_with_map(both)
            squeezed, smap = _squeeze(folded)
            at = squeezed.find(want)
            if at >= 0:
                start = index_map[smap[at]]
                end = index_map[smap[min(len(smap) - 1, at + len(want) - 1)]] + 1
                if start < len(text):
                    return i, start, min(end, len(text))
        return None


def _squeeze(text: str) -> tuple[str, list[int]]:
    """Letters only (a footnote number can stick to a word), every run of anything else as one space, with a map back to the text's indexes
    (quotation marks, brackets and stops differ between a quote and its page)."""
    out, where, space = [], [], False
    for i, ch in enumerate(text):
        if not ch.isalpha():
            if not space and out:
                out.append(" ")
                where.append(i)
            space = True
        else:
            out.append(ch)
            where.append(i)
            space = False
    return "".join(out), where


def blocks(raw: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    # a page break inside a line is written " | PageV01P004 | ": the bars stay on either side of the break
    raw = re.sub(r"\|\s*$", "", re.sub(r"^\s*\|", "", raw))
    raw = _TAG.sub("", raw)           # Radd al-Muḥtār marks al-Durr's words with <span class="matn">
    for line in raw.splitlines():
        line = _MILESTONE.sub("", line).rstrip()
        if not line.strip():
            continue
        if line.startswith("###"):
            out.append(("heading", heading_title(line)))
        elif line.startswith("~~") and out and out[-1][0] == "para":
            out[-1] = ("para", out[-1][1] + " " + line[2:].strip())
        elif line.startswith("#"):
            text = line.lstrip("#").strip()
            if text:
                out.append(("para", text))
        else:
            text = line.lstrip("~").strip()
            if out and out[-1][0] == "para":
                out[-1] = ("para", out[-1][1] + " " + text)
            elif text:
                out.append(("para", text))
    return out


def heading_title(line: str) -> str:
    title = _TAG.sub("", _MILESTONE.sub("", line)).lstrip("#").strip().lstrip("|").strip()
    if title.startswith("AUTO"):
        title = title[4:].strip()
    return title


def heading_level(line: str) -> int:
    body = line.lstrip("#").strip()
    return max(1, len(body) - len(body.lstrip("|")))


def parse(book_id: str, raw: str) -> Book:
    """The pages and the headings of an OpenITI text."""
    raw = raw.lstrip("\ufeff")
    meta: dict[str, str] = {}
    head, sep, body = raw.partition(_HEADER_END)
    if not sep:
        head, body = "", raw
    for line in head.splitlines():
        if line.startswith("#META#") and ":" in line:
            key, _c, value = line[6:].partition(":")
            meta[key.strip()] = value.strip()
    pages: list[tuple[int, int, int, int]] = []
    start = 0
    for m in _PAGE.finditer(body):
        pages.append((int(m.group(1)), int(m.group(2)), start, m.start()))
        start = m.end()
    if body[start:].strip():
        # what follows the last page break (an end note, an index line) stays with the last page
        if pages:
            v, p, s, _e = pages[-1]
            pages[-1] = (v, p, s, len(body))
        else:
            pages.append((1, 1, 0, len(body)))
    starts = [s for _v, _p, s, _e in pages]
    toc: list[Heading] = []
    for m in re.finditer(r"(?m)^###[^\n]*", body):
        title = heading_title(m.group(0))
        if title and not title.startswith("$"):
            toc.append(Heading(heading_level(m.group(0)), title, max(0, bisect.bisect_right(starts, m.start()) - 1)))
    return Book(book_id, body, pages, toc, meta)


def index_path(text_path: Path) -> Path:
    return text_path.with_name(text_path.name + ".index.json")


def open_book(entry_or_path, book_id: str | None = None) -> Book:
    """Read a downloaded book, using (or writing) its index."""
    path = path_of(entry_or_path) if isinstance(entry_or_path, Entry) else Path(entry_or_path)
    book_id = book_id or (entry_or_path.id if isinstance(entry_or_path, Entry) else path.parent.name)
    raw = path.read_text(encoding="utf-8")
    idx = index_path(path)
    try:
        saved = json.loads(idx.read_text(encoding="utf-8"))
        if saved.get("format") != INDEX_FORMAT or saved.get("size") != path.stat().st_size:
            raise ValueError
        body = raw.lstrip("\ufeff")
        body = body.partition(_HEADER_END)[2] if _HEADER_END in body else body
        return Book(book_id, body, [tuple(p) for p in saved["pages"]],
                    [Heading(*h) for h in saved["toc"]], saved.get("meta", {}))
    except (OSError, ValueError, KeyError, TypeError):
        book = parse(book_id, raw)
        try:
            idx.write_text(json.dumps({"format": INDEX_FORMAT, "size": path.stat().st_size, "pages": book.pages,
                                       "toc": [[h.level, h.title, h.page] for h in book.toc], "meta": book.meta},
                                      ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        return book
