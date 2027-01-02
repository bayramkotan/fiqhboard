"""Edit → Preferences (Ctrl+,): the look, the colours, the fonts, the languages, the window, the data and the settings
file — as isnady's.

Every change is saved at once (fiqhboard.config, shared with `fqb config`) and the window redraws; nothing needs an
Apply button. Each row has its own Default button, and every section that changes the look can be reset as a whole.
"""

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QAbstractButton,
    QColorDialog,
    QComboBox,
    QDialog,
    QFileDialog,
    QFontComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from fiqhboard import config
from fiqhboard.core import i18n
from fiqhboard.core.i18n import N_, t
from fiqhboard.gui import theme
from fiqhboard.gui.widgets import arabic

THEME_TEXT = {"light": N_("Lapis and gold of illuminated manuscripts"), "dark": N_("The same, by night"),
              "paper": N_("Warm cream and ink, for long reading"), "slate": N_("Quiet and modern, a light sidebar"),
              "emerald": N_("Green and gold"), "midnight": N_("Deep dark with teal"),
              "contrast": N_("Black, white and yellow, for low vision"),
              "sand": N_("Desert sand with a light sidebar"), "rose": N_("Deep rose and gold"),
              "ocean": N_("Sea blue and sunlit gold"), "olive": N_("Olive green of Andalusian gardens"),
              "coffee": N_("Warm brown by night"), "ink": N_("Violet ink by night")}
THEME_NAMES = {"light": N_("Lapis"), "dark": N_("Lapis Night"), "paper": N_("Paper"), "slate": N_("Slate"),
               "emerald": N_("Emerald"), "midnight": N_("Midnight"), "contrast": N_("High Contrast"),
               "sand": N_("Sand"), "rose": N_("Rose"), "ocean": N_("Ocean"), "olive": N_("Olive"),
               "coffee": N_("Coffee"), "ink": N_("Ink")}
COLOR_NAMES = {"window": (N_("Background"), N_("behind the pages")), "surface": (N_("Cards"), N_("rows, cards, fields")),
               "border": (N_("Borders"), N_("lines around cards and fields")), "ink": (N_("Text"), N_("the main text")),
               "muted": (N_("Quiet text"), N_("hints, notes, labels")),
               "lapis": (N_("Accent"), N_("buttons, links, selection")),
               "gold": (N_("Gold"), N_("headings, the selected row, marks")),
               "sidebar": (N_("Sidebar"), N_("the navigation on the left")),
               "sidebar_ink": (N_("Sidebar text"), N_("the words in the sidebar"))}
PALETTE_NAMES = {"classic": N_("Classic"), "colorblind": N_("Colour-blind safe"), "soft": N_("Soft"),
                 "mono": N_("One colour")}
PALETTE_TEXT = {"classic": N_("Green, red, amber and violet"),
                "colorblind": N_("Blue, orange, pink and teal: told apart without red and green"),
                "soft": N_("The same hues, quieter"),
                "mono": N_("One hue in four shades: the words tell the answers apart")}
SECTIONS = (  # key, sign, title, lead
    ("look", "◐", N_("Look"), N_("The theme of the window and the colours of the answers. The change shows at once; "
                                 "View → Theme offers the same list.")),
    ("colors", "◉", N_("Colours"), N_("Make any theme your own: every colour can be changed, once for the light themes "
                                      "and once for the dark ones. Default gives the theme's own colour back.")),
    ("fonts", "Aa", N_("Fonts and reading"), N_("The typefaces and sizes of the interface, of the reading text, of "
                                                "Arabic and of the books.")),
    ("languages", "文", N_("Languages"), N_("The language of the interface and the language of the content are chosen "
                                           "apart.")),
    ("window", "▢", N_("Window"), N_("How the window opens, and what it does on its own.")),
    ("data", "≡", N_("Data"), N_("Where the comparison is read from, and the tools that check and export it.")),
    ("backup", "⇅", N_("Settings file"), N_("Take your settings to another computer, or start again from the "
                                            "defaults.")),
)
SAMPLE_QUESTION = N_("Is the intention a condition of ablution?")
SAMPLE_ANSWER = N_("A condition for the Shafiʿis, Malikis and Hanbalis; a sunna for the Hanafis.")
SAMPLE_ARABIC = "إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى"


class ThemeTile(QPushButton):
    """A theme drawn as a small fiqhboard window: the sidebar, the search field, a row with four answers."""

    def __init__(self, key: str, name: str, text: str, tokens, second=None, size=(236, 196)) -> None:
        super().__init__()
        self.key, self.name, self.text_, self.t, self.second = key, name, text, tokens, second
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(text)
        self.setFixedSize(*size)
        self.setStyleSheet("QPushButton { border: none; background: transparent; }")

    def _window(self, p: QPainter, rect: QRectF, tk) -> None:
        clip = QPainterPath()
        clip.addRoundedRect(rect, 10, 10)
        p.save()
        p.setClipPath(clip, Qt.ClipOperation.IntersectClip)
        p.fillRect(rect, QColor(tk.window))
        side = QRectF(rect.left(), rect.top(), rect.width() * 0.28, rect.height())
        p.fillRect(side, QColor(tk.sidebar))
        if tk.sidebar.upper() == tk.surface.upper():
            p.fillRect(QRectF(side.right() - 1, side.top(), 1, side.height()), QColor(tk.border))
        p.setPen(QColor(tk.sidebar_ink))
        f = p.font()
        f.setPointSizeF(7)
        f.setBold(True)
        p.setFont(f)
        p.drawText(QRectF(side.left() + 6, side.top() + 6, side.width(), 14), "fiqhboard")
        for i in range(5):
            y = side.top() + 30 + i * 14
            if i == 1:
                p.fillRect(QRectF(side.left() + 4, y - 2, side.width() - 8, 11), QColor(tk.sidebar_selected))
                p.fillRect(QRectF(side.left() + 4, y - 2, 2, 11), QColor(tk.gold))
            else:
                p.fillRect(QRectF(side.left() + 9, y + 2, side.width() * 0.5, 3), QColor(tk.sidebar_muted))
        main = QRectF(side.right() + 8, rect.top() + 8, rect.right() - side.right() - 16, rect.height() - 16)
        p.setPen(QColor(tk.border))
        p.setBrush(QColor(tk.surface))
        p.drawRoundedRect(QRectF(main.left(), main.top(), main.width() * 0.74, 14), 5, 5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(tk.lapis))
        p.drawRoundedRect(QRectF(main.left() + main.width() * 0.78, main.top(), main.width() * 0.22, 14), 5, 5)
        card = QRectF(main.left(), main.top() + 22, main.width(), main.height() - 22)
        p.setPen(QColor(tk.border))
        p.setBrush(QColor(tk.surface))
        p.drawRoundedRect(card, 7, 7)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(tk.ink))
        p.drawRoundedRect(QRectF(card.left() + 8, card.top() + 8, card.width() * 0.55, 5), 2, 2)
        palette = theme.ANSWER_PALETTES[theme.answer_palette()][tk.dark]
        w = (card.width() - 16 - 9) / 4
        for i, which in enumerate((0, 1, 1, 2)):           # one row: the four schools' answers
            strong, soft = palette[which]
            p.setBrush(QColor(soft))
            p.drawRoundedRect(QRectF(card.left() + 8 + i * (w + 3), card.top() + 22, w, 12), 4, 4)
            p.setBrush(QColor(strong))
            p.drawRoundedRect(QRectF(card.left() + 11 + i * (w + 3), card.top() + 26, w * 0.55, 4), 2, 2)
        p.setBrush(QColor(tk.muted))
        for i in range(2):
            p.drawRoundedRect(QRectF(card.left() + 8, card.top() + 44 + i * 9, card.width() * (0.8 - 0.2 * i), 3),
                              1.5, 1.5)
        p.fillRect(QRectF(card.left() + 8, card.top() + 64, 2, 18), QColor(tk.gold))
        p.setBrush(QColor(tk.gilt))
        p.drawRoundedRect(QRectF(card.left() + 14, card.top() + 66, card.width() * 0.3, 6), 2, 2)
        p.restore()

    def paintEvent(self, _event) -> None:  # noqa: N802
        cur = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        frame = QRectF(2, 2, self.width() - 4, self.height() - 60 if self.text_ else self.height() - 4)
        if self.second is None:
            self._window(p, frame, self.t)
        else:                                       # "Follow the system": light and dark, halves
            half = QRectF(frame.left(), frame.top(), frame.width() / 2, frame.height())
            p.save()
            p.setClipRect(half)
            self._window(p, frame, self.t)
            p.restore()
            p.save()
            p.setClipRect(QRectF(half.right(), frame.top(), frame.width() / 2, frame.height()))
            self._window(p, frame, self.second)
            p.restore()
        ring = QColor(cur.lapis) if self.isChecked() else (QColor(cur.muted) if self.underMouse() else QColor(cur.border))
        p.setPen(QPen(ring, 3 if self.isChecked() else 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(frame, 10, 10)
        if self.text_:
            p.setPen(QColor(cur.ink))
            f = self.font()
            f.setBold(True)
            f.setPointSizeF(max(f.pointSizeF(), 9.5) + 0.5)
            p.setFont(f)
            p.drawText(QRectF(4, frame.bottom() + 6, self.width() - 8, 20),
                       Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter,
                       ("✓  " if self.isChecked() else "") + self.name)
            f.setBold(False)
            f.setPointSizeF(f.pointSizeF() - 1.5)
            p.setFont(f)
            p.setPen(QColor(cur.muted))
            p.drawText(QRectF(4, frame.bottom() + 26, self.width() - 8, 30),
                       Qt.AlignmentFlag.AlignLeading | Qt.TextFlag.TextWordWrap, self.text_)
        p.end()


class Switch(QAbstractButton):
    """An on/off switch, drawn in the theme's colours."""

    def __init__(self) -> None:
        super().__init__()
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(44, 24)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(44, 24)

    def paintEvent(self, _event) -> None:  # noqa: N802
        tk = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        track = QRectF(1, 2, 42, 20)
        p.setPen(Qt.PenStyle.NoPen if self.isChecked() else QPen(QColor(tk.border), 1.2))
        p.setBrush(QColor(tk.lapis) if self.isChecked() else QColor(tk.pill))
        p.drawRoundedRect(track, 10, 10)
        knob = 16
        x = track.right() - knob - 2 if self.isChecked() else track.left() + 2
        if self.layoutDirection() == Qt.LayoutDirection.RightToLeft:
            x = track.right() - (x - track.left()) - knob
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(tk.surface if not tk.dark or not self.isChecked() else tk.window))
        p.drawEllipse(QRectF(x, track.top() + 2, knob, knob))
        p.end()


class Swatch(QPushButton):
    """A colour well: shows the colour in use, opens a colour chooser."""

    def __init__(self) -> None:
        super().__init__()
        self.color = "#000000"
        self.own = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(64, 30)

    def paintEvent(self, _event) -> None:  # noqa: N802
        tk = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(1.5, 1.5, self.width() - 3, self.height() - 3)
        p.setPen(QPen(QColor(tk.lapis if self.underMouse() else tk.border), 1.5))
        p.setBrush(QColor(self.color))
        p.drawRoundedRect(r, 8, 8)
        if self.own:                                  # a dot: the reader's own colour, not the theme's
            p.setPen(QPen(QColor(tk.surface), 1.5))
            p.setBrush(QColor(tk.gold))
            p.drawEllipse(QRectF(r.right() - 11, r.top() + 4, 7, 7))
        p.end()


class PaletteButton(QPushButton):
    """An answer palette: its four colours as chips, its name and what it is for."""

    def __init__(self, key: str, name: str, text: str) -> None:
        super().__init__()
        self.key, self.name, self.text_ = key, name, text
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(300, 70)
        self.setToolTip(text)
        self.setStyleSheet("QPushButton { border: none; background: transparent; }")

    def paintEvent(self, _event) -> None:  # noqa: N802
        tk = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        frame = QRectF(1.5, 1.5, self.width() - 3, self.height() - 3)
        p.setPen(QPen(QColor(tk.lapis if self.isChecked() else (tk.muted if self.underMouse() else tk.border)),
                      2.4 if self.isChecked() else 1.2))
        p.setBrush(QColor(tk.surface))
        p.drawRoundedRect(frame, 10, 10)
        colors = theme.ANSWER_PALETTES[self.key][tk.dark]
        rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        for i, (strong, soft) in enumerate(colors):
            x = frame.right() - 14 - (i + 1) * 30 + 4 if rtl else frame.left() + 14 + i * 30
            r = QRectF(x, frame.center().y() - 13, 26, 26)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(soft))
            p.drawRoundedRect(r, 7, 7)
            p.setBrush(QColor(strong))
            p.drawEllipse(r.adjusted(7, 7, -7, -7))
        if rtl:
            text_rect = QRectF(frame.left() + 12, frame.top(), frame.width() - 4 * 30 - 34, frame.height())
        else:
            left = frame.left() + 14 + 4 * 30 + 8
            text_rect = QRectF(left, frame.top(), frame.right() - left - 10, frame.height())
        f = QFont(self.font())
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(tk.ink))
        p.drawText(text_rect.adjusted(0, 10, 0, 0), Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignTop,
                   ("✓  " if self.isChecked() else "") + self.name)
        f.setBold(False)
        f.setPointSizeF(max(f.pointSizeF() - 1, 7))
        p.setFont(f)
        p.setPen(QColor(tk.muted))
        p.drawText(text_rect.adjusted(0, 30, 0, -4), Qt.AlignmentFlag.AlignLeading | Qt.TextFlag.TextWordWrap,
                   self.text_)
        p.end()


class PreferencesDialog(QDialog):
    """Changes are saved at once; `changed` tells the window to redraw (with what changed)."""

    changed = Signal(str)

    def __init__(self, parent=None, start_tab: int = 0) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("Preferences"))
        self.resize(1060, 740)
        self.setMinimumSize(880, 560)
        self._rows: list = []
        self._scheme = "dark" if theme.current().dark else "light"

        self.nav = QListWidget()
        self.nav.setObjectName("PrefNav")
        self.stack = QStackedWidget()
        builders = {"look": self._look_tab, "colors": self._colors_tab, "fonts": self._fonts_tab,
                    "languages": self._language_tab, "window": self._window_tab, "data": self._data_tab,
                    "backup": self._backup_tab}
        for key, sign, title, lead in SECTIONS:
            item = QListWidgetItem(f"{sign}    {t(title)}")
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setSizeHint(QSize(190, 40))
            self.nav.addItem(item)
            self.stack.addWidget(self._scroll(builders[key](t(title), t(lead))))
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(max(0, min(start_tab, self.nav.count() - 1)))

        side = QFrame()
        side.setObjectName("PrefSide")
        side.setFixedWidth(230)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 20, 14, 16)
        sl.setSpacing(12)
        head = QLabel(t("Preferences"))
        head.setObjectName("PrefHead")
        sl.addWidget(head)
        sl.addWidget(self.nav, 1)
        note = QLabel(t("Every change is saved at once — the same settings as fqb config."))
        note.setObjectName("PrefNote")
        note.setWordWrap(True)
        sl.addWidget(note)
        close = QPushButton(t("Close"))
        close.setObjectName("Primary")
        close.clicked.connect(self.accept)
        sl.addWidget(close)

        box = QHBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        box.addWidget(side)
        box.addWidget(self.stack, 1)
        self._refresh()

    # ------------------------------------------------------------ building blocks
    @staticmethod
    def _scroll(widget: QWidget) -> QScrollArea:
        area = QScrollArea()
        area.setObjectName("Scroll")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(widget)
        return area

    @staticmethod
    def _page(title: str, lead: str) -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        page.setObjectName("Page")
        box = QVBoxLayout(page)
        box.setContentsMargins(30, 24, 30, 24)
        box.setSpacing(14)
        name = QLabel(title)
        name.setObjectName("PageTitle")
        box.addWidget(name)
        intro = QLabel(lead)
        intro.setObjectName("Lead")
        intro.setWordWrap(True)
        box.addWidget(intro)
        box.addSpacing(4)
        return page, box

    @staticmethod
    def _card(title: str, hint: str = "") -> tuple[QFrame, QVBoxLayout, QHBoxLayout]:
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(8)
        head = QHBoxLayout()
        name = QLabel(title)
        name.setObjectName("CardTitle")
        head.addWidget(name)
        head.addStretch(1)
        lay.addLayout(head)
        if hint:
            note = QLabel(hint)
            note.setObjectName("Hint")
            note.setWordWrap(True)
            lay.addWidget(note)
        return card, lay, head

    def _set(self, key: str, value) -> None:
        try:
            config.set(key, value)
        except (config.ConfigError, config.StoreError) as error:
            QMessageBox.warning(self, t("Preferences"), str(error))
            return
        self._after(key)

    def _after(self, key: str) -> None:
        if key not in ("data.folder", "view.ui_language", "content.language", "view.start") \
                and not key.startswith("window.") and key != "data.auto_update":
            theme.apply(_app())                 # the dialog shows a new look at once; the window redraws after
        self._refresh()
        self.changed.emit(key)

    def _refresh(self) -> None:
        for refresh in self._rows:
            refresh()
        self.update()

    @staticmethod
    def _button(text: str, slot, name: str = "Ghost") -> QPushButton:
        b = QPushButton(text)
        b.setObjectName(name)
        b.clicked.connect(lambda _c=False: slot())
        return b

    def _default(self, slot) -> QPushButton:
        return self._button(t("Default"), slot)

    def _reset_group(self, group: str, question: str) -> None:
        if QMessageBox.question(self, t("Preferences"), question) != QMessageBox.StandardButton.Yes:
            return
        try:
            config.reset(group)
        except config.StoreError as error:
            QMessageBox.warning(self, t("Preferences"), str(error))
            return
        self._after("appearance" if group != "window" else "window.remember")

    def _combo_row(self, title: str, hint: str, key: str, items: list[tuple[str, str]]) -> QFrame:
        card, _lay, head = self._card(title, hint)
        combo = QComboBox()
        combo.setMinimumWidth(220)
        for code, text in items:
            combo.addItem(text, code)
        combo.activated.connect(lambda _i: self._set(key, combo.currentData()))
        head.addWidget(combo)

        def refresh() -> None:
            combo.blockSignals(True)
            combo.setCurrentIndex(max(0, combo.findData(config.get(key))))
            combo.blockSignals(False)
        self._rows.append(refresh)
        return card

    def _switch_row(self, title: str, hint: str, key: str) -> QFrame:
        card, _lay, head = self._card(title, hint)
        switch = Switch()
        switch.clicked.connect(lambda checked: self._set(key, bool(checked)))
        head.addWidget(switch)

        def refresh() -> None:
            switch.blockSignals(True)
            switch.setChecked(bool(config.get(key)))
            switch.blockSignals(False)
        self._rows.append(refresh)
        return card

    def _slider(self, key: str, title: str, hint: str, low: int, high: int, step: int, unit: str = "%",
                factor: float = 100, sample: QWidget | None = None) -> QFrame:
        card, lay, head = self._card(title, hint)
        value = QLabel()
        value.setObjectName("Pill")
        head.addWidget(value)
        head.addWidget(self._default(lambda: self._set(key, config.DEFAULTS[key])))
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(low, high)
        slider.setSingleStep(step)
        slider.setPageStep(step * 2)

        def store() -> None:
            v = slider.value()
            self._set(key, v / factor if factor != 1 else v)
        slider.sliderReleased.connect(store)
        slider.valueChanged.connect(lambda v: (value.setText(f"{v}{unit}"),
                                               None if slider.isSliderDown() else store()))
        lay.addWidget(slider)
        if sample is not None:
            lay.addWidget(sample)

        def refresh() -> None:
            slider.blockSignals(True)
            slider.setValue(round(float(config.get(key)) * factor))
            slider.blockSignals(False)
            value.setText(f"{slider.value()}{unit}")
        self._rows.append(refresh)
        return card

    @staticmethod
    def _reset_row(button: QPushButton) -> QHBoxLayout:
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(button)
        return row

    # ------------------------------------------------------------ Look
    def _look_tab(self, title: str, lead: str) -> QWidget:
        page, box = self._page(title, lead)
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        light = theme.THEMES[config.get("view.theme_light")][2]
        dark = theme.THEMES[config.get("view.theme_dark")][2]
        tiles = [("system", t("Follow the system"), t("A light theme by day, a dark one by night — as the system is "
                                                      "set"), light, dark)]
        tiles += [(k, t(THEME_NAMES[k]), t(THEME_TEXT[k]), tokens, None) for k, (_n, _x, tokens) in theme.THEMES.items()]
        self._tiles = []
        for n, (key, name, text, tokens, second) in enumerate(tiles):
            tile = ThemeTile(key, name, text, tokens, second)
            tile.clicked.connect(lambda _c=False, k=key: self._set("view.theme", k))
            grid.addWidget(tile, n // 3, n % 3)
            self._tiles.append(tile)
            self._rows.append(lambda tile=tile: tile.setChecked(theme.theme_mode() == tile.key))
        box.addLayout(grid)

        def refresh_system() -> None:       # the "Follow the system" tile shows the two themes chosen below
            tile = self._tiles[0]
            tile.t = theme.THEMES[config.get("view.theme_light")][2]
            tile.second = theme.THEMES[config.get("view.theme_dark")][2]
            tile.update()
        self._rows.append(refresh_system)

        card, lay, _head = self._card(t("Following the system"),
                                      t("With Follow the system, fiqhboard changes theme when the desktop changes "
                                        "between light and dark. Choose the two themes it changes between."))
        row = QHBoxLayout()
        for key, label, keys in (("view.theme_light", t("By day"), theme.LIGHT_THEMES),
                                 ("view.theme_dark", t("By night"), theme.DARK_THEMES)):
            name = QLabel(label)
            name.setObjectName("FilterTitle")
            combo = QComboBox()
            combo.setMinimumWidth(180)
            for k in keys:
                combo.addItem(t(THEME_NAMES[k]), k)
            combo.activated.connect(lambda _i, c=combo, k=key: self._set(k, c.currentData()))
            row.addWidget(name)
            row.addWidget(combo)
            row.addSpacing(18)

            def refresh(c=combo, k=key) -> None:
                c.blockSignals(True)
                c.setCurrentIndex(max(0, c.findData(config.get(k))))
                c.blockSignals(False)
            self._rows.append(refresh)
        row.addStretch(1)
        lay.addLayout(row)
        box.addWidget(card)

        card, lay, head = self._card(t("Colours of the answers"),
                                     t("Each answer of a row has its own colour, so the eye sees who stands with "
                                       "whom. The words are always written as well; the colour only helps."))
        head.addWidget(self._default(lambda: self._set("view.answer_palette", "classic")))
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)
        for n, key in enumerate(theme.ANSWER_PALETTES):
            button = PaletteButton(key, t(PALETTE_NAMES[key]), t(PALETTE_TEXT[key]))
            button.clicked.connect(lambda _c=False, k=key: self._set("view.answer_palette", k))
            grid.addWidget(button, n // 2, n % 2)
            self._rows.append(lambda b=button: b.setChecked(theme.answer_palette() == b.key))
        lay.addLayout(grid)
        box.addWidget(card)
        box.addLayout(self._reset_row(self._button(t("Reset appearance"), lambda: self._reset_group(
            "appearance", t("Give back the default theme, colours and fonts?")))))
        box.addStretch(1)
        return page

    # ------------------------------------------------------------ Colours
    def _colors_tab(self, title: str, lead: str) -> QWidget:
        page, box = self._page(title, lead)
        top = QHBoxLayout()
        self._scheme_buttons = {}
        for scheme, label in (("light", t("Light themes")), ("dark", t("Dark themes"))):
            b = QPushButton(label)
            b.setObjectName("Segment")
            b.setCheckable(True)
            b.clicked.connect(lambda _c=False, s=scheme: self._choose_scheme(s))
            top.addWidget(b)
            self._scheme_buttons[scheme] = b
        top.addStretch(1)
        top.addWidget(self._button(t("Reset colours"), lambda: self._reset_group(
            "colors", t("Give back every theme's own colours?"))))
        box.addLayout(top)

        body = QHBoxLayout()
        body.setSpacing(18)
        card = QFrame()
        card.setObjectName("Card")
        grid = QGridLayout(card)
        grid.setContentsMargins(18, 14, 18, 14)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)
        for n, (token, _label, _what) in enumerate(theme.COLOR_TOKENS):
            name, what = COLOR_NAMES[token]
            text = QVBoxLayout()
            text.setSpacing(0)
            head = QLabel(t(name))
            head.setObjectName("Question")
            note = QLabel(t(what))
            note.setObjectName("Hint")
            note.setWordWrap(True)
            head.setWordWrap(True)
            text.addWidget(head)
            text.addWidget(note)
            swatch = Swatch()
            code = QLabel()
            code.setObjectName("Pill")
            code.setMinimumWidth(74)
            code.setAlignment(Qt.AlignmentFlag.AlignCenter)
            code.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            default = self._default(lambda tk=token: self._set(f"colors.{self._scheme}.{tk}", ""))
            swatch.clicked.connect(lambda _c=False, tk=token: self._pick_color(tk))
            grid.addLayout(text, n, 0)
            grid.addWidget(swatch, n, 1)
            grid.addWidget(code, n, 2)
            grid.addWidget(default, n, 3)

            def refresh(tk=token, s=swatch, c=code, d=default) -> None:
                base = self._base_tokens()
                own = config.get(f"colors.{self._scheme}.{tk}")
                s.color = own or getattr(base, tk)
                s.own = bool(own)
                s.update()
                c.setText(s.color.upper())
                d.setEnabled(bool(own))
            self._rows.append(refresh)
        grid.setColumnStretch(0, 1)
        body.addWidget(card, 3)

        side = QVBoxLayout()
        self._preview = ThemeTile("preview", "", "", theme.current(), size=(230, 160))
        self._preview.setEnabled(False)
        side.addWidget(self._preview)
        self._preview_note = QLabel()
        self._preview_note.setObjectName("Hint")
        self._preview_note.setWordWrap(True)
        self._preview_note.setMaximumWidth(230)
        side.addWidget(self._preview_note)
        side.addStretch(1)
        body.addLayout(side, 2)
        box.addLayout(body)

        def refresh_top() -> None:
            for s, b in self._scheme_buttons.items():
                b.setChecked(s == self._scheme)
            base_key = self._base_key()
            self._preview.t = theme.customized(theme.THEMES[base_key][2])
            self._preview.update()
            text = (t("Shown on {theme}. Your colours apply to every dark theme.", theme=t(THEME_NAMES[base_key]))
                    if self._scheme == "dark" else
                    t("Shown on {theme}. Your colours apply to every light theme.", theme=t(THEME_NAMES[base_key])))
            self._preview_note.setText(text)
        self._rows.append(refresh_top)
        box.addStretch(1)
        return page

    def _base_key(self) -> str:
        """The theme the Colours page shows the reader's colours on: the one in use if it is of the chosen kind."""
        key = theme.resolve()
        if theme.THEMES[key][2].dark == (self._scheme == "dark"):
            return key
        return config.get("view.theme_dark" if self._scheme == "dark" else "view.theme_light")

    def _base_tokens(self):
        return theme.THEMES[self._base_key()][2]

    def _choose_scheme(self, scheme: str) -> None:
        self._scheme = scheme
        self._refresh()

    def _pick_color(self, token: str) -> None:
        key = f"colors.{self._scheme}.{token}"
        start = QColor(config.get(key) or getattr(self._base_tokens(), token))
        color = QColorDialog.getColor(start, self, t(COLOR_NAMES[token][0]))
        if color.isValid():
            self._set(key, color.name().upper())

    # ------------------------------------------------------------ Fonts and reading
    def _font_row(self, title: str, hint: str, key: str, empty: str | None, families: list[str] | None = None) -> QFrame:
        card, _lay, head = self._card(title, hint)
        if families is None:
            combo = QFontComboBox()
            combo.setEditable(False)
            if empty is not None:
                combo.insertItem(0, empty)
        else:
            combo = QComboBox()
            for family in families:
                combo.addItem(family)
        combo.setMinimumWidth(240)
        combo.setMaxVisibleItems(16)

        def chosen(_i=None) -> None:
            text = combo.currentText()
            self._set(key, "" if (empty is not None and text == empty) else text)
        combo.activated.connect(chosen)
        head.addWidget(combo)
        head.addWidget(self._default(lambda: self._set(key, config.DEFAULTS[key])))

        def refresh() -> None:
            combo.blockSignals(True)
            value = config.get(key)
            index = combo.findText(value) if value else (0 if empty is not None else combo.findText(config.DEFAULTS[key]))
            if index < 0 and value:
                combo.addItem(value)
                index = combo.count() - 1
            combo.setCurrentIndex(max(0, index))
            combo.blockSignals(False)
        self._rows.append(refresh)
        return card

    def _fonts_tab(self, title: str, lead: str) -> QWidget:
        page, box = self._page(title, lead)

        preview = QFrame()
        preview.setObjectName("Row")
        pl = QVBoxLayout(preview)
        pl.setContentsMargins(20, 16, 20, 16)
        pl.setSpacing(8)
        kicker = QLabel(t("Preview"))
        kicker.setObjectName("DrawerHeading")
        pl.addWidget(kicker)
        question = QLabel(t(SAMPLE_QUESTION))
        question.setObjectName("Question")
        question.setWordWrap(True)
        pl.addWidget(question)
        answer = QLabel(t(SAMPLE_ANSWER))
        answer.setObjectName("DrawerText")
        answer.setWordWrap(True)
        pl.addWidget(answer)
        quote = QLabel(SAMPLE_ARABIC)
        quote.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignAbsolute)
        quote.setWordWrap(True)
        pl.addWidget(quote)
        self._rows.append(lambda: quote.setStyleSheet(f"color: {theme.current().gold}; "
                                                      + theme.font_css(theme.arabic_font(15))))
        box.addWidget(preview)

        box.addWidget(self._font_row(t("Interface font"), t("Menus, buttons, labels. System: the font of your desktop."),
                                     "ui.family", t("System")))
        card, _lay, head = self._card(t("Interface size"), t("The size of the interface font in points. System keeps "
                                                              "the size of your desktop."))
        spin = QComboBox()
        spin.setMinimumWidth(140)
        spin.addItem(t("System"), 0)
        for size in range(7, 17):
            spin.addItem(f"{size} pt", size)
        spin.activated.connect(lambda _i: self._set("ui.size", spin.currentData()))
        head.addWidget(spin)
        head.addWidget(self._default(lambda: self._set("ui.size", 0)))

        def refresh_spin() -> None:
            spin.blockSignals(True)
            spin.setCurrentIndex(max(0, spin.findData(int(config.get("ui.size")))))
            spin.blockSignals(False)
        self._rows.append(refresh_spin)
        box.addWidget(card)
        box.addWidget(self._font_row(t("Reading font"), t("The questions, answers, notes and definitions — the text you "
                                                          "read. A serif face reads well at length."),
                                     "reading.family", t("Same as the interface")))
        box.addWidget(self._font_row(t("Arabic font"), t("Every Arabic text: terms, verses, hadith, the books. Amiri "
                                                         "comes with fiqhboard; the list shows the fonts on this "
                                                         "computer that can write Arabic."),
                                     "arabic.family", None, _arabic_families()))
        box.addWidget(self._slider("view.text_scale", t("Text size"),
                                   t("Everything in the window, from 80% to 160% (also Ctrl + / Ctrl − / Ctrl 0)."),
                                   80, 160, 5))
        sample = arabic("إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ — النية شرط عند الحنابلة", 14)
        sample.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignAbsolute)
        self._sample = sample
        self._rows.append(lambda: sample.setStyleSheet(theme.font_css(theme.arabic_font(14))))
        box.addWidget(self._slider("view.arabic_scale", t("Arabic size"),
                                   t("Arabic text — terms, verses, hadith, the Arabic content — relative to the rest. "
                                     "Amiri reads small at the same point size."), 80, 160, 5, sample=sample))
        box.addWidget(self._slider("reading.book_size", t("Book text size"),
                                   t("The Arabic of a book in the reader (Books), in points."), 12, 30, 1, " pt", 1))
        box.addWidget(self._slider("reading.book_line", t("Book line height"),
                                   t("The space between the lines of a book: more space, easier reading of vowelled "
                                     "text."), 120, 240, 10, "%", 1))
        box.addLayout(self._reset_row(self._button(t("Reset fonts"), lambda: self._reset_group(
            "fonts", t("Give back the default fonts and sizes?")))))
        box.addStretch(1)
        return page

    # ------------------------------------------------------------ Languages
    def _language_tab(self, title: str, lead: str) -> QWidget:
        page, box = self._page(title, lead)
        ui = [("system", t("System"))] + [(c, own) for c, (own, _e, _r) in i18n.LANGUAGES.items()]
        box.addWidget(self._combo_row(t("Interface"), t("Menus, pages and buttons. Arabic turns the whole window right "
                                                        "to left. System: the computer's language, if fiqhboard has "
                                                        "it."), "view.ui_language", ui))
        content = [("en", "English"), ("tr", "Türkçe"), ("ar", "العربية")]
        box.addWidget(self._combo_row(t("Content"), t("The questions, answers, notes and definitions. The schools' own "
                                                      "terms and the Arabic of the sources are never translated."),
                                      "content.language", content))
        box.addStretch(1)
        return page

    # ------------------------------------------------------------ Window
    def _window_tab(self, title: str, lead: str) -> QWidget:
        page, box = self._page(title, lead)
        box.addWidget(self._combo_row(t("On opening"), t("What the window shows when it opens."), "view.start",
                                      [("home", t("The start page")), ("last", t("The last question I read"))]))
        box.addWidget(self._switch_row(t("Open maximized"), t("The window fills the screen when it opens."),
                                       "window.maximized"))
        box.addWidget(self._switch_row(t("Open where it was closed"), t("The window opens at the place and size it had "
                                                                        "when it was closed."), "window.remember"))
        box.addWidget(self._switch_row(t("Keep the data up to date"),
                                       t("Once a day, on opening, fiqhboard downloads the newest data from "
                                         "fiqhboard-data, quietly. File → Download the newest data does it at any time."),
                                       "data.auto_update"))
        card, _lay, head = self._card(t("Create desktop shortcut"),
                                      t("A shortcut on the desktop and in the applications menu, with fiqhboard's own "
                                        "icon — for every way it is installed: pip, pipx, the AppImage, the "
                                        "application."))
        head.addWidget(self._button(t("Create desktop shortcut…"), self._shortcut))
        box.addWidget(card)
        box.addLayout(self._reset_row(self._button(t("Reset the window settings"), lambda: self._reset_group(
            "window", t("Give back the default window settings?")))))
        box.addStretch(1)
        return page

    def _shortcut(self) -> None:
        window = self.parent()
        if window is not None and hasattr(window, "create_shortcut"):
            window.create_shortcut()

    # ------------------------------------------------------------ Data
    def _data_tab(self, title: str, lead: str) -> QWidget:
        from fiqhboard.core import data as core_data

        page, box = self._page(title, lead)
        card, lay, head = self._card(t("Data folder"))
        head.addWidget(self._button(t("Choose…"), self._choose_folder))
        head.addWidget(self._default(lambda: self._set("data.folder", "")))
        where = QLabel()
        where.setObjectName("Hint")
        where.setWordWrap(True)
        where.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(where)
        self._rows.append(lambda: where.setText(
            (t("Reading: {folder}", folder=config.get("data.folder")) if config.get("data.folder")
             else t("Reading the data bundled with fiqhboard.")) + "\n"
            + t("A clone of fiqhboard-data, or any folder in the same format that passes the validator.")))
        box.addWidget(card)

        tools, tl, _head = self._card(t("Check and export"))
        result = QLabel(t("The validator checks every rule of the data: no source, no publication."))
        result.setObjectName("Hint")
        result.setWordWrap(True)
        tl.addWidget(result)
        row = QHBoxLayout()

        def run_check() -> None:
            from fiqhboard.core.validate import validate

            report = validate(core_data.data_folder())
            c = report.counts
            text = t("{topics} topics, {questions} questions, {positions} positions, {terms} terms, {works} works, "
                     "{evidence} pieces of evidence, {diagrams} diagrams.", **c) + "\n"
            text += t("{e} error(s), {w} warning(s).", e=len(report.errors), w=len(report.warnings))
            if report.issues:
                text += "\n" + "\n".join(str(i) for i in report.issues[:8])
            result.setText(text)
        row.addWidget(self._button(t("Check the data"), run_check))

        def build_db() -> None:
            from fiqhboard.core import db as core_db

            path, _ = QFileDialog.getSaveFileName(self, t("Save as one SQLite file…"), "fiqhboard.db",
                                                  "SQLite (*.db)")
            if path:
                counts = core_db.build(core_data.load(), path)
                result.setText(t("Written to {path}: {q} questions, {s} search entries.", path=path,
                                 q=counts["questions"], s=counts["search"]))
        row.addWidget(self._button(t("Save as one SQLite file…"), build_db))
        row.addStretch(1)
        tl.addLayout(row)
        box.addWidget(tools)
        box.addStretch(1)
        return page

    def _choose_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(self, t("Open a data folder"), config.get("data.folder") or "")
        if not path:
            return
        from fiqhboard.core import data as core_data

        previous = config.get("data.folder")
        try:
            config.set("data.folder", path)
            core_data.load()
        except (config.ConfigError, core_data.DataError) as error:
            config.set("data.folder", previous)
            QMessageBox.warning(self, t("Open a data folder"), str(error))
            return
        self._refresh()
        self.changed.emit("data.folder")

    # ------------------------------------------------------------ Settings file
    def _backup_tab(self, title: str, lead: str) -> QWidget:
        page, box = self._page(title, lead)
        card, _lay, head = self._card(t("Export and import"),
                                      t("A small JSON file with every setting you changed — the theme, your colours, "
                                        "the fonts, the languages. The data folder and the window's place stay on "
                                        "this computer. The same as fqb config --export / --import."))
        head.addWidget(self._button(t("Export…"), self._export))
        head.addWidget(self._button(t("Import…"), self._import))
        box.addWidget(card)

        card, lay, _head = self._card(t("Your settings and saved questions"))
        path = QLabel(str(config.settings_path()))
        path.setObjectName("Hint")
        path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(path)
        note = QLabel(t("The portable applications keep them in a fiqhboard-portable folder beside the file, if there "
                        "is one."))
        note.setObjectName("Hint")
        note.setWordWrap(True)
        lay.addWidget(note)
        box.addWidget(card)

        card, _lay, head = self._card(t("Start again"), t("Every setting back to its default. Your saved questions, "
                                                          "notes and books are kept."))
        head.addWidget(self._button(t("Reset every setting"), self._reset_all))
        box.addWidget(card)
        box.addStretch(1)
        return page

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, t("Export…"), "fiqhboard-settings.json", "JSON (*.json)")
        if not path:
            return
        try:
            n = config.export_settings(path)
        except OSError as error:
            QMessageBox.warning(self, t("Export…"), str(error))
            return
        QMessageBox.information(self, t("Export…"), t("{n} setting(s) written to {path}", n=n, path=path))

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, t("Import…"), "", "JSON (*.json)")
        if not path:
            return
        try:
            keys = config.import_settings(path)
        except (config.ConfigError, config.StoreError) as error:
            QMessageBox.warning(self, t("Import…"), str(error))
            return
        self._after("settings")
        QMessageBox.information(self, t("Import…"), t("{n} setting(s) read from {path}", n=len(keys), path=path))

    def _reset_all(self) -> None:
        if QMessageBox.question(self, t("Preferences"), t("Give back the default of every setting?")) \
                != QMessageBox.StandardButton.Yes:
            return
        keep = config.get("state.last")
        config.reset("all")
        if keep:
            config.set("state.last", keep)
        self._after("settings")


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance()


def _arabic_families() -> list[str]:
    """Amiri first (it comes with fiqhboard), then every other font on this computer that can write Arabic."""
    found = [f for f in QFontDatabase.families(QFontDatabase.WritingSystem.Arabic) if not f.startswith("@")]
    rest = sorted({f for f in found if f != theme.ARABIC_FAMILY}, key=str.casefold)
    return [theme.ARABIC_FAMILY, *rest]
