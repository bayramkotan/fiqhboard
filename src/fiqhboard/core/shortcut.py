"""Desktop and menu shortcuts for fiqhboard itself (File → Create desktop shortcut, `fqb shortcut`).

The shortcut starts fiqhboard the way it is installed here: the AppImage file, the Windows / macOS application,
or the `fiqhboard-gui` command of a pip / pipx / editable install. Three lessons from VenvStudio and isnady, built in from the
start: the icon must ship inside the package (it does: assets/icons/fiqhboard.png, .ico, .icns — copies of packaging/); a Windows .lnk
needs an .ico of its own or it shows Python's icon; and the Desktop folder is asked of the system (it is
"Masaüstü" on a Turkish Linux, and may be redirected to OneDrive on Windows). Qt-free.
"""

import os
import shutil
import subprocess
import sys
from importlib import resources
from pathlib import Path

APP_ID = "fiqhboard"


def _icon(ext: str) -> Path | None:
    p = resources.files("fiqhboard") / "assets" / "icons" / f"fiqhboard.{ext}"
    return Path(str(p)) if p.is_file() else None


def launch_command() -> tuple[str, list[str], str]:
    """(program, arguments, how) — what a shortcut must run to start fiqhboard as installed here."""
    if os.environ.get("APPIMAGE"):                     # running from the AppImage: the file itself
        return os.environ["APPIMAGE"], [], "the AppImage"
    if getattr(sys, "frozen", False):                  # the Windows / macOS application (PyInstaller)
        if sys.platform == "darwin":
            app = Path(sys.executable).resolve().parents[2]          # …/fiqhboard.app/Contents/MacOS/fiqhboard
            return str(app), [], "the macOS application"
        return sys.executable, [], "the application"
    gui = shutil.which("fiqhboard-gui")
    if gui:
        return gui, [], "the fiqhboard-gui command"
    # last resort: this very Python, without a console window on Windows
    python = sys.executable
    if os.name == "nt":
        windowless = Path(python).with_name("pythonw.exe")
        python = str(windowless) if windowless.exists() else python
    return python, ["-m", "fiqhboard"], "this Python"        # no arguments: python -m fiqhboard opens the window


def desktop_dir() -> Path:
    if os.name == "nt":
        out = subprocess.run(["powershell", "-NoProfile", "-Command", "[Environment]::GetFolderPath('Desktop')"],
                             capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
        return Path.home() / "Desktop"
    if sys.platform != "darwin":
        if shutil.which("xdg-user-dir"):
            out = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True)
            if out.returncode == 0 and out.stdout.strip() and Path(out.stdout.strip()) != Path.home():
                return Path(out.stdout.strip())
        # the file xdg-user-dir reads, for systems without the program: XDG_DESKTOP_DIR="$HOME/Masaüstü"
        dirs = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "user-dirs.dirs"
        try:
            for line in dirs.read_text(encoding="utf-8").splitlines():
                if line.startswith("XDG_DESKTOP_DIR="):
                    value = line.split("=", 1)[1].strip().strip('"').replace("$HOME", str(Path.home()))
                    if value and Path(value) != Path.home():
                        return Path(value)
        except OSError:
            pass
    return Path.home() / "Desktop"


def create(desktop: bool = True, menu: bool = True) -> list[tuple[str, Path]]:
    """Create the shortcuts; returns [(what, path)] of what was written. Raises OSError with a plain message."""
    program, args, how = launch_command()
    if sys.platform == "darwin":
        return _macos(program, args, desktop, menu)
    if os.name == "nt":
        return _windows(program, args, desktop, menu)
    return _linux(program, args, how, desktop, menu)


# ------------------------------------------------------------------ Linux
def _linux(program: str, args: list[str], how: str, desktop: bool, menu: bool) -> list[tuple[str, Path]]:
    icon_src = _icon("png")
    icon_dir = Path.home() / ".local/share/icons/hicolor/256x256/apps"
    icon_dir.mkdir(parents=True, exist_ok=True)
    icon = icon_dir / "fiqhboard.png"
    if icon_src:
        shutil.copyfile(icon_src, icon)               # a stable place: the package's own path changes with versions
    exec_line = " ".join(_quote(a) for a in [program, *args])
    entry = (
        "[Desktop Entry]\nType=Application\nName=fiqhboard\n"
        "GenericName=Comparative fiqh of the four schools\n"
        "Comment=Compare the Hanafi, Maliki, Shafi'i and Hanbali rulings, with their sources\n"
        f"Exec={exec_line}\nIcon={icon}\nTerminal=false\nCategories=Education;Literature;\n"
        "Keywords=fiqh;madhhab;Islamic law;Arabic;\nStartupWMClass=fiqhboard\n"
        f"X-fiqhboard-Launches={how}\n")
    made = []
    targets = []
    if menu:
        targets.append(("menu", Path.home() / ".local/share/applications/fiqhboard.desktop"))
    if desktop:
        targets.append(("desktop", desktop_dir() / "fiqhboard.desktop"))
    for what, path in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(entry, encoding="utf-8")
        path.chmod(0o755)                             # desktops refuse to launch a non-executable .desktop file
        if what == "desktop" and shutil.which("gio"):  # GNOME: mark it trusted so it launches on double-click
            subprocess.run(["gio", "set", str(path), "metadata::trusted", "true"], capture_output=True)
        made.append((what, path))
    if menu and shutil.which("update-desktop-database"):
        subprocess.run(["update-desktop-database", str(Path.home() / ".local/share/applications")], capture_output=True)
    return made


def _quote(arg: str) -> str:
    return f'"{arg}"' if any(c in arg for c in ' "\'\\') else arg


# ------------------------------------------------------------------ Windows
def _stable_ico() -> Path | None:
    """The .ico copied out of the package to the data folder, named with the version.

    The package's own copy will not do: in the portable .exe it lies in the folder the program unpacks itself into
    at each start, which Windows deletes on exit, so the shortcut lost its icon and Windows kept showing whatever it
    had cached — in the large views, the icon of an older version. The version in the name gives each version's icon
    a path of its own, so Windows' icon cache cannot hand back an old picture for it."""
    from fiqhboard import __version__, config

    src = _icon("ico")
    if not src:
        return None
    folder = config.data_dir() / "icons"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"fiqhboard-{__version__}.ico"
    if not target.exists():
        shutil.copyfile(src, target)
    for old in folder.glob("fiqhboard-*.ico"):        # earlier versions' copies
        if old != target:
            try:
                old.unlink()
            except OSError:
                pass
    return target


_WINDOWS_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$places = @()
if ($env:FIQHBOARD_DESKTOP -eq '1') { $places += ,@('desktop', [Environment]::GetFolderPath('Desktop')) }
if ($env:FIQHBOARD_MENU -eq '1') { $places += ,@('menu', [Environment]::GetFolderPath('Programs')) }
foreach ($p in $places) {
  New-Item -ItemType Directory -Force $p[1] | Out-Null
  $lnk = Join-Path $p[1] 'fiqhboard.lnk'
  if (Test-Path $lnk) { Remove-Item -Force $lnk }
  $s = $shell.CreateShortcut($lnk)
  $s.TargetPath = $env:FIQHBOARD_TARGET; $s.Arguments = $env:FIQHBOARD_ARGS
  $s.WorkingDirectory = $env:USERPROFILE; $s.Description = 'fiqhboard - comparative fiqh'
  if ($env:FIQHBOARD_ICON) { $s.IconLocation = $env:FIQHBOARD_ICON + ',0' }
  $s.Save()
  Write-Output ($p[0] + '|' + $lnk)
}
$refresh = Join-Path $env:SystemRoot 'System32\ie4uinit.exe'
if (Test-Path $refresh) { & $refresh -show 2>$null | Out-Null }
"""


def _windows(program: str, args: list[str], desktop: bool, menu: bool) -> list[tuple[str, Path]]:
    """Both shortcuts in one PowerShell run (each run costs a second or more to start), which also asks Windows for
    the Desktop and Start-menu folders and refreshes the icon cache."""
    icon = _stable_ico()
    env = dict(os.environ, FIQHBOARD_TARGET=program, FIQHBOARD_ARGS=subprocess.list2cmdline(args),
               FIQHBOARD_ICON=str(icon) if icon else "", FIQHBOARD_DESKTOP="1" if desktop else "0",
               FIQHBOARD_MENU="1" if menu else "0")
    out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                          "-Command", _WINDOWS_SCRIPT], env=env, capture_output=True, text=True,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    made = []
    for line in out.stdout.splitlines():
        what, _, path = line.strip().partition("|")
        if path and Path(path).exists():
            made.append((what, Path(path)))
    if out.returncode != 0 or len(made) != int(desktop) + int(menu):
        raise OSError(f"Windows could not write the shortcuts: {out.stderr.strip() or 'no reason given'}")
    return made


# ------------------------------------------------------------------ macOS
def _macos(program: str, args: list[str], desktop: bool, menu: bool) -> list[tuple[str, Path]]:
    made = []
    if program.endswith(".app"):                      # the application itself: a link to it is enough
        app = Path(program)
    else:                                             # pip install: a small app bundle that runs fiqhboard-gui
        app = Path.home() / "Applications" / "fiqhboard.app"
        macos_dir = app / "Contents" / "MacOS"
        res = app / "Contents" / "Resources"
        macos_dir.mkdir(parents=True, exist_ok=True)
        res.mkdir(parents=True, exist_ok=True)
        launcher = macos_dir / "fiqhboard"
        launcher.write_text("#!/bin/sh\nexec " + " ".join(_quote(a) for a in [program, *args]) + ' "$@"\n')
        launcher.chmod(0o755)
        icns = _icon("icns")
        if icns:
            shutil.copyfile(icns, res / "fiqhboard.icns")
        (app / "Contents" / "Info.plist").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
            '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict>\n'
            "<key>CFBundleName</key><string>fiqhboard</string>\n<key>CFBundleDisplayName</key><string>fiqhboard</string>\n"
            "<key>CFBundleIdentifier</key><string>tech.kotan.fiqhboard.launcher</string>\n"
            "<key>CFBundleExecutable</key><string>fiqhboard</string>\n<key>CFBundleIconFile</key><string>fiqhboard</string>\n"
            "<key>CFBundlePackageType</key><string>APPL</string>\n</dict></plist>\n")
        if menu:
            made.append(("menu", app))
    if desktop:
        link = desktop_dir() / "fiqhboard.app"
        if link.is_symlink() or link.exists():
            if link.is_symlink():
                link.unlink()
        if not link.exists():
            link.symlink_to(app)
        made.append(("desktop", link))
    return made
