// fiqhboard.com — the command-line page. data/cli.json is written by tools/build_site.py from the command line
// itself: every command with its options and examples (fiqhboard.cli.reference), and real sessions of fqb run with
// colour, already turned into HTML. The terminal plays them one after another; the catalogue lists the commands.

const $ = (s, root = document) => root.querySelector(s);
let CLI = null;
let playing = true;
let timer = null;

function copyText(button, text) {
  const done = () => {
    button.classList.add("done");
    button.textContent = t("cli_copied");
    setTimeout(() => { button.classList.remove("done"); button.textContent = t("cli_copy"); }, 1400);
  };
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done, () => {});
  } else {
    const area = document.createElement("textarea");
    area.value = text; document.body.append(area); area.select();
    try { document.execCommand("copy"); done(); } catch (e) { /* nothing to do */ }
    area.remove();
  }
}

document.addEventListener("click", (e) => {
  const b = e.target.closest(".copy[data-copy]");
  if (b) copyText(b, b.dataset.copy);
});

// ------------------------------------------------------------------ the terminal
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function tabLabel(command) {
  const words = command.split(/\s+/);
  return words.slice(1, 3).filter((w) => !w.startsWith("-")).join(" ");
}

function show(index, animate) {
  clearTimeout(timer);
  const s = CLI.sessions[index];
  document.querySelectorAll(".term-tabs button").forEach((b, i) => b.setAttribute("aria-selected", String(i === index)));
  const body = $(".term-body");
  body.scrollTop = 0;
  const cmd = el("span", { class: "cmd" });
  const out = el("span", { class: "out" });
  body.replaceChildren(cmd, document.createTextNode("\n"), out);
  const lines = s.html.split("\n");
  if (!animate || reduced) {
    cmd.textContent = s.command;
    out.innerHTML = lines.join("\n");
    if (playing && !reduced) timer = setTimeout(() => show((index + 1) % CLI.sessions.length, true), 7000);
    return;
  }
  const caret = el("span", { class: "caret" });
  let i = 0;
  cmd.after(caret);
  const type = () => {
    cmd.textContent = s.command.slice(0, ++i);
    if (i < s.command.length) { timer = setTimeout(type, 28 + Math.random() * 40); return; }
    timer = setTimeout(() => { caret.remove(); reveal(0); }, 380);
  };
  const reveal = (n) => {
    out.innerHTML = lines.slice(0, n + 1).join("\n");
    if (n + 1 < lines.length) { timer = setTimeout(() => reveal(n + 1), 22); return; }
    if (playing) timer = setTimeout(() => show((index + 1) % CLI.sessions.length, true), 6500);
  };
  type();
}

function drawTerminal() {
  const tabs = $(".term-tabs");
  tabs.replaceChildren(...CLI.sessions.map((s, i) => {
    const b = el("button", { type: "button", role: "tab" }, tabLabel(s.command));
    b.addEventListener("click", () => { playing = false; show(i, false); });
    return b;
  }));
  $(".term-body").addEventListener("wheel", () => { playing = false; clearTimeout(timer); }, { passive: true });
  document.addEventListener("visibilitychange", () => { if (document.hidden) { playing = false; clearTimeout(timer); } });
  show(0, true);
}

// ------------------------------------------------------------------ the catalogue
function card(c) {
  const head = el("div", { class: "cmd-head" },
    el("h3", {}, el("span", { class: "fqb" }, "fqb "), c.name),
    c.aliases.length ? el("span", { class: "aka" }, c.aliases.map((a) => "fqb " + a).join(" · ")) : "");
  const examples = el("ul", { class: "examples" }, ...c.examples.map((e) =>
    el("li", {}, el("code", {}, e.command), el("span", { class: "shows" }, e.shows),
       el("button", { type: "button", class: "copy", "data-copy": e.command, "data-i": "cli_copy" }, t("cli_copy")))));
  const opts = c.options.filter((o) => o.help);
  const details = opts.length ? el("details", {},
    el("summary", { "data-i": "cli_options" }, t("cli_options")),
    el("code", { class: "usage" }, c.usage),
    el("table", { class: "opts" }, el("tbody", {}, ...opts.map((o) => el("tr", {}, el("td", {}, o.name), el("td", {}, o.help)))))) : "";
  const node = el("article", { class: "cmd-card", id: c.name },
    head, el("p", { class: "cmd-summary" }, c.summary), el("p", { class: "cmd-desc" }, c.description), examples, details);
  node.dataset.text = fold([c.name, ...c.aliases, c.summary, c.description, ...c.examples.map((e) => e.command + " " + e.shows)].join(" "));
  return node;
}

function drawCatalogue() {
  const groups = $(".cli-groups");
  const toc = $(".cli-toc");
  const order = [];
  for (const c of CLI.commands) if (!order.includes(c.group)) order.push(c.group);
  groups.replaceChildren(...order.map((g) => {
    const cmds = CLI.commands.filter((c) => c.group === g);
    return el("section", { class: "cli-group", "data-group": g },
      el("h2", {}, cmds[0].group_title), el("div", { class: "group-rule" }), ...cmds.map(card));
  }));
  toc.replaceChildren(...order.flatMap((g) => {
    const cmds = CLI.commands.filter((c) => c.group === g);
    return [el("p", { "data-group": g }, cmds[0].group_title),
            ...cmds.map((c) => el("a", { href: "#" + c.name, "data-cmd": c.name }, c.name))];
  }));
  $(".cli-facts .count").textContent = t("cli_count", { n: num(CLI.commands.length), v: CLI.version });
  if ("IntersectionObserver" in window) {
    const seen = new IntersectionObserver((entries) => {
      for (const e of entries) if (e.isIntersecting) {
        document.querySelectorAll(".cli-toc a").forEach((a) => a.classList.toggle("on", a.dataset.cmd === e.target.id));
      }
    }, { rootMargin: "-90px 0px -70% 0px" });
    document.querySelectorAll(".cmd-card").forEach((n) => seen.observe(n));
  }
}

$(".cli-filter").addEventListener("input", (e) => {
  const want = fold(e.target.value.trim());
  let any = false;
  document.querySelectorAll(".cli-group").forEach((g) => {
    let shown = 0;
    g.querySelectorAll(".cmd-card").forEach((c) => { const ok = !want || c.dataset.text.includes(want); c.hidden = !ok; shown += ok; });
    g.hidden = !shown;
    any = any || shown > 0;
  });
  document.querySelectorAll(".cli-toc a").forEach((a) => { a.hidden = !!want && $("#" + CSS.escape(a.dataset.cmd)).hidden; });
  document.querySelectorAll(".cli-toc p").forEach((p) => { p.hidden = !!want && $(`.cli-group[data-group="${p.dataset.group}"]`).hidden; });
  $(".cli-none").hidden = any;
});

// light or dark, remembered (the terminal stays night either way)
document.querySelectorAll(".theme").forEach((b) => b.addEventListener("click", () => {
  const dark = !isDark();
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  try { localStorage.setItem("fiqhboard.theme", dark ? "dark" : "light"); } catch (e) { /* private window */ }
}));

const refreshCount = () => { if (CLI) $(".cli-facts .count").textContent = t("cli_count", { n: num(CLI.commands.length), v: CLI.version }); };
wireLang(refreshCount);

fetch("data/cli.json").then((r) => r.json()).then((data) => {
  CLI = data;
  drawCatalogue();
  drawTerminal();
  applyLang(LANG, refreshCount);
  if (location.hash) { const n = document.getElementById(location.hash.slice(1)); if (n) n.scrollIntoView(); }
});
