"""The application icon, the same as the phone app's: the word فقه in gold inside an interlaced gold rosette of twelve
points on night lapis, with a faint khatam lattice behind. Drawn rather than shipped, so every size is sharp; the
phone app's tools/make_icon.py draws the very same picture (keep the two in step)."""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QIcon, QImage, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPixmap, QPolygonF, QRadialGradient)

NIGHT, LAPIS, GOLD, GOLD_LIGHT, GOLD_DEEP = (QColor("#0B1A2E"), QColor("#1D4777"), QColor("#C9A227"),
                                             QColor("#E9CF7A"), QColor("#8C6A14"))


def star(cx, cy, r, points, turn=0.0):
    """A regular polygon of `points` corners (used as interlaced squares/triangles)."""
    return QPolygonF([QPointF(cx + r * math.cos(turn + 2 * math.pi * i / points),
                              cy + r * math.sin(turn + 2 * math.pi * i / points)) for i in range(points)])


def khatam(cx, cy, r):
    """The eight-pointed star: two squares, one turned by 45°."""
    path = QPainterPath()
    for t in (0, math.pi / 4):
        path.addPolygon(star(cx, cy, r, 4, t))
        path.closeSubpath()
    return path


def _draw(size: int, family: str) -> QImage:
    s = size
    img = QImage(s, s, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    c = s / 2

    # ground: night lapis, lighter towards the middle
    bg = QRadialGradient(c, c * 0.9, s * 0.75)
    bg.setColorAt(0, QColor("#24578F"))
    bg.setColorAt(0.55, LAPIS)
    bg.setColorAt(1, NIGHT)
    p.fillRect(QRectF(0, 0, s, s), bg)

    # the faint khatam lattice
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(233, 207, 122, 26), s * 0.0025))
    step = s / 6
    for i in range(-1, 8):
        for j in range(-1, 8):
            x = i * step + (step / 2 if j % 2 else 0)
            p.drawPath(khatam(x, j * step, step * 0.33))

    # the rosette: four triangles make twelve points; drawn as a gold ribbon with a lapis core (interlaced look)
    R = s * 0.355
    ribbon = QPainterPath()
    for k in range(4):
        ribbon.addPolygon(star(c, c, R, 3, -math.pi / 2 + k * math.pi / 6))
        ribbon.closeSubpath()
    ring_outer = s * 0.25
    gold = QLinearGradient(0, c - R, 0, c + R)
    gold.setColorAt(0, GOLD_LIGHT)
    gold.setColorAt(0.5, GOLD)
    gold.setColorAt(1, GOLD_DEEP)
    p.setPen(QPen(QBrush(gold), s * 0.03, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap, Qt.PenJoinStyle.MiterJoin))
    p.drawPath(ribbon)
    p.setPen(QPen(LAPIS.darker(115), s * 0.012, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap, Qt.PenJoinStyle.MiterJoin))
    p.drawPath(ribbon)
    # a thin outer ring through the twelve tips' reach, with a bead beyond each tip
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(233, 207, 122, 120), s * 0.005))
    p.drawEllipse(QPointF(c, c), R * 1.09, R * 1.09)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(gold))
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6
        p.drawEllipse(QPointF(c + R * 1.09 * math.cos(a), c + R * 1.09 * math.sin(a)), s * 0.009, s * 0.009)

    # the medallion: a lapis disc inside a double gold ring
    p.setPen(Qt.PenStyle.NoPen)
    disc = QRadialGradient(c, c - s * 0.05, ring_outer)
    disc.setColorAt(0, QColor("#22568E"))
    disc.setColorAt(1, QColor("#122C4D"))
    p.setBrush(disc)
    p.drawEllipse(QPointF(c, c), ring_outer, ring_outer)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QBrush(gold), s * 0.016))
    p.drawEllipse(QPointF(c, c), ring_outer, ring_outer)
    p.setPen(QPen(QBrush(gold), s * 0.005))
    p.drawEllipse(QPointF(c, c), ring_outer * 0.88, ring_outer * 0.88)
    # the word
    font = QFont(family)
    font.setBold(True)
    font.setPixelSize(int(s * 0.30))
    text_path = QPainterPath()
    text_path.addText(QPointF(0, 0), font, "فقه")
    b = text_path.boundingRect()
    text_path.translate(c - b.center().x(), c - b.center().y() - s * 0.008)
    shade = QPainterPath(text_path)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, 90))
    p.drawPath(shade.translated(0, s * 0.006))
    word = QLinearGradient(0, c - s * 0.1, 0, c + s * 0.08)
    word.setColorAt(0, GOLD_LIGHT)
    word.setColorAt(1, GOLD)
    p.setBrush(word)
    # a gold outline of the same colour fills the small gaps between the letters and their dots, so at launcher size
    # the word reads as one joined shape rather than separate marks
    p.setPen(QPen(GOLD, s * 0.011, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.drawPath(text_path)
    p.end()
    return img


def _rounded(img: QImage) -> QImage:
    """The phone's launcher rounds the tile itself; on the desktop the corners are cut here, as a rounded square with a
    corner of about a fifth of the side (the shape the Windows, macOS and Linux docks give their icons)."""
    s = img.width()
    out = QImage(s, s, QImage.Format.Format_ARGB32)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    r = s * 0.22
    clip.addRoundedRect(QRectF(0, 0, s, s), r, r)
    p.setClipPath(clip)
    p.drawImage(0, 0, img)
    p.end()
    return out


def pixmap(size: int = 256) -> QPixmap:
    return QPixmap.fromImage(_rounded(_draw(size, "Amiri")))


def app_icon() -> QIcon:
    icon = QIcon()
    for s in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(pixmap(s))
    return icon
