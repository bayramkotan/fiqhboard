"""The four schools: who founded each, where, who carried it on and where it is followed today; a timeline of the
four imams; and the sources of law each school builds on (usul.json), as a matrix of yes · in part · no."""

from PySide6.QtCore import QRect, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from fiqhboard.core.data import SCHOOL_IDS, pick
from fiqhboard.core.i18n import N_, t
from fiqhboard.gui import theme
from fiqhboard.gui.reference_pages import _Page
from fiqhboard.gui.widgets import Segments, arabic, clear, content_css, direction, label

ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
USE = {"yes": ("●", N_("Yes"), 0), "limited": ("◐", N_("In part"), 2), "no": ("○", N_("No"), 1)}
SECTIONS = [("all", N_("All")), ("profiles", N_("The imams")), ("usul", N_("Sources of law"))]


def years(n: int, lang: str) -> str:
    return str(n).translate(ARABIC_DIGITS) if lang == "ar" else str(n)


class Timeline(QWidget):
    """The four imams on one line of hijri years: a bar from birth to death, the school's name beside it."""

    START, END, STEP = 60, 260, 20

    def __init__(self, schools, lang: str) -> None:
        super().__init__()
        self.schools = [s for s in schools if s.get("born") and s.get("died")]
        self.lang = lang
        self.setMinimumHeight(int(48 * len(self.schools) + 52))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)       # years run left to right in every language

    def paintEvent(self, _event) -> None:
        tok = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        left, right = 150, 24
        width = max(10, self.width() - left - right)

        def x(year: float) -> float:
            return left + (year - self.START) / (self.END - self.START) * width

        font = QFont(self.font())
        font.setPointSizeF(theme.pt(8.5))
        p.setFont(font)
        axis_y = self.height() - 28
        p.setPen(QPen(QColor(tok.border), 1))
        p.drawLine(int(left), axis_y, int(left + width), axis_y)
        p.setPen(QColor(tok.muted))
        for year in range(self.START, self.END + 1, self.STEP):
            p.drawLine(int(x(year)), axis_y, int(x(year)), axis_y + 4)
            p.drawText(QRectF(x(year) - 30, axis_y + 6, 60, 16), Qt.AlignmentFlag.AlignCenter,
                       years(year, self.lang))
        p.drawText(QRectF(0, axis_y + 6, left - 34, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                   t("hijri year"))
        for i, s in enumerate(self.schools):
            strong, soft = theme.answer_color(i)
            y = 14 + i * 48
            bold = QFont(font)
            bold.setBold(True)
            bold.setPointSizeF(theme.pt(10))
            p.setFont(bold)
            p.setPen(QColor(tok.ink))
            p.drawText(QRectF(0, y, left - 14, 26), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       pick(s["name"], self.lang))
            bar = QRectF(x(s["born"]), y + 3, x(s["died"]) - x(s["born"]), 20)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(soft))
            p.drawRoundedRect(bar, 10, 10)
            p.setBrush(QColor(strong))
            p.drawEllipse(QRectF(bar.left() - 1, bar.top() + 4, 12, 12))
            p.drawEllipse(QRectF(bar.right() - 11, bar.top() + 4, 12, 12))
            p.setFont(font)
            p.setPen(QColor(strong))
            p.drawText(bar.adjusted(16, 0, -16, 0), Qt.AlignmentFlag.AlignCenter,
                       f"{years(s['born'], self.lang)} – {years(s['died'], self.lang)}")
            p.setPen(QColor(tok.muted))
            p.drawText(QRectF(bar.right() + 10, y, 220, 26), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       pick(s.get("city", {}), self.lang))
        p.end()


class SchoolsPage(_Page):
    open_term = Signal(str)
    section = "all"

    def title(self) -> tuple[str, str]:
        return t("The four schools"), "المذاهب الأربعة"

    def lead(self) -> str:
        return t("Who founded each school, where, who carried it on and where it is followed today — and on which "
                 "sources each builds its rulings. Years are hijri. All four take the Qur'an, the Sunna, consensus "
                 "and analogy; they part over the rest, and over how one source is weighed against another.")

    def add_controls(self, row: QHBoxLayout) -> None:
        seg = Segments([(k, t(v)) for k, v in SECTIONS], self.section)
        seg.changed.connect(self._section)
        row.addWidget(seg)

    def _section(self, key: str) -> None:
        self.section = key
        self.render()

    # ---------------------------------------------------------------- render
    def render(self) -> None:
        clear(self.list)
        if self.section in ("all", "profiles"):
            self._profiles()
        if self.section in ("all", "usul") and self.data.usul:
            self._usul()
        elif self.section == "usul":
            self.list.addWidget(label(t("This data folder has no sources-of-law table (usul.json)."), "Empty"))

    def _profiles(self) -> None:
        lang = self.lang
        frame, box = self.card()
        box.addWidget(label(t("The imams on one line"), "CardTitle"))
        box.addWidget(Timeline(self.data.schools, lang))
        self.list.addWidget(frame)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)
        for i, s in enumerate(self.data.schools):
            strong, soft = theme.answer_color(i)
            card = QFrame()
            card.setObjectName("Card")
            card.setLayoutDirection(direction(lang))
            card.setStyleSheet(f"QFrame#Card {{ border-top: 4px solid {strong}; }}")
            col = QVBoxLayout(card)
            col.setContentsMargins(20, 14, 20, 16)
            col.setSpacing(6)
            head = QHBoxLayout()
            name = label(pick(s["name"], lang), "CardTitle")
            name.setStyleSheet(f"QLabel#CardTitle {{ color: {strong}; {content_css(lang, 13, bold=True)} }}")
            head.addWidget(name)
            if s.get("born") and s.get("died"):
                span = label(f"{years(s['born'], lang)} – {years(s['died'], lang)}", "Pill")
                span.setToolTip(t("Born and died, in hijri years"))
                head.addWidget(span)
            head.addStretch(1)
            head.addWidget(arabic(pick(s["name"], "ar"), 16, bold=True, color=theme.current().gold))
            col.addLayout(head)
            if s.get("founder"):
                who = label(pick(s["founder"], lang), "CardText", wrap=True)
                who.setStyleSheet(f"QLabel#CardText {{ {content_css(lang, 10.5, bold=True)} }}")
                col.addWidget(who)
            for heading, key in ((t("CITY"), "city"), (t("CARRIED ON BY"), "students"),
                                 (t("FOLLOWED TODAY IN"), "regions")):
                if not s.get(key):
                    continue
                col.addWidget(label(heading, "DrawerHeading"))
                text = label(pick(s[key], lang), "CardText", wrap=True)
                text.setStyleSheet(f"QLabel#CardText {{ {content_css(lang, 9.5)} }}")
                col.addWidget(text)
            col.addStretch(1)
            grid.addWidget(card, i // 2, i % 2)
        self.list.addLayout(grid)

    @staticmethod
    def _height(lab, width: int) -> int:
        lab.ensurePolished()
        rect = lab.fontMetrics().boundingRect(QRect(0, 0, width, 2000), Qt.TextFlag.TextWordWrap, lab.text())
        return rect.height() + 4

    def _usul(self) -> None:
        lang, u = self.lang, self.data.usul
        frame, box = self.card()
        frame.setLayoutDirection(direction(lang))
        head = QHBoxLayout()
        head.addWidget(label(pick(u["title"], lang), "CardTitle"))
        head.addStretch(1)
        head.addWidget(arabic("أصول المذاهب", 15, bold=True, color=theme.current().gold))
        box.addLayout(head)
        if u.get("lead"):
            lead = label(pick(u["lead"], lang), "DrawerMuted", wrap=True)
            box.addWidget(lead)
        legend = QHBoxLayout()
        legend.setSpacing(16)
        for key in ("yes", "limited", "no"):
            sign, text, color = USE[key]
            item = label(f"{sign}  {t(text)}")
            item.setStyleSheet(f"color: {theme.answer_color(color)[0]}; font-weight: 700;")
            legend.addWidget(item)
        legend.addStretch(1)
        box.addLayout(legend)

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(0, 3)
        grid.addWidget(label("", "Hint"), 0, 0)
        for c, school in enumerate(SCHOOL_IDS, start=1):
            grid.setColumnStretch(c, 2)
            h = label(pick(self.data.school(school)["name"], lang), "DrawerHeading")
            h.setAlignment(Qt.AlignmentFlag.AlignCenter)
            grid.addWidget(h, 0, c)
        tok = theme.current()
        for r, row in enumerate(u["rows"], start=1):
            source = QVBoxLayout()
            source.setSpacing(0)
            text = pick(row["label"], lang)
            if row.get("term") and row["term"] in self.data.glossary:
                link = QPushButton(text)
                link.setObjectName("Link")
                link.setCursor(Qt.CursorShape.PointingHandCursor)
                link.setToolTip(t("Open in the glossary"))
                link.clicked.connect(lambda _=False, x=row["term"]: self.open_term.emit(x))
                source.addWidget(link, 0, Qt.AlignmentFlag.AlignLeading)
            else:
                lab = label(text, "CardText")
                lab.setStyleSheet(f"QLabel#CardText {{ {content_css(lang, 10, bold=True)} }}")
                source.addWidget(lab)
            holder = QWidget()
            holder.setLayout(source)
            grid.addWidget(holder, r, 0, Qt.AlignmentFlag.AlignVCenter)
            for c, school in enumerate(SCHOOL_IDS, start=1):
                cell = row["positions"][school]
                sign, word, color = USE[cell["use"]]
                strong, soft = theme.answer_color(color)
                box_cell = QFrame()
                box_cell.setMinimumWidth(170)
                box_cell.setObjectName("UsulCell")
                box_cell.setStyleSheet(f"QFrame#UsulCell {{ background: {soft}; border-radius: 9px; }}"
                                       f"QFrame#UsulCell QLabel {{ background: transparent; }}")
                inner = QVBoxLayout(box_cell)
                inner.setContentsMargins(10, 6, 10, 6)
                inner.setSpacing(2)
                mark = label(f"{sign}  {t(word)}")
                mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
                mark.setStyleSheet(f"color: {strong}; font-weight: 700;")
                inner.addWidget(mark)
                if cell.get("note"):
                    note = label(pick(cell["note"], lang), wrap=True)
                    note.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    note.setStyleSheet(f"color: {tok.ink}; {content_css(lang, 8)}")
                    note.setMinimumHeight(self._height(note, 150))   # a wrapped label in a grid: reserve its lines
                    inner.addWidget(note)
                    box_cell.setToolTip(pick(cell["note"], lang))
                grid.addWidget(box_cell, r, c)
        box.addLayout(grid)
        if u.get("status", "draft") == "draft":
            box.addWidget(label(t("A draft: a summary of the usul literature, still to be checked against it."),
                                "Hint", wrap=True))
        self.list.addWidget(frame)
