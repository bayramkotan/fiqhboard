"""The Qt-free core: the data and its validator, the comparison, search, bookmarks, export, the interface
catalogs and the command line. Run: python -m pytest -q"""

import json
import shutil

import pytest

from fiqhboard import cli
from fiqhboard.core import bookmarks, compare, export, i18n, stats
from fiqhboard.core.data import DATA_DIR, SCHOOL_IDS, load
from fiqhboard.core.normalize import normalize
from fiqhboard.core.search import search
from fiqhboard.core.validate import validate


@pytest.fixture(autouse=True)
def own_data_dir(tmp_path, monkeypatch):
    """Settings and bookmarks in a folder of the test's own, never the user's."""
    monkeypatch.setenv("FIQHBOARD_DATA_DIR", str(tmp_path / "userdata"))


@pytest.fixture
def data():
    return load()


def test_bundled_data_is_valid():
    report = validate(DATA_DIR)
    assert report.ok, [str(i) for i in report.errors]
    assert not report.warnings, [str(i) for i in report.warnings]
    assert report.counts["topics"] >= 4 and report.counts["positions"] == 4 * report.counts["questions"]


def test_validator_catches_the_rules(tmp_path):
    folder = tmp_path / "data"
    shutil.copytree(DATA_DIR, folder)
    f = folder / "topics/taharah/wudu.obligatory.json"
    topic = json.loads(f.read_text(encoding="utf-8"))
    q = next(q for q in topic["questions"] if q["id"] == "niyya")
    q["positions"]["maliki"]["term"] = "shart"              # rule 2: another school's term
    q["positions"]["shafii"]["sources"] = [{"work": "minhaj"}]   # rule 4: reviewed without a page
    q["positions"]["hanbali"]["answer"] = "maybe"           # rule 1: not one of the answers
    q["positions"]["hanafi"]["sorce"] = []                  # a misspelt key
    q["positions"]["hanafi"]["note"]["en"] += " There is ijma on this."   # rule 5: a warning
    f.write_text(json.dumps(topic, ensure_ascii=False), encoding="utf-8")
    report = validate(folder)
    text = "\n".join(str(i) for i in report.issues)
    assert not report.ok
    assert "not in terms/maliki.json" in text
    assert "a reviewed position gives the page" in text
    assert "not one of the question's answers" in text
    assert "unknown key 'sorce'" in text
    assert any("ijmāʿ" in i.message for i in report.warnings)


def test_every_position_uses_its_own_schools_term(data):
    for topic in data.topics:
        for q in topic.questions:
            for s in SCHOOL_IDS:
                p = q.positions[s]
                for view in (p, *p.other):
                    assert view.term is None or view.term in data.school_terms[s]


def test_compare_and_stats(data):
    niyya = next(q for q in data.topic("wudu.obligatory").questions if q.id == "niyya")
    assert compare.agreement(niyya) == compare.DIFFER
    assert compare.lone(niyya) == "hanafi"
    pairs = stats.pairwise(data)
    assert pairs[("maliki", "shafii")] == pairs[("shafii", "maliki")]
    same, total = pairs[("hanafi", "hanafi")]
    assert same == total == stats.totals(data)["questions"]
    assert sum(c.questions for c in stats.by_topic(data)) == total


def test_search_folds_arabic_and_accents(data):
    assert normalize("النِّيَّة") == normalize("النية")
    hits = search(data, "النية")
    assert any(h.kind == "question" and h.question == "niyya" for h in hits)
    assert any(h.kind == "term" and h.id == "wajib" for h in search(data, "wajib"))
    assert any(h.kind == "question" and h.topic == "khuff.wiping" for h in search(data, "mest", "tr"))
    assert search(data, "   ") == []


def test_bookmarks_round_trip():
    assert bookmarks.items() == []
    assert bookmarks.add("wudu.obligatory", "niyya", "first")
    assert not bookmarks.add("wudu.obligatory", "niyya")
    assert bookmarks.has("wudu.obligatory", "niyya")
    bookmarks.set_note("wudu.obligatory", "niyya", "second")
    assert bookmarks.items()[0].note == "second"
    assert bookmarks.toggle("wudu.obligatory", "niyya") is False
    assert bookmarks.items() == []


def test_export_markdown_and_html(data):
    topic = data.topic("khuff.wiping")
    md = export.markdown(data, topic, "tr")
    assert md.startswith("# Mestler, çoraplar ve sarık üzerine") and "| Mezhep |" in md
    page = export.page_html(data, topic, "ar", "part")
    assert "dir='rtl'" in page and page.count("<h2>") == 2     # the question, then the sources


def test_interface_catalogs_are_complete():
    keys = i18n.source()
    assert keys
    for lang in ("tr", "ar"):
        assert i18n.coverage(lang) == 1.0, lang
    i18n.set_language("tr")
    try:
        assert i18n.t("Glossary") == "Sözlük"
        assert i18n.t("{n} questions · version {v}", n=3, v="x") == "3 soru · sürüm x"
    finally:
        i18n.set_language("en")


def test_command_line(capsys):
    assert cli.main(["validate"]) == 0
    assert cli.main(["topic", "wudu.obligatory", "niyya"]) == 0
    assert "Is wudu valid without an intention?" in capsys.readouterr().out
    assert cli.main(["search", "--json", "khuff"]) == 0
    assert json.loads(capsys.readouterr().out)
    assert cli.main(["stats", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["totals"]["topics"] >= 4
    assert cli.main(["bookmark", "add", "wudu.obligatory", "niyya"]) == 0
    assert cli.main(["bookmark", "--json"]) == 0
    assert "niyya" in capsys.readouterr().out
    assert cli.main(["export", "wudu.obligatory", "-o", "-"]) == 0
    assert cli.main(["topic", "no.such"]) == 2


def test_diagrams(data, tmp_path):
    from fiqhboard.core import diagram

    d = data.diagram("sahw")
    assert set(d.trees) == set(SCHOOL_IDS)
    for s in SCHOOL_IDS:
        cols, rows = diagram.layout(d.trees[s])
        leaves = [n for n in diagram.walk(d.trees[s]) if n.leaf]
        assert rows == len(leaves) and cols >= 2
        assert all(n.kind in diagram.KINDS for n in leaves)
    assert "AFTER THE SALAM" in diagram.text(d.trees["hanafi"])
    folder = tmp_path / "data"
    shutil.copytree(DATA_DIR, folder)
    f = folder / "diagrams/sahw.json"
    raw = json.loads(f.read_text(encoding="utf-8"))
    raw["trees"]["maliki"]["root"]["options"][0]["to"]["kind"] = "maybe"
    del raw["trees"]["hanbali"]
    f.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    text = "\n".join(str(i) for i in validate(folder).errors)
    assert "kind must be one of" in text and "trees/hanbali" in text


def test_sqlite_and_bookmark_files(data, tmp_path):
    from fiqhboard.core import db

    path = tmp_path / "f.db"
    counts = db.build(data, path)
    assert counts["questions"] == stats.totals(data)["questions"] and counts["schema"] == db.SCHEMA
    assert ("question", "wudu.obligatory/niyya") in db.search(path, "النية")
    bookmarks.add("tayammum", "earth", "dust")
    out = tmp_path / "saved.json"
    assert bookmarks.export_to(out) == 1
    bookmarks.remove("tayammum", "earth")
    assert bookmarks.import_from(out) == (1, 0)
    assert bookmarks.items()[0].note == "dust"


def test_data_folder_setting(tmp_path):
    from fiqhboard import config
    from fiqhboard.core.data import data_folder

    folder = tmp_path / "clone"
    shutil.copytree(DATA_DIR, folder)
    config.set("data.folder", str(folder))
    assert data_folder() == folder.resolve()
    assert load().folder == str(folder.resolve())
    with pytest.raises(config.ConfigError):
        config.set("data.folder", str(tmp_path / "nothing"))
    config.set("data.folder", "")
    assert data_folder() == DATA_DIR


def test_export_lists_sources(data):
    md = export.markdown(data, data.topic("tayammum"), "en")
    assert "## Sources" in md and "al-Buhūtī" in md and "not ijmāʿ" in md


def test_schools_and_sources_of_law(data, tmp_path):
    hanafi = data.school("hanafi")
    assert hanafi["born"] == 80 and hanafi["died"] == 150 and hanafi["founder"]["en"]
    rows = {r["id"]: r for r in data.usul["rows"]}
    assert rows["amal_madina"]["positions"]["maliki"]["use"] == "yes"
    assert rows["qawl_sahabi"]["positions"]["shafii"]["use"] == "no"
    assert all(rows[r]["positions"][s]["use"] == "yes" for r in ("quran", "sunna", "ijma", "qiyas") for s in SCHOOL_IDS)
    for r in rows.values():
        assert not r.get("term") or r["term"] in data.glossary
    folder = tmp_path / "data"
    shutil.copytree(DATA_DIR, folder)
    usul = json.loads((folder / "usul.json").read_text(encoding="utf-8"))
    usul["rows"][0]["positions"]["hanafi"]["use"] = "maybe"
    del usul["rows"][1]["positions"]["maliki"]
    (folder / "usul.json").write_text(json.dumps(usul), encoding="utf-8")
    messages = [i.message for i in validate(folder).errors]
    assert any("use must be one of" in m for m in messages)
    assert any("no cell for maliki" in m for m in messages)


def test_prayer_topic(data):
    topic = data.topic("salat.recitation")
    assert topic and len(topic.questions) == 7
    fatiha = next(q for q in topic.questions if q.id == "fatiha")
    assert fatiha.positions["hanafi"].answer == "required" and fatiha.positions["hanafi"].term == "wajib"
    assert {fatiha.positions[s].answer for s in ("maliki", "shafii", "hanbali")} == {"pillar"}


def test_reading_settings():
    from fiqhboard import config
    from fiqhboard.core import updates

    config.set("view.arabic_scale", 1.3)
    assert config.get("view.arabic_scale") == 1.3
    with pytest.raises(config.ConfigError):
        config.set("view.arabic_scale", 3)
    with pytest.raises(config.ConfigError):
        config.set("view.start", "elsewhere")
    config.set("view.start", "last")
    config.set("state.last", "salat.recitation/amin")
    assert config.get("state.last") == "salat.recitation/amin"
    assert updates.vkey("0.0.10") > updates.vkey("0.0.9")


def test_schools_command(capsys):
    assert cli.main(["schools", "--usul"]) == 0
    out = capsys.readouterr().out
    assert "Istihsan" in out or "istiḥsān" in out
    assert cli.main(["schools", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["usul"]["rows"]


def test_unreadable_files_are_never_written_over(tmp_path):
    from fiqhboard import config

    path = config.bookmarks_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{half a file", encoding="utf-8")
    assert bookmarks.items() == []                            # shown as none …
    for change in (lambda: bookmarks.add("wudu.obligatory", "niyya"), lambda: bookmarks.toggle("a", "b"),
                   lambda: bookmarks.set_note("a", "b", "x"), lambda: bookmarks.export_to(tmp_path / "out.json")):
        with pytest.raises(config.StoreError):                # … and never replaced by nothing
            change()
    assert path.read_text(encoding="utf-8") == "{half a file"
    assert cli.main(["bookmark", "add", "wudu.obligatory", "niyya"]) == 1
    config.settings_path().write_text("[not, json", encoding="utf-8")
    assert config.get("view.theme") == "system"
    with pytest.raises(config.StoreError):
        config.set("view.theme", "dark")
    assert config.settings_path().read_text(encoding="utf-8") == "[not, json"


def test_bookmarks_from_two_processes_lose_nothing(tmp_path):
    import os
    import subprocess
    import sys

    script = ("import sys\nfrom fiqhboard.core import bookmarks\n"
              "for i in range(60):\n    bookmarks.add('t' + sys.argv[1], f'q{i}')\n")
    env = dict(os.environ)
    procs = [subprocess.Popen([sys.executable, "-c", script, tag], env=env) for tag in "ab"]
    assert [p.wait(timeout=120) for p in procs] == [0, 0]
    assert len(bookmarks.items()) == 120
    assert not list(tmp_path.glob("userdata/*.tmp")) and not list(tmp_path.glob("userdata/*.lock"))


def test_a_note_never_brings_back_a_removed_question():
    bookmarks.add("wudu.obligatory", "niyya")
    bookmarks.remove("wudu.obligatory", "niyya")
    assert bookmarks.set_note("wudu.obligatory", "niyya", "typed on the Saved page") is False
    assert bookmarks.items() == []


def test_validator_never_raises_on_wrong_types(tmp_path):
    folder = tmp_path / "data"
    shutil.copytree(DATA_DIR, folder)
    cases = [("terms/hanafi.json", lambda d: d["terms"][0].update(id=["x"])),
             ("evidence.json", lambda d: d[0].update(id={"a": 1})),
             ("catalog.json", lambda d: d["bases"].update(mufta_bihi=None)),
             ("catalog.json", lambda d: d.update(diagrams=5)),
             ("catalog.json", lambda d: d["topics"].append("topics/../../outside.json")),
             ("topics/taharah/khuff.wiping.json", lambda d: d["questions"][0]["positions"]["hanafi"].update(note=1)),
             ("topics/taharah/khuff.wiping.json", lambda d: d["questions"][0]["answers"].append("x")),
             ("topics/taharah/khuff.wiping.json", lambda d: d["questions"][0].update(terms=2.5)),
             ("topics/taharah/khuff.wiping.json", lambda d: d["questions"][0]["positions"]["maliki"].update(basis={})),
             ("terms/general.json", lambda d: d[0].update(see=True))]
    for rel, change in cases:
        f = folder / rel
        original = f.read_text(encoding="utf-8")
        d = json.loads(original)
        change(d)
        f.write_text(json.dumps(d), encoding="utf-8")
        report = validate(folder)                               # one error line, never a traceback
        assert report.errors, rel
        f.write_text(original, encoding="utf-8")
    assert validate(folder).ok


def test_helpers_on_the_edges(data):
    from fiqhboard.core.data import Question, cite

    with pytest.raises(KeyError):
        data.school("jafari")
    assert compare.majority(Question("x", {}, (), {}, (), (), False)) is None
    work = next(iter(data.works))
    assert cite(data, [{"work": work, "vol": "2"}]).endswith("vol. 2")
    relied = {b["school"]: k for k, b in data.bases.items() if b.get("relied")}
    assert relied == {"hanafi": "mufta_bihi", "maliki": "mashhur", "shafii": "asahh", "hanbali": "madhhab"}


def test_markdown_cells_are_escaped(data, tmp_path):
    from dataclasses import replace

    topic = data.topic("wudu.obligatory")
    q = topic.questions[0]
    p = q.positions["hanafi"]
    odd = replace(p, note={"en": "a | b\nsecond line", "tr": "x", "ar": "x"})
    q2 = replace(q, positions={**q.positions, "hanafi": odd})
    text = export.markdown(data, replace(topic, questions=(q2,)), "en")
    assert "a \\| b second line" in text and "a | b" not in text
    with pytest.raises(OSError):
        export.write_atomic(tmp_path, "x")                     # a folder as the target
    export.write_atomic(tmp_path / "t.md", "ok")
    assert (tmp_path / "t.md").read_text(encoding="utf-8") == "ok" and len(list(tmp_path.iterdir())) == 1


def test_command_line_edges(tmp_path, capsys):
    assert cli.main(["stats", "--topic", "wudu.obligatroy"]) == 2
    with pytest.raises(SystemExit):
        cli.main(["search", "niyya", "--limit", "0"])
    assert cli.main(["db", "search", "niyya", "-o", str(tmp_path / "missing.db")]) == 2
    assert not (tmp_path / "missing.db").exists()
    assert cli.main(["topic", "wudu.obligatory", "niyya", "--agree"]) == 1
    assert cli.main(["export", "wudu.obligatory", "-o", str(tmp_path)]) == 1


def test_sqlite_keeps_the_diagram_trees(data, tmp_path):
    import sqlite3

    from fiqhboard.core import db, diagram

    db.build(data, tmp_path / "f.db")
    body = json.loads(sqlite3.connect(tmp_path / "f.db").execute("SELECT body FROM diagrams").fetchone()[0])
    again = diagram.parse({"id": "sahw", "title": {}, "trees": body["trees"]})
    for school, root in data.diagrams[0].trees.items():
        assert [n.id for n in diagram.walk(again.trees[school])] == [n.id for n in diagram.walk(root)]


def test_scholars_chains_meetings_and_sources(tmp_path):
    s = load().scholars
    assert s and len(s.people) >= 50 and len(s.links) >= 80
    assert s.chain("ibn_masud", "abu_hanifa") == ["ibn_masud", "alqama", "nakhai", "hammad", "abu_hanifa"]
    assert s.chain("shafii", "malik") == ["malik", "shafii"]          # either way round, from teacher to student
    assert "prophet" in s.ancestors("ahmad") and "muzani" in s.descendants("malik")
    for link in s.links:                                                 # rule 4: every link but companionship quoted
        assert link["kind"] == "suhba" or (link.get("sources") and link["sources"][0]["quote"])
    assert all(m["sources"][0].get("page") for m in s.meetings)
    tree = s.lineage_tree()
    assert tree["joins"]["shafii"][0] == tree["spine"].index("عبد مناف")
    assert s.find("Mālik")[0] == "malik" and s.find("الشافعي")[0] == "shafii"
    folder = tmp_path / "data"
    shutil.copytree(DATA_DIR, folder)
    raw = json.loads((folder / "scholars.json").read_text(encoding="utf-8"))
    raw["links"].append({"from": "shafii", "to": "nobody", "kind": "studied"})
    raw["links"].append({"from": "ahmad", "to": "malik", "kind": "narrated", "sources": raw["links"][-2]["sources"]})
    (folder / "scholars.json").write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    messages = " ".join(i.message for i in validate(folder).issues)
    assert "unknown person 'nobody'" in messages and "no source" in messages and "later generation" in messages
    assert cli.main(["scholar", "shafii", "--chain", "ibn masud"]) == 0


def test_desktop_shortcut_writes_entries_with_the_icon(tmp_path, monkeypatch):
    import sys
    from pathlib import Path

    from fiqhboard.core import shortcut

    if sys.platform != "linux":
        pytest.skip("the Linux .desktop files")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / ".config"))
    monkeypatch.setattr(shortcut.shutil, "which", lambda name: None)    # no xdg-user-dir, gio, fiqhboard-gui
    made = dict(shortcut.create())
    assert set(made) == {"desktop", "menu"}
    for path in made.values():
        text = path.read_text(encoding="utf-8")
        assert "Name=fiqhboard" in text and "Exec=" in text
        icon = next(line.split("=", 1)[1] for line in text.splitlines() if line.startswith("Icon="))
        assert Path(icon).is_file()
        assert path.stat().st_mode & 0o111


def test_teaching_chain_prefers_study_to_narration():
    from fiqhboard.core.data import load

    s = load().scholars
    assert s.teaching_chain("prophet", "abu_hanifa") == ["prophet", "ibn_masud", "alqama", "nakhai", "hammad", "abu_hanifa"]
    assert s.teaching_chain("prophet", "shafii")[-2:] == ["malik", "shafii"]


def test_data_is_downloaded_checked_and_read_from_the_data_folder(tmp_path, monkeypatch):
    """core.sync as in isnady: a manifest, only changed files fetched, validated before it replaces anything."""
    import json
    import shutil

    from fiqhboard.core import data as core_data
    from fiqhboard.core import sync

    remote = tmp_path / "remote"
    shutil.copytree(core_data.DATA_DIR, remote)
    (remote / sync.MANIFEST).write_text(json.dumps(sync.build_manifest(remote, "0.0.1")), encoding="utf-8")
    monkeypatch.setenv("FIQHBOARD_DATA_URL", remote.as_uri() + "/")
    first = sync.update()
    assert first.status == "updated" and first.changed == len(sync.data_files(remote))
    assert core_data.data_folder() == sync.folder() and core_data.load().topics
    assert sync.update().status == "current"
    works = json.loads((remote / "works.json").read_text(encoding="utf-8"))
    (remote / "works.json").write_text(json.dumps(works, ensure_ascii=False, indent=2), encoding="utf-8")
    (remote / sync.MANIFEST).write_text(json.dumps(sync.build_manifest(remote, "0.0.1")), encoding="utf-8")
    assert sync.update().changed == 1
    (remote / sync.MANIFEST).write_text(json.dumps(sync.build_manifest(remote, "99.0.0")), encoding="utf-8")
    assert sync.update().status == "newer-app"
    broken = sync.build_manifest(remote, "0.0.1")
    (remote / "catalog.json").write_text("{}", encoding="utf-8")
    broken["files"]["catalog.json"] = {"sha256": sync.sha256(remote / "catalog.json"), "size": 2}
    (remote / sync.MANIFEST).write_text(json.dumps(broken), encoding="utf-8")
    assert sync.update().status == "invalid" and core_data.load().topics      # the good copy is kept


def test_bookmark_folders():
    assert bookmarks.add("wudu.obligatory", "niyya", folder="  ablution ")
    assert bookmarks.add("sawm.start", "intention")
    assert bookmarks.folders() == ["ablution"]
    assert bookmarks.set_folder("sawm.start", "intention", "Fasting")
    assert bookmarks.folders() == ["ablution", "Fasting"]
    assert not bookmarks.set_folder("sawm.start", "nothing", "x")
    assert bookmarks.rename_folder("ablution", "Wudu") == 1
    assert {b.question: b.folder for b in bookmarks.items()} == {"niyya": "Wudu", "intention": "Fasting"}
    assert bookmarks.set_folder("sawm.start", "intention", "")
    assert [b.folder for b in bookmarks.items()] == ["Wudu", ""]


def test_sections_follow_the_books():
    from fiqhboard.core.data import load

    data = load()
    sections = stats.by_section(data)
    assert [c.key for c in sections][:2] == ["Purity", "Prayer"]
    assert sum(c.questions for c in sections) == stats.totals(data)["questions"]
    for c in sections:
        assert c.agree + c.differ == c.questions
        if c.apart:
            same, total = stats.pairwise(data, set(c.topics))[c.apart]
            assert total - same == c.apart_count


def test_settings_are_read_again_only_when_changed(tmp_path, monkeypatch):
    """The settings are cached between reads, but a change — by this program or another — is seen at once."""
    import json

    from fiqhboard import config

    monkeypatch.setenv("FIQHBOARD_DATA_DIR", str(tmp_path))
    config.set("view.theme", "dark")
    assert config.get("view.theme") == "dark"
    config.set("view.theme", "paper")
    assert config.get("view.theme") == "paper"
    path = config.settings_path()
    data = json.loads(path.read_text(encoding="utf-8"))
    data["view.theme"] = "slate"
    path.write_text(json.dumps(data) + "   ", encoding="utf-8")   # another size: another process wrote it
    assert config.get("view.theme") == "slate"


BOOK = """######OpenITI#

#META# الكتاب: كتاب تجربة
#META#Header#End#

### | كتاب الطهارة
# الطهارة شرط للصلاة ms001 والماء
~~طهور في نفسه مطهر لغيره.

PageV01P001

### || باب الوضوء
# فرض الوضوء غسل الوجه واليدين | PageV01P002 | ومسح الرأس وغسل الرجلين.
# <span class="matn">والنِّيَّةُ سنة</span> عندنا.

PageV01P003
"""


def _book_remote(tmp_path, monkeypatch):
    import hashlib
    import json

    remote = tmp_path / "remote"
    (remote / "sources" / "test").mkdir(parents=True)
    (remote / "sources" / "test" / "Test.Book-ara1").write_text(BOOK, encoding="utf-8")
    body = BOOK.encode("utf-8")
    (remote / "sources" / "sources.json").write_text(json.dumps({"release": "v1", "works": {"test": {
        "version": "Test.Book-ara1", "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
        "title": "كتاب تجربة", "volumes": "1", "openiti": "", "release": "v1"}}}), encoding="utf-8")
    monkeypatch.setenv("FIQHBOARD_DATA_URL", remote.as_uri() + "/")
    return remote


def test_books_are_downloaded_checked_paged_and_searched(tmp_path, monkeypatch):
    from fiqhboard.core import books

    remote = _book_remote(tmp_path, monkeypatch)
    entries = books.catalog()
    entry = entries["test"]
    assert not books.downloaded(entry)
    seen = []
    books.download(entry, lambda done, total: seen.append(done))
    assert books.downloaded(entry) and seen[-1] == len(BOOK.encode("utf-8"))
    book = books.open_book(entry)
    assert [book.label(i) for i in range(len(book.pages))] == ["1/1", "1/2", "1/3"]
    assert [(h.level, h.title, h.page) for h in book.toc] == [(1, "كتاب الطهارة", 0), (2, "باب الوضوء", 1)]
    assert book.page_blocks(0) == [("heading", "كتاب الطهارة"),
                                   ("para", "الطهارة شرط للصلاة والماء طهور في نفسه مطهر لغيره.")]
    assert book.page_text(1).endswith("غسل الوجه واليدين")            # the bars of an inline break are gone
    assert book.page_text(2).startswith("ومسح الرأس") and "<span" not in book.page_text(2)
    assert [h.title for h in book.chapter_of(2)] == ["كتاب الطهارة", "باب الوضوء"]
    assert books.open_book(entry).pages == book.pages                  # the second time, from the index
    # harakat, alef forms and spacing do not matter; a passage may run over onto the next page
    assert book.search("النية سنة")[0][0] == 2
    page, start, end = book.locate("غسل الوجه واليدين … ومسح الرأس", near=1)
    assert page == 1 and book.page_text(1)[start:end] == "غسل الوجه واليدين"
    assert book.locate("واليدين ومسح الرأس")[0] == 1
    assert book.locate("لا يوجد هذا") is None
    # a text that does not match its checksum is refused, and nothing is kept
    books.remove(entry)
    (remote / "sources" / "test" / "Test.Book-ara1").write_text(BOOK + "x", encoding="utf-8")
    with pytest.raises(OSError):
        books.download(entry)
    assert not books.downloaded(entry)


def test_book_command_line(tmp_path, monkeypatch, capsys):
    _book_remote(tmp_path, monkeypatch)
    assert cli.main(["book"]) == 0 and "test" in capsys.readouterr().out
    assert cli.main(["book", "test", "2"]) == 0 and "غسل الوجه" in capsys.readouterr().out
    assert cli.main(["book", "test", "--toc"]) == 0 and "باب الوضوء" in capsys.readouterr().out
    assert cli.main(["book", "test", "--search", "النية"]) == 0 and "1/3" in capsys.readouterr().out
    assert cli.main(["book", "test", "9"]) == 1


def test_reading_and_comparing_commands(tmp_path, capsys):
    import datetime

    assert cli.main(["tree", "--json"]) == 0
    books = json.loads(capsys.readouterr().out)
    assert books and sum(len(b["topics"]) for b in books) == len(load().topics)
    assert cli.main(["topics", "--book", "purity", "--differ", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert rows and all(q["agreement"] == "differ" for t in rows for q in t["questions"])
    assert cli.main(["q", "wudu.obligatory/niyya", "--school", "hanafi", "--json"]) == 0
    one = json.loads(capsys.readouterr().out)
    assert one["id"] == "niyya" and list(one["positions"]) == ["hanafi"]
    assert cli.main(["q", "niyya"]) == 2                       # in three topics: the command asks which
    assert "fqb q wudu.obligatory/niyya" in capsys.readouterr().err
    assert cli.main(["today", "--date", "2026-12-25", "--json"]) == 0
    day = json.loads(capsys.readouterr().out)
    picked = stats.question_of_the_day(load(), datetime.date(2026, 12, 25))
    assert (day["topic"], day["id"]) == (picked[0].id, picked[1].id)
    assert cli.main(["random", "--seed", "7", "--differ", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["agreement"] == "differ"
    assert cli.main(["compare", "hanafi", "shafii", "--json"]) == 0
    c = json.loads(capsys.readouterr().out)
    assert c["same"] + c["differ"] == c["questions"] == len(c["rows"]) + c["same"]
    assert cli.main(["compare", "hanafi", "hanafi"]) == 2
    assert cli.main(["alone", "hanbali", "--json"]) == 0
    alone = json.loads(capsys.readouterr().out)
    assert len(alone) == stats.alone(load())["hanbali"]
    assert cli.main(["school", "maliki", "--json"]) == 0
    assert set(json.loads(capsys.readouterr().out)["agrees_with"]) == {"hanafi", "shafii", "hanbali"}
    assert cli.main(["evidence", "quran:5:6", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["cited_by"]
    assert cli.main(["figure", "salat.times", "-o", str(tmp_path / "t.svg")]) == 0
    assert (tmp_path / "t.svg").read_text(encoding="utf-8").startswith("<svg")
    assert cli.main(["export", "salat.times", "-f", "csv", "-o", str(tmp_path / "t.csv")]) == 0
    text = (tmp_path / "t.csv").read_text(encoding="utf-8-sig")
    assert text.startswith("topic,question") and text.count("\n") == 1 + 4 * len(load().topic("salat.times").questions)
    capsys.readouterr()
    assert cli.main(["info", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["totals"]["topics"] == len(load().topics)


def test_help_completion_and_colour(capsys, monkeypatch):
    with pytest.raises(SystemExit):
        cli.main(["help", "compare"])
    out = capsys.readouterr().out
    assert "examples:" in out and "fqb compare hanafi shafii" in out.replace("fiqhboard compare", "fqb compare")
    assert cli.main(["__complete"]) == 0
    assert "compare" in capsys.readouterr().out.split()
    assert cli.main(["__complete", "topic", "wudu.obligatory"]) == 0
    assert "niyya" in capsys.readouterr().out.split()
    assert cli.main(["completion", "bash"]) == 0
    assert "complete -F _fqb_complete fqb" in capsys.readouterr().out
    ref = cli.reference()
    assert [r["name"] for r in ref] == list(cli.COMMANDS_DOC) and all(r["examples"] for r in ref)
    assert set(cli.COMMANDS_DOC) <= set(cli.COMMANDS)
    monkeypatch.delenv("NO_COLOR", raising=False)
    assert cli.main(["--color", "always", "alone", "maliki"]) == 0
    assert "\033[" in capsys.readouterr().out
    assert cli.main(["alone", "maliki", "--no-color"]) == 0
    assert "\033[" not in capsys.readouterr().out


def test_detailed_settings_reset_export_import(tmp_path):
    """Preferences as isnady's: every new setting is checked, groups reset together, and a settings file carries
    them to another computer — without the ones tied to this one."""
    from fiqhboard import cli, config

    config.set("colors.light.lapis", "#1d4777")
    assert config.get("colors.light.lapis") == "#1D4777"
    for key, bad in (("colors.dark.gold", "gold"), ("ui.size", 40), ("view.theme_dark", "light"),
                     ("reading.book_line", 90), ("view.answer_palette", "rainbow"), ("window.maximized", "maybe")):
        with pytest.raises(config.ConfigError):
            config.set(key, bad)
    config.set("view.theme", "olive")
    config.set("arabic.family", "Scheherazade New")
    config.set("window.maximized", "yes")
    config.set("data.folder", "")
    config.set("window.geometry", "AAAA")
    out = tmp_path / "mine.json"
    assert config.export_settings(out) == 4                      # lapis, theme, arabic face, maximized
    assert "window.geometry" not in out.read_text(encoding="utf-8")
    assert config.reset("appearance")
    assert config.get("view.theme") == "system" and config.get("colors.light.lapis") == ""
    assert config.get("window.maximized") is True                # not an appearance setting
    assert config.import_settings(out)
    assert config.get("view.theme") == "olive" and config.get("arabic.family") == "Scheherazade New"
    bad = tmp_path / "bad.json"
    bad.write_text('{"fiqhboard-settings": 1, "settings": {"view.theme": "olive", "ui.size": 99}}', encoding="utf-8")
    config.set("view.theme", "paper")
    with pytest.raises(config.ConfigError):
        config.import_settings(bad)
    assert config.get("view.theme") == "paper"                   # one wrong value: nothing changed
    assert cli.main(["config", "--reset", "all"]) == 0
    assert config.get("view.theme") == "system" and config.get("window.maximized") is False
    assert cli.main(["config", "--reset", "nothing-like-this"]) == 2


def test_dark_theme_list_matches_the_gui():
    pytest.importorskip("PySide6")
    from fiqhboard import config
    from fiqhboard.gui import theme

    assert set(theme.DARK_THEMES) == set(config.DARK_THEMES)
    assert set(theme.THEMES) == set(config.THEMES[1:])
