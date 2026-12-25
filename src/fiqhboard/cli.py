"""The command line. It never imports Qt.

The window and the command line give the same answer, both from fiqhboard.core:

    fqb topics                              the topics and their questions
    fqb topic wudu.obligatory               a topic as a table: one question per row, the four schools
    fqb topic wudu.obligatory niyya         one question in full: notes, other views, sources, evidence
    fqb term wajib                          glossary terms (all of them without a word)
    fqb sources                             the works the positions come from
    fqb validate [FOLDER]                   check a data folder: no source, no publication
    fqb search niyya                        questions, topics, terms, evidence and works (Arabic folded)
    fqb stats                               how often two schools agree; who stands alone; each topic
    fqb export wudu.obligatory -f pdf       a topic (or one question) as Markdown, HTML or PDF
    fqb bookmark [add|remove|note|folder] … the saved questions, the same as the window's star; --folder NAME
    fqb diagram sahw [--school hanafi]      decision diagrams, one tree per school
    fqb db build -o fiqhboard.db            the data as one SQLite file with a full-text index
    fqb doctor · fqb update                 every installed copy, and bringing each up to date where it is
    fqb shortcut                            fiqhboard on the desktop and in the applications menu, with its icon
    fqb data [update]                       the data downloaded from fiqhboard-data, and bringing it up to date
    fqb config [KEY [VALUE]]                the settings the window uses
"""

import argparse
import json
import os
import sys

from fiqhboard import APP_NAME, __version__, config

VERSION_WORDS = {"-v", "-V", "--version", "--v", "--V", "version"}


def _prog() -> str:
    name = os.path.basename(sys.argv[0] or "") if sys.argv else ""
    name = os.path.splitext(name)[0]
    return name if name in ("fiqhboard", "fqb") else "fiqhboard"


def build_parser() -> argparse.ArgumentParser:
    prog = _prog()
    parser = argparse.ArgumentParser(
        prog=prog,
        description="fiqhboard: comparative fiqh of the four Sunni schools (Hanafi, Maliki, Shafi'i, Hanbali).",
        epilog=(
            "Without arguments the window opens.\n"
            "\n"
            "examples:\n"
            f"  {prog} topics\n"
            f"  {prog} topic wudu.obligatory --differ\n"
            f"  {prog} topic wudu.obligatory niyya --lang tr\n"
            f"  {prog} term wajib\n"
            f"  {prog} validate ~/Github/fiqhboard-data\n"
            f"  {prog} search النية\n"
            f"  {prog} export khuff.wiping --format pdf -o khuff.pdf\n"
            f"  {prog} bookmark add wudu.obligatory niyya --note \"compare with ghusl\"\n"
            f"  {prog} config view.theme dark\n"
            "\n"
            "The data in this version is a pilot: each position gives the volume and page of its\n"
            "edition and quotes the passage (fqb topic TOPIC QUESTION). For learning, not fatwa."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.add_parser("version", help="the version (also -v, -V, --version)")

    def lang_and_json(p: argparse.ArgumentParser) -> None:
        p.add_argument("--lang", choices=config.CONTENT_LANGUAGES,
                       help="content language (default: the window's, now %(default)s)",
                       default=config.get("content.language"))
        p.add_argument("--json", action="store_true", help="machine-readable output")

    p = sub.add_parser("topics", help="the topics and their questions")
    lang_and_json(p)
    p = sub.add_parser("topic", help="a topic as a table, or one of its questions in full")
    p.add_argument("topic", help="topic id, e.g. wudu.obligatory (see: topics)")
    p.add_argument("question", nargs="?", help="question id, e.g. niyya")
    show = p.add_mutually_exclusive_group()
    show.add_argument("--agree", action="store_true", help="only the rows where the four schools agree")
    show.add_argument("--differ", action="store_true", help="only the rows where they differ")
    lang_and_json(p)
    p = sub.add_parser("term", help="glossary terms")
    p.add_argument("word", nargs="?", help="a term id or any word in it (all terms without one)")
    lang_and_json(p)
    p = sub.add_parser("sources", help="the works the positions come from")
    lang_and_json(p)
    p = sub.add_parser("search", help="search questions, topics, terms, evidence and works")
    p.add_argument("query", nargs="+", help="words in English, Turkish or Arabic (diacritics and accents ignored)")
    p.add_argument("--kind", choices=["question", "topic", "term", "evidence", "work"], action="append",
                   help="only these kinds (repeatable)")
    p.add_argument("--limit", type=_positive, default=30, help="at most this many results (default 30)")
    lang_and_json(p)
    p = sub.add_parser("stats", help="how often two schools give the same answer, who stands alone, each topic")
    p.add_argument("--topic", action="append", help="only these topics (repeatable)")
    lang_and_json(p)
    p = sub.add_parser("schools", help="the four schools: their imams, and the sources of law each builds on")
    p.add_argument("--usul", action="store_true", help="only the sources-of-law table")
    lang_and_json(p)
    p = sub.add_parser("scholar", help="the scholars behind the schools: who learned from whom, who met whom, where")
    p.add_argument("name", nargs="*", help="a person (any part of the name, in any language); none: everyone")
    p.add_argument("--chain", metavar="OTHER", help="the line of teaching between NAME and OTHER")
    lang_and_json(p)
    p = sub.add_parser("data", help="the data downloaded from fiqhboard-data: where it is, and update it now")
    p.add_argument("action", nargs="?", choices=("status", "update", "manifest"), default="status")
    p.add_argument("folder", nargs="?", help="manifest: the fiqhboard-data folder to write manifest.json into")
    p.add_argument("--force", action="store_true", help="download every file again")
    p.add_argument("--check", action="store_true", help="manifest: only say whether manifest.json is up to date")
    p = sub.add_parser("book", help="the books themselves: list them, read a page, see the contents, search one")
    p.add_argument("work", nargs="?", help="the work (quduri, hidaya, radd, khalil, …); without it: the list")
    p.add_argument("page", nargs="?", help="the page to read: 16, or volume/page as 1/16")
    p.add_argument("--toc", action="store_true", help="the headings, each with its volume/page")
    p.add_argument("--search", metavar="WORDS", help="every page the words are on, harakat and alef forms ignored")
    p.add_argument("--download", action="store_true", help="only download the book (and keep it)")
    p.add_argument("--remove", action="store_true", help="delete the downloaded copy")
    p.add_argument("--limit", type=_positive, default=50, help="--search: at most this many places (default 50)")
    p.add_argument("--json", action="store_true", help="JSON instead of text")
    p = sub.add_parser("shortcut", help="put fiqhboard on the desktop and in the applications menu, with its icon")
    p.add_argument("--no-desktop", action="store_true", help="only the applications menu")
    p.add_argument("--no-menu", action="store_true", help="only the desktop")
    p = sub.add_parser("export", help="a topic, or one of its questions, as Markdown, HTML or PDF")
    p.add_argument("topic", help="topic id (see: topics)")
    p.add_argument("question", nargs="?", help="only this question")
    p.add_argument("-f", "--format", choices=["md", "html", "pdf", "png"], default="md")
    p.add_argument("-o", "--output", help="the file (default: TOPIC[-QUESTION].FORMAT; md and html: - for the screen)")
    p.add_argument("--lang", choices=config.CONTENT_LANGUAGES, default=config.get("content.language"))
    p = sub.add_parser("bookmark", help="saved questions: list, add, remove, note, folder, export, import")
    p.add_argument("action", nargs="?", default="list",
                   choices=["list", "add", "remove", "note", "folder", "export", "import"])
    p.add_argument("topic", nargs="?", help="a topic id (add, remove, note), or the FILE (export, import)")
    p.add_argument("question", nargs="?")
    p.add_argument("--note", default="", help="your note (add, note)")
    p.add_argument("--folder", default=None, help="a folder: put the question in it (add, folder; empty: none), "
                                                  "or list only that folder (list)")
    lang_and_json(p)
    p = sub.add_parser("diagram", help="decision diagrams, one tree per school (the prostration of forgetfulness)")
    p.add_argument("diagram", nargs="?", help="diagram id (without one: the list)")
    p.add_argument("--school", choices=["hanafi", "maliki", "shafii", "hanbali"], action="append",
                   help="only this school (repeatable)")
    p.add_argument("-o", "--output", help="draw it to FILE.png or FILE.pdf (one school with --school, or all four)")
    lang_and_json(p)
    p = sub.add_parser("db", help="the data as one SQLite file (with a full-text index): build, info, search")
    p.add_argument("action", choices=["build", "info", "search"])
    p.add_argument("arg", nargs="?", help="info: the FILE; search: the words")
    p.add_argument("-o", "--output", default="fiqhboard.db", help="build: the file (default fiqhboard.db); "
                                                                   "search: the file to search")
    p = sub.add_parser("doctor", help="every fiqhboard installation, which one each command starts, what is out of date")
    p.add_argument("--fix", action="store_true", help="update the copies that are behind, where they are")
    p.add_argument("--yes", action="store_true", help="with --fix: do not ask")
    p.add_argument("--offline", action="store_true", help="do not ask PyPI for the latest version")
    p = sub.add_parser("update", help="update every copy of fiqhboard where it is installed (system, user, venv, pipx, "
                                      "clone)")
    p.add_argument("--yes", action="store_true", help="do not ask before using sudo / the administrator prompt")
    p.add_argument("--check", action="store_true", help="only look: the installed and the latest version")
    p = sub.add_parser("validate", help="check a data folder (without one: the data in use)")
    p.add_argument("folder", nargs="?", help="a data folder in format 1 (catalog.json, works.json, …)")
    p.add_argument("--errors-only", action="store_true", help="hide the warnings")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p = sub.add_parser("config", help="show or change a setting")
    p.add_argument("key", nargs="?", help=", ".join(config.DEFAULTS))
    p.add_argument("value", nargs="?")
    return parser


def _utf8_output() -> None:
    """Windows writes redirected output in an old code page; Arabic would fail."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def _dump(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


# ------------------------------------------------------------------ commands
def _positive(text: str) -> int:
    import argparse

    try:
        n = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if n < 1:
        raise argparse.ArgumentTypeError("give 1 or more")
    return n


def cmd_topics(args) -> int:
    from fiqhboard.core.data import load, pick
    from fiqhboard.core import compare

    data = load()
    if args.json:
        _dump([{"id": t.id, "title": pick(t.title, args.lang), "path": pick(t.path, args.lang),
                "questions": [{"id": q.id, "text": pick(q.text, args.lang), "agreement": compare.agreement(q)}
                              for q in t.questions]} for t in data.topics])
        return 0
    for t in data.topics:
        print(f"{t.id}   {' › '.join(pick(t.path, args.lang))} › {pick(t.title, args.lang)}")
        for q in t.questions:
            mark = "=" if compare.agreement(q) == compare.AGREE else "≠"
            print(f"   {mark} {q.id:<15} {pick(q.text, args.lang)}")
        print()
    print("= the four schools agree   ≠ they differ        details:  fqb topic TOPIC [QUESTION]")
    return 0


def _position_json(data, q, p, lang) -> dict:
    from fiqhboard.core.data import cite, pick

    term = data.glossary.get(p.term) if p.term else None
    basis = data.bases.get(p.basis, {})
    return {"answer": p.answer, "label": pick(q.answer(p.answer).label, lang),
            "term": {"id": p.term, "latin": term["latin"], "ar": term["ar"]} if term else None,
            "basis": {"id": p.basis, "latin": basis.get("latin"), "ar": basis.get("ar")},
            "note": pick(p.note, lang) or None, "sources": [{**x, "cite": cite(data, x)} for x in p.sources],
            "status": p.status, "other": [_position_json(data, q, o, lang) for o in p.other]}


def cmd_topic(args) -> int:
    from fiqhboard.core.data import SCHOOL_IDS, checked, cite, load, pick
    from fiqhboard.core import compare

    data = load()
    topic = data.topic(args.topic)
    if not topic:
        print(f"no topic {args.topic!r}; the topics: {', '.join(t.id for t in data.topics)}", file=sys.stderr)
        return 2
    lang = args.lang
    questions = list(topic.questions)
    if args.question:
        questions = [q for q in questions if q.id == args.question]
        if not questions:
            print(f"no question {args.question!r} in {topic.id}; its questions: "
                  f"{', '.join(q.id for q in topic.questions)}", file=sys.stderr)
            return 2
    if args.agree or args.differ:
        want = compare.AGREE if args.agree else compare.DIFFER
        questions = [q for q in questions if compare.agreement(q) == want]
        if args.question and not questions:
            print(f"{args.question}: the four do not {'agree' if args.agree else 'differ'} here", file=sys.stderr)
            return 1

    if args.json:
        _dump({"topic": topic.id, "title": pick(topic.title, lang), "status": data.status,
               "questions": [{"id": q.id, "text": pick(q.text, lang), "agreement": compare.agreement(q),
                              "positions": {s: _position_json(data, q, q.positions[s], lang) for s in SCHOOL_IDS},
                              "evidence": [{"id": e, "ref": pick(data.evidence[e]["ref"], lang),
                                            "ar": data.evidence[e]["ar"],
                                            "text": pick(data.evidence[e].get("text"), lang) or None}
                                           for e in q.evidence]}
                             for q in questions]})
        return 0

    names = {s: pick(data.school(s)["name"], lang) for s in SCHOOL_IDS}
    width = max(len(n) for n in names.values()) + 2
    print(pick(topic.title, lang))
    print("=" * len(pick(topic.title, lang)))
    if data.status == "draft":
        print(f"[{pick(data.note, lang)}]")
    for q in questions:
        print()
        state = "the four agree" if compare.agreement(q) == compare.AGREE else "they differ"
        print(f"{q.id}: {pick(q.text, lang)}   ({state})")
        for s in SCHOOL_IDS:
            p = q.positions[s]
            term = data.glossary.get(p.term) if p.term else None
            term_text = f"{term['latin']} {term['ar']}" if term else ""
            basis = data.bases.get(p.basis, {}).get("latin", "")
            other = f"  +{len(p.other)} other view" if p.other else ""
            print(f"  {names[s]:<{width}}{pick(q.answer(p.answer).label, lang):<24}{term_text:<18}{basis}{other}")
        if not args.question:
            continue
        for s in SCHOOL_IDS:
            p = q.positions[s]
            lines = []
            if p.note:
                lines.append(pick(p.note, lang))
            for o in p.other:
                b = data.bases.get(o.basis, {}).get("latin", "")
                lines.append(f"other view ({b}): {pick(q.answer(o.answer).label, lang)}"
                             + (f" — {pick(o.note, lang)}" if o.note else ""))
            source = cite(data, p.sources)
            if source:
                lines.append(source + ("" if checked(p) else "  (volume and page to be checked)")
                             + ("  (draft)" if p.status == "draft" else ""))
            for src in p.sources:
                if src.get("quote"):
                    lines.append(f"« {src['quote']} »")
            print(f"\n  {names[s]}")
            for line in lines:
                print(f"    {line}")
        if q.evidence:
            print("\n  Evidence")
            for e in q.evidence:
                ev = data.evidence[e]
                print(f"    {pick(ev['ref'], lang)}")
                print(f"      {ev['ar']}")
                if lang != "ar" and ev.get("text"):
                    print(f"      {pick(ev['text'], lang)}")
    if not args.question:
        print(f"\none question in full:  fqb topic {topic.id} QUESTION")
    return 0


def cmd_term(args) -> int:
    from fiqhboard.core.data import SCHOOL_IDS, load, pick

    data = load()
    terms = list(data.glossary.values())
    if args.word:
        w = args.word.casefold()
        exact = [g for g in terms if g["id"] == w]
        terms = exact or [g for g in terms
                          if w in " ".join([g["id"], g["latin"], g["ar"], *g["def"].values()]).casefold()]
    def senses(g):
        return {s: pick(data.school_terms[s][g["id"]], args.lang) for s in SCHOOL_IDS
                if g["id"] in data.school_terms[s]}

    if args.json:
        _dump([{"id": g["id"], "latin": g["latin"], "ar": g["ar"], "kind": g["kind"],
                "definition": pick(g["def"], args.lang), "schools": senses(g)} for g in terms])
        return 0 if terms else 1
    if not terms:
        print(f"no term matches {args.word!r}", file=sys.stderr)
        return 1
    for g in terms:
        print(f"{g['latin']}  {g['ar']}   [{g['id']}, {g['kind']}]")
        print(f"    {pick(g['def'], args.lang)}")
        for school, text in senses(g).items():
            print(f"    {pick(data.school(school)['name'], args.lang)}: {text}")
        print()
    return 0


def cmd_sources(args) -> int:
    from fiqhboard.core.data import SCHOOL_IDS, load, pick

    data = load()
    if args.json:
        _dump(list(data.works.values()))
        return 0
    for school in (*SCHOOL_IDS, None):
        works = sorted((w for w in data.works.values() if w["school"] == school), key=lambda w: w["died"])
        if not works:
            continue
        print(pick(data.school(school)["name"], args.lang) if school else "Comparative")
        for w in works:
            print(f"    {w['title']} — {w['author']} (d. {w['died']})    {w['title_ar']} — {w['author_ar']}")
        print()
    print("Death years are hijri.")
    return 0


def cmd_config(args) -> int:
    try:
        if args.key is None:
            for key in config.DEFAULTS:
                print(f"{key} = {config.get(key)}")
            print(f"\n(kept in {config.settings_path()})")
        elif args.value is None:
            print(config.get(args.key))
        else:
            value = float(args.value) if args.key in ("view.text_scale", "view.arabic_scale") else args.value
            config.set(args.key, value)
            print(f"{args.key} = {config.get(args.key)}")
    except (config.ConfigError, config.StoreError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


def cmd_validate(args) -> int:
    from fiqhboard.core.data import data_folder
    from fiqhboard.core.validate import validate

    folder = args.folder or str(data_folder())
    report = validate(folder)
    shown = report.errors if args.errors_only else report.issues
    if args.json:
        _dump({"folder": folder, "ok": report.ok, "counts": report.counts,
               "issues": [i.__dict__ for i in shown]})
        return 0 if report.ok else 1
    for issue in shown:
        print(issue)
    c = report.counts
    if shown:
        print()
    print(f"{folder}\n  {c['topics']} topics, {c['questions']} questions, {c['positions']} positions, "
          f"{c['terms']} terms, {c['works']} works, {c['evidence']} pieces of evidence")
    print(f"  {len(report.errors)} error(s), {len(report.warnings)} warning(s): "
          + ("the data loads" if report.ok else "the data does NOT load"))
    return 0 if report.ok else 1


def cmd_search(args) -> int:
    from fiqhboard.core.data import load
    from fiqhboard.core.search import KINDS, search

    data = load()
    hits = search(data, " ".join(args.query), args.lang, kinds=tuple(args.kind or KINDS), limit=args.limit)
    if args.json:
        _dump([h.__dict__ for h in hits])
        return 0 if hits else 1
    if not hits:
        print("nothing found", file=sys.stderr)
        return 1
    for h in hits:
        where = f"{h.topic} {h.question}" if h.kind == "question" else h.id
        print(f"{h.kind:<9} {h.title}")
        print(f"          {where}")
        if h.snippet:
            print(f"          {h.snippet[:160]}")
    print(f"\n{len(hits)} result(s)   open one:  fqb topic TOPIC QUESTION  ·  fqb term TERM")
    return 0


def cmd_stats(args) -> int:
    from fiqhboard.core import stats
    from fiqhboard.core.data import SCHOOL_IDS, load, pick

    data = load()
    topics = set(args.topic) if args.topic else None
    unknown = sorted((topics or set()) - {t.id for t in data.topics})
    if unknown:
        print(f"no topic {', '.join(unknown)}; the topics: {', '.join(t.id for t in data.topics)}", file=sys.stderr)
        return 2
    pairs = stats.pairwise(data, topics)
    alone = stats.alone(data, topics)
    per_topic = [c for c in stats.by_topic(data) if topics is None or c.topic in topics]
    if args.json:
        _dump({"totals": stats.totals(data),
               "pairs": {f"{a}/{b}": {"same": v[0], "of": v[1]} for (a, b), v in pairs.items() if a < b},
               "alone": alone,
               "topics": [{"topic": c.topic, "questions": c.questions, "agree": c.agree} for c in per_topic],
               "sections": [{"section": c.key, "topics": list(c.topics), "questions": c.questions, "agree": c.agree,
                             "apart": list(c.apart) if c.apart else None, "apart_count": c.apart_count}
                            for c in stats.by_section(data)]})
        return 0
    names = {s: pick(data.school(s)["name"], args.lang) for s in SCHOOL_IDS}
    w = max(len(n) for n in names.values()) + 2
    print("How often two schools give the same answer (relied-upon views)\n")
    print(" " * w + "".join(f"{names[s]:>{w}}" for s in SCHOOL_IDS))
    for a in SCHOOL_IDS:
        cells = []
        for b in SCHOOL_IDS:
            same, total = pairs[(a, b)]
            cells.append(f"{'—':>{w}}" if a == b else f"{(same / total if total else 0):>{w}.0%}")
        print(f"{names[a]:<{w}}" + "".join(cells))
    print("\nStanding alone (one school against the other three)\n")
    for s in SCHOOL_IDS:
        print(f"  {names[s]:<{w}}{'█' * alone[s]} {alone[s]}")
    if topics is None:
        print("\nSection by section\n")
        for c in stats.by_section(data):
            apart = (f"   most often apart: {names[c.apart[0]]} and {names[c.apart[1]]} ({c.apart_count})"
                     if c.apart else "")
            print(f"  {c.key:<20} {c.questions:>3} questions   {c.differ:>3} differ{apart}")
    print("\nTopics\n")
    for c in per_topic:
        print(f"  {c.topic:<20} {c.questions:>3} questions   {c.agree:>3} the four agree   {c.differ:>3} differ")
    return 0


def cmd_schools(args) -> int:
    from fiqhboard.core.data import SCHOOL_IDS, load, pick

    data = load()
    if args.json:
        _dump({"schools": list(data.schools), "usul": data.usul})
        return 0
    lang = args.lang
    if not args.usul:
        for s in data.schools:
            span = f"  ({s['born']}–{s['died']} AH)" if s.get("born") and s.get("died") else ""
            print(f"{pick(s['name'], lang)}{span}")
            for key, title in (("founder", "imam"), ("city", "city"), ("students", "carried on by"),
                               ("regions", "followed today in")):
                if s.get(key):
                    print(f"  {title + ':':<19}{pick(s[key], lang)}")
            print()
    if data.usul:
        marks = {"yes": "●", "limited": "◐", "no": "○"}
        names = {s: pick(data.school(s)["name"], lang) for s in SCHOOL_IDS}
        labels = [pick(r["label"], lang) for r in data.usul["rows"]]
        w = max(len(x) for x in labels) + 2
        c = max(len(n) for n in names.values()) + 2
        print(pick(data.usul["title"], lang) + "   (● yes  ◐ in part  ○ no)\n")
        print(" " * w + "".join(f"{names[s]:^{c}}" for s in SCHOOL_IDS))
        for row, text in zip(data.usul["rows"], labels):
            print(f"{text:<{w}}" + "".join(f"{marks[row['positions'][s]['use']]:^{c}}" for s in SCHOOL_IDS))
        print("\nThe notes of each cell: fqb schools --usul --json")
    return 0


def cmd_data(args) -> int:
    from fiqhboard.core import data as core_data
    from fiqhboard.core import sync

    if args.action == "manifest":
        import json as _json
        from pathlib import Path as _Path

        root = _Path(args.folder or ".").expanduser()
        made = sync.build_manifest(root, sync.REQUIRES)
        path = root / sync.MANIFEST
        try:
            old = _json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            old = {}
        same = old.get("files") == made["files"] and old.get("requires") == made["requires"]
        if args.check:
            print("manifest.json is up to date" if same else "manifest.json is out of date: run fqb data manifest")
            return 0 if same else 1
        if not same:
            path.write_text(_json.dumps(made, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{path}: {len(made['files'])} files" + ("" if not same else " (unchanged)"))
        return 0
    if args.action == "update":
        def step(done, total):
            print(f"\r  {done}/{total} files", end="", flush=True)

        result = sync.update(force=args.force, progress=step)
        print("\r", end="")
        text = {"updated": f"updated: {result.changed} file(s) from {result.source} (built {result.built})",
                "current": f"up to date (built {result.built}, from {result.source})",
                }.get(result.status, f"{result.status}: {result.message}")
        print(text)
        return 0 if result.status in ("updated", "current") else 1
    st = sync.state()
    print(f"in use      {core_data.data_folder()}")
    print(f"downloaded  {sync.folder()}" + ("" if sync.usable() else "  (not yet)"))
    print(f"bundled     {core_data.DATA_DIR}")
    if st.get("built"):
        print(f"built       {st['built']}  from {st.get('source')}")
    if st.get("checked"):
        import time as _time
        print(f"checked     {_time.strftime('%Y-%m-%d %H:%M', _time.localtime(float(st['checked'])))}")
    print("sources     " + "  ".join(sync.remotes()))
    return 0


def cmd_book(args) -> int:
    from fiqhboard.core import books

    entries = books.catalog()
    if not entries:
        print("the list of books could not be read: no network, and none kept yet", file=sys.stderr)
        return 1
    if not args.work:
        rows = [{"work": e.id, "title": e.title_ar, "volumes": e.volumes, "size_mb": round(e.bytes / 1e6, 1),
                 "downloaded": books.downloaded(e)} for e in entries.values()]
        if args.json:
            _dump(rows)
        else:
            for r in rows:
                print(f"{'✓' if r['downloaded'] else ' '} {r['work']:<12} {r['size_mb']:>5} MB  {r['title']}")
        return 0
    entry = entries.get(args.work)
    if entry is None:
        print(f"no such book: {args.work} (fqb book lists them)", file=sys.stderr)
        return 1
    if args.remove:
        books.remove(entry)
        print(f"removed {books.path_of(entry)}")
        return 0
    if not books.downloaded(entry):
        def step(done, total):
            if sys.stderr.isatty():
                print(f"\r  {done / 1e6:.1f}/{(total or entry.bytes) / 1e6:.1f} MB", end="", file=sys.stderr, flush=True)
        try:
            books.download(entry, step)
        except OSError as e:
            print(f"\ndownload failed: {e}", file=sys.stderr)
            return 1
        if sys.stderr.isatty():
            print("\r", end="", file=sys.stderr)
    if args.download:
        print(f"{books.path_of(entry)}")
        return 0
    book = books.open_book(entry)
    if args.toc:
        rows = [{"level": h.level, "title": h.title, "page": book.label(h.page)} for h in book.toc]
        if args.json:
            _dump(rows)
        else:
            for r in rows:
                print(f"{r['page']:>8}  {'  ' * (r['level'] - 1)}{r['title']}")
        return 0
    if args.search:
        hits = book.search(args.search, limit=args.limit)
        if args.json:
            _dump([{"page": book.label(i), "text": text} for i, text in hits])
        else:
            for i, text in hits:
                print(f"{book.label(i):>8}  …{text}…")
            if not hits:
                print("not found")
        return 0 if hits else 1
    vol, page = None, 1
    if args.page:
        a, _sep, b = args.page.partition("/")
        try:
            vol, page = (int(a), int(b)) if b else (None, int(a))
        except ValueError:
            print(f"not a page: {args.page} (16, or volume/page as 1/16)", file=sys.stderr)
            return 1
    index = book.find_page(vol, page)
    if index is None:
        print(f"no page {args.page} in {args.work}", file=sys.stderr)
        return 1
    if args.json:
        _dump({"work": entry.id, "page": book.label(index),
               "chapter": [h.title for h in book.chapter_of(index)], "text": book.page_text(index)})
    else:
        print(f"{entry.title_ar} · {book.label(index)} · " + " ‹ ".join(h.title for h in book.chapter_of(index)))
        print()
        print(book.page_text(index))
    return 0


def cmd_shortcut(args) -> int:
    from fiqhboard.core import shortcut

    program, extra, how = shortcut.launch_command()
    try:
        made = shortcut.create(desktop=not args.no_desktop, menu=not args.no_menu)
    except OSError as exc:
        print(f"The shortcut could not be created: {exc}", file=sys.stderr)
        return 1
    for what, path in made:
        print(f"  {what:8} {path}")
    print(f"It starts {how}: {' '.join([program, *extra])}")
    return 0


def cmd_scholar(args) -> int:
    from fiqhboard.core.data import load, pick
    from fiqhboard.core.scholars import ce

    data = load()
    s = data.scholars
    if not s:
        print("this data folder has no scholars (scholars.json)", file=sys.stderr)
        return 2
    lang = args.lang

    def one(words: str) -> str | None:
        hits = s.find(words, lang)
        if not hits:
            print(f"no one called {words!r}; try: fqb scholar", file=sys.stderr)
        return hits[0] if hits else None

    if not args.name:
        if args.json:
            _dump(s.raw)
            return 0
        for gen, people in s.layers().items():
            print(pick(s.generations[gen]["name"], lang))
            for pid in people:
                p = s.people[pid]
                print(f"  {s.name(pid, lang, honor=True):<44}{s.arabic(pid, honor=False):<28}† {p['died']} AH   ({pid})")
        print(f"\n{len(s.people)} people, {len(s.links)} links, {len(s.meetings)} meetings — "
              "fqb scholar NAME · fqb scholar NAME --chain OTHER")
        return 0
    pid = one(" ".join(args.name))
    if not pid:
        return 2
    if args.chain:
        other = one(args.chain)
        if not other:
            return 2
        path = s.chain(pid, other)
        if args.json:
            _dump(path)
            return 0
        if not path:
            print(f"no line of teaching between {s.name(pid, lang)} and {s.name(other, lang)} in this data")
            return 1
        for i, step in enumerate(path):
            print(("  " * i) + ("↳ " if i else "") + f"{s.name(step, lang, honor=True)}  {s.arabic(step)}")
        return 0
    p = s.people[pid]
    if args.json:
        _dump({"person": p, "teachers": s.teachers(pid), "students": s.students(pid), "meetings": s.meetings_of(pid)})
        return 0
    where = s.work

    def cite(src: dict) -> str:
        place = f"{src['vol']}/{src['page']}" if src.get("page") else src.get("section", "")
        return f"{where.get('author', '')}, {where.get('title', '')}, {place}"

    print(f"{s.name(pid, lang, honor=True)}   {s.arabic(pid)}")
    years = (f"{p['born']}–" if p.get("born") is not None else "") + f"{p['died']} AH ({ce(p['died'])} CE)"
    gen = pick(s.generations[p["generation"]]["name"], lang)
    print(f"  {gen} · {years}" + (f" · {pick(data.school(p['school'])['name'], lang)}" if p.get("school") else ""))
    if p.get("cities"):
        print("  " + " → ".join(pick(s.cities[c]["name"], lang) for c in p["cities"]))
    print(f"\n  {pick(p['life'], lang)}")
    for title, links, end in (("learned from", s.teachers(pid), "from"), ("taught", s.students(pid), "to")):
        if links:
            print(f"\n  {title}:")
            for link in links:
                kind = pick(s.kinds[link["kind"]]["name"], lang)
                print(f"    {s.name(link[end], lang, honor=True)}  ({kind})")
                for src in link.get("sources", []):
                    print(f"      « {src['quote']} »  — {cite(src)}")
    for m in s.meetings_of(pid):
        others = ", ".join(s.name(o, lang) for o in m["people"] if o != pid)
        print(f"\n  met {others} in {pick(s.cities[m['place']]['name'], lang)}: {pick(m['about'], lang)}")
        for src in m["sources"]:
            print(f"      « {src['quote']} »  — {cite(src)}")
    print()
    for src in p["sources"]:
        print(f"  « {src['quote']} »  — {cite(src)}")
    return 0


def cmd_export(args) -> int:
    from fiqhboard.core import export
    from fiqhboard.core.data import load, pick

    data = load()
    topic = data.topic(args.topic)
    if not topic:
        print(f"no topic {args.topic!r}; the topics: {', '.join(t.id for t in data.topics)}", file=sys.stderr)
        return 2
    if args.question and args.question not in [q.id for q in topic.questions]:
        print(f"no question {args.question!r} in {topic.id}", file=sys.stderr)
        return 2
    out = args.output or f"{topic.id}{'-' + args.question if args.question else ''}.{args.format}"
    if args.format == "png":
        if out == "-":
            print("an image goes to a file: -o FILE.png", file=sys.stderr)
            return 2
        try:
            from fiqhboard.gui.snapshot import topic_png
        except ImportError:
            print("PNG needs PySide6:  pip install PySide6", file=sys.stderr)
            return 1
        try:
            topic_png(topic.id, out, args.lang, args.question)
        except OSError as error:
            print(error, file=sys.stderr)
            return 1
    elif args.format == "pdf":
        if out == "-":
            print("a PDF goes to a file: -o FILE.pdf", file=sys.stderr)
            return 2
        try:
            from fiqhboard.gui.pdf import html_to_pdf
        except ImportError:
            print("PDF needs PySide6:  pip install PySide6", file=sys.stderr)
            return 1
        try:
            html_to_pdf(export.page_html(data, topic, args.lang, args.question), out, pick(topic.title, args.lang))
        except OSError as error:
            print(error, file=sys.stderr)
            return 1
    else:
        text = (export.markdown if args.format == "md" else export.page_html)(data, topic, args.lang, args.question)
        if out == "-":
            print(text)
            return 0
        try:
            export.write_atomic(out, text)
        except OSError as error:
            print(f"cannot write {out}: {error.strerror or error}", file=sys.stderr)
            return 1
    print(f"wrote {out}")
    return 0


def cmd_bookmark(args) -> int:
    from fiqhboard.core import bookmarks
    from fiqhboard.core.data import load, pick

    if args.action in ("export", "import"):
        if not args.topic:
            print(f"fqb bookmark {args.action} FILE", file=sys.stderr)
            return 2
        if args.action == "export":
            try:
                print(f"{bookmarks.export_to(args.topic)} saved question(s) written to {args.topic}")
            except OSError as error:
                print(error, file=sys.stderr)
                return 1
        else:
            try:
                added, updated = bookmarks.import_from(args.topic)
            except (OSError, ValueError) as error:
                print(error, file=sys.stderr)
                return 2
            print(f"{added} added, {updated} note(s) filled in")
        return 0
    if args.action != "list":
        if not (args.topic and args.question):
            print(f"fqb bookmark {args.action} TOPIC QUESTION", file=sys.stderr)
            return 2
        data = load()
        topic = data.topic(args.topic)
        if args.action in ("add", "note", "folder") and (not topic or args.question not in [q.id for q in topic.questions]):
            print(f"no question {args.topic} {args.question} (see: fqb topics)", file=sys.stderr)
            return 2
        try:
            if args.action == "add":
                new = bookmarks.add(args.topic, args.question, args.note, args.folder or "")
                print("saved" if new else "already saved" + (" (note updated)" if args.note else ""))
            elif args.action == "folder":
                if args.folder is None:
                    print("fqb bookmark folder TOPIC QUESTION --folder NAME   (an empty NAME: no folder)", file=sys.stderr)
                    return 2
                if not bookmarks.set_folder(args.topic, args.question, args.folder):
                    print(f"{args.topic} {args.question} is not saved (fqb bookmark add …)", file=sys.stderr)
                    return 1
                print(f"in the folder {args.folder}" if args.folder.strip() else "in no folder")
            elif args.action == "remove":
                print("removed" if bookmarks.remove(args.topic, args.question) else "it was not saved")
            elif bookmarks.set_note(args.topic, args.question, args.note):
                print("note saved")
            else:
                print(f"{args.topic} {args.question} is not saved (fqb bookmark add …)", file=sys.stderr)
                return 1
        except OSError as error:                      # config.StoreError: bookmarks.json unreadable or locked
            print(error, file=sys.stderr)
            return 1
        return 0
    items = bookmarks.items()
    if args.folder is not None:
        items = [b for b in items if b.folder == " ".join(args.folder.split())]
    if args.json:
        _dump([b.__dict__ for b in items])
        return 0
    if not items:
        print("nothing saved yet:  fqb bookmark add TOPIC QUESTION")
        return 0
    data = load()
    for b in items:
        topic = data.topic(b.topic)
        q = next((x for x in topic.questions if x.id == b.question), None) if topic else None
        text = pick(q.text, args.lang) if q else "(no longer in the data)"
        print(f"{b.topic} {b.question}   {text}" + (f"   [{b.folder}]" if b.folder else "")
              + (f"\n    note: {b.note}" if b.note else ""))
    print(f"\n(kept in {config.bookmarks_path()})")
    return 0


def cmd_diagram(args) -> int:
    from fiqhboard.core import diagram
    from fiqhboard.core.data import SCHOOL_IDS, cite, load, pick

    data = load()
    if not args.diagram:
        for d in data.diagrams:
            print(f"{d.id:<10} {pick(d.title, args.lang)}")
        print("\none diagram:  fqb diagram ID [--school hanafi]")
        return 0
    d = data.diagram(args.diagram)
    if not d:
        print(f"no diagram {args.diagram!r}; the diagrams: {', '.join(x.id for x in data.diagrams)}", file=sys.stderr)
        return 2
    schools = args.school or list(SCHOOL_IDS)
    if args.output:
        if not args.output.lower().endswith((".png", ".pdf")):
            print("the file ends in .png or .pdf", file=sys.stderr)
            return 2
        if len(schools) not in (1, 4):
            print("one school (--school X) or all four", file=sys.stderr)
            return 2
        try:
            from fiqhboard.gui.snapshot import diagram_file
        except ImportError:
            print("Drawing needs PySide6:  pip install PySide6", file=sys.stderr)
            return 1
        try:
            diagram_file(d.id, args.output, args.lang, schools[0] if len(schools) == 1 else "all")
        except OSError as error:
            print(error, file=sys.stderr)
            return 1
        print(f"wrote {args.output}")
        return 0
    if args.json:
        def as_dict(n):
            return ({"id": n.id, "kind": n.kind, "ruling": pick(n.text, args.lang), "note": pick(n.note, args.lang)}
                    if n.leaf else {"id": n.id, "ask": pick(n.text, args.lang),
                                    "options": [{"label": pick(c.edge, args.lang), "to": as_dict(c)}
                                                for c in n.children]})
        _dump({"id": d.id, "title": pick(d.title, args.lang), "status": d.status,
               "trees": {s: as_dict(d.trees[s]) for s in schools}})
        return 0
    print(pick(d.title, args.lang))
    print("=" * len(pick(d.title, args.lang)))
    if d.lead:
        print(pick(d.lead, args.lang))
    for s in schools:
        print(f"\n— {pick(data.school(s)['name'], args.lang)} —   ({cite(data, d.sources[s])})")
        print(diagram.text(d.trees[s], args.lang))
    print("\nFor learning, not fatwa: for your own situation, ask a qualified scholar."
          + ("  Every branch is a draft." if d.status == "draft" else ""))
    return 0


def cmd_db(args) -> int:
    from fiqhboard.core import db
    from fiqhboard.core.data import load

    if args.action == "build":
        try:
            counts = db.build(load(), args.output)
        except OSError as error:
            print(f"cannot write {args.output}: {error.strerror or error}", file=sys.stderr)
            return 1
        print(f"wrote {args.output}: " + ", ".join(f"{v} {k}" for k, v in counts.items() if k not in ("version",)))
        return 0
    if args.action == "info":
        path = args.arg or args.output
        if not os.path.exists(path):
            print(f"no such file: {path}", file=sys.stderr)
            return 2
        for k, v in db.info(path).items():
            print(f"{k:<10} {v}")
        return 0
    if not args.arg:
        print("fqb db search WORDS [-o FILE]", file=sys.stderr)
        return 2
    if not os.path.isfile(args.output):
        print(f"no such file: {args.output} (fqb db build -o {args.output})", file=sys.stderr)
        return 2
    try:
        rows = db.search(args.output, args.arg)
    except Exception as error:         # sqlite3.DatabaseError: not a fiqhboard file, or a damaged one
        print(f"{args.output}: {error}", file=sys.stderr)
        return 2
    for kind, key in rows:
        print(f"{kind:<9} {key}")
    return 0 if rows else 1


def _run_plan(plan: list, yes: bool) -> None:
    import subprocess

    for argv in plan:
        shown = " ".join(argv)
        if argv[0] in ("sudo", "powershell") and not yes:
            how = "a Windows prompt will ask for administrator rights" if argv[0] == "powershell" else "sudo"
            answer = input(f"Update a copy that needs administrator rights ({how})?\n  {shown}\n[y/N] ").strip().lower()
            if answer not in ("y", "yes", "e", "evet"):
                print("  skipped")
                continue
        print(f"$ {shown}")
        code = subprocess.run(getattr(argv, "run", argv), check=False).returncode
        if code != 0:
            print(f"  ended with code {code}")


def cmd_doctor(args) -> int:
    from fiqhboard import doctor

    report = doctor.diagnose(check_pypi=not args.offline)
    print(doctor.as_text(report))
    if not args.fix or not report.fixes:
        return 1 if report.problems else 0
    print()
    _run_plan(report.fixes, args.yes)
    after = doctor.diagnose(check_pypi=not args.offline)
    print("\nAfter updating:\n" + doctor.as_text(after))
    note = doctor.lag_note(after)
    if note:
        print("\n" + note)
    return 1 if after.problems else 0


def cmd_update(args) -> int:
    """Every copy of fiqhboard updated where it is installed; nothing removed or moved."""
    from fiqhboard import doctor

    report = doctor.diagnose(check_pypi=True)
    if args.check:
        print(f"fiqhboard {report.running_version}"
              + (f" → {report.latest} on PyPI" if report.latest and report.fixes else
                 (" (up to date)" if report.latest else " (PyPI could not be reached)")))
        return 0
    if not report.fixes:
        print(f"fiqhboard {report.running_version} is up to date"
              + (f" (latest on PyPI: {report.latest})." if report.latest else " (PyPI could not be reached)."))
        return 0
    print("Updating every copy of fiqhboard where it is installed:")
    _run_plan(report.fixes, args.yes)
    after = doctor.diagnose(check_pypi=True)
    print("\n" + doctor.as_text(after))
    note = doctor.lag_note(after)
    if note:
        print("\n" + note)
    print("\nIf the shell still starts an old copy, open a new terminal (or run: hash -r).")
    return 1 if after.problems else 0


COMMANDS = {"topics": cmd_topics, "topic": cmd_topic, "term": cmd_term, "sources": cmd_sources,
            "config": cmd_config, "validate": cmd_validate, "search": cmd_search, "stats": cmd_stats, "schools": cmd_schools, "scholar": cmd_scholar,
            "export": cmd_export, "bookmark": cmd_bookmark, "diagram": cmd_diagram, "db": cmd_db,
            "doctor": cmd_doctor, "update": cmd_update, "shortcut": cmd_shortcut, "data": cmd_data, "book": cmd_book}


def main(argv=None) -> int:
    _utf8_output()
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in VERSION_WORDS:
        print(f"{APP_NAME} {__version__}")
        return 0
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in COMMANDS:
        try:
            return COMMANDS[args.command](args)
        except ValueError as error:      # DataError: the data folder did not pass the validator
            if type(error).__name__ != "DataError":
                raise
            print(error, file=sys.stderr)
            return 2
        except BrokenPipeError:          # `fqb topics | head`: the reader left early, which is fine
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
            return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
