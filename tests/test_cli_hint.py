"""The desktop's status-bar chip (gui/cli_hint.py): for every kind of page the command it shows is one fqb takes,
and run on the bundled data it prints that page without an error."""
import os
import shlex
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from fiqhboard import cli  # noqa: E402
from fiqhboard.core import data as core_data  # noqa: E402
from fiqhboard.gui.cli_hint import command_for  # noqa: E402


def _states():
    data = core_data.load()
    tp = data.topics[0]
    q = tp.questions[0]
    d = data.diagrams[0]
    topic_page = SimpleNamespace(pair=None, filter="all")
    yield ("home",), {}
    yield ("topic", tp.id, ""), {"topics": topic_page}
    yield ("topic", tp.id, ""), {"topics": SimpleNamespace(pair=None, filter="differ")}
    yield ("topic", tp.id, ""), {"topics": SimpleNamespace(pair=("hanafi", "shafii"), filter="agree")}
    yield ("topic", tp.id, q.id), {"topics": SimpleNamespace(pair=("maliki", "hanbali"), filter="all")}
    yield ("glossary", "wajib"), {}
    yield ("search", "mest khuff"), {}
    yield ("bookmarks",), {}
    yield ("sources",), {}
    yield ("diagrams",), {"diagrams": SimpleNamespace(diagram=d, school="hanafi")}
    yield ("schools",), {"schools": SimpleNamespace(section="usul")}
    yield ("scholars",), {"scholars": SimpleNamespace(selected="malik")}
    yield ("books", "hidaya", 1, 16, ""), {"books": SimpleNamespace(book=SimpleNamespace(id="hidaya", pages=[(1, 16, 0, 9)]), index=0)}


def test_every_page_gives_a_command_fqb_takes(capsys):
    parser = cli.build_parser()
    seen = set()
    for state, pages in _states():
        cmd = command_for(state, pages)
        assert cmd.startswith("fqb "), cmd
        parser.parse_args(shlex.split(cmd)[1:])        # argparse exits on anything fqb would not take
        seen.add(cmd.split()[1])
    assert {"today", "topic", "compare", "term", "search", "bookmark", "sources", "diagram", "schools", "scholar", "book"} <= seen


def test_the_commands_run_on_the_bundled_data(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    for state, pages in _states():
        cmd = command_for(state, pages)
        if cmd.startswith(("fqb book ", "fqb bookmark")):       # the book is downloaded; the saved list is the user's
            continue
        assert cli.main(shlex.split(cmd)[1:]) in (0, None), cmd
        capsys.readouterr()


def test_command_line_page_runs_reading_commands_only():
    from fiqhboard.gui.cli_page import ansi_html, run, runnable
    assert runnable("fqb topic wudu.obligatory", "read") and runnable("fqb scholar malik", "books")
    assert not runnable("fqb book hidaya 1/16", "books") and not runnable("fqb export salat.times -f csv -o t.csv", "yours")
    assert not runnable("fqb bookmark add wudu.obligatory niyya", "yours")
    html = run("fqb scholar prophet", "en")
    assert "those who learned from him" in html and "learned from:" not in html      # the Prophet ﷺ had no teacher
    assert 'style="color:#' in ansi_html("\x1b[38;5;179mgold\x1b[0m plain")
