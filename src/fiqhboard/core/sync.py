"""The data comes from the network, as in isnady: fiqhboard-data is published, and every copy of fiqhboard keeps
its own copy of it in the data folder, where the window and fqb read it.

Where it is read from, in order:
  1. https://raw.githubusercontent.com/kotan-tech/fiqhboard-data/main/  (the Kotan Tech mirror of the data repository)
  2. https://fiqhboard.com/data/                                        (the same files, put there with the site)
FIQHBOARD_DATA_URL, when set, is the only place asked (tests, a private mirror).

The data repository carries manifest.json (written by tools/build_data_repo.py): every file the application reads,
with its SHA-256 and size, the build date, and the oldest fiqhboard that can read it. An update downloads only the
files whose checksum changed, into a fresh folder beside the current one; the folder must pass the validator before it
replaces the current one, so a broken or half-finished download never reaches the window.

Without the network, before the first download, or when the data needs a newer fiqhboard, the data bundled with the
application is read (core.data.DATA_DIR) — fiqhboard always opens.

Qt-free: the window runs update() in a thread at start (once a day), and `fqb data update` runs it on request.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

SCHEMA = "fiqhboard-data/1"
MANIFEST = "manifest.json"
REMOTES = ("https://raw.githubusercontent.com/kotan-tech/fiqhboard-data/main/", "https://fiqhboard.com/data/")
REFRESH_SECONDS = 24 * 3600
TIMEOUT = 15
STATE = "data-sync.json"
REQUIRES = "0.0.21"            # the oldest fiqhboard that reads this data: 0.0.21 knows the works' OIR ids (oir, oir_url)


@dataclass
class Result:
    status: str                 # updated · current · offline · newer-app · invalid · error
    changed: int = 0
    source: str | None = None
    built: str | None = None
    message: str = ""


# ---------------------------------------------------------------- where
def folder() -> Path:
    """The downloaded data: <data folder>/data."""
    from fiqhboard import config

    return config.data_dir() / "data"


def _state_path() -> Path:
    from fiqhboard import config

    return config.data_dir() / STATE


def state() -> dict:
    try:
        return json.loads(_state_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_state(**values) -> None:
    from fiqhboard import config

    data = state() | values
    config.write_json(_state_path(), data)


def remotes() -> tuple[str, ...]:
    env = os.environ.get("FIQHBOARD_DATA_URL")
    if env:
        return (env if env.endswith("/") else env + "/",)
    return REMOTES


def usable() -> bool:
    """True when the downloaded data is there (it was validated before it was put there)."""
    return (folder() / MANIFEST).is_file() and (folder() / "catalog.json").is_file()


def due() -> bool:
    return time.time() - float(state().get("checked", 0)) > REFRESH_SECONDS


# ---------------------------------------------------------------- the manifest
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def data_files(root: Path) -> list[str]:
    """Every file the application reads: the catalog and what it names, the works, evidence and terms."""
    cat = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    rels = ["catalog.json"]
    for key, value in cat.items():
        if key in ("topics", "diagrams") and isinstance(value, list):
            rels += value
        elif isinstance(value, str) and value.endswith(".json"):
            rels.append(value)
    rels += ["works.json", "evidence.json"] + [f"terms/{p.name}" for p in sorted((root / "terms").glob("*.json"))]
    rels.append("figures.json")    # optional: kept only when present (the check below)
    seen, out = set(), []
    for rel in rels:
        if rel not in seen and (root / rel).is_file():
            seen.add(rel)
            out.append(rel)
    return out


def build_manifest(root: Path, requires: str, built: str | None = None) -> dict:
    files = {rel: {"sha256": sha256(root / rel), "size": (root / rel).stat().st_size} for rel in data_files(root)}
    return {"schema": SCHEMA, "built": built or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "requires": requires, "files": files}


# ---------------------------------------------------------------- the network
def _get(url: str) -> bytes:
    from fiqhboard import __version__

    req = urllib.request.Request(url, headers={"User-Agent": f"fiqhboard/{__version__}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:     # noqa: S310 — https URLs from REMOTES only
        return r.read()


def _version(text: str) -> tuple:
    out = []
    for part in text.split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits or 0))
    return tuple(out)


def remote_manifest() -> tuple[str, dict] | None:
    for base in remotes():
        try:
            data = json.loads(_get(base + MANIFEST))
        except (urllib.error.URLError, OSError, ValueError):
            continue
        if data.get("schema") == SCHEMA and isinstance(data.get("files"), dict):
            return base, data
    return None


# ---------------------------------------------------------------- the update
def update(force: bool = False, progress=None) -> Result:
    """Bring the downloaded data up to date. progress(done, total) is called as files arrive."""
    from fiqhboard import __version__
    from fiqhboard.core.validate import validate

    found = remote_manifest()
    if not found:
        _save_state(checked=time.time())
        return Result("offline", message="the data could not be reached")
    base, manifest = found
    if _version(manifest.get("requires", "0")) > _version(__version__):
        _save_state(checked=time.time())
        return Result("newer-app", source=base, built=manifest.get("built"),
                      message=f"this data needs fiqhboard {manifest['requires']} or newer")
    current = folder()
    have = {}
    if usable() and not force:
        try:
            have = json.loads((current / MANIFEST).read_text(encoding="utf-8")).get("files", {})
        except (OSError, ValueError):
            have = {}
    wanted = manifest["files"]
    todo = [rel for rel, info in wanted.items() if have.get(rel, {}).get("sha256") != info.get("sha256")]
    if not todo and set(have) == set(wanted):
        _save_state(checked=time.time(), source=base, built=manifest.get("built"))
        return Result("current", source=base, built=manifest.get("built"))
    stage = current.with_name(current.name + ".new")
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    try:
        for rel in wanted:                                   # what did not change is copied from the current folder
            if rel not in todo:
                (stage / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(current / rel, stage / rel)
        for i, rel in enumerate(todo, 1):
            body = _get(base + rel)
            if hashlib.sha256(body).hexdigest() != wanted[rel]["sha256"]:
                raise ValueError(f"{rel}: the checksum does not match")
            (stage / rel).parent.mkdir(parents=True, exist_ok=True)
            (stage / rel).write_bytes(body)
            if progress:
                progress(i, len(todo))
        (stage / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        report = validate(stage)
        if not report.ok:
            shutil.rmtree(stage, ignore_errors=True)
            _save_state(checked=time.time())
            return Result("invalid", source=base, built=manifest.get("built"),
                          message=f"the downloaded data has {len(report.errors)} error(s); the current data is kept")
    except (urllib.error.URLError, OSError, ValueError) as error:
        shutil.rmtree(stage, ignore_errors=True)
        _save_state(checked=time.time())
        return Result("error", source=base, message=str(error))
    old = current.with_name(current.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if current.exists():
        current.rename(old)
    stage.rename(current)
    shutil.rmtree(old, ignore_errors=True)
    _save_state(checked=time.time(), source=base, built=manifest.get("built"))
    from fiqhboard.core import data as _data

    _data._load.cache_clear()
    return Result("updated", changed=len(todo), source=base, built=manifest.get("built"))
