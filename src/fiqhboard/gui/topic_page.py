"""A topic: one row per question, the four schools in the columns, and the evidence drawer on the right.

A row asks something every school can answer; the cell's colour is its answer, so the eye sees who stands
with whom. Under the answer: the school's own term (never mapped onto another school's), the basis it rests on
(the school's own name for its relied-upon view), and a mark when the school holds other views as well.

Compare: all four schools, or two of them — the other two fade, and "agree / differ" is then about the pair.
Keys: ↑ ↓ move between rows, Esc closes the row, Ctrl+D saves it.
"""

import html
from itertools import combinations
from urllib.parse import quote

from PySide6.QtCore import QByteArray, QRectF, QSize, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QMessageBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from fiqhboard.core import bookmarks, compare, export
from fiqhboard.core.data import SCHOOL_IDS, Data, Position, Question, Topic, checked, cite, pick
from fiqhboard.core.i18n import n_, t
from fiqhboard.gui import theme
from fiqhboard.gui.widgets import RIGHT, Segments, arabic, clear, content_css, direction, label, oir_link, small

ISNADY_SEARCH = "https://isnady.net/search?q={q}&book={book}"
HADITH_BOOKS = {"bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik", "ahmad", "darimi"}

WORDS = {   # the few words of a row that belong to the content language
    "agree": {"en": "the four agree", "tr": "dördü aynı", "ar": "اتفق الأربعة"},
    "differ": {"en": "they differ", "tr": "ayrılıyorlar", "ar": "اختلفوا"},
    "pair_agree": {"en": "same answer", "tr": "aynı cevap", "ar": "جواب واحد"},
    "pair_differ": {"en": "different answers", "tr": "farklı cevap", "ar": "جوابان مختلفان"},
    "other": {"en": "+{n} other view", "tr": "+{n} diğer görüş", "ar": "+{n} قول آخر"},
    "draft": {"en": "DRAFT", "tr": "TASLAK", "ar": "مسوَّدة"},
}


def word(key: str, lang: str, **kw) -> str:
    return pick(WORDS[key], lang).format(**kw)


def badge(text: str, index: int, lang: str, size: float = 9.5, ordered: bool = False) -> QLabel:
    strong, soft = theme.scale_color(index) if ordered else theme.answer_color(index)
    lab = label(text, wrap=True)          # a long answer wraps inside its column instead of widening the row
    lab.setStyleSheet(f"QLabel {{ background: {soft}; color: {strong}; border-radius: 8px; padding: 3px 10px; "
                      f"{content_css(lang, size, bold=True)} }}")
    return lab


def term_text(data: Data, term_id: str | None, lang: str) -> str:
    if not term_id:
        return ""
    g = data.glossary[term_id]
    return g["ar"] if lang == "ar" else f"{g['latin']} · {g['ar']}"


def term_tip(data: Data, term_id: str, school: str, lang: str) -> str:
    """The tooltip of a term in a cell: its general definition, then what it means in this school."""
    g = data.glossary[term_id]
    own = data.school_terms[school].get(term_id)
    tip = f"<b>{g['latin']}  {g['ar']}</b><br>{pick(g['def'], lang)}"
    if own:
        tip += f"<br><br><b>{pick(data.school(school)['name'], lang)}:</b> {pick(own, lang)}"
    return f"<div style='max-width: 380px'>{tip}</div>"


def basis_text(data: Data, basis_id: str, lang: str) -> str:
    b = data.bases.get(basis_id)
    if not b:
        return ""
    return b["ar"] if lang == "ar" else b["latin"]


def pair_agreement(q: Question, pair: tuple[str, str] | None) -> str:
    if not pair:
        return compare.agreement(q)
    a, b = pair
    return compare.AGREE if q.positions[a].answer == q.positions[b].answer else compare.DIFFER


def plain_text(data: Data, topic: Topic, q: Question, lang: str) -> str:
    """One question as text for the clipboard: the four answers with their terms and sources, and the evidence."""
    lines = [pick(q.text, lang), ""]
    for s in SCHOOL_IDS:
        p = q.positions[s]
        bits = [pick(q.answer(p.answer).label, lang), term_text(data, p.term, lang), basis_text(data, p.basis, lang)]
        lines.append(f"{pick(data.school(s)['name'], lang)}: " + " · ".join(b for b in bits if b))
        if p.note:
            lines.append(f"    {pick(p.note, lang)}")
        source = cite(data, p.sources)
        if source:
            lines.append(f"    {source}" + ("" if checked(p) else f" ({export.w('unchecked', lang)})"))
    for ev in q.evidence:
        e = data.evidence[ev]
        lines += ["", f"{pick(e['ref'], lang)}: {e['ar']}"]
        if lang != "ar" and e.get("text"):
            lines.append(f"    {pick(e['text'], lang)}")
    lines += ["", f"— fiqhboard · {pick(topic.title, lang)} · " + export.w("footer", lang, v="").split(". ", 1)[-1]]
    return "\n".join(lines)


class Row(QFrame):
    clicked = Signal(str)
    star_toggled = Signal(str, bool)

    def __init__(self, data: Data, topic: Topic, question: Question, lang: str,
                 pair: tuple[str, str] | None) -> None:
        super().__init__()
        self.setObjectName("Row")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.question = question
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 12, 12, 14)
        outer.setSpacing(10)

        head = QHBoxLayout()
        text = label(pick(question.text, lang), "Question", wrap=True)
        text.setStyleSheet(f"QLabel#Question {{ {content_css(lang, 10.5, bold=True)} }}")
        head.addWidget(text, 1)
        state = pair_agreement(question, pair)
        key = ("pair_" if pair else "") + state
        tag = small(word(key, lang), "Agree" if state == compare.AGREE else "Differ", lang, 8.5, bold=True)
        head.addWidget(tag, 0, Qt.AlignmentFlag.AlignTop)
        self.star = QPushButton("★" if bookmarks.has(topic.id, question.id) else "☆")
        self.star.setObjectName("Star")
        self.star.setCheckable(True)
        self.star.setChecked(bookmarks.has(topic.id, question.id))
        self.star.setToolTip(t("Save this question (Ctrl+D)"))
        self.star.setCursor(Qt.CursorShape.PointingHandCursor)
        self.star.toggled.connect(self._starred)
        head.addWidget(self.star, 0, Qt.AlignmentFlag.AlignTop)
        outer.addLayout(head)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(0)
        index = {a.id: i for i, a in enumerate(question.answers)}
        for col, school in enumerate(SCHOOL_IDS):
            grid.setColumnStretch(col, 1)
            cell = self._cell(data, question, question.positions[school], index, lang)
            if pair and school not in pair:
                fade = QGraphicsOpacityEffect(cell)
                fade.setOpacity(0.28)
                cell.setGraphicsEffect(fade)
            grid.addWidget(cell, 0, col, Qt.AlignmentFlag.AlignTop)
        outer.addLayout(grid)

    def _starred(self, on: bool) -> None:
        self.star.setText("★" if on else "☆")
        self.star_toggled.emit(self.question.id, on)

    @staticmethod
    def _cell(data: Data, question: Question, p: Position, index: dict, lang: str) -> QWidget:
        cell = QWidget()
        box = QVBoxLayout(cell)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        answer = question.answer(p.answer)
        line = QHBoxLayout()
        line.addWidget(badge(pick(answer.label, lang), index[p.answer], lang, ordered=question.ordered))
        line.addStretch(1)
        box.addLayout(line)
        if p.term:
            term = small(term_text(data, p.term, lang), "Term", lang, 9, wrap=True)
            term.setToolTip(term_tip(data, p.term, p.school, lang))    # the word explained where it is read
            term.setCursor(Qt.CursorShape.WhatsThisCursor)
            box.addWidget(term)
        basis = basis_text(data, p.basis, lang)
        if basis:
            box.addWidget(small(basis, "Basis", lang, 8))
        marks = QHBoxLayout()
        marks.setSpacing(8)
        if p.other:
            marks.addWidget(small(word("other", lang, n=len(p.other)), "OtherTag", lang, 8, bold=True))
        if p.status == "draft":
            marks.addWidget(small(word("draft", lang), "DraftTag", lang, 7.5, bold=True))
        marks.addStretch(1)
        box.addLayout(marks)
        return cell

    def set_selected(self, on: bool) -> None:
        self.setProperty("selected", "true" if on else "false")
        self.style().unpolish(self)
        self.style().polish(self)

    def mousePressEvent(self, event) -> None:   # noqa: N802 — Qt's name
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.question.id)
        super().mousePressEvent(event)


class Drawer(QScrollArea):
    """The evidence drawer: each school's position with its note, basis, source and other views; then the
    evidence and the terms the row uses."""

    open_book = Signal(str, int, int, str)       # work, volume (0: none), page, the quoted passage
    open_term = Signal(str)
    star_toggled = Signal(str, bool)

    def __init__(self) -> None:
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setMinimumWidth(340)
        self.body = QFrame()
        self.body.setObjectName("Drawer")
        self.box = QVBoxLayout(self.body)
        self.box.setContentsMargins(22, 20, 22, 22)
        self.box.setSpacing(8)
        self.setWidget(self.body)

    def empty(self) -> None:
        clear(self.box)
        self.body.unsetLayoutDirection()     # interface text: the window's direction, not the last row's content
        hint = label(t("Choose a row to see each school's position in its own words, the book it comes from, other "
                       "views within the school, and the evidence."), "DrawerMuted", wrap=True)
        self.box.addSpacing(30)
        self.box.addWidget(hint)
        self.box.addWidget(label(t("↑ ↓ move between rows · Esc closes · Ctrl+D saves"), "Hint", wrap=True))
        self.box.addStretch(1)

    def show_question(self, data: Data, topic: Topic, q: Question, lang: str) -> None:
        clear(self.box)
        self.body.setLayoutDirection(direction(lang))
        title = label(pick(q.text, lang), "DrawerTitle", wrap=True)
        title.setStyleSheet(f"QLabel#DrawerTitle {{ {content_css(lang, 12, bold=True)} }}")
        self.box.addWidget(title)
        index = {a.id: i for i, a in enumerate(q.answers)}

        groups = compare.groups(q)
        if len(groups) == 1:
            summary = word("agree", lang)
        else:
            parts = []
            for answer_id, schools in groups:
                names = ", ".join(pick(data.school(s)["name"], lang) for s in schools)
                parts.append(f"{pick(q.answer(answer_id).label, lang)}: {names}")
            summary = "  ·  ".join(parts)
        self.box.addWidget(small(summary, "DrawerMuted", lang, 9, wrap=True))

        actions = QHBoxLayout()
        actions.setSpacing(6)
        copy = QPushButton(t("Copy"))
        copy.setObjectName("Ghost")
        copy.setToolTip(t("Copy the four answers, their sources and the evidence as text"))
        copy.clicked.connect(lambda: self._copy(copy, plain_text(data, topic, q, lang)))
        actions.addWidget(copy)
        saved = bookmarks.has(topic.id, q.id)
        star = QPushButton(t("Saved") if saved else t("Save"))
        star.setObjectName("Ghost")
        star.setCheckable(True)
        star.setChecked(saved)
        star.toggled.connect(lambda on: (star.setText(t("Saved") if on else t("Save")),
                                         self.star_toggled.emit(q.id, on)))
        actions.addWidget(star)
        actions.addStretch(1)
        self.box.addLayout(actions)

        self.box.addWidget(label(t("THE FOUR SCHOOLS"), "DrawerHeading"))
        for school in SCHOOL_IDS:
            self.box.addWidget(self._school_card(data, q, school, index, lang))

        if q.evidence:
            self.box.addWidget(label(t("EVIDENCE"), "DrawerHeading"))
            for ev_id in q.evidence:
                self.box.addWidget(self._evidence(data.evidence[ev_id], lang))

        terms = [x for x in q.terms if x in data.glossary]
        if terms:
            self.box.addWidget(label(t("TERMS"), "DrawerHeading"))
            for term in terms:
                g = data.glossary[term]
                head = QPushButton(term_text(data, term, lang))
                head.setObjectName("Link")
                head.setCursor(Qt.CursorShape.PointingHandCursor)
                head.setToolTip(t("Open in the glossary"))
                head.clicked.connect(lambda _=False, x=term: self.open_term.emit(x))
                self.box.addWidget(head)
                definition = label(pick(g["def"], lang), "DrawerMuted", wrap=True)
                definition.setStyleSheet(f"QLabel#DrawerMuted {{ {content_css(lang, 9)} }}")
                self.box.addWidget(definition)
                for school in SCHOOL_IDS:          # each school's own sense of the word, from its own dictionary
                    own = data.school_terms[school].get(term)
                    if own:
                        line = label(f"{pick(data.school(school)['name'], lang)}: {pick(own, lang)}", "DrawerText",
                                     wrap=True)
                        line.setStyleSheet(f"QLabel#DrawerText {{ {content_css(lang, 9)} }}")
                        line.setContentsMargins(10, 0, 0, 0)
                        self.box.addWidget(line)

        self.box.addSpacing(10)
        self.box.addWidget(label(t("For learning, not fatwa: for your own situation, ask a qualified scholar."),
                                 "DrawerMuted", wrap=True))
        self.box.addStretch(1)
        self.verticalScrollBar().setValue(0)

    @staticmethod
    def _copy(button: QPushButton, text: str) -> None:
        QGuiApplication.clipboard().setText(text)
        button.setText(t("Copied"))

    def _school_card(self, data: Data, q: Question, school: str, index: dict, lang: str) -> QFrame:
        p = q.positions[school]
        card = QFrame()
        card.setObjectName("SchoolCard")
        box = QVBoxLayout(card)
        box.setContentsMargins(12, 10, 12, 10)
        box.setSpacing(5)
        head = QHBoxLayout()
        s = data.school(school)
        name = label(pick(s["name"], lang), "DrawerText")
        name.setStyleSheet(f"QLabel#DrawerText {{ {content_css(lang, 10, bold=True)} }}")
        head.addWidget(name)
        head.addStretch(1)
        head.addWidget(badge(pick(q.answer(p.answer).label, lang), index[p.answer], lang, 9, ordered=q.ordered))
        box.addLayout(head)
        for view_i, view in enumerate((p, *p.other)):
            if view_i:
                other = small(f"{basis_text(data, view.basis, lang)} → {pick(q.answer(view.answer).label, lang)}",
                              "OtherTag", lang, 8.5, bold=True, wrap=True)
                box.addWidget(other)
            bits = [x for x in (term_text(data, view.term, lang), basis_text(data, view.basis, lang) if not view_i
                                else "") if x]
            if bits:
                box.addWidget(small("  ·  ".join(bits), "DrawerMuted", lang, 9, wrap=True))
            if view.note:
                note = label(pick(view.note, lang), "DrawerText", wrap=True)
                note.setStyleSheet(f"QLabel#DrawerText {{ {content_css(lang, 9.5)} }}")
                box.addWidget(note)
        source = cite(data, p.sources)
        if source:
            if not checked(p):
                source += "  —  " + t("volume and page to be checked")
            src = label(source, "DrawerMuted", wrap=True)
            src.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            editions = [data.works[s["work"]].get("edition") for s in p.sources if s.get("work") in data.works]
            if any(editions):
                src.setToolTip("\n".join(e for e in editions if e))
            box.addWidget(src)
        for s in p.sources:
            if s.get("quote"):
                box.addWidget(self._passage(s["quote"]))
            if s.get("work") and s.get("page"):
                go = QPushButton(t("Open in the book ↗"))
                go.setObjectName("Link")
                go.setCursor(Qt.CursorShape.PointingHandCursor)
                go.setToolTip(t("The page this passage is on, in the book itself"))
                go.clicked.connect(lambda _c=False, s=s: self.open_book.emit(s["work"], s.get("vol") or 0, s["page"],
                                                                              s.get("quote") or ""))
                row = QHBoxLayout()
                row.addStretch(1)
                link = oir_link(data.works.get(s["work"], {}))
                if link:
                    row.addWidget(link)
                row.addWidget(go)
                box.addLayout(row)
        return card

    @staticmethod
    def _passage(text: str) -> QFrame:
        """The source's own words, as the edition prints them."""
        frame = QFrame()
        frame.setObjectName("Passage")
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(10, 6, 10, 6)
        words = arabic(text, 12, color=theme.current().ink)
        words.setWordWrap(True)
        words.setAlignment(RIGHT)
        words.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(words)
        return frame

    @staticmethod
    def _evidence(ev: dict, lang: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("Quote")
        box = QVBoxLayout(frame)
        box.setContentsMargins(12, 8, 12, 8)
        box.setSpacing(4)
        text = arabic(ev["ar"], 13.5, color=theme.current().ink)
        text.setWordWrap(True)
        text.setAlignment(RIGHT)
        box.addWidget(text)
        if lang != "ar" and ev.get("text"):
            box.addWidget(label(pick(ev["text"], lang), "DrawerText", wrap=True))
        foot = QHBoxLayout()
        ref = label(pick(ev["ref"], lang), "DrawerMuted")
        ref.setStyleSheet(f"QLabel#DrawerMuted {{ {content_css(lang, 8.5)} }}")
        foot.addWidget(ref)
        foot.addStretch(1)
        book = ev["id"].split(":")[0]
        if ev["kind"] == "hadith" and book in HADITH_BOOKS:
            words = " ".join(ev["ar"].replace("،", " ").split()[:5])
            link = QPushButton(t("Find in isnady ↗"))
            link.setObjectName("Link")
            link.setCursor(Qt.CursorShape.PointingHandCursor)
            link.setToolTip(t("Search this hadith on isnady.net, with its chains and narrators"))
            url = ISNADY_SEARCH.format(q=quote(words), book=book)
            link.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(url)))
            foot.addWidget(link)
        box.addLayout(foot)
        return frame


class TopicPage(QWidget):
    language_requested = Signal(str)
    open_book = Signal(str, int, int, str)
    selection_changed = Signal(str, str)        # topic, question ("" when none)
    open_term = Signal(str)
    bookmarks_changed = Signal()

    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.data, self.lang = data, lang
        self.topic: Topic | None = data.topics[0] if data.topics else None
        self.filter = "all"
        self.pair: tuple[str, str] | None = None
        self.selected: str | None = None
        self.rows: dict[str, Row] = {}

        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        split.setHandleWidth(1)
        self.scroll = QScrollArea()
        self.scroll.setObjectName("Scroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body = QWidget()
        self.body.setObjectName("ScrollBody")
        self.box = QVBoxLayout(self.body)
        self.box.setContentsMargins(32, 22, 28, 28)
        self.box.setSpacing(10)
        self.scroll.setWidget(self.body)
        self.drawer = Drawer()
        self.drawer.open_term.connect(self.open_term.emit)
        self.drawer.open_book.connect(self.open_book.emit)
        self.drawer.star_toggled.connect(self._star)
        split.addWidget(self.scroll)
        split.addWidget(self.drawer)
        split.setStretchFactor(0, 1)
        split.setSizes([860, 410])
        self.split = split

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(split)
        self.render()

    # ---------------------------------------------------------------- state
    def set_topic(self, topic_id: str, question: str | None = None) -> None:
        topic = self.data.topic(topic_id)
        if not topic:
            return
        if topic is not self.topic:
            self.topic, self.selected, self.filter = topic, None, "all"
            self.render()
        if question:
            self.select(question)
            row = self.rows.get(question)
            if row:
                self.scroll.ensureWidgetVisible(row, 0, 40)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.render()

    def select(self, question_id: str | None) -> None:
        if question_id and question_id not in self.rows:       # filtered away: show every row again
            self.filter = "all"
            self.render()
        self.selected = question_id if question_id in self.rows else None
        for qid, row in self.rows.items():
            row.set_selected(qid == self.selected)
        q = next((q for q in self.topic.questions if q.id == self.selected), None) if self.topic else None
        if q:
            self.drawer.show_question(self.data, self.topic, q, self.lang)
            self.setFocus()
        else:
            self.drawer.empty()
        self.selection_changed.emit(self.topic.id if self.topic else "", self.selected or "")

    def _set_filter(self, key: str) -> None:
        self.filter = key
        self.render()

    def _set_pair(self, index: int) -> None:
        self.pair = self._pairs[index]
        self.render()

    def _star(self, question_id: str, on: bool) -> None:
        if not self.topic:
            return
        try:
            if on:
                bookmarks.add(self.topic.id, question_id)
            else:
                bookmarks.remove(self.topic.id, question_id)
        except OSError as error:                      # config.StoreError: bookmarks.json unreadable or locked
            QMessageBox.warning(self, t("Saved questions"), str(error))
            on = bookmarks.has(self.topic.id, question_id)
        row = self.rows.get(question_id)
        if row and row.star.isChecked() != on:
            row.star.blockSignals(True)
            row.star.setChecked(on)
            row.star.setText("★" if on else "☆")
            row.star.blockSignals(False)
        if self.selected == question_id and self.sender() is not self.drawer:
            self.select(question_id)
        self.bookmarks_changed.emit()

    def toggle_star(self) -> None:
        if self.selected and self.selected in self.rows:
            self.rows[self.selected].star.toggle()

    def keyPressEvent(self, event) -> None:      # noqa: N802
        ids = list(self.rows)
        if event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up) and ids:
            i = ids.index(self.selected) if self.selected in ids else -1
            i = min(len(ids) - 1, i + 1) if event.key() == Qt.Key.Key_Down else max(0, i - 1)
            self.select(ids[i])
            self.scroll.ensureWidgetVisible(self.rows[ids[i]], 0, 40)
            return
        if event.key() == Qt.Key.Key_Escape and self.selected:
            self.select(None)
            return
        super().keyPressEvent(event)

    # ---------------------------------------------------------------- export
    def export(self, fmt: str, question: str | None = None) -> None:
        if not self.topic:
            return
        name = self.topic.id + (f"-{question}" if question else "")
        ext = {"md": "Markdown (*.md)", "pdf": "PDF (*.pdf)", "html": "HTML (*.html)", "png": "PNG (*.png)"}[fmt]
        path, _ = QFileDialog.getSaveFileName(self, t("Export"), f"{name}.{fmt}", ext)
        if not path:
            return
        try:
            if fmt == "png":
                from fiqhboard.gui.snapshot import topic_png

                topic_png(self.topic.id, path, self.lang, question, self.pair, self.filter)
            elif fmt == "md":
                export.write_atomic(path, export.markdown(self.data, self.topic, self.lang, question))
            elif fmt == "html":
                export.write_atomic(path, export.page_html(self.data, self.topic, self.lang, question))
            else:
                from fiqhboard.gui.pdf import html_to_pdf

                html_to_pdf(export.page_html(self.data, self.topic, self.lang, question), path,
                            pick(self.topic.title, self.lang))
        except OSError as error:
            QMessageBox.warning(self, t("Export"), str(error))
            return
        self.window().statusBar().showMessage(t("Exported to {path}", path=path), 6000)

    # ---------------------------------------------------------------- drawing
    def render(self) -> None:
        clear(self.box)
        self.rows = {}
        lang = self.lang
        self.body.setLayoutDirection(direction(lang))
        if not self.topic:
            self.box.addWidget(label(t("No topics yet."), "Lead"))
            return
        tp = self.topic

        top = QHBoxLayout()
        crumbs = label("  ›  ".join(pick(tp.path, lang)).upper() if lang != "ar" else "  ›  ".join(pick(tp.path, lang)),
                       "Crumbs")
        top.addWidget(crumbs)
        top.addStretch(1)
        menu_button = QToolButton()
        menu_button.setObjectName("Ghost")
        menu_button.setText(t("Export") + "  ▾")
        menu_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(menu_button)
        menu.addAction(t("This topic as PDF…"), lambda: self.export("pdf"))
        menu.addAction(t("This topic as Markdown…"), lambda: self.export("md"))
        menu.addAction(t("This topic as HTML…"), lambda: self.export("html"))
        menu.addAction(t("This topic as an image (PNG)…"), lambda: self.export("png"))
        menu_button.setProperty("export", True)
        menu_button.setMenu(menu)
        top.addWidget(menu_button)
        self.box.addLayout(top)

        title_row = QHBoxLayout()
        # Both titles wrap, so a long title never makes the page wider than its window.
        title = label(f'<div style="line-height:72%">{html.escape(pick(tp.title, lang))}</div>', "PageTitle",
                      wrap=True, rich=True)
        if lang == "ar":
            title.setStyleSheet(f"QLabel#PageTitle {{ {content_css(lang, 20, bold=True)} }}")
        title_row.addWidget(title, 3)
        if lang != "ar":
            title_row.addSpacing(16)
            heading = arabic(pick(tp.title, "ar"), 20, color=theme.current().gold)
            heading.setWordWrap(True)
            heading.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
            title_row.addWidget(heading, 2)
        self.box.addLayout(title_row)
        self.box.addSpacing(6)
        if tp.lead:
            lead = label(pick(tp.lead, lang), "Lead", wrap=True)
            lead.setStyleSheet(f"QLabel#Lead {{ {content_css(lang, 10.5)} }}")
            self.box.addWidget(lead)
        for fig in self.data.figures_for(tp.id):
            self.box.addSpacing(4)
            self.box.addWidget(Figure(fig["svg"]))
            cap = label(pick(fig["caption"], lang), "FigureCaption", wrap=True)
            cap.setStyleSheet(f"QLabel#FigureCaption {{ {content_css(lang, 9.5)} color: {theme.current().muted}; }}")
            self.box.addWidget(cap)

        if self.data.status == "draft":
            draft = QFrame()
            draft.setObjectName("Draft")
            d = QHBoxLayout(draft)
            d.setContentsMargins(12, 7, 12, 7)
            note = label(pick(self.data.note, lang), wrap=True)
            note.setStyleSheet(f"QLabel {{ {content_css(lang, 9)} }}")
            d.addWidget(note)
            self.box.addWidget(draft)

        controls = QHBoxLayout()
        controls.setSpacing(10)
        controls.addWidget(label(t("SHOW"), "FilterTitle"))
        filters = Segments([("all", t("All")), ("agree", t("Same answer") if self.pair else t("Four agree")),
                            ("differ", t("Differ"))], self.filter)
        filters.changed.connect(self._set_filter)
        controls.addWidget(filters)
        controls.addSpacing(12)
        controls.addWidget(label(t("COMPARE"), "FilterTitle"))
        self._pairs = [None] + list(combinations(SCHOOL_IDS, 2))
        names = {s: pick(self.data.school(s)["name"], lang) for s in SCHOOL_IDS}
        pairs = QComboBox()
        pairs.addItem(t("All four schools"))
        for a, b in self._pairs[1:]:
            pairs.addItem(f"{names[a]}  ↔  {names[b]}")
        pairs.setCurrentIndex(self._pairs.index(self.pair))
        pairs.currentIndexChanged.connect(self._set_pair)
        controls.addWidget(pairs)
        controls.addStretch(1)
        self.box.addSpacing(4)
        self.box.addLayout(controls)

        questions = tp.questions
        agree = sum(1 for q in questions if pair_agreement(q, self.pair) == compare.AGREE)
        if self.pair:
            summary = t("{n} questions · {same} with the same answer · {diff} different",
                        n=len(questions), same=agree, diff=len(questions) - agree)
        else:
            summary = t("{n} questions · {agree} the four agree · {differ} differ",
                        n=len(questions), agree=agree, differ=len(questions) - agree)
        self.box.addWidget(label(summary, "Summary"))
        self.box.addSpacing(4)

        heads = QGridLayout()
        heads.setContentsMargins(17, 0, 13 + 34, 0)
        heads.setHorizontalSpacing(12)
        for col, school in enumerate(SCHOOL_IDS):
            s = self.data.school(school)
            heads.setColumnStretch(col, 1)
            cell = QVBoxLayout()
            cell.setSpacing(0)
            name = label(pick(s["name"], lang), "SchoolHead")
            name.setStyleSheet(f"QLabel#SchoolHead {{ {content_css(lang, 10.5, bold=True)} }}")
            name.setToolTip(pick(s["eponym"], lang))
            cell.addWidget(name)
            if lang != "ar":
                sub = arabic(s["name"]["ar"], 11, color=theme.current().gold)
                sub.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignAbsolute)
                cell.addWidget(sub)
            holder = QWidget()
            holder.setLayout(cell)
            if self.pair and school not in self.pair:
                fade = QGraphicsOpacityEffect(holder)
                fade.setOpacity(0.35)
                holder.setGraphicsEffect(fade)
            heads.addWidget(holder, 0, col)
        self.box.addLayout(heads)

        shown = [q for q in questions if self.filter == "all" or pair_agreement(q, self.pair) == self.filter]
        for q in shown:
            row = Row(self.data, tp, q, lang, self.pair)
            row.clicked.connect(self.select)
            row.star_toggled.connect(self._star)
            self.rows[q.id] = row
            self.box.addWidget(row)
        if not shown:
            self.box.addWidget(label(t("No question in this topic matches the filter."), "Lead"))
        else:
            self.box.addWidget(label(n_("{n} row shown", "{n} rows shown", len(shown)), "Hint"))
        self.box.addStretch(1)
        self.select(self.selected if self.selected in self.rows else None)


class Figure(QWidget):
    """A drawing from figures.json, scaled to the page width (at most its own size twice) and kept in proportion."""

    def __init__(self, svg: str):
        super().__init__()
        self._r = QSvgRenderer(QByteArray(svg.encode("utf-8")), self)
        vb = self._r.viewBoxF()
        self._ratio = vb.height() / vb.width() if vb.width() else 0.4
        self._max = vb.width()
        sp = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sp.setHeightForWidth(True)
        self.setSizePolicy(sp)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, w: int) -> int:
        return int(min(w, self._max) * self._ratio)

    def sizeHint(self) -> QSize:
        return QSize(int(self._max), int(self._max * self._ratio))

    def paintEvent(self, _event) -> None:
        w = min(self.width(), self._max)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._r.render(p, QRectF((self.width() - w) / 2, 0, w, w * self._ratio))
        p.end()
