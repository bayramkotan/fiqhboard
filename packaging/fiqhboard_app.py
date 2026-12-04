"""Entry point of the desktop applications (exe, AppImage, macOS app): the fiqhboard window."""

import sys

from fiqhboard.main import gui_main

if __name__ == "__main__":
    sys.exit(gui_main())
