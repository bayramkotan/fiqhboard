"""The window, offscreen: every page opens, history goes back and forth, the languages and themes switch, a row
is saved. Skipped where PySide6 is not installed (the release's check job tests the core only)."""

import os

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("FIQHBOARD_NO_SYNC", "1")      # the window must not reach the network in tests


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication

    from fiqhboard.gui import theme

    application = QApplication.instance() or QApplication([])
    theme.load_fonts()
    theme.apply(application)
    return application


@pytest.fixture
def window(app, tmp_path, monkeypatch):
    monkeypatch.setenv("FIQHBOARD_DATA_DIR", str(tmp_path))
    from fiqhboard.gui.main_window import MainWindow, apply_interface_language

    apply_interface_language(app)
    w = MainWindow()
    w.show()
    yield w
    w.close()


def test_pages_and_history(app, window):
    window.navigate(("topic", "wudu.obligatory", "niyya"))
    assert window.topics.selected == "niyya"
    window.navigate(("glossary", "wajib"))
    window.navigate(("search", "khuff"))
    assert window.stack.currentWidget() is window.results
    window.back()
    assert window.stack.currentWidget() is window.glossary
    window.back()
    assert window.state == ("topic", "wudu.obligatory", "niyya")
    window.forward()
    assert window.stack.currentWidget() is window.glossary


def test_save_compare_and_languages(app, window):
    from fiqhboard.core import bookmarks

    window.navigate(("topic", "khuff.wiping", "part"))
    window.topics.toggle_star()
    assert bookmarks.has("khuff.wiping", "part")
    window.topics._set_pair(1)
    assert window.topics.pair is not None
    window.set_ui_language("ar")
    window.set_language("tr")
    assert window.state[:2] == ("topic", "khuff.wiping") and window.topics.pair is not None
    window.set_theme("midnight")
    window.change_text_size(1)
    window.change_text_size(0)
    window.navigate(("bookmarks",))
    window.set_ui_language("en")


def test_diagrams_glossary_and_export(app, window, tmp_path):
    window.navigate(("diagrams",))
    assert window.stack.currentWidget() is window.diagrams
    assert window.diagrams.scene.items()
    window.diagrams._school("maliki")
    window.navigate(("glossary", ""))
    window.glossary._kind("method")
    window.set_language("ar")
    window.navigate(("diagrams",))
    from fiqhboard.gui.snapshot import topic_png

    out = topic_png("tayammum", tmp_path / "t.png", "tr")
    assert out.stat().st_size > 10_000


def test_schools_preferences_and_start(app, window, tmp_path):
    from fiqhboard import config
    from fiqhboard.gui.main_window import MainWindow
    from fiqhboard.gui.preferences import PreferencesDialog

    window.navigate(("schools",))
    assert window.stack.currentWidget() is window.schools
    for section in ("profiles", "usul", "all"):
        window.schools._section(section)
    dialog = PreferencesDialog(window)
    seen = []
    dialog.changed.connect(seen.append)
    dialog._set("view.arabic_scale", 1.2)
    assert seen == ["view.arabic_scale"] and config.get("view.arabic_scale") == 1.2
    for row in range(dialog.nav.count()):                    # every section of Preferences opens
        dialog.nav.setCurrentRow(row)
        assert dialog.stack.currentIndex() == row
    from fiqhboard.gui import theme

    dialog._set("view.theme", "coffee")
    dialog._set("colors.dark.lapis", "#FF8800")
    assert theme.current().lapis == "#FF8800" and theme.current().window == theme.COFFEE.window
    dialog._set("view.answer_palette", "colorblind")
    assert theme.answer_color(0) == theme.ANSWER_PALETTES["colorblind"][True][0]
    dialog._set("arabic.family", "Amiri")
    config.reset("appearance")
    theme.apply(app)
    dialog.close()
    window.navigate(("topic", "salat.recitation", "amin"))
    window.topics.select("amin")
    config.set("view.start", "last")
    second = MainWindow()
    assert second.state[:2] == ("topic", "salat.recitation")
    second.close()


def test_glossary_tree_drawer_and_diagram_export(app, window, tmp_path):
    from PySide6.QtCore import Qt

    window.navigate(("glossary", ""))
    window.glossary._kind("method")                          # a filter that hides 'wajib'
    window.navigate(("glossary", "wajib"))
    assert window.glossary.kind == "all" and window.glossary.list.count() > 0
    window.navigate(("search", "niyya"))
    window.navigate(("topic", "tayammum", ""))              # opened from another page: the tree shows it
    selected = [window.tree.topLevelItem(i).child(j).data(0, Qt.ItemDataRole.UserRole)
                for i in range(window.tree.topLevelItemCount())
                for j in range(window.tree.topLevelItem(i).childCount())
                if window.tree.topLevelItem(i).child(j).isSelected()]
    assert selected == ["tayammum"]
    window.topics.drawer.body.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    window.topics.drawer.empty()
    assert window.topics.drawer.body.layoutDirection() == window.layoutDirection()
    window.navigate(("diagrams",))
    for name in ("sahw.png", "sahw.pdf"):
        window.diagrams.save(tmp_path / name)
        assert (tmp_path / name).stat().st_size > 1000


def test_scholars_page_draws_every_view(app, window, tmp_path):
    window.show_page("scholars")
    page = window.scholars
    for mode in ("schools", "person", "chains", "timeline", "map", "lineage"):
        page._mode(mode)
        assert page.scene.items()
    page.select("abu_hanifa")
    assert page.selected == "abu_hanifa" and page.items["abu_hanifa"].selected
    page._mode("chains")
    page.save(str(tmp_path / "chains.png"))
    assert (tmp_path / "chains.png").stat().st_size > 10_000


def test_pages_are_made_when_first_shown(window):
    """Start makes only the page it shows: making all nine took most of the start on Windows."""
    assert "scholars" not in window._pages and "diagrams" not in window._pages
    window.navigate(("scholars",))
    assert window.stack.currentWidget() is window.scholars
    assert window._pages["scholars"] is window.scholars


def test_topic_filter_books_and_question_of_the_day(app, window):
    import datetime

    from fiqhboard.gui.home_page import question_of_the_day

    tree = window.tree
    books = [tree.topLevelItem(i) for i in range(tree.topLevelItemCount())]
    assert len(books) < len({t.path["en"][1] for t in window.data.topics})      # one branch per book
    window.tree_filter.setText("leather socks")
    shown = [b.child(j).data(0, 0x0100) for b in books for j in range(b.childCount())
             if not b.isHidden() and not b.child(j).isHidden()]
    assert shown and "khuff.wiping" in shown and len(shown) < 5
    window.tree_filter.setText("")
    assert all(not b.isHidden() for b in books)

    topic, question = question_of_the_day(window.data, datetime.date(2026, 12, 25))
    assert question in topic.questions
    assert question_of_the_day(window.data, datetime.date(2026, 12, 25))[1] is question
    assert question_of_the_day(window.data, datetime.date(2026, 12, 26))[1] is not question
    home = window.home
    home.show_book("Purity")
    visible = [key for key, card in home.cards if not card.isHidden()]
    assert visible and set(visible) == {"Purity"}
    home.show_book("")
    assert all(not card.isHidden() for _k, card in home.cards)


def test_books_page_opens_a_book_at_a_cited_page(app, window, tmp_path, monkeypatch):
    import time

    from test_core import _book_remote

    _book_remote(tmp_path, monkeypatch)
    window.navigate(("books", "test", 0, 2, "غسل الوجه واليدين"))
    page = window.books
    end = time.time() + 20
    while (page.book is None or page.pending) and time.time() < end:
        app.processEvents()
        time.sleep(0.02)
    assert page.book is not None and page.book.label(page.index) == "1/2"
    assert page.mark and page.mark[0] == page.index
    assert "غسل الوجه" in page.text.toPlainText()
    page.go(page.index + 1)
    assert page.where.text() and "ومسح الرأس" in page.text.toPlainText()
    page.find.setText("النية")
    page._search()
    assert "1/3" in page.text.toPlainText()
    assert window.stack.currentWidget() is page


def test_about_shows_the_kotan_tech_family_with_icons(window):
    """About and Help → More from Kotan Tech: the six sister sites, each with its icon shipped in the package, and
    the Google Play pages of isnady and of Kotan Tech."""
    from PySide6.QtWidgets import QToolButton

    from fiqhboard.gui.about import FAMILY, FAMILY_DIR, PLAY_ISNADY, PLAY_KOTAN_TECH, AboutDialog

    assert [d for _, d, _, _ in FAMILY] == ["kotan.tech", "openislamicrepo.com", "isnady.net", "qurany.dev", "lugaty.app", "dictz.net"]
    assert {n: p for n, _, _, p in FAMILY if p} == {"Kotan Tech": PLAY_KOTAN_TECH, "isnady": PLAY_ISNADY}
    assert PLAY_ISNADY == "https://play.google.com/store/apps/details?id=tech.kotan.isnady"
    assert PLAY_KOTAN_TECH == "https://play.google.com/store/apps/dev?id=8066040586028920085"
    for _, _, icon, _ in FAMILY:
        assert (FAMILY_DIR / icon).is_file(), icon
    dialog = AboutDialog(window)
    buttons = dialog.findChildren(QToolButton)
    tiles = [b for b in buttons if b.objectName() != "play"]
    stores = [b for b in buttons if b.objectName() == "play"]
    assert len(tiles) == len(FAMILY) and all(not b.icon().isNull() for b in tiles)
    assert sorted(b.toolTip() for b in stores) == sorted([PLAY_ISNADY, PLAY_KOTAN_TECH])
    from fiqhboard.core.i18n import t
    menus = [a.menu() for top in window.menuBar().actions() if top.menu() for a in top.menu().actions() if a.menu()]
    family = next(m for m in menus if m.title() == t("More from Kotan Tech"))
    texts = [a.text() for a in family.actions() if not a.isSeparator()]
    assert [x.split()[-1] for x in texts[:len(FAMILY)]] == [d for _, d, _, _ in FAMILY]
    assert texts[len(FAMILY):] == ["Kotan Tech  ·  Google Play", "isnady  ·  Google Play"]


def test_command_line_page_installs_pip_cargo_then_npm():
    from fiqhboard.gui.cli_page import INSTALL, PACKAGES

    assert INSTALL == ["pip install fiqhboard", "cargo install fiqhboard", "npm install fiqhboard"]
    assert PACKAGES[-1][0] == "npm" and not any("pipx" in c for c in INSTALL)
