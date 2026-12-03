# Changelog

Every release of fiqhboard, newest first. The same version number is published on PyPI, npm and GitHub.

## [Unreleased]

The interface, on pilot data.

- **The matrix**: one row per question that every school can answer, the four schools in the columns. Each cell shows the school's answer (each answer in its own colour), its own term in transliteration and Arabic, the basis it rests on — named as the school names its relied-upon view (*al-muftā bihi*, *al-mashhūr*, *al-aṣaḥḥ*, *al-madhhab*) — a mark when the school holds other views, and a *draft* mark. *Show: All · Four agree · Differ*.
- **The evidence drawer**: click a row for each school's note, other views and source, the verses and hadith in Arabic with a translation, and the terms the row uses.
- **The glossary** and **the sources** pages; a topic tree in the sidebar.
- **Content in English, Turkish and Arabic** (right to left, in the bundled Amiri typeface), switched with one click or from View → Content language.
- **Seven themes** (Lapis, Lapis Night, Paper, Slate, Emerald, Midnight, High Contrast) or follow the system; text size with Ctrl + / Ctrl − / Ctrl 0. Settings are kept in `settings.json` in the data folder (`FIQHBOARD_DATA_DIR` to move it).
- **Pilot data**: two topics — the obligatory acts of wudu and what nullifies it, 14 questions — every position a draft whose volume and page are still to be checked. The loader refuses a position that is not a draft without a page, and any term, basis, work or evidence that does not exist.
- **A start page**: the totals, the topics as cards with their share of agreement, a 4 × 4 grid of how often two schools give the same answer, and which school stands alone how often (`fqb stats` prints the same).
- **The window laid out as isnady's**: a search field across the top; in the sidebar back and forward (Alt+← / Alt+→), the pages (Home, Compare, Glossary, Sources, Saved), the topic tree, and the interface and content languages.
- **The interface in English, Turkish and Arabic** (isnady's i18n: the English text is the key, one catalog per language; Arabic turns the whole window right to left); `view.ui_language` (default: the computer's language), separate from `content.language`. `tools/i18n.py extract|check`; the release checks that both languages are complete.
- **Compare two schools**: any pair; the other two fade and *same answer / different* is about the pair.
- **Search** across questions, topics, terms (with each school's sense), evidence and works, folded as isnady folds text (`core/normalize.py`, the same file): Arabic diacritics and letter forms, Latin case and accents ignored. `fqb search`.
- **Saved questions** with notes: the star on a row, Ctrl+D, the Saved page; `bookmarks.json` in the data folder; `fqb bookmark list|add|remove|note`.
- **Export** a topic or a question as PDF (through Qt, as isnady does, so Arabic is joined and right to left), Markdown or HTML: the Export button, File → Export, `fqb export`.
- **The drawer**: Copy (the row with its sources as text), Save, each hadith one click from isnady.net, each term a link to the glossary. ↑ ↓ move between rows, Esc closes.
- **The sources page** lists, under each work, every row that cites it.
- **Two more topics** (pilot, every position a draft): the obligatory acts of ghusl, and wiping over leather socks; four more hadith, two more terms (ghusl, khuff). 4 topics, 23 questions.
- **Tests**: `tests/test_core.py` (the validator and its rules, the comparison, search, bookmarks, export, the catalogs, the command line) and `tests/test_gui.py` (the window offscreen); the release runs the core's tests.
- Keyboard shortcuts (F1), a link to isnady in Help, page titles in Amiri.
- **The data format (format 1) and its validator.** The data is a folder: `catalog.json`, `works.json`, `evidence.json`, `terms/general.json`, one term dictionary per school (`terms/hanafi.json` … `terms/hanbali.json`, each term with the school's own definition), and one file per topic under `topics/`. `fqb validate [FOLDER]` checks it — a position's answer must be one of the question's answers, its term must be in its own school's dictionary, its basis must not be another school's, every position names a source and a reviewed one gives the page, every work and piece of evidence exists, no unknown key; warnings for a row not phrased as a question and for a note that mentions ijmāʿ. The window and the command line refuse data that fails (the window says why instead of crashing). The release workflow validates the bundled data.
- **Positions take a list of sources** and their other views (`other_views`) name their own; terms have a kind (taklīfī ruling, waḍʿī ruling, concept, method).
- **The glossary shows each school's own sense of a term** under its general definition, and the evidence drawer does the same for the terms of a row; `fqb term` prints them too.
- **Ordered answers**: a question whose answers form a scale (how much of the head is wiped) is shaded in one hue, light to deep.
- **The command line**, from the same core and without Qt: `fqb topics`, `fqb topic TOPIC [QUESTION] [--agree|--differ]`, `fqb term [WORD]`, `fqb sources`, `fqb config [KEY [VALUE]]`; `--lang en|tr|ar` and `--json` on every data command.
- A drawn application icon (a lapis tile, فقه in gold).
- The README rewritten with screenshots for GitHub, PyPI and npm; `js/README.md` is made from it by `tools/sync_readme.py`, and the release checks that the two agree. `tools/make_screenshots.py` makes the pictures from the real window; `tools/bump_version.py` sets the version everywhere at once.

## [0.0.1] — 2026-10-19

The first release: it reserves the name.

- The `fiqhboard` package with the commands `fiqhboard` and `fqb` (no arguments: the window; with arguments: the command line) and `fiqhboard-gui` (the window, without a console on Windows).
- A welcome window that says what fiqhboard is and what comes next.
- `fqb -V` / `--version` / `version`, and `fqb -h`.
- The README: why fiqhboard, how a comparison is built (one question per row, each school in its own terms, nothing without a source), and the roadmap.
- The npm package `fiqhboard` 0.0.1, a placeholder that reserves the name.
