"""Counts across the data: how often two schools give the same answer, which school stands alone how often,
and how much of each topic the four agree on. Qt-free: the start page and `fqb stats` read the same numbers.

Only the relied-upon views count here; other views within a school do not.
"""

from dataclasses import dataclass
from itertools import combinations

from fiqhboard.core import compare
from fiqhboard.core.data import SCHOOL_IDS, Data, Topic


@dataclass(frozen=True)
class TopicCount:
    topic: str
    questions: int
    agree: int

    @property
    def differ(self) -> int:
        return self.questions - self.agree


def _questions(data: Data, topics=None):
    for t in data.topics:
        if topics is None or t.id in topics:
            yield from t.questions


def pairwise(data: Data, topics=None) -> dict[tuple[str, str], tuple[int, int]]:
    """(school, school) → (rows where the two give the same answer, rows). Both orders are in the dict, and a
    school with itself is (n, n)."""
    qs = list(_questions(data, topics))
    out: dict[tuple[str, str], tuple[int, int]] = {}
    for s in SCHOOL_IDS:
        out[(s, s)] = (len(qs), len(qs))
    for a, b in combinations(SCHOOL_IDS, 2):
        same = sum(1 for q in qs if q.positions[a].answer == q.positions[b].answer)
        out[(a, b)] = out[(b, a)] = (same, len(qs))
    return out


def alone(data: Data, topics=None) -> dict[str, int]:
    """school → rows where it stands alone against the other three (who agree among themselves)."""
    out = {s: 0 for s in SCHOOL_IDS}
    for q in _questions(data, topics):
        lone = compare.lone(q)
        if lone and len(compare.groups(q)) == 2:
            out[lone] += 1
    return out


def by_topic(data: Data) -> list[TopicCount]:
    return [topic_count(t) for t in data.topics]


def topic_count(topic: Topic) -> TopicCount:
    agree = sum(1 for q in topic.questions if compare.agreement(q) == compare.AGREE)
    return TopicCount(topic.id, len(topic.questions), agree)


def totals(data: Data) -> dict:
    qs = list(_questions(data))
    positions = [p for q in qs for p in q.positions.values()]
    return {
        "topics": len(data.topics),
        "questions": len(qs),
        "agree": sum(1 for q in qs if compare.agreement(q) == compare.AGREE),
        "positions": len(positions),
        "other_views": sum(len(p.other) for p in positions),
        "checked": sum(1 for p in positions if p.status == "reviewed" and p.sources
                       and all(s.get("page") for s in p.sources)),
        "terms": len(data.glossary),
        "works": len(data.works),
        "evidence": len(data.evidence),
    }


def citations(data: Data) -> dict[str, list[tuple[str, str, str]]]:
    """work id → [(topic, question, school), ...]: every position (and other view) that cites the work."""
    out: dict[str, list] = {w: [] for w in data.works}
    for t in data.topics:
        for q in t.questions:
            for s in SCHOOL_IDS:
                p = q.positions[s]
                for view in (p, *p.other):
                    for src in view.sources:
                        entry = (t.id, q.id, s)
                        if src.get("work") in out and entry not in out[src["work"]]:
                            out[src["work"]].append(entry)
    return out
