"""The fiqhboard-data repository, made from the data bundled with the application (P2b):

    python tools/build_data_repo.py OUTDIR

Writes OUTDIR as a ready repository: the data folder (catalog.json, works.json, evidence.json, terms/, topics/,
diagrams/), a README that explains the format and the rules, CONTRIBUTING.md, and a GitHub Actions workflow
that runs `fqb validate` on every push and pull request. Then:  cd OUTDIR && git init && git add -A && git commit
… and push it to github.com/bayramkotan/fiqhboard-data. The window reads such a clone with File → Open a data
folder (or: fqb config data.folder PATH). The licence of the data is still to be chosen (TODO K4).
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "fiqhboard" / "assets" / "data"

README = """# fiqhboard-data

The data of [fiqhboard](https://github.com/bayramkotan/fiqhboard): the four Sunni schools side by side, one
question per row, every position in its school's own terms, with its source and its evidence.

> Every position here is still a **draft**: the works are named, the volume and page are being checked.

## Use it

```bash
pip install fiqhboard
git clone https://github.com/bayramkotan/fiqhboard-data
fqb validate fiqhboard-data
fqb config data.folder fiqhboard-data      # the window and the command line now read this clone
```

## The format (format 1)

```text
catalog.json                 format, status, the four schools, the bases, the topic and diagram files
works.json                   the books positions are taken from (author, death year, hijri)
evidence.json                verses, hadith (references as in isnady: bukhari:1), reports, principles
terms/general.json           every term: transliteration, Arabic, root, kind, a general definition, related terms
terms/<school>.json          the terms a school uses, each with that school's own definition
topics/<section>/<id>.json   a topic: its questions, each with the four positions
diagrams/<id>.json           a decision diagram: one tree per school
```

## The rules (a pull request that breaks one does not pass)

1. Every row is a question every school can answer; colours and agreement come only from its answer.
2. A position uses its own school's term — terms are never mapped from one school onto another; a ruling of
   obligation (taklīfī) is kept apart from a declaratory one (waḍʿī).
3. The relied-upon view first, named the school's way (al-muftā bihi, al-mashhūr, al-aṣaḥḥ, al-madhhab); other
   views under it.
4. No ruling without a source. A position marked `reviewed` gives the work, the volume and the page.
5. The agreement of the four schools is not ijmāʿ; ijmāʿ is given only attributed to the source that claims it.
6. Diagrams are for learning, not fatwa.

Modern works under copyright are cited, never quoted.
"""

CONTRIBUTING = """# Contributing

- Change the JSON, then run `fqb validate .` — it must say *0 error(s)*.
- Give every position its source: `{"work": "kashshaf", "vol": "1", "page": "85"}`; set `"status": "reviewed"`
  only when the page is checked.
- A new work goes into works.json first; a new term into terms/general.json and the school's own dictionary.
- One topic per pull request, please.
"""

WORKFLOW = """name: validate
run-name: "validate: ${{ github.event.head_commit.message || github.event.pull_request.title }}"
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: python -m pip install fiqhboard
      - run: fqb validate .
"""


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1]).expanduser()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")
    shutil.copytree(DATA, out, dirs_exist_ok=True)
    (out / "README.md").write_text(README, encoding="utf-8", newline="\n")
    (out / "CONTRIBUTING.md").write_text(CONTRIBUTING, encoding="utf-8", newline="\n")
    wf = out / ".github" / "workflows"
    wf.mkdir(parents=True, exist_ok=True)
    (wf / "validate.yml").write_text(WORKFLOW, encoding="utf-8", newline="\n")
    print(f"wrote {out}: the data, README.md, CONTRIBUTING.md, .github/workflows/validate.yml")


if __name__ == "__main__":
    main()
