"""The terminal's way to what the window shows (2026-12-27: "fiqhboard desktop'ta CLI'ı bir şekilde belirtmemiz lazım
… bunun komutu bu şekilde, ufak bir yerde şirince"; 0.0.20: "ikisi birden" — at the head of every page, and a page of
its own): a slim strip above each page, ``$ fqb …``, that follows the page — the topic and question open, the diagram
and school, the scholar, the book's page, the search. A click on it, or Copy, copies the command; All commands opens
the Command line page (cli_page.py), which starts with this command in its terminal.

command_for() is the whole mapping and knows nothing of Qt: it reads the state the window keeps and the few
attributes each page has, so the chip never makes a page or changes one.
"""

from __future__ import annotations

import shlex

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton

from fiqhboard.core.i18n import t

def _q(word: str) -> str:
    """A word as a shell takes it: quoted only when it has to be (spaces, Arabic stays as it is otherwise)."""
    return shlex.quote(word) if any(c in word for c in " \t'\"$`\\|&;<>()*?![]{}#~") else word


def command_for(state: tuple, pages: dict) -> str:
    """The fqb command that prints what the window shows for this state; pages are the ones made so far."""
    kind = state[0] if state else "home"
    if kind == "cli":
        return "fqb help"
    page = pages.get({"topic": "topics", "search": "search"}.get(kind, kind))
    if kind == "topic":
        topic, question = (state[1] if len(state) > 1 else ""), (state[2] if len(state) > 2 else "")
        if not topic:
            return "fqb topics"
        pair = getattr(page, "pair", None)
        if question:
            schools = "".join(f" --school {s}" for s in pair) if pair else ""
            return f"fqb topic {topic} {question}{schools}"
        flt = getattr(page, "filter", "all")
        if pair:                              # two schools side by side: where they part (or meet) in this topic
            return f"fqb compare {pair[0]} {pair[1]} --topic {topic}" + (" --same" if flt == "agree" else "")
        return f"fqb topic {topic}" + (" --differ" if flt == "differ" else "")
    if kind == "glossary":
        return f"fqb term {_q(state[1])}" if len(state) > 1 and state[1] else "fqb term"
    if kind == "search":
        return f"fqb search {_q(state[1])}" if len(state) > 1 and state[1] else "fqb search"
    if kind == "bookmarks":
        return "fqb bookmark"
    if kind == "sources":
        return "fqb sources"
    if kind == "diagrams":
        d = getattr(page, "diagram", None)
        if d is None:
            return "fqb diagram"
        school = getattr(page, "school", "all")
        return f"fqb diagram {d.id}" + (f" --school {school}" if school and school != "all" else "")
    if kind == "schools":
        return "fqb schools --usul" if getattr(page, "section", "") == "usul" else "fqb schools"
    if kind == "scholars":
        pid = getattr(page, "selected", None)
        return f"fqb scholar {pid}" if isinstance(pid, str) and pid else "fqb scholar"
    if kind == "books":
        book = getattr(page, "book", None)
        if book is None or not getattr(book, "pages", None):
            return "fqb book"
        index = max(0, min(int(getattr(page, "index", 0) or 0), len(book.pages) - 1))
        vol, num = book.pages[index][0], book.pages[index][1]
        return f"fqb book {book.id} {vol}/{num}"
    return "fqb today"


class CliHint(QFrame):
    """The strip above each page: ``$ fqb …`` (a click copies it), Copy, and All commands."""

    copied = Signal(str)
    open_all = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("CliStrip")
        self.command = ""
        row = QHBoxLayout(self)
        row.setContentsMargins(40, 7, 40, 7)
        row.setSpacing(8)
        self.pill = QFrame()
        self.pill.setObjectName("CliHint")
        self.pill.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pill.mousePressEvent = self._pill_clicked
        pill = QHBoxLayout(self.pill)
        pill.setContentsMargins(10, 2, 12, 2)
        pill.setSpacing(6)
        self.prompt = QLabel("$")
        self.prompt.setObjectName("CliPrompt")
        self.text = QLabel()
        self.text.setObjectName("CliText")
        pill.addWidget(self.prompt)
        pill.addWidget(self.text)
        self.copy = QPushButton()
        self.more = QPushButton()
        for b in (self.copy, self.more):
            b.setObjectName("CliStripButton")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy.clicked.connect(self._copy)
        self.more.clicked.connect(self.open_all.emit)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)       # a command reads left to right in every language
        row.addWidget(self.pill)
        row.addWidget(self.copy)
        row.addStretch(1)
        row.addWidget(self.more)
        self.retranslate()

    def retranslate(self) -> None:
        self.pill.setToolTip(t("The same in the terminal — click to copy"))
        self.copy.setText(t("Copy"))
        self.more.setText(t("All commands"))
        self.more.setToolTip(t("Command line"))

    def set_command(self, command: str) -> None:
        self.setVisible(command != "fqb help")             # the Command line page has its own terminal
        if command == self.command:
            return
        self.command = command
        shown = command if len(command) <= 90 else command[:89] + "…"
        self.text.setText(shown)
        self.text.ensurePolished()
        self.text.setMinimumWidth(self.text.fontMetrics().horizontalAdvance(shown) + 4)
        self.copy.setText(t("Copy"))

    def _copy(self) -> None:
        if self.command:
            QGuiApplication.clipboard().setText(self.command)
            self.copy.setText(t("Copied"))
            self.copied.emit(self.command)

    def _pill_clicked(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._copy()
