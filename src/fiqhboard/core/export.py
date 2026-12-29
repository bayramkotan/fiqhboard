"""A topic (or one of its questions) as a document: Markdown, or HTML (which the window and `fqb export` turn into
PDF with Qt, so Arabic is joined and set right to left as on the screen — the way isnady exports).

The document is in one language, the content language chosen: its headings too, from the small table below.
Every position carries its source; a draft says so. Qt-free.
"""

import html

from fiqhboard import __version__
from fiqhboard.core import compare, oir
from fiqhboard.core.data import SCHOOL_IDS, Data, Topic, checked, cite, pick

WORDS = {
    "school": {"en": "School", "tr": "Mezhep", "ar": "المذهب"},
    "answer": {"en": "Answer", "tr": "Cevap", "ar": "الجواب"},
    "term": {"en": "Own term", "tr": "Kendi terimi", "ar": "مصطلحه"},
    "basis": {"en": "Basis", "tr": "Dayanak", "ar": "المعتمد"},
    "source": {"en": "Source", "tr": "Kaynak", "ar": "المصدر"},
    "evidence": {"en": "Evidence", "tr": "Deliller", "ar": "الأدلة"},
    "other": {"en": "Other view", "tr": "Diğer görüş", "ar": "قول آخر"},
    "agree": {"en": "The four schools agree.", "tr": "Dört mezhep aynı görüşte.", "ar": "اتفق المذاهب الأربعة."},
    "differ": {"en": "The schools differ.", "tr": "Mezhepler ayrılıyor.", "ar": "اختلفت المذاهب."},
    "unchecked": {"en": "volume and page to be checked", "tr": "cilt ve sayfa doğrulanacak",
                  "ar": "يُتحقق من الجزء والصفحة"},
    "sources": {"en": "Sources", "tr": "Kaynaklar", "ar": "المصادر"},
    "died": {"en": "d. {y} AH", "tr": "ö. {y} h.", "ar": "ت {y} هـ"},
    "ijma": {"en": "Where the four schools agree, that is the agreement of the four schools — not ijmāʿ, which is "
                   "named only where a source claims it.",
             "tr": "Dört mezhebin aynı görüşte olduğu yerde bu, dört mezhebin ittifakıdır — icmâ değildir; icmâ "
                   "yalnızca bir kaynak onu iddia ediyorsa anılır.",
             "ar": "اتفاق المذاهب الأربعة ليس إجماعًا؛ لا يُذكر الإجماع إلا حيث حكاه مصدر."},
    "footer": {"en": "From fiqhboard {v}. For learning, not fatwa: for your own situation, ask a qualified scholar.",
               "tr": "fiqhboard {v} ile hazırlandı. Öğrenmek içindir, fetva değildir: kendi durumunuz için ehil bir "
                     "âlime danışın.",
               "ar": "من fiqhboard {v}. للتعلم لا للفتوى: اسأل عالمًا مؤهلًا عن حالتك."},
}


def w(key: str, lang: str, **kw) -> str:
    return pick(WORDS[key], lang).format(**kw)


def _term(data: Data, term_id, lang: str) -> str:
    if not term_id:
        return ""
    g = data.glossary[term_id]
    return g["ar"] if lang == "ar" else f"{g['latin']} ({g['ar']})"


def _basis(data: Data, basis_id: str, lang: str) -> str:
    b = data.bases.get(basis_id) or {}
    return b.get("ar", "") if lang == "ar" else b.get("latin", "")


def cited_works(data: Data, topic: Topic, question: str | None = None) -> list[dict]:
    """The works the exported rows cite, oldest author first."""
    ids = []
    for q in _questions(topic, question):
        for s in SCHOOL_IDS:
            p = q.positions[s]
            for view in (p, *p.other):
                for src in view.sources:
                    if src.get("work") in data.works and src["work"] not in ids:
                        ids.append(src["work"])
    return sorted((data.works[i] for i in ids), key=lambda w_: w_["died"])


def _questions(topic: Topic, question: str | None):
    return [q for q in topic.questions if question is None or q.id == question]


def _source(data: Data, p, lang: str) -> str:
    text = cite(data, p.sources)
    return text + ("" if checked(p) else f" ({w('unchecked', lang)})")


# ------------------------------------------------------------------ Markdown
def _md(text: str) -> str:
    """One Markdown table cell or list line: a | would open a column of its own and a newline end the row."""
    return " ".join(str(text or "").split()).replace("|", "\\|")


def write_atomic(path, text: str) -> None:
    """Written beside the target, then moved over it: a full disk leaves the last good export, not half of a new one.
    A missing folder, a full disk or a folder given as the target raise OSError with a plain message."""
    import os
    from pathlib import Path

    path = Path(path)
    if path.is_dir():
        raise IsADirectoryError(f"{path} is a folder; give a file name")
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def markdown(data: Data, topic: Topic, lang: str = "en", question: str | None = None) -> str:
    out = [f"# {pick(topic.title, lang)}", ""]
    if topic.lead:
        out += [pick(topic.lead, lang), ""]
    if data.status == "draft":
        out += [f"> {pick(data.note, lang)}", ""]
    names = {s: pick(data.school(s)["name"], lang) for s in SCHOOL_IDS}
    for q in _questions(topic, question):
        out += [f"## {_md(pick(q.text, lang))}", "",
                f"*{w('agree' if compare.agreement(q) == compare.AGREE else 'differ', lang)}*", "",
                f"| {w('school', lang)} | {w('answer', lang)} | {w('term', lang)} | {w('basis', lang)} | "
                f"{w('source', lang)} |", "|---|---|---|---|---|"]
        for s in SCHOOL_IDS:
            p = q.positions[s]
            out.append(f"| {_md(names[s])} | {_md(pick(q.answer(p.answer).label, lang))} | "
                       f"{_md(_term(data, p.term, lang))} | {_md(_basis(data, p.basis, lang))} | "
                       f"{_md(_source(data, p, lang))} |")
        out.append("")
        for s in SCHOOL_IDS:
            p = q.positions[s]
            if p.note:
                out.append(f"- **{names[s]}:** {_md(pick(p.note, lang))}")
            for o in p.other:
                out.append(f"- **{names[s]}, {w('other', lang).lower()} ({_basis(data, o.basis, lang)}):** "
                           f"{_md(pick(q.answer(o.answer).label, lang))}" + (f" — {_md(pick(o.note, lang))}" if o.note else ""))
        if q.evidence:
            out += ["", f"**{w('evidence', lang)}**", ""]
            for ev in q.evidence:
                e = data.evidence[ev]
                line = f"- {pick(e['ref'], lang)}: {e['ar']}"
                if lang != "ar" and e.get("text"):
                    line += f" — “{pick(e['text'], lang)}”"
                out.append(line)
        out.append("")
    out += [f"## {w('sources', lang)}", ""]
    for work in cited_works(data, topic, question):
        out.append(f"- {work['author']}, *{work['title']}* ({work['author_ar']}، {work['title_ar']}), "
                   f"{w('died', lang, y=work['died'])}" + (f" — {_md(work['edition'])}" if work.get("edition") else "")
                   + (f" — [OIR {work['oir']}]({oir.url(work['oir'])})" if work.get("oir") else ""))
    out += ["", f"> {w('ijma', lang)}", "", "---", "", f"*{w('footer', lang, v=__version__)}*", ""]
    return "\n".join(out)


# ------------------------------------------------------------------ HTML
CSS = """
body { font-family: 'Segoe UI', 'Inter', 'Noto Sans', sans-serif; color: #18212C; font-size: 10.5pt; }
h1 { font-family: 'Amiri', serif; color: #14304F; font-size: 22pt; margin: 0 0 4pt 0; }
h2 { font-family: 'Amiri', serif; color: #1D4777; font-size: 14pt; margin: 16pt 0 2pt 0; }
.lead { color: #5B6878; }
.draft { background: #F2E2B3; border: 1px solid #A47E24; padding: 5pt 8pt; }
.state { color: #A47E24; font-weight: bold; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; margin-top: 4pt; }
th { background: #E3EBF5; color: #14304F; text-align: start; padding: 4pt 6pt; font-size: 9pt; }
td { border-bottom: 1px solid #D9DFE7; padding: 4pt 6pt; vertical-align: top; font-size: 9.5pt; }
.ar { font-family: 'Amiri', serif; font-size: 13pt; }
.note { color: #18212C; margin: 2pt 0; }
.ev { border-inline-start: 3px solid #A47E24; padding: 2pt 8pt; margin: 4pt 0; background: #F7F4EC; }
.foot { color: #5B6878; font-size: 8.5pt; margin-top: 18pt; }
"""


def _e(text: str) -> str:
    return html.escape(text or "")


def page_html(data: Data, topic: Topic, lang: str = "en", question: str | None = None) -> str:
    rtl = lang == "ar"
    names = {s: pick(data.school(s)["name"], lang) for s in SCHOOL_IDS}
    body = [f"<h1>{_e(pick(topic.title, lang))}</h1>"]
    if topic.lead:
        body.append(f"<p class='lead'>{_e(pick(topic.lead, lang))}</p>")
    if data.status == "draft":
        body.append(f"<p class='draft'>{_e(pick(data.note, lang))}</p>")
    for q in _questions(topic, question):
        state = "agree" if compare.agreement(q) == compare.AGREE else "differ"
        body.append(f"<h2>{_e(pick(q.text, lang))}</h2><p class='state'>{_e(w(state, lang))}</p>")
        rows = "".join(
            f"<tr><td><b>{_e(names[s])}</b></td><td>{_e(pick(q.answer(q.positions[s].answer).label, lang))}</td>"
            f"<td>{_e(_term(data, q.positions[s].term, lang))}</td><td>{_e(_basis(data, q.positions[s].basis, lang))}</td>"
            f"<td>{_e(_source(data, q.positions[s], lang))}</td></tr>" for s in SCHOOL_IDS)
        body.append(f"<table cellpadding='5' cellspacing='0' width='100%'><tr><th>{_e(w('school', lang))}</th><th>{_e(w('answer', lang))}</th>"
                    f"<th>{_e(w('term', lang))}</th><th>{_e(w('basis', lang))}</th><th>{_e(w('source', lang))}</th>"
                    f"</tr>{rows}</table>")
        for s in SCHOOL_IDS:
            p = q.positions[s]
            if p.note:
                body.append(f"<p class='note'><b>{_e(names[s])}:</b> {_e(pick(p.note, lang))}</p>")
            for o in p.other:
                extra = f" — {_e(pick(o.note, lang))}" if o.note else ""
                body.append(f"<p class='note'><b>{_e(names[s])}, {_e(w('other', lang).lower())} "
                            f"({_e(_basis(data, o.basis, lang))}):</b> {_e(pick(q.answer(o.answer).label, lang))}"
                            f"{extra}</p>")
        for ev in q.evidence:
            e = data.evidence[ev]
            tr = f"<br>{_e(pick(e['text'], lang))}" if lang != "ar" and e.get("text") else ""
            body.append(f"<div class='ev'><span class='ar' dir='rtl'>{_e(e['ar'])}</span>{tr}<br>"
                        f"<small>{_e(pick(e['ref'], lang))}</small></div>")
    body.append(f"<h2>{_e(w('sources', lang))}</h2><ul>")
    for work in cited_works(data, topic, question):
        body.append(f"<li>{_e(work['author'])}, <i>{_e(work['title'])}</i> — <span class='ar'>{_e(work['title_ar'])}"
                    f"</span>, {_e(w('died', lang, y=work['died']))}"
                    + (f" — <span class='ar' dir='rtl'>{_e(work['edition'])}</span>" if work.get("edition") else "")
                    + (f" — <a href='{_e(oir.url(work['oir']))}'>OIR {_e(work['oir'])}</a>" if work.get("oir") else "")
                    + "</li>")
    body.append(f"</ul><p class='lead'>{_e(w('ijma', lang))}</p>")
    body.append(f"<p class='foot'>{_e(w('footer', lang, v=__version__))}</p>")
    direction = "rtl" if rtl else "ltr"
    return (f"<!doctype html><html lang='{lang}' dir='{direction}'><head><meta charset='utf-8'>"
            f"<title>{_e(pick(topic.title, lang))}</title><style>{CSS}</style></head>"
            f"<body dir='{direction}'>{''.join(body)}</body></html>")

