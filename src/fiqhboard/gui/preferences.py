"""Edit → Preferences (Ctrl+,): the look, the reading text, the languages, the data, the start — as isnady's.

Every change is saved at once (fiqhboard.config, shared with `fqb config`) and the window redraws; nothing needs an
Apply button. Each row has its own Default button.
"""

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from fiqhboard import config
from fiqhboard.core import i18n
from fiqhboard.core.i18n import t
from fiqhboard.gui import theme
from fiqhboard.gui.widgets import arabic

THEME_TEXT = {"light": "Lapis and gold of illuminated manuscripts", "dark": "The same, by night",
              "paper": "Warm cream and ink, for long reading", "slate": "Quiet and modern, a light sidebar",
              "emerald": "Green and gold", "midnight": "Deep dark with teal",
              "contrast": "Black, white and yellow, for low vision"}


class ThemeTile(QPushButton):
    """A theme drawn as a small fiqhboard window: the sidebar, the search field, a row with four answers."""

    def __init__(self, key: str, name: str, text: str, tokens, second=None) -> None:
        super().__init__()
        self.key, self.name, self.text_, self.t, self.second = key, name, text, tokens, second
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(text)
        self.setFixedSize(236, 196)
        self.setStyleSheet("QPushButton { border: none; background: transparent; }")

    def _window(self, p: QPainter, rect: QRectF, tk) -> None:
        clip = QPainterPath()
        clip.addRoundedRect(rect, 10, 10)
        p.save()
        p.setClipPath(clip, Qt.ClipOperation.IntersectClip)
        p.fillRect(rect, QColor(tk.window))
        side = QRectF(rect.left(), rect.top(), rect.width() * 0.28, rect.height())
        p.fillRect(side, QColor(tk.sidebar))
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
        palette = theme.ANSWER_COLORS[tk.dark]
        w = (card.width() - 16 - 9) / 4
        for i, which in enumerate((0, 1, 1, 1)):           # one row: the four schools' answers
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
        frame = QRectF(2, 2, self.width() - 4, 136)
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
        p.setPen(QColor(cur.ink))
        f = self.font()
        f.setBold(True)
        f.setPointSizeF(max(f.pointSizeF(), 9.5) + 0.5)
        p.setFont(f)
        p.drawText(QRectF(4, 144, self.width() - 8, 20), Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter,
                   ("✓  " if self.isChecked() else "") + self.name)
        f.setBold(False)
        f.setPointSizeF(f.pointSizeF() - 1.5)
        p.setFont(f)
        p.setPen(QColor(cur.muted))
        p.drawText(QRectF(4, 164, self.width() - 8, 30), Qt.AlignmentFlag.AlignLeading | Qt.TextFlag.TextWordWrap,
                   self.text_)
        p.end()


class PreferencesDialog(QDialog):
    """Changes are saved at once; `changed` tells the window to redraw (with what changed)."""

    changed = Signal(str)

    def __init__(self, parent=None, start_tab: int = 0) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("Preferences"))
        self.resize(860, 640)
        self._rows: list = []
        tabs = QTabWidget()
        tabs.addTab(self._scroll(self._look_tab()), t("Look"))
        tabs.addTab(self._scroll(self._reading_tab()), t("Reading"))
        tabs.addTab(self._scroll(self._language_tab()), t("Languages"))
        tabs.addTab(self._scroll(self._data_tab()), t("Data"))
        tabs.setCurrentIndex(start_tab)
        close = QPushButton(t("Close"))
        close.setObjectName("Primary")
        close.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addWidget(QLabel(t("Every change is saved at once — the same settings as fqb config.")))
        row.addStretch(1)
        row.addWidget(close)
        box = QVBoxLayout(self)
        box.setContentsMargins(18, 16, 18, 14)
        box.addWidget(tabs, 1)
        box.addLayout(row)
        self._refresh()

    @staticmethod
    def _scroll(widget: QWidget) -> QScrollArea:
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(widget)
        return area

    @staticmethod
    def _page() -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        page.setObjectName("Page")
        box = QVBoxLayout(page)
        box.setContentsMargins(10, 14, 14, 14)
        box.setSpacing(14)
        return page, box

    def _set(self, key: str, value) -> None:
        try:
            config.set(key, value)
        except config.ConfigError as error:
            QMessageBox.warning(self, t("Preferences"), str(error))
            return
        self._refresh()
        self.changed.emit(key)

    def _refresh(self) -> None:
        for refresh in self._rows:
            refresh()

    @staticmethod
    def _default(slot) -> QPushButton:
        b = QPushButton(t("Default"))
        b.setObjectName("Ghost")
        b.clicked.connect(slot)
        return b

    # ------------------------------------------------------------ the tabs
    def _look_tab(self) -> QWidget:
        page, box = self._page()
        intro = QLabel(t("Choose how fiqhboard looks. The change shows at once; View → Theme offers the same list."))
        intro.setObjectName("Lead")
        intro.setWordWrap(True)
        box.addWidget(intro)
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        tiles = [("system", t("Follow the system"), t("Lapis by day, Lapis Night by night — as the system is set"),
                  theme.LIGHT, theme.DARK)]
        tiles += [(k, t(name), t(THEME_TEXT[k]), tokens, None) for k, (name, _txt, tokens) in theme.THEMES.items()]
        for n, (key, name, text, tokens, second) in enumerate(tiles):
            tile = ThemeTile(key, name, text, tokens, second)
            tile.clicked.connect(lambda _c=False, k=key: self._set("view.theme", k))
            grid.addWidget(tile, n // 3, n % 3)
            self._rows.append(lambda tile=tile: tile.setChecked(theme.theme_mode() == tile.key))
        box.addLayout(grid)
        box.addStretch(1)
        return page

    def _slider(self, key: str, title: str, hint: str, sample: QWidget | None = None) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 14, 18, 14)
        head = QHBoxLayout()
        name = QLabel(title)
        name.setObjectName("CardTitle")
        head.addWidget(name)
        head.addStretch(1)
        value = QLabel()
        value.setObjectName("Pill")
        head.addWidget(value)
        head.addWidget(self._default(lambda: self._set(key, config.DEFAULTS[key])))
        lay.addLayout(head)
        note = QLabel(hint)
        note.setObjectName("Hint")
        note.setWordWrap(True)
        lay.addWidget(note)
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(80, 160)
        slider.setSingleStep(5)
        slider.setPageStep(10)
        slider.sliderReleased.connect(lambda: self._set(key, slider.value() / 100))
        slider.valueChanged.connect(lambda v: value.setText(f"{v}%"))
        lay.addWidget(slider)
        if sample is not None:
            lay.addWidget(sample)

        def refresh() -> None:
            slider.blockSignals(True)
            slider.setValue(round(float(config.get(key)) * 100))
            slider.blockSignals(False)
            value.setText(f"{slider.value()}%")
        self._rows.append(refresh)
        return card

    def _reading_tab(self) -> QWidget:
        page, box = self._page()
        box.addWidget(self._slider("view.text_scale", t("Text size"),
                                   t("Everything in the window, from 80% to 160% (also Ctrl + / Ctrl − / Ctrl 0).")))
        sample = arabic("إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ — النية شرط عند الحنابلة", 14)
        sample.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignAbsolute)
        self._sample = sample
        box.addWidget(self._slider("view.arabic_scale", t("Arabic size"),
                                   t("Arabic text — terms, verses, hadith, the Arabic content — relative to the rest. "
                                     "Amiri reads small at the same point size."), sample))
        box.addStretch(1)
        return page

    def _combo(self, title: str, hint: str, key: str, items: list[tuple[str, str]]) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 14, 18, 14)
        head = QHBoxLayout()
        name = QLabel(title)
        name.setObjectName("CardTitle")
        head.addWidget(name)
        head.addStretch(1)
        combo = QComboBox()
        for code, text in items:
            combo.addItem(text, code)
        combo.activated.connect(lambda _i: self._set(key, combo.currentData()))
        head.addWidget(combo)
        lay.addLayout(head)
        note = QLabel(hint)
        note.setObjectName("Hint")
        note.setWordWrap(True)
        lay.addWidget(note)

        def refresh() -> None:
            combo.blockSignals(True)
            combo.setCurrentIndex(max(0, combo.findData(config.get(key))))
            combo.blockSignals(False)
        self._rows.append(refresh)
        return card

    def _language_tab(self) -> QWidget:
        page, box = self._page()
        ui = [("system", t("System"))] + [(c, own) for c, (own, _e, _r) in i18n.LANGUAGES.items()]
        box.addWidget(self._combo(t("Interface"), t("Menus, pages and buttons. Arabic turns the whole window right to "
                                                    "left. System: the computer's language, if fiqhboard has it."),
                                  "view.ui_language", ui))
        content = [("en", "English"), ("tr", "Türkçe"), ("ar", "العربية")]
        box.addWidget(self._combo(t("Content"), t("The questions, answers, notes and definitions. The schools' own "
                                                  "terms and the Arabic of the sources are never translated."),
                                  "content.language", content))
        box.addWidget(self._combo(t("On opening"), t("What the window shows when it opens."), "view.start",
                                  [("home", t("The start page")), ("last", t("The last question I read"))]))
        box.addStretch(1)
        return page

    def _data_tab(self) -> QWidget:
        from fiqhboard.core import data as core_data

        page, box = self._page()
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 14, 18, 14)
        head = QHBoxLayout()
        name = QLabel(t("Data folder"))
        name.setObjectName("CardTitle")
        head.addWidget(name)
        head.addStretch(1)
        choose = QPushButton(t("Choose…"))
        choose.setObjectName("Ghost")
        choose.clicked.connect(self._choose_folder)
        head.addWidget(choose)
        head.addWidget(self._default(lambda: self._set("data.folder", "")))
        lay.addLayout(head)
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

        tools = QFrame()
        tools.setObjectName("Card")
        tl = QVBoxLayout(tools)
        tl.setContentsMargins(18, 14, 18, 14)
        title = QLabel(t("Check and export"))
        title.setObjectName("CardTitle")
        tl.addWidget(title)
        result = QLabel(t("The validator checks every rule of the data: no source, no publication."))
        result.setObjectName("Hint")
        result.setWordWrap(True)
        tl.addWidget(result)
        row = QHBoxLayout()
        check = QPushButton(t("Check the data"))
        check.setObjectName("Ghost")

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
        check.clicked.connect(run_check)
        row.addWidget(check)
        db = QPushButton(t("Save as one SQLite file…"))
        db.setObjectName("Ghost")

        def build_db() -> None:
            from fiqhboard.core import db as core_db

            path, _ = QFileDialog.getSaveFileName(self, t("Save as one SQLite file…"), "fiqhboard.db",
                                                  "SQLite (*.db)")
            if path:
                counts = core_db.build(core_data.load(), path)
                result.setText(t("Written to {path}: {q} questions, {s} search entries.", path=path,
                                 q=counts["questions"], s=counts["search"]))
        db.clicked.connect(build_db)
        row.addWidget(db)
        row.addStretch(1)
        tl.addLayout(row)
        box.addWidget(tools)

        where_card = QFrame()
        where_card.setObjectName("Card")
        wl = QVBoxLayout(where_card)
        wl.setContentsMargins(18, 14, 18, 14)
        t2 = QLabel(t("Your settings and saved questions"))
        t2.setObjectName("CardTitle")
        wl.addWidget(t2)
        path = QLabel(str(config.data_dir()))
        path.setObjectName("Hint")
        path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        wl.addWidget(path)
        note = QLabel(t("The portable applications keep them in a fiqhboard-portable folder beside the file, if there "
                        "is one."))
        note.setObjectName("Hint")
        note.setWordWrap(True)
        wl.addWidget(note)
        box.addWidget(where_card)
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
