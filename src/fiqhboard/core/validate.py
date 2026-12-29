"""The validator: a data folder is checked here before anything reads it. No source, no publication.

    fqb validate [FOLDER]        (without a folder: the data bundled with the application)

The folder (format 1, the shape fiqhboard-data will have):

    catalog.json                 format, status, schools, bases, the list of topic files
    works.json                   the books positions are taken from
    evidence.json                verses, hadith, reports, principles
    terms/general.json           every term: transliteration, Arabic, kind, a general definition
    terms/<school>.json          the terms a school uses, each with the school's own definition
    topics/<section>/<id>.json   a topic: its questions, each with the four schools' positions

The checks follow the data rules (Handoff → VERİ MODELİ):
 1. every row is a question every school can answer: its answers are listed, every position picks one of them;
 2. a position's term must be in ITS school's dictionary: a term is never borrowed from another school;
 3. the relied-upon view is named by its basis; other views sit under it, checked the same way;
 4. a position that is not a draft must give a work and a page for each source;
 5. the word ijmāʿ in a note is flagged: ijmāʿ is shown only attributed to the source that claims it.
Errors stop the data from loading; warnings are reported and the data still loads.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

FORMAT = 1
SCHOOLS = ("hanafi", "maliki", "shafii", "hanbali")
LANGS = ("en", "tr", "ar")
STATUSES = ("draft", "reviewed")
TERM_KINDS = ("taklifi", "wadi", "concept", "method")
EVIDENCE_KINDS = ("quran", "hadith", "athar", "principle")
EVIDENCE_ID = {
    "quran": re.compile(r"quran:(\d{1,3}):(\d{1,3})"),
    "hadith": re.compile(r"[a-z_]+:\d+[a-z]?"),
    "athar": re.compile(r"[a-z_]+:\d+[a-z]?"),
    "principle": re.compile(r"principle:[a-z_]+"),
}
IJMA = re.compile(r"ijm[aā]ʿ?|icm[aâ]|إجماع", re.IGNORECASE)

KEYS = {   # allowed keys per object (a misspelt key is an error, not a silently ignored field)
    "catalog": {"format", "status", "note", "schools", "bases", "topics", "diagrams", "usul", "scholars"},
    "usul": {"status", "title", "lead", "rows"},
    "usul_row": {"id", "label", "term", "positions"},
    "usul_cell": {"use", "note"},
    "diagram": {"id", "title", "lead", "status", "trees", "evidence"},
    "tree": {"sources", "root"},
    "dnode_ask": {"id", "ask", "options"},
    "dnode_leaf": {"id", "kind", "ruling", "note"},
    "doption": {"label", "to"},
    "school": {"id", "name", "eponym", "founder", "born", "died", "city", "students", "regions"},
    "basis": {"latin", "ar", "school", "relied"},
    "work": {"id", "school", "title", "title_ar", "author", "author_ar", "died", "openiti", "oir", "oir_url", "edition"},
    "evidence": {"id", "kind", "ref", "ar", "text"},
    "term": {"id", "latin", "ar", "kind", "def", "root", "see"},
    "school_term": {"id", "def"},
    "topic": {"id", "path", "title", "lead", "questions"},
    "question": {"id", "text", "answers", "ordered", "terms", "evidence", "positions"},
    "answer": {"id", "label"},
    "position": {"answer", "term", "basis", "sources", "status", "note", "other_views"},
    "view": {"answer", "term", "basis", "sources", "note"},
    "source": {"work", "vol", "page", "quote", "note"},
}


@dataclass(frozen=True)
class Issue:
    level: str        # "error" | "warning"
    file: str
    where: str
    message: str

    def __str__(self) -> str:
        where = f" {self.where}:" if self.where else ""
        return f"{self.level.upper():7} {self.file}:{where} {self.message}"


class Report:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.issues: list[Issue] = []
        self.counts = {"topics": 0, "questions": 0, "positions": 0, "terms": 0, "works": 0, "evidence": 0,
                       "diagrams": 0, "scholars": 0}

    def error(self, file: str, where: str, message: str) -> None:
        self.issues.append(Issue("error", file, where, message))

    def warn(self, file: str, where: str, message: str) -> None:
        self.issues.append(Issue("warning", file, where, message))

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "warning"]

    @property
    def ok(self) -> bool:
        return not self.errors


# ------------------------------------------------------------------ helpers
def _read(report: Report, rel: str):
    path = report.root / rel
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        report.error(rel, "", "file is missing")
    except (OSError, UnicodeDecodeError) as e:
        report.error(rel, "", f"cannot read: {e}")
    except json.JSONDecodeError as e:
        report.error(rel, f"line {e.lineno}", f"not valid JSON: {e.msg}")
    return None


# The type every known key must have, whatever object it is in: a hand-edited clone of fiqhboard-data with a list
# where an id belongs is one error line, never a traceback (the validator runs before the window can open).
_STR = (str,)
TYPES = {
    **{k: (_STR, "a string") for k in ("id", "answer", "term", "basis", "work", "kind", "status", "latin",
                                       "use", "school", "quote", "oir", "oir_url")},
    **{k: ((str, int), "a string or a number") for k in ("vol", "page")},
    **{k: ((list,), "a list") for k in ("answers", "questions", "sources", "other_views", "terms", "evidence", "see",
                                        "rows", "options", "topics", "diagrams", "schools")},
    **{k: ((dict,), "an object") for k in ("positions", "text", "note", "label", "def", "lead", "path",
                                           "founder", "city", "students", "regions", "bases", "trees")},
    **{k: ((int,), "a whole number") for k in ("born", "died", "died_ah", "format")},
}


def _keys(report, file, where, obj, kind, required=()) -> bool:
    if not isinstance(obj, dict):
        report.error(file, where, f"expected an object, found {type(obj).__name__}")
        return False
    for k in sorted(set(obj) - KEYS[kind]):
        report.error(file, where, f"unknown key {k!r} (allowed: {', '.join(sorted(KEYS[kind]))})")
    ok = True
    for k in required:
        if k not in obj:
            report.error(file, where, f"missing {k!r}")
    for k, v in obj.items():
        if k in TYPES and k in KEYS[kind] and v is not None and (
                not isinstance(v, TYPES[k][0]) or isinstance(v, bool)):
            report.error(file, f"{where}/{k}" if where else k, f"{k} must be {TYPES[k][1]}, "
                                                              f"found {type(v).__name__}")
            ok = False
    return ok


def _id(item) -> str:
    """An object's id for a message, whatever it holds."""
    i = item.get("id") if isinstance(item, dict) else None
    return i if isinstance(i, str) and i else "?"


def _text(report, file, where, value, required_langs=LANGS, warn_only=False) -> None:
    """A {en, tr, ar} text: every language present and not empty."""
    if not isinstance(value, dict):
        report.error(file, where, "expected a text in each language: {\"en\": …, \"tr\": …, \"ar\": …}")
        return
    for lang in sorted(set(value) - set(LANGS)):
        report.error(file, where, f"unknown language {lang!r}")
    for lang in required_langs:
        v = value.get(lang)
        if not isinstance(v, (str, list)) or not v:
            (report.warn if warn_only else report.error)(file, where, f"no {lang} text")


def _unique(report, file, where, items, what) -> set:
    seen, ids = set(), set()
    for item in items:
        i = item.get("id") if isinstance(item, dict) else None
        if not isinstance(i, str) or not i:
            report.error(file, where, f"a {what} without an id")
            continue
        if i in seen:
            report.error(file, where, f"{what} id {i!r} appears twice")
        seen.add(i)
        ids.add(i)
    return ids


# ------------------------------------------------------------------ parts
def _catalog(report: Report):
    f = "catalog.json"
    cat = _read(report, f)
    if cat is None or not _keys(report, f, "", cat, "catalog", ("format", "schools", "topics")):
        return None
    if cat.get("format") != FORMAT:
        report.error(f, "format", f"this fiqhboard reads format {FORMAT}, the folder is format {cat.get('format')!r}")
    if cat.get("status", "draft") not in STATUSES:
        report.error(f, "status", f"status must be one of: {', '.join(STATUSES)}")
    if "note" in cat:
        _text(report, f, "note", cat["note"])
    schools = cat.get("schools") or []
    ids = []
    for s in schools:
        if _keys(report, f, f"schools/{_id(s)}", s, "school",
                 ("id", "name")):
            ids.append(s.get("id"))
            _text(report, f, f"schools/{s.get('id')}/name", s.get("name"))
            for key in ("founder", "city", "students", "regions"):
                if key in s:
                    _text(report, f, f"schools/{s.get('id')}/{key}", s[key])
            for key in ("born", "died"):
                if key in s and not isinstance(s[key], int):
                    report.error(f, f"schools/{s.get('id')}/{key}", "a year of the hijra, as a whole number")
    if sorted(i for i in ids if i) != sorted(SCHOOLS):
        report.error(f, "schools", f"the schools must be exactly: {', '.join(SCHOOLS)}")
    relied: dict = {}
    for key, b in (cat.get("bases") if isinstance(cat.get("bases"), dict) else {}).items():
        if _keys(report, f, f"bases/{key}", b, "basis", ("latin", "ar")):
            if b.get("school") not in (None, *SCHOOLS):
                report.error(f, f"bases/{key}", f"unknown school {b.get('school')!r}")
            if "relied" in b and not isinstance(b["relied"], bool):
                report.error(f, f"bases/{key}/relied", "relied is true (the school's relied-upon view) or false")
            elif b.get("relied"):
                if not b.get("school"):
                    report.error(f, f"bases/{key}", "only a school's own basis can be its relied-upon view")
                elif b["school"] in relied:
                    report.error(f, f"bases/{key}", f"{b['school']} already has a relied-upon basis: "
                                                     f"{relied[b['school']]!r}")
                else:
                    relied[b["school"]] = key
    if not isinstance(cat.get("topics"), list) or not cat.get("topics"):
        report.error(f, "topics", "no topic files listed")
    return cat


def _works(report: Report) -> set:
    f = "works.json"
    works = _read(report, f)
    if not isinstance(works, list):
        if works is not None:
            report.error(f, "", "expected a list of works")
        return set()
    ids = _unique(report, f, "", works, "work")
    for w in works:
        where = f"works/{_id(w)}"
        if not _keys(report, f, where, w, "work", ("id", "school", "title", "title_ar", "author", "author_ar",
                                                       "died")):
            continue
        if w.get("school") not in (None, *SCHOOLS):
            report.error(f, where, f"unknown school {w.get('school')!r} (null for a comparative work)")
        if not isinstance(w.get("died"), int) or not 0 < w.get("died", 0) < 1500:
            report.error(f, where, "died must be the hijri year of the author's death, a number")
        _oir(report, f, where, w)
    report.counts["works"] = len(ids)
    return ids


def _oir(report: Report, f: str, where: str, w: dict) -> None:
    """A work's Open Islamic Repo id and link: oir-NNNNNN, and the link is that id's page."""
    from fiqhboard.core import oir

    if "oir" not in w and "oir_url" not in w:
        return
    if not isinstance(w.get("oir"), str) or not oir.ID.fullmatch(w["oir"]):
        report.error(f, where, f"oir must be an Open Islamic Repo id like oir-000053, not {w.get('oir')!r}")
    elif w.get("oir_url", oir.url(w["oir"])) != oir.url(w["oir"]):
        report.error(f, where, f"oir_url must be {oir.url(w['oir'])}, the page of {w['oir']}")


def _evidence(report: Report) -> set:
    f = "evidence.json"
    evidence = _read(report, f)
    if not isinstance(evidence, list):
        if evidence is not None:
            report.error(f, "", "expected a list of evidence")
        return set()
    ids = _unique(report, f, "", evidence, "evidence")
    for e in evidence:
        where = f"evidence/{_id(e)}"
        if not _keys(report, f, where, e, "evidence", ("id", "kind", "ref", "ar")):
            continue
        kind = e.get("kind")
        if kind not in EVIDENCE_KINDS:
            report.error(f, where, f"kind must be one of: {', '.join(EVIDENCE_KINDS)}")
        elif not EVIDENCE_ID[kind].fullmatch(e.get("id", "")):
            report.error(f, where, f"a {kind} id looks like "
                                   + {"quran": "quran:5:6", "hadith": "bukhari:1", "athar": "musannaf_abd_al_razzaq:12",
                                      "principle": "principle:istishab"}[kind])
        elif kind == "quran":
            sura, aya = map(int, EVIDENCE_ID["quran"].fullmatch(e["id"]).groups())
            if not 1 <= sura <= 114 or aya < 1:
                report.error(f, where, "no such verse")
        _text(report, f, f"{where}/ref", e.get("ref"))
        if not e.get("ar"):
            report.error(f, where, "no Arabic text")
        if kind in ("quran", "hadith", "athar"):
            _text(report, f, f"{where}/text", e.get("text"), required_langs=("en", "tr"), warn_only=True)
    report.counts["evidence"] = len(ids)
    return ids


def _terms(report: Report) -> tuple[set, dict]:
    f = "terms/general.json"
    general = _read(report, f)
    ids: set = set()
    if isinstance(general, list):
        ids = _unique(report, f, "", general, "term")
        for t in general:
            where = f"terms/{_id(t)}"
            if not _keys(report, f, where, t, "term", ("id", "latin", "ar", "kind", "def")):
                continue
            if t.get("kind") not in TERM_KINDS:
                report.error(f, where, f"kind must be one of: {', '.join(TERM_KINDS)} "
                                       "(taklifi and wadi rulings are never mixed)")
            _text(report, f, f"{where}/def", t.get("def"))
        for t in general:          # related terms must exist (checked once every id is known)
            if isinstance(t, dict):
                for other in t.get("see", []):
                    if other not in ids:
                        report.error(f, f"terms/{t.get('id')}/see", f"unknown related term {other!r}")
    elif general is not None:
        report.error(f, "", "expected a list of terms")
    by_school: dict = {}
    for school in SCHOOLS:
        sf = f"terms/{school}.json"
        d = _read(report, sf)
        by_school[school] = set()
        if d is None:
            continue
        if not isinstance(d, dict) or d.get("school") != school or not isinstance(d.get("terms"), list):
            report.error(sf, "", f'expected {{"school": "{school}", "terms": [...]}}')
            continue
        by_school[school] = _unique(report, sf, "", d["terms"], "term")
        for t in d["terms"]:
            where = f"terms/{_id(t)}"
            if not _keys(report, sf, where, t, "school_term", ("id", "def")):
                continue
            if t.get("id") not in ids:
                report.error(sf, where, f"{t.get('id')!r} is not in terms/general.json")
            _text(report, sf, f"{where}/def", t.get("def"))
    report.counts["terms"] = len(ids)
    return ids, by_school


def _sources(report, f, where, sources, works, status) -> None:
    if not isinstance(sources, list) or not sources:
        report.error(f, where, "no source: every position names the work it comes from")
        return
    for i, s in enumerate(sources):
        w = f"{where}/sources[{i}]"
        if not _keys(report, f, w, s, "source", ("work",)):
            continue
        if s.get("work") not in works:
            report.error(f, w, f"unknown work {s.get('work')!r} (see works.json)")
        if status == "reviewed" and not s.get("page"):
            report.error(f, w, "a reviewed position gives the page (and the volume, if the work has volumes)")


def _view(report, f, where, view, kind, ctx) -> None:
    school, answers, works, bases, school_terms, status = ctx
    if not _keys(report, f, where, view, kind, ("answer", "basis")):
        return
    if view.get("answer") not in answers:
        report.error(f, where, f"answer {view.get('answer')!r} is not one of the question's answers "
                               f"({', '.join(sorted(answers))})")
    term = view.get("term")
    if term is not None and term not in school_terms.get(school, set()):
        report.error(f, where, f"term {term!r} is not in terms/{school}.json: a position uses its own school's "
                               "term, never another's")
    basis = view.get("basis")
    if basis not in bases:
        report.error(f, where, f"unknown basis {basis!r} (see catalog.json bases)")
    elif isinstance(bases[basis], dict) and bases[basis].get("school") not in (None, school):
        report.error(f, where, f"basis {basis!r} belongs to the {bases[basis]['school']} school")
    _sources(report, f, where, view.get("sources"), works, status)
    note = view.get("note")
    if note is not None:
        _text(report, f, f"{where}/note", note)
        if any(isinstance(v, str) and IJMA.search(v) for v in note.values()):
            report.warn(f, f"{where}/note", "mentions ijmāʿ: give it only attributed to the source that claims it")


def _topic(report, rel, ctx_common, topic_ids) -> None:
    works, evidence, bases, terms, school_terms = ctx_common
    t = _read(report, rel)
    if t is None or not _keys(report, rel, "", t, "topic", ("id", "path", "title", "questions")):
        return
    tid = t.get("id")
    if not isinstance(tid, str) or Path(rel).stem != tid:
        report.error(rel, "id", f"the topic id ({tid!r}) must be the file name ({Path(rel).stem!r})")
    if tid in topic_ids:
        report.error(rel, "id", f"topic {tid!r} appears twice")
    topic_ids.add(tid)
    _text(report, rel, "path", t.get("path"))
    _text(report, rel, "title", t.get("title"))
    if "lead" in t:
        _text(report, rel, "lead", t.get("lead"), warn_only=True)
    questions = t.get("questions") or []
    if not questions:
        report.error(rel, "questions", "a topic without questions")
    _unique(report, rel, "questions", questions, "question")
    report.counts["topics"] += 1
    for q in questions:
        qw = _id(q)
        if not _keys(report, rel, qw, q, "question", ("id", "text", "answers", "positions")):
            continue
        report.counts["questions"] += 1
        _text(report, rel, f"{qw}/text", q.get("text"))
        text = q.get("text") or {}
        for lang, mark in (("en", "?"), ("tr", "?"), ("ar", "؟")):
            if isinstance(text.get(lang), str) and text[lang] and not text[lang].rstrip().endswith(mark):
                report.warn(rel, f"{qw}/text/{lang}", f"a row is a question every school can answer: end it with {mark}")
        answers = q.get("answers") or []
        if len(answers) < 2:
            report.error(rel, f"{qw}/answers", "a question needs at least two answers")
        answer_ids = _unique(report, rel, f"{qw}/answers", answers, "answer")
        for a in answers:
            if _keys(report, rel, f"{qw}/answers/{_id(a)}", a, "answer", ("id", "label")):
                _text(report, rel, f"{qw}/answers/{_id(a)}/label", a.get("label"))
        if "ordered" in q and not isinstance(q["ordered"], bool):
            report.error(rel, f"{qw}/ordered", "ordered is true (the answers form a scale, in order) or false")
        for term in q.get("terms", []):
            if term not in terms:
                report.error(rel, f"{qw}/terms", f"unknown term {term!r} (see terms/general.json)")
        for ev in q.get("evidence", []):
            if ev not in evidence:
                report.error(rel, f"{qw}/evidence", f"unknown evidence {ev!r} (see evidence.json)")
        positions = q.get("positions") or {}
        for s in sorted(set(positions) - set(SCHOOLS)):
            report.error(rel, f"{qw}/positions", f"unknown school {s!r}")
        for school in SCHOOLS:
            pw = f"{qw}/{school}"
            p = positions.get(school)
            if p is None:
                report.error(rel, pw, "no position: every row has all four schools")
                continue
            report.counts["positions"] += 1
            if not isinstance(p, dict):
                report.error(rel, pw, "expected an object")
                continue
            status = p.get("status", "draft")
            if status not in STATUSES:
                report.error(rel, pw, f"status must be one of: {', '.join(STATUSES)}")
            ctx = (school, answer_ids, works, bases, school_terms, status)
            _view(report, rel, pw, p, "position", ctx)
            for i, o in enumerate(p.get("other_views", [])):
                _view(report, rel, f"{pw}/other_views[{i}]", o, "view", ctx)


DIAGRAM_KINDS = ("before", "after", "make_up", "repeat", "none")


def _dnode(report, f, where, n, ids: set) -> None:
    if not isinstance(n, dict):
        report.error(f, where, "expected a node: {id, ask, options} or {id, kind, ruling}")
        return
    nid = n.get("id")
    w = f"{where}/{nid or '?'}"
    if not isinstance(nid, str) or not nid:
        report.error(f, where, "a node without an id")
    elif nid in ids:
        report.error(f, w, f"node id {nid!r} appears twice in this tree")
    ids.add(nid)
    if "options" in n:
        if not _keys(report, f, w, n, "dnode_ask", ("id", "ask", "options")):
            return
        _text(report, f, f"{w}/ask", n.get("ask"))
        if len(n.get("options") or []) < 2:
            report.error(f, w, "a question needs at least two options")
        for i, o in enumerate(n.get("options") or []):
            if _keys(report, f, f"{w}/options[{i}]", o, "doption", ("label", "to")):
                _text(report, f, f"{w}/options[{i}]/label", o.get("label"))
                _dnode(report, f, w, o.get("to"), ids)
    else:
        if not _keys(report, f, w, n, "dnode_leaf", ("id", "kind", "ruling")):
            return
        if n.get("kind") not in DIAGRAM_KINDS:
            report.error(f, w, f"kind must be one of: {', '.join(DIAGRAM_KINDS)}")
        _text(report, f, f"{w}/ruling", n.get("ruling"))
        if "note" in n:
            _text(report, f, f"{w}/note", n.get("note"))


def _diagram(report, rel, works, evidence) -> None:
    d = _read(report, rel)
    if d is None or not _keys(report, rel, "", d, "diagram", ("id", "title", "trees")):
        return
    if Path(rel).stem != d.get("id"):
        report.error(rel, "id", f"the diagram id ({d.get('id')!r}) must be the file name ({Path(rel).stem!r})")
    _text(report, rel, "title", d.get("title"))
    if "lead" in d:
        _text(report, rel, "lead", d.get("lead"))
    if d.get("status", "draft") not in STATUSES:
        report.error(rel, "status", f"status must be one of: {', '.join(STATUSES)}")
    for ev in d.get("evidence", []):
        if ev not in evidence:
            report.error(rel, "evidence", f"unknown evidence {ev!r} (see evidence.json)")
    trees = d.get("trees") or {}
    for school in SCHOOLS:
        tree = trees.get(school)
        if tree is None:
            report.error(rel, f"trees/{school}", "no tree: a diagram has all four schools")
            continue
        if not _keys(report, rel, f"trees/{school}", tree, "tree", ("sources", "root")):
            continue
        _sources(report, rel, f"trees/{school}", tree.get("sources"), works, d.get("status", "draft"))
        _dnode(report, rel, f"trees/{school}", tree.get("root"), set())
    for s in sorted(set(trees) - set(SCHOOLS)):
        report.error(rel, "trees", f"unknown school {s!r}")
    report.counts["diagrams"] += 1


USES = ("yes", "limited", "no")


def _usul(report, rel, terms) -> None:
    """The sources-of-law matrix: one row per source, each school's use of it (yes · limited · no)."""
    u = _read(report, rel)
    if u is None or not _keys(report, rel, "", u, "usul", ("title", "rows")):
        return
    _text(report, rel, "title", u.get("title"))
    if "lead" in u:
        _text(report, rel, "lead", u["lead"])
    if u.get("status", "draft") not in STATUSES:
        report.error(rel, "status", f"status must be one of: {', '.join(STATUSES)}")
    rows = u.get("rows") if isinstance(u.get("rows"), list) else []
    _unique(report, rel, "rows", rows, "row")
    for r in rows:
        where = f"rows/{_id(r)}"
        if not _keys(report, rel, where, r, "usul_row", ("id", "label", "positions")):
            continue
        _text(report, rel, f"{where}/label", r.get("label"))
        if r.get("term") and r["term"] not in terms:
            report.error(rel, where, f"term {r['term']!r} is not in terms/general.json")
        cells = r.get("positions") or {}
        for school in SCHOOLS:
            c = cells.get(school)
            if c is None:
                report.error(rel, where, f"no cell for {school}")
                continue
            if not _keys(report, rel, f"{where}/{school}", c, "usul_cell", ("use",)):
                continue
            if c.get("use") not in USES:
                report.error(rel, f"{where}/{school}", f"use must be one of: {', '.join(USES)}")
            if "note" in c:
                _text(report, rel, f"{where}/{school}/note", c["note"])
        for s in sorted(set(cells) - set(SCHOOLS)):
            report.error(rel, where, f"unknown school {s!r}")


def _inside(rel, prefix: str) -> bool:
    """A catalog path stays inside the data folder: prefix/…/x.json, no '..', not absolute, forward slashes."""
    if not isinstance(rel, str) or not rel.startswith(prefix) or not rel.endswith(".json") or "\\" in rel:
        return False
    path = PurePosixPath(rel)
    return not path.is_absolute() and ".." not in path.parts


def _guard(report, rel, check, *args):
    """Run one file's checks; a shape no rule foresaw is reported as an error in that file, never a traceback."""
    try:
        return check(report, *args)
    except Exception as error:          # noqa: BLE001 — the validator must always answer
        report.error(rel, "", f"a value of an unexpected type ({type(error).__name__}: {error})")
        return None


SCHOLAR_KEYS = {
    "file": {"format", "work", "note", "generations", "kinds", "roles", "cities", "people", "links", "meetings"},
    "person": {"id", "name", "generation", "role", "honor", "born", "died", "cities", "school", "works", "life", "nasab",
               "sources"},
    "link": {"from", "to", "kind", "place", "sources"},
    "meeting": {"people", "place", "year", "about", "sources"},
    "source": {"work", "vol", "page", "section", "quote"},
}


def _scholars(report, rel) -> None:
    """scholars.json: the people, the links of teaching between them and their meetings (Scholars page). Every link
    other than companionship, and every meeting, quotes its passage (rule 4)."""
    from fiqhboard.core.scholars import GENERATIONS, HONOR_AR, KINDS
    s = _read(report, rel)
    if not isinstance(s, dict):
        return

    def keys(where, obj, kind, required):
        if not isinstance(obj, dict):
            report.error(rel, where, "expected an object")
            return False
        for k in sorted(set(obj) - SCHOLAR_KEYS[kind]):
            report.error(rel, where, f"unknown key {k!r}")
        for k in required:
            if k not in obj:
                report.error(rel, where, f"missing {k!r}")
        return all(k in obj for k in required)

    def sources(where, items, required=True):
        if not items:
            if required:
                report.error(rel, where, "no source: quote the passage it rests on")
            return
        if not isinstance(items, list):
            report.error(rel, where, "sources must be a list")
            return
        for i, src in enumerate(items):
            w = f"{where}/sources[{i}]"
            if keys(w, src, "source", ("work", "quote")):
                if src["work"] != (s.get("work") or {}).get("id"):
                    report.error(rel, w, f"unknown work {src['work']!r}")
                if not isinstance(src["quote"], str) or not src["quote"].strip():
                    report.error(rel, w, "empty quote")
                if "page" not in src and "section" not in src:
                    report.error(rel, w, "give the page (and volume), or the section for an unpaged part")

    keys("", s, "file", ("people", "links", "work", "cities", "generations"))
    if isinstance(s.get("work"), dict):
        _oir(report, rel, "work", s["work"])
    cities = {c.get("id") for c in s.get("cities") or [] if isinstance(c, dict)}
    roles = {r.get("id") for r in s.get("roles") or [] if isinstance(r, dict)}
    people = {}
    for i, p in enumerate(s.get("people") or []):
        where = f"people[{i}]"
        if not keys(where, p, "person", ("id", "name", "generation", "died", "life", "sources")):
            continue
        if p["id"] in people:
            report.error(rel, where, f"duplicate id {p['id']!r}")
        people[p["id"]] = p
        _text(report, rel, f"{where}/name", p["name"])
        _text(report, rel, f"{where}/life", p["life"])
        if p["generation"] not in GENERATIONS:
            report.error(rel, where, f"unknown generation {p['generation']!r}")
        if p.get("role") and p["role"] not in roles:
            report.error(rel, where, f"unknown role {p['role']!r}")
        if p.get("honor") and p["honor"] not in HONOR_AR:
            report.error(rel, where, f"unknown honorific {p['honor']!r}")
        if p.get("school") and p["school"] not in SCHOOLS:
            report.error(rel, where, f"unknown school {p['school']!r}")
        for c in p.get("cities") or []:
            if c not in cities:
                report.error(rel, where, f"unknown city {c!r}")
        if isinstance(p.get("born"), int) and isinstance(p.get("died"), int) and p["born"] >= p["died"]:
            report.error(rel, where, "born after dying")
        sources(where, p["sources"])
    for i, link in enumerate(s.get("links") or []):
        where = f"links[{i}]"
        if not keys(where, link, "link", ("from", "to", "kind")):
            continue
        for end in ("from", "to"):
            if link[end] not in people:
                report.error(rel, where, f"unknown person {link[end]!r}")
        if link["kind"] not in KINDS:
            report.error(rel, where, f"unknown kind {link['kind']!r}")
        if link.get("place") and link["place"] not in cities:
            report.error(rel, where, f"unknown city {link['place']!r}")
        sources(where, link.get("sources"), required=link["kind"] != "suhba")
        a, b = people.get(link["from"]), people.get(link["to"])
        if a and b and GENERATIONS.index(a["generation"]) > GENERATIONS.index(b["generation"]):
            report.error(rel, where, "the teacher is of a later generation than the student")
    for i, m in enumerate(s.get("meetings") or []):
        where = f"meetings[{i}]"
        if not keys(where, m, "meeting", ("people", "place", "about", "sources")):
            continue
        for pid in m["people"]:
            if pid not in people:
                report.error(rel, where, f"unknown person {pid!r}")
        if m["place"] not in cities:
            report.error(rel, where, f"unknown city {m['place']!r}")
        _text(report, rel, f"{where}/about", m["about"])
        sources(where, m["sources"])
    report.counts["scholars"] = len(people)


FIGURE_KEYS = {"id", "topic", "svg", "caption"}
UNSAFE_SVG = re.compile(r"<script|<foreignObject|\bon[a-z]+\s*=|javascript:|href\s*=\s*[\"'](?!#)", re.IGNORECASE)


def _figures(report, topic_ids) -> None:
    """figures.json (optional): drawings at the head of a topic — plain, self-contained SVG with a caption."""
    rel = "figures.json"
    raw = _read(report, rel)
    if raw is None:
        return
    if not isinstance(raw, dict) or set(raw) - {"format", "figures"} or not isinstance(raw.get("figures"), list):
        report.error(rel, "", "expected {\"format\": 1, \"figures\": [...]}")
        return
    seen = set()
    for i, f in enumerate(raw["figures"]):
        where = f"figures[{i}]"
        if not isinstance(f, dict):
            report.error(rel, where, "expected an object")
            continue
        for k in sorted(set(f) - FIGURE_KEYS):
            report.error(rel, where, f"unknown key {k!r} (allowed: {', '.join(sorted(FIGURE_KEYS))})")
        for k in sorted(FIGURE_KEYS - set(f)):
            report.error(rel, where, f"missing {k!r}")
        if f.get("id") in seen:
            report.error(rel, where, f"duplicate id {f.get('id')!r}")
        seen.add(f.get("id"))
        if f.get("topic") not in topic_ids:
            report.error(rel, where, f"unknown topic {f.get('topic')!r}")
        svg = f.get("svg")
        if not isinstance(svg, str) or not svg.lstrip().startswith("<svg") or not svg.rstrip().endswith("</svg>"):
            report.error(rel, where, "svg must be one <svg …>…</svg> element")
        elif UNSAFE_SVG.search(svg):
            report.error(rel, where, "svg must not carry scripts, event handlers, foreign objects or outside links")
        _text(report, rel, f"{where}/caption", f.get("caption"))
    report.counts["figures"] = len(seen)


def validate(folder: str | Path) -> Report:
    report = Report(Path(folder))
    if not report.root.is_dir():
        report.error(str(folder), "", "not a folder")
        return report
    cat = _guard(report, "catalog.json", _catalog)
    works = _guard(report, "works.json", _works) or set()
    evidence = _guard(report, "evidence.json", _evidence) or set()
    terms, school_terms = _guard(report, "terms/", _terms) or (set(), {})
    if not isinstance(cat, dict):
        return report
    topic_ids: set = set()
    for rel in cat.get("topics") if isinstance(cat.get("topics"), list) else []:
        if not _inside(rel, "topics/"):
            report.error("catalog.json", "topics", f"{rel!r} is not a topics/…/<id>.json path")
            continue
        bases = cat.get("bases") if isinstance(cat.get("bases"), dict) else {}
        _guard(report, rel, _topic, rel, (works, evidence, bases, terms, school_terms), topic_ids)
    for rel in cat.get("diagrams") if isinstance(cat.get("diagrams"), list) else []:
        if not _inside(rel, "diagrams/"):
            report.error("catalog.json", "diagrams", f"{rel!r} is not a diagrams/<id>.json path")
            continue
        _guard(report, rel, _diagram, rel, works, evidence)
    if cat.get("usul"):
        if not _inside(cat["usul"], ""):
            report.error("catalog.json", "usul", f"{cat['usul']!r} is not a .json path")
        else:
            _guard(report, cat["usul"], _usul, cat["usul"], terms)
    if cat.get("scholars"):
        if not _inside(cat["scholars"], ""):
            report.error("catalog.json", "scholars", f"{cat['scholars']!r} is not a .json path")
        else:
            _guard(report, cat["scholars"], _scholars, cat["scholars"])
    if (report.root / "figures.json").is_file():
        _guard(report, "figures.json", _figures, topic_ids)
    listed = {r for r in (cat.get("topics") if isinstance(cat.get("topics"), list) else []) if isinstance(r, str)}
    for path in sorted((report.root / "topics").rglob("*.json")) if (report.root / "topics").is_dir() else ():
        rel = path.relative_to(report.root).as_posix()
        if rel not in listed:
            report.warn(rel, "", "this topic file is not listed in catalog.json, so it is not read")
    return report
