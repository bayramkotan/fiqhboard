"""The application icon in every size the three systems ask for, drawn by the window's own icon code
(gui/icon.py: the phone app's icon — فقه in gold inside a twelve-point rosette on night lapis). Writes packaging/fiqhboard.ico (Windows), fiqhboard.icns (macOS)
and fiqhboard.png (256, the Linux AppImage). Run: python packaging/make_icons.py   (needs PySide6 and Pillow)"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QGuiApplication  # noqa: E402

if __name__ == "__main__":
    app = QGuiApplication(sys.argv[:1])
    from fiqhboard.gui import icon, theme

    theme.load_fonts()
    out = ROOT / "packaging"
    tmp = out / "icon-build"
    tmp.mkdir(exist_ok=True)
    sizes = [16, 24, 32, 48, 64, 128, 256, 512, 1024]
    for s in sizes:
        icon.pixmap(s).save(str(tmp / f"fiqhboard-{s}.png"))
    icon.pixmap(256).save(str(out / "fiqhboard.png"))
    from PIL import Image

    images = [Image.open(tmp / f"fiqhboard-{s}.png") for s in sizes]
    images[-1].save(out / "fiqhboard.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    Image.open(tmp / "fiqhboard-1024.png").save(out / "fiqhboard.icns")
    import shutil
    for n in ("fiqhboard.png", "fiqhboard.ico", "fiqhboard.icns"):
        shutil.copyfile(out / n, ROOT / "src" / "fiqhboard" / "assets" / "icons" / n)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print("icons written: packaging/fiqhboard.ico, fiqhboard.icns, fiqhboard.png and their copies in assets/icons")
