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
    fqb bookmark [add|remove|note] …        the saved questions, the same as the window's star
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
            "The data in this version is a pilot: every position is a draft whose volume and page\n"
            "are still to be checked. For learning, not fatwa."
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
    p.add_argument("--limit", type=int, default=30)
    lang_and_json(p)
    p = sub.add_parser("stats", help="how often two schools give the same answer, who stands alone, each topic")
    p.add_argument("--topic", action="append", help="only these topics (repeatable)")
    lang_and_json(p)
    p = sub.add_parser("export", help="a topic, or one of its questions, as Markdown, HTML or PDF")
    p.add_argument("topic", help="topic id (see: topics)")
    p.add_argument("question", nargs="?", help="only this question")
    p.add_argument("-f", "--format", choices=["md", "html", "pdf"], default="md")
    p.add_argument("-o", "--output", help="the file (default: TOPIC[-QUESTION].FORMAT; md and html: - for the screen)")
    p.add_argument("--lang", choices=config.CONTENT_LANGUAGES, default=config.get("content.language"))
    p = sub.add_parser("bookmark", help="saved questions: list, add, remove, note")
    p.add_argument("action", nargs="?", default="list", choices=["list", "add", "remove", "note"])
    p.add_argument("topic", nargs="?")
    p.add_argument("question", nargs="?")
    p.add_argument("--note", default="", help="your note (add, note)")
    lang_and_json(p)
    p = sub.add_parser("validate", help="check a data folder (without one: the bundled data)")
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
    elif args.agree or args.differ:
        want = compare.AGREE if args.agree else compare.DIFFER
        questions = [q for q in questions if compare.agreement(q) == want]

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
                lines.append(source + ("" if checked(p) else "  (volume and page to be checked)"))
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
            value = float(args.value) if args.key == "view.text_scale" else args.value
            config.set(args.key, value)
            print(f"{args.key} = {config.get(args.key)}")
    except (config.ConfigError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


def cmd_validate(args) -> int:
    from fiqhboard.core.data import DATA_DIR
    from fiqhboard.core.validate import validate

    folder = args.folder or str(DATA_DIR)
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
    pairs = stats.pairwise(data, topics)
    alone = stats.alone(data, topics)
    per_topic = [c for c in stats.by_topic(data) if topics is None or c.topic in topics]
    if args.json:
        _dump({"totals": stats.totals(data),
               "pairs": {f"{a}/{b}": {"same": v[0], "of": v[1]} for (a, b), v in pairs.items() if a < b},
               "alone": alone,
               "topics": [{"topic": c.topic, "questions": c.questions, "agree": c.agree} for c in per_topic]})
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
    print("\nTopics\n")
    for c in per_topic:
        print(f"  {c.topic:<20} {c.questions:>3} questions   {c.agree:>3} the four agree   {c.differ:>3} differ")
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
    if args.format == "pdf":
        if out == "-":
            print("a PDF goes to a file: -o FILE.pdf", file=sys.stderr)
            return 2
        try:
            from fiqhboard.gui.pdf import html_to_pdf
        except ImportError:
            print("PDF needs PySide6:  pip install PySide6", file=sys.stderr)
            return 1
        html_to_pdf(export.page_html(data, topic, args.lang, args.question), out, pick(topic.title, args.lang))
    else:
        text = (export.markdown if args.format == "md" else export.page_html)(data, topic, args.lang, args.question)
        if out == "-":
            print(text)
            return 0
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print(f"wrote {out}")
    return 0


def cmd_bookmark(args) -> int:
    from fiqhboard.core import bookmarks
    from fiqhboard.core.data import load, pick

    if args.action != "list":
        if not (args.topic and args.question):
            print(f"fqb bookmark {args.action} TOPIC QUESTION", file=sys.stderr)
            return 2
        data = load()
        topic = data.topic(args.topic)
        if args.action in ("add", "note") and (not topic or args.question not in [q.id for q in topic.questions]):
            print(f"no question {args.topic} {args.question} (see: fqb topics)", file=sys.stderr)
            return 2
        if args.action == "add":
            new = bookmarks.add(args.topic, args.question, args.note)
            print("saved" if new else "already saved" + (" (note updated)" if args.note else ""))
        elif args.action == "remove":
            print("removed" if bookmarks.remove(args.topic, args.question) else "it was not saved")
        else:
            bookmarks.set_note(args.topic, args.question, args.note)
            print("note saved")
        return 0
    items = bookmarks.items()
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
        print(f"{b.topic} {b.question}   {text}" + (f"\n    note: {b.note}" if b.note else ""))
    print(f"\n(kept in {config.bookmarks_path()})")
    return 0


COMMANDS = {"topics": cmd_topics, "topic": cmd_topic, "term": cmd_term, "sources": cmd_sources,
            "config": cmd_config, "validate": cmd_validate, "search": cmd_search, "stats": cmd_stats,
            "export": cmd_export, "bookmark": cmd_bookmark}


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
