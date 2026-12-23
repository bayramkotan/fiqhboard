"""Saved questions, each with the reader's own note. Qt-free: the window's star and `fqb bookmark` share them.

Kept in bookmarks.json in the data folder (next to settings.json), written atomically:

    {"format": 1, "items": [{"topic": "wudu.obligatory", "question": "niyya", "note": "", "added": "2026-12-03",
                             "folder": "ablution"}]}

A folder is a plain name the reader gives; "" (or none) means the question is in no folder.

A bookmark whose question no longer exists in the data is kept (the data may come back) and shown as missing.
"""

import datetime
import json
from dataclasses import dataclass

from fiqhboard import config


@dataclass(frozen=True)
class Bookmark:
    topic: str
    question: str
    note: str = ""
    added: str = ""
    folder: str = ""

    @property
    def key(self) -> str:
        return f"{self.topic}/{self.question}"


def _read(strict: bool = False) -> list[dict]:
    """The saved questions. A bookmarks.json that is there but cannot be read shows as none, and (strict, before a
    write) raises config.StoreError: writing then would replace every saved question and note with nothing."""
    try:
        data = config.read_json(config.bookmarks_path(), {})
    except config.StoreError:
        if strict:
            raise
        return []
    items = data.get("items") if isinstance(data, dict) else None
    return [i for i in items or [] if isinstance(i, dict) and isinstance(i.get("topic"), str)
            and isinstance(i.get("question"), str) and i["topic"] and i["question"]]


def _write(items: list[dict]) -> None:
    config.write_json(config.bookmarks_path(), {"format": 1, "items": items})


def items() -> list[Bookmark]:
    def text(value) -> str:
        return value if isinstance(value, str) else ""

    return [Bookmark(i["topic"], i["question"], text(i.get("note")), text(i.get("added")), text(i.get("folder")).strip())
            for i in _read()]


def folders() -> list[str]:
    """Every folder name in use, sorted without regard to case."""
    return sorted({b.folder for b in items() if b.folder}, key=str.casefold)


def set_folder(topic: str, question: str, folder: str) -> bool:
    """Put a saved question in a folder ("" takes it out of any); False when it is not saved."""
    folder = " ".join(folder.split())
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        for i in data:
            if i["topic"] == topic and i["question"] == question:
                if (i.get("folder") or "") != folder:
                    if folder:
                        i["folder"] = folder
                    else:
                        i.pop("folder", None)
                    _write(data)
                return True
        return False


def rename_folder(old: str, new: str) -> int:
    """Rename a folder for every question in it (an empty new name empties the folder); returns how many moved."""
    new = " ".join(new.split())
    moved = 0
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        for i in data:
            if (i.get("folder") or "") == old:
                if new:
                    i["folder"] = new
                else:
                    i.pop("folder", None)
                moved += 1
        if moved:
            _write(data)
    return moved


def has(topic: str, question: str) -> bool:
    return any(i["topic"] == topic and i["question"] == question for i in _read())


def add(topic: str, question: str, note: str = "", folder: str = "") -> bool:
    """False when it was already saved (its note and folder are then left as they are unless given)."""
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        for i in data:
            if i["topic"] == topic and i["question"] == question:
                if note or folder:
                    if note:
                        i["note"] = note
                    if folder:
                        i["folder"] = " ".join(folder.split())
                    _write(data)
                return False
        entry = {"topic": topic, "question": question, "note": note, "added": datetime.date.today().isoformat()}
        if folder.strip():
            entry["folder"] = " ".join(folder.split())
        data.append(entry)
        _write(data)
        return True


def remove(topic: str, question: str) -> bool:
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        kept = [i for i in data if not (i["topic"] == topic and i["question"] == question)]
        if len(kept) == len(data):
            return False
        _write(kept)
        return True


def toggle(topic: str, question: str) -> bool:
    """True when it is saved afterwards."""
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        kept = [i for i in data if not (i["topic"] == topic and i["question"] == question)]
        if len(kept) == len(data):
            kept.append({"topic": topic, "question": question, "note": "",
                         "added": datetime.date.today().isoformat()})
        _write(kept)
        return len(kept) > len(data)


def set_note(topic: str, question: str, note: str) -> bool:
    """The note of a saved question; False (and nothing written) when it is not saved — a note typed on the Saved
    page never brings back a question removed meanwhile from the window or fqb."""
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        for i in data:
            if i["topic"] == topic and i["question"] == question:
                if i.get("note", "") != note:
                    i["note"] = note
                    _write(data)
                return True
        return False


def export_to(path) -> int:
    """Write every saved question (with its note) to a file anyone can import; returns how many."""
    from pathlib import Path

    data = _read(strict=True)
    config.write_json(Path(path), {"format": 1, "app": "fiqhboard", "items": data})
    return len(data)


def import_from(path) -> tuple[int, int]:
    """Add the saved questions of an exported file; a question already saved keeps its note (and folder) unless it
    had none. Returns (added, updated)."""
    from pathlib import Path

    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    incoming = raw.get("items") if isinstance(raw, dict) else None
    if not isinstance(incoming, list):
        raise ValueError("not a fiqhboard bookmarks file (no \"items\" list)")
    added = updated = 0
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        for i in incoming:
            if not (isinstance(i, dict) and isinstance(i.get("topic"), str) and isinstance(i.get("question"), str)
                    and i["topic"] and i["question"]):
                continue
            note = i.get("note") if isinstance(i.get("note"), str) else ""
            folder = " ".join(i["folder"].split()) if isinstance(i.get("folder"), str) else ""
            mine = next((m for m in data if m["topic"] == i["topic"] and m["question"] == i["question"]), None)
            if mine is None:
                added_on = i.get("added") if isinstance(i.get("added"), str) else ""
                entry = {"topic": i["topic"], "question": i["question"], "note": note,
                         "added": added_on or datetime.date.today().isoformat()}
                if folder:
                    entry["folder"] = folder
                data.append(entry)
                added += 1
            else:
                changed = False
                if note and not mine.get("note"):
                    mine["note"] = note
                    changed = True
                if folder and not mine.get("folder"):
                    mine["folder"] = folder
                    changed = True
                updated += changed
        _write(data)
    return added, updated
