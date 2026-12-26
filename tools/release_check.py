"""Before anything is built or published: one version everywhere, the npm README in step, the CHANGELOG ready.

    python tools/release_check.py v0.1.1 [--notes release-notes.md]

Checks the tag against src/fiqhboard/__init__.py, js/package.json, js/index.js, rust/Cargo.toml and rust/Cargo.lock,
and the README's status line and badges; that js/README.md is what README.md gives; that rust/ (its data, LICENSE
and README) is what the Python package gives; that CHANGELOG.md has a section for the version; that the
bundled data passes the validator and the interface is fully translated. With --notes, writes the GitHub Release
text from that section. Used by .github/workflows/publish.yml; run it locally before tagging.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fail(message: str) -> None:
    sys.exit(f"release check failed: {message}")


def data_check() -> None:
    """The bundled data passes the validator, and the interface is fully translated."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); from fiqhboard.core.data import DATA_DIR; "
            "from fiqhboard.core.validate import validate; r = validate(DATA_DIR); "
            "[print(i) for i in r.issues]; print(r.counts); sys.exit(0 if r.ok else 1)")
    out = subprocess.run([sys.executable, "-c", code, str(ROOT / "src")], capture_output=True, text=True)
    if out.returncode != 0:
        fail("the bundled data does not pass the validator:\n" + out.stdout + out.stderr)
    print("the bundled data passes the validator: " + out.stdout.strip().splitlines()[-1])
    out = subprocess.run([sys.executable, str(ROOT / "tools/i18n.py"), "check"], capture_output=True, text=True)
    if out.returncode != 0:
        fail("the interface is not fully translated:\n" + out.stdout)
    print("the interface is translated: " + " · ".join(out.stdout.strip().splitlines()[:2]))


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    version = sys.argv[1].lstrip("v")
    found = {
        "tag": version,
        "src/fiqhboard/__init__.py": re.search(r'__version__ = "([^"]+)"', (ROOT / "src/fiqhboard/__init__.py").read_text()).group(1),
        "js/package.json": json.loads((ROOT / "js/package.json").read_text())["version"],
        "js/index.js": re.search(r'version = "([^"]+)"', (ROOT / "js/index.js").read_text()).group(1),
        "rust/Cargo.toml": re.search(r'(?m)^version = "([^"]+)"', (ROOT / "rust/Cargo.toml").read_text()).group(1),
        "rust/Cargo.lock": re.search(r'name = "fiqhboard"\nversion = "([^"]+)"',
                                     (ROOT / "rust/Cargo.lock").read_text()).group(1),
    }
    differing = {k: v for k, v in found.items() if v != version}
    if differing:
        fail("versions differ: " + ", ".join(f"{k} {v}" for k, v in found.items()))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for label, pattern in (("README status line", r"Pre-alpha \(([^)]+)\)"), ("PyPI badge", r"badge/PyPI-v([0-9.]+)-"),
                           ("npm badge", r"badge/npm-v([0-9.]+)-"), ("crates.io badge", r"badge/crates\.io-v([0-9.]+)-")):
        m = re.search(pattern, readme)
        if not m or m.group(1) != version:
            fail(f"{label} says {m.group(1) if m else 'nothing'}, not {version} — run  python tools/bump_version.py {version}")
    print(f"one version everywhere: {version} (code, npm files, the crate, README status line and badges)")
    synced = subprocess.run([sys.executable, str(ROOT / "tools/sync_readme.py"), "--check"], capture_output=True, text=True)
    if synced.returncode != 0:
        fail("js/README.md is not in step with README.md — run  python tools/sync_readme.py  and commit")
    print(synced.stdout.strip())
    docs = subprocess.run([sys.executable, str(ROOT / "tools/cli_docs.py"), "--check"], capture_output=True, text=True)
    if docs.returncode != 0:
        fail(docs.stdout.strip() or docs.stderr.strip())
    print(docs.stdout.strip())
    crate = subprocess.run([sys.executable, str(ROOT / "tools/sync_crate.py"), "--check"], capture_output=True, text=True)
    if crate.returncode != 0:
        fail(crate.stderr.strip() or crate.stdout.strip())
    print(crate.stdout.strip())
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog, re.S | re.M)
    if not m or not m.group(1).strip():
        fail(f"CHANGELOG.md has no section '## [{version}]'")
    print(f"CHANGELOG.md has the {version} section")
    data_check()
    if "--notes" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--notes") + 1])
        downloads = f"""
### Download

| System | File |
|---|---|
| Windows 10/11 (64-bit) | `fiqhboard-{version}-windows.zip` — unzip it anywhere and run `fiqhboard\\fiqhboard.exe`: it starts at once. Windows may say the publisher is unknown (the app is not signed): *More info → Run anyway* |
| Windows, one file | `fiqhboard-{version}-windows-portable.exe` — the same application as a single file; it unpacks itself at every start, so it opens more slowly |
| Linux (x86-64) | `fiqhboard-{version}-linux-x86_64.AppImage` — portable: `chmod +x` it and run; needs `libxcb-cursor0` on some systems |
| Python | `pip install -U fiqhboard` (or `fqb update`) |

All the applications are portable. Put a folder named `fiqhboard-portable` beside the file and fiqhboard keeps its
settings and saved questions there — fiqhboard on a USB stick. On macOS, use `pip install fiqhboard`.
`SHA256SUMS.txt` lists the checksum of every file. The same version is on PyPI and npm.
"""
        out.write_text(m.group(1).strip() + "\n" + downloads, encoding="utf-8")
        print(f"release notes written to {out}")


if __name__ == "__main__":
    main()
