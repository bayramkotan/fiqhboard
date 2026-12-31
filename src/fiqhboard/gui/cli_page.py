"""The command line, inside the window (2026-12-27: "fqb komutlarını GUI'de güzel bir şekilde gösterebilir miyiz?"):
the same catalogue as fiqhboard.com/cli.html — how to install fqb, every command by group with its usage, options and
examples — and a terminal at the top that runs a reading command on this computer, on the data in use, in the
colours fqb prints. Opened from the strip above each page, it starts with the command of the page one came from.

Only commands that read are run here (the comparison, the terms, the evidence, the schools, the scholars, the
sources); the ones that change the copy or the computer, or download a book, have a copy button alone.
"""

from __future__ import annotations

import contextlib
import html
import io
import os
import re
import shlex

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextBrowser, QVBoxLayout

from fiqhboard.core.i18n import t
from fiqhboard.gui.reference_pages import _Page
from fiqhboard.gui.widgets import clear, label

MONO = '"JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace'
RUNNABLE_GROUPS = {"read", "compare", "learn"}
RUNNABLE = {"sources", "scholar", "info", "help"}
# the packages in the order of the install lines: Python, Rust, then JavaScript last
PACKAGES = [("GitHub", "https://github.com/bayramkotan/fiqhboard"), ("fiqhboard.com", "https://fiqhboard.com/cli.html"),
            ("PyPI", "https://pypi.org/project/fiqhboard/"), ("crates.io", "https://crates.io/crates/fiqhboard"),
            ("npm", "https://www.npmjs.com/package/fiqhboard")]
INSTALL = ["pip install fiqhboard", "cargo install fiqhboard", "npm install fiqhboard"]


def _xterm(n: int) -> str:
    """The colour of xterm's 256-colour code n, as fqb's 38;5;N colours are."""
    if n < 16:
        return ["#000000", "#cd3131", "#0dbc79", "#e5e510", "#2472c8", "#bc3fbc", "#11a8cd", "#e5e5e5",
                "#666666", "#f14c4c", "#23d18b", "#f5f543", "#3b8eea", "#d670d6", "#29b8db", "#ffffff"][n]
    if n >= 232:
        v = 8 + (n - 232) * 10
        return f"#{v:02x}{v:02x}{v:02x}"
    n -= 16
    steps = [0, 95, 135, 175, 215, 255]
    return "#" + "".join(f"{steps[c]:02x}" for c in (n // 36, n // 6 % 6, n % 6))


def ansi_html(text: str) -> str:
    """fqb's coloured output as HTML spans (bold, dim and the 256 colours it uses)."""
    out, bold, dim, colour = [], False, False, ""
    for part in re.split(r"(\x1b\[[0-9;]*m)", text):
        m = re.fullmatch(r"\x1b\[([0-9;]*)m", part)
        if not m:
            if part:
                style = (f"color:{colour};" if colour else "") + ("font-weight:600;" if bold else "") \
                        + ("color:#7d8a99;" if dim and not colour else "")
                body = html.escape(part)
                out.append(f'<span style="{style}">{body}</span>' if style else body)
            continue
        codes = [c for c in m.group(1).split(";") if c] or ["0"]
        i = 0
        while i < len(codes):
            c = codes[i]
            if c == "0":
                bold, dim, colour = False, False, ""
            elif c == "1":
                bold = True
            elif c == "2":
                dim = True
            elif c == "38" and i + 2 < len(codes) and codes[i + 1] == "5":
                colour = _xterm(int(codes[i + 2]))
                i += 2
            i += 1
    return "".join(out)


def runnable(command: str, group: str) -> bool:
    words = command.split()
    name = words[1] if len(words) > 1 else ""
    return (group in RUNNABLE_GROUPS or name in RUNNABLE) and not any(w in ("-o", "--output", ">", ">>", "|")
                                                                       for w in words)


def run(command: str, lang: str) -> str:
    """fqb run in this process on the data in use, its output (coloured) as HTML."""
    from fiqhboard import cli
    args = shlex.split(command)[1:]
    if "--lang" not in args and args and args[0] != "help":
        args += ["--lang", lang]
    args += ["--color", "always"]
    out = io.StringIO()
    old = os.environ.get("COLUMNS")
    os.environ["COLUMNS"] = "100"
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                cli.main(args)
            except SystemExit:
                pass
    except Exception as error:                     # noqa: BLE001 — shown in the terminal, never a crash
        out.write(f"\n{type(error).__name__}: {error}")
    finally:
        if old is None:
            os.environ.pop("COLUMNS", None)
        else:
            os.environ["COLUMNS"] = old
    text = out.getvalue()
    lines = text.splitlines()
    if len(lines) > 400:
        text = "\n".join(lines[:400]) + f"\n… {len(lines) - 400} more lines — run it in a terminal"
    return ansi_html(text)


def _copy_button(command: str) -> QPushButton:
    b = QPushButton(t("Copy"))
    b.setObjectName("CliCopy")
    b.setCursor(Qt.CursorShape.PointingHandCursor)

    def copy() -> None:
        QGuiApplication.clipboard().setText(command)
        b.setText(t("Copied"))
    b.clicked.connect(copy)
    return b


class CliPage(_Page):
    def title(self) -> tuple[str, str]:
        return t("Command line"), "سطر الأوامر"

    def lead(self) -> str:
        return t("fqb prints what this window shows, from the same core, in a terminal: plain text in a pipe, JSON for "
                 "scripts, colour on a terminal. The commands and their help are in English; --lang chooses the "
                 "language of what they print.")

    def __init__(self, data, lang) -> None:
        self.reference = None
        self.current = "fqb today"
        super().__init__(data, lang)

    def add_controls(self, row: QHBoxLayout) -> None:
        for cmd in INSTALL:
            box = QFrame()
            box.setObjectName("CliLine")
            line = QHBoxLayout(box)
            line.setContentsMargins(12, 3, 4, 3)
            text = QLabel(f'<span style="color:#A47E24">$</span> {html.escape(cmd)}')
            text.setObjectName("CliLineText")
            line.addWidget(text)
            line.addWidget(_copy_button(cmd))
            row.addWidget(box)

    # ---------------------------------------------------------------- the terminal and the catalogue
    def set_command(self, command: str) -> None:
        """Opened from a page: its command in the terminal, run when it only reads."""
        self.current = command or "fqb today"
        self._show_terminal()

    def _show_terminal(self) -> None:
        if not hasattr(self, "term"):
            return
        word = (self.current.split() + ["", ""])[1]
        group = next((r["group"] for r in self._reference() if word == r["name"] or word in r["aliases"]), "")
        prompt = f'<span style="color:#D6B25E;font-weight:600">$</span> <span style="color:#F1F4F8">{html.escape(self.current)}</span>'
        if runnable(self.current, group):
            body = run(self.current, self.lang)
        else:
            body = f'<span style="color:#7d8a99">{html.escape(t("Copy it and run it in a terminal: it changes this copy or the computer, or downloads a book."))}</span>'
        self.term.setHtml(f'<pre style="font-family:{MONO};font-size:10pt;color:#C9D3DE;margin:0">{prompt}\n{body}</pre>')
        self.term_title.setText(self.current)
        self.term_copy.setText(t("Copy"))

    def _reference(self) -> list[dict]:
        if self.reference is None:
            from fiqhboard import cli
            self.reference = cli.reference()
        return self.reference

    def render(self) -> None:
        clear(self.list)
        packages = QHBoxLayout()                      # where fqb comes from, each opening its page in the browser
        packages.setSpacing(6)
        for name, url in PACKAGES:
            b = QPushButton(name)
            b.setObjectName("CliPackage")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(t("Every command of fqb, on fiqhboard.com") if name == "fiqhboard.com" else url)
            b.clicked.connect(lambda _=False, u=url: QDesktopServices.openUrl(QUrl(u)))
            packages.addWidget(b)
        packages.addStretch(1)
        self.list.addLayout(packages)
        self.list.addSpacing(6)
        # the terminal
        term = QFrame()
        term.setObjectName("CliTerm")
        tl = QVBoxLayout(term)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(0)
        bar = QFrame()
        bar.setObjectName("CliTermBar")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(12, 6, 8, 6)
        for colour in ("#D6B25E", "#3A4A5E", "#3A4A5E"):
            dot = QLabel("●")
            dot.setStyleSheet(f"color:{colour}; background: transparent; font-size: 9pt;")
            bl.addWidget(dot)
        self.term_title = QLabel()
        self.term_title.setObjectName("CliTermTitle")
        bl.addSpacing(6)
        bl.addWidget(self.term_title, 1)
        self.term_copy = QPushButton(t("Copy"))
        self.term_copy.setObjectName("CliTermCopy")
        self.term_copy.setCursor(Qt.CursorShape.PointingHandCursor)
        self.term_copy.clicked.connect(lambda: (QGuiApplication.clipboard().setText(self.current), self.term_copy.setText(t("Copied"))))
        bl.addWidget(self.term_copy)
        tl.addWidget(bar)
        self.term = QTextBrowser()
        self.term.setObjectName("CliTermBody")
        self.term.setOpenLinks(False)
        self.term.setMinimumHeight(260)
        self.term.setMaximumHeight(420)
        self.term.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        tl.addWidget(self.term)
        self.list.addWidget(term)
        self._show_terminal()

        self.filter = QLineEdit()
        self.filter.setObjectName("Note")
        self.filter.setPlaceholderText(t("Filter the commands"))
        self.filter.setClearButtonEnabled(True)
        self.filter.textChanged.connect(self._filter)
        self.list.addSpacing(8)
        self.list.addWidget(self.filter)
        self.cards: list[tuple[QFrame, str]] = []
        self.heads: list[tuple[QLabel, list]] = []
        from fiqhboard.cli import GROUPS
        for group, title in GROUPS.items():
            head = label(title, "CliGroup")
            self.list.addWidget(head)
            members = []
            for r in (r for r in self._reference() if r["group"] == group):
                card = self._card(r)
                self.list.addWidget(card)
                hay = " ".join([r["name"], *r["aliases"], r["summary"], r["description"],
                                *(e["command"] + " " + e["shows"] for e in r["examples"])]).lower()
                self.cards.append((card, hay))
                members.append(card)
            self.heads.append((head, members))
        self.none = label(t("No command matches."), "Hint")
        self.none.hide()
        self.list.addWidget(self.none)

    def _card(self, r: dict) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        card.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(6)
        top = QHBoxLayout()
        name = QLabel(f"fqb {r['name']}" + (f'  <span style="font-weight:400">· {" · ".join(r["aliases"])}</span>' if r["aliases"] else ""))
        name.setObjectName("CliName")
        top.addWidget(name)
        top.addSpacing(10)
        top.addWidget(label(r["summary"], "Hint"), 1)
        lay.addLayout(top)
        if r["description"] and r["description"] != r["summary"]:
            lay.addWidget(label(r["description"], "DrawerBody", wrap=True))
        usage = QLabel(html.escape(r["usage"]))
        usage.setObjectName("CliUsage")
        usage.setWordWrap(True)
        usage.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(usage)
        for e in r["examples"]:
            row = QHBoxLayout()
            row.setSpacing(8)
            cmd = QLabel(f'<span style="color:#A47E24">$</span> {html.escape(e["command"])}')
            cmd.setObjectName("CliExample")
            cmd.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            row.addWidget(cmd)
            row.addWidget(label(e["shows"], "Hint"), 1)
            if runnable(e["command"], r["group"]):
                go = QPushButton(t("Run"))
                go.setObjectName("CliRun")
                go.setCursor(Qt.CursorShape.PointingHandCursor)
                go.clicked.connect(lambda _=False, c=e["command"]: self._run(c))
                row.addWidget(go)
            row.addWidget(_copy_button(e["command"]))
            lay.addLayout(row)
        return card

    def _run(self, command: str) -> None:
        self.current = command
        self._show_terminal()
        self.scroll.verticalScrollBar().setValue(0)

    def _filter(self, text: str) -> None:
        words = text.lower().split()
        shown = 0
        for card, hay in self.cards:
            on = all(w in hay for w in words)
            card.setVisible(on)
            shown += on
        for head, members in self.heads:
            head.setVisible(any(not m.isHidden() for m in members))
        self.none.setVisible(shown == 0)
