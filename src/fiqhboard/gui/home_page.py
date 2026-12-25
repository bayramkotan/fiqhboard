"""The start page: what fiqhboard holds, the topics as cards, and two pictures of the comparison — how often two
schools give the same answer, and which school stands alone how often."""

import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import (QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QPushButton, QScrollArea, QVBoxLayout,
                               QWidget)

from fiqhboard.core import stats
from fiqhboard.core.data import SCHOOL_IDS, Data, pick
from fiqhboard.core import i18n
from fiqhboard.core.i18n import n_, t
from fiqhboard.gui import theme
from fiqhboard.gui.charts import AgreementGrid, Bars, SplitBar
from fiqhboard.gui.widgets import FlowLayout, arabic, content_css, direction, label

VERSE = "فَاسْأَلُوا أَهْلَ الذِّكْرِ إِن كُنتُمْ لَا تَعْلَمُونَ"
EXAMPLES = ("niyya", "wājib", "النية", "khuff")


class Card(QFrame):
    clicked = Signal(str)

    def __init__(self, key: str) -> None:
        super().__init__()
        self.key = key
        self.setObjectName("TopicCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event) -> None:   # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.key)
        super().mousePressEvent(event)


def question_of_the_day(data: Data, day: datetime.date | None = None):
    """One (topic, question) for the day: the same all day, a different one the next, walking every question."""
    rows = [(topic, q) for topic in data.topics for q in topic.questions]
    if not rows:
        return None
    day = day or datetime.date.today()
    # A stride prime to most counts spreads neighbouring days across the books instead of walking one topic.
    return rows[(day.toordinal() * 97) % len(rows)]


class HomePage(QWidget):
    open_topic = Signal(str)
    open_question = Signal(str, str)
    search_requested = Signal(str)

    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.data, self.lang = data, lang
        scroll = QScrollArea()
        scroll.setObjectName("Scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        body.setObjectName("ScrollBody")
        box = QVBoxLayout(body)
        box.setContentsMargins(44, 30, 44, 36)
        box.setSpacing(12)
        scroll.setWidget(body)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)

        verse = arabic(VERSE, 26, color=theme.current().gold)
        verse.setAlignment(Qt.AlignmentFlag.AlignLeading)
        verse.setToolTip(t("Qur'an, al-Nahl 16:43 — “Ask the people of knowledge, if you do not know.”"))
        box.addWidget(verse)
        box.addWidget(label(t("Compare the four schools"), "PageTitle"))
        intro = label(t("Hanafi, Maliki, Shafi'i and Hanbali side by side. Every row is one question every school can "
                        "answer; every answer is given in the school's own terms, with the book it comes from and "
                        "the evidence behind it. For learning, not fatwa."), "Lead", wrap=True)
        intro.setMaximumWidth(860)
        box.addWidget(intro)

        chips = QHBoxLayout()
        chips.setSpacing(8)
        chips.addWidget(label(t("Try a search:"), "Hint"))
        for word in EXAMPLES:
            b = QPushButton(word)
            b.setObjectName("Ghost")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            if any("؀" <= ch <= "ۿ" for ch in word):
                b.setStyleSheet(f"QPushButton#Ghost {{ {theme.font_css(theme.arabic_font(12))} }}")
            b.clicked.connect(lambda _=False, w=word: self.search_requested.emit(w))
            chips.addWidget(b)
        chips.addStretch(1)
        box.addLayout(chips)

        if data.status == "draft":
            draft = QFrame()
            draft.setObjectName("Draft")
            d = QHBoxLayout(draft)
            d.setContentsMargins(14, 9, 14, 9)
            note = label(pick(data.note, lang), wrap=True)
            note.setStyleSheet(f"QLabel {{ {content_css(lang, 9.5)} }}")
            d.addWidget(note)
            box.addWidget(draft)

        totals = stats.totals(data)
        tiles = QHBoxLayout()
        tiles.setSpacing(12)
        figures = ((totals["topics"], t("topics")), (totals["questions"], t("questions")),
                   (totals["agree"], t("the four agree")), (totals["positions"], t("positions")),
                   (totals["other_views"], t("other views")), (totals["checked"], t("checked to the page")))
        for value, text in figures:
            tile = QFrame()
            tile.setObjectName("Tile")
            tb = QVBoxLayout(tile)
            tb.setContentsMargins(16, 10, 16, 12)
            tb.setSpacing(0)
            tb.addWidget(label(str(value), "TileValue"))
            tb.addWidget(label(text.upper() if not i18n.rtl() else text, "TileLabel", wrap=True))
            # The label wraps, so six tiles share the row however narrow the window: unwrapped, the sixth ran
            # past the window's edge.
            tiles.addWidget(tile, 1)
        box.addSpacing(6)
        box.addLayout(tiles)

        today = question_of_the_day(data)
        if today is not None:
            box.addSpacing(14)
            box.addWidget(self._today(*today))

        box.addSpacing(14)
        head = QHBoxLayout()
        head.addWidget(label(t("Topics"), "Section"))
        head.addStretch(1)
        box.addLayout(head)
        # One chip per book, and All: with ninety topics the grid is long, and a book is what one looks for.
        chip_row = QWidget()
        chip_row.setLayoutDirection(direction(lang))
        chips = FlowLayout(chip_row, 6)
        self.filters = QButtonGroup(self)
        self.filters.setExclusive(True)
        books: list[tuple[str, str]] = []
        for topic in data.topics:
            name = (pick(topic.path, lang) or [""])[0]
            key = (topic.path.get("en") or [name])[0]
            if all(key != k for k, _n in books):
                books.append((key, name))
        for key, name in [("", t("All"))] + books:
            b = QPushButton(name)
            b.setObjectName("Chip")
            b.setCheckable(True)
            b.setChecked(key == "")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setProperty("book", key)
            b.setStyleSheet(f"QPushButton#Chip {{ {content_css(lang, 9.5)} }}")
            self.filters.addButton(b)
            chips.addWidget(b)
        box.addWidget(chip_row)
        self.filters.buttonClicked.connect(lambda b: self.show_book(b.property("book")))
        grid = QGridLayout()
        grid.setSpacing(12)
        self.grid = grid
        self.cards: list[tuple[str, QFrame]] = []
        counts = {c.topic: c for c in stats.by_topic(data)}
        for i, topic in enumerate(data.topics):
            card = Card(topic.id)
            self.cards.append(((topic.path.get("en") or [""])[0], card))
            card.clicked.connect(self.open_topic.emit)
            card.setLayoutDirection(direction(lang))
            cb = QVBoxLayout(card)
            cb.setContentsMargins(18, 14, 18, 16)
            cb.setSpacing(6)
            cb.addWidget(label("  ›  ".join(pick(topic.path, lang)).upper() if lang != "ar"
                               else "  ›  ".join(pick(topic.path, lang)), "CardPath"))
            head = QHBoxLayout()
            title = label(pick(topic.title, lang), "CardTitle", wrap=True)
            title.setStyleSheet(f"QLabel#CardTitle {{ {content_css(lang, 12.5, bold=True)} }}")
            head.addWidget(title, 1)
            if lang != "ar":
                # The Arabic title wraps and keeps to a share of the card: a long one would otherwise widen the
                # card, and with it the whole page, past the window's edge.
                ar = arabic(pick(topic.title, "ar"), 15, color=theme.current().gold)
                ar.setWordWrap(True)
                ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
                natural = QFontMetrics(theme.arabic_font(15)).horizontalAdvance(ar.text()) + 12
                ar.setMinimumWidth(min(natural, 250))
                ar.setMaximumWidth(300)
                head.addWidget(ar, 0, Qt.AlignmentFlag.AlignTop)
            cb.addLayout(head)
            c = counts[topic.id]
            cb.addWidget(SplitBar(c.agree, c.questions))
            cb.addWidget(label(n_("{n} question", "{n} questions", c.questions) + "  ·  "
                               + t("{agree} the four agree · {differ} differ", agree=c.agree, differ=c.differ), "Hint"))
            grid.addWidget(card, i // 2, i % 2)
        box.addLayout(grid)

        box.addSpacing(14)
        box.addWidget(label(t("Section by section"), "Section"))
        sections = QFrame()
        sections.setObjectName("Card")
        sections.setLayoutDirection(direction(lang))
        sb = QVBoxLayout(sections)
        sb.setContentsMargins(20, 14, 20, 14)
        sb.setSpacing(4)
        for c in stats.by_section(data):
            first = data.topic(c.topics[0])
            path = pick(first.path, lang) if first else c.key
            name = path[0] if isinstance(path, list) and path else str(path)
            row = QHBoxLayout()
            title = label(name, "CardTitle")
            title.setStyleSheet(f"QLabel#CardTitle {{ {content_css(lang, 11, bold=True)} }}")
            row.addWidget(title)
            row.addStretch(1)
            row.addWidget(label(n_("{n} question", "{n} questions", c.questions), "Hint"))
            sb.addLayout(row)
            sb.addWidget(SplitBar(c.agree, c.questions))
            text = t("{agree} the four agree · {differ} differ", agree=c.agree, differ=c.differ)
            if c.apart:
                text += "  ·  " + t("most often apart: {a} and {b} ({n})", a=pick(data.school(c.apart[0])["name"], lang),
                                     b=pick(data.school(c.apart[1])["name"], lang), n=c.apart_count)
            sb.addWidget(label(text, "Hint", wrap=True))
            sb.addSpacing(8)
        box.addWidget(sections)

        box.addSpacing(14)
        pics = QHBoxLayout()
        pics.setSpacing(16)
        names = [pick(data.school(s)["name"], lang) for s in SCHOOL_IDS]
        left = QFrame()
        left.setObjectName("Card")
        lb = QVBoxLayout(left)
        lb.setContentsMargins(20, 16, 20, 16)
        lb.addWidget(label(t("How often two schools give the same answer"), "Section"))
        lb.addWidget(label(t("Over every question, the relied-upon view of each school. The darker the square, the "
                             "more often the two agree."), "Hint", wrap=True))
        lb.addWidget(AgreementGrid(list(SCHOOL_IDS), names, stats.pairwise(data)))
        pics.addWidget(left, 3)
        right = QFrame()
        right.setObjectName("Card")
        rb = QVBoxLayout(right)
        rb.setContentsMargins(20, 16, 20, 16)
        rb.addWidget(label(t("Standing alone"), "Section"))
        rb.addWidget(label(t("Questions where one school gives an answer and the other three agree on another."),
                           "Hint", wrap=True))
        lone = stats.alone(data)
        rb.addWidget(Bars([(n, lone[s]) for n, s in zip(names, SCHOOL_IDS)]))
        rb.addStretch(1)
        pics.addWidget(right, 2)
        box.addLayout(pics)
        box.addSpacing(8)
        box.addWidget(label(t("The agreement of the four schools is not ijmāʿ: fiqhboard shows ijmāʿ only where a "
                              "source claims it, and names that source."), "Hint", wrap=True))
        box.addStretch(1)

    def show_book(self, book: str) -> None:
        """Only the cards of one book (by its English name), or every card for ''; the grid closes up."""
        while self.grid.count():
            self.grid.takeAt(0)
        shown = 0
        for key, card in self.cards:
            visible = not book or key == book
            card.setVisible(visible)
            if visible:
                self.grid.addWidget(card, shown // 2, shown % 2)
                shown += 1

    def _today(self, topic, question) -> QFrame:
        """The question of the day: its topic, the question, and the four answers, with a way into the matrix."""
        lang, data = self.lang, self.data
        frame = QFrame()
        frame.setObjectName("Today")
        frame.setLayoutDirection(direction(lang))
        fb = QVBoxLayout(frame)
        fb.setContentsMargins(22, 16, 22, 18)
        fb.setSpacing(8)
        top = QHBoxLayout()
        top.addWidget(label(t("Question of the day"), "TodayKicker"))
        top.addStretch(1)
        path = label(" › ".join(pick(topic.path, lang)), "Hint")
        top.addWidget(path)
        fb.addLayout(top)
        text = label(pick(question.text, lang), "TodayQuestion", wrap=True)
        text.setStyleSheet(f"QLabel#TodayQuestion {{ {content_css(lang, 15, bold=True)} }}")
        fb.addWidget(text)
        if lang != "ar":
            ar = arabic(pick(question.text, "ar"), 15, color=theme.current().gold)
            ar.setWordWrap(True)
            ar.setAlignment(Qt.AlignmentFlag.AlignRight)
            fb.addWidget(ar)
        row = QHBoxLayout()
        row.setSpacing(10)
        order = [a.id for a in question.answers]
        for school in SCHOOL_IDS:
            pos = question.positions.get(school)
            cell = QVBoxLayout()
            cell.setSpacing(3)
            name = label(pick(data.school(school)["name"], lang), "TodaySchool")
            cell.addWidget(name)
            if pos is not None:
                answer = question.answer(pos.answer)
                index = order.index(pos.answer) if pos.answer in order else 0
                strong, soft = (theme.scale_color(index) if question.ordered else theme.answer_color(index))
                chip = label(pick(answer.label, lang) if answer else pos.answer, wrap=True)
                chip.setStyleSheet(f"QLabel {{ background: {soft}; color: {strong}; border-radius: 8px; "
                                   f"padding: 4px 10px; {content_css(lang, 9.5, bold=True)} }}")
                cell.addWidget(chip)
            cell.addStretch(1)
            row.addLayout(cell, 1)
        fb.addLayout(row)
        go = QHBoxLayout()
        go.addStretch(1)
        open_it = QPushButton(t("Open with the sources"))
        open_it.setObjectName("Primary")
        open_it.setCursor(Qt.CursorShape.PointingHandCursor)
        open_it.clicked.connect(lambda: self.open_question.emit(topic.id, question.id))
        go.addWidget(open_it)
        fb.addLayout(go)
        return frame
