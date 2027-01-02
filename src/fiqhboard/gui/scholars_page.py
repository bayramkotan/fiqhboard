"""Scholars: the chains of learning behind the four schools, drawn four ways — the generations from the Prophet ﷺ
down, the lifetimes on one line of years, the cities and the roads between them, and the lineages (nasab). Click a
person: the lines that run through them light up, and the panel beside the drawing tells their life, their teachers
and students, whom they met and where, each with the passage of al-Dhahabī's Siyar it rests on."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QGraphicsItem,
    QGraphicsPathItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from fiqhboard.core.data import SCHOOL_IDS, Data, pick
from fiqhboard.core.i18n import t
from fiqhboard.core.scholars import ce
from fiqhboard.gui import theme
from fiqhboard.gui.diagram_page import DiagramView


class ScholarView(DiagramView):
    """The drawing's view: the wheel zooms (no Ctrl needed — dragging pans), from far out to close up."""

    def wheelEvent(self, event) -> None:     # noqa: N802
        if event.angleDelta().y():
            self.zoom(1.15 if event.angleDelta().y() > 0 else 1 / 1.15)

    def zoom(self, factor: float) -> None:
        current = self.transform().m11()
        if (factor > 1 and current < 4) or (factor < 1 and current > 0.04):    # never stuck beyond a limit
            self.scale(factor, factor)
from fiqhboard.gui.widgets import RIGHT, Segments, arabic, clear, content_css, label, oir_link

NODE_W, NODE_H, NODE_GAP, ROW_STEP, BAND_PAD, PER_ROW, LABEL_W = 160, 60, 14, 92, 52, 9, 170
SCHOOL_INDEX = {s: i for i, s in enumerate(SCHOOL_IDS)}
YEAR_PX, YEAR_FROM, YEAR_TO, ROW_H = 5.0, -60, 300, 27
MAP_K, MAP_LON0, MAP_LAT0 = 25.0, 8.0, 38.5

# water, roughly: enough to place the cities, not a survey (lon, lat)
SEAS = {
    "med": [(8, 38.5), (10, 37), (11, 35.5), (10.2, 34.4), (11, 33.4), (15, 32.3), (19.8, 30.6), (20.1, 32), (25, 31.7),
            (29.5, 31.1), (32.3, 31.3), (34.2, 31.3), (34.9, 32.5), (35.5, 33.9), (35.9, 35.2), (36.1, 36.6), (34.5, 36.8),
            (32, 36.1), (30, 36.2), (28, 36.7), (27, 37.8), (26, 38.5)],
    "red": [(32.5, 29.9), (33.6, 27.9), (35, 26), (37.2, 22), (38.5, 20), (39.5, 17.5), (41, 15), (43.3, 12.6),
            (43.5, 13.3), (42.6, 15.5), (41.6, 17.5), (40.2, 20), (39.1, 21.5), (38.1, 23.5), (36.6, 25.5), (35.1, 28),
            (34.6, 29.4), (33.4, 28.3)],
    "gulf": [(48, 30), (50, 29.8), (51, 28.3), (52.5, 27.3), (54.5, 26.6), (56.3, 27.1), (56.5, 26.2), (56.1, 25.4), (55, 25),
             (54, 24.2), (52, 24), (51.6, 25.2), (51, 26), (50, 26.2), (50.1, 27), (49, 28), (48.4, 28.6)],
}
LABEL_AT = {"taif": (4, 6), "mecca": (-60, -6), "wasit": (6, 4), "kufa": (-58, 4), "baghdad": (6, -22),
            "basra": (6, 0), "beirut": (-58, -20), "damascus": (8, -6), "gaza": (-50, -4), "madina": (8, -10)}
RIVERS = [[(38.5, 37.5), (40, 36), (41, 34.5), (43, 33.4), (44.3, 32), (46, 31), (47.6, 30.4)],
          [(40.5, 37.9), (42.5, 36.5), (43.4, 35.0), (44.4, 33.3), (45.8, 32.3), (47, 31), (47.6, 30.4)],
          [(31.3, 31.4), (31.2, 30), (31.0, 28), (32.5, 25.5), (32.9, 23.6)]]


def mono(size: float, bold: bool = False) -> QFont:
    f = QFont()
    f.setPointSizeF(theme.pt(size))
    f.setBold(bold)
    return f


def amiri(size: float, bold: bool = False) -> QFont:
    f = QFont(theme.arabic_family())
    f.setPointSizeF(theme.pt(size))
    f.setBold(bold)
    return f


def colors_of(p: dict) -> tuple[str, str, str]:
    """(fill, border, ink) for a person: the school's colour for its imams and their companions, gold for the
    Prophet ﷺ, the soft lapis for the Companions, the surface for the rest."""
    tk = theme.current()
    if p["generation"] == "prophet":
        return tk.gilt, tk.gold, tk.ink
    if p.get("school"):
        strong, soft = theme.answer_color(SCHOOL_INDEX[p["school"]])
        return soft, strong, tk.ink
    if p["generation"] == "sahaba":
        return tk.lapis_soft, tk.lapis, tk.ink
    return tk.surface, tk.border, tk.ink


def kind_pen(kind: str, lit: bool, dim: bool) -> QPen:
    tk = theme.current()
    color = QColor(tk.gold if kind == "suhba" else tk.lapis if kind == "studied" else tk.muted)
    if lit:
        color = QColor(tk.gold)
    if dim:
        color.setAlphaF(0.16)
    pen = QPen(color, 3.2 if lit else 1.8 if kind == "studied" else 1.3)
    if kind == "suhba":
        pen.setStyle(Qt.PenStyle.DashLine)
    elif kind == "narrated":
        pen.setStyle(Qt.PenStyle.DotLine)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    return pen


class PersonItem(QGraphicsItem):
    """A person as a card: the Arabic name with its honorific, the name in the reader's language, the death year."""

    def __init__(self, page: "ScholarsPage", pid: str, w: float = NODE_W, h: float = NODE_H) -> None:
        super().__init__()
        self.page, self.pid, self.w, self.h = page, pid, w, h
        self.dim = False
        self.selected = False
        self.setAcceptHoverEvents(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setZValue(2)
        self.setData(0, pid)
        s, lang = page.s, page.lang
        p = s.people[pid]
        died = f"† {p['died']}" if p.get("died") is not None else ""
        self.setToolTip(f"<b>{s.name(pid, lang, honor=True)}</b><br><span style='font-family:{theme.arabic_family()};"
                        f"font-size:14pt'>{s.arabic(pid)}</span><br>{died} {t('AH')}<br><br>{pick(p['life'], lang)}")

    def boundingRect(self) -> QRectF:     # noqa: N802
        return QRectF(-3, -3, self.w + 6, self.h + 6)

    def paint(self, painter: QPainter, _option, _widget=None) -> None:
        tk = theme.current()
        s = self.page.s
        p = s.people[self.pid]
        fill, border, ink = colors_of(p)
        painter.setOpacity(0.22 if self.dim else 1.0)
        rect = QRectF(0, 0, self.w, self.h)
        founder = p.get("role") in ("founder", "prophet")
        if self.selected:
            painter.setPen(QPen(QColor(tk.gold), 3.5))
        else:
            painter.setPen(QPen(QColor(border), 2.4 if founder else 1.2))
        painter.setBrush(QBrush(QColor(fill)))
        painter.drawRoundedRect(rect, 9, 9)
        if founder and not self.selected:              # a second, inner rule for the imams: a gilt frame
            painter.setPen(QPen(QColor(tk.gold), 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect.adjusted(3, 3, -3, -3), 7, 7)
        painter.setPen(QColor(ink))
        lang = self.page.lang
        main = p["name"]["ar"] if lang == "ar" else s.name(self.pid, lang)
        font = amiri if lang == "ar" else mono
        size = (11.5 if lang == "ar" else 9.4) if self.h > 40 else (10 if lang == "ar" else 8.4)
        painter.setFont(font(size, bold=founder or lang != "ar"))
        while size > 6.5 and painter.fontMetrics().horizontalAdvance(main) > self.w - 14:
            size -= 0.4
            painter.setFont(font(size, bold=founder or lang != "ar"))
        painter.drawText(QRectF(6, 3, self.w - 12, self.h * 0.52), Qt.AlignmentFlag.AlignCenter,
                         painter.fontMetrics().elidedText(main, Qt.TextElideMode.ElideRight, int(self.w - 12)))
        if self.h > 40:                                # the second line: the other script and the death year
            painter.setPen(QColor(tk.muted))
            died = f"  † {p['died']}" if p.get("died") is not None and p["generation"] != "prophet" else ""
            if lang == "ar":
                painter.setFont(mono(7.6))
                other = s.name(self.pid, "en")
            else:
                painter.setFont(amiri(8.6))
                other = p["name"]["ar"]
            other = painter.fontMetrics().elidedText(other, Qt.TextElideMode.ElideRight, int(self.w - 60))
            painter.drawText(QRectF(6, self.h * 0.52, self.w - 12, self.h * 0.44), Qt.AlignmentFlag.AlignCenter,
                             "\u2066\u2068" + other + "\u2069" + died + "\u2069")    # isolated: the year stays after the name

class ScholarScene(QGraphicsScene):
    """A click (not a drag) on anything that names a person selects them — cards, bars, names alike."""

    def __init__(self, page: "ScholarsPage") -> None:
        super().__init__(page)
        self.page = page
        self._down = None

    def mousePressEvent(self, event) -> None:     # noqa: N802
        self._down = event.scenePos()
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:     # noqa: N802 — a double click opens the person on their own
        super().mouseDoubleClickEvent(event)
        for item in self.items(event.scenePos()):
            pid = item.data(0)
            if pid:
                QTimer.singleShot(0, lambda p=pid: self.page.popup(p))
                return

    def mouseReleaseEvent(self, event) -> None:     # noqa: N802
        super().mouseReleaseEvent(event)
        if self._down is None or (event.scenePos() - self._down).manhattanLength() > 4:
            return
        for item in self.items(event.scenePos()):
            pid = item.data(0)
            if pid:
                QTimer.singleShot(0, lambda p=pid: self.page.select(p))     # not while this scene is in an event
                return


class ScholarsPage(QWidget):
    """The Scholars page (Ctrl+8)."""

    language_requested = Signal(str)
    open_book = Signal(str, int, int, str)          # work, volume, page, the quoted passage

    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.data, self.lang = data, lang
        self.s = data.scholars
        self.mode = "schools"                            # the simplest drawing first; the others stay a click away
        self.selected: str | None = "shafii" if self.s and "shafii" in self.s.people else None
        self.school = "all"
        self.until: int | None = None                    # Timeline and Map: only those whose life had begun by then
        self.player = QTimer(self)
        self.player.setInterval(140)
        self.player.timeout.connect(self._step)
        self.items: dict[str, PersonItem] = {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32, 22, 28, 18)
        lay.setSpacing(8)
        self.head = QVBoxLayout()
        lay.addLayout(self.head)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.view = ScholarView()
        self.scene = ScholarScene(self)
        self.view.setScene(self.scene)
        split.addWidget(self.view)
        self.panel = QScrollArea()
        self.panel.setWidgetResizable(True)
        self.panel.setObjectName("Drawer")
        self.panel.setMinimumWidth(360)
        self.panel.setFrameShape(QFrame.Shape.NoFrame)
        self.panel.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        split.addWidget(self.panel)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 1)
        split.setSizes([900, 400])
        lay.addWidget(split, 1)
        self.render()

    def showEvent(self, event) -> None:     # noqa: N802 — fit the drawing once the view has its real size
        super().showEvent(event)
        QTimer.singleShot(0, self.fit)

    # ---------------------------------------------------------------- the page around the drawing
    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.render()

    def render(self) -> None:
        clear(self.head)
        lang = self.lang
        row = QHBoxLayout()
        title = label(t("Scholars"), "PageTitle")
        row.addWidget(title)
        row.addStretch(1)
        if lang != "ar":
            row.addWidget(arabic("أعلام الفقهاء وسلاسلهم", 20, color=theme.current().gold))
        self.head.addLayout(row)
        if not self.s:
            self.head.addWidget(label(t("This data folder has no scholars (scholars.json)."), "Lead"))
            self.scene.clear()
            return
        lead = label(t("Who learned from whom, from the Prophet ﷺ down to the pupils of the four imams; who met whom, "
                       "and where. Click a person to light up the chains that run through them."), "Lead", wrap=True)
        self.head.addWidget(lead)
        note = label(pick(self.s.raw.get("note", {}), lang), "Hint", wrap=True)
        note.setStyleSheet(f"QLabel#Hint {{ {content_css(lang, 9.5)} }}")
        self.head.addWidget(note)

        controls = QHBoxLayout()
        controls.setSpacing(10)
        views = Segments([("schools", t("Four schools")), ("person", t("One person")), ("chains", t("Chains")), ("timeline", t("Timeline")), ("map", t("Map")),
                          ("lineage", t("Lineage"))], self.mode)
        views.changed.connect(self._mode)
        self.views = views
        controls.addWidget(views)
        controls.addStretch(1)
        school = QComboBox()
        school.addItem(t("All schools"), "all")
        for sc in self.data.schools:
            school.addItem(pick(sc["name"], lang), sc["id"])
        school.setCurrentIndex(max(0, school.findData(self.school)))
        school.setToolTip(t("Light up the chains that lead to a school's imam and go on from him"))
        school.currentIndexChanged.connect(lambda _i: self._school(school.currentData()))
        controls.addWidget(school)
        self.find = QLineEdit()
        self.find.setPlaceholderText(t("Find a person"))
        self.find.setClearButtonEnabled(True)
        self.find.returnPressed.connect(self._find)
        self.find.setMaximumWidth(240)
        self.find.setMinimumWidth(150)
        controls.addWidget(self.find)
        self.head.addLayout(controls)
        # A second row for the years and the zoom: all in one row, the page was wider than a laptop screen and
        # the window could not be made narrower than that.
        controls = QHBoxLayout()
        controls.setSpacing(10)
        self.years = QWidget()
        yl = QHBoxLayout(self.years)
        yl.setContentsMargins(0, 0, 0, 0)
        yl.setSpacing(6)
        self.year_slider = QSlider(Qt.Orientation.Horizontal)
        self.year_slider.setRange(0, YEAR_TO + 5)           # the last step means every year
        self.year_slider.setSingleStep(5)
        self.year_slider.setPageStep(20)
        self.year_slider.setMinimumWidth(160)
        self.year_slider.setValue(YEAR_TO + 5 if self.until is None else self.until)
        self.year_slider.setToolTip(t("Up to the year"))
        self.year_slider.valueChanged.connect(self._year)
        self.year_label = label("", "Hint")
        self.play = QPushButton(t("Play"))
        self.play.clicked.connect(self._play)
        yl.addWidget(self.play)
        yl.addWidget(self.year_slider)
        yl.addWidget(self.year_label)
        self._year_text()
        controls.addWidget(self.years)
        self.years.setVisible(self.mode in ("timeline", "map"))
        controls.addStretch(1)
        for text, tip, slot in (("−", t("Zoom out"), lambda: self.view.zoom(1 / 1.2)),
                                ("+", t("Zoom in"), lambda: self.view.zoom(1.2)),
                                (t("Fit"), t("Fit the drawing to the window"), self.fit),
                                (t("Export"), t("Export the diagram"), self.export)):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(slot)
            controls.addWidget(b)
        self.head.addLayout(controls)
        self.head.addWidget(self._legend())
        self.draw()
        self.show_person()

    def _legend(self) -> QWidget:
        tk = theme.current()
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)
        for kind in ("suhba", "studied", "narrated"):
            k = self.s.kinds.get(kind)
            glyph = {"suhba": "╌╌╌", "studied": "━━━", "narrated": "┄┄┄"}[kind]
            color = tk.gold if kind == "suhba" else tk.lapis if kind == "studied" else tk.muted
            lab = label(f"<span style='color:{color};font-weight:700'>{glyph}</span> "
                        f"{pick(k['name'], self.lang) if k else kind}", "Hint", rich=True)
            row.addWidget(lab)
        for sc in self.data.schools:
            strong, soft = theme.answer_color(SCHOOL_INDEX[sc["id"]])
            row.addWidget(label(f"<span style='color:{strong};font-size:14pt'>■</span> "
                                f"{pick(sc['name'], self.lang)}", "Hint", rich=True))
        row.addStretch(1)
        return w

    def _mode(self, key: str) -> None:
        self.mode = key
        if getattr(self, "views", None):
            self.views.set_current(key)
        if getattr(self, "years", None):
            self.years.setVisible(key in ("timeline", "map"))
            if key not in ("timeline", "map"):
                self.player.stop()
                self.play.setText(t("Play"))
        self.draw()

    # ---------------------------------------------------------------- the years (Timeline, Map)
    def _year_text(self) -> None:
        self.year_label.setText(t("All years") if self.until is None
                                else t("Up to {y} AH ({c} CE)", y=self.until, c=ce(self.until)))

    def _year(self, value: int) -> None:
        self.until = None if value > YEAR_TO else value
        self._year_text()
        if self.mode in ("timeline", "map"):
            self.draw(keep_view=True)

    def _play(self) -> None:
        if self.player.isActive():
            self.player.stop()
            self.play.setText(t("Play"))
            return
        if self.until is None or self.until >= YEAR_TO:
            self.year_slider.setValue(0)
        self.play.setText(t("Stop"))
        self.player.start()

    def _step(self) -> None:
        value = self.year_slider.value() + 5
        self.year_slider.setValue(value)
        if value > YEAR_TO:
            self.player.stop()
            self.play.setText(t("Play"))

    def began(self, pid: str) -> bool:
        """True when, by the chosen year, the person's life had begun (no year chosen: everyone)."""
        if self.until is None:
            return True
        p = self.s.people[pid]
        start = p.get("born") if p.get("born") is not None else (p.get("died") or 0) - 65
        return start <= self.until

    def _school(self, key: str) -> None:
        self.school = key or "all"
        founder = next((pid for pid, p in self.s.people.items()
                        if p.get("school") == self.school and p.get("role") == "founder"), None)
        if founder:
            self.select(founder)
        else:
            self.draw()

    def _find(self) -> None:
        hits = self.s.find(self.find.text(), self.lang)
        if hits:
            self.select(hits[0])
            item = self.items.get(hits[0])
            if item:
                self.view.centerOn(item)

    def select(self, pid: str | None) -> None:
        self.selected = pid
        self.draw(keep_view=True)
        self.show_person()

    # ---------------------------------------------------------------- what lights up
    def focus(self) -> tuple[set, set, set]:
        """(people in focus, links lit, everyone) for the selection: the person, their chains up and down."""
        if not self.selected or self.selected not in self.s.people:
            return set(self.s.people), set(), set(self.s.people)
        sel = self.selected
        up, down = self.s.ancestors(sel), self.s.descendants(sel)
        lit = set()
        for i, link in enumerate(self.s.links):
            a, b = link["from"], link["to"]
            if (b in up | {sel} and a in up) or (a in down | {sel} and b in down):
                lit.add(i)
        return up | down | {sel}, lit, set(self.s.people)

    # ---------------------------------------------------------------- drawing
    def draw(self, keep_view: bool = False) -> None:
        if not self.s:
            return
        center = self.view.mapToScene(self.view.viewport().rect().center()) if keep_view else None
        transform = self.view.transform() if keep_view else None
        self.scene.clear()
        self.items = {}
        tk = theme.current()
        self.scene.setBackgroundBrush(QBrush(QColor(tk.window)))
        {"schools": self._schools, "person": self._one_person, "chains": self._chains, "timeline": self._timeline,
         "map": self._map, "lineage": self._lineage}[self.mode]()
        self.scene.setSceneRect(self.scene.itemsBoundingRect().adjusted(-30, -30, 30, 30))
        if keep_view and transform is not None:
            self.view.setTransform(transform)
            self.view.centerOn(center)
        else:
            self.view.resetTransform()
            self.fit()

    def fit(self) -> None:
        """Fit the drawing — on the map, the cities rather than the whole sheet of land around them."""
        if self.mode == "map" and self.s and self.s.cities:
            pts = [self._xy(c) for c in self.s.cities]
            xs, ys = [p.x() for p in pts], [p.y() for p in pts]
            rect = QRectF(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)).adjusted(-120, -90, 120, 90)
            self.view.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
        else:
            self.view.fit()

    def _person(self, pid: str, x: float, y: float, w: float = NODE_W, h: float = NODE_H, dim: bool = False) -> PersonItem:
        item = PersonItem(self, pid, w, h)
        item.setPos(x, y)
        item.dim = dim
        item.selected = pid == self.selected
        self.scene.addItem(item)
        self.items[pid] = item
        return item

    def _text(self, text: str, x: float, y: float, font: QFont, color: str, center: bool = False):
        item = QGraphicsSimpleTextItem(text)
        item.setFont(font)
        item.setBrush(QBrush(QColor(color)))
        r = item.boundingRect()
        item.setPos(x - (r.width() / 2 if center else 0), y)
        self.scene.addItem(item)
        return item

    # ---- 0a. the four schools, each one line of learning from the Prophet ﷺ to its imam, and his students
    def _schools(self) -> None:
        tk = theme.current()
        s, lang = self.s, self.lang
        prophet = next((pid for pid, p in s.people.items() if p["generation"] == "prophet"), None)
        founders = []
        for sc in self.data.schools:
            f = next((pid for pid, p in s.people.items() if p.get("school") == sc["id"] and p.get("role") == "founder"), None)
            if f:
                founders.append((sc, f))
        if not prophet or not founders:
            return
        kind = {(link["from"], link["to"]): link["kind"] for link in s.links}
        col_w, gap, step, small = NODE_W, 70, ROW_STEP, 62
        total = len(founders) * col_w + (len(founders) - 1) * gap
        order = list(reversed(founders)) if lang == "ar" else founders
        top = self._person(prophet, (total - col_w) / 2, 0)
        p_bottom = QPointF(top.x() + col_w / 2, NODE_H)
        head_y, first_y = NODE_H + 46, NODE_H + 96
        for c, (sc, founder) in enumerate(order):
            x = c * (col_w + gap)
            cx = x + col_w / 2
            self._text(pick(sc["name"], lang), cx, head_y, mono(10.5, True), tk.ink, center=True)
            line = s.teaching_chain(prophet, founder)[1:]
            prev_pt = p_bottom
            prev_id = prophet
            y = first_y
            for pid in line:
                self._person(pid, x, y)
                end = QPointF(cx, y)
                if prev_id == prophet:                       # from the Prophet ﷺ to the column's name, then down
                    arc = QPainterPath(prev_pt)
                    mid = (prev_pt.y() + head_y) / 2
                    arc.cubicTo(QPointF(prev_pt.x(), mid), QPointF(cx, mid - 6), QPointF(cx, head_y - 4))
                    arc_item = QGraphicsPathItem(arc)
                    arc_item.setPen(kind_pen(kind.get((prev_id, pid), "suhba"), True, False))
                    self.scene.addItem(arc_item)
                    prev_pt = QPointF(cx, head_y + 20)
                path = QPainterPath(prev_pt)
                path.lineTo(end)
                item = QGraphicsPathItem(path)
                item.setPen(kind_pen(kind.get((prev_id, pid), "studied"), True, False))
                self.scene.addItem(item)
                self._arrow(end, path.angleAtPercent(1), True, False)
                prev_pt, prev_id = QPointF(cx, y + NODE_H), pid
                y += step
            students = [link["to"] for link in s.students(founder) if link["to"] in s.people]
            if students:
                self._text(t("His students"), cx, y - 18, mono(8.5), tk.muted, center=True)
                sy = y + 8
                for pid in students:
                    self._person(pid, x + 10, sy, w=col_w - 20, h=50)
                    sy += small
                spine = QPainterPath(QPointF(x + 4, y + 8))     # a gilt rule binding the students to their imam
                spine.lineTo(QPointF(x + 4, sy - small + 50))
                self.scene.addPath(spine, QPen(QColor(tk.gold), 2))
                stem = QPainterPath(prev_pt)
                stem.lineTo(QPointF(cx, y - 24))
                st = QGraphicsPathItem(stem)
                st.setPen(QPen(QColor(tk.gold), 1.4, Qt.PenStyle.DashLine))
                self.scene.addItem(st)

    # ---- 0b. one person: only the chains that run through the person chosen
    def _one_person(self) -> None:
        tk = theme.current()
        s, lang = self.s, self.lang
        if not self.selected or self.selected not in s.people:
            self.selected = "shafii" if "shafii" in s.people else next(iter(s.people))
        focus, lit, _ = self.focus()
        rows = [(gen, [pid for pid in people if pid in focus]) for gen, people in s.layers().items()]
        rows = [(gen, people) for gen, people in rows if people]
        width = max(len(p) for _, p in rows) * (NODE_W + NODE_GAP)
        pos, y = {}, 0.0
        for gen, people in rows:
            g = s.generations.get(gen, {})
            row_w = len(people) * (NODE_W + NODE_GAP)
            x0 = (width - row_w) / 2
            self._text(pick(g.get("name", {}), lang), -LABEL_W if lang != "ar" else width + 30, y + 18, mono(9, True), tk.muted)
            for i, pid in enumerate(people):
                x = x0 + i * (NODE_W + NODE_GAP)
                if lang == "ar":
                    x = width - x - NODE_W
                pos[pid] = (x, y)
                self._person(pid, x, y)
            y += ROW_STEP + 26
        for i, link in enumerate(s.links):
            if i not in lit:
                continue
            a, b = link["from"], link["to"]
            if a not in pos or b not in pos:
                continue
            (ax, ay), (bx, by) = pos[a], pos[b]
            start, end = QPointF(ax + NODE_W / 2, ay + NODE_H), QPointF(bx + NODE_W / 2, by)
            path = QPainterPath(start)
            if by > ay:
                mid = (start.y() + end.y()) / 2
                path.cubicTo(QPointF(start.x(), mid), QPointF(end.x(), mid), end)
            else:
                end = QPointF(bx + NODE_W / 2, by + NODE_H)
                path.cubicTo(QPointF(start.x(), start.y() + 40), QPointF(end.x(), end.y() + 40), end)
            item = QGraphicsPathItem(path)
            item.setPen(kind_pen(link["kind"], True, False))
            self.scene.addItem(item)
            self._arrow(end, path.angleAtPercent(1), True, False)

    # ---- 1. the chains, generation under generation
    def _chains(self) -> None:
        tk = theme.current()
        s, lang = self.s, self.lang
        rtl = lang == "ar"
        rows = s.layers()
        width = min(PER_ROW, max(len(v) for v in rows.values())) * (NODE_W + NODE_GAP)
        focus, lit, _ = self.focus()
        pos = {}
        y = 0.0
        for band, (gen, people) in enumerate(rows.items()):
            sub = [people[i:i + PER_ROW] for i in range(0, len(people), PER_ROW)]
            band_h = len(sub) * ROW_STEP + BAND_PAD
            if band % 2 == 0:                                # a soft band behind every other generation
                self.scene.addRect(QRectF(-LABEL_W - 20, y - 22, width + LABEL_W + 60, band_h),
                                   QPen(Qt.PenStyle.NoPen), QBrush(QColor(tk.surface))).setZValue(-2)
            g = s.generations.get(gen, {})
            lx = width + 30 if rtl else -LABEL_W
            self._text(pick(g.get("name", {}), lang if lang != "ar" else "en"), lx, y + 2, mono(9.5, True), tk.ink)
            self._text(pick(g.get("name", {}), "ar"), lx, y + 22, amiri(13), tk.gold)
            for r, chunk in enumerate(sub):
                row_w = len(chunk) * (NODE_W + NODE_GAP)
                x0 = (width - row_w) / 2 + (NODE_W / 4 if r % 2 else 0)
                for i, pid in enumerate(chunk):
                    x = x0 + i * (NODE_W + NODE_GAP)
                    if rtl:
                        x = width - x - NODE_W
                    pos[pid] = (x, y + r * ROW_STEP)
                    self._person(pid, x, y + r * ROW_STEP, dim=pid not in focus)
            y += band_h
        for i, link in enumerate(s.links):
            a, b = link["from"], link["to"]
            if a not in pos or b not in pos:
                continue
            (ax, ay), (bx, by) = pos[a], pos[b]
            path = QPainterPath()
            if ay < by:
                start, end = QPointF(ax + NODE_W / 2, ay + NODE_H), QPointF(bx + NODE_W / 2, by)
                mid = (start.y() + end.y()) / 2
                path.moveTo(start)
                path.cubicTo(QPointF(start.x(), mid), QPointF(end.x(), mid), end)
            else:                                            # within one generation: an arc under the row
                start, end = QPointF(ax + NODE_W / 2, ay + NODE_H), QPointF(bx + NODE_W / 2, by + NODE_H)
                path.moveTo(start)
                path.cubicTo(QPointF(start.x(), start.y() + 40), QPointF(end.x(), end.y() + 40), end)
            item = QGraphicsPathItem(path)
            item.setPen(kind_pen(link["kind"], i in lit, bool(self.selected) and i not in lit))
            item.setZValue(1 if i in lit else 0)
            self.scene.addItem(item)
            self._arrow(end, path.angleAtPercent(1), i in lit, bool(self.selected) and i not in lit)

    def _arrow(self, tip: QPointF, angle: float, lit: bool, dim: bool) -> None:
        tk = theme.current()
        a = math.radians(-angle)
        size = 7 if lit else 5
        p1 = QPointF(tip.x() - size * math.cos(a - 0.45), tip.y() - size * math.sin(a - 0.45))
        p2 = QPointF(tip.x() - size * math.cos(a + 0.45), tip.y() - size * math.sin(a + 0.45))
        color = QColor(tk.gold if lit else tk.lapis)
        if dim:
            color.setAlphaF(0.16)
        poly = self.scene.addPolygon(QPolygonF([tip, p1, p2]), QPen(Qt.PenStyle.NoPen), QBrush(color))
        poly.setZValue(1)

    # ---- 2. the lifetimes on one line of years
    def _timeline(self) -> None:
        tk = theme.current()
        s, lang = self.s, self.lang
        focus, lit, _ = self.focus()
        people = sorted(s.people, key=lambda pid: (s.people[pid].get("died") or 0, s.people[pid].get("born") or 0))
        top = 50

        def x_of(year: float) -> float:
            return (year - YEAR_FROM) * YEAR_PX

        height = top + len(people) * ROW_H + 20
        for year in range(-60, YEAR_TO + 1, 20):           # the axis: hijri years, the Common Era under them
            x = x_of(year)
            self.scene.addLine(x, top - 8, x, height, QPen(QColor(tk.border), 1, Qt.PenStyle.DotLine)).setZValue(-2)
            label_ = f"{abs(year)} {t('BH') if year < 0 else t('AH')}"
            self._text(label_, x, 2, mono(8, True), tk.ink, center=True)
            if year >= 0:
                self._text(f"{ce(year)} {t('CE')}", x, 18, mono(7.2), tk.muted, center=True)
        hijra = x_of(0)
        self.scene.addLine(hijra, top - 10, hijra, height, QPen(QColor(tk.gold), 1.6)).setZValue(-1)
        self._text(t("Hijra"), hijra + 4, top - 14, mono(7.5, True), tk.gold)
        rowy = {}
        for i, pid in enumerate(people):
            p = s.people[pid]
            y = top + i * ROW_H
            rowy[pid] = y + ROW_H / 2
            died = p.get("died") or 0
            born = p.get("born")
            known = born is not None
            born = born if known else died - 65
            fill, border, _ink = colors_of(p)
            if not self.began(pid):
                continue
            dim = pid not in focus
            bar = self.scene.addRect(QRectF(x_of(born), y + 5, max(6, x_of(died) - x_of(born)), ROW_H - 10),
                                     QPen(QColor(border), 2.4 if pid == self.selected else 1,
                                          Qt.PenStyle.SolidLine if known else Qt.PenStyle.DashLine),
                                     QBrush(QColor(fill)))
            bar.setOpacity(0.25 if dim else 1)
            bar.setToolTip(f"{s.name(pid, lang, honor=True)} — {s.arabic(pid)}\n"
                           f"{(str(p['born']) + '–') if known else t('born ?') + ' – '}{died} {t('AH')}")
            bar.setCursor(Qt.CursorShape.PointingHandCursor)
            bar.setData(0, pid)
            if lang == "ar":
                name = self._text(p["name"]["ar"], x_of(died) + 8, y + 1, amiri(10.5, p.get("role") == "founder"), tk.ink)
                other, other_font, other_dy = s.name(pid, "en"), mono(7.6), 6
            else:
                name = self._text(s.name(pid, lang), x_of(died) + 8, y + 4, mono(8.8, p.get("role") == "founder"), tk.ink)
                other, other_font, other_dy = p["name"]["ar"], amiri(9), 2
            name.setOpacity(0.3 if dim else 1)
            name.setData(0, pid)
            latin = self._text(other, x_of(died) + 14 + name.boundingRect().width(), y + other_dy, other_font, tk.muted)
            latin.setOpacity(0.3 if dim else 1)
        if self.until is not None:                       # the chosen year, a gold line across the rows
            x = x_of(self.until)
            self.scene.addLine(x, top - 10, x, height, QPen(QColor(tk.gold), 2.4)).setZValue(3)
        for i, link in enumerate(s.links):
            a, b = link["from"], link["to"]
            if not (self.began(a) and self.began(b)):
                continue
            pa, pb = s.people[a], s.people[b]
            a0 = pa.get("born") if pa.get("born") is not None else (pa.get("died") or 0) - 65
            b0 = pb.get("born") if pb.get("born") is not None else (pb.get("died") or 0) - 65
            lo, hi = max(a0, b0 + 12), min(pa.get("died") or 0, pb.get("died") or 0)
            year = (lo + hi) / 2 if hi > lo else (pa.get("died") or 0)
            x = x_of(year)
            pen = kind_pen(link["kind"], i in lit, bool(self.selected) and i not in lit)
            line = self.scene.addLine(x, rowy[a], x, rowy[b], pen)
            line.setZValue(1 if i in lit else 0)
            for yy in (rowy[a], rowy[b]):
                dot = self.scene.addEllipse(x - 2.5, yy - 2.5, 5, 5, QPen(Qt.PenStyle.NoPen), QBrush(pen.color()))
                dot.setZValue(1)

    # ---- 3. the cities and the roads of learning
    def _xy(self, city_id: str) -> QPointF:
        c = self.s.cities[city_id]
        return QPointF((c["lon"] - MAP_LON0) * MAP_K, (MAP_LAT0 - c["lat"]) * MAP_K)

    def _map(self) -> None:
        tk = theme.current()
        s, lang = self.s, self.lang
        land = QColor(tk.surface)
        self.scene.addRect(QRectF(0, 0, (60 - MAP_LON0) * MAP_K, (MAP_LAT0 - 11) * MAP_K), QPen(QColor(tk.border)),
                           QBrush(land)).setZValue(-3)
        water = QColor(tk.lapis_soft)
        for points in SEAS.values():
            poly = QPolygonF([QPointF((lo - MAP_LON0) * MAP_K, (MAP_LAT0 - la) * MAP_K) for lo, la in points])
            self.scene.addPolygon(poly, QPen(QColor(tk.lapis), 0.6), QBrush(water)).setZValue(-2)
        for river in RIVERS:
            path = QPainterPath(QPointF((river[0][0] - MAP_LON0) * MAP_K, (MAP_LAT0 - river[0][1]) * MAP_K))
            for lo, la in river[1:]:
                path.lineTo((lo - MAP_LON0) * MAP_K, (MAP_LAT0 - la) * MAP_K)
            self.scene.addPath(path, QPen(QColor(tk.lapis), 1.2)).setZValue(-2)
        for lon in range(10, 60, 5):                         # a faint graticule
            x = (lon - MAP_LON0) * MAP_K
            self.scene.addLine(x, 0, x, (MAP_LAT0 - 11) * MAP_K, QPen(QColor(tk.border), 0.5, Qt.PenStyle.DotLine)).setZValue(-2.5)
        focus, lit, _ = self.focus()

        def place_of(link: dict) -> str | None:
            if link.get("place"):
                return link["place"]
            a, b = s.people[link["from"]], s.people[link["to"]]
            common = [c for c in a.get("cities", []) if c in b.get("cities", [])]
            return common[0] if common else None

        flows: dict[tuple, list[int]] = {}
        for i, link in enumerate(s.links):              # knowledge carried from where it was learned to where it was taught
            if not (self.began(link["from"]) and self.began(link["to"])):
                continue
            src = place_of(link)
            dst = (s.people[link["to"]].get("cities") or [None])[-1]
            if src and dst and src != dst:
                flows.setdefault((src, dst), []).append(i)
        for (a, b), ids in flows.items():
            on = any(i in lit for i in ids)
            if self.selected and not on:
                continue
            pa, pb = self._xy(a), self._xy(b)
            path = QPainterPath(pa)
            bend = QPointF((pa.x() + pb.x()) / 2 - (pb.y() - pa.y()) * 0.18, (pa.y() + pb.y()) / 2 + (pb.x() - pa.x()) * 0.18)
            path.quadTo(bend, pb)
            color = QColor(tk.gold if on else tk.lapis)
            color.setAlphaF(0.85 if on else 0.45)
            item = self.scene.addPath(path, QPen(color, 1.2 + 1.1 * len(ids), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            item.setToolTip("\n".join(f"{s.name(s.links[i]['from'], lang)} → {s.name(s.links[i]['to'], lang)}" for i in ids))
            self._arrow(pb, path.angleAtPercent(1), on, False)
        if self.selected:                                    # the selected person's own road, in order
            road = [c for c in s.people[self.selected].get("cities", []) if c in s.cities]
            if len(road) > 1:
                path = QPainterPath(self._xy(road[0]))
                for c in road[1:]:
                    path.lineTo(self._xy(c))
                item = self.scene.addPath(path, QPen(QColor(tk.ink), 2.2, Qt.PenStyle.DashLine, Qt.PenCapStyle.RoundCap))
                item.setZValue(1)
                item.setToolTip(t("The cities of their life, in order"))
        residents: dict[str, list[str]] = {}
        for pid, p in s.people.items():
            if not self.began(pid):
                continue
            for c in p.get("cities", []):
                residents.setdefault(c, []).append(pid)
        for cid, c in s.cities.items():
            pt = self._xy(cid)
            people = residents.get(cid, [])
            r = 5 + 2.2 * math.sqrt(len(people))
            here = self.selected in people if self.selected else False
            dot = self.scene.addEllipse(pt.x() - r, pt.y() - r, 2 * r, 2 * r,
                                        QPen(QColor(tk.gold if here else tk.lapis), 2 if here else 1),
                                        QBrush(QColor(tk.gilt if here else tk.surface)))
            dot.setZValue(2)
            dot.setToolTip(f"<b>{pick(c['name'], lang)}</b> — {c['name']['ar']}<br>" +
                           "<br>".join(s.name(pid, lang, honor=True) for pid in people))
            dx, dy = LABEL_AT.get(cid, (0, -6))
            lx, ly = pt.x() + r + 3 + dx, pt.y() + dy
            if lang == "ar":
                self._text(c["name"]["ar"], lx, ly - 10, amiri(11, True), tk.ink).setZValue(2)
                self._text(pick(c["name"], "en"), lx, ly + 8, mono(7.5), tk.muted).setZValue(2)
            else:
                self._text(pick(c["name"], lang), lx, ly - 7, mono(9, True), tk.ink).setZValue(2)
                self._text(c["name"]["ar"], lx, ly + 8, amiri(8.5), tk.muted).setZValue(2)
        for m in s.meetings:                                 # where two met: a star
            if not all(self.began(pid) for pid in m["people"]):
                continue
            on = self.selected in m["people"] if self.selected else True
            pt = self._xy(m["place"])
            star = self._star(QPointF(pt.x() - 14, pt.y() - 14), 8 if on else 5)
            color = QColor(tk.gold)
            color.setAlphaF(1 if on else 0.3)
            item = self.scene.addPolygon(star, QPen(QColor(tk.ink), 0.6), QBrush(color))
            item.setZValue(3)
            item.setToolTip(f"<b>{' · '.join(s.name(pid, lang) for pid in m['people'])}</b><br>{pick(m['about'], lang)}")
        if self.selected:                                    # the selected person, named at their last city
            last = (s.people[self.selected].get("cities") or [None])[-1]
            if last in s.cities:
                pt = self._xy(last)
                self._person(self.selected, pt.x() - NODE_W / 2, pt.y() + 34)

    @staticmethod
    def _star(center: QPointF, r: float) -> QPolygonF:
        pts = []
        for k in range(10):
            a = math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.45
            pts.append(QPointF(center.x() + rr * math.cos(a), center.y() - rr * math.sin(a)))
        return QPolygonF(pts)

    # ---- 4. the lineages (nasab)
    def _lineage(self) -> None:
        tk = theme.current()
        s = self.s
        tree = s.lineage_tree()
        spine = tree["spine"]
        if not spine:
            self._text(t("No lineages in this data."), 0, 0, mono(11), tk.muted)
            return
        step, w, h = 46, 132, 32
        n = len(spine)
        sel = self.selected
        on_line = set()
        if sel in tree["joins"]:
            on_line = set(range(tree["joins"][sel][0], n))
        elif sel == "prophet":
            on_line = set(range(n))

        def box(text: str, x: float, y: float, lit: bool, person: str | None = None, strong: bool = False):
            if person:
                item = self._person(person, x, y, w, h)
                return item
            rect = self.scene.addRect(QRectF(x, y, w, h), QPen(QColor(tk.gold if lit else tk.border), 2 if lit else 1),
                                      QBrush(QColor(tk.gilt if lit else tk.surface)))
            rect.setZValue(1)
            self._text(text, x + w / 2, y + 4, amiri(11, strong), tk.ink, center=True).setZValue(2)
            return rect

        def line(x1, y1, x2, y2, lit):
            pen = QPen(QColor(tk.gold if lit else tk.muted), 2.4 if lit else 1.1)
            self.scene.addLine(x1, y1, x2, y2, pen).setZValue(0)

        sx = 0.0
        ytop = 40
        for j, name in enumerate(spine):                    # the Prophet's ﷺ line, the eldest ancestor on top
            y = ytop + (n - 1 - j) * step
            if j == 0:
                box(name, sx, y, True, person="prophet")
            else:
                box(name, sx, y, j in on_line, strong=j in on_line)
            if j > 0:
                line(sx + w / 2, y + h, sx + w / 2, y + step, j in on_line)
        self._text(t("The lineage of the Prophet ﷺ"), sx - 10, ytop - 34, mono(9, True), tk.gold)
        trie: dict = {}                                     # (join, names…) → {"kids": {}, "person": pid}
        for pid, (j, below) in tree["joins"].items():
            node = trie.setdefault(j, {"kids": {}, "person": None})
            for name in reversed(below):
                node = node["kids"].setdefault(name, {"kids": {}, "person": None})
            node["person"] = pid
        lit_names: set = set()
        if sel in tree["joins"]:
            j, below = tree["joins"][sel]
            path = [j]
            for name in reversed(below):
                path.append(name)
                lit_names.add(tuple(path))

        def leaves(node) -> int:
            return max(1, sum(leaves(k) for k in node["kids"].values()))

        def place(node, key, x, y, px, py) -> None:
            """Draw NODE at column X, row Y, joined to its parent at (px, py); its children side by side below."""
            lit = key in lit_names
            if node.get("name") is not None:
                line(px, py, x + w / 2, y, lit)
                box(node["name"], x, y, lit, person=node["person"])
            cx = x - (leaves(node) - 1) * (w + 14) / 2
            for name, kid in node["kids"].items():
                kid["name"] = name
                span_ = leaves(kid)
                kx = cx + (span_ - 1) * (w + 14) / 2
                place(kid, key + (name,), kx, y + step, x + w / 2, y + h)
                cx += span_ * (w + 14)

        used_left = used_right = 0.0
        for k, (j, node) in enumerate(sorted(trie.items(), key=lambda kv: -kv[0])):
            jy = ytop + (n - 1 - j) * step
            span_ = leaves(node) * (w + 14)
            if k % 2 == 0:
                used_left += span_
                x = sx - used_left + (span_ - w - 14) / 2
            else:
                x = sx + w + 14 + used_right + (span_ - w - 14) / 2
                used_right += span_
            node["name"] = None
            lit = (j,) in lit_names or any(key[0] == j for key in lit_names)
            line(sx + (0 if k % 2 == 0 else w), jy + h / 2, x + w / 2, jy + h / 2, lit)
            place(node, (j,), x, jy, x + w / 2, jy + h / 2)
        right = int(used_right / (w + 22)) + 1
        x = sx + (right + 1) * (w + 22) + 40
        self._text(t("Lineages that do not meet his line in these books"), x, ytop - 34, mono(9, True), tk.muted)
        for pid, chain in tree["apart"].items():
            lit = pid == sel
            y = ytop
            for i_, name in enumerate(reversed(chain)):
                last = i_ == len(chain) - 1
                box(name, x, y, lit, person=pid if last else None)
                if not last:
                    line(x + w / 2, y + h, x + w / 2, y + step, lit)
                y += step
            x += w + 22

    # ---------------------------------------------------------------- the panel: one person
    def show_person(self) -> None:
        self.panel.setWidget(self.person_card(self.selected))

    def popup(self, pid: str) -> None:
        """The person on their own, in a window beside the drawing (a double click); the clicks inside it still
        move the drawing's selection."""
        if not self.s or pid not in self.s.people:
            return
        self.select(pid)
        dialog = QDialog(self)
        dialog.setObjectName("Page")
        dialog.setWindowTitle(self.s.name(pid, self.lang, honor=True))
        dialog.resize(560, 720)
        scroll = QScrollArea(dialog)
        scroll.setObjectName("Drawer")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(self.person_card(pid))
        lay = QVBoxLayout(dialog)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.show()

    def person_card(self, pid: str | None) -> QWidget:
        tk = theme.current()
        s, lang = self.s, self.lang
        box = QWidget()
        box.setMinimumWidth(1)
        lay = QVBoxLayout(box)
        lay.setContentsMargins(18, 14, 18, 18)
        lay.setSpacing(8)
        if not s or not pid or pid not in s.people:
            lay.addWidget(label(t("Click a person in the drawing."), "Hint", wrap=True))
            lay.addStretch(1)
            return box
        p = s.people[pid]
        name = arabic(s.arabic(pid), 19, bold=True, color=tk.ink)
        name.setAlignment(RIGHT)
        name.setWordWrap(True)
        lay.addWidget(name)
        lay.addWidget(label(s.name(pid, lang if lang != "ar" else "en", honor=True), "DrawerTitle", wrap=True))
        chips = []
        g = s.generations.get(p["generation"])
        if g:
            chips.append(pick(g["name"], lang))
        r = s.roles.get(p.get("role"))
        if r:
            chips.append(pick(r["name"], lang))
        if p.get("school"):
            chips.append(pick(self.data.school(p["school"])["name"], lang))
        lay.addWidget(label("  ·  ".join(chips), "DrawerMuted", wrap=True))
        years = []
        if p.get("born") is not None and p["generation"] != "prophet":
            years.append(t("born {y} AH ({c} CE)", y=p["born"], c=ce(p["born"])))
        if p.get("died") is not None:
            years.append(t("died {y} AH ({c} CE)", y=p["died"], c=ce(p["died"])))
        if years:
            lay.addWidget(label(" — ".join(years), "DrawerMuted"))
        cities = [pick(s.cities[c]["name"], lang) for c in p.get("cities", []) if c in s.cities]
        if cities:
            lay.addWidget(label(t("Cities") + ": " + " → ".join(cities), "DrawerMuted", wrap=True))
        life = label(pick(p["life"], lang), "DrawerBody", wrap=True)
        life.setStyleSheet(f"QLabel {{ {content_css(lang, 10.5)} }}")
        lay.addWidget(life)
        if p.get("works"):
            lay.addWidget(label(t("WORKS"), "DrawerHeading"))
            for w_ in p["works"]:
                row = QHBoxLayout()
                row.addWidget(label(w_["en"], "DrawerBody", wrap=True), 1)
                row.addStretch(1)
                row.addWidget(arabic(w_["ar"], 12, color=tk.ink))
                lay.addLayout(row)
        # the Prophet ﷺ had no teacher (2026-12-27: "Resulullah'ın hocası yok!"): his heading names those who learned
        # from him; anyone else's names what the data has for them
        teachers, students = s.teachers(pid), s.students(pid)
        prophet = s.people[pid].get("generation") == "prophet"
        heading = (t("THOSE WHO LEARNED FROM HIM") if prophet else t("TEACHERS AND STUDENTS") if teachers and students
                   else t("STUDENTS") if students else t("TEACHERS"))
        if teachers or students:
            lay.addWidget(label(heading, "DrawerHeading"))
            lay.addWidget(self._ego(pid))
        for heading, links, end in ((t("Learned from"), [] if prophet else teachers, "from"), (t("Taught"), students, "to")):
            if not links:
                continue
            if not prophet:
                lay.addWidget(label(heading, "DrawerMuted"))
            for link in links:
                other = link[end]
                kind = s.kinds.get(link["kind"], {})
                b = QPushButton(f"{s.name(other, lang, honor=True)}   ·   {pick(kind.get('name', {}), lang)}"
                                + (f"   ·   {pick(s.cities[link['place']]['name'], lang)}" if link.get("place") else ""))
                b.setObjectName("ChipButton")
                b.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
                b.setToolTip(b.text())
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.clicked.connect(lambda _=False, o=other: self.select(o))
                lay.addWidget(b)
                for src in link.get("sources", []):
                    lay.addWidget(self._passage(src))
        meetings = s.meetings_of(pid)
        if meetings:
            lay.addWidget(label(t("MEETINGS"), "DrawerHeading"))
            for m in meetings:
                other = [o for o in m["people"] if o != pid]
                head = f"{pick(s.cities[m['place']]['name'], lang)} — " + ", ".join(s.name(o, lang) for o in other)
                lay.addWidget(label(head, "DrawerTitle", wrap=True))
                about = label(pick(m["about"], lang), "DrawerBody", wrap=True)
                about.setStyleSheet(f"QLabel {{ {content_css(lang, 10)} }}")
                lay.addWidget(about)
                for src in m.get("sources", []):
                    lay.addWidget(self._passage(src))
        if p.get("nasab"):
            lay.addWidget(label(t("LINEAGE"), "DrawerHeading"))
            chain = arabic(" بن ".join(p["nasab"]), 12, color=tk.ink)
            chain.setWordWrap(True)
            chain.setAlignment(RIGHT)
            lay.addWidget(chain)
        lay.addWidget(label(t("SOURCE"), "DrawerHeading"))
        for src in p.get("sources", []):
            lay.addWidget(self._passage(src))
        lay.addStretch(1)
        return box

    def _where(self, src: dict) -> str:
        w = self.s.work
        place = f"{src['vol']}/{src['page']}" if src.get("page") else src.get("section", "")
        return f"{w.get('author', '')}, {w.get('title', '')}, {place}"

    def _passage(self, src: dict) -> QWidget:
        tk = theme.current()
        frame = QFrame()
        frame.setObjectName("Passage")
        v = QVBoxLayout(frame)
        v.setContentsMargins(10, 6, 10, 6)
        v.setSpacing(2)
        words = arabic(src["quote"], 11.5, color=tk.ink)
        words.setWordWrap(True)
        words.setAlignment(RIGHT)
        words.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        v.addWidget(words)
        where = label(self._where(src), "DrawerMuted")
        where.setToolTip(self.s.work.get("edition", ""))
        foot = QHBoxLayout()
        foot.addWidget(where, 1)
        link = oir_link(self.s.work)
        if link:
            foot.addWidget(link)
        if src.get("page") and self.s.work.get("id"):
            go = QPushButton(t("Open in the book ↗"))
            go.setObjectName("Link")
            go.setCursor(Qt.CursorShape.PointingHandCursor)
            go.setToolTip(t("The page this passage is on, in the book itself"))
            go.clicked.connect(lambda _c=False, s=src: self.open_book.emit(self.s.work["id"], s.get("vol") or 0,
                                                                            s["page"], s.get("quote") or ""))
            foot.addWidget(go)
        v.addLayout(foot)
        return frame

    def _ego(self, pid: str) -> QWidget:
        """A small drawing: the teachers above, the person, the students below."""
        s = self.s
        scene = ScholarScene(self)
        tk = theme.current()
        scene.setBackgroundBrush(QBrush(QColor(tk.surface)))
        view = DiagramView()
        view.setScene(scene)
        view.setFixedHeight(250)
        view.setDragMode(DiagramView.DragMode.NoDrag)
        above = [l["from"] for l in s.teachers(pid)][:7]
        below = [l["to"] for l in s.students(pid)][:7]
        w, h, gap = 92, 30, 8

        def row(people, y):
            total = len(people) * (w + gap) - gap
            out = {}
            for i, o in enumerate(people):
                x = -total / 2 + i * (w + gap)
                item = PersonItem(self, o, w, h)
                item.setPos(x, y)
                scene.addItem(item)
                out[o] = QPointF(x + w / 2, y)
            return out

        top = row(above, 0)
        me = PersonItem(self, pid, 150, 40)
        me.selected = True
        me.setPos(-75, 95)
        scene.addItem(me)
        bottom = row(below, 200)
        for o, pt in top.items():
            path = QPainterPath(QPointF(pt.x(), h))
            path.cubicTo(QPointF(pt.x(), 65), QPointF(0, 65), QPointF(0, 95))
            scene.addPath(path, QPen(QColor(tk.lapis), 1.4))
        for o, pt in bottom.items():
            path = QPainterPath(QPointF(0, 135))
            path.cubicTo(QPointF(0, 170), QPointF(pt.x(), 170), QPointF(pt.x(), 200))
            scene.addPath(path, QPen(QColor(tk.gold), 1.4))
        more_t, more_s = len(s.teachers(pid)) - len(above), len(s.students(pid)) - len(below)
        if more_t > 0:
            self_text = QGraphicsSimpleTextItem(f"+{more_t}")
            self_text.setPos(len(above) * (w + gap) / 2 + 4, 6)
            scene.addItem(self_text)
        if more_s > 0:
            self_text = QGraphicsSimpleTextItem(f"+{more_s}")
            self_text.setPos(len(below) * (w + gap) / 2 + 4, 206)
            scene.addItem(self_text)
        scene.setSceneRect(scene.itemsBoundingRect().adjusted(-10, -10, 10, 10))
        view.fitInView(scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
        view.resizeEvent = lambda e, v=view, sc=scene: (v.fitInView(sc.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio),
                                                       DiagramView.resizeEvent(v, e))
        return view

    def export(self) -> None:
        """Ask where, then save the drawing as it stands (PNG), like the Diagrams page's export."""
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        name = f"fiqhboard-scholars-{self.mode}"
        path, _ = QFileDialog.getSaveFileName(self, t("Export the diagram"), f"{name}.png", "PNG (*.png)")
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        try:
            self.save(path)
        except OSError as error:
            QMessageBox.warning(self, t("Export the diagram"), str(error))

    def save(self, path: str) -> None:
        """The drawing as it stands, as a PNG at twice the size."""
        from PySide6.QtGui import QImage
        rect = self.scene.sceneRect()
        img = QImage(int(rect.width() * 2), int(rect.height() * 2), QImage.Format.Format_ARGB32)
        img.fill(QColor(theme.current().window))
        p = QPainter(img)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.scene.render(p, QRectF(img.rect()), rect)
        p.end()
        if not img.save(path):
            raise OSError(path)

