"""One command for a new version: every place that carries the version number, together.

    python tools/bump_version.py 0.0.2

Writes the version into src/fiqhboard/__init__.py, js/package.json, js/index.js, rust/Cargo.toml and rust/Cargo.lock;
the README's status line and its PyPI, npm and crates.io badges (the version is IN the badge address, so no cache can show an old one); turns
CHANGELOG.md's "## [Unreleased]" into "## [0.0.2] — today"; makes js/README.md and rust/README.md again from
README.md and copies the data into rust/data (tools/sync_crate.py).
"""

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sub(path: str, pattern: str, repl: str, required: bool = True) -> bool:
    f = ROOT / path
    text = f.read_text(encoding="utf-8")
    new, n = re.subn(pattern, repl, text)
    if n == 0 and required:
        sys.exit(f"bump failed: '{pattern}' not found in {path}")
    if new != text:
        f.write_text(new, encoding="utf-8", newline="\n")
    return n > 0


def main() -> None:
    if len(sys.argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", sys.argv[1].lstrip("v")):
        sys.exit(__doc__)
    v = sys.argv[1].lstrip("v")
    init = "src/fiqhboard/__init__.py"
    old = re.search(r'__version__ = "([^"]+)"', (ROOT / init).read_text(encoding="utf-8")).group(1)
    sub(init, r'__version__ = "[^"]+"', f'__version__ = "{v}"')
    pkg = ROOT / "js/package.json"
    data = json.loads(pkg.read_text(encoding="utf-8"))
    data["version"] = v
    pkg.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    sub("js/index.js", r'export const version = "[^"]+";', f'export const version = "{v}";')
    sub("README.md", r"> \*\*Pre-alpha[^*]*\*\*", f"> **Pre-alpha ({v}).**")
    sub("README.md", r"badge/PyPI-v[0-9.]+-", f"badge/PyPI-v{v}-")
    sub("README.md", r"badge/npm-v[0-9.]+-", f"badge/npm-v{v}-")
    sub("README.md", r"badge/crates\.io-v[0-9.]+-", f"badge/crates.io-v{v}-")
    sub("rust/Cargo.toml", r'(?m)^version = "[^"]+"', f'version = "{v}"')
    sub("rust/Cargo.lock", r'(name = "fiqhboard"\nversion = )"[^"]+"', f'\\g<1>"{v}"')
    sub(".github/workflows/codeql.yml", r'run-name: "v[0-9.]+:', f'run-name: "v{v}:')
    today = datetime.date.today().isoformat()
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## [{v}]" in changelog:
        note = f"CHANGELOG already has [{v}]"
    elif sub("CHANGELOG.md", r"## \[Unreleased\]", f"## [{v}] — {today}", required=False):
        note = f"CHANGELOG: [Unreleased] → [{v}] — {today}"
    else:
        sys.exit("bump failed: CHANGELOG.md has neither '## [Unreleased]' nor a section for this version")
    subprocess.run([sys.executable, str(ROOT / "tools/sync_readme.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "tools/sync_crate.py")], check=True)
    print(f"{old} → {v}: __init__.py, js/package.json, js/index.js, rust/Cargo.toml and Cargo.lock, README status "
          f"line and badges; {note}; js/README.md, rust/README.md and rust/data")


if __name__ == "__main__":
    main()
