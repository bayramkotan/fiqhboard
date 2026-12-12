"""Saved questions, each with the reader's own note. Qt-free: the window's star and `fqb bookmark` share them.

Kept in bookmarks.json in the data folder (next to settings.json), written atomically:

    {"format": 1, "items": [{"topic": "wudu.obligatory", "question": "niyya", "note": "", "added": "2026-12-03"}]}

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

    return [Bookmark(i["topic"], i["question"], text(i.get("note")), text(i.get("added"))) for i in _read()]


def has(topic: str, question: str) -> bool:
    return any(i["topic"] == topic and i["question"] == question for i in _read())


def add(topic: str, question: str, note: str = "") -> bool:
    """False when it was already saved (its note is then left as it is unless a note is given)."""
    with config.locked(config.bookmarks_path()):
        data = _read(strict=True)
        for i in data:
            if i["topic"] == topic and i["question"] == question:
                if note:
                    i["note"] = note
                    _write(data)
                return False
        data.append({"topic": topic, "question": question, "note": note,
                     "added": datetime.date.today().isoformat()})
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
    """Add the saved questions of an exported file; a question already saved keeps its note unless it had none.
    Returns (added, updated)."""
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
            mine = next((m for m in data if m["topic"] == i["topic"] and m["question"] == i["question"]), None)
            if mine is None:
                added_on = i.get("added") if isinstance(i.get("added"), str) else ""
                data.append({"topic": i["topic"], "question": i["question"], "note": note,
                             "added": added_on or datetime.date.today().isoformat()})
                added += 1
            elif note and not mine.get("note"):
                mine["note"] = note
                updated += 1
        _write(data)
    return added, updated
