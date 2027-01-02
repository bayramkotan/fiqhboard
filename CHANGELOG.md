# Changelog

Every release of fiqhboard, newest first. The same version number is published on PyPI, npm and GitHub.

## [Unreleased]

- **Preferences, as detailed as isnady's** (Edit → Preferences, Ctrl+,): a section list on the left — Look, Colours, Fonts and reading, Languages, Window, Data, Settings file — every change saved at once, every row with its own Default.
  - **Thirteen themes**: six new ones — Sand, Rose, Ocean and Olive (light), Coffee and Ink (dark) — beside Lapis, Lapis Night, Paper, Slate, Emerald, Midnight and High Contrast. **Follow the system** now changes between a light and a dark theme of your choice.
  - **Colours**: every colour of the window (background, cards, borders, text, quiet text, accent, gold, sidebar, sidebar text) can be your own, once for the light themes and once for the dark ones, with a live preview; the soft colours that go with one follow it.
  - **Colours of the answers**: Classic, Colour-blind safe (told apart without red and green), Soft, or One colour.
  - **Fonts and reading**: the interface font and size, a reading font for questions, answers, notes and definitions, the Arabic font (Amiri, or any font on the computer that writes Arabic), text and Arabic size, and the size and line height of a book in the reader — with a live preview.
  - **Window**: open maximized, open where it was closed, keep the data up to date (the daily download can be turned off), and Create desktop shortcut.
  - **Settings file**: export your settings to a JSON file and import them on another computer (the data folder and the window's place stay behind); Reset appearance, Reset colours, Reset fonts, Reset every setting.
  - The same settings on the command line: `fqb config` lists all of them, `fqb config colors.light.lapis '#1D4777'`, `fqb config --reset appearance|colors|fonts|window|all`, `fqb config --export FILE`, `fqb config --import FILE`.

- **The topics first in the sidebar**: the pages now sit in two columns and back/forward beside the name, so the topic list starts high and takes the rest of the height; its heading, its books (in bold) and its topics are larger and brighter.
- **The interface and content languages moved to the top bar**, beside Search: at the foot of the sidebar they fell off small screens and their lists were hard to pick from. View → Interface language / Content language still offer the same.
- **Four more interface languages: Bosnian, Albanian, Kazakh and Swahili** — nineteen in all.
- **Three new topics: Loan (*qarḍ*), the Oath of abstinence (*īlāʾ*) and Pledge (*rahn*)**.
- **36 more questions, every position quoted from its book with volume and page**, among them: whether a loan's term binds; what follows four months of *īlāʾ*; pledging an undivided share and whether the pledge's growth is pledged; who swears the fifty oaths of *qasāma*; the waiting of an *umm walad*; a child widow's mourning; what at Muzdalifa is obligatory; when Jamrat al-ʿAqaba may be stoned; the hair that brings the full penalty in *iḥrām*; gloves for a woman in *iḥrām*; the missed fast of *tamattuʿ*; the throat vessels cut in slaughter; water changed by something pure; chronic bleeding and wuḍūʾ; how many stones; wine made into vinegar; whether the follower says *samiʿa llāhu li-man ḥamidah*; forgetful intercourse in a fast; a forgetful breach of an oath; the son as guardian; the dower when one dies before it is fixed; how many wives a slave may have; sinful witnesses to a marriage; how nursing is proved, a dead woman's milk and nursing by enema; divorcing a part of the body; a master punishing his slave; the find in Mecca's Precinct; recourse after a transfer of debt; freeing part of a slave; the immediate forward sale and when its goods must exist; refusal to swear, competing evidence, and the testimony of a spouse and of a repentant false accuser; a woman's wounds; the lizard and the fox.
- Questions found to be repeats of existing ones before release were dropped (a lease ending at death, the unauthorised sale, one man and two women witnessing).
- **30 more questions, every position quoted from its book with volume and page**, among them: where the hands are placed in prostration and whether the knees or the hands reach the ground first; pointing the index finger in the tashahhud; the sunna of dawn once the iqāma has begun; at which words of the iqāma the people stand; the imam standing ahead of the row and praying alone behind a row; a second congregation in the same mosque; the Friday prayer before noon; a fifth takbīr, raising the hands and walking at a funeral; making up prayers missed while unconscious; entering Mecca without iḥrām, iḥrām before the mīqāt and before the months of the Hajj, when the talbiya ends and the pebbles for the stoning; the least length of iʿtikāf; a group killed for one, and a man and a woman in retaliation for limbs; a brother's maintenance; milk mixed with something else; the husband's trade in equality; a non-Muslim mother's custody; selling fruit before it ripens; a bequest to an heir on the deathbed; insects as food; the slaughter of a Magian; jizya after Islam and releasing prisoners.
- Three questions found to be repeats were dropped: the glorification in bowing, intention alone in iḥrām, and the opening takbīr's words (asked twice, in Postures and in Recitation).
- 102 topics, 430 questions, 1720 positions, 12 works.
- **Google Play:** isnady is on Google Play; About and Help → More from Kotan Tech carry its store page and the page of every Kotan Tech app beside their sites, and so does the site's footer.

## [0.0.21] — 2026-12-30

- **The books now come from the Open Islamic Repo** ([openislamicrepo.com](https://openislamicrepo.com)): when a book is opened for the first time it is downloaded from fiqhboard-data, then, if that cannot be reached, from its file in the Open Islamic Repo at the commit sources.json names, and only then from OpenITI's release. All thirteen texts are the same bytes there (checked against the repo's catalog). fiqhboard-data fetches its texts from the Open Islamic Repo too.
- **A new source for the Mālikī school: al-Kharashī's commentary on Mukhtaṣar Khalīl** (*Sharḥ Mukhtaṣar Khalīl*, d. 1101, Dār al-Fikr, 8 volumes; Open Islamic Repo [oir-006193](https://openislamicrepo.com/oir-006193)) — a full commentary covering every chapter, so Mālikī positions in sales and the other dealings can be quoted from it where Khalīl's own wording is too brief. In works.json, the Sources page, the Books shelf and `fqb sources`; its text is in fiqhboard-data.
- **New topic, Fairness between wives**: the new bride's nights, and drawing lots to take one wife on a journey.
- **8 more questions, every position quoted from its book with volume and page**: the sermon and the turning of the cloak at the prayer for rain; the working partner's expenses in a silent partnership (*muḍāraba*); whether one man and two women may witness marriage, divorce and the like; selling fresh dates for dried; whether circumcision is obligatory.
- Three questions added twice under other names are kept once: the Friday quorum (in Congregational prayer), and working animals and herds kept together (in Zakat on wealth).
- 99 topics, 358 questions, 1432 positions, 12 works.

- **Every work carries its Open Islamic Repo id and a link to its page** ([openislamicrepo.com](https://openislamicrepo.com)): `oir` and `oir_url` in works.json (and the Siyar in scholars.json), matched on the exact OpenITI edition each work is quoted from — al-Qudūrī's *al-Mukhtaṣar* is `oir-000053`, al-Hidāya `oir-000074`, Mukhtaṣar Khalīl `oir-004678`, Minhāj al-Ṭālibīn `oir-000088`, ʿUmdat al-Fiqh `oir-003469`, and so on for all twelve. Shown:
  - **in the window**: on the Sources page beside "Read the book", under each source in the evidence drawer, at the head of the book in Books, and under the passages on the Scholars page — "OIR oir-000053 ↗" opens the work's page;
  - **in exports**: Markdown and HTML list each work with its OIR id as a link;
  - **on the command line**: `fqb sources` gives each work's id and page, `fqb question` ends with the works on openislamicrepo.com, `fqb school` and `fqb book` name them, and `--json` carries `oir` and `oir_url`; `fiqhboard-rs` likewise;
  - **on fiqhboard.com**: the list of works, the evidence drawer of Compare and the head of each book.
- The validator checks the ids (`oir-` and six digits) and that each link is that id's page. The data now needs fiqhboard 0.0.21 or newer (`requires` in its manifest): older copies say so instead of rejecting the new fields.
- **10 more questions in the chapters begun, every position quoted from its book with volume and page**: the punishment for sodomy, whether the nights at Minā are obligatory, how pre-emption is divided among several partners and how soon it must be claimed, selling meat for a live animal of its kind, heirs who die together (drowned, under a fallen house), marrying a slave woman of the People of the Book, guaranteeing an unknown debt, picking up a stray camel, and forbidding oneself something lawful.
- The question on when the sacrifice may first be slaughtered, added twice under two names, is kept once.
- 98 topics, 350 questions, 1400 positions.

## [0.0.20] — 2026-12-27

- **The command line, shown in the window**:
  - **A strip above every page** gives the `fqb` command that prints what the page shows, and follows it: the topic and question open (with `--differ`, or `fqb compare A B --topic …` when two schools are side by side), the glossary term, the search, the diagram and its school, the schools' sources of law, the scholar chosen, the book's volume and page. A click on it, or *Copy*, copies it; *All commands* opens the new page.
  - **The Command line page** (in the sidebar): how to install fqb (pip, pipx, cargo, each with a copy button), its packages on PyPI, crates.io and npm, GitHub and fiqhboard.com; a terminal that starts with the command of the page one came from and runs it on this computer, on the data in use, in the colours fqb prints; every command by group with its description, usage and examples — *Run* puts a reading example in the terminal, *Copy* copies any; a filter. Commands that change the copy or the computer, or download a book, are only copied.
  - The new texts are in all 15 interface languages.
- **The Prophet ﷺ had no teacher**: on the Scholars page his panel is headed *Those who learned from him* (it said *Teachers and students*), and `fqb scholar prophet` prints *those who learned from him*. Others are headed by what the data has for them: teachers and students, students, or teachers.
- fiqhboard.com: the command-line page links fqb's packages on PyPI, crates.io and npm and its GitHub repository (opened in a new tab), and shows `cargo install fiqhboard`; the validate workflow of fiqhboard-data runs with read-only permissions.

## [0.0.19] — 2026-12-26

- **fiqhboard.com has accounts, and the books can be translated by everyone, paragraph by paragraph** — the system of isnady.net brought over:
  - **Accounts**: sign up with a username and an e-mail (verified by a link); sign in with a password or a link sent by e-mail; a profile with the languages one speaks; messages between users and to the team; sessions and devices on *My account*; two-step sign-in (authenticator app and recovery codes), required for the team; deleting one's account. The pages are in Turkish, English and Arabic and follow the language chosen on the site.
  - **Translating in the reader** (`book.html`): a *Translation* menu under the book's title (the languages one speaks first, then those with translations, then all); under each paragraph the approved translation with its translator and reviewer; *Translate* / *Edit* opens an editor in place — one's own work or a public-domain translation (named), under CC BY-SA 4.0. One's own waiting or not-accepted translation is seen by oneself alone; editors approve or reject waiting ones right there. A translation is tied to its paragraph by volume, page, place and a fingerprint (SHA-256 of the folded Arabic), and says so when the Arabic under it has changed.
  - **My translations**: everything one sent, with its status and the editor's note, withdrawn while waiting; and a form to send a whole translation (a file up to 50 MB or a link) for these books or another book of fiqh.
  - **fiqhboard.com/contributors**: every translator with their languages and published paragraphs, by language and by book.
  - **The admin panel** (`/admin`): users (roles, bans, the bin, renames, sessions, two-step reset), the queue of paragraph translations (by status, language — *my languages* — and book; one by one with a note, or many at once), whole translations, messages to the team, announcements, the e-mail log and test, reserved names, backups (and their download), exports (accounts as CSV or JSON, published translations as JSON), the activity log. Roles: super admin, admin, editor (the translations), moderator.
  - **For the apps**: `/api/tr/langs`, `/api/tr/page` and `/api/tr/export` give the published translations as JSON, open to every origin.
  - The header of every page shows *Sign in* or one's @username with the unread messages.
- **Server**: plain PHP 8 with SQLite, beside the static pages (`site/src/site.php`, `site/src/app/`); the accounts live outside the web root in `fiqhboard-db/`, which the deploy never touches; mail goes out as no-reply@fiqhboard.com over SMTP. `app/deploy/` has the scripts run over SSH: `first_run.sh` (after every deploy: the folder, and only the first time the e-mail and the first super admin), `mail_setup.sh`, `admin_account.sh`, `accounts_backup.sh` (for a daily cron job), `accounts_restore.sh`, `mfa_reset.sh`.
- **Tests**: the sign-up, a paragraph translated, approved and read back as the reader and the apps read it, under PHP's own server (skipped where PHP is not installed).

## [0.0.18] — 2026-12-26

- **Two new topics and 9 more questions**, every position quoted from the school's own text with volume and page:
  - **The state of iḥrām** (new): may a man in iḥrām cover his face; must leather socks worn for want of sandals be cut below the ankles (the Hanbalis alone forbid cutting them).
  - **The prayer of the sick** (new): lying on the back or on the side; one who cannot even gesture with his head — the prayer put off (Hanafi) or prayed with the eyes and the heart.
  - **The obligatory bath**: whether a convert who is not junub must bathe; whether one in janāba may pass through a mosque.
  - **The Hajj rites**: stoning the pillars before noon on the last day of tashrīq (Abū Ḥanīfa's juristic preference).
  - **Conditions of the prayer**: praying on usurped land (void for the Hanbalis).
  - **What breaks the fast**: whether a willing wife owes her own expiation for intercourse in Ramaḍān.
  - 98 topics, 333 questions, 1332 positions (1331 checked against the text).

## [0.0.17] — 2026-12-26

- **A much fuller command line — 31 commands, every one with its examples.**
  - **New commands**: `fqb tree` (the books, their topics and a bar of how often the four agree), `fqb q` / `fqb question` (one question in full by its id alone, with *did you mean …?*), `fqb today` (the question of the day — the same pick as the start page, the phone and fiqhboard.com; `--date`), `fqb random` (`--differ`, `--topic`, `--seed`), `fqb compare A B` (every question on which two schools part, side by side, with how often they agree; `--same`, `--count`), `fqb alone SCHOOL` (where one school stands against the other three), `fqb school SCHOOL` (its imam, its works and how many positions quote each, how often it agrees with each of the others, its own terms), `fqb evidence` (each verse and hadith with every question that cites it; `--kind quran|hadith`), `fqb figure` (the drawings at the head of a topic; `-o FILE.svg`), `fqb info` (this copy: version, data, counts, folders), `fqb completion bash|zsh|fish|powershell` (Tab completes commands, topics, questions, schools, books, terms and evidence) and `fqb help COMMAND`.
  - **Richer output**: colour on a terminal in the window's school colours, plain text in a pipe or file (`--color auto|always|never`, `--no-color`, `NO_COLOR`, `FORCE_COLOR`); text wrapped to the terminal; answers coloured by group; topics grouped by book; `fqb topics --book`, `--agree`, `--differ`; `fqb topic … --school`; a wrong topic or question name answers with the nearest ones.
  - `fqb export` writes **CSV** (one row per question and school, with source and quoted passage; opens in Excel) and **JSON** besides Markdown, HTML, PDF and PNG.
  - Every command's summary, description, options and examples are kept in one place in the code; `--help`, `fqb help`, the README and fiqhboard.com are all made from it.
- **README**: a full command-line section — every command, grouped, with its examples and a fold of its options, and real sessions of `fqb` — made by `tools/cli_docs.py` from the command line itself and checked by the release check, so it can never describe a command or an output that is not there. The npm and crates.io READMEs carry it too.
- **fiqhboard.com/cli.html**: the command line on the site — a terminal that plays real sessions of `fqb` in its colours, every command as a card with copyable examples and its options, a filter, the install lines; linked from every page, in all 19 site languages.
- **Four new topics, 11 more questions**, every position quoted from the school's own text with volume and page:
  - **Washing the dead**: whether a husband may wash his wife; a fetus born dead at four months without a cry — washed, prayed over, or neither; a martyr who fell in a state of janāba.
  - **What spoils the prayer**: a little eating out of forgetfulness; speaking to set the prayer right after an early salām (the story of Dhū al-Yadayn).
  - **Endowments (waqf)**: endowing movables; a waqf on oneself; selling a mosque in ruin.
  - **Slaughter**: which passages of the throat must be cut; an animal cut from the back of the neck.
  - **Blood-money**: who the ʿāqila are — the army register or the agnates.
  - 96 topics, 324 questions, 1296 positions (1295 checked against the text).
- `question_of_the_day` moved into the core (`core/stats.py`), shared by the start page and `fqb today`.

## [0.0.16] — 2026-12-26

- **The books, to read in the application and on fiqhboard.com.** A new Books page holds the eleven works the positions are quoted from and al-Dhahabī's *Siyar*, as their editions print them (OpenITI's texts, kept in fiqhboard-data):
  - a shelf by school; the contents of the open book, following the page being read; the page itself in Amiri, right to left, with its volume and page; previous and next page, a volume list and a page box;
  - **search inside the book**, harakat, alef forms, tatweel and punctuation ignored; each place a link to its page;
  - **Open in the book** under every quoted passage — in the evidence drawer, on the Scholars page and in Compare online — opens the book at the cited page with the passage marked, even where it runs over onto the next page; **Read the book** on the Sources page opens a work from its start.
  - A book is downloaded the first time it is opened (in a thread, with its progress), checked against its SHA-256 in fiqhboard-data's sources.json, and kept in the data folder with a small index of its pages and headings, so the next opening needs no network. If the mirror cannot give it, OpenITI's own release is asked.
  - `fqb book` lists the books; `fqb book hidaya 1/16` prints a page, `--toc` the headings, `--search` every page a phrase is on, `--download` and `--remove` manage the kept copy.
  - On fiqhboard.com, book.html reads the same texts from the fiqhboard-data mirror, checks them and keeps them in the browser; Compare online links each passage to its page there.

## [0.0.15] — 2026-12-25

- **A question of the day**, the same in the desktop app, on the phone and on fiqhboard.com: a different question every day, walking through every question of every topic, with the four answers and a way into the matrix and its sources. On the site it is the first button of "Try a question", with a link to Compare online.
- **Finding a topic among ninety**:
  - **Desktop**: the topics in the sidebar are grouped by book (Purity, Prayer, Zakat, …), each closed to its name and count but the one being read, with a filter above them that searches titles, paths and questions. On the start page, a chip for each book shows only its topics.
  - **Phone**: a row of book chips and a filter at the head of the topics list.
  - **fiqhboard.com**: in Compare online each book folds to its name and count; the one being read stays open.
- **One more topic, 17 more questions**, every position quoted from the school's own text with volume and page:
  - **New topic**: the sunnas of wuḍūʾ — whether wiping the ears is a sunna or obligatory, whether they take fresh water, and whether the head is wiped once or three times.
  - **Prayer**: whether the takbīrs of moving and the glorification in bowing and prostration are obligatory; whether the hands, knees and feet must touch the ground in prostration; praying behind an openly sinful imam; who comes first to lead; where the imam stands in the funeral prayer.
  - **Zakat**: carrying zakat to another town. **Sacrifice**: when its time begins on the day of sacrifice.
  - **Marriage and divorce**: exchange marriage (shighār); when the wife of a missing man may remarry. **Gifts**: the life-gift (ʿumrā). **Inheritance**: whether the father's mother inherits while the father is alive.
  - **Crimes and punishments**: whether retaliation is only by the sword; a third theft. **War and peace**: the amount of the jizya.
- The titles and leads of twelve topics now name every difference they hold, in English, Turkish and Arabic; the oaths topic and the vows topic now sit in one book, "Oaths and vows". 92 topics, 313 questions, 1252 positions — 1251 checked against the text.

## [0.0.14] — 2026-12-25

- **The desktop window opens much faster.** Each page is now made the first time it is shown, not all nine at start (making the window took about 1.8 s here, now about 0.4 s); the settings file is read once and kept until it changes, instead of being opened hundreds of times at start — on Windows every opening is also checked by the virus scanner.
- **A Windows build that starts at once**: `fiqhboard-…-windows.zip` holds the application as a folder — unzip it and run `fiqhboard\fiqhboard.exe`. The single `…-windows-portable.exe` is still there, but it unpacks about a hundred megabytes into the temporary folder at every start, which is what made it slow. fiqhboard.com's Windows button now points to the zip.
- **Creating the desktop shortcut no longer freezes the window**: it runs in the background, and on Windows makes both shortcuts in a single PowerShell run instead of three.
- **The shortcut keeps its icon at every size.** On Windows the shortcut pointed at an icon inside the folder the portable program unpacks itself into, which Windows deletes on exit, so the large views fell back on an older cached icon. The icon is now copied to fiqhboard's own data folder under a name that carries the version, and Windows' icon cache is refreshed. Create the shortcut again once to get it.
- **One more topic, 20 more questions**, every position quoted from the school's own text with volume and page:
  - **New topic**: the discretionary punishment (taʿzīr) — how many lashes it may reach.
  - **Prayer**: the length of the sunset prayer's time, prayer in a graveyard, what of a woman may be uncovered in prayer, whether the man's knee is covered, the recitation of the solar eclipse prayer, a sale made after the Friday call. **Purity**: wiping over socks that are not leather. **Fasting**: the siwāk after midday, abstaining for the rest of the day when an excuse ends. **Zakat**: the alms of the Fiṭr to a poor dhimmī. **Hajj**: whether the talbiya is needed to enter iḥrām.
  - **Marriage and divorce**: answering a wedding-feast invitation, the mourning of a widow of the People of the Book, the inheritance of a wife divorced in her husband's final illness. **Sales**: the buy-back (ʿīna). **Oaths**: whether the three days of fasting are consecutive. **Inheritance**: heirs of different non-Muslim religions. **Fixed punishments**: stoning a married dhimmī, stealing a free child.
- The titles and leads of seventeen topics now name every difference they hold, in English, Turkish and Arabic. One more verse as evidence (24:31). 91 topics, 296 questions, 1184 positions — 1183 checked against the text.

## [0.0.13] — 2026-12-25

- **Three more topics, 37 more questions**, every position quoted from the school's own text with volume and page:
  - **New topics**: highway robbery (does the punishment follow the crime, or may the ruler choose), sunna and innovated divorce (three at once, taking her back after a divorce in menstruation), and bequests (a boy's bequest, a bequest to the killer).
  - **Prayer**: the length of stay that ends shortening, the opening supplication, how one sits for the final tashahhud, following a seated imam, the prostration of Ṣād, an obligatory prayer inside the Kaʿba, the shape of the grave. **Zakat**: paying before the year is out, the alms of the Fiṭr for a non-Muslim slave. **Fasting**: the very old who cannot fast, six days of Shawwāl, which mosque a man's iʿtikāf needs. **Sacrifice**: how old the sheep must be.
  - **Sales**: a sale by handing over without words, the ʿarāyā, a gift before it is handed over. **Food**: the fetus in a slaughtered animal, animals fed on filth. **Marriage**: marrying another man's slave woman, the dower after seclusion. **Divorce**: the believing slave in the ẓihār expiation. **Oaths**: how much wheat feeds the poor. **Freeing slaves**: selling the mudabbar.
  - **Crimes**: a free man killed for a slave. **Fixed punishments**: how many confessions to fornication, the smell of wine, theft from the treasury and between spouses, the apostate's time to repent. **War**: the slain man's gear. **Judgement**: non-Muslim witnesses, the blind witness.
- The titles and leads of twenty-five topics now name every difference they hold, in English, Turkish and Arabic.
- Five more verses as evidence. 90 topics in seventeen sections, 276 questions, 1104 positions — 1103 checked against the text.
- **The window fits a laptop screen**: the Diagrams and Scholars pages put their controls on two rows, so the window no longer has to be over 1,500 pixels wide; on the start page a long Arabic title wraps inside its card and the six figures share one row.
- **The desktop icon has rounded corners**, as an app icon should; the phone keeps its square, which the launcher shapes itself.
- **fiqhboard.com** points macOS to `pip install fiqhboard`, since the portable builds are for Windows and Linux.

## [0.0.12] — 2026-12-24

- **Eight more topics, 38 more questions**, every position quoted from the school's own text with volume and page:
  - **New topics**: bankruptcy (may the seller take back his goods — in life and after death), equality in marriage (lineage, wealth), the ʿaqīqa (its ruling, how many for a boy), trade goods (the trader who holds his stock), guarantee (may the guarantor be asked first), sharecropping and tending orchards, the wife's sister in the waiting period, and false accusation (pardon, the heirs).
  - **Purity**: the basmala of wuḍūʾ, washing the hands on waking, a pregnant woman's blood. **Prayer**: the words of the opening takbīr, the first tashahhud, how the witr is prayed, raising the hands in the Eid takbīrs, a woman leading women, the martyr's funeral prayer.
  - **Zakat**: wealth gained during the year, mixed herds, mixing outside livestock. **Fasting**: the traveller, the one insane all month. **Hajj**: tamattuʿ and qirān for the people of Mecca, perfume after the first release.
  - **Marriage**: the words that make a marriage, the marriage that makes lawful (taḥlīl), the parting gift (mutʿa), housing and maintenance of the irrevocably divorced wife. **Divorce**: the waiting period of a woman whose periods stopped. **Crimes**: the expiation for deliberate killing. **Fixed punishments**: paying for stolen goods after the cutting. **Judgement**: the judge's own knowledge.
- The titles and leads of thirty-four topics now name every difference they hold, in English, Turkish and Arabic.
- Six more verses as evidence. 87 topics in seventeen sections, 239 questions, 956 positions — 955 checked against the text.
- **One icon everywhere**: the desktop window, the Windows, macOS and Linux applications, the desktop shortcut, the README and fiqhboard.com now use the phone app's icon — فقه in gold inside a twelve-point rosette on night lapis — drawn by the same code at every size.

## [0.0.11] — 2026-12-24

- **Eight more topics, 33 more questions**, every position quoted from the school's own text with volume and page, the notes saying only what the passage says:
  - **New topics**: vows (vowing all one's wealth), ẓihār (intimacy by night during the two months' fast), freeing slaves (which relative is freed by ownership), usurpation (land lost in the usurper's hands), coming of age (the age when no sign has appeared), hire (a wage for teaching the Qurʾān), the fifty oaths of qasāma (do they bring retaliation), and voluntary prayer (the tarāwīḥ).
  - **Prayer**: making up a missed prayer at the forbidden times, the least that makes the Friday sermon, praying two rakʿas while the imam preaches, when the witr's qunūt is said, shortening on a journey made for a sin.
  - **Purity**: intimacy after menstruation stops but before the bath, how much impurity is pardoned, tayammum before the prayer's time, wiping the turban.
  - **Zakat**: when the alms of the Fiṭr fall due. **Fasting**: the intention of a voluntary fast, kohl. **Hajj**: how much of the head the shaving takes. **Sacrifice**: seven sharing a camel or a cow.
  - **Sales**: how long a stipulated option lasts, reselling before possession. **Food**: the hyena. **Marriage**: annulling for madness, leprosy or vitiligo. **Divorce**: a boy's divorce.
  - **Crimes**: killing with a heavy blunt object, blood-money in silver. **Fixed punishments**: drinks other than grape wine, the apostate's estate. **Judgement**: a woman as judge, a slave's testimony.
- The titles and leads of twenty-five topics now name every difference they hold, in English, Turkish and Arabic.
- Seven more verses as evidence. 79 topics in seventeen sections, 201 questions, 804 positions — 803 checked against the text.
- **fiqhboard.com**: a new start page — the comparison in numbers read live from the data, a passage from each school's book side by side, the drawings, the downloads for every platform, a light and a dark theme, and the site in nineteen languages.

## [0.0.10] — 2026-12-24

- **Drawings at the head of a topic**: faceless pictograms in the app's lapis and gold, with a caption in English, Turkish and Arabic — the four washings of wuḍūʾ, the postures of the prayer, tayammum, the five times on the sun's path with the one-shadow and two-shadow question, the funeral prayer, the thresholds of zakat, and the days of the Hajj. They live in an optional `figures.json` beside catalog.json, so the data download carries them and older versions simply leave it unread; the validator refuses any SVG with scripts, event handlers or outside links. `Data.figures_for(topic)` in Python, `Data::figures_for` in the Rust crate.
- **Twelve more topics, 23 more questions**, every position quoted from the school's own text with volume and page:
  - **Prayer**: the conditions (purity from impurity), making up missed prayers in order, the eclipse prayer (how many bowings, the prayer for rain), the prostration of recitation (is it binding, the second prostration of al-Ḥajj), stillness in bowing and prostration, praying an obligation behind a voluntary prayer, holding the funeral prayer in a mosque.
  - **Purity**: may a menstruating woman recite the Qurʾān.
  - **Food**: fanged beasts of prey. **Sales**: selling a dog, a sale by one with no permission, settling a claim the defendant denies.
  - **Marriage**: may a wife end the marriage when her husband cannot maintain her. **Divorce**: divorce before marriage ("if I marry you…"), release for payment (khulʿ) and the count of divorces, mourning of an irrevocably divorced wife, a boy's custody after separation.
  - **Inheritance**: the shared case (al-mushtaraka). **Crimes**: a father who kills his child. **Judgement**: ruling against an absent defendant. **War and peace**: the horseman's share of the spoils.
- Thirteen more verses as evidence. 71 topics, 168 questions, 672 positions.
- **Mobile icon**: the word فقه is drawn as one joined word, with no dots or knots over it, so it no longer looks broken apart on a phone's home screen.

## [0.0.9] — 2026-12-24

- **Thirty-eight more topics, 71 more questions, from every section of the books**: each position quoted from the school's own text with volume and page (al-Qudūrī, al-Hidāya, Radd al-Muḥtār; Mukhtaṣar Khalīl; al-Minhāj, Tuḥfat al-Muḥtāj; al-ʿUmda, Kashshāf al-Qināʿ), notes saying only what the passage says.
  - **Purity**: water (a little water and an impurity, used water, the dog's vessel), impurities (tanning, semen, the urine of edible animals, washing with other liquids), menstruation and childbirth bleeding (least, most, purity between, nifās).
  - **Prayer**: times (end of noon, dawn early or in the light), the call (tarjīʿ, the iqāma, calling before dawn), pillars (last tashahhud, blessing the Prophet ﷺ, the salām, qunūt at dawn), the prostration of forgetfulness, witr and the Eids, congregation and the Friday number, Friday in a village, a boy leading, the traveller (distance, shortening, joining), the funeral prayer (the Fātiḥa, the absent dead), abandoning the prayer.
  - **Zakat**: crops and mines. **Hajj**: intimacy after ʿArafa, the penalty for game. **Oaths**: the false oath about the past, expiating before breaking. **Food**: sea creatures, horses, the name of Allah at slaughter; **hunting**: a dog that ate from the catch.
  - **Sales**: the option of the session, selling the unseen, pre-emption for a neighbour, partnership in labour, taking back a gift, liability for a loan and a pledge, a lease when a party dies, lost property, reviving dead land, paying ahead in a forward sale, transferring a debt.
  - **Marriage**: the least dower, how much nursing forbids. **Divorce**: divorce under coercion, the oath of abstinence, the separation after liʿān. **Inheritance**: returning the surplus, the wider kin, the killer by mistake. **Crimes**: the blood-money of a dhimmī. **Fixed punishments**: theft, exile for fornication, the apostate woman. **Judgement**: one witness and an oath. **War and peace**: from whom the jizya is taken.
- Forty-one more verses as evidence. 59 topics, 145 questions, 580 positions — 579 checked against the text; the start page counts sixteen sections.
- **Release: a macOS build that GitHub cannot start no longer holds back PyPI, npm and the other downloads** (v0.0.8's run waited 15 minutes for a macOS runner that never came and published nothing).

## [0.0.8] — 2026-12-23

- **Hajj**: five questions in a first topic — whether ʿumra is owed, whether a woman needs a husband or a mahram, which of ifrād, tamattuʿ and qirān is best, whether the visiting circuit counts without wuḍūʾ, and whether the walk between al-Ṣafā and al-Marwa is a pillar — every position quoted from the school's own text (al-Qudūrī and al-Hidāya; Mukhtaṣar Khalīl and al-Sharḥ al-Kabīr; al-Minhāj; al-ʿUmda and Kashshāf al-Qināʿ), with al-ʿUmda's other Hanbali view on saʿy. Four verses as evidence.
- **Scholars in the Rust crate**: `Data::scholars` (people, teaching links, meetings, each with its passage of the Siyar), `teaching_chain`, `chain`, `ancestors`, `find`; `fiqhboard-rs scholar [NAME] [--chain OTHER]`. The mobile app reads them from here.
- **Scholars page: Export** saves the drawing on screen as a PNG.
- **Folders for the saved questions**: each saved question can go in a folder of the reader's own; the Saved page shows one folder at a time and renames a folder; `fqb bookmark folder TOPIC QUESTION --folder NAME`, `fqb bookmark list --folder NAME`. Exported files carry the folders.
- **Section by section** on the start page and in `fqb stats`: for every section of the books — Purity, Prayer, Zakat, Fasting, Hajj, Sacrifice, Sales, Marriage, Divorce, Inheritance, Crimes and Fixed punishments — how many questions the four agree on and which two schools part most often.
- **Scholars**: on Timeline and Map a year slider and *Play* show the chains spreading year by year; a double click opens a person in a window of their own.
- **The Rust crate reads the decision diagrams** (`Data::diagrams`), for the mobile app.
- **Hajj, second topic**: the time of standing at ʿArafa, the farewell circuit, and whether a pilgrim in iḥrām may marry or give in marriage.
- **ʿItikāf**: whether it needs a fast, and whether a woman may make it in the prayer place of her house.
- **The sacrifice (uḍḥiya)**: whether it is owed, and its last day.
- **Usury (ribā al-faḍl)**: the cause that extends the ḥadīth of the six things — measure and weight with kind, staple and storable, or food.
- **Marriage**: the guardian, the witnesses, and whether a father may marry off his adult virgin daughter without her consent.
- **Divorce**: whether intimacy takes a wife back, and whether the *qurūʾ* of the waiting period are periods of purity or menstruation.
- **Inheritance**: the grandfather with full and paternal brothers.
- **Retaliation**: whether a Muslim is killed for a non-Muslim under protection.
- **Fixed punishments**: the lashes for drinking wine, with al-ʿUmda's other Hanbali report.
- **Long topic titles wrap** instead of pushing the page sideways.
- Every one of these positions is quoted from the school's own text with volume and page, as before; ten new verses as evidence. 21 topics, 74 questions, 296 positions — 295 checked against the text.

## [0.0.7] — 2026-12-15

- **The data comes from the network, as in isnady**: every copy of fiqhboard downloads fiqhboard-data into its own data folder — from the Kotan Tech mirror on GitHub, else from fiqhboard.com/data — and reads it from there. Once a day at start, quietly, or *File → Download the newest data*, or `fqb data update`; `fqb data` says which data is in use. Only the files whose checksum changed are fetched (manifest.json, written with `fqb data manifest`), and the new set must pass the validator before it replaces the old one; without the network the bundled data is read, so the window always opens. New topics now reach every reader without a new version.
- **Fifteen interface languages, as in isnady**: English, Turkish, Arabic, Persian, Urdu, German, French, Spanish, Portuguese, Russian, Indonesian, Malay, Azerbaijani, Uzbek and Bengali; Persian and Urdu, like Arabic, turn the window right to left, and *System* picks the computer's language when fiqhboard has it. The content stays in English, Turkish and Arabic.
- **One line in Actions for each version**: code scanning is a job of the release run, no longer a workflow of its own; every run is titled with the version's commit (`v0.0.7: …`), the same on bayramkotan and the Kotan Tech mirror, which builds the same files and publishes nowhere.
- **Desktop shortcut**: *File → Create desktop shortcut…* (or `fqb shortcut [--no-desktop] [--no-menu]`) puts fiqhboard on the desktop and in the applications menu with its own icon, starting it the way it is installed here — the AppImage, the Windows or macOS application, or the `fiqhboard-gui` command of a pip install. The desktop folder is asked of the system (Masaüstü on a Turkish Linux, OneDrive on Windows); the icon now ships inside the package.
- **npm from the release workflow**: npm is published by npm's trusted publishing after PyPI, as in isnady — no token, no login, no browser approval; only from bayramkotan, never from the Kotan Tech mirror.
- **Two simpler drawings on the Scholars page**, first in the row: *Four schools* — one line of learning from the Prophet ﷺ to each imam, through companionship and study alone, with his students under him — and *One person* — only the chains that run through the person chosen. The other four drawings stay as they were.
- **Zakat**: nine questions in two topics — whose wealth and which (a child's wealth, worn jewellery, gold with silver, debt, working animals), paying it and the alms of the Fiṭr (value, the eight kinds, the measure of wheat, the wife's alms) — every position quoted from the school's own text (al-Qudūrī; Mukhtaṣar Khalīl; al-Minhāj and Tuḥfat al-Muḥtāj; al-ʿUmda and Kashshāf al-Qināʿ). Six new pieces of evidence and the term niṣāb. The topics follow the order of the books: zakat before fasting.
- **Fasting (ṣawm)**: ten questions in three topics — when the month begins and when the intention is made, what breaks the fast and the expiation, making up and redeeming — every position quoted from the school's own text with volume and page (al-Hidāya, al-Qudūrī, Radd al-Muḥtār; Mukhtaṣar Khalīl and al-Sharḥ al-Kabīr; al-Minhāj and Tuḥfat al-Muḥtāj; Kashshāf al-Qināʿ and al-ʿUmda). Ten new pieces of evidence and the terms qaḍāʾ, kaffāra and fidya.

## [0.0.6] — 2026-12-13

The positions checked against the books: every cell gives the volume and page and quotes the passage.

- **135 of the 136 positions reviewed** against the eleven works' texts (OpenITI, release v2025.1.9): each source now gives the page (and the volume, for works in several volumes) of a named printed edition and `quote` — the passage itself, as that edition prints it. Where a cited work did not hold the ruling, the source moved to the one that does (Radd al-Muḥtār for touching and camel meat in the Hanafi school, al-Sharḥ al-Kabīr for rubbing in wudu, Tuḥfat al-Muḥtāj for what does not break wudu in the Shafiʿi school), and a few notes were cut back to what the text says. One position stays a draft: that the Shafiʿis say the basmala aloud is not stated in these editions.
- **Corrections from the texts**: the Hanafi intention in tayammum is *farḍ*, as al-Hidāya calls it; the Maliki raising of the hands and *āmīn* are *mandūb* (a new term, in the Maliki dictionary as well), as Khalīl lists them; the Maliki Fātiḥa note now says the school disputes whether it is due in every rakʿa or in most.
- **The passage in the window**: under each school's source in the drawer, the quoted words in Arabic; the source's tooltip and the Sources page name the edition. `fqb topic TOPIC QUESTION` and `fiqhboard-rs topic` print it too; the PDF, HTML and Markdown exports name each work's edition. The status bar counts the positions checked against the text.
- **The Scholars page** (Ctrl+5): the chains of learning behind the four schools — 55 people from the Prophet ﷺ and nine Companions down to the pupils of the four imams, 90 links of teaching and 9 meetings, every link and meeting quoting al-Dhahabī's *Siyar aʿlām al-nubalāʾ* (volume, page, passage). Four drawings: the generations one under another, the lifetimes on one line of hijri years, a map of the cities and the roads knowledge travelled, and the lineages (nasab) merged where they meet the Prophet's ﷺ. Clicking a person lights up their chains up and down; the panel gives their life, works, teachers and students (drawn small), meetings, lineage and sources. `fqb scholar [NAME] [--chain OTHER]`. New file `scholars.json`, checked by the validator.
- **The Scholars page reads in your language**: on the cards, the timeline and the map the name is in the content language with the Arabic below it (in Arabic, the other way round); the wheel zooms the drawings without Ctrl, and zooming never locks however small the fitted drawing is.
- **fiqhboard.com**: the project's site — the four schools, downloads that always follow the latest release, and *Compare online* (the matrix, the drawer, the glossary, search) — in the 19 interface languages of isnady, right to left for Arabic, Persian and Urdu.
- **Actions**: code scanning moves to its own CodeQL workflow, every run titled with the version (`v0.0.6: CodeQL scan of main`), like the release runs; `tools/bump_version.py` writes that version and `tools/release_check.py` checks it.
- **works.json** names each work's edition (editor, publisher, printing, volumes) and its OpenITI version. The validator accepts `quote`.

## [0.0.5] — 2026-12-12

fiqhboard in Rust: the crate `fiqhboard` on crates.io, with the same version number and the same data as PyPI and npm.

- **The data as a library**: `fiqhboard::Data::bundled()` — the schools, every topic and question with each school's answer, its own term, its basis and its source, the glossary with the schools' own definitions, the works, the evidence and the usul table — compiled in, no file needed at run time; `Data::from_dir` reads a fiqhboard-data folder. Agreement, the groups of schools, the school that stands alone, pairwise statistics, citations, and search with the Python core's folding rules (النية finds النِّيَّة, wajib finds wājib).
- **`fiqhboard-rs`** (`cargo install fiqhboard`): `topics`, `topic TOPIC [QUESTION] [--agree|--differ]`, `term [WORD]`, `search WORDS`, `stats`, `schools`, with `--lang en|tr|ar`, `--json` and `--data FOLDER` — the same answers as `fqb`.
- **One release for all three**: `tools/sync_crate.py` copies the data, LICENSE and README into `rust/`; `tools/bump_version.py` sets the crate's version (Cargo.toml, Cargo.lock, the crates.io badge); `tools/release_check.py` refuses a tag whose crate is out of step; the release workflow runs the crate's tests on bayramkotan and on the Kotan Tech mirror alike. The crate is published from bayramkotan, like PyPI and npm.

## [0.0.4] — 2026-12-12

Nothing lost, nothing that crashes: an audit of the whole application, every finding shown by running it first — and decision diagrams as pictures.

- **Saved questions and settings are never lost.** A `bookmarks.json` or `settings.json` that cannot be read (a half-written file, a sync conflict copy) was read as empty and the next star or setting wrote that emptiness back, taking every saved question and note with it; such a file is now left as it is and the window or `fqb` says why. The window and `fqb` shared one temporary file name, so two writers lost each other's changes (a test with two processes lost most of 800 bookmarks); each writer now stages under its own name behind a lock, and the same test loses none. A note typed on the Saved page no longer brings back a question removed meanwhile.
- **The validator always answers.** A hand-edited data folder with a list where an id belongs, a number where a note belongs or a catalog path with `..` in it raised a traceback before the window could open — on Windows, under `fiqhboard-gui`, no window and no message. Every key's type is checked and each file's checks are guarded: one error line instead. Shaken with 2,700 random wrong values, it never raised.
- **Exports tell the truth.** PDF and PNG said "wrote FILE" when nothing was written; Markdown and HTML were written straight over the target, so a full disk left half an export; a folder given as the target raised a traceback. They are written beside the target and moved over it, and a failure is one line (or a message in the window). A `|` in a note no longer opens a column of its own in Markdown, nor a newline end the row.
- **Decision diagrams as PNG or PDF** — *Export…* on the Diagrams page, or `fqb diagram sahw -o sahw.pdf [--school maliki]`: the whole tree, the PDF cut to the drawing's size.
- **The command line**: `fqb stats --topic` with a misspelt topic printed zeros and succeeded; `--limit 0` was accepted; `--agree`/`--differ` were ignored when a question was named; `fqb db search` on a missing file left an empty database behind. The SQLite file now keeps the diagrams' trees, so anything reading it can draw them.
- **The window**: opening a term while a glossary filter was on said *No term matches*; the topic tree did not mark a topic opened from another page; the empty drawer kept the last row's direction; the start-page charts ignored the text size; the Sources page guessed each school's relied-upon view from the order of catalog.json — it is now marked (`"relied": true`) and checked.
- **Kotan Tech**: the package, LICENSE and About name Kotan Tech. PyPI is published only from `bayramkotan/fiqhboard`; the mirror `kotan-tech/fiqhboard` builds the same tag and makes its own GitHub Release. `tools/release_status.py` shows what PyPI, npm and GitHub carry after a release.

## [0.0.3] — 2026-12-08

The four schools themselves, the prayer, and a Preferences window.

- **The schools page** (Ctrl+4): each imam with his full name, his city, his years, the students who carried the school on and where it is followed today; the four on one timeline of hijri years; and **the sources of law** as a table — the Qur'an, the Sunna, ijmāʿ, the Companion's view, the mursal hadith, qiyās, istiḥsān, maṣlaḥa, ʿurf, the practice of Medina, istiṣḥāb, sadd al-dharāʾiʿ — each school marked *yes · in part · no*, with a note where the school qualifies it (al-Shafi'i's rejection of istiḥsān, the new school on the Companion's view…). From `usul.json`, checked by the validator; `fqb schools` prints the same.
- **The prayer**, a sixth topic: standing and recitation — whether al-Fātiḥa is a pillar (the Hanafis: wājib, not a pillar), whether the follower recites it, the basmala, raising the hands, where the hands are held, āmīn. 6 topics, 34 questions; 8 more verses and hadith; *makrūh* in the glossary, with the Hanafi two ranks.
- **Edit → Preferences** (Ctrl+,), as isnady's: the themes as pictures of the window; the text size and, apart from it, the size of the Arabic (`view.arabic_scale`); the interface and content languages; what the window opens on — the start page or the last question read (`view.start`); the data folder, checking it, saving it as SQLite, and where the settings are kept.
- **Help → Check for updates** (isnady's): asks PyPI and npm, offers whichever copies are installed, shows what is new, and updates each where it is.
- **The release on another account only builds**: the same tag on a copy of the repository runs the check and every build, and leaves the applications as the run's artifacts — no PyPI, no GitHub Release. The run is titled `vX.Y.Z: build` there.

## [0.0.2] — 2026-12-05

The interface, on pilot data.

- **The matrix**: one row per question that every school can answer, the four schools in the columns. Each cell shows the school's answer (each answer in its own colour), its own term in transliteration and Arabic, the basis it rests on — named as the school names its relied-upon view (*al-muftā bihi*, *al-mashhūr*, *al-aṣaḥḥ*, *al-madhhab*) — a mark when the school holds other views, and a *draft* mark. *Show: All · Four agree · Differ*.
- **The evidence drawer**: click a row for each school's note, other views and source, the verses and hadith in Arabic with a translation, and the terms the row uses.
- **The glossary** and **the sources** pages; a topic tree in the sidebar.
- **Content in English, Turkish and Arabic** (right to left, in the bundled Amiri typeface), switched with one click or from View → Content language.
- **Seven themes** (Lapis, Lapis Night, Paper, Slate, Emerald, Midnight, High Contrast) or follow the system; text size with Ctrl + / Ctrl − / Ctrl 0. Settings are kept in `settings.json` in the data folder (`FIQHBOARD_DATA_DIR` to move it).
- **Pilot data**: two topics — the obligatory acts of wudu and what nullifies it, 14 questions — every position a draft whose volume and page are still to be checked. The loader refuses a position that is not a draft without a page, and any term, basis, work or evidence that does not exist.
- **Decision diagrams** (a new page, Ctrl+3): the prostration of forgetfulness as four trees, one per school, each asking in its own terms (a Hanafi wājib, a Maliki emphasised sunna, a Shafi'i abʿāḍ sunna, a Hanbali wājib); the rulings coloured by what they ask for (before or after the salam, make it up, pray again, nothing). Drawn with QGraphicsView, right to left in Arabic, Ctrl + wheel zooms; the layout is in the core (`core/diagram.py`), checked by the validator (`diagrams/<id>.json`), printed by `fqb diagram`. Every branch is a draft.
- **Portable applications** in the release: Windows portable exe, Linux AppImage, macOS (Apple silicon and Intel) zip, built by `packaging/build_app.py` with PyInstaller (as isnady's); a `fiqhboard-portable` folder beside the file keeps the settings there. The application icon in .ico, .icns and .png (`packaging/make_icons.py`).
- **The release check** moved to `tools/release_check.py` (one version everywhere, README status line and badges, the npm README, the CHANGELOG section, the bundled data valid, the interface translated); the release notes carry a download table. The Actions run is titled `vX.Y.Z: release`.
- **`fqb doctor` and `fqb update`** (isnady's `doctor.py`): every copy of fiqhboard on the computer, which one each command starts, and bringing each up to date where it is; Help → Check the installation.
- **Another data folder**: `data.folder` (File → Open a data folder…, `fqb config data.folder PATH`) — a clone of fiqhboard-data, say; it must pass the validator. `tools/build_data_repo.py` writes that repository (data, README with the rules, CONTRIBUTING, a validate workflow).
- **The data as SQLite**: `fqb db build` writes one file with every table and a full-text index folded as isnady folds Arabic (`core/db.py`), for the web and mobile versions and other programs.
- **Tayammum**, a fifth topic (the intention — the four agree, the Hanafis calling it a condition here; dust or any earth; one strike or two; to the wrists or the elbows; how many prayers one tayammum carries). 5 topics, 28 questions.
- **The glossary grows** to 29 terms: method (qiyās, istiḥsān, maṣlaḥa mursala, ʿurf, istiṣḥāb, sadd al-dharāʾiʿ, the practice of Medina, the Companion's view), the ranks (ẓāhir al-riwāya, al-mashhūr, al-aṣaḥḥ, riwāya), rukhṣa, janāba, tayammum; each with its Arabic root and related terms, and the schools' own senses (al-Shafi'i's rejection of istiḥsān, the Maliki use of maṣlaḥa and Medina's practice…). A filter by kind: rulings, concepts, method and ranks.
- **A school's term explained where it is read**: hover over it in a cell for its definition and its sense in that school.
- **Export to PNG** (the whole matrix, without the controls; `fqb export … -f png`); every export now ends with the list of the works it cites and the note that the agreement of the four is not ijmāʿ.
- **Saved questions to and from a file**: Export… / Import… on the Saved page, `fqb bookmark export|import FILE`.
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
