"""Settings, without Qt (the window and the command line share them).

Kept as settings.json in the data folder; only values that differ from the
default are written.

Data folder: FIQHBOARD_DATA_DIR if set; for the desktop applications a folder named fiqhboard-portable beside
them if there is one; otherwise
  Linux    ~/.local/share/fiqhboard   (XDG_DATA_HOME)
  Windows  %LOCALAPPDATA%\\fiqhboard
  macOS    ~/Library/Application Support/fiqhboard
"""

import json
import os
import sys
from pathlib import Path

THEMES = ("system", "light", "dark", "paper", "slate", "emerald", "midnight", "contrast")
CONTENT_LANGUAGES = ("en", "tr", "ar")
UI_LANGUAGES = ("system", "en", "tr", "ar")

DEFAULTS = {
    "view.theme": "system",
    "view.text_scale": 1.0,
    "view.ui_language": "system",        # the interface: menus, pages, buttons ("system": the computer's language)
    "content.language": "en",            # the content: questions, answers, notes, definitions
    "data.folder": "",                   # the comparison data: "" = the data bundled with fiqhboard
    "view.arabic_scale": 1.0,            # Arabic text relative to the rest (Amiri reads small at the same size)
    "view.start": "home",                # what the window opens on: "home" or "last" (the last row read)
    "state.last": "",                    # the last topic/question read, for view.start = last
}


class ConfigError(ValueError):
    pass


PORTABLE = "fiqhboard-portable"


def portable_dir() -> Path | None:
    """The desktop applications are portable: a folder named fiqhboard-portable beside the .exe, the AppImage or
    the .app keeps the settings and saved questions there (fiqhboard on a USB stick). None when there is none."""
    if not getattr(sys, "frozen", False):
        return None
    exe = Path(os.environ.get("APPIMAGE") or sys.executable).resolve()
    base = exe.parent
    for parent in exe.parents:                      # macOS: beside fiqhboard.app, not inside it
        if parent.suffix == ".app":
            base = parent.parent
            break
    folder = base / PORTABLE
    return folder if folder.is_dir() else None


def data_dir() -> Path:
    env = os.environ.get("FIQHBOARD_DATA_DIR")
    portable = portable_dir()
    if env:
        path = Path(env).expanduser()
    elif portable:
        path = portable
    elif sys.platform == "win32":
        path = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "fiqhboard"
    elif sys.platform == "darwin":
        path = Path.home() / "Library" / "Application Support" / "fiqhboard"
    else:
        path = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "fiqhboard"
    return path


def settings_path() -> Path:
    return data_dir() / "settings.json"


def _read() -> dict:
    try:
        data = json.loads(settings_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write(data: dict) -> None:
    path = settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(path)


def validate(key: str, value):
    if key not in DEFAULTS:
        raise ConfigError(f"unknown setting: {key}")
    if key == "view.theme":
        if value not in THEMES:
            raise ConfigError(f"{key} must be one of: {', '.join(THEMES)}")
        return value
    if key == "view.text_scale":
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ConfigError(f"{key} must be a number") from None
        if not 0.8 <= number <= 1.6:
            raise ConfigError(f"{key} must be between 0.8 and 1.6")
        return round(number, 2)
    if key == "view.ui_language":
        if value not in UI_LANGUAGES:
            raise ConfigError(f"{key} must be one of: {', '.join(UI_LANGUAGES)}")
        return value
    if key == "view.arabic_scale":
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ConfigError(f"{key} must be a number") from None
        if not 0.8 <= number <= 1.6:
            raise ConfigError(f"{key} must be between 0.8 and 1.6")
        return round(number, 2)
    if key == "view.start":
        if value not in ("home", "last"):
            raise ConfigError(f"{key} must be home or last")
        return value
    if key == "state.last":
        return str(value or "")
    if key == "data.folder":
        if value in ("", None, "default"):
            return ""
        path = Path(str(value)).expanduser()
        if not (path / "catalog.json").is_file():
            raise ConfigError(f"{key}: {path} has no catalog.json (a fiqhboard data folder has one)")
        return str(path.resolve())
    if key == "content.language":
        if value not in CONTENT_LANGUAGES:
            raise ConfigError(f"{key} must be one of: {', '.join(CONTENT_LANGUAGES)}")
        return value
    return value


def ui_language() -> str:
    """The interface language to use now: the setting, or for "system" the computer's language if fiqhboard has
    it (Turkish, Arabic), else English."""
    value = get("view.ui_language")
    if value != "system":
        return value
    import locale

    for name in (os.environ.get("LC_ALL"), os.environ.get("LC_MESSAGES"), os.environ.get("LANG"),
                 (locale.getlocale()[0] or "")):
        code = (name or "").split("_")[0].split(".")[0].lower()
        if code in CONTENT_LANGUAGES:
            return code
        if code.startswith("turkish"):
            return "tr"
        if code.startswith("arabic"):
            return "ar"
    return "en"


def bookmarks_path() -> Path:
    return data_dir() / "bookmarks.json"


def get(key: str):
    if key not in DEFAULTS:
        raise ConfigError(f"unknown setting: {key}")
    value = _read().get(key)
    if value is None:
        return DEFAULTS[key]
    try:
        return validate(key, value)
    except ConfigError:
        return DEFAULTS[key]


def set(key: str, value) -> None:    # noqa: A001 — the natural name for a settings module
    value = validate(key, value)
    data = _read()
    if value == DEFAULTS[key]:
        data.pop(key, None)
    else:
        data[key] = value
    _write(data)
