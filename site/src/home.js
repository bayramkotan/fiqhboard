// The start page: a live row from the data, the four schools on one line of years, the books.
const DEMO = [["wudu.obligatory", "niyya"], ["salat.recitation", "fatiha"], ["salat.recitation", "hands"],
              ["wudu.nullifiers", "touch_private"], ["salat.recitation", "amin"]];
let current = 0;

function demoQuestions() {
  return DEMO.map(([t, q]) => {
    const topic = DATA.topics.find((x) => x.id === t);
    return topic && topic.questions.find((x) => x.id === q);
  }).filter(Boolean);
}

function drawDemo() {
  const qs = demoQuestions();
  const picker = document.querySelector(".picker");
  picker.replaceChildren(el("span", { class: "picker-label" }, t("hero_pick")),
    ...qs.map((q, i) => el("button", { role: "tab", "aria-selected": String(i === current),
      onclick: () => { current = i; drawDemo(); } }, num(i + 1))));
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
  document.querySelector(".demo-state").textContent = q.agree ? t("cmp_agree")
    : lone ? t("cmp_alone", { s: schoolName(lone) }) : t("cmp_differ");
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
      el("span", { class: "work-title" }, w.title), el("span", { class: "work-author" }, w.author)))));
  document.querySelector(".works").replaceChildren(
    ...SCHOOLS.map((s) => column(schoolName(s), works.filter((w) => w.school === s))),
    column(t("comparative"), works.filter((w) => !w.school)));
}

function draw() {
  if (!DATA) return;
  drawDemo(); drawSchools(); drawWorks();
}

document.querySelectorAll(".copy").forEach((b) => b.addEventListener("click", async () => {
  const code = b.parentElement.querySelector("code").textContent;
  try { await navigator.clipboard.writeText(code); b.textContent = t("copied"); setTimeout(() => { b.textContent = t("copy"); }, 1600); }
  catch (e) { /* no clipboard: the text is still there to select */ }
}));

wireLang(draw);
loadData().then(draw);
