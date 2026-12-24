"""The comparison data, without Qt (the window and the command line read the same thing).

The data is a folder in format 1 (see core/validate.py for its shape); the validator checks it first and the
folder is not read if it finds an error. The bundled folder assets/data/ is the pilot: two topics on wudu,
every position a draft. The fiqhboard-data repository and the SQLite cache come next, in the same format.

    topic → questions → one position per school: an answer (one of the question's own answers), the school's
            own term (from its own dictionary), the basis it rests on, its sources, and other views.
"""

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from fiqhboard.core.validate import SCHOOLS, validate

DATA_DIR = Path(__file__).resolve().parent.parent / "assets" / "data"
FIGURES = "figures.json"   # optional, beside catalog.json: the drawings at the head of a topic
SCHOOL_IDS = SCHOOLS
LANGUAGES = ("en", "tr", "ar")


def pick(value, lang: str) -> str:
    """One language from a {en, tr, ar} dict, falling back to English (evidence has no Arabic 'text')."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return value.get(lang) or value.get("en") or next(iter(value.values()), "")


@dataclass(frozen=True)
class Answer:
    id: str
    label: dict


@dataclass(frozen=True)
class Position:
    school: str
    answer: str
    term: str | None          # a term id from the school's own dictionary
    basis: str                # a bases id
    sources: tuple            # ({work, vol, page}, ...)
    status: str
    note: dict | None = None
    other: tuple = ()         # other views inside the school: (Position, ...)


@dataclass(frozen=True)
class Question:
    id: str
    text: dict
    answers: tuple
    positions: dict           # school id → Position
    terms: tuple = ()
    evidence: tuple = ()
    ordered: bool = False     # the answers form a scale, in this order

    def answer(self, answer_id: str) -> Answer | None:
        return next((a for a in self.answers if a.id == answer_id), None)


@dataclass(frozen=True)
class Topic:
    id: str
    path: dict
    title: dict
    lead: dict
    questions: tuple = field(default_factory=tuple)


@dataclass(frozen=True, eq=False)       # compared and hashed by identity: one loaded folder, cached by search
class Data:
    status: str
    note: dict
    schools: tuple            # raw dicts, in SCHOOL_IDS order
    bases: dict
    works: dict               # id → dict
    evidence: dict            # id → dict
    glossary: dict            # id → dict (in file order)
    school_terms: dict        # school → {term id → the school's own definition}
    topics: tuple
    folder: str = ""
    diagrams: tuple = ()      # core.diagram.Diagram, in catalog order
    usul: dict | None = None  # the sources-of-law matrix (usul.json), raw
    scholars: object = None   # core.scholars.Scholars (scholars.json), or None
    figures: tuple = ()       # raw dicts from figures.json (id, topic, svg, caption), in file order

    def figures_for(self, topic_id: str) -> list:
        """The drawings shown at the head of a topic, in file order."""
        return [f for f in self.figures if f.get("topic") == topic_id]

    def topic(self, topic_id: str) -> Topic | None:
        return next((t for t in self.topics if t.id == topic_id), None)

    def diagram(self, diagram_id: str):
        return next((d for d in self.diagrams if d.id == diagram_id), None)

    def school(self, school_id: str) -> dict:
        for s in self.schools:
            if s["id"] == school_id:
                return s
        raise KeyError(f"no school {school_id!r} (the four: {', '.join(SCHOOL_IDS)})")


class DataError(ValueError):
    def __init__(self, report) -> None:
        self.report = report
        lines = [str(i) for i in report.errors[:10]]
        more = len(report.errors) - len(lines)
        super().__init__(f"the data in {report.root} has {len(report.errors)} error(s):\n  " + "\n  ".join(lines)
                         + (f"\n  … and {more} more (fqb validate {report.root})" if more > 0 else ""))


def _read(folder: Path, rel: str):
    return json.loads((folder / rel).read_text(encoding="utf-8"))


def _position(school: str, raw: dict, status: str) -> Position:
    return Position(school=school, answer=raw["answer"], term=raw.get("term"), basis=raw.get("basis", ""),
                    sources=tuple(raw.get("sources", ())), status=status, note=raw.get("note"),
                    other=tuple(_position(school, o, status) for o in raw.get("other_views", ())))


def data_folder() -> Path:
    """The data the window and the command line read: the setting data.folder (a fiqhboard-data clone, say);
    else the data downloaded from fiqhboard-data into the data folder (core.sync, as in isnady);
    else the data bundled with the application."""
    from fiqhboard import config
    from fiqhboard.core import sync

    chosen = config.get("data.folder")
    if chosen:
        return Path(chosen).expanduser()
    return sync.folder() if sync.usable() else DATA_DIR


def load(folder: str | None = None) -> Data:
    if folder:
        return _load(str(Path(folder).expanduser()))
    path = data_folder()
    try:
        return _load(str(path))
    except DataError:
        from fiqhboard.core import sync

        if path == sync.folder():                       # a downloaded copy that no longer loads: the bundled data
            return _load(str(DATA_DIR))
        raise


@lru_cache(maxsize=4)
def _load(folder: str) -> Data:
    from fiqhboard.core import diagram as _diagram
    from fiqhboard.core import scholars as _scholars

    root = Path(folder)
    report = validate(root)
    if not report.ok:
        raise DataError(report)
    cat = _read(root, "catalog.json")
    topics = []
    for rel in cat["topics"]:
        t = _read(root, rel)
        questions = []
        for q in t["questions"]:
            positions = {s: _position(s, q["positions"][s], q["positions"][s].get("status", "draft"))
                         for s in SCHOOL_IDS}
            questions.append(Question(q["id"], q["text"], tuple(Answer(a["id"], a["label"]) for a in q["answers"]),
                                      positions, tuple(q.get("terms", ())), tuple(q.get("evidence", ())),
                                      bool(q.get("ordered", False))))
        topics.append(Topic(t["id"], t["path"], t["title"], t.get("lead", {}), tuple(questions)))
    school_terms = {s: {t["id"]: t["def"] for t in _read(root, f"terms/{s}.json")["terms"]} for s in SCHOOL_IDS}
    return Data(status=cat.get("status", "draft"), note=cat.get("note", {}),
                schools=tuple(sorted(cat["schools"], key=lambda s: SCHOOL_IDS.index(s["id"]))),
                bases=cat.get("bases", {}), works={w["id"]: w for w in _read(root, "works.json")},
                evidence={e["id"]: e for e in _read(root, "evidence.json")},
                glossary={g["id"]: g for g in _read(root, "terms/general.json")},
                school_terms=school_terms, topics=tuple(topics), folder=str(root),
                diagrams=tuple(_diagram.parse(_read(root, rel)) for rel in cat.get("diagrams") or ()),
                usul=_read(root, cat["usul"]) if cat.get("usul") else None,
                scholars=_scholars.Scholars.from_raw(_read(root, cat["scholars"])) if cat.get("scholars") else None,
                figures=tuple(_read(root, FIGURES)["figures"]) if (root / FIGURES).is_file() else ())


def cite(data: Data, sources) -> str:
    """'al-Qudūrī, al-Mukhtaṣar' plus volume and page when known; several sources joined by '; '."""
    if isinstance(sources, dict):
        sources = (sources,)
    out = []
    for source in sources:
        work = data.works.get(source.get("work", ""))
        if not work:
            continue
        text = f"{work['author']}, {work['title']}"
        vol, page = source.get("vol"), source.get("page")
        if page:
            text += f", {vol}/{page}" if vol else f", p. {page}"
        elif vol:
            text += f", vol. {vol}"
        out.append(text)
    return "; ".join(out)


def checked(position: Position) -> bool:
    """Every source gives its page."""
    return bool(position.sources) and all(s.get("page") for s in position.sources)
