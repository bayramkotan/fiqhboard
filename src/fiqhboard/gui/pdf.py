"""PDF from HTML, as in isnady (its gui/pdf.py): Qt draws the page, so Arabic is joined and set right to left as
on the screen. Used by File → Export… and by `fqb export … --format pdf` (which starts Qt without a window)."""

from __future__ import annotations

from pathlib import Path


def html_to_pdf(html: str, path: str | Path, title: str = "") -> Path:
    """Raises OSError when nothing could be written (a folder that cannot be created, a full disk, no rights)."""
    import os

    from PySide6.QtCore import QMarginsF, QSizeF
    from PySide6.QtGui import QGuiApplication, QPageLayout, QPageSize, QPdfWriter, QTextDocument

    if QGuiApplication.instance() is None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")      # the command line: no window, no screen needed
        html_to_pdf._app = QGuiApplication([])
        from fiqhboard.gui import theme

        theme.load_fonts()
    path = Path(path)
    if path.is_dir():
        raise IsADirectoryError(f"{path} is a folder; give a file name")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    writer = QPdfWriter(str(tmp))
    writer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4), QPageLayout.Orientation.Portrait,
                                     QMarginsF(15, 15, 15, 15), QPageLayout.Unit.Millimeter))
    writer.setResolution(110)
    writer.setTitle(title or path.stem)
    writer.setCreator("fiqhboard")
    doc = QTextDocument()
    doc.setDocumentMargin(0)
    doc.setHtml(html)
    layout = writer.pageLayout().paintRectPixels(writer.resolution())
    doc.setPageSize(QSizeF(layout.width(), layout.height()))
    doc.print_(writer)
    del writer                                     # the file is complete only once the writer is gone
    try:
        if not tmp.is_file() or tmp.stat().st_size == 0:
            raise OSError(f"the PDF could not be written to {path}")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return path
