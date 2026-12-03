"""Search across everything fiqhboard holds: the questions (in all three languages, with their answers and
notes), the terms (with each school's own sense), the works, the evidence and the topics.

The text is folded the way isnady folds it (core/normalize.py, the same file): Arabic diacritics and letter forms
are ignored, so النية finds النِّيَّة; Latin text ignores case and accents, so "niyet" finds "Niyet" and "wajib"
finds "wājib". Every word of the query must occur; a hit in a title counts more than one in a definition.

Qt-free: the window and `fqb search` give the same results.
"""

from dataclasses import dataclass, field
from functools import lru_cache

from fiqhboard.core.data import SCHOOL_IDS, Data, pick
from fiqhboard.core.normalize import normalize

KINDS = ("question", "topic", "term", "evidence", "work")


@dataclass(frozen=True)
class Entry:
    kind: str
    id: str                      # question: "topic/question"; others: their own id
    topic: str = ""
    question: str = ""
    title: dict = field(default_factory=dict)
    heads: str = ""              # folded text that weighs more (titles, terms)
    body: str = ""               # folded text of everything else


@dataclass(frozen=True)
class Hit:
    kind: str
    id: str
    topic: str
    question: str
    title: str
    snippet: str
    score: int


def _all(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [v for v in value.values() if isinstance(v, str)]
    return [str(value)]


@lru_cache(maxsize=4)
def _index(data: Data) -> tuple[Entry, ...]:
    out = []
    for t in data.topics:
        out.append(Entry("topic", t.id, t.id, "", t.title,
                         normalize(" ".join(_all(t.title))), normalize(" ".join(_all(t.lead) + _all(t.path)))))
        for q in t.questions:
            body = [q.id.replace("_", " ")]
            for term in q.terms:                 # the row's terms: "niyya" finds the rows about the intention
                if term in data.glossary:
                    body += [data.glossary[term]["latin"], data.glossary[term]["ar"]]
            for a in q.answers:
                body += _all(a.label)
            for s in SCHOOL_IDS:
                p = q.positions[s]
                for view in (p, *p.other):
                    body += _all(view.note)
                    if view.term and view.term in data.glossary:
                        g = data.glossary[view.term]
                        body += [g["latin"], g["ar"]]
            out.append(Entry("question", f"{t.id}/{q.id}", t.id, q.id, q.text, normalize(" ".join(_all(q.text))),
                             normalize(" ".join(body))))
    for g in data.glossary.values():
        senses = [v for st in data.school_terms.values() for v in _all(st.get(g["id"]))]
        out.append(Entry("term", g["id"], title={"en": f"{g['latin']}  {g['ar']}"},
                         heads=normalize(" ".join([g["id"], g["latin"], g["ar"]])),
                         body=normalize(" ".join(_all(g["def"]) + senses))))
    for e in data.evidence.values():
        out.append(Entry("evidence", e["id"], title=e["ref"], heads=normalize(" ".join(_all(e["ref"]) + [e["id"]])),
                         body=normalize(" ".join([e["ar"]] + _all(e.get("text"))))))
    for w in data.works.values():
        out.append(Entry("work", w["id"], title={"en": f"{w['title']} — {w['author']}"},
                         heads=normalize(" ".join([w["title"], w["title_ar"], w["author"], w["author_ar"]])),
                         body=normalize(w["id"])))
    return tuple(out)


def _snippet(data: Data, entry: Entry, words: list[str], lang: str) -> str:
    """The text of the entry that holds the query, in the content language where there is one."""
    candidates: list[str] = []
    if entry.kind == "question":
        q = next(q for q in data.topic(entry.topic).questions if q.id == entry.question)
        for s in SCHOOL_IDS:
            p = q.positions[s]
            label = pick(q.answer(p.answer).label, lang)
            name = pick(data.school(s)["name"], lang)
            candidates.append(f"{name}: {label}" + (f" — {pick(p.note, lang)}" if p.note else ""))
    elif entry.kind == "term":
        g = data.glossary[entry.id]
        candidates.append(pick(g["def"], lang))
        for s in SCHOOL_IDS:
            own = data.school_terms[s].get(entry.id)
            if own:
                candidates.append(f"{pick(data.school(s)['name'], lang)}: {pick(own, lang)}")
    elif entry.kind == "evidence":
        e = data.evidence[entry.id]
        candidates += [e["ar"], pick(e.get("text"), lang)]
    elif entry.kind == "topic":
        t = data.topic(entry.id)
        candidates.append(pick(t.lead, lang))
    elif entry.kind == "work":
        w = data.works[entry.id]
        candidates.append(f"{w['title_ar']} — {w['author_ar']} (d. {w['died']})")
    for text in candidates:
        folded = normalize(text)
        if all(w in folded for w in words):
            return text
    for text in candidates:
        if any(w in normalize(text) for w in words):
            return text
    return candidates[0] if candidates else ""


def search(data: Data, query: str, lang: str = "en", kinds=KINDS, limit: int = 200) -> list[Hit]:
    words = [w for w in normalize(query).split() if w]
    if not words:
        return []
    hits = []
    for entry in _index(data):
        if entry.kind not in kinds:
            continue
        text = entry.heads + " " + entry.body
        if not all(w in text for w in words):
            continue
        score = sum(3 if w in entry.heads else 1 for w in words) * 10 - KINDS.index(entry.kind)
        hits.append(Hit(entry.kind, entry.id, entry.topic, entry.question, pick(entry.title, lang),
                        _snippet(data, entry, words, lang), score))
    hits.sort(key=lambda h: (-h.score, KINDS.index(h.kind), h.title))
    return hits[:limit]
