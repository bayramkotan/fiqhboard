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

THEMES = ("system", "light", "dark", "paper", "slate", "emerald", "midnight", "contrast")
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
}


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
