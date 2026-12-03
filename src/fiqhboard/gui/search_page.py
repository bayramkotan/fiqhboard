"""Search results: questions, topics, terms, evidence and works, each a card that opens where it lives.
The search itself is core/search.py — the same as `fqb search`."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from fiqhboard.core.data import Data
from fiqhboard.core.i18n import N_, n_, t
from fiqhboard.core.search import KINDS, Hit, search
from fiqhboard.gui.widgets import Segments, clear, content_css, direction, label

KIND_NAMES = {"question": N_("Questions"), "topic": N_("Topics"), "term": N_("Terms"), "evidence": N_("Evidence"),
              "work": N_("Works")}
KIND_ONE = {"question": N_("QUESTION"), "topic": N_("TOPIC"), "term": N_("TERM"), "evidence": N_("EVIDENCE"),
            "work": N_("WORK")}


class HitCard(QFrame):
    clicked = Signal(object)

    def __init__(self, hit: Hit, lang: str) -> None:
        super().__init__()
        self.hit = hit
        self.setObjectName("Hit")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setLayoutDirection(direction(lang))
        box = QVBoxLayout(self)
        box.setContentsMargins(16, 10, 16, 12)
        box.setSpacing(3)
        box.addWidget(label(t(KIND_ONE[hit.kind]), "Kind"))
        title = label(hit.title, "CardTitle", wrap=True)
        title.setStyleSheet(f"QLabel#CardTitle {{ {content_css(lang, 11, bold=True)} }}")
        box.addWidget(title)
        if hit.snippet:
            snippet = label(hit.snippet, "CardText", wrap=True)
            arabic_text = any("؀" <= ch <= "ۿ" for ch in hit.snippet[:40])
            snippet.setStyleSheet(f"QLabel#CardText {{ {content_css('ar' if arabic_text else lang, 9.5)} }}")
            box.addWidget(snippet)

    def mousePressEvent(self, event) -> None:   # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.hit)
        super().mousePressEvent(event)


class SearchPage(QWidget):
    open_hit = Signal(object)

    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.data, self.lang = data, lang
        self.query, self.kind = "", "all"
        scroll = QScrollArea()
        scroll.setObjectName("Scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        body.setObjectName("ScrollBody")
        self.box = QVBoxLayout(body)
        self.box.setContentsMargins(40, 24, 40, 30)
        self.box.setSpacing(10)
        scroll.setWidget(body)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)
        self.render()

    def set_query(self, query: str) -> None:
        self.query, self.kind = query.strip(), "all"
        self.render()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.render()

    def _kind(self, kind: str) -> None:
        self.kind = kind
        self.render()

    def render(self) -> None:
        clear(self.box)
        if not self.query:
            self.box.addWidget(label(t("Search"), "PageTitle"))
            self.box.addWidget(label(t("Type in the field above: a word of a question, a term, a verse or a book, in "
                                       "English, Turkish or Arabic. Arabic diacritics and letter forms are ignored, "
                                       "so النية finds النِّيَّة; Latin letters ignore case and accents, so wajib "
                                       "finds wājib."), "Lead", wrap=True))
            self.box.addStretch(1)
            return
        hits = search(self.data, self.query, self.lang)
        self.box.addWidget(label(t("“{q}”", q=self.query), "PageTitle"))
        counts = {k: sum(1 for h in hits if h.kind == k) for k in KINDS}
        self.box.addWidget(label(n_("{n} result", "{n} results", len(hits)), "Summary"))
        if hits:
            options = [("all", t("All") + f"  {len(hits)}")] + [
                (k, f"{t(KIND_NAMES[k])}  {counts[k]}") for k in KINDS if counts[k]]
            seg = Segments(options, self.kind)
            seg.changed.connect(self._kind)
            row = QHBoxLayout()
            row.addWidget(seg)
            row.addStretch(1)
            self.box.addLayout(row)
        shown = [h for h in hits if self.kind in ("all", h.kind)]
        for h in shown:
            card = HitCard(h, self.lang)
            card.clicked.connect(self.open_hit.emit)
            self.box.addWidget(card)
        if not hits:
            self.box.addWidget(label(t("Nothing found. Try fewer words, or the word in another language."), "Empty",
                                     wrap=True))
        self.box.addStretch(1)

