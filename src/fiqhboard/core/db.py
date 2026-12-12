"""The data as one SQLite file — the form the web and mobile versions (W1, MOB1) and other programs read, with a
full-text index folded as isnady folds Arabic (core/normalize.py). The application itself reads the JSON folder
(it is small and the validator works on it); this file is built from it:

    fqb db build [-o fiqhboard.db]      fqb db info fiqhboard.db

Tables: schools, bases, works, evidence, terms, school_terms, topics, questions, answers, positions,
position_sources, other_views, diagrams; search (FTS5: kind, key, folded text). PRAGMA user_version = SCHEMA.
Qt-free.
"""

import json
import sqlite3
from pathlib import Path

from fiqhboard import __version__
from fiqhboard.core.diagram import raw_node
from fiqhboard.core.data import SCHOOL_IDS, Data
from fiqhboard.core.normalize import normalize

SCHEMA = 1

DDL = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE schools (id TEXT PRIMARY KEY, name TEXT, eponym TEXT);
CREATE TABLE bases (id TEXT PRIMARY KEY, latin TEXT, ar TEXT, school TEXT);
CREATE TABLE works (id TEXT PRIMARY KEY, school TEXT, title TEXT, title_ar TEXT, author TEXT, author_ar TEXT,
                    died INTEGER);
CREATE TABLE evidence (id TEXT PRIMARY KEY, kind TEXT, ref TEXT, ar TEXT, text TEXT);
CREATE TABLE terms (id TEXT PRIMARY KEY, latin TEXT, ar TEXT, kind TEXT, root TEXT, def TEXT, see TEXT);
CREATE TABLE school_terms (school TEXT, term TEXT REFERENCES terms(id), def TEXT, PRIMARY KEY (school, term));
CREATE TABLE topics (id TEXT PRIMARY KEY, ord INTEGER, path TEXT, title TEXT, lead TEXT);
CREATE TABLE questions (topic TEXT REFERENCES topics(id), id TEXT, ord INTEGER, text TEXT, ordered INTEGER,
                        terms TEXT, evidence TEXT, PRIMARY KEY (topic, id));
CREATE TABLE answers (topic TEXT, question TEXT, id TEXT, ord INTEGER, label TEXT, PRIMARY KEY (topic, question, id));
CREATE TABLE positions (topic TEXT, question TEXT, school TEXT, answer TEXT, term TEXT, basis TEXT, status TEXT,
                        note TEXT, PRIMARY KEY (topic, question, school));
CREATE TABLE position_sources (topic TEXT, question TEXT, school TEXT, view INTEGER, work TEXT REFERENCES works(id),
                               vol TEXT, page TEXT);
CREATE TABLE other_views (topic TEXT, question TEXT, school TEXT, view INTEGER, answer TEXT, term TEXT, basis TEXT,
                          note TEXT, PRIMARY KEY (topic, question, school, view));
CREATE TABLE diagrams (id TEXT PRIMARY KEY, title TEXT, status TEXT, body TEXT);
CREATE VIRTUAL TABLE search USING fts5(kind UNINDEXED, key UNINDEXED, text);
CREATE INDEX positions_by_school ON positions (school, answer);
"""


def _j(value) -> str | None:
    return None if value is None else json.dumps(value, ensure_ascii=False)


def _flat(value) -> str:
    if isinstance(value, dict):
        return " ".join(v if isinstance(v, str) else " ".join(v) for v in value.values())
    return value or ""


def build(data: Data, path: str | Path) -> dict:
    path = Path(path)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    try:
        con.executescript(DDL)
        con.execute(f"PRAGMA user_version = {SCHEMA}")
        con.executemany("INSERT INTO meta VALUES (?, ?)", [("app", "fiqhboard"), ("version", __version__),
                                                           ("status", data.status), ("source", data.folder)])
        con.executemany("INSERT INTO schools VALUES (?, ?, ?)",
                        [(s["id"], _j(s["name"]), _j(s.get("eponym"))) for s in data.schools])
        con.executemany("INSERT INTO bases VALUES (?, ?, ?, ?)",
                        [(k, b["latin"], b["ar"], b.get("school")) for k, b in data.bases.items()])
        con.executemany("INSERT INTO works VALUES (?, ?, ?, ?, ?, ?, ?)",
                        [(w["id"], w["school"], w["title"], w["title_ar"], w["author"], w["author_ar"], w["died"])
                         for w in data.works.values()])
        con.executemany("INSERT INTO evidence VALUES (?, ?, ?, ?, ?)",
                        [(e["id"], e["kind"], _j(e["ref"]), e["ar"], _j(e.get("text"))) for e in data.evidence.values()])
        con.executemany("INSERT INTO terms VALUES (?, ?, ?, ?, ?, ?, ?)",
                        [(g["id"], g["latin"], g["ar"], g["kind"], g.get("root"), _j(g["def"]), _j(g.get("see")))
                         for g in data.glossary.values()])
        con.executemany("INSERT INTO school_terms VALUES (?, ?, ?)",
                        [(s, tid, _j(d)) for s in SCHOOL_IDS for tid, d in data.school_terms[s].items()])
        search = []
        for ti, t in enumerate(data.topics):
            con.execute("INSERT INTO topics VALUES (?, ?, ?, ?, ?)", (t.id, ti, _j(t.path), _j(t.title), _j(t.lead)))
            search.append(("topic", t.id, normalize(_flat(t.title) + " " + _flat(t.lead))))
            for qi, q in enumerate(t.questions):
                con.execute("INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?)",
                            (t.id, q.id, qi, _j(q.text), int(q.ordered), _j(list(q.terms)), _j(list(q.evidence))))
                con.executemany("INSERT INTO answers VALUES (?, ?, ?, ?, ?)",
                                [(t.id, q.id, a.id, ai, _j(a.label)) for ai, a in enumerate(q.answers)])
                notes = []
                for s in SCHOOL_IDS:
                    p = q.positions[s]
                    con.execute("INSERT INTO positions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                (t.id, q.id, s, p.answer, p.term, p.basis, p.status, _j(p.note)))
                    for vi, view in enumerate((p, *p.other)):
                        if vi:
                            con.execute("INSERT INTO other_views VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                        (t.id, q.id, s, vi, view.answer, view.term, view.basis, _j(view.note)))
                        con.executemany("INSERT INTO position_sources VALUES (?, ?, ?, ?, ?, ?, ?)",
                                        [(t.id, q.id, s, vi, src.get("work"), src.get("vol"), src.get("page"))
                                         for src in view.sources])
                        notes.append(_flat(view.note))
                search.append(("question", f"{t.id}/{q.id}",
                               normalize(" ".join([_flat(q.text)] + [_flat(a.label) for a in q.answers] + notes))))
        for d in data.diagrams:
            con.execute("INSERT INTO diagrams VALUES (?, ?, ?, ?)",
                        (d.id, _j(d.title), d.status,
                         _j({"lead": d.lead, "evidence": list(d.evidence),
                             "trees": {s: {"root": raw_node(root), "sources": d.sources.get(s, [])}
                                       for s, root in d.trees.items()}})))
        for g in data.glossary.values():
            senses = " ".join(_flat(data.school_terms[s].get(g["id"])) for s in SCHOOL_IDS)
            search.append(("term", g["id"], normalize(" ".join([g["latin"], g["ar"], _flat(g["def"]), senses]))))
        for e in data.evidence.values():
            search.append(("evidence", e["id"], normalize(" ".join([e["ar"], _flat(e["ref"]), _flat(e.get("text"))]))))
        for w in data.works.values():
            search.append(("work", w["id"], normalize(" ".join([w["title"], w["title_ar"], w["author"],
                                                                  w["author_ar"]]))))
        con.executemany("INSERT INTO search VALUES (?, ?, ?)", search)
        con.commit()
        return info(con)
    finally:
        con.close()


def info(con_or_path) -> dict:
    con = sqlite3.connect(con_or_path) if isinstance(con_or_path, (str, Path)) else con_or_path
    try:
        counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                  for t in ("topics", "questions", "positions", "terms", "works", "evidence", "diagrams", "search")}
        counts["schema"] = con.execute("PRAGMA user_version").fetchone()[0]
        counts["version"] = (con.execute("SELECT value FROM meta WHERE key='version'").fetchone() or [None])[0]
        return counts
    finally:
        if con is not con_or_path:
            con.close()


def search(path: str | Path, query: str, limit: int = 20) -> list[tuple[str, str]]:
    """(kind, key) of the rows whose folded text holds every word of the query (prefix match)."""
    words = [w for w in normalize(query).split() if w]
    if not words:
        return []
    match = " ".join('"' + w.replace('"', "") + '"*' for w in words)
    con = sqlite3.connect(path)
    try:
        return con.execute("SELECT kind, key FROM search WHERE search MATCH ? LIMIT ?", (match, limit)).fetchall()
    finally:
        con.close()
