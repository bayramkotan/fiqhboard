"""The interface catalogs (core/i18n.py), the way isnady keeps them.

    python tools/i18n.py extract     every t("…"), n_("…", "…") and N_("…") in src/ → assets/i18n/en.json
    python tools/i18n.py check       what each language still lacks, and translations no longer used
                                     (exit 1 if a language lacks anything — the release runs this)

The English text is the key. A catalog is {"English text": "translation"}; keys starting with "@" are notes.
"""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "fiqhboard"
I18N = SRC / "assets" / "i18n"
LANGS = ("tr", "ar", "fa", "ur", "de", "fr", "es", "pt", "ru", "id", "ms", "az", "uz", "bn", "bs", "sq", "kk", "sw")
CALLS = {"t", "tr", "N_", "n_"}


def strings() -> list[str]:
    found: list[str] = []
    for path in sorted(SRC.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = node.func.id if isinstance(node.func, ast.Name) else None
            if name not in CALLS:
                continue
            args = node.args[:2] if name == "n_" else node.args[:1]
            for arg in args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value not in found:
                    found.append(arg.value)
    return found


def extract() -> None:
    keys = strings()
    I18N.mkdir(parents=True, exist_ok=True)
    data = {"@": "The English texts of the interface, written by tools/i18n.py extract. Do not edit by hand."}
    data.update({k: k for k in keys})
    (I18N / "en.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                  newline="\n")
    print(f"assets/i18n/en.json: {len(keys)} texts")


def check() -> int:
    keys = strings()
    bad = 0
    for lang in LANGS:
        path = I18N / f"{lang}.json"
        have = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        missing = [k for k in keys if not have.get(k)]
        unused = [k for k in have if not k.startswith("@") and k not in keys]
        print(f"{lang}: {len(keys) - len(missing)}/{len(keys)} translated"
              + (f", {len(unused)} no longer used" if unused else ""))
        for k in missing:
            print(f"   missing: {k!r}")
        for k in unused:
            print(f"   unused:  {k!r}")
        bad += len(missing)
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["extract"]:
        extract()
    elif sys.argv[1:] == ["check"]:
        raise SystemExit(check())
    else:
        raise SystemExit(__doc__)
