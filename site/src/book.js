// The books: each work read by chapter and page, as its edition prints it, and opened at the page a position
// cites (book.html#work/volume/page/first words). The texts come from the Open Islamic Repo (openislamicrepo.com), kept in fiqhboard-data: the browser
// downloads a book the first time it is opened, checks it against its SHA-256 and keeps it (Cache Storage), as the
// desktop application keeps it in its data folder. The reading follows core/books.py: "PageV02P135" closes page 135
// of volume 2, "### |" is a heading (one bar per level), "# " opens a paragraph and "~~" continues it.

const MIRROR = "https://raw.githubusercontent.com/kotan-tech/fiqhboard-data/main/";
const CACHE = "fiqhboard-books-1";
const $ = (s) => document.querySelector(s);

let SHELF = [], NAMES = {}, SOURCES = null, BOOK = null, INDEX = 0, MARK = null, HITS = null;
// 0.0.19: the translations made on the site (app/paragraphs.php): who is signed in, the language chosen, what each page has
let ME = null, TR_LANG = "", TR_COUNTS = {};
const TR_CACHE = new Map();
const TR_RTL = ["ar", "fa", "ur", "ps", "ug", "sd", "he", "ku"];
try { TR_LANG = localStorage.getItem("fiqhboard.trlang") || ""; } catch (e) { /* private window */ }

function el(tag, attrs, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null) n.append(k.nodeType ? k : String(k));
  return n;
}

// ---------------------------------------------------------------- folding, as core/normalize.py
const REMOVE = /[\u0610-\u061A\u064B-\u065F\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED\u0640\u0670]/;
const MAP = { "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ئ": "ي", "ی": "ي", "ؤ": "و", "ة": "ه", "ک": "ك" };
/** Letters only, folded, every run of anything else as one space; with each letter's index in the text. */
function squeeze(text) {
  let out = "", where = [], space = false;
  for (let i = 0; i < text.length; i++) {
    let ch = text[i];
    if (REMOVE.test(ch)) continue;
    ch = MAP[ch] || ch;
    if (/\p{L}/u.test(ch)) { out += ch.toLowerCase(); where.push(i); space = false; }
    else if (!space && out) { out += " "; where.push(i); space = true; }
  }
  return [out, where];
}

// ---------------------------------------------------------------- reading the text
function parse(raw) {
  raw = raw.replace(/^\uFEFF/, "");
  const end = raw.indexOf("#META#Header#End#");
  const body = end >= 0 ? raw.slice(end + 17) : raw;
  const pages = [];
  const re = /PageV(\d+)P(\d+)/g;
  let m, start = 0;
  while ((m = re.exec(body))) { pages.push([+m[1], +m[2], start, m.index]); start = m.index + m[0].length; }
  if (body.slice(start).trim()) {
    if (pages.length) pages[pages.length - 1][3] = body.length; else pages.push([1, 1, 0, body.length]);
  }
  const starts = pages.map((p) => p[2]);
  const pageAt = (off) => { let lo = 0, hi = starts.length - 1, ans = 0; while (lo <= hi) { const mid = (lo + hi) >> 1; if (starts[mid] <= off) { ans = mid; lo = mid + 1; } else hi = mid - 1; } return ans; };
  const toc = [];
  const hre = /^###[^\n]*/gm;
  while ((m = hre.exec(body))) {
    const title = headingTitle(m[0]);
    if (title && !title.startsWith("$")) toc.push({ level: headingLevel(m[0]), title, page: pageAt(m.index) });
  }
  return { body, pages, toc };
}

function clean(line) { return line.replace(/\s*\bms\d+\b/g, "").replace(/<\/?[a-zA-Z][^>]*>/g, ""); }
function headingTitle(line) { return clean(line).replace(/^#+\s*/, "").replace(/^\|+\s*/, "").replace(/^AUTO\s*/, "").trim(); }
function headingLevel(line) { const b = line.replace(/^#+\s*/, ""); return Math.max(1, b.length - b.replace(/^\|+/, "").length); }

function blocks(index) {
  const [, , s, e] = BOOK.pages[index];
  let raw = BOOK.body.slice(s, e).replace(/^\s*\|/, "").replace(/\|\s*$/, "");
  const out = [];
  for (let line of raw.split("\n")) {
    line = clean(line).replace(/\s+$/, "");
    if (!line.trim()) continue;
    const last = out[out.length - 1];
    if (line.startsWith("###")) out.push(["h", headingTitle(line)]);
    else if (line.startsWith("~~") && last && last[0] === "p") last[1] += " " + line.slice(2).trim();
    else if (line.startsWith("#")) { const x = line.replace(/^#+/, "").trim(); if (x) out.push(["p", x]); }
    else { const x = line.replace(/^~+/, "").trim(); if (last && last[0] === "p") last[1] += " " + x; else if (x) out.push(["p", x]); }
  }
  return out;
}
const pageText = (i) => blocks(i).map((b) => b[1]).join("\n\n");
const label = (i) => `${BOOK.pages[i][0]}/${BOOK.pages[i][1]}`;
const volumes = () => [...new Set(BOOK.pages.map((p) => p[0]))];

function findPage(vol, page) {
  if (vol) return BOOK.pages.findIndex((p) => p[0] === vol && p[1] === page);
  const i = BOOK.pages.findIndex((p) => p[1] === page && p[0] > 0);       // volume 0: some texts' front matter
  return i >= 0 ? i : BOOK.pages.findIndex((p) => p[1] === page);
}
const severalVolumes = () => volumes().filter((v) => v > 0).length > 1;

/** [page, start, end] of a passage's first words, on the page near or the two either side, else anywhere. */
function locate(words, near) {
  const want = squeeze(words)[0].trim().split(" ").slice(0, 8).join(" ");
  if (!want) return null;
  const n = BOOK.pages.length;
  const order = [near, near - 1, near + 1, near - 2, near + 2].filter((i) => i >= 0 && i < n);
  for (let i = 0; i < n; i++) if (!order.includes(i)) order.push(i);
  for (const i of order) {
    const text = pageText(i);
    const both = text + (i + 1 < n ? "\n\n" + pageText(i + 1) : "");
    const [sq, where] = squeeze(both);
    const at = sq.indexOf(want);
    if (at >= 0 && where[at] < text.length) return [i, where[at], Math.min(text.length, where[Math.min(where.length - 1, at + want.length - 1)] + 1)];
  }
  return null;
}

// ---------------------------------------------------------------- getting the text
async function sources() {
  if (SOURCES) return SOURCES;
  const r = await fetch(MIRROR + "sources/sources.json", { cache: "no-cache" });
  if (!r.ok) throw new Error(r.status);
  SOURCES = (await r.json()).works;
  return SOURCES;
}

async function sha256(bytes) {
  const d = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function fetchText(id, progress) {
  const w = (await sources())[id];
  if (!w) throw new Error("no such book");
  const url = `${MIRROR}sources/${id}/${w.version}`;
  let cache = null;
  try { cache = await caches.open(CACHE); } catch (e) { /* not on file:// or in a private window */ }
  if (cache) {
    const kept = await cache.match(url);
    if (kept) { const buf = await kept.arrayBuffer(); if (await sha256(buf) === w.sha256) return new TextDecoder().decode(buf); }
  }
  const r = await fetch(url);
  if (!r.ok || !r.body) throw new Error(r.status);
  const total = w.bytes || +r.headers.get("Content-Length") || 0;
  const reader = r.body.getReader();
  const parts = []; let done = 0;
  for (;;) {
    const { done: end, value } = await reader.read();
    if (end) break;
    parts.push(value); done += value.length; progress(done, total);
  }
  const buf = new Uint8Array(done); let at = 0;
  for (const p of parts) { buf.set(p, at); at += p.length; }
  if (await sha256(buf) !== w.sha256) throw new Error("the text does not match its checksum");
  if (cache) { try { await cache.put(url, new Response(buf)); } catch (e) { /* storage full */ } }
  return new TextDecoder().decode(buf);
}

// ---------------------------------------------------------------- drawing
function drawShelf(current) {
  const groups = [...SCHOOLS, "", "scholars"];
  $(".shelf").replaceChildren(...groups.map((g) => {
    const works = SHELF.filter((w) => (w.school || "") === g);
    if (!works.length) return null;
    const head = g === "scholars" ? t("bk_scholars") : g ? pick(NAMES[g]) || g : t("bk_comparative");
    return el("div", { class: "group" }, el("p", { class: "group-head" }, head),
      ...works.map((w) => el("a", { href: `#${w.id}`, class: w.id === current ? "on" : null, title: w.edition },
        el("span", {}, w.latin), el("span", { class: "arabic", dir: "rtl" }, w.ar))));
  }));
}

function drawToc() {
  const marks = BOOK.toc.length ? BOOK.toc : volumes().map((v) => ({ level: 1, title: `${t("bk_vol")} ${num(v)}`, page: BOOK.pages.findIndex((p) => p[0] === v) }));
  $(".toc").replaceChildren(...marks.map((h) => el("a", { href: "#", "data-page": h.page, style: `padding-inline-start:${0.5 + (h.level - 1) * 0.9}rem`,
    onclick: (e) => { e.preventDefault(); MARK = null; go(h.page); } }, h.title)));
}

function status(text, bar) {
  $(".page-text").replaceChildren(el("p", { class: "empty" }, text), bar || "");
}

function go(index) {
  index = Math.max(0, Math.min(index, BOOK.pages.length - 1));
  INDEX = index; HITS = null;
  if (MARK && MARK[0] !== index) MARK = null;
  let offset = 0, kids_n = 0;
  const kids = blocks(index).map(([kind, text]) => {
    let node;
    if (MARK) {
      const a = MARK[1] - offset, b = MARK[2] - offset;
      if (b > 0 && a < text.length) node = [text.slice(0, Math.max(0, a)), el("mark", {}, text.slice(Math.max(0, a), Math.min(text.length, b))), text.slice(Math.min(text.length, b))];
    }
    offset += text.length + 2;
    return el(kind === "h" ? "h3" : "p", { "data-n": kids_n++ }, node || text);
  });
  const [v, p] = BOOK.pages[index];
  kids.push(el("p", { class: "folio" }, `— ${num(v)}/${num(p)} —`));
  $(".page-text").replaceChildren(...kids);
  const trail = [];
  for (const h of BOOK.toc) { if (h.page > index) break; while (trail.length && trail[trail.length - 1].level >= h.level) trail.pop(); trail.push(h); }
  $(".trail").textContent = trail.map((h) => h.title).join("  ‹  ");
  $(".vol").value = String(v);
  $(".page-no").value = String(p);
  $(".prev").disabled = index === 0;
  $(".next").disabled = index === BOOK.pages.length - 1;
  document.querySelectorAll(".toc a").forEach((a) => a.classList.remove("on"));
  const here = [...document.querySelectorAll(".toc a")].filter((a) => +a.dataset.page <= index).pop();
  if (here) { here.classList.add("on"); here.scrollIntoView({ block: "nearest" }); }
  const mk = $(".page-text mark");
  if (mk) mk.scrollIntoView({ block: "center" }); else $(".reader").scrollTop = 0;
  history.replaceState(null, "", `#${BOOK.id}/${v}/${p}`);
  drawTranslations();
}

async function open(id, vol, page, words) {
  const w = SHELF.find((x) => x.id === id);
  if (!w) { status(t("bk_choose")); return; }
  drawShelf(id);
  $(".book-title").textContent = w.ar;
  const oir = $(".book-oir");     // the work's permanent page on openislamicrepo.com
  oir.hidden = !w.oir;
  if (w.oir) { oir.href = w.oir_url || `https://openislamicrepo.com/${w.oir}`; oir.textContent = `OIR ${w.oir} ↗`; oir.title = "openislamicrepo.com"; }
  if (!BOOK || BOOK.id !== id) {
    $(".pager").hidden = true; $(".book-find").disabled = true; $(".toc").replaceChildren(); $(".trail").textContent = "";
    const bar = el("progress", { max: 1, value: 0 });
    status(t("bk_opening"), bar);
    let raw;
    try {
      raw = await fetchText(id, (done, total) => {
        bar.max = total || done; bar.value = done;
        $(".page-text .empty").textContent = t("bk_download", { size: `${(done / 1e6).toFixed(1)} / ${((total || done) / 1e6).toFixed(1)} MB` });
      });
    } catch (e) { status(t("bk_failed") + " (" + e.message + ")"); return; }
    BOOK = Object.assign(parse(raw), { id });
    $(".vol").replaceChildren(...volumes().map((v) => el("option", { value: String(v) }, num(v))));
    $(".vol").disabled = volumes().length < 2;
    $(".pager").hidden = false; $(".book-find").disabled = false;
    drawToc();
    loadCounts(id);
  }
  let index = page ? findPage(vol, page) : 0;
  if (index < 0) index = 0;
  MARK = words ? locate(words, index) : null;
  go(MARK ? MARK[0] : index);
}

function search(query) {
  const want = squeeze(query)[0].trim();
  if (!BOOK || !want) return;
  const hits = [];
  for (let i = 0; i < BOOK.pages.length && hits.length < 150; i++) {
    const text = pageText(i);
    const [sq, where] = squeeze(text);
    let at = sq.indexOf(want);
    while (at >= 0 && hits.length < 150) {
      const a = where[Math.max(0, at - 50)] || 0, b = where[Math.min(where.length - 1, at + want.length + 70)];
      hits.push([i, text.slice(a, b + 1).replace(/\n/g, " ")]);
      at = sq.indexOf(want, at + 1);
    }
  }
  HITS = hits;
  $(".page-text").replaceChildren(hits.length ? el("p", { class: "hits-count" }, t("bk_places", { n: num(hits.length) })) : el("p", { class: "empty" }, t("bk_none")),
    ...hits.map(([i, text]) => el("p", { class: "hit" }, el("a", { href: "#", onclick: (e) => { e.preventDefault(); MARK = locate(query, i); go(MARK ? MARK[0] : i); } }, label(i)), " …", text, "…")));
}

// ---------------------------------------------------------------- 0.0.19: the translations
// Under each paragraph, in the language chosen: the approved translation with its translator and reviewer; one's own
// waiting (or not accepted) one, seen by oneself alone; for the editors, the ones waiting, to approve or reject here.
// A paragraph is named by its place on the page (data-n: the reader's own cut, as core/books.py) and by the first
// sixteen hex digits of the SHA-256 of its folded letters, which tells when the Arabic under a translation changed.

async function paraHash(text) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(squeeze(text)[0].trim()));
  return [...new Uint8Array(d)].slice(0, 8).map((b) => b.toString(16).padStart(2, "0")).join("");
}

function langName(code) { return (ME && ME.langs && ME.langs[code]) || code; }

function drawTrBar() {
  const bar = $(".tr-bar");
  if (!ME) { bar.hidden = true; return; }
  bar.hidden = false;
  const all = Object.keys(ME.langs || {}).filter((c) => c !== "ar");
  const first = [...new Set([...(ME.languages || []).filter((c) => c !== "ar"), ...Object.keys(TR_COUNTS).sort((a, b) => TR_COUNTS[b] - TR_COUNTS[a]), LANG])].filter((c) => all.includes(c));
  const opt = (c) => el("option", { value: c, lang: c, selected: c === TR_LANG ? "" : null }, langName(c) + (TR_COUNTS[c] ? ` · ${num(TR_COUNTS[c])}` : ""));
  $(".tr-lang").replaceChildren(el("option", { value: "" }, t("tr_none")), ...first.map(opt), el("option", { disabled: "" }, "──────"),
    ...all.filter((c) => !first.includes(c)).map(opt));
  $(".tr-lang").value = TR_LANG;
}

async function loadCounts(work) {
  if (!ME) return;
  try { const r = await fetch(`/api/tr/langs?work=${encodeURIComponent(work)}`); TR_COUNTS = r.ok ? (await r.json()).langs || {} : {}; } catch (e) { TR_COUNTS = {}; }
  drawTrBar();
}

function pageKey() { const [v, p] = BOOK.pages[INDEX]; return [BOOK.id, v, p]; }

async function pageItems(fresh) {
  const [id, v, p] = pageKey(), key = `${id}/${v}/${p}`;
  if (fresh) TR_CACHE.delete(key);
  if (!TR_CACHE.has(key)) {
    let items = [];
    try {
      const r = await fetch(`/api/tr/page?work=${encodeURIComponent(id)}&vol=${v}&page=${p}`, { credentials: "same-origin", cache: "no-store" });
      if (r.ok) items = (await r.json()).items || [];
    } catch (e) { /* offline: the Arabic alone */ }
    TR_CACHE.set(key, items);
  }
  return TR_CACHE.get(key);
}

function post(path, fields) {
  const f = new FormData();
  for (const [k, v] of Object.entries({ token: ME.token, website_url: "", ...fields })) f.append(k, v);
  return fetch(path, { method: "POST", body: f, credentials: "same-origin" })
    .then(async (r) => { const j = await r.json().catch(() => ({})); if (!r.ok || j.error) throw new Error(j.error || j.message || r.status); return j; });
}

function trMeta(...bits) { return el("p", { class: "tr-meta" }, bits.filter(Boolean).join(" · ")); }

async function drawTranslations() {
  document.querySelectorAll(".page-text .tr").forEach((n) => n.remove());
  if (!ME || !TR_LANG || !BOOK || HITS) return;
  const at = INDEX, lang = TR_LANG, dir = TR_RTL.includes(lang) ? "rtl" : "ltr";
  const items = (await pageItems()).filter((x) => x.lang === lang);
  if (INDEX !== at || TR_LANG !== lang || HITS) return;
  document.querySelectorAll(".page-text .tr").forEach((n) => n.remove());
  const texts = blocks(INDEX);
  for (const node of document.querySelectorAll(".page-text [data-n]")) {
    const n = +node.dataset.n, here = items.filter((x) => x.para === n);
    const approved = here.find((x) => x.status === "approved");
    const own = here.find((x) => x.mine && x.status !== "approved");
    const waiting = ME.can_review ? here.filter((x) => x.status === "pending" && !x.mine) : [];
    const box = el("div", { class: "tr", lang, dir });
    if (approved) {
      box.append(el("p", { class: "tr-text" }, approved.text),
        trMeta(t("tr_by", { name: approved.credit }), approved.reviewer && t("tr_reviewed", { name: approved.reviewer }),
               approved.source === "pd" ? approved.source_note : ""));
      paraHash(texts[n][1]).then((h) => { if (h !== approved.hash) box.append(el("p", { class: "tr-meta tr-warn" }, t("tr_changed"))); });
    }
    if (own) {
      box.append(el("div", { class: `tr-own ${own.status}` }, el("p", { class: "tr-text" }, own.text),
        trMeta(own.status === "rejected" ? t("tr_rejected") : t("tr_pending"), own.note)));
    }
    for (const w of waiting) {
      const note = el("input", { class: "tr-note", maxlength: 1000, placeholder: "…" });
      const act = (decision) => post("/api/tr/review", { id: w.id, decision, note: note.value }).then(() => pageItems(true)).then(drawTranslations)
        .catch((e) => box.append(el("p", { class: "tr-meta tr-warn" }, t("tr_failed", { why: e.message }))));
      box.append(el("div", { class: "tr-own pending tr-review" }, el("p", { class: "tr-text" }, w.text),
        trMeta(t("tr_by", { name: w.credit }), t("tr_waiting"), w.source === "pd" ? w.source_note : ""),
        el("div", { class: "tr-acts" }, note, el("button", { type: "button", class: "tr-btn", onclick: () => act("approve") }, t("tr_approve")),
          el("button", { type: "button", class: "tr-btn quiet", onclick: () => act("reject") }, t("tr_reject")))));
    }
    const acts = el("div", { class: "tr-acts" });
    if (!ME.signed_in) acts.append(el("a", { class: "tr-btn quiet", href: `/signin?next=${encodeURIComponent(location.pathname + location.hash)}` }, t("tr_signin")));
    else if (!ME.verified) acts.append(el("a", { class: "tr-btn quiet", href: "/account" }, t("tr_verify")));
    else acts.append(el("button", { type: "button", class: "tr-btn quiet", onclick: () => openEditor(box, n, (own || approved || {}).text || "", own) },
      own || approved ? t("tr_edit") : t("tr_translate")));
    box.append(acts);
    if (!approved && !own && !waiting.length) box.classList.add("empty");
    node.after(box);
  }
}

function openEditor(box, n, text, own) {
  const lang = TR_LANG, dir = TR_RTL.includes(lang) ? "rtl" : "ltr";
  box.classList.remove("empty");
  box.querySelectorAll(".tr-acts, .tr-edit").forEach((x) => x.remove());
  const ta = el("textarea", { rows: 4, dir, lang, maxlength: 6000, "aria-label": t("tr_translate") });
  ta.value = text;
  const pd = own && own.source === "pd";
  const note = el("input", { class: "tr-note", maxlength: 300, placeholder: t("tr_pd_ph"), value: pd ? own.source_note : "", hidden: pd ? null : "" });
  const src = (v, label, on) => el("label", {}, el("input", { type: "radio", name: `tr-src-${n}`, value: v, checked: on ? "" : null,
    onchange: () => { note.hidden = v !== "pd"; } }), " ", label);
  const rights = el("input", { type: "checkbox" });
  const err = el("p", { class: "tr-meta tr-warn", hidden: "" });
  const send = el("button", { type: "submit", class: "tr-btn" }, t("tr_send"));
  const form = el("form", { class: "tr-edit", dir: document.documentElement.dir }, ta,
    el("div", { class: "tr-src" }, src("own", t("tr_own"), !pd), src("pd", t("tr_pd"), pd), note),
    el("label", { class: "tr-rights" }, rights, " ", t("tr_rights")), err,
    el("div", { class: "tr-acts" }, send, el("button", { type: "button", class: "tr-btn quiet", onclick: () => drawTranslations() }, t("tr_cancel"))));
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const [id, v, p] = pageKey(), arabic = blocks(INDEX)[n][1];
    const source = form.querySelector(`input[name="tr-src-${n}"]:checked`).value;
    if (!ta.value.trim()) { ta.focus(); return; }
    if (!rights.checked) { rights.focus(); err.hidden = false; err.textContent = t("tr_rights"); return; }
    send.disabled = true;
    try {
      await post("/api/tr/submit", { work: id, vol: v, page: p, para: n, hash: await paraHash(arabic), src: arabic.slice(0, 1200), lang,
                                     text: ta.value, source, source_note: note.value, rights: "1" });
      await pageItems(true);
      drawTranslations();
    } catch (x) { err.hidden = false; err.textContent = t("tr_failed", { why: x.message }); send.disabled = false; }
  });
  box.append(form);
  ta.focus();
}

// ---------------------------------------------------------------- wiring
function readHash() {
  const [id, vol, page, words] = decodeURIComponent(location.hash.slice(1)).split("/");
  if (id) open(id, +vol || 0, +page || 0, words || ""); else { drawShelf(""); status(t("bk_choose")); }
}

$(".prev").addEventListener("click", () => { MARK = null; go(INDEX - 1); });
$(".next").addEventListener("click", () => { MARK = null; go(INDEX + 1); });
$(".vol").addEventListener("change", (e) => { MARK = null; go(BOOK.pages.findIndex((p) => p[0] === +e.target.value)); });
$(".page-no").addEventListener("keydown", (e) => {
  if (e.key !== "Enter") return;
  const i = findPage(severalVolumes() ? +$(".vol").value : 0, +e.target.value);
  if (i >= 0) { MARK = null; go(i); }
});
$(".book-find").addEventListener("keydown", (e) => { if (e.key === "Enter") search(e.target.value); });
document.addEventListener("keydown", (e) => {
  if (!BOOK || HITS || /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
  if (e.key === "ArrowLeft") { MARK = null; go(INDEX + 1); }          // the pages turn as an Arabic book's do
  if (e.key === "ArrowRight") { MARK = null; go(INDEX - 1); }
});
window.addEventListener("hashchange", readHash);

$(".tr-lang").addEventListener("change", (e) => {
  TR_LANG = e.target.value;
  try { localStorage.setItem("fiqhboard.trlang", TR_LANG); } catch (x) { /* private window */ }
  drawTranslations();
});
wireLang(() => { drawShelf(BOOK && BOOK.id); drawTrBar(); drawTranslations(); });
accountMe().then((me) => { ME = me; drawTrBar(); if (BOOK) { loadCounts(BOOK.id); drawTranslations(); } });
fetch("data/books.json").then((r) => r.json()).then((s) => { SHELF = s.works; NAMES = s.schools; readHash(); });
