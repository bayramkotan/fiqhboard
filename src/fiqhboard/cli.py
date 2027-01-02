"""The command line, `fqb` (or `fiqhboard`). It never imports Qt.

The window and the command line give the same answer, both from fiqhboard.core. Every command, its options and
its examples are described once, in COMMANDS_DOC below: the parser's --help, `fqb help`, the README's
command-line section (tools/cli_docs.py) and the command-line page of fiqhboard.com are all made from it.
"""

import argparse
import json
import os
import sys

from fiqhboard import APP_NAME, __version__, config
from fiqhboard import cli_style as st

VERSION_WORDS = {"-v", "-V", "--version", "--v", "--V", "version"}
SCHOOLS = ("hanafi", "maliki", "shafii", "hanbali")

# group id → title, in the order the README and the site show them
GROUPS = {
    "read": "Read the comparison",
    "compare": "Compare the schools",
    "learn": "Terms, evidence and the schools",
    "books": "The books and the scholars",
    "yours": "Your own copy: saved questions, exports, settings",
    "data": "The data and the installation",
}

# name → (group, one line, longer description, [(example, what it shows)]); the order is the order of `fqb --help`
COMMANDS_DOC = {
    "topics": ("read", "the topics and their questions",
               "Every topic with its questions; = marks a row where the four schools agree, ≠ one where they differ.",
               [("fqb topics", "every topic, book by book"),
                ("fqb topics --book prayer", "only the topics of one book (any part of its name)"),
                ("fqb topics --differ", "only the questions on which the schools differ")]),
    "tree": ("read", "the books, their topics and how often the four agree",
             "The catalogue as a tree: each book, its topics, their questions, and a bar of how often the four "
             "schools give the same answer.",
             [("fqb tree", "the whole catalogue"), ("fqb tree --book purity", "one book")]),
    "topic": ("read", "a topic as a table, or one of its questions in full",
              "A topic as a table — one question per row, the four schools in the columns, each with its answer, its "
              "own term and the basis it rests on. With a question: that row in full, with each school's note, its "
              "other views, its source (volume and page) and the passage quoted from it, and the verses and hadith.",
              [("fqb topic wudu.obligatory", "the obligatory acts of wudu as a table"),
               ("fqb topic wudu.obligatory --differ", "only the rows where they differ"),
               ("fqb topic wudu.obligatory niyya", "one question in full, with the quoted passages"),
               ("fqb topic wudu.obligatory niyya --lang tr", "the same in Turkish")]),
    "question": ("read", "one question in full, found by its id alone",
                 "The same as `fqb topic TOPIC QUESTION`, without having to know the topic: give the question's id, or "
                 "TOPIC/QUESTION. --school shows only some schools.",
                 [("fqb q niyya", "the question niyya, wherever it is"),
                  ("fqb q khuff.wiping/part --school maliki --school hanbali", "two schools only")]),
    "today": ("read", "the question of the day",
              "One question a day, the same all day and the same as on the start page, the phone and fiqhboard.com; "
              "the next day another, walking through every question.",
              [("fqb today", "today's question, in full"), ("fqb today --date 2027-01-01", "the question of another day")]),
    "random": ("read", "a question picked at random",
               "A question picked at random, in full — from every topic, from some, or only among those where the "
               "schools differ.",
               [("fqb random", "any question"), ("fqb random --differ --topic salat.times", "a difference about prayer times")]),
    "compare": ("compare", "where two schools part, question by question",
                "Every question on which two schools give different answers, each side's answer and term next to the "
                "other, and in how many of the questions they agree. --same lists where they agree instead.",
                [("fqb compare hanafi shafii", "every question on which the Hanafis and the Shafi'is differ"),
                 ("fqb compare maliki hanbali --topic salat.times", "within one topic"),
                 ("fqb compare hanafi maliki --same", "where they give the same answer")]),
    "alone": ("compare", "the questions on which one school stands alone",
              "The questions on which one school gives an answer and the other three agree on another.",
              [("fqb alone hanbali", "where the Hanbalis stand alone"), ("fqb alone hanafi --json", "the same, as JSON")]),
    "stats": ("compare", "how often two schools agree, who stands alone, each topic",
              "A 4 × 4 table of how often two schools give the same answer, how often each stands alone, and book by "
              "book and topic by topic how often the four agree.",
              [("fqb stats", "everything"), ("fqb stats --topic salat.times --topic salat.acts", "only some topics")]),
    "school": ("compare", "one school: its imam, its works, whom it agrees with",
               "One school: its imam and city, the works its positions are quoted from, how many questions it answers, "
               "how often it agrees with each of the other three, and the questions where it stands alone.",
               [("fqb school maliki", "the Maliki school"), ("fqb school shafii --lang ar", "in Arabic")]),
    "schools": ("learn", "the four schools and the sources of law each builds on",
                "The four imams, their years and cities, who carried their schools on and where they are followed "
                "today; then the sources of law — Qur'an, sunna, ijma', qiyas, istihsan, maslaha … — and which school "
                "builds on which.",
                [("fqb schools", "the four schools and the table"), ("fqb schools --usul", "only the sources-of-law table")]),
    "term": ("learn", "the glossary: each term, and what it means in each school",
             "Rulings, concepts, method and ranks — each term's general definition and its sense in each school.",
             [("fqb term", "every term"), ("fqb term wajib", "one term: wajib means one thing to the Hanafis, another to the rest"),
              ("fqb glossary qiyas", "the same command under its other name")]),
    "evidence": ("learn", "the verses and hadith, and the questions that cite them",
                 "The evidence: each verse and hadith in Arabic with its translation, and every question that cites it.",
                 [("fqb evidence", "the list"), ("fqb evidence --kind hadith", "only the hadith"),
                  ("fqb evidence quran:5:6", "one verse and the questions resting on it")]),
    "search": ("learn", "search questions, topics, terms, evidence and works",
               "Search in English, Turkish or Arabic; diacritics, harakat and the forms of alef are ignored.",
               [("fqb search niyya", "intention, wherever it comes up"), ("fqb search النية", "in Arabic"),
                ("fqb search mest --kind question", "only questions")]),
    "diagram": ("learn", "decision diagrams, one tree per school",
                "A decision diagram as a text tree, one per school — for learning how each school reasons, never a "
                "fatwa. -o draws it as PNG or PDF.",
                [("fqb diagram", "the list"), ("fqb diagram sahw --school hanafi", "one school's tree"),
                 ("fqb diagram sahw -o sahw.pdf", "all four drawn into a PDF")]),
    "figure": ("learn", "the drawings at the head of a topic",
               "The drawings shown at the head of some topics (the acts of wudu, the postures of prayer, the times of "
               "prayer by the shadow …); -o writes one as an SVG file.",
               [("fqb figure", "the list"), ("fqb figure salat.times -o times.svg", "one drawing as SVG")]),
    "sources": ("books", "the works the positions are quoted from",
                "The works by school, with their authors and death years, and each one's permanent id and page on "
                "the Open Islamic Repo (openislamicrepo.com).",
                [("fqb sources", "the list")]),
    "book": ("books", "the books themselves: read a page, the contents, search one",
             "The works themselves, as their editions print them. Each is downloaded from fiqhboard-data the first time "
             "it is opened, checked against its SHA-256 and kept.",
             [("fqb book", "the books, and which are kept on this computer"),
              ("fqb book hidaya 1/16", "al-Hidaya, volume 1, page 16"),
              ("fqb book minhaj --toc", "the headings of the Minhaj"),
              ("fqb book radd --search \"مسح الأذنين\"", "every page of Radd al-Muhtar a phrase is on")]),
    "scholar": ("books", "the scholars: who learned from whom, who met whom",
                "The scholars behind the schools, from the Prophet ﷺ to the imams' students: life, teachers, students, "
                "meetings, each from al-Dhahabi's Siyar with volume and page. --chain draws the line of teaching.",
                [("fqb scholar", "everyone, generation by generation"), ("fqb scholar malik", "one person"),
                 ("fqb scholar shafii --chain ahmad", "the line of teaching from one to the other")]),
    "bookmark": ("yours", "saved questions: list, add, remove, note, folder, export, import",
                 "The saved questions, the same as the window's star.",
                 [("fqb bookmark", "the saved questions"),
                  ("fqb bookmark add wudu.obligatory niyya --note \"compare with ghusl\"", "save one with a note"),
                  ("fqb bookmark export saved.json", "to a file")]),
    "export": ("yours", "a topic or a question as Markdown, HTML, PDF, PNG, CSV or JSON",
               "A topic, or one of its questions, with its sources: Markdown, HTML, PDF and PNG as in the window; CSV "
               "for a spreadsheet (one row per question and school); JSON for programs.",
               [("fqb export khuff.wiping -f pdf", "a PDF"), ("fqb export salat.times -f csv -o times.csv", "a spreadsheet"),
                ("fqb export wudu.obligatory niyya -f md -o -", "one question as Markdown on the screen")]),
    "config": ("yours", "show or change a setting",
               "The settings the window uses: theme, languages, text size …",
               [("fqb config", "every setting"), ("fqb config view.theme dark", "change one"),
                ("fqb config colors.light.lapis '#1D4777'", "your own accent colour"),
                ("fqb config --reset appearance", "themes, colours and fonts back to the defaults"),
                ("fqb config --export my-settings.json", "take your settings to another computer")]),
    "info": ("data", "this copy: version, data, counts, folders",
             "The version, the data in use and where it came from, what it holds, and where settings, saved questions "
             "and books are kept.", [("fqb info", "everything at a glance")]),
    "data": ("data", "the data from fiqhboard-data: where it is, update it now",
             "The data is downloaded from fiqhboard-data once a day by the window; here you see where it is and can "
             "update it now.",
             [("fqb data", "which data is in use"), ("fqb data update", "download the newest now")]),
    "validate": ("data", "check a data folder", "Check a data folder: no position without a source, no unknown term.",
                 [("fqb validate", "the data in use"), ("fqb validate ~/Github/fiqhboard-data", "a clone of fiqhboard-data")]),
    "db": ("data", "the data as one SQLite file with a full-text index",
           "The whole data as one SQLite file with a full-text index, for your own queries.",
           [("fqb db build -o fiqhboard.db", "build it"), ("fqb db search niyya -o fiqhboard.db", "search it")]),
    "shortcut": ("data", "fiqhboard on the desktop and in the applications menu",
                 "Put fiqhboard on the desktop and in the applications menu, with its icon.",
                 [("fqb shortcut", "both"), ("fqb shortcut --no-desktop", "only the menu")]),
    "doctor": ("data", "every installed copy, and what is out of date",
               "Every copy of fiqhboard on the computer, which one each command starts, and what is out of date.",
               [("fqb doctor", "look"), ("fqb doctor --fix", "update the copies that are behind")]),
    "update": ("data", "update every copy where it is installed",
               "Update every copy of fiqhboard where it is installed (system, user, venv, pipx, clone).",
               [("fqb update --check", "only look"), ("fqb update", "update")]),
    "completion": ("data", "Tab completion for bash, zsh, fish or PowerShell",
                   "Print a completion script: Tab then completes commands, topics, questions, schools, books and "
                   "terms.",
                   [("fqb completion bash >> ~/.bashrc", "bash"), ("fqb completion zsh >> ~/.zshrc", "zsh"),
                    ("fqb completion fish > ~/.config/fish/completions/fqb.fish", "fish"),
                    ("fqb completion powershell >> $PROFILE", "PowerShell")]),
    "help": ("data", "help on one command", "The help of one command, with its examples.",
             [("fqb help compare", "how compare works")]),
}
ALIASES = {"question": ["q"], "term": ["glossary"], "book": ["books"]}


def _prog() -> str:
    name = os.path.basename(sys.argv[0] or "") if sys.argv else ""
    name = os.path.splitext(name)[0]
    return name if name in ("fiqhboard", "fqb") else "fiqhboard"


def _epilog(name: str, prog: str) -> str:
    examples = COMMANDS_DOC[name][3]
    w = max(len(e) for e, _ in examples) + 2
    lines = ["examples:"] + [f"  {e.replace('fqb', prog, 1):<{w}}{what}" for e, what in examples]
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    prog = _prog()
    groups = "\n".join(
        f"  {title.lower()}:\n" + "\n".join(f"    {n:<11}{doc[1]}" for n, doc in COMMANDS_DOC.items() if doc[0] == g)
        for g, title in GROUPS.items())
    parser = argparse.ArgumentParser(
        prog=prog,
        description="fiqhboard: comparative fiqh of the four Sunni schools (Hanafi, Maliki, Shafi'i, Hanbali).\n"
                    "Without a command the window opens.",
        usage=f"{prog} [--color WHEN] COMMAND [ARGS]   ({prog} help COMMAND for one command's examples)",
        epilog=(
            "commands:\n" + groups + "\n\n"
            "examples:\n"
            f"  {prog} today                         the question of the day\n"
            f"  {prog} topic wudu.obligatory niyya   one question in full, with the quoted passages\n"
            f"  {prog} compare hanafi shafii         where two schools part\n"
            f"  {prog} book hidaya 1/16              a page of al-Hidaya\n"
            f"  {prog} search النية                   search in Arabic, English or Turkish\n"
            "\n"
            "Each position gives the volume and page of its edition and quotes the passage. For learning, not fatwa."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    colour = argparse.ArgumentParser(add_help=False)
    colour.add_argument("--color", "--colour", dest="color", choices=("auto", "always", "never"),
                        default=argparse.SUPPRESS, help="colour the output: auto (on a terminal), always, never")
    colour.add_argument("--no-color", "--no-colour", dest="color", action="store_const", const="never",
                        default=argparse.SUPPRESS, help="no colour (also: the NO_COLOR environment variable)")
    parser.add_argument("--color", "--colour", dest="color", choices=("auto", "always", "never"), default="auto",
                        help="colour the output: auto (on a terminal, the default), always, never")
    parser.add_argument("--no-color", "--no-colour", dest="color", action="store_const", const="never",
                        help="no colour (also: the NO_COLOR environment variable)")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND", help=argparse.SUPPRESS)
    sub.add_parser("version", help="the version (also -v, -V, --version)")
    sub.add_parser("__complete", add_help=False).add_argument("words", nargs="*")

    def cmd(name: str) -> argparse.ArgumentParser:
        doc = COMMANDS_DOC[name]
        return sub.add_parser(name, aliases=ALIASES.get(name, []), help=doc[1], description=doc[2], prog=f"{prog} {name}",
                              epilog=_epilog(name, prog), parents=[colour],
                              formatter_class=argparse.RawDescriptionHelpFormatter)

    lang_default = config.get("content.language")

    def lang_and_json(p: argparse.ArgumentParser) -> None:
        p.add_argument("--lang", choices=config.CONTENT_LANGUAGES, default=lang_default,
                       help="content language: en, tr or ar (default: the window's, now %(default)s)")
        p.add_argument("--json", action="store_true", help="JSON instead of text, for programs")

    def topics_option(p: argparse.ArgumentParser) -> None:
        p.add_argument("--topic", action="append", metavar="TOPIC", help="only this topic (repeatable)")

    def agree_differ(p: argparse.ArgumentParser) -> None:
        show = p.add_mutually_exclusive_group()
        show.add_argument("--agree", action="store_true", help="only where the four schools agree")
        show.add_argument("--differ", action="store_true", help="only where they differ")

    p = cmd("topics")
    p.add_argument("--book", metavar="WORDS", help="only the topics of this book (any part of its name)")
    agree_differ(p)
    lang_and_json(p)
    p = cmd("tree")
    p.add_argument("--book", metavar="WORDS", help="only this book (any part of its name)")
    lang_and_json(p)
    p = cmd("topic")
    p.add_argument("topic", help="topic id, e.g. wudu.obligatory (see: fqb topics)")
    p.add_argument("question", nargs="?", help="question id, e.g. niyya")
    agree_differ(p)
    p.add_argument("--school", choices=SCHOOLS, action="append", help="only this school (repeatable)")
    lang_and_json(p)
    p = cmd("question")
    p.add_argument("question", help="the question's id (niyya), or TOPIC/QUESTION")
    p.add_argument("--school", choices=SCHOOLS, action="append", help="only this school (repeatable)")
    lang_and_json(p)
    p = cmd("today")
    p.add_argument("--date", metavar="YYYY-MM-DD", help="another day's question")
    lang_and_json(p)
    p = cmd("random")
    topics_option(p)
    agree_differ(p)
    p.add_argument("--seed", type=int, help="the same pick every time with the same number")
    lang_and_json(p)
    p = cmd("compare")
    p.add_argument("first", choices=SCHOOLS)
    p.add_argument("second", choices=SCHOOLS)
    topics_option(p)
    p.add_argument("--same", action="store_true", help="where they give the same answer, instead")
    p.add_argument("--count", action="store_true", help="only the numbers")
    lang_and_json(p)
    p = cmd("alone")
    p.add_argument("school", choices=SCHOOLS)
    topics_option(p)
    lang_and_json(p)
    p = cmd("stats")
    topics_option(p)
    lang_and_json(p)
    p = cmd("school")
    p.add_argument("school", choices=SCHOOLS)
    lang_and_json(p)
    p = cmd("schools")
    p.add_argument("--usul", action="store_true", help="only the sources-of-law table")
    lang_and_json(p)
    p = cmd("term")
    p.add_argument("word", nargs="?", help="a term id or any word in it (every term without one)")
    lang_and_json(p)
    p = cmd("evidence")
    p.add_argument("id", nargs="?", help="one piece of evidence (quran:5:6), or any words in it")
    p.add_argument("--kind", choices=("quran", "hadith"), help="only verses, or only hadith")
    lang_and_json(p)
    p = cmd("search")
    p.add_argument("query", nargs="+", help="words in English, Turkish or Arabic (diacritics and accents ignored)")
    p.add_argument("--kind", choices=["question", "topic", "term", "evidence", "work"], action="append",
                   help="only these kinds (repeatable)")
    p.add_argument("--limit", type=_positive, default=30, help="at most this many results (default 30)")
    lang_and_json(p)
    p = cmd("diagram")
    p.add_argument("diagram", nargs="?", help="diagram id (without one: the list)")
    p.add_argument("--school", choices=SCHOOLS, action="append", help="only this school (repeatable)")
    p.add_argument("-o", "--output", help="draw it to FILE.png or FILE.pdf (one school with --school, or all four)")
    lang_and_json(p)
    p = cmd("figure")
    p.add_argument("figure", nargs="?", help="a drawing's id (without one: the list)")
    p.add_argument("-o", "--output", help="write the drawing to FILE.svg")
    lang_and_json(p)
    p = cmd("sources")
    lang_and_json(p)
    p = cmd("book")
    p.add_argument("work", nargs="?", help="the work (quduri, hidaya, radd, khalil, …); without it: the list")
    p.add_argument("page", nargs="?", help="the page to read: 16, or volume/page as 1/16")
    p.add_argument("--toc", action="store_true", help="the headings, each with its volume/page")
    p.add_argument("--search", metavar="WORDS", help="every page the words are on, harakat and alef forms ignored")
    p.add_argument("--download", action="store_true", help="only download the book (and keep it)")
    p.add_argument("--remove", action="store_true", help="delete the downloaded copy")
    p.add_argument("--limit", type=_positive, default=50, help="--search: at most this many places (default 50)")
    p.add_argument("--json", action="store_true", help="JSON instead of text")
    p = cmd("scholar")
    p.add_argument("name", nargs="*", help="a person (any part of the name, in any language); none: everyone")
    p.add_argument("--chain", metavar="OTHER", help="the line of teaching between NAME and OTHER")
    lang_and_json(p)
    p = cmd("bookmark")
    p.add_argument("action", nargs="?", default="list",
                   choices=["list", "add", "remove", "note", "folder", "export", "import"])
    p.add_argument("topic", nargs="?", help="a topic id (add, remove, note), or the FILE (export, import)")
    p.add_argument("question", nargs="?")
    p.add_argument("--note", default="", help="your note (add, note)")
    p.add_argument("--folder", default=None, help="a folder: put the question in it (add, folder; empty: none), "
                                                  "or list only that folder (list)")
    lang_and_json(p)
    p = cmd("export")
    p.add_argument("topic", help="topic id (see: fqb topics)")
    p.add_argument("question", nargs="?", help="only this question")
    p.add_argument("-f", "--format", choices=["md", "html", "pdf", "png", "csv", "json"], default="md")
    p.add_argument("-o", "--output", help="the file (default: TOPIC[-QUESTION].FORMAT; md, html, csv, json: - for "
                                          "the screen)")
    p.add_argument("--lang", choices=config.CONTENT_LANGUAGES, default=lang_default)
    p = cmd("config")
    p.add_argument("key", nargs="?", help=", ".join(config.DEFAULTS))
    p.add_argument("value", nargs="?")
    p.add_argument("--reset", metavar="WHAT", help="back to the default: a setting, a group (" + ", ".join(config.GROUPS)
                   + ") or all")
    p.add_argument("--export", metavar="FILE", help="write your settings to a file")
    p.add_argument("--import", dest="import_file", metavar="FILE", help="read settings from a file written by --export")
    p = cmd("info")
    p.add_argument("--json", action="store_true", help="JSON instead of text")
    p = cmd("data")
    p.add_argument("action", nargs="?", choices=("status", "update", "manifest"), default="status")
    p.add_argument("folder", nargs="?", help="manifest: the fiqhboard-data folder to write manifest.json into")
    p.add_argument("--force", action="store_true", help="download every file again")
    p.add_argument("--check", action="store_true", help="manifest: only say whether manifest.json is up to date")
    p = cmd("validate")
    p.add_argument("folder", nargs="?", help="a data folder in format 1 (catalog.json, works.json, …)")
    p.add_argument("--errors-only", action="store_true", help="hide the warnings")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p = cmd("db")
    p.add_argument("action", choices=["build", "info", "search"])
    p.add_argument("arg", nargs="?", help="info: the FILE; search: the words")
    p.add_argument("-o", "--output", default="fiqhboard.db", help="build: the file (default fiqhboard.db); "
                                                                   "search: the file to search")
    p = cmd("shortcut")
    p.add_argument("--no-desktop", action="store_true", help="only the applications menu")
    p.add_argument("--no-menu", action="store_true", help="only the desktop")
    p = cmd("doctor")
    p.add_argument("--fix", action="store_true", help="update the copies that are behind, where they are")
    p.add_argument("--yes", action="store_true", help="with --fix: do not ask")
    p.add_argument("--offline", action="store_true", help="do not ask PyPI for the latest version")
    p = cmd("update")
    p.add_argument("--yes", action="store_true", help="do not ask before using sudo / the administrator prompt")
    p.add_argument("--check", action="store_true", help="only look: the installed and the latest version")
    p = cmd("completion")
    p.add_argument("shell", choices=("bash", "zsh", "fish", "powershell"))
    p = cmd("help")
    p.add_argument("topic", nargs="?", metavar="COMMAND", help="a command")
    return parser


def _usage(name: str, p: argparse.ArgumentParser) -> str:
    """One command's usage line, made here rather than by argparse (whose layout changes between Pythons), so the
    README and the site read the same on every machine."""
    def shown(a) -> str:
        if a.choices and not a.option_strings:
            return "{" + ",".join(a.choices) + "}"
        if a.choices:
            return "{" + ",".join(a.choices) + "}"
        return a.metavar or (a.dest.upper() if a.option_strings else a.dest)

    opts, pos = [], []
    for a in p._actions:
        if isinstance(a, argparse._HelpAction) or a.dest == "color":
            continue
        if a.option_strings:
            flag = a.option_strings[-1] if a.option_strings[-1].startswith("--") else a.option_strings[0]
            opts.append(f"[{flag}]" if a.nargs == 0 else f"[{flag} {shown(a)}]")
        else:
            x = shown(a)
            pos.append(f"[{x}]" if a.nargs == "?" else f"[{x} ...]" if a.nargs == "*" else
                       f"{x} [{x} ...]" if a.nargs == "+" else x)
    return " ".join(["fqb", name, *opts, *pos])


def reference() -> list[dict]:
    """Every command with its group, summary, description, usage, options and examples, for the README and the
    site (made from the same parser `fqb --help` prints)."""
    parser = build_parser()
    action = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    out = []
    for name, (group, summary, description, examples) in COMMANDS_DOC.items():
        p = action.choices[name]
        usage = _usage(name, p)
        options = []
        for a in p._actions:
            if isinstance(a, argparse._HelpAction) or a.dest == "color":
                continue
            names = ", ".join(a.option_strings) or a.metavar or a.dest
            if a.option_strings and a.nargs != 0:
                names += " " + (a.metavar or (("{" + ",".join(a.choices) + "}") if a.choices else a.dest.upper()))
            elif not a.option_strings and a.choices:
                names = "{" + ",".join(a.choices) + "}"
            options.append({"name": names, "help": (a.help or "").replace(", now %(default)s", "")
                            .replace("%(default)s", str(a.default))})
        out.append({"name": name, "aliases": ALIASES.get(name, []), "group": group, "group_title": GROUPS[group],
                    "summary": summary, "description": description, "usage": usage, "options": options,
                    "examples": [{"command": e, "shows": w} for e, w in examples]})
    return out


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


def _oir_of(data, work_id) -> dict:
    """{"oir": …, "oir_url": …} of a work, for JSON output; {} when it has no Open Islamic Repo id."""
    from fiqhboard.core import oir

    found = oir.of(data.works.get(work_id) or {})
    return {"oir": found[0], "oir_url": found[1]} if found else {}


def _position_json(data, q, p, lang) -> dict:
    from fiqhboard.core.data import cite, pick

    term = data.glossary.get(p.term) if p.term else None
    basis = data.bases.get(p.basis, {})
    return {"answer": p.answer, "label": pick(q.answer(p.answer).label, lang),
            "term": {"id": p.term, "latin": term["latin"], "ar": term["ar"]} if term else None,
            "basis": {"id": p.basis, "latin": basis.get("latin"), "ar": basis.get("ar")},
            "note": pick(p.note, lang) or None, "sources": [{**x, "cite": cite(data, x), **_oir_of(data, x.get("work"))} for x in p.sources],
            "status": p.status, "other": [_position_json(data, q, o, lang) for o in p.other]}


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
    from fiqhboard.core import oir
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
            if w.get("oir"):
                print(f"        OIR {w['oir']}  {oir.url(w['oir'])}")
        print()
    print("Death years are hijri. OIR: the work's permanent id and page on openislamicrepo.com.")
    return 0


def cmd_config(args) -> int:
    try:
        if getattr(args, "reset", None):
            done = config.reset(args.reset)
            if not done:
                raise config.ConfigError(f"unknown setting or group: {args.reset}")
            print(f"back to the default: {len(done)} setting(s)")
            return 0
        if getattr(args, "export", None):
            print(f"{config.export_settings(args.export)} setting(s) written to {args.export}")
            return 0
        if getattr(args, "import_file", None):
            print(f"{len(config.import_settings(args.import_file))} setting(s) read from {args.import_file}")
            return 0
        if args.key is None:
            for key in config.DEFAULTS:
                print(f"{key} = {config.get(key)}")
            print(f"\n(kept in {config.settings_path()})")
        elif args.value is None:
            print(config.get(args.key))
        else:
            value = float(args.value) if args.key in ("view.text_scale", "view.arabic_scale") else args.value
            if args.value in ("default", "") and args.key in config.DEFAULTS and not args.key.startswith("colors."):
                value = config.DEFAULTS[args.key]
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
    state_ = sync.state()
    print(f"in use      {core_data.data_folder()}")
    print(f"downloaded  {sync.folder()}" + ("" if sync.usable() else "  (not yet)"))
    print(f"bundled     {core_data.DATA_DIR}")
    if state_.get("built"):
        print(f"built       {state_['built']}  from {state_.get('source')}")
    if state_.get("checked"):
        import time as _time
        print(f"checked     {_time.strftime('%Y-%m-%d %H:%M', _time.localtime(float(state_['checked'])))}")
    print("sources     " + "  ".join(sync.remotes()))
    return 0


def cmd_book(args) -> int:
    from fiqhboard.core import books, oir

    entries = books.catalog()
    if not entries:
        print("the list of books could not be read: no network, and none kept yet", file=sys.stderr)
        return 1
    if not args.work:
        rows = [{"work": e.id, "title": e.title_ar, "volumes": e.volumes, "size_mb": round(e.bytes / 1e6, 1),
                 "downloaded": books.downloaded(e), "oir": e.oir or None,
                 "oir_url": oir.url(e.oir) if e.oir else None} for e in entries.values()]
        if args.json:
            _dump(rows)
        else:
            for r in rows:
                print(f"{'✓' if r['downloaded'] else ' '} {r['work']:<12} {r['size_mb']:>5} MB  {r['title']}"
                      + (f"   {r['oir']}  {r['oir_url']}" if r["oir"] else ""))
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
        _dump({"work": entry.id, "page": book.label(index), "oir": entry.oir or None,
               "oir_url": oir.url(entry.oir) if entry.oir else None,
               "chapter": [h.title for h in book.chapter_of(index)], "text": book.page_text(index)})
    else:
        print(f"{entry.title_ar} · {book.label(index)} · " + " ‹ ".join(h.title for h in book.chapter_of(index)))
        if entry.oir:
            print(f"OIR {entry.oir}  {oir.url(entry.oir)}")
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
    prophet = p.get("generation") == "prophet"            # he had no teacher: those who learned from him
    for title, links, end in (("learned from", [] if prophet else s.teachers(pid), "from"),
                              ("those who learned from him" if prophet else "taught", s.students(pid), "to")):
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
    if args.format in ("csv", "json"):
        qs = [q for q in topic.questions if not args.question or q.id == args.question]
        if args.format == "json":
            text = json.dumps({"topic": topic.id, "title": pick(topic.title, args.lang),
                               "questions": [_question_json(data, topic, q, args.lang) for q in qs]},
                              ensure_ascii=False, indent=2) + "\n"
        else:
            import csv
            import io

            from fiqhboard.core.data import SCHOOL_IDS, cite

            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow(["topic", "question", "text", "school", "answer", "term", "basis", "source", "quote",
                        "other views", "agreement"])
            from fiqhboard.core import compare

            for q in qs:
                for s in SCHOOL_IDS:
                    p = q.positions[s]
                    answer, term, basis = _cell(data, q, p, args.lang)
                    w.writerow([topic.id, q.id, pick(q.text, args.lang), s, answer, term, basis,
                                cite(data, p.sources), " … ".join(x.get("quote", "") for x in p.sources if x.get("quote")),
                                "; ".join(pick(q.answer(o.answer).label, args.lang) for o in p.other),
                                compare.agreement(q)])
            text = "\ufeff" + buf.getvalue() if out != "-" else buf.getvalue()   # the BOM: Excel reads it as UTF-8
        if out == "-":
            print(text, end="")
            return 0
        try:
            export.write_atomic(out, text)
        except OSError as error:
            print(f"cannot write {out}: {error.strerror or error}", file=sys.stderr)
            return 1
    elif args.format == "png":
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


# ------------------------------------------------------------------ shared pieces of the reading commands
def _names(data, lang) -> dict:
    from fiqhboard.core.data import SCHOOL_IDS, pick

    return {s: pick(data.school(s)["name"], lang) for s in SCHOOL_IDS}


def _book_of(topic, lang) -> str:
    from fiqhboard.core.data import pick

    path = pick(topic.path, lang) if isinstance(topic.path, dict) else topic.path
    if isinstance(path, list):
        return path[0] if path else topic.id.split(".")[0]
    return path or topic.id.split(".")[0]


def _book_matches(topic, words: str) -> bool:
    from fiqhboard.core.normalize import normalize as fold

    want = fold(words)
    return any(want in fold(_book_of(topic, lang)) for lang in ("en", "tr", "ar")) or want in fold(topic.id)


def _mark(q) -> str:
    from fiqhboard.core import compare

    return st.c("=", "agree", "bold") if compare.agreement(q) == compare.AGREE else st.c("≠", "differ", "bold")


def _cell(data, q, p, lang) -> tuple[str, str, str]:
    """A position's answer, its own term (latin + Arabic) and its basis, as plain strings."""
    from fiqhboard.core.data import pick

    term = data.glossary.get(p.term) if p.term else None
    answer = q.answer(p.answer)
    return (pick(answer.label, lang) if answer else p.answer,
            f"{term['latin']} {term['ar']}" if term else "",
            data.bases.get(p.basis, {}).get("latin", ""))


def _row(data, q, lang, schools, names, w) -> list[str]:
    """The four (or fewer) cells of a question, one line per school, the answers coloured by group."""
    from fiqhboard.core import compare

    groups = [g for _a, g in compare.groups(q)]
    colours = ("agree",) if len(groups) == 1 else ("blue", "amber", "red", "cyan")
    lines = []
    cells = {s: _cell(data, q, q.positions[s], lang) for s in schools}
    aw = min(max(st.cells(x[0]) for x in cells.values()) + 2, 48)
    tw = max(st.cells(x[1]) for x in cells.values()) + 2
    for s in schools:
        p = q.positions[s]
        answer, term, basis = cells[s]
        g = next((i for i, members in enumerate(groups) if s in members), 0)
        other = st.c(f"  +{len(p.other)} other view" + ("s" if len(p.other) > 1 else ""), "dim") if p.other else ""
        lines.append(f"  {st.pad(st.school(s, names[s]), w)}{st.pad(st.c(answer, colours[g % len(colours)]), aw)}"
                     f"{st.pad(term, tw)}{st.c(basis, 'grey')}{other}")
    return lines


def _question_full(data, topic, q, lang, schools=None) -> None:
    """One question in full: the row, then each school's note, other views, source and quoted passage, then the
    evidence."""
    from fiqhboard.core import compare, oir
    from fiqhboard.core.data import SCHOOL_IDS, checked, cite, pick

    schools = schools or list(SCHOOL_IDS)
    names = _names(data, lang)
    w = max(st.cells(n) for n in names.values()) + 2
    agree = compare.agreement(q) == compare.AGREE
    print(st.c(" › ".join([*(pick(topic.path, lang) or []), pick(topic.title, lang)]), "grey"))
    print(st.c(st.wrap(pick(q.text, lang), 0, ""), "bold"))
    print(st.c(f"{topic.id} {q.id}", "dim") + "   "
          + (st.c("the four agree", "agree") if agree else st.c("they differ", "differ")))
    print()
    for line in _row(data, q, lang, schools, names, w):
        print(line)
    for s in schools:
        p = q.positions[s]
        print()
        print("  " + st.school(s, names[s]) + "  " + st.c(_cell(data, q, p, lang)[0], "bold"))
        if p.note:
            print(st.wrap(pick(p.note, lang), 4))
        for o in p.other:
            b = data.bases.get(o.basis, {}).get("latin", "")
            print(st.wrap(f"other view ({b}): {pick(q.answer(o.answer).label, lang)}"
                          + (f" — {pick(o.note, lang)}" if o.note else ""), 4))
        source = cite(data, p.sources)
        if source:
            print("    " + st.c(source, "gold") + ("" if checked(p) else st.c("  (volume and page to be checked)", "dim"))
                  + (st.c("  (draft)", "dim") if p.status == "draft" else ""))
        for src in p.sources:
            if src.get("quote"):
                print("    " + st.c("« ", "grey") + src["quote"] + st.c(" »", "grey"))
    if q.evidence:
        print()
        print("  " + st.c("Evidence", "bold"))
        for e in q.evidence:
            ev = data.evidence[e]
            print("    " + st.c(pick(ev["ref"], lang), "gold"))
            print("      " + ev["ar"])
            if lang != "ar" and ev.get("text"):
                print(st.wrap(pick(ev["text"], lang), 6))
    cited = []
    for s_ in schools:
        for src in q.positions[s_].sources:
            if src.get("work") in data.works and src["work"] not in cited:
                cited.append(src["work"])
    rows = [data.works[x] for x in cited if data.works[x].get("oir")]
    if rows:
        print()
        print("  " + st.c("Sources on openislamicrepo.com", "bold"))
        for work in sorted(rows, key=lambda w_: w_["died"]):
            print(f"    {work['title']} — {work['author']}  " + st.c(f"{work['oir']}  {oir.url(work['oir'])}", "grey"))
    print()
    print(st.c("For learning, not fatwa: for your own situation, ask a qualified scholar.", "dim"))


def _question_json(data, topic, q, lang, schools=None) -> dict:
    from fiqhboard.core import compare
    from fiqhboard.core.data import SCHOOL_IDS, pick

    schools = schools or list(SCHOOL_IDS)
    return {"topic": topic.id, "topic_title": pick(topic.title, lang), "id": q.id, "text": pick(q.text, lang),
            "agreement": compare.agreement(q), "lone": compare.lone(q),
            "positions": {s: _position_json(data, q, q.positions[s], lang) for s in schools},
            "evidence": [{"id": e, "ref": pick(data.evidence[e]["ref"], lang), "ar": data.evidence[e]["ar"],
                          "text": pick(data.evidence[e].get("text"), lang) or None} for e in q.evidence]}


def _find_question(data, text: str):
    """(topic, question) for 'niyya', 'wudu.obligatory/niyya' or 'wudu.obligatory niyya'; else (None, matches)."""
    topic_id, _sep, qid = text.replace(" ", "/").rpartition("/")
    hits = [(t, q) for t in data.topics for q in t.questions
            if q.id == qid and (not topic_id or t.id == topic_id)]
    return hits


def _topics_filter(data, wanted):
    if not wanted:
        return None
    unknown = sorted(set(wanted) - {t.id for t in data.topics})
    if unknown:
        print(f"no topic {', '.join(unknown)} (fqb topics lists them)", file=sys.stderr)
        raise SystemExit(2)
    return set(wanted)


# ------------------------------------------------------------------ the reading commands
def cmd_topics(args) -> int:
    from fiqhboard.core import compare
    from fiqhboard.core.data import load, pick

    data = load()
    topics = [t for t in data.topics if not args.book or _book_matches(t, args.book)]
    if args.book and not topics:
        print(f"no book matches {args.book!r} (fqb tree lists them)", file=sys.stderr)
        return 1
    want = compare.AGREE if args.agree else compare.DIFFER if args.differ else None

    def keep(q):
        return want is None or compare.agreement(q) == want

    if args.json:
        _dump([{"id": t.id, "book": _book_of(t, args.lang), "title": pick(t.title, args.lang),
                "path": pick(t.path, args.lang),
                "questions": [{"id": q.id, "text": pick(q.text, args.lang), "agreement": compare.agreement(q)}
                              for q in t.questions if keep(q)]} for t in topics])
        return 0
    book = None
    for t in topics:
        qs = [q for q in t.questions if keep(q)]
        if not qs:
            continue
        if _book_of(t, args.lang) != book:
            book = _book_of(t, args.lang)
            print(st.rule(book))
        print(f"{st.c(pick(t.title, args.lang), 'bold')}  {st.c(t.id, 'dim')}")
        for q in qs:
            print(f"   {_mark(q)} {st.pad(st.c(q.id, 'cyan'), 18)}{pick(q.text, args.lang)}")
        print()
    print(st.c("= the four schools agree   ≠ they differ        details:  fqb topic TOPIC [QUESTION]", "dim"))
    return 0


def cmd_tree(args) -> int:
    from fiqhboard.core import compare, stats
    from fiqhboard.core.data import load, pick

    data = load()
    topics = [t for t in data.topics if not args.book or _book_matches(t, args.book)]
    if not topics:
        print(f"no book matches {args.book!r}", file=sys.stderr)
        return 1
    books: dict[str, list] = {}
    for t in topics:
        books.setdefault(_book_of(t, args.lang), []).append(t)
    if args.json:
        _dump([{"book": b, "topics": [{"id": t.id, "title": pick(t.title, args.lang), "questions": len(t.questions),
                                       "agree": stats.topic_count(t).agree} for t in ts]} for b, ts in books.items()])
        return 0
    w = max(st.cells(pick(t.title, args.lang)) for t in topics) + 2
    w = min(w, st.width() - 44)
    for bi, (b, ts) in enumerate(books.items()):
        n = sum(len(t.questions) for t in ts)
        agree = sum(1 for t in ts for q in t.questions if compare.agreement(q) == compare.AGREE)
        print(st.c(b, "bold", "gold") + st.c(f"  {len(ts)} topics · {n} questions · the four agree in {agree}", "grey"))
        for i, t in enumerate(ts):
            branch = "└─ " if i == len(ts) - 1 else "├─ "
            c = stats.topic_count(t)
            title = pick(t.title, args.lang)
            if st.cells(title) > w - 1:
                title = title[: w - 2] + "…"
            print(st.c(branch, "grey") + st.pad(title, w) + st.bar(c.agree, c.questions, 12)
                  + f" {c.agree:>2}/{c.questions:<3}" + st.c(t.id, "dim"))
        if bi < len(books) - 1:
            print()
    totals = stats.totals(data)
    print(st.c(f"\n{totals['topics']} topics · {totals['questions']} questions · {totals['positions']} positions"
               "   the bar: how many questions the four answer alike", "dim"))
    return 0


def cmd_topic(args) -> int:
    from fiqhboard.core import compare
    from fiqhboard.core.data import SCHOOL_IDS, load, pick

    data = load()
    topic = data.topic(args.topic)
    if not topic:
        from difflib import get_close_matches

        near = get_close_matches(args.topic, [t.id for t in data.topics], n=3)
        print(f"no topic {args.topic!r}" + (f"; did you mean {', '.join(near)}?" if near else "")
              + "  (fqb topics lists them)", file=sys.stderr)
        return 2
    lang = args.lang
    schools = args.school or list(SCHOOL_IDS)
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
               "questions": [_question_json(data, topic, q, lang, schools) for q in questions]})
        return 0
    if args.question:
        _question_full(data, topic, questions[0], lang, schools)
        return 0
    names = _names(data, lang)
    w = max(st.cells(n) for n in names.values()) + 2
    title = pick(topic.title, lang)
    print(st.c(" › ".join(pick(topic.path, lang) or []), "grey"))
    print(st.c(title, "bold"))
    print(st.c("═" * min(st.cells(title), st.width() - 1), "gold"))
    if topic.lead:
        print(st.wrap(pick(topic.lead, lang), 0))
    for q in questions:
        print()
        print(f"{_mark(q)} {st.c(q.id, 'cyan')}  {st.c(pick(q.text, lang), 'bold')}")
        for line in _row(data, q, lang, schools, names, w):
            print(line)
    print(st.c(f"\none question in full:  fqb topic {topic.id} QUESTION", "dim"))
    return 0


def cmd_question(args) -> int:
    from fiqhboard.core.data import SCHOOL_IDS, load

    data = load()
    hits = _find_question(data, args.question)
    if not hits:
        from difflib import get_close_matches

        ids = sorted({q.id for t in data.topics for q in t.questions})
        near = get_close_matches(args.question.rpartition("/")[2], ids, n=4)
        print(f"no question {args.question!r}" + (f"; did you mean {', '.join(near)}?" if near else ""),
              file=sys.stderr)
        return 2
    if len(hits) > 1:
        print(f"{args.question} is in {len(hits)} topics; say which:", file=sys.stderr)
        for t, q in hits:
            print(f"  fqb q {t.id}/{q.id}", file=sys.stderr)
        return 2
    topic, q = hits[0]
    schools = args.school or list(SCHOOL_IDS)
    if args.json:
        _dump(_question_json(data, topic, q, args.lang, schools))
    else:
        _question_full(data, topic, q, args.lang, schools)
    return 0


def cmd_today(args) -> int:
    import datetime

    from fiqhboard.core.data import load

    data = load()
    day = None
    if args.date:
        try:
            day = datetime.date.fromisoformat(args.date)
        except ValueError:
            print(f"not a date: {args.date} (YYYY-MM-DD)", file=sys.stderr)
            return 2
    from fiqhboard.core.stats import question_of_the_day

    picked = question_of_the_day(data, day)
    if not picked:
        print("no questions in this data", file=sys.stderr)
        return 1
    topic, q = picked
    day = day or datetime.date.today()
    if args.json:
        _dump({"date": day.isoformat(), **_question_json(data, topic, q, args.lang)})
        return 0
    print(st.c(f"The question of {day.isoformat()}", "gold", "bold"))
    print()
    _question_full(data, topic, q, args.lang)
    return 0


def cmd_random(args) -> int:
    import random

    from fiqhboard.core import compare
    from fiqhboard.core.data import load

    data = load()
    topics = _topics_filter(data, args.topic)
    want = compare.AGREE if args.agree else compare.DIFFER if args.differ else None
    rows = [(t, q) for t in data.topics if topics is None or t.id in topics for q in t.questions
            if want is None or compare.agreement(q) == want]
    if not rows:
        print("no question fits", file=sys.stderr)
        return 1
    topic, q = random.Random(args.seed).choice(rows)
    if args.json:
        _dump(_question_json(data, topic, q, args.lang))
    else:
        _question_full(data, topic, q, args.lang)
    return 0


# ------------------------------------------------------------------ comparing
def cmd_compare(args) -> int:
    from fiqhboard.core.data import load, pick

    data = load()
    a, b = args.first, args.second
    if a == b:
        print("two different schools, please", file=sys.stderr)
        return 2
    topics = _topics_filter(data, args.topic)
    names = _names(data, args.lang)
    rows = [(t, q) for t in data.topics if topics is None or t.id in topics for q in t.questions]
    same = [(t, q) for t, q in rows if q.positions[a].answer == q.positions[b].answer]
    differ = [(t, q) for t, q in rows if q.positions[a].answer != q.positions[b].answer]
    shown = same if args.same else differ
    if args.json:
        _dump({"schools": [a, b], "questions": len(rows), "same": len(same), "differ": len(differ),
               "rows": [] if args.count else
               [{"topic": t.id, "question": q.id, "text": pick(q.text, args.lang),
                 a: _cell(data, q, q.positions[a], args.lang)[0], b: _cell(data, q, q.positions[b], args.lang)[0]}
                for t, q in shown]})
        return 0
    head = f"{st.school(a, names[a])} and {st.school(b, names[b])}"
    pct = len(same) / len(rows) if rows else 0
    print(head + f": the same answer in {st.c(len(same), 'bold')} of {len(rows)} questions "
          f"({pct:.0%}), different in {st.c(len(differ), 'bold')}")
    print("  " + st.bar(len(same), len(rows), 40) + "  " + st.c("same", "green") + " / " + st.c("different", "grey"))
    if args.count:
        return 0
    col = max(24, (st.width() - 6) // 3)
    print()
    topic = None
    for t, q in shown:
        if t.id != topic:
            topic = t.id
            print(st.rule(pick(t.title, args.lang), "grey"))
        print(f"  {st.c(q.id, 'cyan')}  {pick(q.text, args.lang)}")
        ca, cb = _cell(data, q, q.positions[a], args.lang), _cell(data, q, q.positions[b], args.lang)
        print(f"      {st.pad(st.c(names[a] + ':', a), 14)}{st.pad(ca[0], col)}{st.c(ca[1], 'grey')}")
        print(f"      {st.pad(st.c(names[b] + ':', b), 14)}{st.pad(cb[0], col)}{st.c(cb[1], 'grey')}")
    if not shown:
        print("  " + ("they never give the same answer here" if args.same else "they give the same answer everywhere here"))
    print(st.c(f"\none question in full:  fqb topic TOPIC QUESTION --school {a} --school {b}", "dim"))
    return 0


def cmd_alone(args) -> int:
    from fiqhboard.core import compare
    from fiqhboard.core.data import load, pick

    data = load()
    topics = _topics_filter(data, args.topic)
    names = _names(data, args.lang)
    rows = [(t, q) for t in data.topics if topics is None or t.id in topics for q in t.questions
            if compare.lone(q) == args.school]
    if args.json:
        _dump([{"topic": t.id, "question": q.id, "text": pick(q.text, args.lang),
                "alone": _cell(data, q, q.positions[args.school], args.lang)[0],
                "others": _cell(data, q, q.positions[next(s for s in SCHOOLS if s != args.school)], args.lang)[0]}
               for t, q in rows])
        return 0
    print(f"{st.school(args.school, names[args.school])} stands alone in {st.c(len(rows), 'bold')} question(s): "
          "one answer against the other three\n")
    for t, q in rows:
        mine = _cell(data, q, q.positions[args.school], args.lang)[0]
        theirs = _cell(data, q, q.positions[next(s for s in SCHOOLS if s != args.school)], args.lang)[0]
        print(f"  {st.c(t.id, 'dim')} {st.c(q.id, 'cyan')}  {pick(q.text, args.lang)}")
        print(f"      {st.pad(st.c(names[args.school] + ':', args.school), 14)}{mine}")
        print(f"      {st.pad(st.c('the others:', 'grey'), 14)}{theirs}")
    return 0


def cmd_school(args) -> int:
    from fiqhboard.core import compare, stats
    from fiqhboard.core.data import SCHOOL_IDS, load, pick

    data = load()
    s = data.school(args.school)
    lang = args.lang
    names = _names(data, lang)
    pairs = stats.pairwise(data)
    alone = [(t, q) for t in data.topics for q in t.questions if compare.lone(q) == args.school]
    cited = stats.citations(data)
    works = [w for w in data.works.values() if w["school"] == args.school]
    terms = sorted(data.school_terms.get(args.school, {}))
    questions = sum(len(t.questions) for t in data.topics)
    if args.json:
        _dump({"school": s, "questions": questions,
               "agrees_with": {o: {"same": pairs[(args.school, o)][0], "of": pairs[(args.school, o)][1]}
                               for o in SCHOOL_IDS if o != args.school},
               "alone": [{"topic": t.id, "question": q.id} for t, q in alone],
               "works": [{"id": w["id"], "title": w["title"], "cited_by": len(cited.get(w["id"], [])),
                         **_oir_of(data, w["id"])} for w in works],
               "terms": terms})
        return 0
    span = f"  ({s['born']}–{s['died']} AH)" if s.get("born") and s.get("died") else ""
    print(st.school(args.school, names[args.school]) + st.c(span, "grey"))
    for key, title in (("founder", "imam"), ("city", "city"), ("students", "carried on by"),
                       ("regions", "followed today in")):
        if s.get(key):
            print(st.wrap(pick(s[key], lang), 21, f"  {title + ':':<19}"))
    print("\n" + st.c("How often it gives the same answer as", "bold"))
    for o in SCHOOL_IDS:
        if o == args.school:
            continue
        same, total = pairs[(args.school, o)]
        print(f"  {st.pad(st.school(o, names[o]), 12)}{st.bar(same, total, 30, o)} {same / total if total else 0:>4.0%}"
              f"  {st.c(f'{same}/{total}', 'grey')}")
    print("\n" + st.c("Its works quoted here", "bold"))
    for w in sorted(works, key=lambda w: w["died"]):
        print(f"  {w['title']} — {w['author']} (d. {w['died']})  " + st.c(f"{len(cited.get(w['id'], []))} positions", "grey")
              + (st.c(f"  {w['oir']}", "dim") if w.get("oir") else ""))
    print(f"\n{st.c('Stands alone', 'bold')} in {len(alone)} of {questions} questions:  fqb alone {args.school}")
    if terms:
        print(f"{st.c('Its own terms', 'bold')}: " + ", ".join(data.glossary[x]["latin"] for x in terms if x in data.glossary))
    return 0


# ------------------------------------------------------------------ evidence and drawings
def cmd_evidence(args) -> int:
    from fiqhboard.core.data import load, pick
    from fiqhboard.core.normalize import normalize as fold

    data = load()
    cites: dict[str, list] = {}
    for t in data.topics:
        for q in t.questions:
            for e in q.evidence:
                cites.setdefault(e, []).append((t, q))
    items = [e for e in data.evidence.values() if not args.kind or e["kind"] == args.kind]
    if args.id:
        exact = [e for e in items if e["id"] == args.id]
        want = fold(args.id)
        items = exact or [e for e in items if want in fold(" ".join([e["id"], e["ar"], *(e["ref"].values()),
                                                                     *(e.get("text") or {}).values()]))]
        if not items:
            print(f"no evidence matches {args.id!r}", file=sys.stderr)
            return 1
    if args.json:
        _dump([{**e, "cited_by": [{"topic": t.id, "question": q.id} for t, q in cites.get(e["id"], [])]}
               for e in items])
        return 0
    full = bool(args.id) and len(items) <= 5
    for e in items:
        refs = cites.get(e["id"], [])
        print(f"{st.c(pick(e['ref'], args.lang), 'gold', 'bold')}  {st.c(e['id'], 'dim')}  "
              + st.c(f"{len(refs)} question(s)", "grey"))
        if full:
            print("    " + e["ar"])
            if args.lang != "ar" and e.get("text"):
                print(st.wrap(pick(e["text"], args.lang), 4))
            for t, q in refs:
                print(f"    {st.c('→', 'grey')} {st.c(t.id, 'dim')} {st.c(q.id, 'cyan')}  {pick(q.text, args.lang)}")
            print()
    if not full:
        kinds = {k: sum(1 for e in items if e["kind"] == k) for k in ("quran", "hadith")}
        print(st.c(f"\n{kinds['quran']} verses, {kinds['hadith']} hadith — one in full:  fqb evidence ID", "dim"))
    return 0


def cmd_figure(args) -> int:
    from fiqhboard.core.data import load, pick

    data = load()
    if not args.figure:
        if args.json:
            _dump([{"id": f["id"], "topic": f.get("topic"), "caption": pick(f.get("caption"), args.lang)}
                   for f in data.figures])
            return 0
        for f in data.figures:
            cap = pick(f.get("caption"), args.lang)
            room = st.width() - 40
            print(f"{st.pad(st.c(f['id'], 'cyan'), 20)}{st.pad(st.c(f.get('topic', ''), 'dim'), 18)}"
                  f"{cap if len(cap) <= room else cap[:room - 1] + '…'}")
        print(st.c("\none drawing as SVG:  fqb figure ID -o FILE.svg", "dim"))
        return 0
    f = next((x for x in data.figures if x["id"] == args.figure), None)
    if not f:
        print(f"no drawing {args.figure!r}; the drawings: {', '.join(x['id'] for x in data.figures)}", file=sys.stderr)
        return 2
    if args.json:
        _dump({**f, "caption": pick(f.get("caption"), args.lang)})
        return 0
    if not args.output:
        print(f"{st.c(f['id'], 'bold')}  ({f.get('topic')})")
        print(st.wrap(pick(f.get("caption"), args.lang), 2))
        print(st.c(f"\nwrite it:  fqb figure {f['id']} -o {f['id']}.svg", "dim"))
        return 0
    from fiqhboard.core import export

    try:
        export.write_atomic(args.output, f["svg"])
    except OSError as error:
        print(f"cannot write {args.output}: {error.strerror or error}", file=sys.stderr)
        return 1
    print(f"wrote {args.output}")
    return 0


# ------------------------------------------------------------------ this copy
def cmd_info(args) -> int:
    from fiqhboard.core import books, stats, sync
    from fiqhboard.core.data import data_folder, load

    data = load()
    totals = stats.totals(data)
    state = sync.state()
    kept = []
    try:
        kept = [e.id for e in books.catalog().values() if books.downloaded(e)]
    except Exception:            # no network and no list kept: the books line just says so
        pass
    info = {"version": __version__, "data": str(data_folder()), "built": state.get("built"),
            "source": state.get("source"), "totals": totals, "settings": str(config.settings_path()),
            "bookmarks": str(config.bookmarks_path()), "books_folder": str(books.folder()), "books_kept": kept,
            "python": sys.version.split()[0]}
    if args.json:
        _dump(info)
        return 0
    print(st.c(f"fiqhboard {__version__}", "bold", "gold") + st.c("   comparative fiqh of the four Sunni schools", "grey"))
    rows = [("data", info["data"]), ("built", f"{info['built'] or 'bundled'}" + (f"  from {info['source']}" if info["source"] else "")),
            ("holds", f"{totals['topics']} topics, {totals['questions']} questions, {totals['positions']} positions "
                      f"({totals['checked']} checked against the text), {totals['terms']} terms, {totals['works']} works, "
                      f"{totals['evidence']} pieces of evidence"),
            ("agree", f"the four give the same answer in {totals['agree']} of {totals['questions']} questions"),
            ("books", f"{len(kept)} kept in {info['books_folder']}" + (f": {', '.join(kept)}" if kept else "")),
            ("settings", info["settings"]), ("saved", info["bookmarks"]), ("python", info["python"])]
    for k, v in rows:
        print(st.wrap(v, 12, "  " + st.c(f"{k:<10}", "grey")))
    print(st.c("\nhttps://fiqhboard.com · fqb help COMMAND", "dim"))
    return 0


# ------------------------------------------------------------------ help and Tab completion
def cmd_help(args) -> int:
    parser = build_parser()
    if not args.topic:
        parser.print_help()
        return 0
    name = next((n for n, al in ALIASES.items() if args.topic in al), args.topic)
    if name not in COMMANDS_DOC:
        from difflib import get_close_matches

        near = get_close_matches(name, list(COMMANDS_DOC), n=3)
        print(f"no command {args.topic!r}" + (f"; did you mean {', '.join(near)}?" if near else ""), file=sys.stderr)
        return 2
    parser.parse_args([name, "--help"])
    return 0


_COMPLETION = {
    "bash": """# fiqhboard: Tab completion for bash (fqb completion bash >> ~/.bashrc)
_fqb_complete() {
    local IFS=$'\\n'
    COMPREPLY=($(compgen -W "$(fqb __complete "${COMP_WORDS[@]:1:COMP_CWORD-1}" 2>/dev/null)" -- "${COMP_WORDS[COMP_CWORD]}"))
}
complete -F _fqb_complete fqb fiqhboard
""",
    "zsh": """# fiqhboard: Tab completion for zsh (fqb completion zsh >> ~/.zshrc)
_fqb() {
    local -a items
    items=(${(f)"$(fqb __complete ${words[2,CURRENT-1]} 2>/dev/null)"})
    compadd -a items
}
compdef _fqb fqb fiqhboard
""",
    "fish": """# fiqhboard: Tab completion for fish (fqb completion fish > ~/.config/fish/completions/fqb.fish)
complete -c fqb -f -a '(fqb __complete (commandline -opc)[2..-1] 2>/dev/null)'
complete -c fiqhboard -f -a '(fqb __complete (commandline -opc)[2..-1] 2>/dev/null)'
""",
    "powershell": """# fiqhboard: Tab completion for PowerShell (fqb completion powershell >> $PROFILE)
Register-ArgumentCompleter -Native -CommandName fqb, fiqhboard -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $words = @($commandAst.CommandElements | Select-Object -Skip 1 | ForEach-Object { $_.ToString() })
    if ($wordToComplete) { $words = @($words | Select-Object -SkipLast 1) }
    fqb __complete @words 2>$null | Where-Object { $_ -like "$wordToComplete*" } |
        ForEach-Object { [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_) }
}
""",
}


def cmd_completion(args) -> int:
    print(_COMPLETION[args.shell], end="")
    return 0


def complete(words: list[str]) -> list[str]:
    """What may come after these words: the commands, then the topics, questions, schools, books or terms."""
    commands = [n for n in COMMANDS_DOC] + [a for al in ALIASES.values() for a in al] + ["version"]
    words = [w for w in words if not w.startswith("-")]
    if not words:
        return commands
    name = next((n for n, al in ALIASES.items() if words[0] in al), words[0])
    if name in ("compare",) and len(words) < 3 or name in ("alone", "school") and len(words) < 2:
        return list(SCHOOLS)
    if name == "help" and len(words) == 1:
        return list(COMMANDS_DOC)
    if name == "completion":
        return list(_COMPLETION)
    try:
        from fiqhboard.core.data import load

        data = load()
    except Exception:
        return []
    if name in ("topic", "export", "bookmark") and len(words) >= (3 if name == "bookmark" else 2):
        tid = words[2] if name == "bookmark" else words[1]
        t = data.topic(tid)
        if t and len(words) == (3 if name == "bookmark" else 2):
            return [q.id for q in t.questions]
        if not t:
            return [x.id for x in data.topics]
        return []
    if name in ("topic", "export"):
        return [t.id for t in data.topics]
    if name == "bookmark":
        return ["list", "add", "remove", "note", "folder", "export", "import"] if len(words) == 1 else \
            [t.id for t in data.topics]
    if name == "question" and len(words) == 1:
        return sorted({q.id for t in data.topics for q in t.questions} |
                      {f"{t.id}/{q.id}" for t in data.topics for q in t.questions})
    if name == "term" and len(words) == 1:
        return list(data.glossary)
    if name == "evidence" and len(words) == 1:
        return list(data.evidence)
    if name == "diagram" and len(words) == 1:
        return [d.id for d in data.diagrams]
    if name == "figure" and len(words) == 1:
        return [f["id"] for f in data.figures]
    if name == "book" and len(words) == 1:
        return ["quduri", "hidaya", "radd", "khalil", "sharh_kabir", "minhaj", "tuhfa", "umda", "kashshaf",
                "bidaya", "mughni", "siyar"]
    if name == "data" and len(words) == 1:
        return ["status", "update", "manifest"]
    if name == "db" and len(words) == 1:
        return ["build", "info", "search"]
    return []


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


COMMANDS = {"topics": cmd_topics, "tree": cmd_tree, "topic": cmd_topic, "question": cmd_question, "today": cmd_today,
            "random": cmd_random, "compare": cmd_compare, "alone": cmd_alone, "stats": cmd_stats,
            "school": cmd_school, "schools": cmd_schools, "term": cmd_term, "evidence": cmd_evidence,
            "search": cmd_search, "diagram": cmd_diagram, "figure": cmd_figure, "sources": cmd_sources,
            "book": cmd_book, "scholar": cmd_scholar, "bookmark": cmd_bookmark, "export": cmd_export,
            "config": cmd_config, "info": cmd_info, "data": cmd_data, "validate": cmd_validate, "db": cmd_db,
            "shortcut": cmd_shortcut, "doctor": cmd_doctor, "update": cmd_update, "completion": cmd_completion,
            "help": cmd_help}


def main(argv=None) -> int:
    _utf8_output()
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in VERSION_WORDS:
        print(f"{APP_NAME} {__version__}")
        return 0
    if argv and argv[0] == "__complete":
        print("\n".join(complete(argv[1:])))
        return 0
    parser = build_parser()
    args = parser.parse_args(argv)
    st.setup(getattr(args, "color", "auto"))
    command = next((n for n, al in ALIASES.items() if args.command in al), args.command)
    if command in COMMANDS:
        try:
            return COMMANDS[command](args)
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
