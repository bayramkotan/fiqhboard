"""The README pictures, made from the real window (offscreen, so it runs anywhere):

    python tools/make_screenshots.py            write assets/screenshots/*.png
    python tools/make_screenshots.py OUTDIR     write them somewhere else

Each picture is the window as a user sees it: a theme, an interface and a content language, a page, a selected
row. Settings and saved questions are kept in a temporary folder, so the user's own are not touched.
"""

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["FIQHBOARD_DATA_DIR"] = tempfile.mkdtemp(prefix="fiqhboard-shots-")

from PySide6.QtWidgets import QApplication  # noqa: E402

from fiqhboard import config  # noqa: E402
from fiqhboard.core import bookmarks  # noqa: E402
from fiqhboard.gui import icon, theme  # noqa: E402
from fiqhboard.gui.main_window import MainWindow, apply_interface_language  # noqa: E402

SHOTS = [   # file, theme, interface, content, state, compare pair
    ("home.png", "light", "en", "en", ("home",), None),
    ("matrix-light.png", "light", "en", "en", ("topic", "wudu.obligatory", "niyya"), None),
    ("matrix-dark.png", "dark", "en", "en", ("topic", "wudu.nullifiers", "touch_private"), None),
    ("matrix-prayer.png", "light", "en", "en", ("topic", "salat.recitation", "follower"), None),
    ("figure-prayer.png", "light", "en", "en", ("topic", "salat.acts", "stillness"), None),
    ("figure-times.png", "dark", "en", "en", ("topic", "salat.times", "noon_end"), None),
    ("matrix-compare.png", "light", "en", "en", ("topic", "khuff.wiping", "part"), ("maliki", "hanbali")),
    ("matrix-arabic.png", "light", "ar", "ar", ("topic", "wudu.obligatory", "muwalat"), None),
    ("matrix-turkish.png", "paper", "tr", "tr", ("topic", "ghusl.obligatory", "madmada"), None),
    ("diagram.png", "light", "en", "en", ("diagrams",), None),
    ("diagram-arabic.png", "dark", "ar", "ar", ("diagrams",), None),
    ("schools.png", "light", "en", "en", ("schools",), None),
    ("usul-turkish.png", "emerald", "tr", "tr", ("schools",), "usul"),
    ("scholars.png", "light", "en", "en", ("scholars",), "scholars:chains:abu_hanifa"),
    ("scholars-map.png", "dark", "tr", "tr", ("scholars",), "scholars:map:shafii"),
    ("search.png", "light", "en", "en", ("search", "niyya"), None),
    ("glossary.png", "light", "en", "en", ("glossary", ""), None),
    ("saved.png", "emerald", "en", "en", ("bookmarks",), None),
    ("sources.png", "slate", "en", "en", ("sources",), None),
]


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "screenshots"
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv[:1])
    theme.load_fonts()
    # The pictures show the data in this checkout: no download from fiqhboard-data, whose copy may be older and
    # would replace it in the windows opened after it arrives.
    os.environ["FIQHBOARD_NO_SYNC"] = "1"
    bookmarks.add("wudu.obligatory", "niyya", "Compare with ghusl: the Hanafis call it a sunna in both.")
    bookmarks.add("khuff.wiping", "time_limit", "The Maliki position — read Khalīl's commentary.")
    bookmarks.add("wudu.nullifiers", "touch_woman")
    for name, mode, ui, lang, state, pair in SHOTS:
        config.set("view.theme", mode)
        config.set("view.ui_language", ui)
        config.set("content.language", lang)
        theme.apply(app)
        apply_interface_language(app)
        window = MainWindow()
        window.resize(1440, 900)
        window.show()
        if isinstance(pair, str) and pair.startswith("scholars:"):
            _, view, who = pair.split(":")
            window.scholars.mode, window.scholars.selected = view, who
            window.scholars.render()
        elif pair == "usul":
            window.schools.section = "usul"
            window.schools.render()
        elif pair:
            window.topics.pair = pair
            window.topics.render()
        window.navigate(state)
        for _ in range(6):
            app.processEvents()
        window.grab().save(str(out / name))
        print(f"wrote {out / name}")
        window.close()
        window.deleteLater()
        app.processEvents()
    config.set("view.theme", "light")
    config.set("view.ui_language", "en")
    config.set("content.language", "en")
    theme.apply(app)
    apply_interface_language(app)
    from fiqhboard.gui.preferences import PreferencesDialog

    window = MainWindow()
    dialog = PreferencesDialog(window)
    dialog.show()
    for _ in range(6):
        app.processEvents()
    dialog.grab().save(str(out / "preferences.png"))
    print(f"wrote {out / 'preferences.png'}")
    dialog.close()
    window.close()
    icon.pixmap(256).save(str(out / "icon.png"))
    print(f"wrote {out / 'icon.png'}")


if __name__ == "__main__":
    main()
