// The site's own words. English, Turkish and Arabic here; the other languages in i18n-langs.js.
// Content (questions, answers, notes) comes from the data, which is in English, Turkish and Arabic.
const STRINGS = {
  en: {
    nav_compare: "Compare online", nav_download: "Download", nav_sources: "Sources", nav_github: "GitHub",
    hero_title: "One question, four schools, each in its own words.",
    hero_lead: "fiqhboard puts the Hanafi, Maliki, Shafi'i and Hanbali answers side by side — one row per question, each school's own term, the view it relies on, the book it comes from and the evidence behind it.",
    hero_download: "Download fiqhboard", hero_try: "Compare online",
    hero_pick: "Try a question",
    row_title: "What a row tells you",
    row_colour: "Colour is the answer", row_colour_t: "Schools that give the same answer share a colour. Where the four agree, the row is marked; where one stands alone, you see it at once.",
    row_term: "Each school's own term", row_term_t: "A Hanafi wājib is not a Shafi'i farḍ with another name. Every cell keeps the school's word, in Arabic and transliterated, with its own definition.",
    row_basis: "The view the school relies on", row_basis_t: "al-muftā bihi, al-mashhūr, al-aṣaḥḥ, al-madhhab: the relied-upon view first, the other views of the school beneath it.",
    row_source: "No ruling without a source", row_source_t: "Every position names its book — al-Qudūrī, Khalīl, al-Nawawī, al-Buhūtī — and the verses and hadith behind the question.",
    schools_title: "The four schools",
    born_died: "born {b}, died {d} AH",
    download_title: "Download", download_lead: "Portable: nothing to install. Run it from anywhere, a USB stick included.",
    win: "Windows", latest: "Latest release", linux: "Linux", mac_arm: "macOS, Apple silicon", mac_intel: "macOS, Intel",
    win_note: "Windows may say the publisher is unknown: More info, then Run anyway.",
    linux_note: "Make it executable (chmod +x) and run it.",
    mac_note: "Unzip it and open fiqhboard.app.",
    packages_title: "From a terminal",
    py_note: "The window and the fqb command. fqb update keeps every copy current.",
    rs_note: "The data and the fiqhboard-rs command, for Rust programs.",
    js_note: "The package for JavaScript.",
    copy: "Copy", copied: "Copied",
    sources_title: "The books behind the positions",
    sources_lead: "Each school speaks through its own relied-upon works. Their full Arabic text is kept in the fiqhboard-data repository, page by page, so every position can be checked against its edition.",
    comparative: "Comparative works",
    learning_title: "For learning, not fatwa",
    learning_t: "The data is a pilot. Each position gives the volume and page of its edition and quotes the passage, so that it can be checked. The four schools agreeing here is not ijmāʿ. For a ruling that concerns you, ask a scholar of your school.",
    footer_by: "By Kotan Tech", footer_licence: "MIT License. Arabic set in Amiri (SIL Open Font License).",
    // compare page
    cmp_topics: "Topics", cmp_glossary: "Glossary", cmp_search: "Search questions, terms, evidence",
    cmp_agree: "the four agree", cmp_differ: "they differ", cmp_alone: "{s} stands alone",
    cmp_only_differ: "Only where they differ",
    cmp_pick: "Choose a row to see each school's position in full.",
    cmp_term: "Term", cmp_basis: "Basis", cmp_source: "Source", cmp_note: "Note", cmp_other: "Other view in the school",
    cmp_evidence: "Evidence", cmp_draft: "draft", cmp_reviewed: "reviewed",
    cmp_no_results: "Nothing matches. Try fewer words, or Arabic without vowel marks.",
    cmp_results: "{n} results", cmp_loading: "Loading the data…",
    cmp_question: "Question", cmp_term_kind: "term", cmp_topic: "topic", cmp_ev_kind: "evidence",
    cmp_app: "The desktop application does more: diagrams, statistics, export to PDF, saved questions.",
    lang_label: "Language", content_note: "Questions and answers are shown in English until they are translated.",
  },
  tr: {
    nav_compare: "Çevrimiçi karşılaştır", nav_download: "İndir", nav_sources: "Kaynaklar", nav_github: "GitHub",
    hero_title: "Bir soru, dört mezhep, her biri kendi diliyle.",
    hero_lead: "fiqhboard Hanefî, Mâlikî, Şâfiî ve Hanbelî cevaplarını yan yana koyar: her soru bir satır; her mezhebin kendi terimi, dayandığı görüş, alındığı kitap ve arkasındaki delil.",
    hero_download: "fiqhboard'u indir", hero_try: "Çevrimiçi karşılaştır",
    hero_pick: "Bir soru seçin",
    row_title: "Bir satır size ne söyler",
    row_colour: "Renk cevabın kendisidir", row_colour_t: "Aynı cevabı veren mezhepler aynı renktedir. Dördü birleştiğinde satır işaretlenir; biri tek başına kaldığında hemen görülür.",
    row_term: "Her mezhebin kendi terimi", row_term_t: "Hanefî'nin vâcibi, Şâfiî'nin başka adla farzı değildir. Her hücre mezhebin kelimesini Arapçası ve okunuşuyla, kendi tanımıyla korur.",
    row_basis: "Mezhebin dayandığı görüş", row_basis_t: "Müftâ bih, meşhur, esah, mezheb: önce mezhebin muteber görüşü, altında mezhep içindeki diğer görüşler.",
    row_source: "Kaynaksız hüküm yok", row_source_t: "Her görüş kitabını söyler — Kudûrî, Halîl, Nevevî, Buhûtî — ve sorunun arkasındaki âyet ve hadisleri.",
    schools_title: "Dört mezhep",
    born_died: "doğumu {b}, vefatı {d} h.",
    download_title: "İndir", download_lead: "Taşınabilir: kurulum yok. Her yerden, USB bellekten bile çalışır.",
    win: "Windows", latest: "Son sürüm", linux: "Linux", mac_arm: "macOS, Apple silicon", mac_intel: "macOS, Intel",
    win_note: "Windows yayıncının bilinmediğini söyleyebilir: Ek bilgi, sonra Yine de çalıştır.",
    linux_note: "Çalıştırılabilir yapın (chmod +x) ve çalıştırın.",
    mac_note: "Zip'i açın ve fiqhboard.app'i açın.",
    packages_title: "Terminalden",
    py_note: "Pencere ve fqb komutu. fqb update her kopyayı günceller.",
    rs_note: "Veri ve fiqhboard-rs komutu, Rust programları için.",
    js_note: "JavaScript paketi.",
    copy: "Kopyala", copied: "Kopyalandı",
    sources_title: "Görüşlerin arkasındaki kitaplar",
    sources_lead: "Her mezhep kendi muteber eserleriyle konuşur. Bu eserlerin tam Arapça metni, sayfa sayfa, fiqhboard-data reposunda durur; böylece her görüş kendi baskısıyla karşılaştırılabilir.",
    comparative: "Mukayeseli eserler",
    learning_title: "Öğrenmek için, fetva için değil",
    learning_t: "Veri bir pilottur. Her görüş baskısının cilt ve sayfasını verir ve ilgili metni aktarır; böylece kontrol edilebilir. Burada dört mezhebin birleşmesi icmâ değildir. Sizi ilgilendiren bir hüküm için mezhebinizin bir âlimine danışın.",
    footer_by: "Kotan Tech", footer_licence: "MIT Lisansı. Arapça Amiri ile dizildi (SIL Open Font License).",
    cmp_topics: "Konular", cmp_glossary: "Sözlük", cmp_search: "Soru, terim, delil ara",
    cmp_agree: "dördü birleşiyor", cmp_differ: "ayrılıyorlar", cmp_alone: "{s} tek başına",
    cmp_only_differ: "Yalnız ayrıldıkları yerler",
    cmp_pick: "Her mezhebin görüşünü tam görmek için bir satır seçin.",
    cmp_term: "Terim", cmp_basis: "Dayanak", cmp_source: "Kaynak", cmp_note: "Not", cmp_other: "Mezhep içinde diğer görüş",
    cmp_evidence: "Deliller", cmp_draft: "taslak", cmp_reviewed: "gözden geçirildi",
    cmp_no_results: "Eşleşen yok. Daha az kelime deneyin ya da harekesiz Arapça.",
    cmp_results: "{n} sonuç", cmp_loading: "Veri yükleniyor…",
    cmp_question: "Soru", cmp_term_kind: "terim", cmp_topic: "konu", cmp_ev_kind: "delil",
    cmp_app: "Masaüstü uygulaması daha fazlasını yapar: şemalar, istatistikler, PDF'e aktarma, kaydedilen sorular.",
    lang_label: "Dil", content_note: "Sorular ve cevaplar çevrilene kadar İngilizce gösterilir.",
  },
  ar: {
    nav_compare: "قارن على الشبكة", nav_download: "التنزيل", nav_sources: "المصادر", nav_github: "GitHub",
    hero_title: "مسألة واحدة، ومذاهب أربعة، كلٌّ بلسانه.",
    hero_lead: "يضع fiqhboard أجوبة الحنفية والمالكية والشافعية والحنابلة جنبًا إلى جنب: لكل مسألة سطر، ولكل مذهب مصطلحه، والقول المعتمد عنده، والكتاب الذي نُقل منه، والدليل الذي وراءه.",
    hero_download: "نزّل fiqhboard", hero_try: "قارن على الشبكة",
    hero_pick: "جرّب مسألة",
    row_title: "ما الذي يخبرك به السطر",
    row_colour: "اللون هو الجواب", row_colour_t: "المذاهب التي تتفق في الجواب تشترك في اللون. فإذا اتفق الأربعة عُلِّم السطر، وإذا انفرد أحدهم رأيته في الحال.",
    row_term: "مصطلح كل مذهب", row_term_t: "ليس الواجب عند الحنفية هو الفرض عند الشافعية باسم آخر. كل خانة تحفظ لفظ المذهب بالعربية وبالحروف اللاتينية، مع تعريفه عنده.",
    row_basis: "القول المعتمد في المذهب", row_basis_t: "المفتى به، والمشهور، والأصح، والمذهب: القول المعتمد أولًا، وتحته سائر الأقوال في المذهب.",
    row_source: "لا حكم بلا مصدر", row_source_t: "كل قول يسمّي كتابه — القدوري، وخليل، والنووي، والبهوتي — والآيات والأحاديث التي وراء المسألة.",
    schools_title: "المذاهب الأربعة",
    born_died: "وُلد {b} وتوفي {d} هـ",
    download_title: "التنزيل", download_lead: "محمول: لا يحتاج إلى تثبيت. شغّله من أي مكان، حتى من ذاكرة USB.",
    win: "ويندوز", latest: "آخر إصدار", linux: "لينكس", mac_arm: "ماك، معالج Apple", mac_intel: "ماك، معالج Intel",
    win_note: "قد يقول ويندوز إن الناشر غير معروف: اختر «مزيد من المعلومات» ثم «التشغيل على أي حال».",
    linux_note: "اجعله قابلًا للتنفيذ (chmod +x) ثم شغّله.",
    mac_note: "فك الضغط وافتح fiqhboard.app.",
    packages_title: "من الطرفية",
    py_note: "النافذة والأمر fqb. والأمر fqb update يحدّث كل نسخة.",
    rs_note: "البيانات والأمر fiqhboard-rs، لبرامج Rust.",
    js_note: "حزمة JavaScript.",
    copy: "نسخ", copied: "نُسخ",
    sources_title: "الكتب التي وراء الأقوال",
    sources_lead: "كل مذهب يتكلم بكتبه المعتمدة. ونصوصها العربية الكاملة محفوظة صفحةً صفحة في مستودع fiqhboard-data، ليُراجَع كل قول على طبعته.",
    comparative: "كتب الخلاف",
    learning_title: "للتعلم، لا للفتوى",
    learning_t: "البيانات تجريبية. يذكر كل قول الجزء والصفحة من طبعته وينقل النص ليُراجَع. واتفاق المذاهب الأربعة هنا ليس إجماعًا. وفيما يخصك من الأحكام فاسأل عالمًا من مذهبك.",
    footer_by: "من Kotan Tech", footer_licence: "رخصة MIT. الخط العربي أميري (SIL Open Font License).",
    cmp_topics: "الموضوعات", cmp_glossary: "المصطلحات", cmp_search: "ابحث في المسائل والمصطلحات والأدلة",
    cmp_agree: "اتفق الأربعة", cmp_differ: "اختلفوا", cmp_alone: "انفرد {s}",
    cmp_only_differ: "مواضع الخلاف فقط",
    cmp_pick: "اختر سطرًا لترى قول كل مذهب كاملًا.",
    cmp_term: "المصطلح", cmp_basis: "المعتمد", cmp_source: "المصدر", cmp_note: "تعليق", cmp_other: "قول آخر في المذهب",
    cmp_evidence: "الأدلة", cmp_draft: "مسودة", cmp_reviewed: "مراجَع",
    cmp_no_results: "لا نتائج. جرّب كلمات أقل، أو العربية بلا تشكيل.",
    cmp_results: "{n} نتيجة", cmp_loading: "جارٍ تحميل البيانات…",
    cmp_question: "مسألة", cmp_term_kind: "مصطلح", cmp_topic: "موضوع", cmp_ev_kind: "دليل",
    cmp_app: "تطبيق سطح المكتب يفعل أكثر: المخططات، والإحصاءات، والتصدير إلى PDF، والمسائل المحفوظة.",
    lang_label: "اللغة", content_note: "تُعرض المسائل والأجوبة بالإنجليزية إلى أن تُترجم.",
  },
};

/** The interface languages, as isnady has them: code → its own name. */
const LANG_NAMES = {
  en: "English", tr: "Türkçe", ar: "العربية", fr: "Français", de: "Deutsch", es: "Español",
  id: "Bahasa Indonesia", ms: "Bahasa Melayu", ru: "Русский", kk: "Қазақша", tt: "Татарча",
  az: "Azərbaycan türkcəsi", uz: "Oʻzbekcha", bs: "Bosanski", sq: "Shqip",
  fa: "فارسی", ur: "اردو", bn: "বাংলা", ta: "தமிழ்",
};
const LANGS = Object.keys(LANG_NAMES);
const RTL = ["ar", "fa", "ur"];
/** The languages the data itself is written in; the others show its English. */
const DATA_LANGS = ["en", "tr", "ar"];

function chosenLang() {
  let saved = null;
  try { saved = localStorage.getItem("fiqhboard.lang"); } catch (e) { /* private window */ }
  if (LANGS.includes(saved)) return saved;
  const nav = (navigator.language || "en").slice(0, 2);
  return LANGS.includes(nav) ? nav : "en";
}

let LANG = chosenLang();

function t(key, vars) {
  let s = (STRINGS[LANG] && STRINGS[LANG][key]) || STRINGS.en[key] || key;
  for (const [k, v] of Object.entries(vars || {})) s = s.replace(`{${k}}`, v);
  return s;
}

/** The text of a {en, tr, ar} value in the current language (English, then any, when it is missing). */
function pick(text) {
  if (text == null) return "";
  if (typeof text === "string") return text;
  const v = text[LANG] || text.en || Object.values(text)[0] || "";
  return Array.isArray(v) ? v.join(" › ") : v;
}

const DIGITS = { ar: "٠١٢٣٤٥٦٧٨٩", fa: "۰۱۲۳۴۵۶۷۸۹" };
function num(n) {
  const d = DIGITS[LANG];
  return d ? String(n).replace(/\d/g, (x) => d[x]) : String(n);
}

function applyLang(lang, onChange) {
  LANG = lang;
  try { localStorage.setItem("fiqhboard.lang", lang); } catch (e) { /* private window */ }
  // the account pages (site.php) are written in Turkish, English and Arabic: they follow the choice made here
  document.cookie = `fqb_lang=${lang}; path=/; max-age=31536000; samesite=lax`;
  document.documentElement.lang = lang;
  document.documentElement.dir = RTL.includes(lang) ? "rtl" : "ltr";
  document.documentElement.classList.toggle("content-fallback", !DATA_LANGS.includes(lang));
  document.querySelectorAll("[data-i]").forEach((el) => { el.textContent = t(el.dataset.i); });
  document.querySelectorAll("[data-i-placeholder]").forEach((el) => { el.placeholder = t(el.dataset.iPlaceholder); });
  document.querySelectorAll("[data-i-title]").forEach((el) => { el.title = t(el.dataset.iTitle); el.setAttribute("aria-label", t(el.dataset.iTitle)); });
  document.querySelectorAll(".lang-current").forEach((el) => { el.textContent = LANG_NAMES[lang]; el.lang = lang; });
  document.querySelectorAll(".lang-switch button").forEach((b) => { b.setAttribute("aria-current", String(b.dataset.lang === lang)); });
  document.querySelectorAll("select.lang").forEach((s) => { s.value = lang; s.setAttribute("aria-label", t("lang_label")); });
  document.querySelectorAll(".content-note").forEach((n) => { n.hidden = DATA_LANGS.includes(lang); });
  drawAccountChip();
  if (onChange) onChange();
}

function wireLang(onChange) {
  document.querySelectorAll("select.lang").forEach((s) => {
    s.replaceChildren(...LANGS.map((code) => {
      const o = document.createElement("option");
      o.value = code; o.textContent = LANG_NAMES[code]; o.lang = code;
      return o;
    }));
    s.addEventListener("change", () => applyLang(s.value, onChange));
  });
  // the start page's menu: every language by its own name, as on isnady.net
  document.querySelectorAll(".lang-switch").forEach((nav) => {
    nav.replaceChildren(...LANGS.map((code) => {
      const b = document.createElement("button");
      // the button follows the page's direction, so every name lines up on the same side; the name inside keeps its
      // own language and direction, so العربية, فارسی and اردو still join and read right to left
      const name = document.createElement("span");
      name.lang = code; name.dir = RTL.includes(code) ? "rtl" : "ltr"; name.textContent = LANG_NAMES[code];
      b.type = "button"; b.dataset.lang = code; b.append(name);
      b.addEventListener("click", () => { applyLang(code, onChange); const d = nav.closest("details"); if (d) d.open = false; });
      return b;
    }));
  });
  applyLang(LANG, onChange);
}

const SCHOOLS = ["hanafi", "maliki", "shafii", "hanbali"];

/** Search folding: the rules of fiqhboard's core (vowel marks, tatweel, letter forms, accents, case). */
function fold(s) {
  return (s || "").normalize("NFKD")
    .replace(/[ؐ-ًؚ-ٟۖ-ۜ۟-۪ۨ-ۭـٰ'`‘’ʿʾʼ]/g, "")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[أإآٱ]/g, "ا").replace(/[ىئی]/g, "ي").replace(/ؤ/g, "و").replace(/ة/g, "ه").replace(/ک/g, "ك")
    .replace(/ı/g, "i").toLowerCase();
}

let DATA = null;
async function loadData() {
  if (DATA) return DATA;
  const r = await fetch("data/fiqhboard.json", { cache: "no-cache" });
  DATA = await r.json();
  return DATA;
}

function schoolName(id) {
  const s = DATA.schools.find((x) => x.id === id);
  return s ? pick(s.name) : id;
}

/** Answer id → [ink, background] in the application's palette; ordered questions shade one hue. */
const ANSWER = { light: [["#1D6B4F", "#E1F1EA"], ["#9A3B2E", "#F6E3DF"], ["#8A6512", "#F5EBCF"], ["#4A3F8C", "#E8E5F6"]],
                 dark: [["#7FD0A8", "#173328"], ["#EE9A8B", "#3A1F1B"], ["#E5C46A", "#3A2F12"], ["#AFA4F0", "#26223F"]] };
const SCALE = { light: [["#2F6299", "#E8EFF8"], ["#1D4777", "#D2DFEE"], ["#FFFFFF", "#1D4777"], ["#FFFFFF", "#0E2742"]],
                dark: [["#A9CBEF", "#1B2939"], ["#D6E6F7", "#2A4566"], ["#0D1A29", "#7FAEE0"], ["#0D1A29", "#B8D4F2"]] };

function isDark() {
  const chosen = document.documentElement.dataset.theme;
  if (chosen) return chosen === "dark";
  return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
}

/** The colour of each answer: by how many schools give it (the largest group first), as the window does. */
function answerColours(q) {
  const mode = isDark() ? "dark" : "light";
  const out = {};
  if (q.ordered) {
    q.answers.forEach((a, i) => { out[a.id] = SCALE[mode][Math.min(i, 3)]; });
    return out;
  }
  const count = {};
  SCHOOLS.forEach((s) => { const p = q.positions[s]; if (p) count[p.a] = (count[p.a] || 0) + 1; });
  const order = q.answers.map((a) => a.id).sort((x, y) => (count[y] || 0) - (count[x] || 0));
  order.forEach((id, i) => { out[id] = ANSWER[mode][i % 4]; });
  return out;
}

function answerLabel(q, id) {
  const a = q.answers.find((x) => x.id === id);
  return a ? pick(a.label) : id;
}

function termOf(id) { return DATA.glossary.find((g) => g.id === id); }

function alone(q) {
  const groups = {};
  SCHOOLS.forEach((s) => { const p = q.positions[s]; if (p) (groups[p.a] = groups[p.a] || []).push(s); });
  const g = Object.values(groups);
  return g.length === 2 ? (g.find((x) => x.length === 1) || [null])[0] : null;
}

function el(tag, attrs, ...children) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === "class") e.className = v;
    else if (k === "style") e.setAttribute("style", v);
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) if (c !== null && c !== undefined && c !== false) e.append(c.nodeType ? c : document.createTextNode(c));
  return e;
}

// ---------------------------------------------------------------- 0.0.19: the account
// fiqhboard.com has accounts (site.php, as isnady.net has): /api/me says who is signed in. The header gets a chip,
// "Sign in" or the username with the unread messages, and book.js asks the same answer before it lets one translate.
// Opened as files (file://) or where the site has no PHP, there is no answer and nothing changes.
let ME_PROMISE = null;
function accountMe(fresh) {
  if (!ME_PROMISE || fresh) {
    ME_PROMISE = /^https?:$/.test(location.protocol)
      ? fetch("/api/me", { credentials: "same-origin", cache: "no-store" })
          .then((r) => (r.ok && (r.headers.get("Content-Type") || "").includes("json") ? r.json() : null)).catch(() => null)
      : Promise.resolve(null);
  }
  return ME_PROMISE;
}

function drawAccountChip() {
  accountMe().then((me) => {
    if (!me) return;
    document.querySelectorAll("header.top, header.masthead").forEach((top) => {
      let a = top.querySelector(".acc-chip-top");
      if (!a) {
        a = document.createElement("a");
        a.className = "acc-chip-top";
        const before = top.querySelector(".tools .get, select.lang");
        if (before) before.before(a); else top.append(a);
      }
      if (me.signed_in) {
        a.href = "/account";
        a.textContent = "@" + me.username;
        if (me.unread) { const b = document.createElement("b"); b.textContent = num(me.unread); a.append(b); }
      } else {
        a.href = "/signin?next=" + encodeURIComponent(location.pathname + location.hash);
        a.textContent = t("acc_signin");
      }
    });
  });
}
