"""Open Islamic Repo: every work fiqhboard quotes carries its permanent OIR id and page, and they are shown."""

import json
import shutil

from fiqhboard import cli
from fiqhboard.core import export, oir
from fiqhboard.core.data import DATA_DIR, load
from fiqhboard.core.validate import validate


def test_every_work_has_its_oir_id_and_page():
    data = load()
    assert data.works
    for w in data.works.values():
        assert oir.ID.fullmatch(w["oir"]), w["id"]
        assert w["oir_url"] == oir.url(w["oir"]) == f"https://openislamicrepo.com/{w['oir']}"
    assert data.works["quduri"]["oir"] == "oir-000053"
    assert data.scholars.work["oir"] == "oir-000098"
    assert len({w["oir"] for w in data.works.values()}) == len(data.works)


def test_validator_checks_oir(tmp_path):
    folder = tmp_path / "data"
    shutil.copytree(DATA_DIR, folder)
    works = json.loads((folder / "works.json").read_text(encoding="utf-8"))
    works[0]["oir"] = "oir-53"
    works[1]["oir_url"] = "https://example.com/x"
    (folder / "works.json").write_text(json.dumps(works, ensure_ascii=False), encoding="utf-8")
    text = "\n".join(str(i) for i in validate(folder).issues)
    assert "oir must be an Open Islamic Repo id" in text
    assert "oir_url must be https://openislamicrepo.com/" in text


def test_oir_in_command_line_and_export(capsys):
    assert cli.main(["sources"]) == 0
    assert "https://openislamicrepo.com/oir-000053" in capsys.readouterr().out
    assert cli.main(["--color", "never", "question", "talaq.words/drunk"]) == 0
    out = capsys.readouterr().out
    assert "Sources on openislamicrepo.com" in out and "oir-000074" in out
    data = load()
    topic = data.topic("talaq.words")
    assert "[OIR oir-000074](https://openislamicrepo.com/oir-000074)" in export.markdown(data, topic, "en")
    assert "href='https://openislamicrepo.com/oir-000074'" in export.page_html(data, topic, "en")


def test_books_come_from_the_open_islamic_repo_after_the_mirrors(monkeypatch):
    from fiqhboard.core import books, sync

    asked = []

    def refuse(url, progress=None):
        asked.append(url)
        raise OSError("offline")

    monkeypatch.delenv("FIQHBOARD_DATA_URL", raising=False)
    monkeypatch.setattr(sync, "REMOTES", ("https://mirror.example/",))
    monkeypatch.setattr(books, "_get", refuse)
    entry = books.Entry("umda", "0620IbnQudamaMaqdisi.CumdatFiqh.Shamela0011315-ara1", "0" * 64, 1, "", "1",
                        "https://github.com/OpenITI/RELEASE/tree/v2025.1.9/data/0620IbnQudamaMaqdisi/"
                        "0620IbnQudamaMaqdisi.CumdatFiqh/0620IbnQudamaMaqdisi.CumdatFiqh.Shamela0011315-ara1",
                        "v2025.1.9", "oir-003469",
                        "https://github.com/openislamicrepo/openislamicrepo/blob/abc123/text/openiti/0620/"
                        "0620IbnQudamaMaqdisi.CumdatFiqh.Shamela0011315-ara1")
    try:
        books.download(entry)
    except OSError:
        pass
    assert asked[0].startswith("https://mirror.example/sources/umda/")
    assert asked[1] == ("https://raw.githubusercontent.com/openislamicrepo/openislamicrepo/abc123/text/openiti/0620/"
                        "0620IbnQudamaMaqdisi.CumdatFiqh.Shamela0011315-ara1")
    assert asked[2].startswith("https://raw.githubusercontent.com/OpenITI/RELEASE/v2025.1.9/")
