// Compare online: the topics as matrices (a row per question, a column per school), the drawer with each school's
// position in full, the glossary and search. Everything is read from data/fiqhboard.json; nothing is sent anywhere.
const state = { view: "topics", topic: null, question: null, onlyDiffer: false, term: null, query: "" };

function readHash() {
  const [view, a, b] = decodeURIComponent(location.hash.slice(1)).split("/");
  if (view === "glossary") Object.assign(state, { view: "glossary", term: a || null });
  else if (view === "search") Object.assign(state, { view: "search", query: a || "" });
  else if (view === "topic" && a) Object.assign(state, { view: "topics", topic: a, question: b || null });
}

function writeHash() {
  const h = state.view === "glossary" ? `glossary/${state.term || ""}`
    : state.view === "search" ? `search/${state.query}`
    : `topic/${state.topic || ""}${state.question ? "/" + state.question : ""}`;
  history.replaceState(null, "", "#" + encodeURIComponent(h).replace(/%2F/g, "/"));
}

function topic() { return DATA.topics.find((t) => t.id === state.topic) || DATA.topics[0]; }

function drawSide() {
  document.querySelectorAll(".tabs button").forEach((b) =>
    b.setAttribute("aria-selected", String(b.dataset.view === state.view || (state.view === "search" && b.dataset.view === "topics"))));
  const list = document.querySelector(".topic-list");
  if (state.view === "glossary") {
    list.replaceChildren(...DATA.glossary.map((g) => el("a", { href: `#glossary/${g.id}`, class: g.id === state.term ? "on" : "",
      onclick: (e) => { e.preventDefault(); state.term = g.id; draw(); } },
      el("span", { class: "arabic" }, g.ar), el("span", {}, g.latin))));
    return;
  }
  const groups = {};
  for (const tp of DATA.topics) {
    const head = Array.isArray(tp.path[LANG]) ? tp.path[LANG][0] : (Array.isArray(tp.path.en) ? tp.path.en[0] : "");
    (groups[head] = groups[head] || []).push(tp);
  }
  // Each book folds: the one being read stays open, the others close to their name and count.
  const open = state.open || (state.open = new Set());
  list.replaceChildren(...Object.entries(groups).map(([head, topics]) => el("div", {
      class: "group" + (open.has(head) || topics.some((tp) => tp.id === topic().id) ? "" : " closed") },
    el("button", { type: "button", class: "group-head", "aria-expanded": String(open.has(head) || topics.some((tp) => tp.id === topic().id)),
      onclick: (e) => { const g = e.currentTarget.parentElement; const shut = g.classList.toggle("closed");
        e.currentTarget.setAttribute("aria-expanded", String(!shut)); if (shut) open.delete(head); else open.add(head); } },
      head, el("small", {}, num(topics.length))),
    ...topics.map((tp) => el("a", { href: `#topic/${tp.id}`, class: state.view === "topics" && tp.id === topic().id ? "on" : "",
      onclick: (e) => { e.preventDefault(); Object.assign(state, { view: "topics", topic: tp.id, question: null }); draw(); } },
      pick(tp.title), el("small", {}, num(tp.questions.length)))))));
}

function drawBoard() {
  const board = document.querySelector(".board");
  if (state.view === "glossary") return drawGlossary(board);
  if (state.view === "search") return drawSearch(board);
  const tp = topic();
  state.topic = tp.id;
  const rows = tp.questions.filter((q) => !state.onlyDiffer || !q.agree);
  const head = el("div", { class: "board-head" },
    el("h1", {}, pick(tp.title)),
    el("p", { class: "lead" }, pick(tp.lead)),
    el("label", { class: "toggle" }, el("input", { type: "checkbox", checked: state.onlyDiffer,
      onchange: (e) => { state.onlyDiffer = e.target.checked; drawBoard(); } }), t("cmp_only_differ")));
  const table = el("div", { class: "matrix", role: "table" },
    el("div", { class: "mrow mhead", role: "row" }, el("span", { role: "columnheader" }, t("cmp_question")),
      ...SCHOOLS.map((s) => el("span", { role: "columnheader" }, el("span", { class: "arabic" }, DATA.schools.find((x) => x.id === s).name.ar), LANG === "ar" ? null : schoolName(s)))),
    ...rows.map((q) => {
      const colours = answerColours(q);
      const lone = alone(q);
      return el("button", { class: "mrow" + (q.id === state.question ? " on" : ""), role: "row",
        onclick: () => { state.question = q.id; draw(); } },
        el("span", { class: "mq", role: "rowheader" }, pick(q.text),
          el("small", { class: q.agree ? "agree" : "" }, q.agree ? t("cmp_agree") : lone ? t("cmp_alone", { s: schoolName(lone) }) : t("cmp_differ"))),
        ...SCHOOLS.map((s) => {
          const p = q.positions[s];
          const [ink, bg] = colours[p.a];
          const term = p.t && termOf(p.t);
          return el("span", { class: "mc", role: "cell", style: `--ink:${ink};--bg:${bg}` },
            el("b", {}, answerLabel(q, p.a)),
            term ? el("i", {}, el("span", { class: "arabic" }, term.ar), " ", term.latin) : null,
            p.o ? el("em", { class: "other", title: t("cmp_other") }, "+" + num(p.o.length)) : null);
        }));
    }));
  board.replaceChildren(head, table);
}

function drawGlossary(board) {
  const g = termOf(state.term) || DATA.glossary[0];
  state.term = g.id;
  board.replaceChildren(el("div", { class: "term-page" },
    el("p", { class: "arabic huge" }, g.ar),
    el("h1", {}, g.latin),
    g.root ? el("p", { class: "root" }, el("span", { class: "arabic" }, g.root)) : null,
    el("p", { class: "lead" }, pick(g.def)),
    ...SCHOOLS.filter((s) => DATA.own[s] && DATA.own[s][g.id]).map((s) => el("div", { class: "own" },
      el("h3", {}, schoolName(s)), el("p", {}, pick(DATA.own[s][g.id])))),
    g.see && g.see.length ? el("p", { class: "see" }, ...g.see.map((id) => {
      const o = termOf(id);
      return o ? el("a", { href: `#glossary/${id}`, onclick: (e) => { e.preventDefault(); state.term = id; draw(); } }, o.latin) : null;
    })) : null));
  document.querySelector(".drawer").replaceChildren();
}

function drawSearch(board) {
  const words = fold(state.query).split(/\s+/).filter(Boolean);
  const all = (text) => { const f = fold(text); return words.every((w) => f.includes(w)); };
  const flat = (v) => (v && typeof v === "object" ? Object.values(v).flat().join(" ") : v || "");
  const hits = [];
  if (words.length) {
    for (const tp of DATA.topics) for (const q of tp.questions) {
      const hay = [flat(q.text), ...q.answers.map((a) => flat(a.label)), ...Object.values(q.positions).map((p) => flat(p.n))].join(" ");
      if (all(hay)) hits.push(["question", pick(q.text), () => Object.assign(state, { view: "topics", topic: tp.id, question: q.id }), pick(tp.title)]);
    }
    for (const g of DATA.glossary) {
      const own = SCHOOLS.map((s) => flat((DATA.own[s] || {})[g.id])).join(" ");
      if (all(`${g.id} ${g.latin} ${g.ar} ${flat(g.def)} ${own}`)) hits.push(["term", `${g.latin}  ${g.ar}`, () => Object.assign(state, { view: "glossary", term: g.id }), pick(g.def)]);
    }
    for (const [id, e] of Object.entries(DATA.evidence)) {
      if (all(`${id} ${e.ar} ${flat(e.ref)} ${flat(e.text)}`)) hits.push(["evidence", pick(e.ref), null, e.ar]);
    }
  }
  const kind = { question: t("cmp_question"), term: t("cmp_term_kind"), evidence: t("cmp_ev_kind") };
  board.replaceChildren(el("div", { class: "board-head" }, el("h1", {}, state.query),
    el("p", { class: "lead" }, hits.length ? t("cmp_results", { n: num(hits.length) }) : t("cmp_no_results"))),
    el("ul", { class: "hits" }, ...hits.map(([k, title, go, sub]) => el("li", {},
      el("span", { class: "kind" }, kind[k]),
      go ? el("a", { href: "#", onclick: (e) => { e.preventDefault(); go(); document.getElementById("q").value = ""; draw(); } }, title) : el("span", { class: "arabic" }, title),
      el("small", { class: k === "evidence" ? "arabic" : "" }, sub)))));
}

function drawDrawer() {
  const drawer = document.querySelector(".drawer");
  if (state.view !== "topics") { drawer.replaceChildren(); return; }
  const q = topic().questions.find((x) => x.id === state.question);
  if (!q) { drawer.replaceChildren(el("p", { class: "empty" }, t("cmp_pick"))); return; }
  const colours = answerColours(q);
  const view = (p, other) => {
    const [ink, bg] = colours[p.a] || ["inherit", "transparent"];
    const term = p.t && termOf(p.t);
    return el("div", { class: "view" + (other ? " other-view" : "") },
      el("p", { class: "answer", style: `--ink:${ink};--bg:${bg}` }, answerLabel(q, p.a)),
      el("dl", {},
        term ? [el("dt", {}, t("cmp_term")), el("dd", {}, el("span", { class: "arabic" }, term.ar), " ", term.latin)] : null,
        el("dt", {}, t("cmp_basis")), el("dd", {}, (DATA.bases[p.b] || {}).latin || p.b, " ", el("span", { class: "arabic" }, (DATA.bases[p.b] || {}).ar || "")),
        el("dt", {}, t("cmp_source")), el("dd", {}, el("span", { title: (p.ed || []).join("\n") }, p.src), " ", el("span", { class: "status" }, p.st === "reviewed" ? t("cmp_reviewed") : t("cmp_draft"))),
        oirLinks(p.w),
        (p.q || []).map((text, i) => el("dd", { class: "passage-row" }, el("p", { class: "arabic passage", dir: "rtl" }, text),
          p.loc && p.loc[i] ? el("a", { class: "book-link", href: bookHref(p.loc[i], text) }, t("bk_open") + " ↗") : null)),
        p.n ? [el("dt", {}, t("cmp_note")), el("dd", {}, pick(p.n))] : null));
  };
  drawer.replaceChildren(
    el("h2", {}, pick(q.text)),
    ...SCHOOLS.map((s) => {
      const p = q.positions[s];
      return el("section", {}, el("h3", {}, schoolName(s)), view(p, false),
        ...(p.o || []).map((o) => el("div", {}, el("p", { class: "other-head" }, t("cmp_other")), view(o, true))));
    }),
    q.evidence.length ? el("section", { class: "evidence" }, el("h3", {}, t("cmp_evidence")),
      ...q.evidence.map((id) => DATA.evidence[id]).filter(Boolean).map((e) => el("blockquote", {},
        el("p", { class: "arabic quote" }, e.ar),
        LANG !== "ar" && e.text && e.text[LANG] ? el("p", {}, e.text[LANG]) : null,
        el("cite", {}, pick(e.ref))))) : null);
}

/** The page of the book a passage is on, the passage's first words carried along to be marked there. */
/** The quoted works' permanent pages on openislamicrepo.com: "OIR oir-000074 ↗", one per work. */
function oirLinks(works) {
  const found = (works || []).map((id) => DATA.works[id]).filter((w) => w && w.oir);
  if (!found.length) return null;
  return el("dd", { class: "oir-row" }, ...found.map((w) => el("a", { class: "oir-link", href: w.oir_url || `https://openislamicrepo.com/${w.oir}`,
    target: "_blank", rel: "noopener", title: `${w.author}, ${w.title} — openislamicrepo.com` }, `OIR ${w.oir} ↗`)));
}

function bookHref([work, vol, page], quote) {
  const words = (quote || "").split("…")[0].trim().split(/\s+/).slice(0, 8).join(" ");
  return `book.html#${work}/${vol || 0}/${page}` + (words ? `/${encodeURIComponent(words)}` : "");
}

function draw() {
  if (!DATA) return;
  drawSide(); drawBoard(); drawDrawer(); writeHash();
}

document.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => {
  state.view = b.dataset.view; draw();
}));
let typing;
document.getElementById("q").addEventListener("input", (e) => {
  clearTimeout(typing);
  typing = setTimeout(() => {
    state.query = e.target.value.trim();
    state.view = state.query ? "search" : "topics";
    draw();
  }, 160);
});

readHash();
wireLang(draw);
loadData().then(draw);
