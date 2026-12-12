"""A topic's matrix as a PNG image: the rows drawn by the same widgets as the window, whole (not only the part on
the screen). Used by Export → as an image, and by `fqb export … --format png` (which starts Qt offscreen)."""

from __future__ import annotations

import os
from pathlib import Path


def _app():
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QApplication([])
        _app.keep = app
        from fiqhboard.gui import theme

        theme.load_fonts()
        theme.apply(app, "light")
    return app


def topic_png(topic_id: str, path: str | Path, lang: str = "en", question: str | None = None,
              pair: tuple[str, str] | None = None, flt: str = "all", width: int = 1180) -> Path:
    app = _app()
    from fiqhboard.core.data import load
    from fiqhboard.gui.topic_page import TopicPage

    page = TopicPage(load(), lang)
    page.topic = page.data.topic(topic_id)
    from fiqhboard.core.data import SCHOOL_IDS

    if pair:                                       # ("shafii", "maliki") or a list: the order the page uses
        pair = tuple(sorted(pair, key=SCHOOL_IDS.index))
    page.pair, page.filter = pair, flt
    page.render()
    from PySide6.QtWidgets import QToolButton

    for button in page.body.findChildren(QToolButton):     # the picture is the comparison, not the controls
        button.hide()
    for row in page.rows.values():
        row.star.hide()
    if question:                                   # one question: hide the other rows
        for qid, row in page.rows.items():
            row.setVisible(qid == question)
    body = page.body
    body.setParent(None)
    body.setFixedWidth(width)
    for _ in range(3):
        app.processEvents()
    body.adjustSize()
    body.resize(width, body.sizeHint().height())
    for _ in range(3):
        app.processEvents()
    path = Path(path)
    if path.is_dir():
        raise IsADirectoryError(f"{path} is a folder; give a file name")
    path.parent.mkdir(parents=True, exist_ok=True)
    ok = body.grab().save(str(path), "PNG")
    body.deleteLater()
    page.deleteLater()
    if not ok:
        raise OSError(f"the picture could not be written to {path}")
    return path


def diagram_file(diagram_id: str, path: str | Path, lang: str = "en", school: str = "all") -> Path:
    """A decision diagram as PNG or PDF (by the file's extension), drawn as on the Diagrams page."""
    app = _app()
    from fiqhboard.core.data import load
    from fiqhboard.gui.diagram_page import DiagramPage

    data = load()
    page = DiagramPage(data, lang)
    page.diagram = data.diagram(diagram_id)
    page.school = school
    page.render()
    app.processEvents()
    page.save(path)
    page.deleteLater()
    return Path(path)
