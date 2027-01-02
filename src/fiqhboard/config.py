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
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

THEMES = ("system", "light", "dark", "paper", "slate", "emerald", "midnight", "contrast",
          "sand", "rose", "ocean", "olive", "coffee", "ink")
DARK_THEMES = ("dark", "midnight", "contrast", "coffee", "ink")   # gui/theme.py's dark ones; the rest are light
ANSWER_PALETTES = ("classic", "colorblind", "soft", "mono")
# the colours a reader may set for every light theme and for every dark one (Preferences → Colours, as isnady's)
COLOR_TOKENS = ("window", "surface", "border", "ink", "muted", "lapis", "gold", "sidebar", "sidebar_ink")
CONTENT_LANGUAGES = ("en", "tr", "ar")
UI_LANGUAGES = ("system", "en", "tr", "ar", "fa", "ur", "de", "fr", "es", "pt", "ru", "id", "ms", "az", "uz", "bn", "bs", "sq", "kk", "sw")

DEFAULTS = {
    "view.theme": "system",
    "view.text_scale": 1.0,
    "view.ui_language": "system",        # the interface: menus, pages, buttons ("system": the computer's language)
    "content.language": "en",            # the content: questions, answers, notes, definitions
    "data.folder": "",                   # the comparison data: "" = the data bundled with fiqhboard
    "view.arabic_scale": 1.0,            # Arabic text relative to the rest (Amiri reads small at the same size)
    "view.start": "home",                # what the window opens on: "home" or "last" (the last row read)
    "state.last": "",                    # the last topic/question read, for view.start = last
    "view.theme_light": "light",         # with view.theme = system: the theme while the desktop is light …
    "view.theme_dark": "dark",           # … and while it is dark
    "view.answer_palette": "classic",    # the colours of the answers in a row (colorblind: told apart without red/green)
    "ui.family": "",                     # the interface font ("" = the system's)
    "ui.size": 0,                        # its size in points (0 = the system's)
    "reading.family": "",                # questions, answers, notes, definitions ("" = the interface font)
    "arabic.family": "Amiri",            # every Arabic text: terms, verses, hadith, the books
    "reading.book_size": 17,             # a book's Arabic text in the reader, in points (12–30)
    "reading.book_line": 170,            # its line height, in percent (120–240)
    "window.maximized": False,           # open the window maximized
    "window.remember": True,             # open it where and as large as it was closed
    "window.geometry": "",               # (kept by the window: its place and size when it was closed)
    "data.auto_update": True,            # fetch the newest data from fiqhboard-data on start (at most once a day)
}
for _scheme in ("light", "dark"):
    for _token in COLOR_TOKENS:
        DEFAULTS[f"colors.{_scheme}.{_token}"] = ""      # "" = the theme's own colour


class StoreError(OSError):
    """A file fiqhboard keeps (settings.json, bookmarks.json) is there but cannot be read: it is never written over."""


def read_json(path: Path, default):
    """The file's JSON; `default` when there is no file. A file that is there but cannot be read or parsed (a
    half-written file, a sync conflict copy) raises StoreError, so nobody writes an empty one over it."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return default
    except OSError as error:
        raise StoreError(f"{path} cannot be read ({error.strerror or error}); it is left as it is") from None
    try:
        return json.loads(text)
    except ValueError as error:
        raise StoreError(f"{path} is not valid JSON ({error}); fiqhboard will not write over it — "
                         f"fix it, or move it away to start again") from None


def write_json(path: Path, data) -> None:
    """Written beside the file under a name of its own, then moved over it: a reader sees the old file or the new
    one, never half of one, and two writers never publish each other's file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


@contextmanager
def locked(path: Path, timeout: float = 10.0):
    """Hold path.lock while reading and writing path, so the window and fqb never lose each other's changes.
    A lock left behind by a process that died is taken over after 30 seconds."""
    lock = path.with_name(path.name + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > 30:
                    lock.unlink(missing_ok=True)
                    continue
            except OSError:
                continue
            if time.monotonic() > deadline:
                raise StoreError(f"{path} is being written by another fiqhboard ({lock} exists)") from None
            time.sleep(0.01)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


class ConfigError(ValueError):
    pass


PORTABLE = "fiqhboard-portable"


_PORTABLE: list = []      # [the answer of portable_dir], once per run: the program does not move while it runs


def portable_dir() -> Path | None:
    """The desktop applications are portable: a folder named fiqhboard-portable beside the .exe, the AppImage or
    the .app keeps the settings and saved questions there (fiqhboard on a USB stick). None when there is none."""
    if not getattr(sys, "frozen", False):
        return None
    if not _PORTABLE:
        _PORTABLE.append(_find_portable())
    return _PORTABLE[0]


def _find_portable() -> Path | None:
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


_CACHE: dict = {}         # path → (modified time, size, settings): the window asks for settings hundreds of times


def _read(strict: bool = False) -> dict:
    """The settings; an unreadable settings.json reads as the defaults, and (strict) refuses to be written over.

    Read from disk only when the file changed since the last read (its time or size), so asking for a setting does
    not open the file each time — on Windows every opening is also looked at by the virus scanner."""
    path = settings_path()
    try:
        st = path.stat()
        stamp = (st.st_mtime_ns, st.st_size)
    except OSError:
        stamp = None
    if not strict and stamp is not None:
        hit = _CACHE.get(str(path))
        if hit and hit[0] == stamp:
            return dict(hit[1])
    try:
        data = read_json(path, {})
    except StoreError:
        if strict:
            raise
        return {}
    data = data if isinstance(data, dict) else {}
    if stamp is not None:
        _CACHE[str(path)] = (stamp, dict(data))
    return data


def _write(data: dict) -> None:
    _CACHE.pop(str(settings_path()), None)
    write_json(settings_path(), data)
    _CACHE.pop(str(settings_path()), None)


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
    if key in ("view.theme_light", "view.theme_dark"):
        allowed = DARK_THEMES if key == "view.theme_dark" else tuple(k for k in THEMES[1:] if k not in DARK_THEMES)
        if value not in allowed:
            raise ConfigError(f"{key} must be one of: {', '.join(allowed)}")
        return value
    if key == "view.answer_palette":
        if value not in ANSWER_PALETTES:
            raise ConfigError(f"{key} must be one of: {', '.join(ANSWER_PALETTES)}")
        return value
    if key in ("ui.family", "reading.family", "arabic.family", "window.geometry"):
        text = str(value or "").strip()
        if key != "window.geometry" and len(text) > 80:
            raise ConfigError(f"{key} is a font name (at most 80 characters)")
        return text or ("Amiri" if key == "arabic.family" else "")
    if key == "ui.size":
        try:
            number = int(float(value))
        except (TypeError, ValueError):
            raise ConfigError(f"{key} must be a whole number") from None
        if number != 0 and not 7 <= number <= 16:
            raise ConfigError(f"{key} must be 0 (the system's size) or between 7 and 16")
        return number
    if key in ("reading.book_size", "reading.book_line"):
        low, high = (12, 30) if key == "reading.book_size" else (120, 240)
        try:
            number = int(float(value))
        except (TypeError, ValueError):
            raise ConfigError(f"{key} must be a whole number") from None
        if not low <= number <= high:
            raise ConfigError(f"{key} must be between {low} and {high}")
        return number
    if key in ("window.maximized", "window.remember", "data.auto_update"):
        if isinstance(value, bool):
            return value
        text = str(value).strip().lower()
        if text in ("1", "true", "yes", "on"):
            return True
        if text in ("0", "false", "no", "off"):
            return False
        raise ConfigError(f"{key} must be true or false")
    if key.startswith("colors."):
        text = str(value or "").strip()
        if text in ("", "default"):
            return ""
        if len(text) == 7 and text[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in text[1:]):
            return text.upper()
        raise ConfigError(f"{key} must be a colour as #RRGGBB, or default")
    if key == "content.language":
        if value not in CONTENT_LANGUAGES:
            raise ConfigError(f"{key} must be one of: {', '.join(CONTENT_LANGUAGES)}")
        return value
    return value


def ui_language() -> str:
    """The interface language to use now: the setting, or for "system" the computer's language if fiqhboard has
    it (one of its nineteen), else English."""
    value = get("view.ui_language")
    if value != "system":
        return value
    import locale

    for name in (os.environ.get("LC_ALL"), os.environ.get("LC_MESSAGES"), os.environ.get("LANG"),
                 (locale.getlocale()[0] or "")):
        code = (name or "").split("_")[0].split(".")[0].lower()
        if code in UI_LANGUAGES and code != "system":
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
    with locked(settings_path()):
        data = _read(strict=True)
        if value == DEFAULTS[key]:
            data.pop(key, None)
        else:
            data[key] = value
        _write(data)


# The groups Preferences resets with one button each ("Reset appearance", as isnady's), and `fqb config --reset GROUP`.
GROUPS = {
    "appearance": ("view.theme", "view.theme_light", "view.theme_dark", "view.answer_palette", "view.text_scale",
                   "view.arabic_scale", "ui.family", "ui.size", "reading.family", "arabic.family",
                   "reading.book_size", "reading.book_line", *[k for k in DEFAULTS if k.startswith("colors.")]),
    "colors": tuple(k for k in DEFAULTS if k.startswith("colors.")),
    "fonts": ("ui.family", "ui.size", "reading.family", "arabic.family", "view.text_scale", "view.arabic_scale",
              "reading.book_size", "reading.book_line"),
    "window": ("window.maximized", "window.remember", "window.geometry", "view.start"),
}
_PRIVATE = ("state.last", "window.geometry", "data.folder")     # kept out of an exported file: they belong to one computer


def reset(keys) -> list[str]:
    """Back to the defaults: the given keys, a group name from GROUPS, or "all". Returns the keys reset."""
    if isinstance(keys, str):
        keys = tuple(DEFAULTS) if keys == "all" else GROUPS.get(keys, (keys,))
    keys = list(dict.fromkeys(k for k in keys if k in DEFAULTS))
    with locked(settings_path()):
        data = _read(strict=True)
        for key in keys:
            data.pop(key, None)
        _write(data)
    return keys


def export_settings(path) -> int:
    """Write the settings that differ from the defaults to a JSON file (not the ones tied to this computer)."""
    data = {k: get(k) for k in DEFAULTS if k not in _PRIVATE and get(k) != DEFAULTS[k]}
    Path(path).write_text(json.dumps({"fiqhboard-settings": 1, "settings": data}, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    return len(data)


def import_settings(path) -> list[str]:
    """Read a file written by export_settings. Every value is checked first; if one is wrong nothing is changed."""
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ConfigError(f"{path}: cannot be read ({error})") from None
    if not isinstance(raw, dict) or raw.get("fiqhboard-settings") != 1 or not isinstance(raw.get("settings"), dict):
        raise ConfigError(f"{path}: not a fiqhboard settings file")
    checked = {}
    for key, value in raw["settings"].items():
        if key in _PRIVATE:
            continue
        checked[key] = validate(key, value)          # raises ConfigError, naming the key, before anything is written
    with locked(settings_path()):
        data = _read(strict=True)
        for key, value in checked.items():
            if value == DEFAULTS[key]:
                data.pop(key, None)
            else:
                data[key] = value
        _write(data)
    return list(checked)
