"""The scholars behind the four schools: who learned from whom, who met whom where, their generations and lineages.

Read from scholars.json (the catalog's "scholars"); every link and meeting carries the passage of al-Dhahabī's
Siyar aʿlām al-nubalāʾ it rests on. Qt-free: the window, the command line and the tests use the same answers.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

GENERATIONS = ("prophet", "sahaba", "tabiun", "atba", "atba_atba", "later")
KINDS = ("suhba", "studied", "narrated")
HONOR_AR = {"saw": "صلى الله عليه وسلم", "ra": "رضي الله عنه", "raha": "رضي الله عنها", "rh": "رحمه الله"}
HONOR_SHORT = {"en": {"saw": "ﷺ", "ra": "(r)", "raha": "(r)", "rh": "(rh)"},
               "tr": {"saw": "(s.a.v.)", "ra": "(r.a.)", "raha": "(r.anhâ)", "rh": "(rh.)"},
               "ar": {"saw": "ﷺ", "ra": "رضي الله عنه", "raha": "رضي الله عنها", "rh": "رحمه الله"}}


def ce(ah: int | None) -> int | None:
    """The Common Era year a hijri year mostly falls in."""
    return None if ah is None else round(ah * 0.970229 + 621.5643)


@dataclass
class Scholars:
    raw: dict
    people: dict = field(default_factory=dict)        # id → dict, in file order
    links: list = field(default_factory=list)
    meetings: list = field(default_factory=list)
    cities: dict = field(default_factory=dict)
    generations: dict = field(default_factory=dict)
    kinds: dict = field(default_factory=dict)
    roles: dict = field(default_factory=dict)
    work: dict = field(default_factory=dict)

    @classmethod
    def from_raw(cls, raw: dict) -> "Scholars":
        s = cls(raw)
        s.people = {p["id"]: p for p in raw.get("people", [])}
        s.links = list(raw.get("links", []))
        s.meetings = list(raw.get("meetings", []))
        s.cities = {c["id"]: c for c in raw.get("cities", [])}
        s.generations = {g["id"]: g for g in raw.get("generations", [])}
        s.kinds = {k["id"]: k for k in raw.get("kinds", [])}
        s.roles = {r["id"]: r for r in raw.get("roles", [])}
        s.work = raw.get("work", {})
        return s

    # ---- names
    def name(self, pid: str, lang: str = "en", honor: bool = False) -> str:
        p = self.people[pid]
        text = p["name"].get(lang) or p["name"]["en"]
        if honor and p.get("honor"):
            text += " " + HONOR_SHORT.get(lang, HONOR_SHORT["en"])[p["honor"]]
        return text

    def arabic(self, pid: str, honor: bool = True) -> str:
        p = self.people[pid]
        return p["name"]["ar"] + (f" {HONOR_AR[p['honor']]}" if honor and p.get("honor") else "")

    def find(self, words: str, lang: str = "en") -> list[str]:
        """People whose name (any language) contains the words, folded the core's way."""
        from fiqhboard.core.normalize import normalize as fold
        q = fold(words)
        if not q:
            return []
        hits = [pid for pid, p in self.people.items()
                if any(q in fold(v) for v in p["name"].values()) or q in fold(pid)]

        def rank(pid: str) -> tuple:
            names = [fold(v) for v in self.people[pid]["name"].values()] + [fold(pid)]
            return (not any(n.startswith(q) for n in names), min(len(n) for n in names if q in n))
        return sorted(hits, key=rank)

    # ---- the graph
    def teachers(self, pid: str) -> list[dict]:
        return [link for link in self.links if link["to"] == pid]

    def students(self, pid: str) -> list[dict]:
        return [link for link in self.links if link["from"] == pid]

    def meetings_of(self, pid: str) -> list[dict]:
        return [m for m in self.meetings if pid in m["people"]]

    def ancestors(self, pid: str) -> set[str]:
        """Everyone above in the chains: teachers, their teachers … up to the Prophet."""
        return self._walk(pid, up=True)

    def descendants(self, pid: str) -> set[str]:
        return self._walk(pid, up=False)

    def _walk(self, pid: str, up: bool) -> set[str]:
        seen, todo = set(), [pid]
        while todo:
            cur = todo.pop()
            for link in self.links:
                nxt = link["from"] if up and link["to"] == cur else link["to"] if not up and link["from"] == cur else None
                if nxt and nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        seen.discard(pid)
        return seen

    def chain(self, a: str, b: str) -> list[str]:
        """The shortest line of teaching from A down to B (or from B down to A); [] when there is none."""
        for src, dst in ((a, b), (b, a)):
            prev, todo = {src: None}, deque([src])
            while todo:
                cur = todo.popleft()
                if cur == dst:
                    path = []
                    while cur:
                        path.append(cur)
                        cur = prev[cur]
                    return path[::-1]
                for link in self.links:
                    if link["from"] == cur and link["to"] not in prev:
                        prev[link["to"]] = cur
                        todo.append(link["to"])
        return []

    def teaching_chain(self, a: str, b: str) -> list[str]:
        """The shortest line from A down to B through companionship and study alone (no mere narration);
        the plain shortest line when study alone does not reach."""
        prev, todo = {a: None}, deque([a])
        while todo:
            cur = todo.popleft()
            if cur == b:
                path = []
                while cur:
                    path.append(cur)
                    cur = prev[cur]
                return path[::-1]
            for link in self.links:
                if link["from"] == cur and link["kind"] in ("suhba", "studied") and link["to"] not in prev:
                    prev[link["to"]] = cur
                    todo.append(link["to"])
        return self.chain(a, b)

    def by_generation(self) -> dict[str, list[str]]:
        out = {g: [] for g in GENERATIONS}
        for pid, p in self.people.items():
            out.setdefault(p["generation"], []).append(pid)
        return out

    def layers(self) -> dict[str, list[str]]:
        """Each generation's people ordered to keep lines short: by the mean place of their teachers above, then of
        their students below (two sweeps of the barycentre rule)."""
        rows = self.by_generation()
        order = [g for g in GENERATIONS if rows.get(g)]
        for g in order:
            rows[g].sort(key=lambda pid: (self.people[pid].get("died") or 0))
        pos = {pid: i for g in order for i, pid in enumerate(rows[g])}

        def bary(pid: str, up: bool) -> float:
            ns = [l["from"] for l in self.teachers(pid)] if up else [l["to"] for l in self.students(pid)]
            ns = [n for n in ns if n in pos]
            return sum(pos[n] / max(1, len(rows[self.people[n]["generation"]])) for n in ns) / len(ns) if ns else -1

        for _ in range(2):
            for up, seq in ((True, order[1:]), (False, order[-2::-1])):
                for g in seq:
                    keyed = [(bary(pid, up), i, pid) for i, pid in enumerate(rows[g])]
                    known = sorted(k for k in keyed if k[0] >= 0)
                    out, it = [], iter(known)
                    for k in keyed:                         # people without neighbours keep their place
                        out.append(k[2] if k[0] < 0 else next(it)[2])
                    rows[g] = out
                    for i, pid in enumerate(out):
                        pos[pid] = i
        return {g: rows[g] for g in order}

    # ---- lineage (nasab)
    def lineage_tree(self) -> dict:
        """The people whose lineage meets the Prophet's ﷺ, merged into one tree on his line, and the others apart.

        {"spine": [names from the Prophet up], "joins": {pid: (index on the spine, [names below the join])},
         "apart": {pid: [names]}}"""
        spine = list(self.people.get("prophet", {}).get("nasab", []))
        joins, apart = {}, {}
        for pid, p in self.people.items():
            chain = p.get("nasab")
            if not chain or pid == "prophet":
                continue
            hit = None
            for i, name in enumerate(chain):
                for j, top in enumerate(spine):
                    rest = chain[i:]
                    if top == name and spine[j:j + len(rest)] == rest and i > 0:
                        hit = (j, chain[:i])
                        break
                if hit:
                    break
            if hit:
                joins[pid] = hit
            else:
                apart[pid] = chain
        return {"spine": spine, "joins": joins, "apart": apart}

    def counts(self) -> dict:
        return {"people": len(self.people), "links": len(self.links), "meetings": len(self.meetings),
                "quoted": sum(1 for l in self.links if l.get("sources")) + sum(1 for m in self.meetings if m.get("sources"))}
