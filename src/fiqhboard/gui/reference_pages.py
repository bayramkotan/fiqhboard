"""The glossary (every term with its definition, and what it means in each school) and the sources (the works
each position is taken from, by school, with the author's death year and where each is cited)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget

from fiqhboard.core import stats
from fiqhboard.core.data import SCHOOL_IDS, Data, pick
from fiqhboard.core.i18n import n_, t
from fiqhboard.gui import theme
from fiqhboard.gui.widgets import RIGHT, Segments, arabic, clear, content_css, direction, label, oir_link


class _Page(QWidget):
    language_requested = Signal(str)        # kept for the main window's wiring; the sidebar changes the language
    open_question = Signal(str, str)        # topic, question
    open_book = Signal(str, int, int, str)  # work, volume, page, quote (the Sources page: a work from its start)

    def title(self) -> tuple[str, str]:
        return "", ""

    def lead(self) -> str:
        return ""

    def __init__(self, data: Data, lang: str) -> None:
        super().__init__()
        self.setObjectName("Page")
        self.data, self.lang = data, lang
        self.scroll = QScrollArea()
        self.scroll.setObjectName("Scroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body = QWidget()
        self.body.setObjectName("ScrollBody")
        outer = QVBoxLayout(self.body)
        outer.setContentsMargins(40, 26, 40, 30)
        outer.setSpacing(10)

        title_row = QHBoxLayout()
        latin, ar = self.title()
        title_row.addWidget(label(latin, "PageTitle"))
        title_row.addStretch(1)
        title_row.addWidget(arabic(ar, 20, color=theme.current().gold))
        outer.addLayout(title_row)
        lead = label(self.lead(), "Lead", wrap=True)
        lead.setMaximumWidth(900)
        outer.addWidget(lead)

        controls = QHBoxLayout()
        self.add_controls(controls)
        controls.addStretch(1)
        outer.addLayout(controls)

        self.list = QVBoxLayout()
        self.list.setSpacing(10)
        outer.addLayout(self.list)
        outer.addStretch(1)
        self.scroll.setWidget(self.body)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.scroll)
        self.render()

    def add_controls(self, row: QHBoxLayout) -> None:
        pass

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.render()

    def render(self) -> None:
        raise NotImplementedError

    @staticmethod
    def card() -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("Card")
        box = QVBoxLayout(frame)
        box.setContentsMargins(20, 14, 20, 16)
        box.setSpacing(6)
        return frame, box


KINDS = {
    "taklifi": {"en": "ruling · taklīfī", "tr": "teklîfî hüküm", "ar": "حكم تكليفي"},
    "wadi": {"en": "ruling · waḍʿī", "tr": "vaz'î hüküm", "ar": "حكم وضعي"},
    "concept": {"en": "concept", "tr": "kavram", "ar": "مفهوم"},
    "method": {"en": "method", "tr": "usul", "ar": "منهج"},
}


class GlossaryPage(_Page):
    open_term = Signal(str)
    kind = "all"

    def title(self) -> tuple[str, str]:
        return t("Glossary"), "المصطلحات"

    def lead(self) -> str:
        return t("Each term with a general definition, then — from each school's own dictionary — what the word means "
                 "in that school. A word that means one thing in one school and another in the next, wājib above all, "
                 "is never mapped from one school onto another; a ruling of obligation (taklīfī) is kept apart from a "
                 "declaratory one (waḍʿī) such as a condition.")

    def add_controls(self, row: QHBoxLayout) -> None:
        self.search = QLineEdit()
        self.search.setPlaceholderText(t("Filter terms…"))
        self.search.setClearButtonEnabled(True)
        self.search.setMaximumWidth(340)
        self.search.textChanged.connect(lambda _t: self.render())
        row.addWidget(self.search)
        row.addSpacing(10)
        self.kinds = Segments([("all", t("All")), ("rulings", t("Rulings")), ("concept", t("Concepts")),
                               ("method", t("Method and ranks"))], self.kind)
        self.kinds.changed.connect(self._kind)
        row.addWidget(self.kinds)

    def _kind(self, kind: str) -> None:
        self.kind = kind
        self.render()

    def show_term(self, term_id: str) -> None:
        """Opened from a see-also, a row chip or a search hit: the term is shown whatever filter was on."""
        if self.kind != "all":
            self.kind = "all"
            self.kinds.set_current("all")
        if self.search.text() == term_id:
            self.render()
        else:
            self.search.setText(term_id)

    def render(self) -> None:
        from fiqhboard.core.normalize import normalize

        clear(self.list)
        lang = self.lang
        needle = normalize(self.search.text().strip()) if hasattr(self, "search") else ""
        shown = 0
        for g in self.data.glossary.values():
            senses = [v for st in self.data.school_terms.values() for v in (st.get(g["id"]) or {}).values()]
            haystack = normalize(" ".join([g["id"], g["latin"], g["ar"], *g["def"].values(), *senses]))
            if needle and needle not in haystack:
                continue
            group = "rulings" if g["kind"] in ("taklifi", "wadi") else g["kind"]
            if self.kind != "all" and group != self.kind:
                continue
            frame, box = self.card()
            frame.setLayoutDirection(direction(lang))
            head = QHBoxLayout()
            head.addWidget(label(g["latin"], "CardTitle"))
            head.addWidget(label(pick(KINDS[g["kind"]], lang), "Pill"))
            if g.get("root"):
                root = label(t("root") + "  \u202b" + g["root"] + "\u202c", "Pill")   # the letters right to left
                root.setToolTip(t("The Arabic root of the word"))
                head.addWidget(root)
            head.addStretch(1)
            head.addWidget(arabic(g["ar"], 15, bold=True, color=theme.current().gold))
            box.addLayout(head)
            text = label(pick(g["def"], lang), "CardText", wrap=True)
            text.setStyleSheet(f"QLabel#CardText {{ {content_css(lang, 10)} }}")
            box.addWidget(text)
            for school in SCHOOL_IDS:          # the school's own sense, from its own dictionary
                own = self.data.school_terms[school].get(g["id"])
                if not own:
                    continue
                row = QHBoxLayout()
                row.setSpacing(10)
                name = label(pick(self.data.school(school)["name"], lang), "CardTitle")
                name.setStyleSheet(f"QLabel#CardTitle {{ {content_css(lang, 9, bold=True)} }}")
                name.setFixedWidth(90)
                row.addWidget(name, 0, Qt.AlignmentFlag.AlignTop)
                sense = label(pick(own, lang), "CardText", wrap=True)
                sense.setStyleSheet(f"QLabel#CardText {{ {content_css(lang, 9.5)} }}")
                row.addWidget(sense, 1)
                box.addLayout(row)
            if g.get("see"):
                see = QHBoxLayout()
                see.setSpacing(4)
                see.addWidget(label(t("See also:"), "Hint"))
                for other in g["see"]:
                    o = self.data.glossary.get(other)
                    if not o:
                        continue
                    b = QPushButton(o["latin"])
                    b.setObjectName("Link")
                    b.setCursor(Qt.CursorShape.PointingHandCursor)
                    b.clicked.connect(lambda _=False, x=other: self.open_term.emit(x))
                    see.addWidget(b)
                see.addStretch(1)
                box.addLayout(see)
            self.list.addWidget(frame)
            shown += 1
        if not shown:
            self.list.addWidget(label(t("No term matches."), "Empty"))


class SourcesPage(_Page):
    def title(self) -> tuple[str, str]:
        return t("Sources"), "المصادر"

    def lead(self) -> str:
        return t("The works the positions are taken from: for each school its relied-upon texts and their "
                 "commentaries, and two works of comparative fiqh. Death years are hijri. A position names the work, "
                 "the volume and the page of the edition named here, and quotes the passage.")

    def render(self) -> None:
        clear(self.list)
        lang = self.lang
        cited = stats.citations(self.data)
        groups = [(s, [w for w in self.data.works.values() if w["school"] == s]) for s in SCHOOL_IDS]
        groups.append((None, [w for w in self.data.works.values() if not w["school"]]))
        for school, works in groups:
            if not works:
                continue
            frame, box = self.card()
            head = QHBoxLayout()
            if school:
                s = self.data.school(school)
                name, name_ar = pick(s["name"], lang), s["name"]["ar"]
                own = [b for b in self.data.bases.values() if b.get("school") == school]
                relied = next((b for b in own if b.get("relied")), None)    # marked in catalog.json, never guessed
            else:
                name, name_ar, relied = t("Comparative fiqh"), "الفقه المقارن", None
            title = label(name, "CardTitle")
            title.setStyleSheet(f"QLabel#CardTitle {{ {content_css(lang, 12, bold=True)} }}")
            head.addWidget(title)
            if relied:
                head.addWidget(label(t("relied-upon view: {latin} · {ar}", latin=relied["latin"], ar=relied["ar"]),
                                     "Pill"))
            head.addStretch(1)
            head.addWidget(arabic(name_ar, 14, bold=True, color=theme.current().gold))
            box.addLayout(head)
            for w in sorted(works, key=lambda w: w["died"]):
                row = QHBoxLayout()
                row.addWidget(label(t("{title} — {author} (d. {died} AH)", title=w["title"], author=w["author"],
                                      died=w["died"]), "CardText"))
                row.addStretch(1)
                row.addWidget(arabic(f"{w['title_ar']} — {w['author_ar']}", 12.5, color=theme.current().ink))
                read = QPushButton(t("Read the book ↗"))
                read.setObjectName("Link")
                read.setCursor(Qt.CursorShape.PointingHandCursor)
                read.clicked.connect(lambda _c=False, wid=w["id"]: self.open_book.emit(wid, 0, 0, ""))
                row.addWidget(read)
                link = oir_link(w)
                if link:
                    row.addWidget(link)
                box.addLayout(row)
                if w.get("edition"):
                    edition = arabic(w["edition"], 10.5, color=theme.current().muted)
                    edition.setAlignment(RIGHT)
                    edition.setToolTip(t("The edition the volume and page numbers refer to"))
                    box.addWidget(edition)
                places = cited.get(w["id"], [])
                if places:
                    box.addWidget(self._citations(w["id"], places))
                else:
                    box.addWidget(label(t("not cited yet"), "Hint"))
            self.list.addWidget(frame)

    def _citations(self, work: str, places: list) -> QWidget:
        """'cited in 9 positions ▸' — opens to the questions, each a link to its row."""
        holder = QWidget()
        lay = QVBoxLayout(holder)
        lay.setContentsMargins(0, 0, 0, 6)
        lay.setSpacing(2)
        questions = []
        for topic, question, _school in places:
            if (topic, question) not in questions:
                questions.append((topic, question))
        toggle = QPushButton(n_("cited in {n} position ▸", "cited in {n} positions ▸", len(places)))
        toggle.setObjectName("Link")
        toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        links = QWidget()
        ll = QVBoxLayout(links)
        ll.setContentsMargins(14, 0, 0, 0)
        ll.setSpacing(0)
        for topic, question in questions:
            tp = self.data.topic(topic)
            q = next(x for x in tp.questions if x.id == question)
            schools = ", ".join(pick(self.data.school(s)["name"], self.lang) for tt, qq, s in places
                                if tt == topic and qq == question)
            b = QPushButton(f"{pick(tp.title, self.lang)} › {pick(q.text, self.lang)}   ({schools})")
            b.setObjectName("Link")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, a=topic, c=question: self.open_question.emit(a, c))
            ll.addWidget(b)
        links.setVisible(False)
        toggle.clicked.connect(lambda: links.setVisible(not links.isVisible()))
        lay.addWidget(toggle)
        lay.addWidget(links)
        return holder
