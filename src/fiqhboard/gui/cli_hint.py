"""The terminal's way to what the window shows (2026-12-27: "fiqhboard desktop'ta CLI'ı bir şekilde belirtmemiz lazım
… bunun komutu bu şekilde, ufak bir yerde şirince"): a small chip at the right of the status bar, ``$ fqb …``, that
follows the page — the topic and question open, the diagram and school, the scholar, the book's page, the search.
A click copies the command; the ? beside it opens every command on fiqhboard.com/cli.html.

command_for() is the whole mapping and knows nothing of Qt: it reads the state the window keeps and the few
attributes each page has, so the chip never makes a page or changes one.
"""

from __future__ import annotations

import shlex

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QToolButton

from fiqhboard.core.i18n import t

CLI_PAGE = "https://fiqhboard.com/cli.html"


def _q(word: str) -> str:
    """A word as a shell takes it: quoted only when it has to be (spaces, Arabic stays as it is otherwise)."""
    return shlex.quote(word) if any(c in word for c in " \t'\"$`\\|&;<>()*?![]{}#~") else word


def command_for(state: tuple, pages: dict) -> str:
    """The fqb command that prints what the window shows for this state; pages are the ones made so far."""
    kind = state[0] if state else "home"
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
    """``$ fqb …`` with a copy on click, and a ? to the full list of commands."""

    copied = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("CliHint")
        self.command = ""
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 1, 3, 1)
        row.setSpacing(2)
        self.prompt = QLabel("$")
        self.prompt.setObjectName("CliPrompt")
        self.text = QLabel()
        self.text.setObjectName("CliText")
        self.text.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        self.more = QToolButton()
        self.more.setObjectName("CliMore")
        self.more.setText("?")
        self.more.setCursor(Qt.CursorShape.PointingHandCursor)
        self.more.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(CLI_PAGE)))
        row.addWidget(self.prompt)
        row.addWidget(self.text)
        row.addWidget(self.more)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.retranslate()

    def retranslate(self) -> None:
        self.setToolTip(t("The same in the terminal — click to copy"))
        self.more.setToolTip(t("Every command of fqb, on fiqhboard.com"))

    def set_command(self, command: str) -> None:
        if command == self.command:
            return
        self.command = command
        shown = command if len(command) <= 60 else command[:59] + "…"
        self.text.setText(shown)
        self.text.ensurePolished()
        self.text.setMinimumWidth(self.text.fontMetrics().horizontalAdvance(shown) + 4)
        self.updateGeometry()

    def mousePressEvent(self, event) -> None:  # noqa: N802 — Qt's name
        if event.button() == Qt.MouseButton.LeftButton and self.command:
            QGuiApplication.clipboard().setText(self.command)
            self.copied.emit(self.command)
        super().mousePressEvent(event)
