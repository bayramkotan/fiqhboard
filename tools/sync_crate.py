"""The Rust crate (rust/, published on crates.io as fiqhboard) made from the Python package, so the two never differ.

    python tools/sync_crate.py           copy the data and LICENSE into rust/, write rust/README.md
    python tools/sync_crate.py --check   exit 1 if rust/ is not what the Python package gives (the release checks it)

The data is copied from src/fiqhboard/assets/data to rust/data (cargo packages only files inside rust/); the crate
compiles it in. rust/README.md (shown on crates.io) is README.md with a note about the crate at the top.
"""

import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "fiqhboard" / "assets" / "data"
CRATE = ROOT / "rust"
MARK = "<!-- generated from README.md by tools/sync_crate.py — edit README.md, not this file -->\n"
NOTE = """> **About this crate.** `cargo add fiqhboard` gives Rust the fiqhboard data — the four schools, every
> question with each school's answer in its own terms, its basis, its source and its evidence, the glossary and
> the usul table — compiled in, with search that ignores Arabic diacritics and Latin accents.
> `cargo install fiqhboard` installs the **`fiqhboard-rs`** command (topics, topic, term, search, stats, schools;
> `--lang en|tr|ar`, `--json`). The desktop application is installed with Python (`pip install fiqhboard`, see
> [Install](https://github.com/bayramkotan/fiqhboard#-install)). The crate always carries the same version
> number as the application, and the same data.
>
> ```rust
> let data = fiqhboard::Data::bundled()?;
> let q = data.topic("wudu.obligatory").unwrap().question("niyya").unwrap();
> println!("{:?}", q.agreement());          // Differ
> for hit in data.search("النية", "en", 10) { println!("{} {}", hit.kind, hit.id); }
> ```

"""


def readme() -> str:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    at = text.find("\n## ")
    head, rest = (text[:at + 1], text[at + 1:]) if at > 0 else ("", text)
    return MARK + head + "\n" + NOTE + rest


def differences() -> list[str]:
    out = []
    want = {p.relative_to(SRC).as_posix() for p in SRC.rglob("*.json")}
    have = {p.relative_to(CRATE / "data").as_posix() for p in (CRATE / "data").rglob("*.json")} \
        if (CRATE / "data").is_dir() else set()
    out += [f"rust/data/{r} is missing" for r in sorted(want - have)]
    out += [f"rust/data/{r} is not in the Python package" for r in sorted(have - want)]
    out += [f"rust/data/{r} differs" for r in sorted(want & have)
            if not filecmp.cmp(SRC / r, CRATE / "data" / r, shallow=False)]
    if not (CRATE / "LICENSE").is_file() or not filecmp.cmp(ROOT / "LICENSE", CRATE / "LICENSE", shallow=False):
        out.append("rust/LICENSE differs from LICENSE")
    current = (CRATE / "README.md").read_text(encoding="utf-8") if (CRATE / "README.md").is_file() else ""
    if current != readme():
        out.append("rust/README.md is not what README.md gives")
    return out


def write() -> None:
    if (CRATE / "data").is_dir():
        shutil.rmtree(CRATE / "data")
    for path in SRC.rglob("*.json"):
        target = CRATE / "data" / path.relative_to(SRC)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    (CRATE / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
    (CRATE / "README.md").write_text(readme(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if "--check" in sys.argv:
        problems = differences()
        if problems:
            sys.exit("rust/ is not in step with the Python package: run  python tools/sync_crate.py\n  "
                     + "\n  ".join(problems))
        print("rust/ is in step with the Python package (data, LICENSE, README)")
    else:
        write()
        print(f"wrote rust/data ({len(list(SRC.rglob('*.json')))} files), rust/LICENSE, rust/README.md")
