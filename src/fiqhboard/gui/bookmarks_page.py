"""Saved questions: each with its four answers at a glance and the reader's own note (core/bookmarks.py — the
same list as `fqb bookmark`)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from fiqhboard.core import bookmarks
from fiqhboard.core.data import SCHOOL_IDS, Data, pick
from fiqhboard.core.i18n import n_, t
from fiqhboard.gui import theme
from fiqhboard.gui.topic_page import badge
from fiqhboard.gui.widgets import arabic, clear, content_css, direction, label


class BookmarksPage(QWidget):
    open_question = Signal(str, str)
    changed = Signal()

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
        self.box = QVBoxLayout(body)
        self.box.setContentsMargins(40, 26, 40, 30)
        self.box.setSpacing(10)
        scroll.setWidget(body)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)
        self.render()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.render()

    def render(self) -> None:
        clear(self.box)
        lang = self.lang
        head = QHBoxLayout()
        head.addWidget(label(t("Saved questions"), "PageTitle"))
        head.addStretch(1)
        for text, slot in ((t("Export…"), self._export), (t("Import…"), self._import)):
            b = QPushButton(text)
            b.setObjectName("Ghost")
            b.clicked.connect(slot)
            head.addWidget(b)
        head.addSpacing(10)
        head.addWidget(arabic("المحفوظات", 20, color=theme.current().gold))
        self.box.addLayout(head)
        items = bookmarks.items()
        self.box.addWidget(label(n_("{n} question saved. Save a question with the star on its row, or Ctrl+D.",
                                    "{n} questions saved. Save a question with the star on its row, or Ctrl+D.",
                                    len(items)), "Lead", wrap=True))
        if not items:
            self.box.addSpacing(30)
            self.box.addWidget(label("☆", "Empty"), 0, Qt.AlignmentFlag.AlignHCenter)
            self.box.addWidget(label(t("Nothing saved yet."), "Empty"), 0, Qt.AlignmentFlag.AlignHCenter)
        for b in items:
            self.box.addWidget(self._card(b, lang))
        self.box.addStretch(1)

    def _safely(self, change, *args) -> None:
        try:
            change(*args)
        except OSError as error:                      # config.StoreError
            QMessageBox.warning(self, t("Saved questions"), str(error))
        self.render()
        self.changed.emit()

    def _note(self, b, text: str) -> None:
        try:
            if not bookmarks.set_note(b.topic, b.question, text):
                self.render()                         # removed meanwhile (the window's star, fqb): not brought back
        except OSError as error:
            QMessageBox.warning(self, t("Saved questions"), str(error))

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, t("Export the saved questions"), "fiqhboard-saved.json",
                                              "JSON (*.json)")
        if path:
            try:
                n = bookmarks.export_to(path)
            except OSError as error:
                QMessageBox.warning(self, t("Export the saved questions"), str(error))
                return
            QMessageBox.information(self, t("Export the saved questions"),
                                    t("{n} saved questions written to {path}", n=n, path=path))

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, t("Import saved questions"), "", "JSON (*.json)")
        if not path:
            return
        try:
            added, updated = bookmarks.import_from(path)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, t("Import saved questions"), str(error))
            return
        QMessageBox.information(self, t("Import saved questions"),
                                t("{added} added, {updated} notes filled in", added=added, updated=updated))
        self.render()
        self.changed.emit()

    def _card(self, b: bookmarks.Bookmark, lang: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("Card")
        frame.setLayoutDirection(direction(lang))
        box = QVBoxLayout(frame)
        box.setContentsMargins(20, 14, 20, 14)
        box.setSpacing(8)
        topic = self.data.topic(b.topic)
        q = next((x for x in topic.questions if x.id == b.question), None) if topic else None
        top = QHBoxLayout()
        if q is None:
            top.addWidget(label(t("{key} — no longer in the data", key=b.key), "CardTitle"))
        else:
            col = QVBoxLayout()
            col.setSpacing(2)
            col.addWidget(label(pick(topic.title, lang).upper() if lang != "ar" else pick(topic.title, lang),
                                "CardPath"))
            title = label(pick(q.text, lang), "CardTitle", wrap=True)
            title.setStyleSheet(f"QLabel#CardTitle {{ {content_css(lang, 11.5, bold=True)} }}")
            col.addWidget(title)
            top.addLayout(col, 1)
            go = QPushButton(t("Open"))
            go.setObjectName("Ghost")
            go.clicked.connect(lambda: self.open_question.emit(b.topic, b.question))
            top.addWidget(go, 0, Qt.AlignmentFlag.AlignTop)
        drop = QPushButton(t("Remove"))
        drop.setObjectName("Ghost")
        drop.clicked.connect(lambda: self._safely(bookmarks.remove, b.topic, b.question))
        top.addWidget(drop, 0, Qt.AlignmentFlag.AlignTop)
        box.addLayout(top)
        if q is not None:
            answers = QHBoxLayout()
            answers.setSpacing(14)
            index = {a.id: i for i, a in enumerate(q.answers)}
            for s in SCHOOL_IDS:
                p = q.positions[s]
                cell = QHBoxLayout()
                cell.setSpacing(6)
                cell.addWidget(label(pick(self.data.school(s)["name"], lang), "Hint"))
                cell.addWidget(badge(pick(q.answer(p.answer).label, lang), index[p.answer], lang, 8.5,
                                     ordered=q.ordered))
                answers.addLayout(cell)
            answers.addStretch(1)
            box.addLayout(answers)
        note = QLineEdit(b.note)
        note.setObjectName("Note")
        note.setPlaceholderText(t("Your note…"))
        note.editingFinished.connect(lambda: self._note(b, note.text()))
        box.addWidget(note)
        return frame
