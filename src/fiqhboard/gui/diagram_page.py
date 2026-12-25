"""Decision diagrams: each school's tree drawn left to right (right to left in Arabic) — questions in plain boxes,
the answers on the branches, the rulings in boxes coloured by what they ask for. The layout is the core's
(core/diagram.py); this page only draws it. For learning, not fatwa (data rule 6)."""

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QTextOption
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGraphicsPathItem,
    QGraphicsScene,
    QGraphicsTextItem,
    QGraphicsView,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from fiqhboard.core import diagram as core
from fiqhboard.core.data import SCHOOL_IDS, Data, cite, pick
from fiqhboard.core.i18n import t
from fiqhboard.gui import theme
from fiqhboard.gui.widgets import Segments, arabic, content_css, label

NODE_W, GAP_X, GAP_Y, PAD = 250, 70, 18, 10
KIND_COLORS = {   # kind → index into the answer palette (strong, soft)
    "before": 0, "after": 2, "make_up": 3, "repeat": 1, "none": None,
}


def kind_color(kind: str) -> tuple[str, str]:
    i = KIND_COLORS.get(kind)
    if i is None:
        tk = theme.current()
        return tk.muted, tk.pill
    return theme.answer_color(i)


class DiagramView(QGraphicsView):
    def __init__(self) -> None:
        super().__init__()
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("DiagramView")

    def wheelEvent(self, event) -> None:     # noqa: N802 — Ctrl + wheel zooms, the wheel alone scrolls
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.zoom(1.15 if event.angleDelta().y() > 0 else 1 / 1.15)
            return
        super().wheelEvent(event)

    def zoom(self, factor: float) -> None:
        current = self.transform().m11()
        if 0.25 <= current * factor <= 3:
            self.scale(factor, factor)

    def fit(self) -> None:
        self.fitInView(self.scene().itemsBoundingRect().adjusted(-20, -20, 20, 20), Qt.AspectRatioMode.KeepAspectRatio)
        if self.transform().m11() > 1:
            self.resetTransform()


class DiagramPage(QWidget):
    language_requested = Signal(str)

    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.data, self.lang = data, lang
        self.diagram = data.diagrams[0] if data.diagrams else None
        self.school = "all"
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32, 22, 28, 18)
        lay.setSpacing(8)
        self.head = QVBoxLayout()
        lay.addLayout(self.head)
        self.view = DiagramView()
        self.scene = QGraphicsScene(self)
        self.view.setScene(self.scene)
        lay.addWidget(self.view, 1)
        self.render()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.render()

    def _school(self, key: str) -> None:
        self.school = key
        self.render()

    def _diagram(self, index: int) -> None:
        self.diagram = self.data.diagrams[index]
        self.render()

    # ---------------------------------------------------------------- the page around the drawing
    def render(self) -> None:
        from fiqhboard.gui.widgets import clear

        clear(self.head)
        lang = self.lang
        if not self.diagram:
            self.head.addWidget(label(t("No diagrams yet."), "Lead"))
            self.scene.clear()
            return
        d = self.diagram
        row = QHBoxLayout()
        title = label(pick(d.title, lang), "PageTitle")
        if lang == "ar":
            title.setStyleSheet(f"QLabel#PageTitle {{ {content_css(lang, 20, bold=True)} }}")
        row.addWidget(title)
        row.addStretch(1)
        if lang != "ar":
            row.addWidget(arabic(pick(d.title, "ar"), 20, color=theme.current().gold))
        self.head.addLayout(row)
        if d.lead:
            lead = label(pick(d.lead, lang), "Lead", wrap=True)
            lead.setStyleSheet(f"QLabel#Lead {{ {content_css(lang, 10.5)} }}")
            self.head.addWidget(lead)
        note = label(t("For learning how each school reasons — not a fatwa. For your own prayer, ask a qualified "
                       "scholar.") + ("  " + t("Every branch is a draft.") if d.status == "draft" else ""), "Hint",
                     wrap=True)
        self.head.addWidget(note)

        controls = QHBoxLayout()
        controls.setSpacing(10)
        if len(self.data.diagrams) > 1:
            pick_d = QComboBox()
            for x in self.data.diagrams:
                pick_d.addItem(pick(x.title, lang))
            pick_d.setCurrentIndex(self.data.diagrams.index(d))
            pick_d.currentIndexChanged.connect(self._diagram)
            controls.addWidget(pick_d)
        controls.addWidget(label(t("SCHOOL"), "FilterTitle"))
        options = [("all", t("All four"))] + [(s, pick(self.data.school(s)["name"], lang)) for s in SCHOOL_IDS]
        seg = Segments(options, self.school)
        seg.changed.connect(self._school)
        controls.addWidget(seg)
        controls.addStretch(1)
        for text, tip, slot in (("−", t("Zoom out (Ctrl + wheel)"), lambda: self.view.zoom(1 / 1.2)),
                                ("+", t("Zoom in (Ctrl + wheel)"), lambda: self.view.zoom(1.2)),
                                (t("Fit"), t("Show the whole diagram"), self.view.fit),
                                ("1:1", t("Actual size"), self.view.resetTransform)):
            b = QPushButton(text)
            b.setObjectName("Ghost")
            b.setToolTip(tip)
            b.clicked.connect(slot)
            controls.addWidget(b)
        export = QPushButton(t("Export…"))
        export.setObjectName("Ghost")
        export.setToolTip(t("The whole diagram as a PNG picture or a PDF page"))
        export.clicked.connect(self._export)
        controls.addWidget(export)
        self.head.addLayout(controls)
        # The key to the colours has a row of its own: in the row of controls it made the page wider than a
        # laptop screen, and the window could not be made narrower than that.
        legend = QHBoxLayout()
        legend.setSpacing(8)
        for kind in core.KINDS:
            strong, soft = kind_color(kind)
            chip = label(pick(core.KIND_WORDS[kind], lang))
            chip.setStyleSheet(f"QLabel {{ background: {soft}; color: {strong}; border-radius: 7px; padding: 2px 8px; "
                               f"{content_css(lang, 8.5, bold=True)} }}")
            legend.addWidget(chip)
        legend.addStretch(1)
        self.head.addLayout(legend)
        self.draw()

    # ---------------------------------------------------------------- export
    def _export(self) -> None:
        from PySide6.QtWidgets import QFileDialog, QMessageBox

        d = self.diagram
        name = d.id + ("" if self.school == "all" else f"-{self.school}")
        path, chosen = QFileDialog.getSaveFileName(self, t("Export the diagram"), f"{name}.png",
                                                   "PNG (*.png);;PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith((".png", ".pdf")):
            path += ".pdf" if "pdf" in chosen.lower() else ".png"
        try:
            self.save(path)
        except OSError as error:
            QMessageBox.warning(self, t("Export the diagram"), str(error))
            return
        self.window().statusBar().showMessage(t("Exported to {path}", path=path), 6000)

    def save(self, path) -> None:
        """The whole drawing, not only what the view shows: PNG at twice the screen's scale, or a PDF page cut to
        the drawing's size (vector, so it prints sharp). Raises OSError when nothing could be written."""
        import os
        from pathlib import Path

        from PySide6.QtCore import QMarginsF, QRectF, QSizeF
        from PySide6.QtGui import QImage, QPageLayout, QPageSize, QPainter, QPdfWriter

        path = Path(path)
        if path.is_dir():
            raise IsADirectoryError(f"{path} is a folder; give a file name")
        path.parent.mkdir(parents=True, exist_ok=True)
        rect = self.scene.itemsBoundingRect().adjusted(-30, -24, 30, 30)
        tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        try:
            if path.suffix.lower() == ".pdf":
                writer = QPdfWriter(str(tmp))
                writer.setResolution(96)
                writer.setTitle(pick(self.diagram.title, self.lang))
                writer.setCreator("fiqhboard")
                points = QSizeF(rect.width() * 72 / 96, rect.height() * 72 / 96)
                writer.setPageLayout(QPageLayout(QPageSize(points, QPageSize.Unit.Point, "diagram"),
                                                 QPageLayout.Orientation.Portrait, QMarginsF(0, 0, 0, 0)))
                painter = QPainter(writer)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                self.scene.render(painter, QRectF(0, 0, writer.width(), writer.height()), rect)
                painter.end()
                del writer
            else:
                image = QImage(int(rect.width() * 2), int(rect.height() * 2), QImage.Format.Format_ARGB32)
                image.fill(QColor(theme.current().window))
                painter = QPainter(image)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
                self.scene.render(painter, QRectF(0, 0, image.width(), image.height()), rect)
                painter.end()
                if not image.save(str(tmp), "PNG"):
                    raise OSError(f"the picture could not be written to {path}")
            if not tmp.is_file() or tmp.stat().st_size == 0:
                raise OSError(f"nothing could be written to {path}")
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

    # ---------------------------------------------------------------- the drawing
    def _text(self, text: str, width: float, size: float, bold: bool = False, color: str = "") -> QGraphicsTextItem:
        item = QGraphicsTextItem()
        font = theme.arabic_font(size * 1.2, bold) if self.lang == "ar" else QFont(self.font())
        if self.lang != "ar":
            font.setPointSizeF(theme.pt(size))
            font.setBold(bold)
        item.setFont(font)
        item.setDefaultTextColor(QColor(color or theme.current().ink))
        option = QTextOption()
        option.setWrapMode(QTextOption.WrapMode.WordWrap)
        if self.lang == "ar":
            option.setTextDirection(Qt.LayoutDirection.RightToLeft)
            option.setAlignment(Qt.AlignmentFlag.AlignRight)
        item.document().setDefaultTextOption(option)
        item.setPlainText(text)
        item.setTextWidth(width)
        return item

    def draw(self) -> None:
        tk = theme.current()
        self.scene.clear()
        self.scene.setBackgroundBrush(QBrush(QColor(tk.window)))
        d = self.diagram
        schools = list(SCHOOL_IDS) if self.school == "all" else [self.school]
        cols = max(core.layout(d.trees[s])[0] for s in schools)
        width = cols * (NODE_W + GAP_X) - GAP_X           # every tree in the same columns, headings as wide
        self._cols = cols
        top = 0.0
        for s in schools:
            heading = self._text(pick(self.data.school(s)["name"], self.lang) + "   ·   "
                                 + cite(self.data, d.sources[s]), width, 11, bold=True, color=tk.lapis)
            heading.setPos(0, top)
            self.scene.addItem(heading)
            top += heading.boundingRect().height() + 10
            top = self._tree(d.trees[s], top) + 40
        self.view.setSceneRect(self.scene.itemsBoundingRect().adjusted(-30, -20, 30, 30))
        self.view.resetTransform()
        start = width if self.lang == "ar" else 0          # open where the trees begin: their first question
        self.view.ensureVisible(QRectF(start - 10, 0, 20, 20), 40, 20)

    def _tree(self, root: core.Node, top: float) -> float:
        """Draw one tree from y = top; returns the y below it."""
        tk = theme.current()
        core.layout(root)
        cols = self._cols                                   # the widest tree's columns: the roots line up
        rtl = self.lang == "ar"
        nodes = list(core.walk(root))
        boxes: dict[str, QRectF] = {}
        items = {}
        for n in nodes:                    # measure every box first
            if n.leaf:
                strong, soft = kind_color(n.kind)
                body = pick(n.text, self.lang) + (f"\n({pick(n.note, self.lang)})" if n.note else "")
                text = self._text(body, NODE_W - 2 * PAD, 9.5, color=tk.ink)
                head = self._text(pick(core.KIND_WORDS[n.kind], self.lang).upper() if not rtl
                                  else pick(core.KIND_WORDS[n.kind], self.lang), NODE_W - 2 * PAD, 7.5, bold=True,
                                  color=strong)
            else:
                text = self._text(pick(n.text, self.lang), NODE_W - 2 * PAD, 10, bold=True, color=tk.ink)
                head = None
            edge = self._text(pick(n.edge, self.lang), NODE_W, 8.5, bold=True, color=tk.gold) if n.edge else None
            h = text.boundingRect().height() + (head.boundingRect().height() if head else 0) + PAD
            items[n.id] = (text, head, edge, h)
        y = [top]
        centre: dict[str, float] = {}

        def place(n: core.Node) -> None:   # leaves stacked down the page; a question beside its children's middle
            text, head, edge, h = items[n.id]
            label_h = edge.boundingRect().height() if edge else 0
            if n.leaf:
                centre[n.id] = y[0] + label_h + h / 2
                y[0] += label_h + h + GAP_Y
            else:
                for c in n.children:
                    place(c)
                centre[n.id] = (centre[n.children[0].id] + centre[n.children[-1].id]) / 2

        place(root)
        for n in nodes:
            text, head, edge, h = items[n.id]
            col = (cols - 1 - n.col) if rtl else n.col
            x = col * (NODE_W + GAP_X)
            rect = QRectF(x, centre[n.id] - h / 2, NODE_W, h)
            boxes[n.id] = rect
            path = QPainterPath()
            path.addRoundedRect(rect, 10, 10)
            box = QGraphicsPathItem(path)
            if n.leaf:
                strong, soft = kind_color(n.kind)
                box.setBrush(QColor(soft))
                box.setPen(QPen(QColor(strong), 1.4))
            else:
                box.setBrush(QColor(tk.surface))
                box.setPen(QPen(QColor(tk.lapis), 1.6))
            self.scene.addItem(box)
            yy = rect.top() + PAD / 2
            if head:
                head.setPos(rect.left() + PAD, yy)
                self.scene.addItem(head)
                yy += head.boundingRect().height() - 4
            text.setPos(rect.left() + PAD, yy)
            self.scene.addItem(text)
            if edge:
                edge.setPos(rect.left(), rect.top() - edge.boundingRect().height())
                self.scene.addItem(edge)
        for n in nodes:                    # the branches
            for c in n.children:
                a, b = boxes[n.id], boxes[c.id]
                start = QPointF(a.left(), a.center().y()) if rtl else QPointF(a.right(), a.center().y())
                end = QPointF(b.right(), b.center().y()) if rtl else QPointF(b.left(), b.center().y())
                mid = (start.x() + end.x()) / 2
                path = QPainterPath(start)
                path.cubicTo(QPointF(mid, start.y()), QPointF(mid, end.y()), end)
                line = QGraphicsPathItem(path)
                line.setPen(QPen(QColor(tk.border if not tk.dark else tk.muted), 1.6))
                line.setZValue(-1)
                self.scene.addItem(line)
        return y[0]
