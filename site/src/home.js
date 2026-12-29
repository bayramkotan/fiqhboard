// The start page: a live row from the data, the four schools on one line of years, the books.
const DEMO = [["wudu.obligatory", "niyya"], ["salat.recitation", "fatiha"], ["salat.recitation", "hands"],
              ["wudu.nullifiers", "touch_private"], ["salat.recitation", "amin"]];
let current = 0;

/** The question of the day, as the desktop app and the phone pick it: the same all day, another the next. */
function todayQuestion() {
  const rows = [];
  DATA.topics.forEach((tp) => tp.questions.forEach((q) => rows.push(q)));
  if (!rows.length) return null;
  const now = new Date();
  const day = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000);
  return rows[(day * 97) % rows.length];
}

function demoQuestions() {
  return [todayQuestion()].concat(DEMO.map(([t, q]) => {
    const topic = DATA.topics.find((x) => x.id === t);
    return topic && topic.questions.find((x) => x.id === q);
  })).filter(Boolean);
}

function drawDemo() {
  const qs = demoQuestions();
  const picker = document.querySelector(".picker");
  picker.replaceChildren(el("span", { class: "picker-label" }, t("hero_pick")),
    ...qs.map((q, i) => el("button", { role: "tab", "aria-selected": String(i === current), class: i === 0 ? "today" : null,
      onclick: () => { current = i; drawDemo(); } }, i === 0 ? t("demo_today") : num(i))));
  const q = qs[current];
  document.querySelector(".demo-question").textContent = pick(q.text);
  const colours = answerColours(q);
  const row = document.querySelector(".demo-row");
  row.replaceChildren(...SCHOOLS.map((s) => {
    const p = q.positions[s];
    const [ink, bg] = colours[p.a];
    const term = p.t && termOf(p.t);
    return el("div", { class: "cell", style: `--ink:${ink};--bg:${bg}` },
      el("span", { class: "cell-school" }, schoolName(s)),
      el("span", { class: "cell-answer" }, answerLabel(q, p.a)),
      term ? el("span", { class: "cell-term" }, el("span", { class: "arabic" }, term.ar), " ", term.latin) : null,
      el("span", { class: "cell-basis" }, (DATA.bases[p.b] || {}).latin || p.b));
  }));
  row.classList.remove("fresh"); void row.offsetWidth; row.classList.add("fresh");
  const lone = alone(q);
  const state = document.querySelector(".demo-state");
  const tp = DATA.topics.find((x) => x.questions.includes(q));
  state.replaceChildren(q.agree ? t("cmp_agree") : lone ? t("cmp_alone", { s: schoolName(lone) }) : t("cmp_differ"),
    tp ? el("a", { class: "demo-open", href: `compare.html#topic/${tp.id}/${q.id}` }, t("hero_try") + " →") : null);
}

function drawSchools() {
  const start = 60, end = 260;
  const line = document.querySelector(".timeline");
  const ticks = [];
  for (let y = 80; y <= 240; y += 40) ticks.push(el("span", { class: "tick", style: `--at:${(y - start) / (end - start) * 100}%` }, num(y)));
  line.replaceChildren(...ticks, ...DATA.schools.map((s, i) => el("span", {
    class: "span", style: `--from:${(s.born - start) / (end - start) * 100}%;--to:${(s.died - start) / (end - start) * 100}%;--row:${i}` },
    el("b", {}, pick(s.name)))));
  document.querySelector(".school-list").replaceChildren(...DATA.schools.map((s) => el("article", {},
    el("h3", {}, el("span", { class: "arabic big" }, s.name.ar), LANG === "ar" ? null : el("span", {}, pick(s.name))),
    el("p", { class: "founder" }, pick(s.founder)),
    el("p", { class: "years" }, t("born_died", { b: num(s.born), d: num(s.died) }), ", ", pick(s.city)),
    el("p", {}, pick(s.regions)))));
}

function drawWorks() {
  const works = Object.entries(DATA.works).map(([id, w]) => ({ id, ...w }));
  const column = (title, list) => el("div", { class: "work-col" }, el("h3", {}, title),
    el("ul", {}, ...list.map((w) => el("li", {}, el("span", { class: "arabic" }, w.title_ar || ""),
      el("span", { class: "work-title" }, w.title), el("span", { class: "work-author" }, w.author),
      w.oir ? el("a", { class: "work-oir", href: w.oir_url || `https://openislamicrepo.com/${w.oir}`, target: "_blank", rel: "noopener",
        title: "openislamicrepo.com" }, `OIR ${w.oir} ↗`) : null))));
  document.querySelector(".works").replaceChildren(
    ...SCHOOLS.map((s) => column(schoolName(s), works.filter((w) => w.school === s))),
    column(t("comparative"), works.filter((w) => !w.school)));
}

/** The figures under the hero, counted from the data. */
function drawFigures() {
  let questions = 0, positions = 0, quoted = 0;
  for (const tp of DATA.topics) for (const q of tp.questions) {
    questions += 1;
    for (const p of Object.values(q.positions)) { positions += 1; if (p.q && p.q.length) quoted += 1; }
  }
  const put = (cls, n) => document.querySelectorAll(cls).forEach((e) => { e.textContent = num(n); });
  put(".n-topics", DATA.topics.length); put(".n-questions", questions); put(".n-positions", quoted || positions);
  put(".n-langs", LANGS.length);
}

/** One question's four passages: each school's book, its volume and page, and its own words. */
const PASSAGE = ["salat.acts", "stillness"];
function drawPassages() {
  const tp = DATA.topics.find((x) => x.id === PASSAGE[0]);
  const q = tp && tp.questions.find((x) => x.id === PASSAGE[1]);
  const box = document.querySelector(".passages");
  if (!q || !box) return;
  box.replaceChildren(el("p", { class: "q" }, pick(q.text)), ...SCHOOLS.map((s) => {
    const p = q.positions[s];
    if (!p) return null;
    const words = (p.q && p.q[0]) || "";
    return el("div", { class: "passage" },
      el("span", { class: "who" }, schoolName(s)),
      el("p", { class: "words", lang: "ar" }, words.length > 180 ? words.slice(0, 180).replace(/\s+\S*$/, "") + " …" : words),
      el("span", { class: "cite" }, answerLabel(q, p.a), " · ", p.src || ""));
  }));
}

/** The drawings: one plate, the others as small buttons beneath it. */
let plate = 0;
function drawPlate() {
  const figs = DATA.figures || [];
  const art = document.querySelector(".plate-art");
  if (!figs.length || !art) { const f = document.querySelector(".plate"); if (f) f.closest(".feature").hidden = true; return; }
  const f = figs[plate % figs.length];
  art.innerHTML = f.svg;                       // the validator refuses scripts, handlers and outside links in figures
  document.querySelector(".plate-cap").textContent = pick(f.caption);
  document.querySelector(".plate-pick").replaceChildren(...figs.map((g, i) => {
    const b = el("button", { type: "button", role: "tab", "aria-selected": String(i === plate % figs.length),
      "aria-label": pick(g.caption).split(":")[0], onclick: () => { plate = i; drawPlate(); } });
    b.innerHTML = g.svg;
    return b;
  }));
}

function draw() {
  if (!DATA) return;
  drawFigures(); drawDemo(); drawPassages(); drawPlate(); drawSchools(); drawWorks();
}

// light or dark, remembered; the colours of the answers follow
document.querySelectorAll(".theme").forEach((b) => b.addEventListener("click", () => {
  const dark = !isDark();
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  try { localStorage.setItem("fiqhboard.theme", dark ? "dark" : "light"); } catch (e) { /* private window */ }
  draw();
}));

// pip · cargo · npm, a tab each
document.querySelectorAll(".pkg-tabs button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll(".pkg-tabs button").forEach((x) => x.setAttribute("aria-selected", String(x === b)));
  document.querySelectorAll(".pkg[data-pkg]").forEach((x) => { x.hidden = x.dataset.pkg !== b.dataset.pkg; });
}));

// a click outside the language menu closes it
document.addEventListener("click", (e) => {
  document.querySelectorAll(".lang-pick[open]").forEach((d) => { if (!d.contains(e.target)) d.open = false; });
});

document.querySelectorAll(".copy").forEach((b) => b.addEventListener("click", async () => {
  const code = b.parentElement.querySelector("code").textContent;
  try { await navigator.clipboard.writeText(code); b.textContent = t("copied"); setTimeout(() => { b.textContent = t("copy"); }, 1600); }
  catch (e) { /* no clipboard: the text is still there to select */ }
}));

// The downloads always point at the latest release: the exact files when GitHub answers, the release page if not.
const REPOS = ["kotan-tech/fiqhboard", "bayramkotan/fiqhboard"];
async function latestRelease() {
  try {
    const cached = JSON.parse(sessionStorage.getItem("fiqhboard.release") || "null");
    if (cached && Date.now() - cached.at < 3600e3) return cached.release;
  } catch (e) { /* no storage */ }
  for (const repo of REPOS) {
    try {
      const r = await fetch(`https://api.github.com/repos/${repo}/releases/latest`, { headers: { Accept: "application/vnd.github+json" } });
      if (!r.ok) continue;
      const j = await r.json();
      if (!j.assets || !j.assets.length) continue;
      const release = { tag: j.tag_name, page: j.html_url,
        assets: j.assets.map((a) => ({ name: a.name, url: a.browser_download_url, size: a.size })) };
      try { sessionStorage.setItem("fiqhboard.release", JSON.stringify({ at: Date.now(), release })); } catch (e) { /* no storage */ }
      return release;
    } catch (e) { /* offline or rate-limited: try the next */ }
  }
  return null;
}

async function fillDownloads() {
  const release = await latestRelease();
  if (!release) return;                       // the links keep pointing at the latest release page
  document.querySelectorAll(".latest-version").forEach((e) => { e.textContent = release.tag.replace(/^v/, ""); });
  document.querySelectorAll("[data-asset]").forEach((a) => {
    const asset = release.assets.find((x) => x.name.endsWith(a.dataset.asset) && x.name !== "fiqhboard-" + a.dataset.asset)
      || release.assets.find((x) => x.name.endsWith(a.dataset.asset));
    if (!asset) { a.href = release.page; return; }
    a.href = asset.url;
    if (a.classList.contains("os-btn")) return;   // the hero's buttons keep their words
    a.textContent = asset.name;
    a.append(el("span", { class: "size" }, `  ${num((asset.size / 1048576).toFixed(0))} MB`));
  });
}

wireLang(draw);
loadData().then(draw);
fillDownloads();
