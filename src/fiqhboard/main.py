"""Entry points.

The same program answers to several names:
  fiqhboard, fqb    no arguments: open the window; with arguments: the command line
  fiqhboard-gui     always the window, without a console on Windows

The command line never imports Qt, so it works on a server, over SSH and in
scripts, and starts quickly.
"""

import os
import sys

from fiqhboard import APP_NAME, __version__


def gui_main() -> int:
    try:
        from PySide6.QtCore import QLoggingCategory
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print("The fiqhboard window needs PySide6:  pip install PySide6\n"
              "The command line works without it; see:  fqb -h", file=sys.stderr)
        return 1

    from fiqhboard.gui.main_window import MainWindow

    if not os.environ.get("QT_LOGGING_RULES"):
        # Qt reports, for every installed font, that it cannot shape a script none of them covers:
        # hundreds of harmless lines. Only that category is silenced; a user's own QT_LOGGING_RULES wins.
        QLoggingCategory.setFilterRules("qt.text.font.db=false")
    if sys.platform == "win32":
        # without its own id, Windows groups the window under python(w).exe and shows Python's icon
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("bayramkotan.fiqhboard")
        except (AttributeError, OSError):
            pass

    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setDesktopFileName("fiqhboard")
    from fiqhboard.gui import icon, theme

    theme.load_fonts()
    theme.apply(app)
    from fiqhboard.gui.main_window import apply_interface_language

    apply_interface_language(app)
    app.setWindowIcon(icon.app_icon())
    from fiqhboard.core.data import DataError

    try:
        window = MainWindow()
    except DataError as error:          # the data did not pass the validator: say why, do not crash
        from PySide6.QtWidgets import QMessageBox

        print(error, file=sys.stderr)
        QMessageBox.critical(None, APP_NAME, f"The data cannot be read.\n\n{error}")
        return 2
    _report_store_errors()
    window.show_as_chosen()
    return app.exec()


def _report_store_errors() -> None:
    """A settings.json or bookmarks.json that cannot be read is refused, not overwritten (config.StoreError); a click
    that would have written it then says so in a message instead of a traceback on a console nobody sees."""
    from fiqhboard import config

    previous = sys.excepthook

    def hook(kind, value, tb):
        if isinstance(value, config.StoreError):
            from PySide6.QtWidgets import QMessageBox

            QMessageBox.warning(None, APP_NAME, str(value))
            return
        previous(kind, value, tb)

    sys.excepthook = hook


def main() -> int:
    if len(sys.argv) > 1:
        from fiqhboard.cli import main as cli_main

        return cli_main(sys.argv[1:])
    return gui_main()


if __name__ == "__main__":
    raise SystemExit(main())
