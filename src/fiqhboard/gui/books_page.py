"""The books: every work a position or a scholar's link quotes, to read as the edition prints it — the book, its
chapters, its volumes and pages — and to open at the page a position cites, the quoted passage marked.

The texts are downloaded the first time a book is opened (core.books), in a thread, and kept; the window never waits
for the network.
"""

from __future__ import annotations

import html

from PySide6.QtCore import QSize, QThread, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QProgressBar,
                               QPushButton, QSplitter, QStackedWidget, QTextBrowser, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout, QWidget)

from fiqhboard.core import books, oir
from fiqhboard.core.data import SCHOOL_IDS, Data, pick
from fiqhboard.core.i18n import t
from fiqhboard.gui import theme
from fiqhboard.gui.widgets import arabic, label

ORDER = SCHOOL_IDS + ("comparative", "scholars")
_RUNNING: set = set()       # threads still at work, held here so closing the window never destroys one mid-download


class Fetcher(QThread):
    """Reads the list of books, downloads one when asked, and opens it — off the window's thread."""
    progress = Signal(int, int)
    listed = Signal(object)                 # {id: Entry} or an OSError
    opened = Signal(str, object)            # book id, Book or an OSError

    def __init__(self, job: str, entry=None, refresh: bool = False) -> None:
        super().__init__()
        self.job, self.entry, self.refresh = job, entry, refresh

    def run(self) -> None:
        if self.job == "list":
            try:
                self.listed.emit(books.catalog(self.refresh))
            except (OSError, ValueError) as e:
                self.listed.emit(OSError(str(e)))
            return
        try:
            if not books.downloaded(self.entry):
                books.download(self.entry, lambda done, total: self.progress.emit(done, total))
            self.opened.emit(self.entry.id, books.open_book(self.entry))
        except (OSError, ValueError) as e:
            self.opened.emit(self.entry.id, OSError(str(e)))


class BooksPage(QWidget):
    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.data, self.lang = data, lang
        self.entries: dict[str, books.Entry] = {}
        self.book: books.Book | None = None
        self.index = 0
        self.mark: tuple[int, int, int] | None = None
        self.pending: tuple | None = None
        self._build()
        self._list(refresh=False)

    # ---------------------------------------------------------------- layout
    def _build(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(28, 22, 28, 16)
        outer.setSpacing(10)
        head = QHBoxLayout()
        title = label(t("Books"), "PageTitle")
        head.addWidget(title)
        head.addStretch(1)
        head.addWidget(arabic("الكتب", 22, bold=True, color=theme.current().gold))
        outer.addLayout(head)
        lead = label(t("The works themselves, as their editions print them: read a book by its chapters and pages, "
                       "search inside it, or open it from a position at the page it cites. Each book is downloaded "
                       "the first time it is opened and then kept on this computer."), "Lead", wrap=True)
        outer.addWidget(lead)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        # the shelf: the books, by school
        shelf = QFrame()
        shelf.setObjectName("Card")
        sbox = QVBoxLayout(shelf)
        sbox.setContentsMargins(10, 10, 10, 10)
        self.shelf = QListWidget()
        self.shelf.setObjectName("Shelf")
        self.shelf.setWordWrap(True)
        self.shelf.setSpacing(2)
        self.shelf.itemClicked.connect(self._shelf_clicked)
        sbox.addWidget(self.shelf, 1)
        self.shelf_note = label("", "Hint", wrap=True)
        sbox.addWidget(self.shelf_note)
        split.addWidget(shelf)

        # the contents: the headings of the open book
        contents = QFrame()
        contents.setObjectName("Card")
        cbox = QVBoxLayout(contents)
        cbox.setContentsMargins(10, 10, 10, 10)
        self.toc = QTreeWidget()
        self.toc.setObjectName("Toc")
        self.toc.setHeaderHidden(True)
        self.toc.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.toc.setStyleSheet(f"QTreeWidget#Toc {{ font-family: '{theme.arabic_family()}'; font-size: 12pt; }}")
        self.toc.itemClicked.connect(lambda item, _c: self.go(item.data(0, Qt.ItemDataRole.UserRole)))
        cbox.addWidget(self.toc, 1)
        split.addWidget(contents)

        # the reader
        reader = QFrame()
        reader.setObjectName("Card")
        rbox = QVBoxLayout(reader)
        rbox.setContentsMargins(14, 10, 14, 10)
        rbox.setSpacing(8)
        bar = QHBoxLayout()
        self.book_title = arabic("", 15, bold=True, color=theme.current().ink)
        bar.addWidget(self.book_title, 1)
        self.oir = QPushButton()      # the work's page on openislamicrepo.com, when it has an OIR id
        self.oir.setObjectName("Link")
        self.oir.setCursor(Qt.CursorShape.PointingHandCursor)
        self.oir.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(self.oir.toolTip())))
        self.oir.hide()
        bar.addWidget(self.oir)
        self.find = QLineEdit()
        self.find.setPlaceholderText(t("Search in this book…"))
        self.find.setClearButtonEnabled(True)
        self.find.returnPressed.connect(self._search)
        self.find.setMaximumWidth(260)
        bar.addWidget(self.find)
        rbox.addLayout(bar)
        self.trail = label("", "Hint", wrap=True)
        self.trail.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.trail.setAlignment(Qt.AlignmentFlag.AlignRight)
        rbox.addWidget(self.trail)

        self.views = QStackedWidget()
        self.text = QTextBrowser()
        self.text.setObjectName("BookText")
        self.text.setOpenLinks(False)
        self.text.anchorClicked.connect(lambda url: self.go(int(url.toString().split(":")[1])))
        self.text.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.text.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.views.addWidget(self.text)
        waiting = QWidget()
        wbox = QVBoxLayout(waiting)
        wbox.addStretch(1)
        self.wait_text = label("", "Lead", wrap=True)
        self.wait_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wbox.addWidget(self.wait_text)
        self.bar = QProgressBar()
        self.bar.setTextVisible(True)
        wbox.addWidget(self.bar)
        self.retry = QPushButton(t("Try again"))
        self.retry.setObjectName("Primary")
        self.retry.clicked.connect(self._retry)
        wbox.addWidget(self.retry, 0, Qt.AlignmentFlag.AlignHCenter)
        wbox.addStretch(2)
        self.views.addWidget(waiting)
        rbox.addWidget(self.views, 1)

        nav = QHBoxLayout()
        self.prev = QPushButton("‹ " + t("Previous page"))
        self.prev.clicked.connect(lambda: self.go(self.index - 1))
        self.next = QPushButton(t("Next page") + " ›")
        self.next.clicked.connect(lambda: self.go(self.index + 1))
        self.vol = QComboBox()
        self.vol.currentIndexChanged.connect(self._volume_chosen)
        self.page_box = QLineEdit()
        self.page_box.setPlaceholderText(t("page"))
        self.page_box.setMaximumWidth(70)
        self.page_box.returnPressed.connect(self._page_typed)
        self.where = label("", "Hint")
        nav.addWidget(self.prev)
        nav.addStretch(1)
        nav.addWidget(label(t("Volume"), "Hint"))
        nav.addWidget(self.vol)
        nav.addWidget(self.page_box)
        nav.addWidget(self.where)
        nav.addStretch(1)
        nav.addWidget(self.next)
        rbox.addLayout(nav)
        split.addWidget(reader)
        split.setSizes([300, 270, 750])
        outer.addWidget(split, 1)
        self._idle()

    def _idle(self) -> None:
        self.views.setCurrentIndex(1)
        self.bar.hide()
        self.retry.hide()
        self.wait_text.setText(t("Choose a book on the left."))
        for w in (self.prev, self.next, self.vol, self.page_box, self.find):
            w.setEnabled(False)

    # ---------------------------------------------------------------- the shelf
    def _run(self, thread: QThread) -> None:
        _RUNNING.add(thread)
        thread.finished.connect(lambda: _RUNNING.discard(thread))
        thread.start()

    def _list(self, refresh: bool) -> None:
        job = Fetcher("list", refresh=refresh)
        job.listed.connect(self._listed)
        self._run(job)

    def _listed(self, result) -> None:
        if isinstance(result, OSError) or not result:
            self.shelf_note.setText(t("The list of books could not be read: no network, and none kept yet."))
            self._fill_shelf({})
            return
        self.entries = result
        self.shelf_note.setText("")
        self._fill_shelf(result)
        if self.pending:
            QTimer.singleShot(0, lambda: self.open_at(*self.pending))

    def _work(self, wid: str) -> dict:
        """The work's record: works.json, or the Siyar in scholars.json."""
        if wid in self.data.works:
            return self.data.works[wid]
        work = getattr(self.data.scholars, "work", None) or {}
        return work if work.get("id") == wid else {}

    def _work_info(self, wid: str) -> tuple[str, str, str]:
        """(group, the name in the interface language, the Arabic name)"""
        w = self.data.works.get(wid)
        if w:
            return (w.get("school") or "comparative", f"{w['author']}, {w['title']}",
                    f"{w['title_ar']} — {w['author_ar']}")
        if wid == "siyar":
            work = getattr(self.data.scholars, "work", None) or {}
            return "scholars", f"{work.get('author', 'al-Dhahabī')}, {work.get('title', 'Siyar aʿlām al-nubalāʾ')}", \
                f"{work.get('title_ar', 'سير أعلام النبلاء')} — {work.get('author_ar', 'الذهبي')}"
        return "comparative", wid, wid

    def _fill_shelf(self, entries: dict) -> None:
        self.shelf.clear()
        ids = list(entries) or list(self.data.works)
        groups: dict[str, list[str]] = {}
        for wid in ids:
            groups.setdefault(self._work_info(wid)[0], []).append(wid)
        for group in ORDER:
            if group not in groups:
                continue
            if group in SCHOOL_IDS:
                name = pick(self.data.school(group)["name"], self.lang)
            elif group == "scholars":
                name = t("The scholars")
            else:
                name = t("Comparative fiqh")
            head = QListWidgetItem(name)
            head.setFlags(Qt.ItemFlag.NoItemFlags)
            font = head.font()
            font.setBold(True)
            head.setFont(font)
            head.setForeground(Qt.GlobalColor.gray)
            self.shelf.addItem(head)
            for wid in groups[group]:
                _g, latin, ar = self._work_info(wid)
                entry = entries.get(wid)
                kept = entry is not None and books.downloaded(entry)
                size = f"{entry.bytes / 1e6:.1f} MB" if entry and entry.bytes else ""
                item = QListWidgetItem(f"{latin}\n{ar}")
                item.setData(Qt.ItemDataRole.UserRole, wid)
                item.setToolTip(t("Kept on this computer") if kept else
                                t("Downloaded when opened ({size})", size=size) if size else "")
                item.setText(("✓ " if kept else "↓ ") + latin + "\n" + ar)
                line = self.shelf.fontMetrics().lineSpacing()
                item.setSizeHint(QSize(10, line * 2 + 12))
                self.shelf.addItem(item)

    def _shelf_clicked(self, item: QListWidgetItem) -> None:
        wid = item.data(Qt.ItemDataRole.UserRole)
        if wid:
            self.open_at(wid, None, None, None)

    # ---------------------------------------------------------------- opening
    def open_at(self, wid: str, vol, page, quote) -> None:
        """Open a book, at volume/page when given, the quoted passage marked."""
        self.pending = (wid, vol, page, quote)
        entry = self.entries.get(wid)
        if entry is None:
            if not self.entries:
                self.views.setCurrentIndex(1)
                self.wait_text.setText(t("Reading the list of books…"))
            else:
                self.wait_text.setText(t("This book is not in the list of books."))
                self.views.setCurrentIndex(1)
            return
        if self.book is not None and self.book.id == wid:
            self._at(vol, page, quote)
            self.pending = None
            return
        self.views.setCurrentIndex(1)
        self.retry.hide()
        self.bar.setVisible(not books.downloaded(entry))
        self.bar.setRange(0, 0)
        self.wait_text.setText(t("Opening the book…") if books.downloaded(entry) else
                               t("Downloading the book ({size}) — it is kept for next time…",
                                 size=f"{entry.bytes / 1e6:.1f} MB"))
        job = Fetcher("open", entry)
        job.progress.connect(self._progress)
        job.opened.connect(self._opened)
        self._run(job)

    def _progress(self, done: int, total: int) -> None:
        if total:
            self.bar.setRange(0, total)
            self.bar.setValue(done)
            self.bar.setFormat(f"{done / 1e6:.1f} / {total / 1e6:.1f} MB")

    def _retry(self) -> None:
        if self.pending:
            self.open_at(*self.pending)
        else:
            self._list(refresh=True)

    def _opened(self, wid: str, result) -> None:
        if not self.pending or self.pending[0] != wid:
            return
        if isinstance(result, OSError):
            self.bar.hide()
            self.wait_text.setText(t("The book could not be downloaded. Check the connection and try again.")
                                   + "\n" + str(result)[:300])
            self.retry.show()
            return
        self.book = result
        _g, latin, ar = self._work_info(wid)
        self.book_title.setText(ar)
        self.book_title.setToolTip(latin)
        found = oir.of(self._work(wid))
        self.oir.setVisible(bool(found))
        if found:
            self.oir.setText(f"OIR {found[0]} ↗")
            self.oir.setToolTip(found[1])
        self._fill_toc()
        self.vol.blockSignals(True)
        self.vol.clear()
        for v in self.book.volumes():
            self.vol.addItem(str(v), v)
        self.vol.blockSignals(False)
        for w in (self.prev, self.next, self.vol, self.page_box, self.find):
            w.setEnabled(True)
        self.vol.setEnabled(len(self.book.volumes()) > 1)
        self._fill_shelf(self.entries)
        _w, vol, page, quote = self.pending
        self.pending = None
        self._at(vol, page, quote)

    def _fill_toc(self) -> None:
        self.toc.clear()
        self.toc_items: list[tuple[int, QTreeWidgetItem]] = []
        stack: list[tuple[int, QTreeWidgetItem]] = []
        for h in self.book.toc:
            item = QTreeWidgetItem([h.title])
            self.toc_items.append((h.page, item))
            item.setData(0, Qt.ItemDataRole.UserRole, h.page)
            item.setToolTip(0, f"{h.title} — {self.book.label(h.page)}")
            while stack and stack[-1][0] >= h.level:
                stack.pop()
            if stack:
                stack[-1][1].addChild(item)
            else:
                self.toc.addTopLevelItem(item)
            stack.append((h.level, item))
        if not self.book.toc:          # a book without headings: its volumes
            for v in self.book.volumes():
                first = next(i for i, p in enumerate(self.book.pages) if p[0] == v)
                item = QTreeWidgetItem([t("Volume {n}", n=v)])
                item.setData(0, Qt.ItemDataRole.UserRole, first)
                self.toc.addTopLevelItem(item)

    def _at(self, vol, page, quote) -> None:
        index = self.book.find_page(vol, page) if page else 0
        self.mark = None
        if quote:
            found = self.book.locate(quote, near=index)
            if found:
                self.mark = found
                index = found[0]
        self.go(index if index is not None else 0)

    # ---------------------------------------------------------------- reading
    def go(self, index) -> None:
        if self.book is None or index is None:
            return
        index = max(0, min(int(index), len(self.book.pages) - 1))
        if self.mark and self.mark[0] != index:
            self.mark = None
        self.index = index
        self.views.setCurrentIndex(0)
        tm = theme.current()
        parts = []
        mark = self.mark
        offset = 0
        for kind, text in self.book.page_blocks(index):
            body = text
            if mark:
                a, b = mark[1] - offset, mark[2] - offset
                if b > 0 and a < len(text):
                    a, b = max(0, a), min(len(text), b)
                    body = (html.escape(text[:a]) + f"<span style='background:{tm.gilt}'>"
                            + html.escape(text[a:b]) + "</span>" + html.escape(text[b:]))
                else:
                    body = html.escape(text)
            else:
                body = html.escape(text)
            offset += len(text) + 2
            if kind == "heading":
                parts.append(f"<h3 style='color:{tm.lapis}; margin:14px 0 6px 0'>{body}</h3>")
            else:
                parts.append(f"<p style='margin:0 0 10px 0'>{body}</p>")
        v, p, _s, _e = self.book.pages[index]
        foot = (f"<p style='color:{tm.muted}; text-align:center; font-size:10pt'>— {v}/{p} —</p>")
        self.text.setHtml(f"<div dir='rtl' style=\"font-family:'{theme.arabic_family()}'; "
                          f"font-size:{theme.book_size():.1f}pt; line-height:{theme.book_line()}%; color:{tm.ink}\">{''.join(parts)}{foot}</div>")
        if mark and mark[0] == index:
            QTimer.singleShot(0, self._scroll_to_mark)
        else:
            self.text.verticalScrollBar().setValue(0)
        self.trail.setText("  ‹  ".join(h.title for h in self.book.chapter_of(index)))
        self.where.setText(t("page {p} of volume {v}", p=p, v=v) if self.book.several_volumes()
                           else t("page {p}", p=p))
        self.page_box.setText(str(p))
        self.vol.blockSignals(True)
        self.vol.setCurrentIndex(max(0, self.vol.findData(v)))
        self.vol.blockSignals(False)
        self.prev.setEnabled(index > 0)
        self.next.setEnabled(index < len(self.book.pages) - 1)
        here = None                      # the contents follow the page: its heading is selected and in view
        for page, item in getattr(self, "toc_items", []):
            if page > index:
                break
            here = item
        if here is not None:
            self.toc.blockSignals(True)
            self.toc.setCurrentItem(here)
            self.toc.scrollToItem(here)
            self.toc.blockSignals(False)

    def _scroll_to_mark(self) -> None:
        cursor = self.text.document().find(self.book.page_text(self.index)[self.mark[1]:self.mark[2]][:30])
        if not cursor.isNull():
            self.text.setTextCursor(cursor)
            self.text.ensureCursorVisible()
            c = self.text.textCursor()
            c.clearSelection()
            self.text.setTextCursor(c)

    def _volume_chosen(self, _i: int) -> None:
        v = self.vol.currentData()
        if self.book is not None and v is not None:
            first = next((i for i, p in enumerate(self.book.pages) if p[0] == v), None)
            self.go(first)

    def _page_typed(self) -> None:
        text = self.page_box.text().strip()
        if self.book is None or not text.isdigit():
            return
        index = self.book.find_page(self.vol.currentData() if self.book.several_volumes() else None, int(text))
        if index is not None:
            self.go(index)

    def _search(self) -> None:
        query = self.find.text().strip()
        if self.book is None or not query:
            return
        hits = self.book.search(query, limit=150)
        tm = theme.current()
        if not hits:
            self.text.setHtml(f"<p style='color:{tm.muted}'>{html.escape(t('Not found in this book.'))}</p>")
            self.views.setCurrentIndex(0)
            return
        rows = []
        for i, snippet in hits:
            rows.append(f"<p style='margin:0 0 12px 0'><a href='page:{i}' style='color:{tm.lapis}; "
                        f"text-decoration:none'><b>{self.book.label(i)}</b></a>&nbsp;&nbsp;"
                        f"<span style=\"font-family:'{theme.arabic_family()}'; font-size:14pt\">"
                        f"…{html.escape(snippet)}…</span></p>")
        count = t("{n} places", n=len(hits)) + (" (" + t("the first {n}", n=150) + ")" if len(hits) >= 150 else "")
        self.text.setHtml(f"<div dir='rtl'><p style='color:{tm.muted}'>{html.escape(count)}</p>{''.join(rows)}</div>")
        self.views.setCurrentIndex(0)
