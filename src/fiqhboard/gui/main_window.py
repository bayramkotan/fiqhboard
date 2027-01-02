"""The main window, laid out as isnady's: the sidebar (pages, the topic tree, back and forward, the interface and
content languages), a search field across the top, the pages, and the menus.

Pages: Home · Topics (the matrix and its drawer) · Diagrams · Schools · Glossary · Sources · Saved · Search results.
History: every page and row visited, Alt+← and Alt+→ (the arrows in the sidebar).
"""

import os

from PySide6.QtCore import QSize, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QActionGroup, QDesktopServices, QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from fiqhboard import APP_NAME, __version__, config
from fiqhboard.core import bookmarks, i18n, stats, sync
from fiqhboard.core import data as core_data
from fiqhboard.core.data import pick
from fiqhboard.core.i18n import N_, t
from fiqhboard.gui import theme
from fiqhboard.gui.bookmarks_page import BookmarksPage
from fiqhboard.gui.cli_hint import CliHint, command_for
from fiqhboard.gui.cli_page import CliPage
from fiqhboard.gui.books_page import BooksPage
from fiqhboard.gui.diagram_page import DiagramPage
from fiqhboard.gui.home_page import HomePage
from fiqhboard.gui.reference_pages import GlossaryPage, SourcesPage
from fiqhboard.gui.scholars_page import ScholarsPage
from fiqhboard.gui.schools_page import SchoolsPage
from fiqhboard.gui.search_page import SearchPage
from fiqhboard.gui.topic_page import TopicPage
from fiqhboard.gui.about import FAMILY, AboutDialog, family_icon
from fiqhboard.gui.widgets import arabic, label

HOME = "https://github.com/bayramkotan/fiqhboard"
PAGES = [("home", "🏠", N_("Home")), ("topics", "⚖️", N_("Compare")), ("diagrams", "🌳", N_("Diagrams")),
         ("schools", "🕌", N_("Schools")), ("scholars", "🕸️", N_("Scholars")), ("glossary", "📖", N_("Glossary")), ("sources", "📚", N_("Sources")),
         ("books", "📜", N_("Books")), ("cli", "⌨️", N_("Command line")),
         ("bookmarks", "⭐", N_("Saved"))]
STACK = ["home", "topics", "glossary", "sources", "bookmarks", "search", "diagrams", "schools", "scholars", "books", "cli"]
CONTENT_NAMES = {"en": "English", "tr": "Türkçe", "ar": "العربية"}
THEME_NAMES = {"system": N_("Follow the system"), "light": N_("Lapis"), "dark": N_("Lapis Night"),
               "paper": N_("Paper"), "slate": N_("Slate"), "emerald": N_("Emerald"), "midnight": N_("Midnight"),
               "contrast": N_("High Contrast"), "sand": N_("Sand"), "rose": N_("Rose"), "ocean": N_("Ocean"),
               "olive": N_("Olive"), "coffee": N_("Coffee"), "ink": N_("Ink")}


def apply_interface_language(app: QApplication) -> str:
    code = config.ui_language()
    i18n.set_language(code)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft if i18n.rtl(code) else Qt.LayoutDirection.LeftToRight)
    return code


class DataSync(QThread):
    """core.sync.update() off the window's thread: the data from fiqhboard-data, downloaded into the data folder."""

    finished_with = Signal(object)

    def __init__(self, parent, force: bool = False) -> None:
        super().__init__(parent)
        self.force = force

    def run(self) -> None:
        try:
            result = sync.update(force=self.force)
        except Exception as error:      # noqa: BLE001 — a failed download must never take the window down
            result = sync.Result("error", message=str(error))
        self.finished_with.emit(result)


class ShortcutMaker(QThread):
    """core.shortcut.create() off the window's thread: on Windows it runs PowerShell, which takes a second or more
    to start, and the window must not freeze meanwhile."""

    finished_with = Signal(object)

    def run(self) -> None:
        from fiqhboard.core import shortcut

        try:
            result = shortcut.create()
        except OSError as error:
            result = error
        self.finished_with.emit(result)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1440, 900)
        self._restore_geometry()
        self.data = core_data.load()
        self.lang = config.get("content.language")
        self.history: list[tuple] = []
        self.position = -1
        self.state: tuple = ("home",)
        self._restoring = False
        self._redraw = QTimer(self, singleShot=True, interval=180)
        self._redraw.timeout.connect(self.retheme)
        self._build_menus()
        self._build()
        self.navigate(self._start_state())
        for keys, slot in ((QKeySequence("Ctrl+K"), self.focus_search), (QKeySequence.StandardKey.Find, self.focus_search),
                           (QKeySequence("Alt+Left"), self.back), (QKeySequence("Alt+Right"), self.forward),
                           (QKeySequence("Ctrl+D"), lambda: self.topics.toggle_star())):
            QShortcut(keys, self, activated=slot)
        hints = QGuiApplication.styleHints()
        if hasattr(hints, "colorSchemeChanged"):
            hints.colorSchemeChanged.connect(lambda _s: theme.theme_mode() == "system" and self.retheme())

    # ---------------------------------------------------------------- the window's place and size
    def _restore_geometry(self) -> None:
        """Where and as large as the window was closed (Preferences → Window: "Open where it was closed")."""
        saved = config.get("window.geometry") if config.get("window.remember") else ""
        if saved:
            from PySide6.QtCore import QByteArray

            self.restoreGeometry(QByteArray.fromBase64(saved.encode("ascii")))

    def show_as_chosen(self) -> None:
        """Show the window maximized when the reader asked for it (Preferences → Window), as it was otherwise."""
        if config.get("window.maximized"):
            self.showMaximized()
        else:
            self.show()

    def closeEvent(self, event) -> None:      # noqa: N802 — Qt's name
        if config.get("window.remember"):
            try:
                config.set("window.geometry", bytes(self.saveGeometry().toBase64()).decode("ascii"))
            except (config.ConfigError, config.StoreError):
                pass
        super().closeEvent(event)

    # ---------------------------------------------------------------- layout
    def _build(self) -> None:
        root = QWidget()
        row = QHBoxLayout(root)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addWidget(self._sidebar())

        right = QWidget()
        rbox = QVBoxLayout(right)
        rbox.setContentsMargins(0, 0, 0, 0)
        rbox.setSpacing(0)
        rbox.addWidget(self._top_bar())
        # the terminal's way to the page shown (cli_hint.py), at the head of every page; it follows navigation and,
        # for the pages that change inside themselves (the diagram's school, the scholar chosen, the book's page),
        # a light look twice a second while the window is active
        self.cli_hint = CliHint()
        self.cli_hint.copied.connect(lambda cmd: self.statusBar().showMessage(t("Copied: {command}", command=cmd), 4000))
        self.cli_hint.open_all.connect(lambda: self.navigate(("cli",)))
        rbox.addWidget(self.cli_hint)
        if hasattr(self, "_cli_timer"):
            self._cli_timer.stop()
        self._cli_timer = QTimer(self, interval=500)
        self._cli_timer.timeout.connect(self._update_cli_hint)
        self._cli_timer.start()
        self.stack = QStackedWidget()
        # Each page is made the first time it is shown, not all at start: making all nine took most of the start
        # (the scholars' graph, the diagrams, every source's citations), and on Windows that was seconds.
        self._pages: dict[str, QWidget] = {}
        for _key in STACK:
            self.stack.addWidget(QWidget())
        rbox.addWidget(self.stack, 1)
        row.addWidget(right, 1)
        self.setCentralWidget(root)
        if config.get("data.folder"):
            self.statusBar().showMessage(t("Reading the data in {folder}", folder=self.data.folder))
            return
        if not os.environ.get("FIQHBOARD_NO_SYNC") and config.get("data.auto_update") and sync.due():
            QTimer.singleShot(1500, self.sync_data)      # once a day, as in isnady: the newest data, quietly
        totals = stats.totals(self.data)
        self.statusBar().showMessage(t("{n} questions in {topics} topics · {checked} of {positions} positions "
                                       "checked against the text", n=totals["questions"], topics=totals["topics"],
                                       checked=totals["checked"], positions=totals["positions"]))

    def _page(self, key: str) -> QWidget:
        """The page for a STACK key, made on first use and put in its place in the stack."""
        page = self._pages.get(key)
        if page is not None:
            return page
        make = {"home": HomePage, "topics": TopicPage, "glossary": GlossaryPage, "sources": SourcesPage,
                "bookmarks": BookmarksPage, "search": SearchPage, "diagrams": DiagramPage, "schools": SchoolsPage,
                "scholars": ScholarsPage, "books": BooksPage, "cli": CliPage}[key]
        page = make(self.data, self.lang)
        self._pages[key] = page
        if key == "home":
            page.open_topic.connect(lambda tid: self.navigate(("topic", tid, "")))
            page.open_question.connect(lambda a, b: self.navigate(("topic", a, b)))
            page.search_requested.connect(self.run_search)
        elif key == "topics":
            page.selection_changed.connect(self._row_selected)
            page.open_term.connect(lambda term: self.navigate(("glossary", term)))
            page.bookmarks_changed.connect(self._bookmarks_changed)
            page.open_book.connect(lambda w, v, p, q: self.navigate(("books", w, v or 0, p or 0, q or "")))
        elif key in ("sources", "bookmarks"):
            page.open_question.connect(lambda a, b: self.navigate(("topic", a, b)))
            if key == "sources":
                page.open_book.connect(lambda w, v, p, q: self.navigate(("books", w, v or 0, p or 0, q or "")))
            if key == "bookmarks":
                page.changed.connect(self._bookmarks_changed)
        elif key in ("glossary", "schools"):
            page.open_term.connect(lambda term: self.navigate(("glossary", term)))
        elif key == "search":
            page.open_hit.connect(self._open_hit)
        if key == "scholars":
            page.open_book.connect(lambda w, v, p, q: self.navigate(("books", w, v or 0, p or 0, q or "")))
        index = STACK.index(key)
        current = self.stack.currentIndex()
        placeholder = self.stack.widget(index)
        self.stack.insertWidget(index, page)
        self.stack.removeWidget(placeholder)
        placeholder.deleteLater()
        if current == index:
            self.stack.setCurrentIndex(index)
        return page

    home = property(lambda self: self._page("home"))
    topics = property(lambda self: self._page("topics"))
    glossary = property(lambda self: self._page("glossary"))
    sources = property(lambda self: self._page("sources"))
    saved = property(lambda self: self._page("bookmarks"))
    results = property(lambda self: self._page("search"))
    diagrams = property(lambda self: self._page("diagrams"))
    schools = property(lambda self: self._page("schools"))
    scholars = property(lambda self: self._page("scholars"))
    books = property(lambda self: self._page("books"))
    cli_page = property(lambda self: self._page("cli"))

    def _top_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("TopBar")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(28, 14, 28, 14)
        lay.setSpacing(10)
        self.search_field = QLineEdit()
        self.search_field.setObjectName("SearchField")
        self.search_field.setClearButtonEnabled(True)
        self.search_field.setPlaceholderText(t("Search questions, terms, evidence and books — in English, Turkish or "
                                               "Arabic   (Ctrl+K)"))
        self.search_field.returnPressed.connect(lambda: self.run_search(self.search_field.text()))
        lay.addWidget(self.search_field, 1)
        go = QPushButton(t("Search"))
        go.setObjectName("Primary")
        go.setCursor(Qt.CursorShape.PointingHandCursor)
        go.clicked.connect(lambda: self.run_search(self.search_field.text()))
        lay.addWidget(go)
        lay.addSpacing(8)
        # The interface and content languages sit here, always in sight: at the foot of the sidebar they fell
        # off small screens and their lists opened on the dark sidebar.
        for title, items, current, slot, name in (
                (t("Interface"), [(c, own) for c, (own, _e, _r) in i18n.LANGUAGES.items()],
                 config.get("view.ui_language"), self.set_ui_language, "UiCombo"),
                (t("Content"), list(CONTENT_NAMES.items()), self.lang, self.set_language, "ContentCombo")):
            combo = QComboBox()
            combo.setObjectName("TopCombo")
            combo.setAccessibleName(title)
            combo.setToolTip(title)
            combo.setCursor(Qt.CursorShape.PointingHandCursor)
            combo.setMaxVisibleItems(20)
            if name == "UiCombo":
                combo.addItem(f"🌐  {t('System')}", "system")
            for code, own in items:
                combo.addItem(("🌐  " if name == "UiCombo" else f"{title}:  ") + own, code)
            combo.setCurrentIndex(max(0, combo.findData(current)))
            combo.currentIndexChanged.connect(lambda _i, c=combo, sl=slot: sl(c.currentData()))
            setattr(self, name.replace("Combo", "_combo").lower(), combo)
            lay.addWidget(combo)
        return bar

    def _sidebar(self) -> QFrame:
        side = QFrame()
        side.setObjectName("Sidebar")
        side.setFixedWidth(290)
        box = QVBoxLayout(side)
        box.setContentsMargins(0, 18, 0, 12)
        box.setSpacing(6)

        mark = QVBoxLayout()
        mark.setContentsMargins(26, 0, 22, 4)
        mark.setSpacing(0)
        word = label(APP_NAME, "Wordmark")
        word.setStyleSheet(f"QLabel#Wordmark {{ font-family: '{theme.ARABIC_FAMILY}'; font-size: 25pt; "
                           f"font-weight: 700; color: {theme.current().sidebar_ink}; }}")
        head = QHBoxLayout()
        head.setSpacing(6)
        head.addWidget(word)
        head.addStretch(1)
        mark.addLayout(head)
        sub = arabic("الفقه المقارن", 15, color=theme.current().gold)
        sub.setAlignment(Qt.AlignmentFlag.AlignLeading)
        mark.addWidget(sub)
        box.addLayout(mark)

        arrows = head          # back and forward beside the name: the topics get the height
        rtl = i18n.rtl()
        self.back_button = QPushButton("▶" if rtl else "◀")
        self.forward_button = QPushButton("◀" if rtl else "▶")
        for b, tip, slot in ((self.back_button, t("Back (Alt+←)"), self.back),
                             (self.forward_button, t("Forward (Alt+→)"), self.forward)):
            b.setObjectName("NavArrow")
            b.setToolTip(tip)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(slot)
            arrows.addWidget(b)

        # The pages in two columns: one long column pushed the topics, the heart of the app, to the bottom.
        self.nav = QListWidget()
        self.nav.setObjectName("Nav")
        self.nav.setFlow(QListWidget.Flow.LeftToRight)
        self.nav.setWrapping(True)
        self.nav.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.nav.setMovement(QListWidget.Movement.Static)
        self.nav.setUniformItemSizes(True)
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        rows = (len(PAGES) + 1) // 2
        self.nav.setFixedHeight(rows * 38 + 8)
        self.nav.setCursor(Qt.CursorShape.PointingHandCursor)
        for key, sign, text in PAGES:
            item = QListWidgetItem(f"{sign}  {t(text)}")
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setToolTip(t(text))
            item.setSizeHint(QSize(127, 36))
            self.nav.addItem(item)
        self.nav.itemClicked.connect(self._nav_clicked)
        box.addWidget(self.nav)
        self._update_saved_count()

        box.addSpacing(10)
        box.addWidget(label(t("TOPICS"), "SidebarHeading"))
        self.tree_filter = QLineEdit()
        self.tree_filter.setObjectName("TreeFilter")
        self.tree_filter.setPlaceholderText(t("Filter topics…"))
        self.tree_filter.setClearButtonEnabled(True)
        self.tree_filter.textChanged.connect(self._filter_tree)
        box.addWidget(self.tree_filter)
        self.tree = QTreeWidget()
        self.tree.setObjectName("Topics")
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(12)
        self.tree.setRootIsDecorated(False)
        self.tree.setCursor(Qt.CursorShape.PointingHandCursor)
        self.tree.setStyleSheet("QTreeWidget#Topics { margin-left: 18px; margin-right: 12px; }")
        # One branch per book (Purity, Prayer, …), closed but for the one being read: with ninety topics an open
        # tree was a long scroll. The topic's own sub-heading goes before its title.
        books: dict[str, QTreeWidgetItem] = {}
        for topic in self.data.topics:
            path = pick(topic.path, self.lang) or [""]
            parent = books.get(path[0])
            if parent is None:
                parent = QTreeWidgetItem([path[0]])
                parent.setFlags(Qt.ItemFlag.ItemIsEnabled)
                parent.setData(0, Qt.ItemDataRole.UserRole + 1, path[0])
                bold = parent.font(0)
                bold.setBold(True)
                parent.setFont(0, bold)
                self.tree.addTopLevelItem(parent)
                books[path[0]] = parent
            title = pick(topic.title, self.lang)
            child = QTreeWidgetItem([title])
            child.setToolTip(0, " › ".join(path) + "\n" + title)
            child.setData(0, Qt.ItemDataRole.UserRole, topic.id)
            haystack = " ".join([title, pick(topic.title, "ar"), pick(topic.title, "en"), " ".join(path),
                                 " ".join(pick(q.text, self.lang) for q in topic.questions)])
            child.setData(0, Qt.ItemDataRole.UserRole + 2, haystack.casefold())
            parent.addChild(child)
        self._label_books()
        self.tree.itemClicked.connect(self._topic_clicked)
        self.tree.itemExpanded.connect(lambda _i: self._label_books())
        self.tree.itemCollapsed.connect(lambda _i: self._label_books())
        box.addWidget(self.tree, 1)

        foot = label(t("{n} questions · version {v}", n=sum(len(tp.questions) for tp in self.data.topics),
                       v=__version__), "SidebarFooter")
        foot.setContentsMargins(26, 4, 16, 0)
        box.addWidget(foot)
        return side

    def _update_saved_count(self) -> None:
        n = len(bookmarks.items())
        for i in range(self.nav.count()):
            item = self.nav.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == "bookmarks":
                item.setText(f"⭐  {t('Saved')}" + (f" ({n})" if n else ""))

    def _bookmarks_changed(self) -> None:
        self._update_saved_count()
        if self.state[0] == "bookmarks" and "bookmarks" in self._pages:
            self.saved.render()

    # ---------------------------------------------------------------- navigation
    def navigate(self, state: tuple, push: bool = True) -> None:
        """Show a state: ("home",) ("topic", id, question) ("glossary", term) ("sources",) ("bookmarks",)
        ("search", query) ("books", work, vol, page, quote)."""
        kind = state[0]
        self._restoring = True
        try:
            if kind == "topic":
                self.topics.set_topic(state[1], state[2] or None)
                if not state[2]:
                    self.topics.select(self.topics.selected)
                page = "topics"
            elif kind == "glossary":
                if len(state) > 1 and state[1]:
                    self.glossary.show_term(state[1])
                else:
                    self.glossary.search.setText("")
                page = "glossary"
            elif kind == "search":
                self.search_field.setText(state[1])
                self.results.set_query(state[1])
                page = "search"
            elif kind == "bookmarks":
                self.saved.render()
                page = "bookmarks"
            elif kind == "diagrams":
                page = "diagrams"
            elif kind == "cli":
                if self.state and self.state[0] != "cli":       # its terminal starts with the page one came from
                    self.cli_page.set_command(command_for(self.state, self._pages))
                page = "cli"
            elif kind == "books":
                if len(state) > 1 and state[1]:
                    self.books.open_at(state[1], state[2] or None, state[3] or None, state[4] or None)
                page = "books"
            else:
                page = kind
        finally:
            self._restoring = False
        self._page(page)
        self.stack.setCurrentIndex(STACK.index(page))
        nav_key = "topics" if page == "topics" else page
        for i in range(self.nav.count()):
            self.nav.item(i).setSelected(self.nav.item(i).data(Qt.ItemDataRole.UserRole) == nav_key)
        if self.nav.selectedItems():
            self.nav.setCurrentItem(self.nav.selectedItems()[0])
        else:
            self.nav.clearSelection()
        if kind == "topic":
            state = ("topic", self.topics.topic.id if self.topics.topic else "", self.topics.selected or "")
        self.state = state
        if hasattr(self, "cli_hint"):
            self.cli_hint.set_command(command_for(state, self._pages))
        self._sync_tree()                    # after self.state: it highlights the topic of the state being shown
        if push and (self.position < 0 or self.history[self.position] != state):
            del self.history[self.position + 1:]
            self.history.append(state)
            self.position = len(self.history) - 1
        self._update_arrows()

    def _update_cli_hint(self) -> None:
        if self.isActiveWindow() or not self.cli_hint.command:
            self.cli_hint.set_command(command_for(self.state, self._pages))

    def _start_state(self) -> tuple:
        """Home, or — with view.start = last — the row read last, if it is still in the data."""
        if config.get("view.start") == "last":
            topic, _sep, question = config.get("state.last").partition("/")
            tp = self.data.topic(topic)
            if tp:
                return ("topic", tp.id, question if any(q.id == question for q in tp.questions) else "")
        return ("home",)

    def _row_selected(self, topic: str, question: str) -> None:
        if topic:
            try:
                config.set("state.last", f"{topic}/{question or ''}")
            except config.ConfigError:
                pass
        if self._restoring or self.stack.currentWidget() is not self.topics:
            return
        state = ("topic", topic, question)
        if state == self.state:
            return
        self.state = state
        if self.position >= 0 and self.history[self.position][:2] == state[:2] and \
                not self.history[self.position][2]:
            self.history[self.position] = state            # choosing a row on a topic just opened: one step
        else:
            del self.history[self.position + 1:]
            self.history.append(state)
            self.position = len(self.history) - 1
        self._update_arrows()

    def back(self) -> None:
        if self.position > 0:
            self.position -= 1
            self.navigate(self.history[self.position], push=False)

    def forward(self) -> None:
        if self.position < len(self.history) - 1:
            self.position += 1
            self.navigate(self.history[self.position], push=False)

    def _update_arrows(self) -> None:
        self.back_button.setEnabled(self.position > 0)
        self.forward_button.setEnabled(self.position < len(self.history) - 1)

    def _nav_clicked(self, item: QListWidgetItem) -> None:
        key = item.data(Qt.ItemDataRole.UserRole)
        if key == "topics":
            tp = self.topics.topic
            self.navigate(("topic", tp.id if tp else "", self.topics.selected or ""))
        elif key == "glossary":
            self.navigate(("glossary", ""))
        else:
            self.navigate((key,))

    def _topic_clicked(self, item: QTreeWidgetItem, _col: int) -> None:
        topic_id = item.data(0, Qt.ItemDataRole.UserRole)
        if topic_id:
            self.navigate(("topic", topic_id, ""))
        elif item.childCount():
            item.setExpanded(not item.isExpanded())

    def _label_books(self) -> None:
        """Each book's line: an arrow that says open or closed, the name and how many topics it holds."""
        rtl = i18n.rtl()
        for i in range(self.tree.topLevelItemCount()):
            parent = self.tree.topLevelItem(i)
            shown = sum(not parent.child(j).isHidden() for j in range(parent.childCount()))
            arrow = "▾" if parent.isExpanded() else ("◂" if rtl else "▸")
            parent.setText(0, f"{arrow}  {parent.data(0, Qt.ItemDataRole.UserRole + 1)}  ·  {shown}")

    def _filter_tree(self, text: str) -> None:
        """Keep the topics whose title, path or questions hold the words typed; open every book that has one."""
        words = text.casefold().split()
        for i in range(self.tree.topLevelItemCount()):
            parent = self.tree.topLevelItem(i)
            any_shown = False
            for j in range(parent.childCount()):
                child = parent.child(j)
                hay = child.data(0, Qt.ItemDataRole.UserRole + 2) or ""
                show = all(w in hay for w in words)
                child.setHidden(not show)
                any_shown |= show
            parent.setHidden(not any_shown)
            parent.setExpanded(bool(words) and any_shown)
        if not words:
            self._sync_tree()
        self._label_books()

    def _sync_tree(self) -> None:
        tp = self._pages.get("topics")
        current = tp.topic.id if tp is not None and tp.topic and self.state[0] == "topic" else None
        for i in range(self.tree.topLevelItemCount()):
            parent = self.tree.topLevelItem(i)
            for j in range(parent.childCount()):
                child = parent.child(j)
                here = (child.data(0, Qt.ItemDataRole.UserRole) == current
                        and tp is not None and self.stack.currentWidget() is tp)
                child.setSelected(here)
                if here and not parent.isExpanded():
                    parent.setExpanded(True)
                    self.tree.scrollToItem(child)

    def show_page(self, key: str) -> None:
        """Kept for tools/make_screenshots.py: the page by its key."""
        if key == "topics":
            tp = self.topics.topic
            self.navigate(("topic", tp.id if tp else "", self.topics.selected or ""))
        elif key == "glossary":
            self.navigate(("glossary", ""))
        else:
            self.navigate((key,))

    def focus_search(self) -> None:
        self.search_field.setFocus()
        self.search_field.selectAll()

    def run_search(self, query: str) -> None:
        if query.strip():
            self.navigate(("search", query.strip()))

    def _open_hit(self, hit) -> None:
        if hit.kind == "question":
            self.navigate(("topic", hit.topic, hit.question))
        elif hit.kind == "topic":
            self.navigate(("topic", hit.id, ""))
        elif hit.kind == "term":
            self.navigate(("glossary", hit.id))
        elif hit.kind == "work":
            self.navigate(("sources",))
        elif hit.kind == "evidence":
            for tp in self.data.topics:
                for q in tp.questions:
                    if hit.id in q.evidence:
                        self.navigate(("topic", tp.id, q.id))
                        return

    # ---------------------------------------------------------------- menus
    def _build_menus(self) -> None:
        bar = self.menuBar()
        bar.clear()
        file_menu = bar.addMenu(t("&File"))
        for text, fmt in ((t("Export the topic as PDF…"), "pdf"), (t("Export the topic as Markdown…"), "md"),
                          (t("Export the topic as HTML…"), "html")):
            action = QAction(text, self)
            action.triggered.connect(lambda _=False, f=fmt: self.topics.export(f))
            file_menu.addAction(action)
        png = QAction(t("Export the topic as an image (PNG)…"), self)
        png.triggered.connect(lambda: self.topics.export("png"))
        file_menu.addAction(png)
        file_menu.addSeparator()
        folder = QAction(t("Open a data folder…"), self)
        folder.setToolTip(t("Read the comparison from another folder — a clone of fiqhboard-data, say"))
        folder.triggered.connect(self.choose_data_folder)
        file_menu.addAction(folder)
        bundled = QAction(t("Use the bundled data"), self)
        bundled.triggered.connect(lambda: self.use_data_folder(""))
        bundled.setEnabled(bool(config.get("data.folder")))
        file_menu.addAction(bundled)
        update_data = QAction(t("Download the newest data"), self)
        update_data.setToolTip(t("Bring the data up to date from fiqhboard-data (kotan-tech on GitHub, or fiqhboard.com)"))
        update_data.triggered.connect(lambda: self.sync_data(manual=True))
        file_menu.addAction(update_data)
        file_menu.addSeparator()
        shortcut_action = QAction(t("Create desktop shortcut…"), self)
        shortcut_action.setToolTip(t("Put fiqhboard on the desktop and in the applications menu, with its icon"))
        shortcut_action.triggered.connect(self.create_shortcut)
        file_menu.addAction(shortcut_action)
        file_menu.addSeparator()
        quit_action = QAction(t("&Quit"), self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        edit = bar.addMenu(t("&Edit"))
        find = QAction(t("Search…"), self)
        find.setShortcut(QKeySequence("Ctrl+K"))
        find.triggered.connect(self.focus_search)
        edit.addAction(find)
        save = QAction(t("Save the selected question"), self)
        save.setShortcut(QKeySequence("Ctrl+D"))
        save.triggered.connect(lambda: self.topics.toggle_star())
        edit.addAction(save)
        edit.addSeparator()
        prefs = QAction(t("Preferences…"), self)
        prefs.setShortcut(QKeySequence("Ctrl+,"))
        prefs.setMenuRole(QAction.MenuRole.PreferencesRole)
        prefs.triggered.connect(lambda: self.preferences())
        edit.addAction(prefs)

        view = bar.addMenu(t("&View"))
        go = view.addMenu(t("&Go to"))
        for i, (key, _sign, text) in enumerate(PAGES, start=1):     # Ctrl+1 … Ctrl+8
            action = QAction(t(text), self)
            action.setShortcut(QKeySequence(f"Ctrl+{i}"))
            action.triggered.connect(lambda _=False, k=key: self.show_page(k))
            go.addAction(action)
        go.addSeparator()
        for text, keys, slot in ((t("Back"), "Alt+Left", self.back), (t("Forward"), "Alt+Right", self.forward)):
            action = QAction(text, self)
            action.setShortcut(QKeySequence(keys))
            action.triggered.connect(slot)
            go.addAction(action)
        view.addSeparator()

        themes = view.addMenu(t("&Theme"))
        group = QActionGroup(self)
        for key in ("system", *theme.THEMES):
            action = QAction(t(THEME_NAMES[key]), self, checkable=True)
            action.setChecked(theme.theme_mode() == key)
            action.triggered.connect(lambda _=False, k=key: self.set_theme(k))
            group.addAction(action)
            themes.addAction(action)
            if key == "system":
                themes.addSeparator()

        size = view.addMenu(t("Text &size"))
        for text, keys, step in ((t("Larger"), QKeySequence.StandardKey.ZoomIn, 1),
                                 (t("Smaller"), QKeySequence.StandardKey.ZoomOut, -1),
                                 (t("Reset"), QKeySequence("Ctrl+0"), 0)):
            action = QAction(text, self)
            action.setShortcut(keys)
            action.triggered.connect(lambda _=False, s=step: self.change_text_size(s))
            size.addAction(action)

        ui = view.addMenu(t("&Interface language"))
        ui_group = QActionGroup(self)
        for code in config.UI_LANGUAGES:
            name = t("System") if code == "system" else i18n.LANGUAGES[code][0]
            action = QAction(name, self, checkable=True)
            action.setChecked(config.get("view.ui_language") == code)
            action.triggered.connect(lambda _=False, c=code: self.set_ui_language(c))
            ui_group.addAction(action)
            ui.addAction(action)

        langs = view.addMenu(t("&Content language"))
        self.lang_group = QActionGroup(self)
        for code in config.CONTENT_LANGUAGES:
            action = QAction(CONTENT_NAMES[code], self, checkable=True)
            action.setData(code)
            action.setChecked(code == config.get("content.language"))
            action.triggered.connect(lambda _=False, c=code: self.set_language(c))
            self.lang_group.addAction(action)
            langs.addAction(action)

        help_menu = bar.addMenu(t("&Help"))
        keys = QAction(t("Keyboard shortcuts"), self)
        keys.setShortcut(QKeySequence("F1"))
        keys.triggered.connect(self.shortcuts)
        help_menu.addAction(keys)
        updates = QAction(t("Check for updates…"), self)
        updates.setMenuRole(QAction.MenuRole.ApplicationSpecificRole)
        updates.triggered.connect(self.check_updates)
        help_menu.addAction(updates)
        check = QAction(t("Check the installation…"), self)
        check.triggered.connect(self.check_installation)
        help_menu.addAction(check)
        help_menu.addSeparator()
        project = QAction(t("Project page"), self)
        project.triggered.connect(lambda: QDesktopServices.openUrl(QUrl(HOME)))
        help_menu.addAction(project)
        family = help_menu.addMenu(t("More from Kotan Tech"))      # the sister sites, each with its icon
        for name, domain, icon, _play in FAMILY:
            action = QAction(family_icon(icon), f"{name}  ·  {domain}", self)
            action.triggered.connect(lambda _=False, d=domain: QDesktopServices.openUrl(QUrl(f"https://{d}")))
            family.addAction(action)
        family.addSeparator()                                        # and those on Google Play
        for name, _domain, icon, play in FAMILY:
            if play:
                action = QAction(family_icon(icon), f"{name}  ·  Google Play", self)
                action.triggered.connect(lambda _=False, u=play: QDesktopServices.openUrl(QUrl(u)))
                family.addAction(action)
        about = QAction(t("About {app}", app=APP_NAME), self)
        about.triggered.connect(self.about)
        help_menu.addAction(about)

    # ---------------------------------------------------------------- actions
    def rebuild(self) -> None:
        """Make the window again (a theme, a text size or a language changed), keeping where the reader is."""
        made = getattr(self, "_pages", {})
        t_ = made.get("topics")
        keep = (t_.topic.id if t_.topic else None, t_.selected, t_.filter, t_.pair) if t_ else (None,) * 4
        school = made["diagrams"].school if "diagrams" in made else "all"
        section = made["schools"].section if "schools" in made else "all"
        scholar = (made["scholars"].mode, made["scholars"].selected) if "scholars" in made else None
        state, history, position = self.state, self.history, self.position
        self._build_menus()
        self._build()
        if scholar:
            self.scholars.mode, self.scholars.selected = scholar
            self.scholars.render()
        if section != "all":
            self.schools.section = section
            self.schools.render()
        if school != "all":
            self.diagrams.school = school
            self.diagrams.render()
        if keep[0]:
            self.topics.topic = self.data.topic(keep[0]) or self.topics.topic
            self.topics.filter, self.topics.pair, self.topics.selected = keep[2], keep[3], keep[1]
            self.topics.render()
        self.history, self.position = history, position
        self.navigate(state, push=not history)

    def retheme(self) -> None:
        theme.apply(QApplication.instance())
        self.rebuild()

    def set_theme(self, mode: str) -> None:
        theme.set_theme_mode(mode)
        self.retheme()

    def change_text_size(self, step: int) -> None:
        value = 1.0 if step == 0 else theme.text_scale() + step * theme.TEXT_SCALE_STEP
        theme.set_text_scale(value)
        self.retheme()

    def set_language(self, lang: str) -> None:
        if lang not in config.CONTENT_LANGUAGES or lang == self.lang:
            return
        config.set("content.language", lang)
        self.lang = lang
        self.rebuild()

    def set_ui_language(self, code: str) -> None:
        if code not in config.UI_LANGUAGES or code == config.get("view.ui_language"):
            return
        config.set("view.ui_language", code)
        apply_interface_language(QApplication.instance())
        self.rebuild()

    def choose_data_folder(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        path = QFileDialog.getExistingDirectory(self, t("Open a data folder"), config.get("data.folder") or "")
        if path:
            self.use_data_folder(path)

    def use_data_folder(self, path: str) -> None:
        """Read the comparison from another folder (it must pass the validator), or "" for the bundled data."""
        previous = config.get("data.folder")
        try:
            config.set("data.folder", path)
            self.data = core_data.load()
        except (config.ConfigError, core_data.DataError) as error:
            config.set("data.folder", previous)
            QMessageBox.warning(self, t("Open a data folder"), str(error))
            return
        self.history, self.position, self.state = [], -1, ("home",)
        self.rebuild()

    def sync_data(self, manual: bool = False) -> None:
        """Download the newest data in a thread; when it arrives, the window reads it at once."""
        if getattr(self, "_sync", None) and self._sync.isRunning():
            return
        if manual:
            self.statusBar().showMessage(t("Downloading the newest data…"))
        self._sync = DataSync(self, force=False)
        self._sync.finished_with.connect(lambda result: self._data_synced(result, manual))
        self._sync.start()

    def _data_synced(self, result, manual: bool) -> None:
        if result.status == "updated" and not config.get("data.folder"):
            try:
                self.data = core_data.load()
            except core_data.DataError:
                return
            self.rebuild()
            self.statusBar().showMessage(t("The data was brought up to date: {n} file(s), built {built}",
                                           n=result.changed, built=(result.built or "")[:10]), 12000)
        elif manual:
            text = {"current": t("The data is up to date (built {built})", built=(result.built or "")[:10]),
                    "offline": t("The data could not be reached; the copy in use is kept"),
                    "newer-app": t("The newest data needs a newer fiqhboard; the copy in use is kept")}
            self.statusBar().showMessage(text.get(result.status, result.message), 12000)

    def preferences(self, tab: int = 0) -> None:
        from fiqhboard.gui.preferences import PreferencesDialog

        dialog = PreferencesDialog(self, tab)
        dialog.changed.connect(self._preference_changed)
        dialog.exec()

    def _preference_changed(self, key: str) -> None:
        if key == "view.ui_language":
            apply_interface_language(QApplication.instance())
            self.rebuild()
        elif key == "content.language":
            self.lang = config.get("content.language")
            self.rebuild()
        elif key == "data.folder":
            try:
                self.data = core_data.load()
            except core_data.DataError as error:
                QMessageBox.warning(self, t("Open a data folder"), str(error))
                return
            self.history, self.position, self.state = [], -1, ("home",)
            self.rebuild()
        elif key in ("view.theme", "view.text_scale", "view.arabic_scale", "view.theme_light", "view.theme_dark",
                     "view.answer_palette", "ui.family", "ui.size", "reading.family", "arabic.family",
                     "reading.book_size", "reading.book_line", "appearance") or key.startswith("colors."):
            self._redraw.start()            # a slider sends many values: draw once it rests
        elif key == "settings":                 # a settings file was read: everything may have changed
            apply_interface_language(QApplication.instance())
            self.lang = config.get("content.language")
            self.retheme()

    def check_updates(self) -> None:
        from fiqhboard.gui.update_dialog import UpdateDialog

        UpdateDialog(self).exec()

    def check_installation(self) -> None:
        from fiqhboard import doctor

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            report = doctor.diagnose(check_pypi=True)
        finally:
            QApplication.restoreOverrideCursor()
        box = QMessageBox(self)
        box.setWindowTitle(t("Check the installation"))
        box.setText(t("Every copy of fiqhboard on this computer, and which one each command starts.")
                    + ("\n\n" + t("To bring every copy up to date where it is, run:  fqb update") if report.fixes else ""))
        box.setDetailedText(doctor.as_text(report))
        box.setInformativeText(doctor.as_text(report).split("\n")[0])
        box.exec()

    def create_shortcut(self) -> None:
        """File → Create desktop shortcut: the desktop and the applications menu, with fiqhboard's own icon."""
        if getattr(self, "_shortcut_maker", None) and self._shortcut_maker.isRunning():
            return
        self.statusBar().showMessage(t("Creating the shortcut…"))
        QGuiApplication.setOverrideCursor(Qt.CursorShape.BusyCursor)
        self._shortcut_maker = ShortcutMaker(self)
        self._shortcut_maker.finished_with.connect(self._shortcut_made)
        self._shortcut_maker.start()

    def _shortcut_made(self, made) -> None:
        import html as _html

        from fiqhboard.core import shortcut

        QGuiApplication.restoreOverrideCursor()
        self.statusBar().clearMessage()
        if isinstance(made, OSError):
            QMessageBox.warning(self, t("Create desktop shortcut"), t("The shortcut could not be created.") + f"\n\n{made}")
            return
        program, args, how = shortcut.launch_command()
        where = {"desktop": t("On the desktop"), "menu": t("In the applications menu")}
        lines = "".join(f"<li><b>{where.get(w, w)}</b>: <code>{_html.escape(str(p))}</code></li>" for w, p in made)
        command = _html.escape(" ".join([program, *args]))
        box = QMessageBox(self)
        box.setWindowTitle(t("Create desktop shortcut"))
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setText("<p>" + t("fiqhboard now has a shortcut, with its own icon:") + f"</p><ul>{lines}</ul>"
                    "<p>" + t("It starts {how}:", how=_html.escape(how)) + f"<br><code>{command}</code></p>"
                    "<p style='color:gray'>" + t("Making it again replaces it, so after moving fiqhboard or changing how "
                                                 "it is installed, create it once more.") + "</p>")
        box.exec()

    def shortcuts(self) -> None:
        rows = [("Ctrl+K", t("Search")), ("Ctrl+1 … Ctrl+8", t("Home, Compare, Diagrams, Schools, Scholars, Glossary, Sources, Saved")),
                ("Alt+← / Alt+→", t("Back / Forward")), ("↑ / ↓", t("The previous / next row of a topic")),
                ("Esc", t("Close the row")), ("Ctrl+D", t("Save the selected question")),
                ("Ctrl + / Ctrl − / Ctrl+0", t("Text size")), ("Ctrl+,", t("Preferences")),
                ("F1", t("This list"))]
        html = "".join(f"<tr><td style='padding:3px 14px 3px 0'><b>{k}</b></td><td>{v}</td></tr>" for k, v in rows)
        QMessageBox.information(self, t("Keyboard shortcuts"), f"<table>{html}</table>")

    def about(self) -> None:
        AboutDialog(self).exec()