"""The command-line section of README.md, made from the command line itself (fiqhboard.cli.COMMANDS_DOC and its
parser) and from real runs of it, so the README never describes a command or an output that is not there.

    python tools/cli_docs.py           rewrite the part of README.md between <!-- cli:start --> and <!-- cli:end -->
    python tools/cli_docs.py --check   exit 1 if that part is not what the command line gives (the release checks it)

tools/build_site.py writes the same reference and the same sessions to site/dist/data/cli.json for the command-line
page of fiqhboard.com.
"""

import contextlib
import io
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
# the runs read the bundled data with the default settings, never this computer's (its language, its data folder)
import tempfile  # noqa: E402

os.environ["FIQHBOARD_DATA_DIR"] = tempfile.mkdtemp(prefix="fiqhboard-cli-docs-")
os.environ["FIQHBOARD_NO_SYNC"] = "1"
os.environ.pop("FIQHBOARD_DATA_URL", None)
START, END = "<!-- cli:start -->", "<!-- cli:end -->"

# real sessions shown in the README and on the site: (command, at most this many lines of its output)
SESSIONS = [
    ("fqb topic wudu.obligatory --differ", 18),
    ("fqb compare maliki hanbali --topic salat.times", 16),
    ("fqb school shafii", 22),
    ("fqb tree --book prayer", 12),
    ("fqb evidence quran:5:6", 9),
    ("fqb today --date 2027-01-01", 18),
]


def run(command: str, lines: int | None = None, colour: bool = False) -> str:
    """The output of one command (plain, or with its colour codes; 100 columns, the bundled data), cut to lines."""
    from fiqhboard import cli

    os.environ["COLUMNS"] = "100"
    os.environ["NO_COLOR"] = "1"
    import shlex

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        try:
            cli.main(["--color", "always" if colour else "never", *shlex.split(command)[1:]])
        except SystemExit:
            pass
    out = buf.getvalue().rstrip("\n").splitlines()
    out = [line.rstrip() for line in out]
    if lines and len(out) > lines:
        out = out[:lines] + ["…"]
    return "\n".join(out)


def sessions(colour: bool = False) -> list[dict]:
    return [{"command": c, "output": run(c, n, colour)} for c, n in SESSIONS]


_CLASSES = {"1": "bold", "2": "dim", "3": "italic", "4": "under"}


def ansi_html(text: str) -> str:
    """Colour codes of fiqhboard.cli_style turned into <span class="a-…">, the rest escaped."""
    import html
    import re

    from fiqhboard import cli_style

    names = {code: name for name, code in cli_style._CODES.items()}
    out, open_ = [], False
    for part in re.split(r"(\033\[[0-9;]*m)", text):
        m = re.fullmatch(r"\033\[([0-9;]*)m", part)
        if not m:
            out.append(html.escape(part, quote=False))
            continue
        if open_:
            out.append("</span>")
            open_ = False
        codes = m.group(1)
        if codes in ("", "0"):
            continue
        classes, rest = [], codes
        for code in sorted(names, key=len, reverse=True):          # 38;5;N before 1, 2 …
            if code in rest.split(";") or (";" in code and code in rest):
                if ";" in code:
                    rest = rest.replace(code, "")
                else:
                    parts = rest.split(";")
                    if code not in parts:
                        continue
                    parts.remove(code)
                    rest = ";".join(parts)
                classes.append("a-" + names[code])
        if classes:
            out.append(f'<span class="{" ".join(dict.fromkeys(classes))}">')
            open_ = True
    if open_:
        out.append("</span>")
    return "".join(out)


def section() -> str:
    from fiqhboard import cli

    ref = cli.reference()
    out = [START, "",
           "Everything the window shows, the command line shows too — from the same core, without loading Qt, so it "
           "runs over SSH, in scripts and in a terminal on a phone. `fqb` is the short name, `fiqhboard` the long one; "
           "without a command the window opens (`fiqhboard-gui`: the window without a console on Windows). "
           f"**{len(ref)} commands**, each with `--help` and examples (`fqb help COMMAND`).",
           "",
           "```text"]
    first = sessions()[0]
    out += [f"$ {first['command']}", first["output"], "```", ""]
    out.append("### At a glance")
    out.append("")
    out.append("| Command | What it does |")
    out.append("|---|---|")
    for r in ref:
        names = " · ".join(f"`fqb {n}`" for n in [r["name"], *r["aliases"]])
        summary = r["summary"] if r["summary"].startswith("fiqhboard") else r["summary"][0].upper() + r["summary"][1:]
        out.append(f"| {names} | {summary} |")
    out.append("")
    for group, title in cli.GROUPS.items():
        out.append(f"### {title}")
        out.append("")
        for r in (x for x in ref if x["group"] == group):
            out.append(f"**`fqb {r['name']}`**" + (f" (also `fqb {'`, `fqb '.join(r['aliases'])}`)" if r["aliases"] else "")
                       + f" — {r['description']}")
            out.append("")
            out.append("```text")
            w = max(len(e["command"]) for e in r["examples"]) + 3
            for e in r["examples"]:
                out.append(f"{e['command']:<{w}}# {e['shows']}")
            out.append("```")
            opts = [o for o in r["options"] if o["help"]]
            if opts:
                out.append("<details><summary>options</summary>")
                out.append("")
                out.append(f"`{r['usage']}`")
                out.append("")
                out.append("| Option | Meaning |")
                out.append("|---|---|")
                for o in opts:
                    out.append(f"| `{o['name']}` | {o['help'].replace('|', '/')} |")
                out.append("")
                out.append("</details>")
            out.append("")
    out += ["### More sessions", ""]
    for s in sessions()[1:]:
        out += ["```text", f"$ {s['command']}", s["output"], "```", ""]
    out += [
        "### For every command",
        "",
        "- `--lang en|tr|ar` — the content language (the window's by default); `--json` — JSON for programs, "
        "e.g. `fqb compare hanafi maliki --json | jq '.differ'`.",
        "- Colour on a terminal, plain text in a pipe or a file; `--color always|never`, `--no-color`, or the "
        "`NO_COLOR` / `FORCE_COLOR` environment variables. The four schools have the window's colours.",
        "- Tab completion for commands, topics, questions, schools, books, terms and evidence: "
        "`fqb completion bash|zsh|fish|powershell` (see `fqb help completion`).",
        "- Exit codes: `0` done, `1` nothing found (or the data does not load), `2` a wrong name — with a "
        "*did you mean …?* when one is close.",
        "- `fqb -V` prints the version (`-v`, `-V`, `--version`, `version`).",
        "",
        END,
    ]
    return "\n".join(out)


def apply(readme: str) -> str:
    if START in readme:
        a, b = readme.index(START), readme.index(END) + len(END)
        return readme[:a] + section() + readme[b:]
    # the first time: the section replaces everything under "## ⌨️ Command line" up to the next "## "
    head = "## ⌨️ Command line\n"
    a = readme.index(head) + len(head)
    b = readme.index("\n## ", a)
    return readme[:a] + "\n" + section() + "\n" + readme[b:]


if __name__ == "__main__":
    path = ROOT / "README.md"
    old = path.read_text(encoding="utf-8")
    new = apply(old)
    if "--check" in sys.argv:
        if new != old:
            print("README.md's command-line section is out of date: run python tools/cli_docs.py")
            raise SystemExit(1)
        print("README.md's command-line section is up to date")
        raise SystemExit(0)
    if new != old:
        path.write_text(new, encoding="utf-8")
    print(f"README.md: the command-line section ({len(section().splitlines())} lines)")
