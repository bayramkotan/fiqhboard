"""The start page's pictures, drawn with QPainter (no chart library): how often two schools give the same answer
(a 4 × 4 grid), which school stands alone how often, and a topic's share of agreement (a thin bar)."""

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from fiqhboard.gui import theme


def _mix(a: str, b: str, f: float) -> QColor:
    ca, cb = QColor(a), QColor(b)
    return QColor(round(ca.red() + (cb.red() - ca.red()) * f), round(ca.green() + (cb.green() - ca.green()) * f),
                  round(ca.blue() + (cb.blue() - ca.blue()) * f))


class AgreementGrid(QWidget):
    """cells[(a, b)] = (same, total); labels in the schools' order. A cell's shade is the share, its text the
    percentage; the diagonal is left blank."""

    def __init__(self, schools: list[str], labels: list[str], cells: dict, parent=None) -> None:
        super().__init__(parent)
        self.schools, self.labels, self.cells = schools, labels, cells
        self.setMinimumSize(int(360 * theme.text_scale()), int(330 * theme.text_scale()))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(int(330 * theme.text_scale()))
        self.setToolTip("")

    def sizeHint(self) -> QSize:      # noqa: N802
        return QSize(480, 330)

    def paintEvent(self, _event) -> None:    # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        n = len(self.schools)
        rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        k = theme.text_scale()
        label_w = 96 * k
        head = 26 * k
        cell = min((self.width() - label_w - 8) / n, (self.height() - head - 4) / n)
        font = QFont(self.font())
        font.setPointSizeF(theme.pt(8.5))
        font.setBold(True)
        p.setFont(font)
        pad = max(0.0, (self.width() - label_w - n * cell) / 2)      # the grid sits in the middle
        x0 = (self.width() - label_w - n * cell - pad) if rtl else label_w + pad
        for j, label in enumerate(self.labels):                       # column heads
            col = (n - 1 - j) if rtl else j
            p.setPen(QColor(t.muted))
            p.drawText(QRectF(x0 + col * cell, 0, cell, head - 2), Qt.AlignmentFlag.AlignCenter, label)
        for i, a in enumerate(self.schools):
            y = head + i * cell
            p.setPen(QColor(t.ink))
            lx = (self.width() - label_w + 8 - pad) if rtl else pad
            align = (Qt.AlignmentFlag.AlignLeft if rtl else Qt.AlignmentFlag.AlignRight) | Qt.AlignmentFlag.AlignVCenter
            p.drawText(QRectF(lx, y, label_w - 10, cell), align, self.labels[i])
            for j, b in enumerate(self.schools):
                col = (n - 1 - j) if rtl else j
                r = QRectF(x0 + col * cell + 3, y + 3, cell - 6, cell - 6)
                path = QPainterPath()
                path.addRoundedRect(r, 10, 10)
                if a == b:
                    p.setPen(QPen(QColor(t.border), 1, Qt.PenStyle.DashLine))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawPath(path)
                    continue
                same, total = self.cells[(a, b)]
                share = same / total if total else 0
                fill = _mix(t.lapis_soft, t.lapis, share)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(fill)
                p.drawPath(path)
                p.setPen(QColor(t.surface if share > 0.55 and not t.dark else (t.window if share > 0.55 else t.ink)))
                f2 = QFont(font)
                f2.setPointSizeF(theme.pt(11))
                p.setFont(f2)
                p.drawText(r.adjusted(0, -6, 0, -6), Qt.AlignmentFlag.AlignCenter, f"{share:.0%}")
                f3 = QFont(font)
                f3.setPointSizeF(theme.pt(7.5))
                f3.setBold(False)
                p.setFont(f3)
                p.drawText(r.adjusted(0, 16, 0, 16), Qt.AlignmentFlag.AlignCenter, f"{same}/{total}")
                p.setFont(font)
        p.end()


class Bars(QWidget):
    """Horizontal bars: rows of (label, value); the longest bar fills the width."""

    def __init__(self, rows: list[tuple[str, int]], parent=None) -> None:
        super().__init__(parent)
        self.rows = rows
        self.setFixedHeight(int(max(1, len(rows)) * 34 * theme.text_scale()) + 6)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def paintEvent(self, _event) -> None:    # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        top = max([v for _, v in self.rows] + [1])
        k = theme.text_scale()
        label_w, num_w, line = 96 * k, 30 * k, 26 * k
        width = self.width() - label_w - num_w - 12
        font = QFont(self.font())
        font.setPointSizeF(theme.pt(9))
        for i, (label, value) in enumerate(self.rows):
            y = 4 + i * 34 * k
            bar = max(4.0, width * value / top) if value else 0
            p.setFont(font)
            p.setPen(QColor(t.ink))
            if rtl:
                p.drawText(QRectF(self.width() - label_w, y, label_w, line),
                           Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, label)
                r = QRectF(self.width() - label_w - 6 - bar, y + (line - 14) / 2, bar, 14)
                nr = QRectF(r.left() - num_w - 4, y, num_w, line)
            else:
                p.drawText(QRectF(0, y, label_w - 6, line), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                           label)
                r = QRectF(label_w, y + (line - 14) / 2, bar, 14)
                nr = QRectF(r.right() + 6, y, num_w, line)
            track = QPainterPath()
            track.addRoundedRect(QRectF(label_w if not rtl else 12 + num_w, y + (line - 14) / 2, width, 14), 7, 7)
            p.fillPath(track, QColor(t.pill))
            if bar:
                path = QPainterPath()
                path.addRoundedRect(r, 7, 7)
                p.fillPath(path, QColor(t.gold))
            p.setPen(QColor(t.muted))
            p.drawText(nr, Qt.AlignmentFlag.AlignVCenter | (Qt.AlignmentFlag.AlignRight if rtl else Qt.AlignmentFlag.AlignLeft),
                       str(value))
        p.end()


class SplitBar(QWidget):
    """A thin bar: the share of a topic's rows where the four agree (lapis) and where they differ (gold)."""

    def __init__(self, agree: int, total: int, parent=None) -> None:
        super().__init__(parent)
        self.agree, self.total = agree, total
        self.setFixedHeight(8)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def paintEvent(self, _event) -> None:    # noqa: N802
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        whole = QPainterPath()
        whole.addRoundedRect(QRectF(0, 0, self.width(), 8), 4, 4)
        p.fillPath(whole, QColor(t.gold))
        if self.total and self.agree:
            w = self.width() * self.agree / self.total
            part = QPainterPath()
            rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
            part.addRoundedRect(QRectF(self.width() - w if rtl else 0, 0, w, 8), 4, 4)
            p.fillPath(part, QColor(t.lapis))
        p.end()
