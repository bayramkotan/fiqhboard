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
    q["positions"]["shafii"]["status"] = "reviewed"         # rule 4: reviewed without a page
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
    assert md.startswith("# Mestler üzerine mesh") and "| Mezhep |" in md
    page = export.page_html(data, topic, "ar", "part")
    assert "dir='rtl'" in page and page.count("<h2>") == 1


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
