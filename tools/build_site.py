"""fiqhboard.com, made from this repository: the pages in site/src, the data the application ships, its screenshots.

    python tools/build_site.py            writes site/dist (open site/dist/index.html to look at it)

site/dist is a static site — HTML, CSS, JavaScript and one JSON file of the data; no server code, no database —
copied to the server as it is (rsync or scp to public_html). "Compare online" reads data/fiqhboard.json, written
here from the bundled data with the same rules as the window: relied-upon views, each school's own terms, the
sources cited. The version and the download links follow src/fiqhboard/__init__.py.
"""

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site" / "src"
OUT = ROOT / "site" / "dist"
sys.path.insert(0, str(ROOT / "src"))

from fiqhboard import __version__  # noqa: E402
from fiqhboard.core import compare  # noqa: E402
from fiqhboard.core.data import DATA_DIR, SCHOOL_IDS, cite, load  # noqa: E402

SHOTS = ["matrix-light.png", "matrix-arabic.png", "matrix-dark.png", "diagram.png", "schools.png", "glossary.png",
         "search.png", "usul-turkish.png", "figure-prayer.png", "figure-times.png", "scholars.png", "sources.png"]


def export(data) -> dict:
    def position(p):
        out = {"a": p.answer, "b": p.basis, "src": cite(data, p.sources), "st": p.status}
        if p.term:
            out["t"] = p.term
        if p.note:
            out["n"] = p.note
        if p.other:
            out["o"] = [position(o) for o in p.other]
        quotes = [s["quote"] for s in p.sources if s.get("quote")]
        if quotes:
            out["q"] = quotes
        # where each source is in its book, for "Open in the book": [work, volume (0: none), page]
        loc = [[s["work"], s.get("vol") or 0, s["page"]] for s in p.sources if s.get("work") and s.get("page")]
        if loc:
            out["loc"] = loc
        eds = [data.works[s["work"]]["edition"] for s in p.sources
               if s.get("work") in data.works and data.works[s["work"]].get("edition")]
        if eds:
            out["ed"] = eds
        # the works quoted, once each: their Open Islamic Repo ids and links are in "works"
        cited = list(dict.fromkeys(s["work"] for s in p.sources if s.get("work") in data.works))
        if cited:
            out["w"] = cited
        return out

    return {
        "version": __version__,
        "status": data.status,
        "schools": list(data.schools),
        "bases": data.bases,
        "works": data.works,
        "evidence": data.evidence,
        "glossary": list(data.glossary.values()),
        "own": data.school_terms,
        "usul": data.usul,
        "figures": list(data.figures),
        "topics": [{
            "id": t.id, "path": t.path, "title": t.title, "lead": t.lead,
            "questions": [{
                "id": q.id, "text": q.text, "ordered": q.ordered, "terms": list(q.terms), "evidence": list(q.evidence),
                "agree": compare.agreement(q) == compare.AGREE,
                "answers": [{"id": a.id, "label": a.label} for a in q.answers],
                "positions": {s: position(q.positions[s]) for s in SCHOOL_IDS if s in q.positions},
            } for q in t.questions],
        } for t in data.topics],
    }


def stamp(html: str) -> str:
    """Give each script, stylesheet and icon a ?v=<hash of its content>, so a browser never pairs a new page with an old
    cached file — nor keeps showing the old icon after a new one is uploaded under the same name."""
    def tag(m: re.Match) -> str:
        f = OUT / m.group(2)
        return m.group(0) if not f.is_file() else f'{m.group(1)}="{m.group(2)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:10]}"'
    return re.sub(r'(src|href)="([\w./-]+\.(?:js|css|png|ico))"', tag, html)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    (OUT / "img").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "packaging" / "fiqhboard.png", OUT / "img" / "icon.png")
    shutil.copyfile(ROOT / "packaging" / "fiqhboard.ico", OUT / "favicon.ico")
    # the screenshots before the stamping, so they get their ?v= too: browsers keep pictures a month (.htaccess), and
    # without it fiqhboard.com went on showing the old window after new screenshots were uploaded
    for name in SHOTS:
        shutil.copyfile(ROOT / "assets" / "screenshots" / name, OUT / "img" / name)
    for page in OUT.rglob("*.html"):
        page.write_text(stamp(page.read_text(encoding="utf-8").replace("{{VERSION}}", __version__)), encoding="utf-8")
    # the accounts (site.php, app/*.php, 0.0.19) carry the version too: the stylesheet links and the footer
    for code in OUT.rglob("*.php"):
        code.write_text(code.read_text(encoding="utf-8").replace("{{VERSION}}", __version__), encoding="utf-8")
    data = load()
    (OUT / "data").mkdir(exist_ok=True)
    payload = json.dumps(export(data), ensure_ascii=False, separators=(",", ":"))
    (OUT / "data" / "fiqhboard.json").write_text(payload, encoding="utf-8")
    # the application's own data files and their manifest: fiqhboard.com/data/ is the second place every copy of
    # fiqhboard downloads its data from (core/sync.py), after the kotan-tech mirror of fiqhboard-data
    from fiqhboard.core import sync
    for rel in sync.data_files(DATA_DIR):
        (OUT / "data" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DATA_DIR / rel, OUT / "data" / rel)
    manifest = sync.build_manifest(DATA_DIR, sync.REQUIRES)
    (OUT / "data" / sync.MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                                              encoding="utf-8")
    # the books page: the works, by school, with their names; the texts themselves come from fiqhboard-data
    shelf = [{"id": w["id"], "school": w.get("school") or "", "latin": f"{w['author']}, {w['title']}",
              "ar": f"{w['title_ar']} — {w['author_ar']}", "edition": w.get("edition", ""),
              "oir": w.get("oir", ""), "oir_url": w.get("oir_url", "")} for w in data.works.values()]
    if data.scholars and data.scholars.work:
        w = data.scholars.work
        shelf.append({"id": w["id"], "school": "scholars", "latin": f"{w['author']}, {w['title']}",
                      "ar": f"{w['title_ar']} — {w['author_ar']}", "edition": w.get("edition", ""),
                      "oir": w.get("oir", ""), "oir_url": w.get("oir_url", "")})
    names = {sid: data.school(sid)["name"] for sid in ("hanafi", "maliki", "shafii", "hanbali")}
    (OUT / "data" / "books.json").write_text(json.dumps({"schools": names, "works": shelf}, ensure_ascii=False),
                                             encoding="utf-8")
    # the command-line page: every command from the command line itself, and real sessions in its colours
    sys.path.insert(0, str(ROOT / "tools"))
    import cli_docs
    from fiqhboard.cli import reference
    cli_page = {"version": __version__, "commands": reference(),
                "sessions": [{"command": x["command"], "html": cli_docs.ansi_html(x["output"])}
                             for x in cli_docs.sessions(colour=True)]}
    (OUT / "data" / "cli.json").write_text(json.dumps(cli_page, ensure_ascii=False), encoding="utf-8")
    (OUT / "fonts").mkdir(exist_ok=True)
    for name in ("Amiri-Regular.ttf", "Amiri-Bold.ttf", "OFL.txt"):
        shutil.copyfile(ROOT / "src" / "fiqhboard" / "assets" / "fonts" / name, OUT / "fonts" / name)
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"wrote {OUT.relative_to(ROOT)}: fiqhboard {__version__}, {len(data.topics)} topics, "
          f"{sum(len(t.questions) for t in data.topics)} questions, {size // 1024:,} KB")


if __name__ == "__main__":
    main()
