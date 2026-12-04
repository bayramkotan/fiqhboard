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


def _read() -> list[dict]:
    try:
        data = json.loads(config.bookmarks_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = data.get("items") if isinstance(data, dict) else None
    return [i for i in items or [] if isinstance(i, dict) and i.get("topic") and i.get("question")]


def _write(items: list[dict]) -> None:
    path = config.bookmarks_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"format": 1, "items": items}, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def items() -> list[Bookmark]:
    return [Bookmark(i["topic"], i["question"], i.get("note", ""), i.get("added", "")) for i in _read()]


def has(topic: str, question: str) -> bool:
    return any(i["topic"] == topic and i["question"] == question for i in _read())


def add(topic: str, question: str, note: str = "") -> bool:
    """False when it was already saved (its note is then left as it is unless a note is given)."""
    data = _read()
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
    data = _read()
    kept = [i for i in data if not (i["topic"] == topic and i["question"] == question)]
    if len(kept) == len(data):
        return False
    _write(kept)
    return True


def toggle(topic: str, question: str) -> bool:
    """True when it is saved afterwards."""
    if has(topic, question):
        remove(topic, question)
        return False
    add(topic, question)
    return True


def set_note(topic: str, question: str, note: str) -> None:
    data = _read()
    for i in data:
        if i["topic"] == topic and i["question"] == question:
            i["note"] = note
            break
    else:
        data.append({"topic": topic, "question": question, "note": note,
                     "added": datetime.date.today().isoformat()})
    _write(data)


def export_to(path) -> int:
    """Write every saved question (with its note) to a file anyone can import; returns how many."""
    from pathlib import Path

    data = _read()
    Path(path).write_text(json.dumps({"format": 1, "app": "fiqhboard", "items": data}, ensure_ascii=False, indent=2),
                          encoding="utf-8")
    return len(data)


def import_from(path) -> tuple[int, int]:
    """Add the saved questions of an exported file; a question already saved keeps its note unless it had none.
    Returns (added, updated)."""
    from pathlib import Path

    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    incoming = raw.get("items") if isinstance(raw, dict) else None
    if not isinstance(incoming, list):
        raise ValueError("not a fiqhboard bookmarks file (no \"items\" list)")
    data = _read()
    added = updated = 0
    for i in incoming:
        if not (isinstance(i, dict) and i.get("topic") and i.get("question")):
            continue
        mine = next((m for m in data if m["topic"] == i["topic"] and m["question"] == i["question"]), None)
        if mine is None:
            data.append({"topic": i["topic"], "question": i["question"], "note": i.get("note", ""),
                         "added": i.get("added") or datetime.date.today().isoformat()})
            added += 1
        elif i.get("note") and not mine.get("note"):
            mine["note"] = i["note"]
            updated += 1
    _write(data)
    return added, updated
