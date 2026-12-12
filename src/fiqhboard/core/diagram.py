"""Decision diagrams: one tree per school, questions on the branches and a ruling at each leaf — for learning
how a school reasons, never a fatwa (data rule 6). Qt-free: the window draws what layout() places; `fqb diagram`
prints the same tree as text.

A file diagrams/<id>.json (listed in catalog.json "diagrams"):

    {"id": "sahw", "title": {…}, "lead": {…}, "status": "draft", "evidence": ["muslim:571"],
     "trees": {"hanafi": {"sources": [{"work": "quduri"}], "root": NODE}, … the four schools}}

    NODE = {"id": "h1", "ask": {…}, "options": [{"label": {…}, "to": NODE}, …]}       a question
         | {"id": "h3", "kind": KIND, "ruling": {…}, "note": {…}}                     a ruling (a leaf)

KIND says what the ruling asks for, and gives its colour: before / after (prostrate before or after the salam),
make_up (make up what was missed), repeat (pray again), none (nothing to do).
"""

from dataclasses import dataclass, field

from fiqhboard.core.data import pick

KINDS = ("before", "after", "make_up", "repeat", "none")
KIND_WORDS = {
    "before": {"en": "before the salam", "tr": "selamdan önce", "ar": "قبل السلام"},
    "after": {"en": "after the salam", "tr": "selamdan sonra", "ar": "بعد السلام"},
    "make_up": {"en": "make it up", "tr": "telafi", "ar": "التدارك"},
    "repeat": {"en": "pray again", "tr": "yeniden kıl", "ar": "الإعادة"},
    "none": {"en": "nothing", "tr": "gerekmez", "ar": "لا شيء"},
}


@dataclass
class Node:
    id: str
    text: dict                       # the question, or the ruling
    kind: str = ""                   # "" for a question; one of KINDS for a ruling
    note: dict | None = None
    edge: dict | None = None         # the answer that leads here from the parent
    children: list = field(default_factory=list)
    # placed by layout(): the column (depth) and the row (in leaf rows; a parent sits between its children)
    col: int = 0
    row: float = 0.0

    @property
    def leaf(self) -> bool:
        return not self.children


@dataclass
class Diagram:
    id: str
    title: dict
    lead: dict
    status: str
    trees: dict                      # school → Node
    sources: dict                    # school → [{work, …}]
    evidence: tuple = ()


def node(raw: dict, edge: dict | None = None) -> Node:
    if "options" in raw:
        n = Node(raw["id"], raw["ask"], edge=edge)
        n.children = [node(o["to"], o["label"]) for o in raw["options"]]
        return n
    return Node(raw["id"], raw["ruling"], raw["kind"], raw.get("note"), edge)


def raw_node(n: Node) -> dict:
    """The node back in the data format (node() turned around): what the SQLite file stores, so anything reading
    it can draw the tree."""
    if n.children:
        return {"id": n.id, "ask": n.text, "options": [{"label": c.edge, "to": raw_node(c)} for c in n.children]}
    out = {"id": n.id, "kind": n.kind, "ruling": n.text}
    if n.note:
        out["note"] = n.note
    return out


def parse(raw: dict) -> Diagram:
    return Diagram(raw["id"], raw["title"], raw.get("lead", {}), raw.get("status", "draft"),
                   {s: node(t["root"]) for s, t in raw["trees"].items()},
                   {s: list(t.get("sources", ())) for s, t in raw["trees"].items()},
                   tuple(raw.get("evidence", ())))


def walk(root: Node):
    yield root
    for c in root.children:
        yield from walk(c)


def layout(root: Node) -> tuple[int, int]:
    """Columns by depth; each leaf its own row; a question halfway between its first and last child.
    Returns (columns, rows)."""
    rows = [0]

    def place(n: Node, depth: int) -> None:
        n.col = depth
        if n.leaf:
            n.row = rows[0]
            rows[0] += 1
            return
        for c in n.children:
            place(c, depth + 1)
        n.row = (n.children[0].row + n.children[-1].row) / 2

    place(root, 0)
    return max(n.col for n in walk(root)) + 1, rows[0]


def text(root: Node, lang: str = "en") -> str:
    """The tree as indented text, for the command line."""
    lines: list[str] = []

    def emit(n: Node, prefix: str, last: bool, top: bool) -> None:
        joint = "" if top else ("└─ " if last else "├─ ")
        edge = f"[{pick(n.edge, lang)}] " if n.edge else ""
        if n.leaf:
            body = f"→ {pick(KIND_WORDS[n.kind], lang).upper()}: {pick(n.text, lang)}"
        else:
            body = pick(n.text, lang)
        lines.append(f"{prefix}{joint}{edge}{body}")
        if n.leaf and n.note:
            lines.append(f"{prefix}{'' if top else ('   ' if last else '│  ')}   ({pick(n.note, lang)})")
        child_prefix = prefix + ("" if top else ("   " if last else "│  "))
        for i, c in enumerate(n.children):
            emit(c, child_prefix, i == len(n.children) - 1, False)

    emit(root, "", True, True)
    return "\n".join(lines)
