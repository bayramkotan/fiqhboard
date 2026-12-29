<!-- generated from README.md by tools/sync_crate.py — edit README.md, not this file -->
<p align="center">
  <img src="https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/icon.png" width="96" alt="fiqhboard">
</p>

<h1 align="center">fiqhboard &nbsp;<sub>الفقه المقارن</sub></h1>

<p align="center">
  <strong>Comparative fiqh of the four Sunni schools</strong><br>
  <sub>Hanafi, Maliki, Shafi'i and Hanbali side by side — every position in its school's own words, with its source and its evidence</sub>
</p>

<p align="center">
  <a href="https://pypi.org/project/fiqhboard/">
    <img src="https://img.shields.io/badge/PyPI-v0.0.21-1D4777?style=for-the-badge&logo=pypi&logoColor=white" alt="PyPI">
  </a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-A47E24?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS%20(pip)-5B6878?style=for-the-badge" alt="Platform">
  <a href="https://www.npmjs.com/package/fiqhboard">
    <img src="https://img.shields.io/badge/npm-v0.0.21-14304F?style=for-the-badge&logo=npm" alt="npm">
  </a>
  <a href="https://crates.io/crates/fiqhboard">
    <img src="https://img.shields.io/badge/crates.io-v0.0.21-2E6B4F?style=for-the-badge&logo=rust" alt="crates.io">
  </a>
  <img src="https://img.shields.io/badge/License-MIT-D6B25E?style=for-the-badge" alt="License">
</p>

<p align="center">
  <a href="https://fiqhboard.com"><b>fiqhboard.com</b></a> — compare online, nothing to install
</p>

<p align="center">
  <a href="#-why-fiqhboard">Why</a> •
  <a href="#%EF%B8%8F-the-window">The window</a> •
  <a href="#-how-a-row-is-built">How a row is built</a> •
  <a href="#-install">Install</a> •
  <a href="#%EF%B8%8F-command-line">Command line</a> •
  <a href="#-roadmap">Roadmap</a> •
  <a href="#-license">License</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/matrix-light.png" alt="The obligatory acts of wudu: one question per row, the four schools in the columns, the evidence drawer on the right">
</p>

> **Pre-alpha (0.0.21).** The window works end to end — a start page with the comparison in numbers, the matrix with its evidence drawer, comparing two schools, decision diagrams, search, saved questions with notes, export to PDF, PNG and Markdown, the four schools and their sources of law, the scholars and their chains of learning drawn four ways, the glossary and the sources; Preferences; the interface in fifteen languages and the content in English, Turkish and Arabic; the data downloaded from fiqhboard-data and kept up to date, as in isnady; the books themselves to read page by page; a command line of thirty-one commands, with colour, JSON and Tab completion; portable applications for Windows and Linux (on macOS, from PyPI) — on **pilot data**: ninety-eight topics across seventeen sections of the books, with drawings at the head of seven of them (wuḍūʾ, the postures of the prayer, tayammum, the prayer times and the shadow, the funeral prayer, the thresholds of zakat, the days of the Hajj) — purity, the prayer, zakat, fasting and iʿtikāf, the Hajj, the sacrifice, oaths and vows, food and hunting, sales, marriage, divorce, inheritance, crimes, the fixed punishments, judgement, war and peace, and the freeing of slaves; each cell gives the volume and page of its edition and quotes the passage — all 1436 positions checked against the text, the diagrams still drafts; more chapters of the books follow, and reach every copy through the data download. For learning, not fatwa.

---


> **About this crate.** `cargo add fiqhboard` gives Rust the fiqhboard data — the four schools, every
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

## 💡 Why fiqhboard

Comparing the four schools usually means reading four books, each in its own vocabulary. fiqhboard puts them in one table — without flattening them into one vocabulary:

- **One question per row.** A row does not ask "is it fard?"; it asks something every school can answer, such as *"Is wudu valid without an intention?"* The colours and the agree / differ filter come from that answer.
- **Each school in its own terms.** The Hanafi *wājib* is not the Shafi'i *wājib*; a Hanbali *sharṭ* is not a *farḍ*. Every cell shows the school's own term, in Arabic and in transliteration, and no term is mapped onto another school's.
- **The relied-upon view, and the others.** A cell shows the school's relied-upon position, named the way the school names it — *al-muftā bihi*, *al-mashhūr*, *al-aṣaḥḥ*, *al-madhhab* — and marks the other views held within the school.
- **Nothing without a source.** Every position names the book, volume and page it comes from; every piece of evidence — verse, hadith, principle — is cited.
- **Agreement of the four is not ijmāʿ.** When the four schools agree, fiqhboard says *the four agree*. Ijmāʿ is shown only where a source claims it, attributed to that source.
- **For learning, not fatwa.** For your own situation, ask a qualified scholar.

## 🖥️ The window

<p align="center">
  <img src="https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/home.png" alt="The start page: the topics as cards, how often two schools give the same answer, which school stands alone">
</p>

| | |
|---|---|
| ![Comparing two schools](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/matrix-compare.png) | ![The same matrix in Arabic, right to left](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/matrix-arabic.png) |
| **Compare two schools.** Choose a pair — Maliki ↔ Hanbali here — and the other two fade; *same answer / different* is then about the pair. A scale (how much of the sock is wiped) is shaded light to deep. | **Arabic, right to left.** The interface and the content each in English, Turkish or Arabic; in Arabic the whole window turns right to left, set in Amiri. |
| ![Turkish, Paper theme](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/matrix-turkish.png) | ![Lapis Night](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/matrix-dark.png) |
| **Turkish, Paper theme.** Seven themes — Lapis, Lapis Night, Paper, Slate, Emerald, Midnight, High Contrast — or follow the system. | **Lapis Night.** Each answer has its own colour, so the eye sees who stands with whom; the words are always written too. |
| ![Search](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/search.png) | ![Saved questions](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/saved.png) |
| ![The prostration of forgetfulness, school by school](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/diagram.png) | ![The diagram in Arabic, right to left](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/diagram-arabic.png) |
| **Decision diagrams.** The prostration of forgetfulness as four trees, one per school, each asking in its own terms; the rulings coloured by what they ask for — before or after the salam, make it up, pray again. | **The same, in Arabic**: the trees grow from the right. Ctrl + wheel zooms, *Fit* shows the whole. |
| ![The four schools: the imams and their years](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/schools.png) | ![The sources of law, in Turkish](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/usul-turkish.png) |
| **The four schools.** Each imam with his full name, his city and years, the students who carried the school on and where it is followed today — the four on one line of hijri years. | **The sources of law**, school by school: *yes · in part · no*, and a note where a school qualifies its use. In Turkish here, Emerald theme. |
| ![The books: al-Hidāya at the page a position cites, the passage marked](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/books.png) | ![Sources](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/sources.png) |
| ![The prayer: standing and recitation](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/matrix-prayer.png) | ![Preferences](https://raw.githubusercontent.com/bayramkotan/fiqhboard/main/assets/screenshots/preferences.png) |
| **The prayer.** Whether al-Fātiḥa is a pillar, whether the follower recites it, the basmala, raising the hands, where they are held, āmīn — each school in its own terms. | **Preferences** (<kbd>Ctrl</kbd> <kbd>,</kbd>): the themes as pictures, the text and the Arabic sized apart, the languages, what the window opens on, the data folder. |
| **Search** everything at once: questions, topics, terms, evidence, books. Arabic diacritics and letter forms are ignored (النية finds النِّيَّة), and so are case and accents (wajib finds wājib). | **Saved questions** with your own notes: the star on a row, or <kbd>Ctrl</kbd> <kbd>D</kbd>. |

- **The start page** — the topics as cards with their share of agreement, the totals, a 4 × 4 grid of how often two schools give the same answer, and which school stands alone how often.
- **The matrix** — one row per question, the four schools in the columns; *Show: All · Four agree · Differ*; *Compare:* all four or any two. <kbd>↑</kbd> <kbd>↓</kbd> move between rows, <kbd>Esc</kbd> closes one.
- **The evidence drawer** — each school's answer, its own term, its basis, its note, its other views and its source; the verses and hadith in Arabic with a translation, each hadith one click from [isnady.net](https://isnady.net) with its chains and narrators; the terms of the row, each with what it means in each school. **Copy** puts the whole row on the clipboard with its sources.
- **Decision diagrams** — one tree per school, the answers on the branches, the rulings coloured by what they ask for; for learning how each school reasons, never a fatwa. **Export…** draws the whole tree as PNG or PDF.
- **The four schools** — the imams, a timeline, and the sources of law each school builds on, from the Qur'an to sadd al-dharāʾiʿ.
- **Export** a topic or a question as PDF (Arabic joined and right to left, as on the screen), PNG, Markdown or HTML — each with the list of its sources.
- **Terms explained where they are read** — hover over a school's term in a cell for its definition and what it means in that school.
- **The glossary** — rulings, concepts, method and ranks (qiyās, istiḥsān, maṣlaḥa, ʿurf, istiṣḥāb, the schools' names for their relied-upon views…): each term's root, its general definition, its sense in each school, and the terms related to it. **The sources** — the works by school, with the author's death year, and every row that cites each work, one click away.
- **The books** — the works themselves, as their editions print them: al-Qudūrī, al-Hidāya, Radd al-Muḥtār, Khalīl, al-Dardīr, al-Nawawī, al-Haytamī, Ibn Qudāma, al-Buhūtī, Ibn Rushd and al-Dhahabī's Siyar. Read a book by its chapters, volumes and pages, search inside it (harakat and letter forms ignored), or press **Open in the book** under a quoted passage to land on its page with the passage marked. A book is downloaded from fiqhboard-data the first time it is opened, checked against its SHA-256, and kept; the same reader is on [fiqhboard.com](https://fiqhboard.com/book.html).
- **Open Islamic Repo** — every work carries its permanent id in the [Open Islamic Repo](https://openislamicrepo.com) (`oir-000053` for al-Qudūrī's *al-Mukhtaṣar*) and a link to its page there: on the Sources and Books pages, under each source in the evidence drawer, in exports, in `fqb sources`, `fqb question` and `fqb book`, and as `oir` and `oir_url` in works.json.
- **Back and forward** through everything visited (<kbd>Alt</kbd> <kbd>←</kbd> / <kbd>Alt</kbd> <kbd>→</kbd>), search with <kbd>Ctrl</kbd> <kbd>K</kbd>, the pages with <kbd>Ctrl</kbd> <kbd>1</kbd>–<kbd>7</kbd>, Preferences with <kbd>Ctrl</kbd> <kbd>,</kbd>, all shortcuts with <kbd>F1</kbd>. **Help → Check for updates** asks PyPI and npm and updates each copy where it is; **Help → Check the installation** shows every copy of fiqhboard on the computer (as `fqb doctor`).

## 🧩 How a row is built

```text
topic        Purity › Wudu › The obligatory acts of wudu
question     Is wudu valid without an intention?
answers      valid · invalid
             ┌───────────────┬───────────────┬───────────────┬───────────────┐
             │ Hanafi        │ Maliki        │ Shafi'i       │ Hanbali       │
             ├───────────────┼───────────────┼───────────────┼───────────────┤
answer       │ valid         │ invalid       │ invalid       │ invalid       │
own term     │ sunna  سنة    │ farḍ  فرض     │ farḍ  فرض     │ sharṭ  شرط    │
basis        │ al-muftā bihi │ al-mashhūr    │ al-aṣaḥḥ      │ al-madhhab    │
source       │ al-Qudūrī     │ Khalīl        │ al-Nawawī     │ al-Buhūtī     │
             └───────────────┴───────────────┴───────────────┴───────────────┘
evidence     al-Bukhari 1  ·  Qur'an 5:6
```

### The data, and its validator

The data is a folder of JSON files — the shape the `fiqhboard-data` repository will have:

```text
catalog.json                    format, status, the four schools, the bases, the list of topics
works.json                      the books positions are taken from (author, death year)
evidence.json                   verses, hadith, reports, principles — in Arabic, with a translation
terms/general.json              every term: transliteration, Arabic, kind, a general definition
terms/hanafi.json … hanbali.json  the terms each school uses, each with that school's own definition
topics/taharah/wudu.obligatory.json   a topic: its questions and the four positions of each
diagrams/sahw.json              a decision diagram: one tree per school
```

`fqb validate` checks a folder before anything reads it, and the window and the command line do not load data that fails. It refuses a position whose answer is not one of the question's answers, a term that is not in **its own school's** dictionary, another school's basis, a position without a source, a *reviewed* position without a page, an unknown work or piece of evidence, a misspelt key. It warns when a row is not phrased as a question, and when a note mentions ijmāʿ — which fiqhboard gives only attributed to the source that claims it.

```text
$ fqb validate
  5 topics, 28 questions, 112 positions, 29 terms, 11 works, 14 pieces of evidence, 1 diagram
  0 error(s), 0 warning(s): the data loads
```

A question whose answers form a scale (*any part · a quarter · the whole head*) is marked `ordered` and shaded in one hue, light to deep; other answers each get their own colour. Hadith evidence uses the same references as [isnady](https://github.com/bayramkotan/isnady).

## 📦 Install

```bash
pip install fiqhboard
fqb
```

On Linux distributions that protect the system Python (Arch, CachyOS, Debian, Ubuntu), use `pipx install fiqhboard`, a virtual environment, or add `--break-system-packages`. `fqb update` brings every installed copy up to date where it is; `fqb doctor` lists them.

**Portable applications** — nothing to install — are on the [latest release](https://github.com/bayramkotan/fiqhboard/releases/latest): `fiqhboard-…-windows.zip` (unzip it and run `fiqhboard\fiqhboard.exe`: it starts at once), `fiqhboard-…-windows-portable.exe` (the same as one file, which unpacks itself at every start and so opens more slowly) and `fiqhboard-…-linux-x86_64.AppImage`; on macOS, `pip install fiqhboard`. A folder named `fiqhboard-portable` beside the file keeps the settings and saved questions there.

**Rust** — the same data as a crate, and the `fiqhboard-rs` command:

```bash
cargo install fiqhboard          # fiqhboard-rs topics · topic wudu.obligatory niyya · search النية · stats · schools
cargo add fiqhboard              # fiqhboard::Data::bundled() in your own program
```

`fiqhboard-rs` reads what `fqb` reads (`--lang en|tr|ar`, `--json`, `--data FOLDER`); the data is compiled in and checked by fiqhboard's validator before every release.

## ⌨️ Command line

The window shows the way too: a strip above every page gives the `fqb` command that prints what the page shows (a click copies it), and the **Command line** page lists every command with its examples and runs the reading ones in a terminal inside the window.

<!-- cli:start -->

Everything the window shows, the command line shows too — from the same core, without loading Qt, so it runs over SSH, in scripts and in a terminal on a phone. `fqb` is the short name, `fiqhboard` the long one; without a command the window opens (`fiqhboard-gui`: the window without a console on Windows). **31 commands**, each with `--help` and examples (`fqb help COMMAND`).

```text
$ fqb topic wudu.obligatory --differ
Purity › Wudu
The obligatory acts of wuḍūʾ, the basmala, and washing the hands on waking
══════════════════════════════════════════════════════════════════════════
Which acts, left out, leave the wuḍūʾ invalid? The verse names four limbs; the schools differ on
what else belongs to wuḍūʾ and in what words — and the Hanbalis alone make the basmala, and washing
the hands on waking from a night's sleep, obligatory.

≠ niyya  Is wudu valid without an intention?
  Hanafi   valid    sunna سنة  al-muftā bihi
  Maliki   invalid  farḍ فرض   al-mashhūr
  Shafi'i  invalid  farḍ فرض   al-aṣaḥḥ
  Hanbali  invalid  sharṭ شرط  al-madhhab

≠ tartib  Is wudu valid if the limbs are washed out of order?
  Hanafi   valid    sunna سنة  al-muftā bihi
  Maliki   valid    sunna سنة  al-mashhūr
  Shafi'i  invalid  farḍ فرض   al-aṣaḥḥ
  Hanbali  invalid  farḍ فرض   al-madhhab
…
```

### At a glance

| Command | What it does |
|---|---|
| `fqb topics` | The topics and their questions |
| `fqb tree` | The books, their topics and how often the four agree |
| `fqb topic` | A topic as a table, or one of its questions in full |
| `fqb question` · `fqb q` | One question in full, found by its id alone |
| `fqb today` | The question of the day |
| `fqb random` | A question picked at random |
| `fqb compare` | Where two schools part, question by question |
| `fqb alone` | The questions on which one school stands alone |
| `fqb stats` | How often two schools agree, who stands alone, each topic |
| `fqb school` | One school: its imam, its works, whom it agrees with |
| `fqb schools` | The four schools and the sources of law each builds on |
| `fqb term` · `fqb glossary` | The glossary: each term, and what it means in each school |
| `fqb evidence` | The verses and hadith, and the questions that cite them |
| `fqb search` | Search questions, topics, terms, evidence and works |
| `fqb diagram` | Decision diagrams, one tree per school |
| `fqb figure` | The drawings at the head of a topic |
| `fqb sources` | The works the positions are quoted from |
| `fqb book` · `fqb books` | The books themselves: read a page, the contents, search one |
| `fqb scholar` | The scholars: who learned from whom, who met whom |
| `fqb bookmark` | Saved questions: list, add, remove, note, folder, export, import |
| `fqb export` | A topic or a question as Markdown, HTML, PDF, PNG, CSV or JSON |
| `fqb config` | Show or change a setting |
| `fqb info` | This copy: version, data, counts, folders |
| `fqb data` | The data from fiqhboard-data: where it is, update it now |
| `fqb validate` | Check a data folder |
| `fqb db` | The data as one SQLite file with a full-text index |
| `fqb shortcut` | fiqhboard on the desktop and in the applications menu |
| `fqb doctor` | Every installed copy, and what is out of date |
| `fqb update` | Update every copy where it is installed |
| `fqb completion` | Tab completion for bash, zsh, fish or PowerShell |
| `fqb help` | Help on one command |

### Read the comparison

**`fqb topics`** — Every topic with its questions; = marks a row where the four schools agree, ≠ one where they differ.

```text
fqb topics                 # every topic, book by book
fqb topics --book prayer   # only the topics of one book (any part of its name)
fqb topics --differ        # only the questions on which the schools differ
```
<details><summary>options</summary>

`fqb topics [--book WORDS] [--agree] [--differ] [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--book WORDS` | only the topics of this book (any part of its name) |
| `--agree` | only where the four schools agree |
| `--differ` | only where they differ |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb tree`** — The catalogue as a tree: each book, its topics, their questions, and a bar of how often the four schools give the same answer.

```text
fqb tree                 # the whole catalogue
fqb tree --book purity   # one book
```
<details><summary>options</summary>

`fqb tree [--book WORDS] [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--book WORDS` | only this book (any part of its name) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb topic`** — A topic as a table — one question per row, the four schools in the columns, each with its answer, its own term and the basis it rests on. With a question: that row in full, with each school's note, its other views, its source (volume and page) and the passage quoted from it, and the verses and hadith.

```text
fqb topic wudu.obligatory                   # the obligatory acts of wudu as a table
fqb topic wudu.obligatory --differ          # only the rows where they differ
fqb topic wudu.obligatory niyya             # one question in full, with the quoted passages
fqb topic wudu.obligatory niyya --lang tr   # the same in Turkish
```
<details><summary>options</summary>

`fqb topic [--agree] [--differ] [--school {hanafi,maliki,shafii,hanbali}] [--lang {en,tr,ar}] [--json] topic [question]`

| Option | Meaning |
|---|---|
| `topic` | topic id, e.g. wudu.obligatory (see: fqb topics) |
| `question` | question id, e.g. niyya |
| `--agree` | only where the four schools agree |
| `--differ` | only where they differ |
| `--school {hanafi,maliki,shafii,hanbali}` | only this school (repeatable) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb question`** (also `fqb q`) — The same as `fqb topic TOPIC QUESTION`, without having to know the topic: give the question's id, or TOPIC/QUESTION. --school shows only some schools.

```text
fqb q niyya                                                # the question niyya, wherever it is
fqb q khuff.wiping/part --school maliki --school hanbali   # two schools only
```
<details><summary>options</summary>

`fqb question [--school {hanafi,maliki,shafii,hanbali}] [--lang {en,tr,ar}] [--json] question`

| Option | Meaning |
|---|---|
| `question` | the question's id (niyya), or TOPIC/QUESTION |
| `--school {hanafi,maliki,shafii,hanbali}` | only this school (repeatable) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb today`** — One question a day, the same all day and the same as on the start page, the phone and fiqhboard.com; the next day another, walking through every question.

```text
fqb today                     # today's question, in full
fqb today --date 2027-01-01   # the question of another day
```
<details><summary>options</summary>

`fqb today [--date YYYY-MM-DD] [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--date YYYY-MM-DD` | another day's question |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb random`** — A question picked at random, in full — from every topic, from some, or only among those where the schools differ.

```text
fqb random                                # any question
fqb random --differ --topic salat.times   # a difference about prayer times
```
<details><summary>options</summary>

`fqb random [--topic TOPIC] [--agree] [--differ] [--seed SEED] [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--topic TOPIC` | only this topic (repeatable) |
| `--agree` | only where the four schools agree |
| `--differ` | only where they differ |
| `--seed SEED` | the same pick every time with the same number |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

### Compare the schools

**`fqb compare`** — Every question on which two schools give different answers, each side's answer and term next to the other, and in how many of the questions they agree. --same lists where they agree instead.

```text
fqb compare hanafi shafii                        # every question on which the Hanafis and the Shafi'is differ
fqb compare maliki hanbali --topic salat.times   # within one topic
fqb compare hanafi maliki --same                 # where they give the same answer
```
<details><summary>options</summary>

`fqb compare [--topic TOPIC] [--same] [--count] [--lang {en,tr,ar}] [--json] {hanafi,maliki,shafii,hanbali} {hanafi,maliki,shafii,hanbali}`

| Option | Meaning |
|---|---|
| `--topic TOPIC` | only this topic (repeatable) |
| `--same` | where they give the same answer, instead |
| `--count` | only the numbers |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb alone`** — The questions on which one school gives an answer and the other three agree on another.

```text
fqb alone hanbali         # where the Hanbalis stand alone
fqb alone hanafi --json   # the same, as JSON
```
<details><summary>options</summary>

`fqb alone [--topic TOPIC] [--lang {en,tr,ar}] [--json] {hanafi,maliki,shafii,hanbali}`

| Option | Meaning |
|---|---|
| `--topic TOPIC` | only this topic (repeatable) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb stats`** — A 4 × 4 table of how often two schools give the same answer, how often each stands alone, and book by book and topic by topic how often the four agree.

```text
fqb stats                                          # everything
fqb stats --topic salat.times --topic salat.acts   # only some topics
```
<details><summary>options</summary>

`fqb stats [--topic TOPIC] [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--topic TOPIC` | only this topic (repeatable) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb school`** — One school: its imam and city, the works its positions are quoted from, how many questions it answers, how often it agrees with each of the other three, and the questions where it stands alone.

```text
fqb school maliki             # the Maliki school
fqb school shafii --lang ar   # in Arabic
```
<details><summary>options</summary>

`fqb school [--lang {en,tr,ar}] [--json] {hanafi,maliki,shafii,hanbali}`

| Option | Meaning |
|---|---|
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

### Terms, evidence and the schools

**`fqb schools`** — The four imams, their years and cities, who carried their schools on and where they are followed today; then the sources of law — Qur'an, sunna, ijma', qiyas, istihsan, maslaha … — and which school builds on which.

```text
fqb schools          # the four schools and the table
fqb schools --usul   # only the sources-of-law table
```
<details><summary>options</summary>

`fqb schools [--usul] [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--usul` | only the sources-of-law table |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb term`** (also `fqb glossary`) — Rulings, concepts, method and ranks — each term's general definition and its sense in each school.

```text
fqb term             # every term
fqb term wajib       # one term: wajib means one thing to the Hanafis, another to the rest
fqb glossary qiyas   # the same command under its other name
```
<details><summary>options</summary>

`fqb term [--lang {en,tr,ar}] [--json] [word]`

| Option | Meaning |
|---|---|
| `word` | a term id or any word in it (every term without one) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb evidence`** — The evidence: each verse and hadith in Arabic with its translation, and every question that cites it.

```text
fqb evidence                 # the list
fqb evidence --kind hadith   # only the hadith
fqb evidence quran:5:6       # one verse and the questions resting on it
```
<details><summary>options</summary>

`fqb evidence [--kind {quran,hadith}] [--lang {en,tr,ar}] [--json] [id]`

| Option | Meaning |
|---|---|
| `id` | one piece of evidence (quran:5:6), or any words in it |
| `--kind {quran,hadith}` | only verses, or only hadith |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb search`** — Search in English, Turkish or Arabic; diacritics, harakat and the forms of alef are ignored.

```text
fqb search niyya                  # intention, wherever it comes up
fqb search النية                  # in Arabic
fqb search mest --kind question   # only questions
```
<details><summary>options</summary>

`fqb search [--kind {question,topic,term,evidence,work}] [--limit LIMIT] [--lang {en,tr,ar}] [--json] query [query ...]`

| Option | Meaning |
|---|---|
| `query` | words in English, Turkish or Arabic (diacritics and accents ignored) |
| `--kind {question,topic,term,evidence,work}` | only these kinds (repeatable) |
| `--limit LIMIT` | at most this many results (default 30) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb diagram`** — A decision diagram as a text tree, one per school — for learning how each school reasons, never a fatwa. -o draws it as PNG or PDF.

```text
fqb diagram                        # the list
fqb diagram sahw --school hanafi   # one school's tree
fqb diagram sahw -o sahw.pdf       # all four drawn into a PDF
```
<details><summary>options</summary>

`fqb diagram [--school {hanafi,maliki,shafii,hanbali}] [--output OUTPUT] [--lang {en,tr,ar}] [--json] [diagram]`

| Option | Meaning |
|---|---|
| `diagram` | diagram id (without one: the list) |
| `--school {hanafi,maliki,shafii,hanbali}` | only this school (repeatable) |
| `-o, --output OUTPUT` | draw it to FILE.png or FILE.pdf (one school with --school, or all four) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb figure`** — The drawings shown at the head of some topics (the acts of wudu, the postures of prayer, the times of prayer by the shadow …); -o writes one as an SVG file.

```text
fqb figure                            # the list
fqb figure salat.times -o times.svg   # one drawing as SVG
```
<details><summary>options</summary>

`fqb figure [--output OUTPUT] [--lang {en,tr,ar}] [--json] [figure]`

| Option | Meaning |
|---|---|
| `figure` | a drawing's id (without one: the list) |
| `-o, --output OUTPUT` | write the drawing to FILE.svg |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

### The books and the scholars

**`fqb sources`** — The works by school, with their authors and death years, and each one's permanent id and page on the Open Islamic Repo (openislamicrepo.com).

```text
fqb sources   # the list
```
<details><summary>options</summary>

`fqb sources [--lang {en,tr,ar}] [--json]`

| Option | Meaning |
|---|---|
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb book`** (also `fqb books`) — The works themselves, as their editions print them. Each is downloaded from fiqhboard-data the first time it is opened, checked against its SHA-256 and kept.

```text
fqb book                               # the books, and which are kept on this computer
fqb book hidaya 1/16                   # al-Hidaya, volume 1, page 16
fqb book minhaj --toc                  # the headings of the Minhaj
fqb book radd --search "مسح الأذنين"   # every page of Radd al-Muhtar a phrase is on
```
<details><summary>options</summary>

`fqb book [--toc] [--search WORDS] [--download] [--remove] [--limit LIMIT] [--json] [work] [page]`

| Option | Meaning |
|---|---|
| `work` | the work (quduri, hidaya, radd, khalil, …); without it: the list |
| `page` | the page to read: 16, or volume/page as 1/16 |
| `--toc` | the headings, each with its volume/page |
| `--search WORDS` | every page the words are on, harakat and alef forms ignored |
| `--download` | only download the book (and keep it) |
| `--remove` | delete the downloaded copy |
| `--limit LIMIT` | --search: at most this many places (default 50) |
| `--json` | JSON instead of text |

</details>

**`fqb scholar`** — The scholars behind the schools, from the Prophet ﷺ to the imams' students: life, teachers, students, meetings, each from al-Dhahabi's Siyar with volume and page. --chain draws the line of teaching.

```text
fqb scholar                        # everyone, generation by generation
fqb scholar malik                  # one person
fqb scholar shafii --chain ahmad   # the line of teaching from one to the other
```
<details><summary>options</summary>

`fqb scholar [--chain OTHER] [--lang {en,tr,ar}] [--json] [name ...]`

| Option | Meaning |
|---|---|
| `name` | a person (any part of the name, in any language); none: everyone |
| `--chain OTHER` | the line of teaching between NAME and OTHER |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

### Your own copy: saved questions, exports, settings

**`fqb bookmark`** — The saved questions, the same as the window's star.

```text
fqb bookmark                                                         # the saved questions
fqb bookmark add wudu.obligatory niyya --note "compare with ghusl"   # save one with a note
fqb bookmark export saved.json                                       # to a file
```
<details><summary>options</summary>

`fqb bookmark [--note NOTE] [--folder FOLDER] [--lang {en,tr,ar}] [--json] [{list,add,remove,note,folder,export,import}] [topic] [question]`

| Option | Meaning |
|---|---|
| `topic` | a topic id (add, remove, note), or the FILE (export, import) |
| `--note NOTE` | your note (add, note) |
| `--folder FOLDER` | a folder: put the question in it (add, folder; empty: none), or list only that folder (list) |
| `--lang {en,tr,ar}` | content language: en, tr or ar (default: the window's) |
| `--json` | JSON instead of text, for programs |

</details>

**`fqb export`** — A topic, or one of its questions, with its sources: Markdown, HTML, PDF and PNG as in the window; CSV for a spreadsheet (one row per question and school); JSON for programs.

```text
fqb export khuff.wiping -f pdf                # a PDF
fqb export salat.times -f csv -o times.csv    # a spreadsheet
fqb export wudu.obligatory niyya -f md -o -   # one question as Markdown on the screen
```
<details><summary>options</summary>

`fqb export [--format {md,html,pdf,png,csv,json}] [--output OUTPUT] [--lang {en,tr,ar}] topic [question]`

| Option | Meaning |
|---|---|
| `topic` | topic id (see: fqb topics) |
| `question` | only this question |
| `-o, --output OUTPUT` | the file (default: TOPIC[-QUESTION].FORMAT; md, html, csv, json: - for the screen) |

</details>

**`fqb config`** — The settings the window uses: theme, languages, text size …

```text
fqb config                   # every setting
fqb config view.theme dark   # change one
```
<details><summary>options</summary>

`fqb config [key] [value]`

| Option | Meaning |
|---|---|
| `key` | view.theme, view.text_scale, view.ui_language, content.language, data.folder, view.arabic_scale, view.start, state.last |

</details>

### The data and the installation

**`fqb info`** — The version, the data in use and where it came from, what it holds, and where settings, saved questions and books are kept.

```text
fqb info   # everything at a glance
```
<details><summary>options</summary>

`fqb info [--json]`

| Option | Meaning |
|---|---|
| `--json` | JSON instead of text |

</details>

**`fqb data`** — The data is downloaded from fiqhboard-data once a day by the window; here you see where it is and can update it now.

```text
fqb data          # which data is in use
fqb data update   # download the newest now
```
<details><summary>options</summary>

`fqb data [--force] [--check] [{status,update,manifest}] [folder]`

| Option | Meaning |
|---|---|
| `folder` | manifest: the fiqhboard-data folder to write manifest.json into |
| `--force` | download every file again |
| `--check` | manifest: only say whether manifest.json is up to date |

</details>

**`fqb validate`** — Check a data folder: no position without a source, no unknown term.

```text
fqb validate                           # the data in use
fqb validate ~/Github/fiqhboard-data   # a clone of fiqhboard-data
```
<details><summary>options</summary>

`fqb validate [--errors-only] [--json] [folder]`

| Option | Meaning |
|---|---|
| `folder` | a data folder in format 1 (catalog.json, works.json, …) |
| `--errors-only` | hide the warnings |
| `--json` | machine-readable output |

</details>

**`fqb db`** — The whole data as one SQLite file with a full-text index, for your own queries.

```text
fqb db build -o fiqhboard.db          # build it
fqb db search niyya -o fiqhboard.db   # search it
```
<details><summary>options</summary>

`fqb db [--output OUTPUT] {build,info,search} [arg]`

| Option | Meaning |
|---|---|
| `arg` | info: the FILE; search: the words |
| `-o, --output OUTPUT` | build: the file (default fiqhboard.db); search: the file to search |

</details>

**`fqb shortcut`** — Put fiqhboard on the desktop and in the applications menu, with its icon.

```text
fqb shortcut                # both
fqb shortcut --no-desktop   # only the menu
```
<details><summary>options</summary>

`fqb shortcut [--no-desktop] [--no-menu]`

| Option | Meaning |
|---|---|
| `--no-desktop` | only the applications menu |
| `--no-menu` | only the desktop |

</details>

**`fqb doctor`** — Every copy of fiqhboard on the computer, which one each command starts, and what is out of date.

```text
fqb doctor         # look
fqb doctor --fix   # update the copies that are behind
```
<details><summary>options</summary>

`fqb doctor [--fix] [--yes] [--offline]`

| Option | Meaning |
|---|---|
| `--fix` | update the copies that are behind, where they are |
| `--yes` | with --fix: do not ask |
| `--offline` | do not ask PyPI for the latest version |

</details>

**`fqb update`** — Update every copy of fiqhboard where it is installed (system, user, venv, pipx, clone).

```text
fqb update --check   # only look
fqb update           # update
```
<details><summary>options</summary>

`fqb update [--yes] [--check]`

| Option | Meaning |
|---|---|
| `--yes` | do not ask before using sudo / the administrator prompt |
| `--check` | only look: the installed and the latest version |

</details>

**`fqb completion`** — Print a completion script: Tab then completes commands, topics, questions, schools, books and terms.

```text
fqb completion bash >> ~/.bashrc                            # bash
fqb completion zsh >> ~/.zshrc                              # zsh
fqb completion fish > ~/.config/fish/completions/fqb.fish   # fish
fqb completion powershell >> $PROFILE                       # PowerShell
```

**`fqb help`** — The help of one command, with its examples.

```text
fqb help compare   # how compare works
```
<details><summary>options</summary>

`fqb help [COMMAND]`

| Option | Meaning |
|---|---|
| `COMMAND` | a command |

</details>

### More sessions

```text
$ fqb compare maliki hanbali --topic salat.times
Maliki and Hanbali: the same answer in 2 of 3 questions (67%), different in 1
  ███████████████████████████░░░░░░░░░░░░░  same / different

The prayer times: the end of noon, the best time for dawn, and the length of sunset ───────────────
  maghrib_end  Does the time of the sunset prayer last until the twilight is gone?
      Maliki:       its chosen time is only as long as it takes to pray it
      Hanbali:      yes: until the twilight is gone

one question in full:  fqb topic TOPIC QUESTION --school maliki --school hanbali
```

```text
$ fqb school shafii
Shafi'i  (150–204 AH)
  imam:              Imam Muḥammad ibn Idrīs al-Shāfiʿī
  city:              Gaza; Mecca, Baghdad and Cairo
  carried on by:     Yūsuf al-Buwayṭī (d. 231), Ismāʿīl al-Muzanī (d. 264), al-Rabīʿ ibn Sulaymān
                     al-Murādī (d. 270)
  followed today in: Egypt, Yemen, East Africa, Southeast Asia, the Kurdish lands, Dagestan

How often it gives the same answer as
  Hanafi      ████████░░░░░░░░░░░░░░░░░░░░░░  26%  92/359
  Maliki      █████████████░░░░░░░░░░░░░░░░░  45%  161/359
  Hanbali     ██████████████████░░░░░░░░░░░░  60%  216/359

Its works quoted here
  Minhāj al-Ṭālibīn — al-Nawawī (d. 676)  335 positions  oir-000088
  Tuḥfat al-Muḥtāj — Ibn Ḥajar al-Haytamī (d. 974)  29 positions  oir-000115

Stands alone in 23 of 359 questions:  fqb alone shafii
Its own terms: al-aṣaḥḥ, farḍ, istiḥsān, qawl al-ṣaḥābī, sunna, wājib
```

```text
$ fqb tree --book prayer
Prayer  20 topics · 79 questions · the four agree in 0
├─ Conditions of the prayer: impurity, covering, the Kaʿb… ░░░░░░░░░░░░  0/6  salat.conditions
├─ The prayer times: the end of noon, the best time for d… ░░░░░░░░░░░░  0/3  salat.times
├─ The call to prayer and the iqāma                        ░░░░░░░░░░░░  0/3  salat.adhan
├─ Standing and recitation in the prayer: the takbīr, the… ░░░░░░░░░░░░  0/7  salat.recitation
├─ What the prayer stands on: its pillars, owed acts and … ░░░░░░░░░░░░  0/10 salat.acts
├─ What spoils the prayer: eating out of forgetfulness, a… ░░░░░░░░░░░░  0/2  salat.invalidators
├─ The witr and the Eid prayers: how binding, how many ra… ░░░░░░░░░░░░  0/6  salat.witr
├─ Voluntary prayer: the night prayers of Ramadan (tarāwī… ░░░░░░░░░░░░  0/1  salat.nafl
├─ Where the prostration of forgetfulness goes: before or… ░░░░░░░░░░░░  0/1  salat.sahw
├─ Praying in congregation, and how many make the Friday … ░░░░░░░░░░░░  0/2  salat.jamaa
├─ Who may lead: who comes first, a sinner, a boy, a woma… ░░░░░░░░░░░░  0/6  salat.imama
…
```

```text
$ fqb evidence quran:5:6
Qur'an, al-Ma'ida 5:6  quran:5:6  14 question(s)
    يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا قُمْتُمْ إِلَى الصَّلَاةِ فَاغْسِلُوا وُجُوهَكُمْ وَأَيْدِيَكُمْ إِلَى الْمَرَافِقِ وَامْسَحُوا بِرُءُوسِكُمْ وَأَرْجُلَكُمْ إِلَى الْكَعْبَيْنِ
    O you who believe, when you rise to pray, wash your faces and your hands up to the elbows, wipe
    over your heads, and wash your feet up to the ankles.
    → wudu.obligatory face  Is wudu valid if the face is not washed?
    → wudu.obligatory niyya  Is wudu valid without an intention?
    → wudu.obligatory tartib  Is wudu valid if the limbs are washed out of order?
    → wudu.obligatory muwalat  Is wudu valid with a long pause between the limbs?
    → wudu.obligatory mash  How much of the head must be wiped?
…
```

```text
$ fqb today --date 2027-01-01
The question of 2027-01-01

Zakat › Paying it, and the alms of the Fiṭr › Paying zakat: its value, its recipients, paying early, carrying it elsewhere, and the alms of breaking the fast
May the alms of breaking the fast be given to a poor non-Muslim subject (dhimmī)?
zakat.giving fitr_dhimmi   they differ

  Hanafi   yes — though not zakat on wealth    al-muftā bihi
  Maliki   no                                  al-mashhūr
  Shafi'i  no                                  al-aṣaḥḥ
  Hanbali  no                                  al-madhhab

  Hanafi  yes — though not zakat on wealth
    Zakat may not be given to a dhimmī, by the Prophet's ﷺ word to Muʿādh: "take it from their rich
    and return it to their poor". Other alms besides it may be given to him; al-Shāfiʿī said they
    may not — a report from Abū Yūsuf too — by analogy with zakat.
    al-Marghīnānī, al-Hidāya, 1/111
    « ولا يجوز أن يدفع الزكاة إلى ذمي لقوله عليه الصلاة والسلام لمعاذ رضي الله عنه خذها من أغنيائهم وردها في فقرائهم . قال: ويدفع إليه ما سوى ذلك من الصدقة وقال الشافعي رحمه الله: لا يدفع وهو رواية عن أبي يوسف رحمه الله اعتبارا بالزكاة »

…
```

### For every command

- `--lang en|tr|ar` — the content language (the window's by default); `--json` — JSON for programs, e.g. `fqb compare hanafi maliki --json | jq '.differ'`.
- Colour on a terminal, plain text in a pipe or a file; `--color always|never`, `--no-color`, or the `NO_COLOR` / `FORCE_COLOR` environment variables. The four schools have the window's colours.
- Tab completion for commands, topics, questions, schools, books, terms and evidence: `fqb completion bash|zsh|fish|powershell` (see `fqb help completion`).
- Exit codes: `0` done, `1` nothing found (or the data does not load), `2` a wrong name — with a *did you mean …?* when one is close.
- `fqb -V` prints the version (`-v`, `-V`, `--version`, `version`).

<!-- cli:end -->

## 🌍 Translate the books with us

The twelve works the positions are quoted from are on [fiqhboard.com/book.html](https://fiqhboard.com/book.html) in their Arabic, page by page as their editions print them. Anyone can translate them into their own language, **paragraph by paragraph**, as on [isnady.net](https://isnady.net):

1. **Open an account** at [fiqhboard.com/join](https://fiqhboard.com/join) — a username and an e-mail are enough; a password is optional (a sign-in link comes by e-mail instead).
2. **Open a book**, choose your language under its title, and press **Translate** under a paragraph. Your own words, or a public-domain translation with its translator and year, shared under **CC BY-SA 4.0**.
3. **An editor who knows the language reads it.** Until then only you see it; approved, it shows under the paragraph for everyone, with your name and the editor's. *My translations* lists what you sent and where each one stands. A whole translation — of these books or another book of fiqh — can be sent there as a file or a link.

Every translator is listed at [fiqhboard.com/contributors](https://fiqhboard.com/contributors). A translation is tied to its paragraph by volume, page and place, and by a fingerprint of the Arabic it translates, so it is flagged if a later edition of the text changes under it. The apps can read the approved ones as JSON:

```text
https://fiqhboard.com/api/tr/langs?work=hidaya                 languages and counts
https://fiqhboard.com/api/tr/page?work=hidaya&vol=1&page=16    one page, every language
https://fiqhboard.com/api/tr/export?work=hidaya&lang=tr        a whole book in one language
```

## 🗺️ Roadmap

- [x] **0.0.1** — the name, the package, a welcome window
- [x] The interface on pilot data: the matrix, the evidence drawer, the glossary, the sources, themes, English / Turkish / Arabic content, the command line
- [x] The data format and its validator (`fqb validate`), each school with its own term dictionary
- [x] The start page, comparing two schools, search, saved questions, export to PDF / Markdown / HTML, the interface in English, Turkish and Arabic; four topics of purity
- [x] **0.0.2** — decision diagrams (the prostration of forgetfulness), portable applications, tayammum, the method terms, export to PNG, another data folder, the SQLite file, `fqb doctor` / `update`
- [x] **0.0.3** — the four schools and their sources of law, the prayer (standing and recitation), Preferences, Check for updates
- [x] **0.0.4** — an audit of the whole application (saved questions never lost, the validator always answers, honest exports), decision diagrams as PNG / PDF
- [x] **0.0.5** — the Rust crate on crates.io: the data compiled in, search, statistics, the schools, and the `fiqhboard-rs` command
- [ ] The data repository (`tools/build_data_repo.py` writes it); every cell sourced to volume and page
- [ ] Purity (*ṭahāra*) and prayer (*ṣalāt*) in full; more decision diagrams

## 📄 License

The application, by Kotan Tech, is released under the [MIT License](https://github.com/bayramkotan/fiqhboard/blob/main/LICENSE). The bundled Amiri typeface is under the SIL Open Font License. Quoted works keep their own licences; modern works under copyright are cited, never reproduced.
