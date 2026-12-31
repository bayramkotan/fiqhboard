"""About fiqhboard: the app, its licence, and the sister sites of Kotan Tech, each with its icon (2026-12-30: "about
help de de kotan.tech, openislamicrepo.com, isnady.net, qurany.dev, lugaty.app, dictz.net... olabilirdi ikonlari ile
beraber"). The same six appear under Help → More from Kotan Tech.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QIcon, QPixmap
from PySide6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QToolButton, QVBoxLayout

from fiqhboard import APP_NAME, __version__
from fiqhboard.core.i18n import t
from fiqhboard.gui import theme

HOME = "https://github.com/bayramkotan/fiqhboard"
FAMILY_DIR = theme.ICON_DIR / "family"
# name, domain, icon file in assets/icons/family, Google Play page (None: not on Google Play yet)
PLAY_KOTAN_TECH = "https://play.google.com/store/apps/dev?id=8066040586028920085"
PLAY_ISNADY = "https://play.google.com/store/apps/details?id=tech.kotan.isnady"
FAMILY = [
    ("Kotan Tech", "kotan.tech", "kotan-tech.png", PLAY_KOTAN_TECH),
    ("openislamicrepo", "openislamicrepo.com", "openislamicrepo.png", None),
    ("isnady", "isnady.net", "isnady.png", PLAY_ISNADY),
    ("qurany", "qurany.dev", "qurany.png", None),
    ("lugaty", "lugaty.app", "lugaty.png", None),
    ("dictz", "dictz.net", "dictz.png", None),
]


def family_icon(name: str) -> QIcon:
    path = FAMILY_DIR / name
    return QIcon(str(path)) if path.is_file() else QIcon()


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        tk = theme.current()
        self.setWindowTitle(t("About {app}", app=APP_NAME))
        self.setMinimumWidth(520)
        box = QVBoxLayout(self)
        box.setContentsMargins(26, 24, 26, 20)
        box.setSpacing(12)

        head = QHBoxLayout()
        head.setSpacing(16)
        logo = QLabel()
        pix = QPixmap(str(theme.ICON_DIR / "fiqhboard.png"))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(72, 72, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        head.addWidget(logo, 0, Qt.AlignmentFlag.AlignTop)
        title = QLabel(f'<div style="font-size:18pt;font-weight:600">{APP_NAME}</div>'
                       f'<div style="color:{tk.gold};font-size:10pt">v{__version__}</div>')
        head.addWidget(title, 1)
        box.addLayout(head)

        for text in (t("Comparative fiqh of the four Sunni schools: one question per row, each school in its own "
                       "terms, every position with its source and its evidence."),
                     t("The data in this version is a pilot: every cell names the volume and page of its edition "
                       "and quotes the passage. For learning, not fatwa.")):
            p = QLabel(text)
            p.setWordWrap(True)
            box.addWidget(p)

        heading = QLabel(t("More from Kotan Tech"))
        heading.setStyleSheet(f"color:{tk.gold}; font-weight:700; margin-top:6px;")
        box.addWidget(heading)
        grid = QGridLayout()
        grid.setSpacing(8)
        for i, (name, domain, icon, play) in enumerate(FAMILY):
            tile = QToolButton()
            tile.setIcon(family_icon(icon))
            tile.setIconSize(QSize(40, 40))
            tile.setText(f"{name}\n{domain}")
            tile.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            tile.setCursor(Qt.CursorShape.PointingHandCursor)
            tile.setToolTip(f"https://{domain}")
            tile.setMinimumHeight(58)
            tile.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            tile.setStyleSheet(
                f"QToolButton {{ text-align: left; padding: 6px 10px; border: 1px solid {tk.border}; border-radius: 10px;"
                f" background: {tk.surface}; color: {tk.ink}; }}"
                f"QToolButton:hover {{ border-color: {tk.gold}; background: {tk.lapis_soft}; }}")
            tile.clicked.connect(lambda _=False, d=domain: QDesktopServices.openUrl(QUrl(f"https://{d}")))
            if play:
                # the Google Play page beside the site: the app itself (isnady), or every Kotan Tech app (the maker)
                cell = QHBoxLayout()
                cell.setSpacing(4)
                cell.addWidget(tile, 1)
                store = QToolButton()
                store.setObjectName("play")
                store.setText("\u25B6\nGoogle Play")
                store.setCursor(Qt.CursorShape.PointingHandCursor)
                store.setToolTip(play)
                store.setMinimumHeight(58)
                store.setFixedWidth(84)
                store.setStyleSheet(
                    f"QToolButton {{ padding: 4px 8px; border: 1px solid {tk.border}; border-radius: 10px;"
                    f" background: {tk.surface}; color: {tk.gold}; font-size: 8pt; font-weight: 600; }}"
                    f"QToolButton:hover {{ border-color: {tk.gold}; background: {tk.lapis_soft}; }}")
                store.clicked.connect(lambda _=False, u=play: QDesktopServices.openUrl(QUrl(u)))
                cell.addWidget(store, 0)
                grid.addLayout(cell, i // 2, i % 2)
            else:
                grid.addWidget(tile, i // 2, i % 2)
        box.addLayout(grid)

        foot = QLabel(f'<a href="{HOME}">{HOME}</a><br>' + t("By Kotan Tech.") + " "
                      + t("MIT License · Amiri font: SIL Open Font License"))
        foot.setOpenExternalLinks(True)
        foot.setWordWrap(True)
        foot.setStyleSheet(f"color:{tk.muted}; margin-top:6px;")
        box.addWidget(foot)

        close = QPushButton(t("Close"))
        close.setDefault(True)
        close.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(close)
        box.addLayout(row)
