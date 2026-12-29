//! fiqhboard-rs — the fiqhboard data on the command line, from Rust. The same commands as `fqb` (the Python
//! application's command line) for reading: topics, a topic, a question, terms, search, statistics, the schools.

use fiqhboard::{pick, Agreement, Data, LANGUAGES, SCHOOLS, VERSION};
use serde_json::{json, Value};
use std::process::ExitCode;

const HELP: &str = "fiqhboard-rs — comparative fiqh of the four Sunni schools

USAGE
  fiqhboard-rs topics                         the topics and their questions (= the four agree, ≠ they differ)
  fiqhboard-rs topic TOPIC [QUESTION]         a topic as a table, or one question in full
              [--agree | --differ]            only the rows where the four agree / differ
  fiqhboard-rs term [WORD]                    glossary terms (all of them without a word)
  fiqhboard-rs search WORDS… [--limit N]      questions, topics, terms, evidence and works
  fiqhboard-rs stats                          how often two schools give the same answer
  fiqhboard-rs schools                        the four imams and the sources of law of each school
  fiqhboard-rs scholar [NAME] [--chain OTHER] the scholars by generation, one in full, or the line between two
  fiqhboard-rs version                        the version (also -V, --version)

OPTIONS
  --lang en|tr|ar    the content language (default en)
  --json             machine-readable output
  --data FOLDER      read a fiqhboard-data folder instead of the bundled data

For learning, not fatwa: the data is a pilot, every position a draft until its page is checked.
The desktop application: pip install fiqhboard";

struct Args {
    words: Vec<String>,
    lang: String,
    json: bool,
    agree: bool,
    differ: bool,
    limit: usize,
    data: Option<String>,
    chain: Option<String>,
}

fn parse(argv: Vec<String>) -> Result<Args, String> {
    let mut a = Args { words: vec![], lang: "en".into(), json: false, agree: false, differ: false, limit: 30, data: None, chain: None };
    let mut it = argv.into_iter();
    while let Some(arg) = it.next() {
        match arg.as_str() {
            "--lang" => {
                let v = it.next().ok_or("--lang needs en, tr or ar")?;
                if !LANGUAGES.contains(&v.as_str()) {
                    return Err(format!("--lang must be one of: {}", LANGUAGES.join(", ")));
                }
                a.lang = v;
            }
            "--json" => a.json = true,
            "--agree" => a.agree = true,
            "--differ" => a.differ = true,
            "--limit" => {
                let v = it.next().ok_or("--limit needs a number")?;
                a.limit = v.parse().ok().filter(|n| *n > 0).ok_or("--limit: give 1 or more")?;
            }
            "--chain" => a.chain = Some(it.next().ok_or("--chain needs a name")?),
            "--data" => a.data = Some(it.next().ok_or("--data needs a folder")?),
            "-h" | "--help" => a.words.insert(0, "help".into()),
            "-V" | "-v" | "--version" => a.words.insert(0, "version".into()),
            s if s.starts_with("--") => return Err(format!("unknown option {s} (see: fiqhboard-rs --help)")),
            _ => a.words.push(arg),
        }
    }
    if a.agree && a.differ {
        return Err("--agree or --differ, not both".into());
    }
    Ok(a)
}

fn main() -> ExitCode {
    let args = match parse(std::env::args().skip(1).collect()) {
        Ok(a) => a,
        Err(e) => {
            eprintln!("{e}");
            return ExitCode::from(2);
        }
    };
    let command = args.words.first().cloned().unwrap_or_else(|| "help".into());
    if command == "help" {
        println!("{HELP}");
        return ExitCode::SUCCESS;
    }
    if command == "version" {
        println!("fiqhboard-rs {VERSION}");
        return ExitCode::SUCCESS;
    }
    let data = match &args.data {
        Some(folder) => Data::from_dir(folder),
        None => Data::bundled(),
    };
    let data = match data {
        Ok(d) => d,
        Err(e) => {
            eprintln!("the data cannot be read: {e}");
            return ExitCode::from(2);
        }
    };
    let code = match command.as_str() {
        "topics" => topics(&data, &args),
        "topic" => topic(&data, &args),
        "term" => term(&data, &args),
        "search" => search(&data, &args),
        "stats" => stats(&data, &args),
        "schools" => schools(&data, &args),
        "scholar" => scholar(&data, &args),
        other => {
            eprintln!("unknown command {other:?} (see: fiqhboard-rs --help)");
            2
        }
    };
    ExitCode::from(code)
}

fn dump(v: Value) -> u8 {
    println!("{}", serde_json::to_string_pretty(&v).unwrap());
    0
}

fn names(data: &Data, lang: &str) -> Vec<(String, String)> {
    SCHOOLS.iter().map(|s| (s.to_string(), data.school(s).map(|x| pick(&x.name, lang)).unwrap_or(s.to_string()))).collect()
}

fn width(items: impl Iterator<Item = usize>) -> usize {
    items.max().unwrap_or(0) + 2
}

fn topics(data: &Data, a: &Args) -> u8 {
    if a.json {
        return dump(json!(data.topics.iter().map(|t| json!({
            "id": t.id, "title": pick(&t.title, &a.lang),
            "questions": t.questions.iter().map(|q| json!({"id": q.id, "text": pick(&q.text, &a.lang),
                "agree": q.agreement() == Agreement::Agree})).collect::<Vec<_>>()
        })).collect::<Vec<_>>()));
    }
    for t in &data.topics {
        println!("{}  ({})", pick(&t.title, &a.lang), t.id);
        for q in &t.questions {
            let mark = if q.agreement() == Agreement::Agree { "=" } else { "≠" };
            println!("  {mark} {:<16} {}", q.id, pick(&q.text, &a.lang));
        }
        println!();
    }
    0
}

fn topic(data: &Data, a: &Args) -> u8 {
    let Some(id) = a.words.get(1) else {
        eprintln!("fiqhboard-rs topic TOPIC [QUESTION]");
        return 2;
    };
    let Some(t) = data.topic(id) else {
        eprintln!("no topic {id:?}; the topics: {}", data.topics.iter().map(|t| t.id.as_str()).collect::<Vec<_>>().join(", "));
        return 2;
    };
    let mut questions: Vec<_> = t.questions.iter().collect();
    if let Some(qid) = a.words.get(2) {
        questions.retain(|q| &q.id == qid);
        if questions.is_empty() {
            eprintln!("no question {qid:?} in {}; its questions: {}", t.id,
                      t.questions.iter().map(|q| q.id.as_str()).collect::<Vec<_>>().join(", "));
            return 2;
        }
    }
    if a.agree || a.differ {
        let want = if a.agree { Agreement::Agree } else { Agreement::Differ };
        questions.retain(|q| q.agreement() == want);
        if a.words.get(2).is_some() && questions.is_empty() {
            eprintln!("the four do not {} here", if a.agree { "agree" } else { "differ" });
            return 1;
        }
    }
    let lang = a.lang.as_str();
    let term = |school: &str, id: &Option<String>| -> String {
        id.as_ref().map(|id| data.term(id).map(|g| format!("{} {}", g.latin, g.ar)).unwrap_or_else(|| id.clone()))
            .unwrap_or_default()
            + if id.is_some() && data.school_terms.get(school).map_or(true, |m| !m.contains_key(id.as_ref().unwrap())) { " (?)" } else { "" }
    };
    let basis = |id: &str| data.bases.get(id).map(|b| b.latin.clone()).unwrap_or_else(|| id.to_string());
    if a.json {
        return dump(json!({"topic": t.id, "title": pick(&t.title, lang), "status": data.status,
            "questions": questions.iter().map(|q| json!({
                "id": q.id, "text": pick(&q.text, lang), "agree": q.agreement() == Agreement::Agree,
                "positions": SCHOOLS.iter().filter_map(|s| q.positions.get(*s).map(|p| (s.to_string(), json!({
                    "answer": p.answer, "label": q.answer_label(&p.answer, lang), "term": p.term, "basis": p.basis,
                    "source": data.cite(&p.sources), "status": p.status,
                    "oir": p.sources.iter().filter_map(|s| data.work(&s.work)).filter_map(|w| w.oir.clone()).collect::<Vec<_>>(),
                    "quotes": p.sources.iter().filter_map(|s| s.quote.clone()).collect::<Vec<_>>(),
                    "note": p.note.as_ref().map(|n| pick(n, lang))})))).collect::<serde_json::Map<_, _>>(),
                "evidence": q.evidence.iter().filter_map(|e| data.evidence(e)).map(|e| json!({
                    "id": e.id, "ref": pick(&e.reference, lang), "ar": e.ar})).collect::<Vec<_>>()
            })).collect::<Vec<_>>()}));
    }
    let names = names(data, lang);
    let w = width(names.iter().map(|(_, n)| n.chars().count()));
    let single = a.words.get(2).is_some();
    if !single {
        println!("{}\n{}", pick(&t.title, lang), "=".repeat(pick(&t.title, lang).chars().count()));
    }
    for q in &questions {
        let state = if q.agreement() == Agreement::Agree { "the four agree" } else { "they differ" };
        println!("\n{}: {}   ({state})", q.id, pick(&q.text, lang));
        let labels: Vec<String> = SCHOOLS.iter().map(|s| q.positions.get(*s).map(|p| q.answer_label(&p.answer, lang)).unwrap_or_default()).collect();
        let lw = width(labels.iter().map(|l| l.chars().count())).min(40);
        for ((s, name), label) in names.iter().zip(&labels) {
            let Some(p) = q.positions.get(s) else { continue };
            println!("  {name:<w$}{label:<lw$}{:<18}{}", term(s, &p.term), basis(&p.basis));
            if single {
                if let Some(n) = &p.note {
                    println!("  {:w$}— {}", "", pick(n, lang));
                }
                for o in &p.other_views {
                    println!("  {:w$}other view ({}): {}", "", basis(&o.basis), q.answer_label(&o.answer, lang));
                }
                println!("  {:w$}{}{}", "", data.cite(&p.sources), if p.status == "draft" { "  (draft)" } else { "" });
                for q in p.sources.iter().filter_map(|s| s.quote.as_ref()) {
                    println!("  {:w$}« {q} »", "");
                }
            }
        }
        if single {
            let mut cited: Vec<&fiqhboard::Work> = Vec::new();
            for s in SCHOOLS {
                for src in q.positions.get(s).map(|p| p.sources.as_slice()).unwrap_or(&[]) {
                    if let Some(work) = data.work(&src.work) {
                        if work.oir.is_some() && !cited.iter().any(|c| c.id == work.id) {
                            cited.push(work);
                        }
                    }
                }
            }
            if !cited.is_empty() {
                println!("\n  Sources on openislamicrepo.com");
                for work in cited {
                    let id = work.oir.clone().unwrap_or_default();
                    let url = work.oir_url.clone().unwrap_or_else(|| format!("https://openislamicrepo.com/{id}"));
                    println!("    {} — {}  {id}  {url}", work.title, work.author);
                }
            }
            for e in q.evidence.iter().filter_map(|e| data.evidence(e)) {
                println!("\n  {}: {}", pick(&e.reference, lang), e.ar);
                if lang != "ar" && !e.text.is_empty() {
                    println!("  “{}”", pick(&e.text, lang));
                }
            }
        }
    }
    println!("\nFor learning, not fatwa.{}", if data.status == "draft" { "  The data is a pilot: each position names the page of its edition." } else { "" });
    0
}

fn term(data: &Data, a: &Args) -> u8 {
    let word = a.words.get(1).map(|w| fiqhboard::normalize(w));
    let shown: Vec<_> = data.glossary.iter().filter(|g| {
        word.as_ref().map_or(true, |w| fiqhboard::normalize(&format!("{} {} {}", g.id, g.latin, g.ar)).contains(w.as_str()))
    }).collect();
    if a.json {
        return dump(json!(shown.iter().map(|g| json!({
            "id": g.id, "latin": g.latin, "ar": g.ar, "kind": g.kind, "def": pick(&g.def, &a.lang),
            "schools": SCHOOLS.iter().filter_map(|s| data.school_terms.get(*s).and_then(|m| m.get(&g.id))
                .map(|d| (s.to_string(), json!(pick(d, &a.lang))))).collect::<serde_json::Map<_, _>>()
        })).collect::<Vec<_>>()));
    }
    if shown.is_empty() {
        eprintln!("no term matches");
        return 1;
    }
    let names = names(data, &a.lang);
    for g in shown {
        println!("{}  {}   [{}, {}]", g.latin, g.ar, g.id, g.kind);
        println!("  {}", pick(&g.def, &a.lang));
        for (s, name) in &names {
            if let Some(d) = data.school_terms.get(s).and_then(|m| m.get(&g.id)) {
                println!("  {name}: {}", pick(d, &a.lang));
            }
        }
        println!();
    }
    0
}

fn search(data: &Data, a: &Args) -> u8 {
    let query = a.words[1..].join(" ");
    if query.trim().is_empty() {
        eprintln!("fiqhboard-rs search WORDS…");
        return 2;
    }
    let hits = data.search(&query, &a.lang, a.limit);
    if a.json {
        return dump(json!(hits.iter().map(|h| json!({"kind": h.kind, "id": h.id, "title": h.title})).collect::<Vec<_>>()));
    }
    for h in &hits {
        println!("{:<9} {:<28} {}", h.kind, h.id, h.title);
    }
    if hits.is_empty() { 1 } else { 0 }
}

fn stats(data: &Data, a: &Args) -> u8 {
    let pairs = data.pairwise(None);
    if a.json {
        return dump(json!(pairs.iter().filter(|((x, y), _)| x < y)
            .map(|((x, y), (same, of))| (format!("{x}/{y}"), json!({"same": same, "of": of}))).collect::<serde_json::Map<_, _>>()));
    }
    let names = names(data, &a.lang);
    let w = width(names.iter().map(|(_, n)| n.chars().count()));
    println!("How often two schools give the same answer (relied-upon views)\n");
    print!("{:w$}", "");
    for (_, n) in &names {
        print!("{n:>w$}");
    }
    println!();
    for (s, n) in &names {
        print!("{n:<w$}");
        for (o, _) in &names {
            let (same, of) = pairs.get(&(s.clone(), o.clone())).copied().unwrap_or((0, 0));
            let cell = if s == o { "—".to_string() } else { if of == 0 { "·".into() } else { format!("{:.0}%", same as f64 * 100.0 / of as f64) } };
            print!("{cell:>w$}");
        }
        println!();
    }
    let mut alone: Vec<(String, usize)> = names.iter().map(|(s, n)| {
        (n.clone(), data.questions().filter(|(_, q)| q.alone().as_deref() == Some(s.as_str())).count())
    }).collect();
    alone.sort_by_key(|x| std::cmp::Reverse(x.1));
    println!("\nStands alone against the other three");
    for (n, c) in alone {
        println!("  {n:<w$}{c}");
    }
    0
}

fn schools(data: &Data, a: &Args) -> u8 {
    let lang = a.lang.as_str();
    if a.json {
        return dump(json!({
            "schools": data.schools.iter().map(|s| json!({"id": s.id, "name": pick(&s.name, lang),
                "founder": pick(&s.founder, lang), "born": s.born, "died": s.died, "city": pick(&s.city, lang),
                "students": pick(&s.students, lang), "regions": pick(&s.regions, lang)})).collect::<Vec<_>>(),
            "usul": data.usul.as_ref().map(|u| u.rows.iter().map(|r| json!({"id": r.id, "label": pick(&r.label, lang),
                "positions": r.positions.iter().map(|(s, c)| (s.clone(), json!({"use": c.use_,
                    "note": c.note.as_ref().map(|n| pick(n, lang))}))).collect::<serde_json::Map<_, _>>()})).collect::<Vec<_>>())
        }));
    }
    for s in &data.schools {
        let span = match (s.born, s.died) { (Some(b), Some(d)) => format!("  ({b}–{d} AH)"), _ => String::new() };
        println!("{}{span}", pick(&s.name, lang));
        for (title, text) in [("imam", &s.founder), ("city", &s.city), ("carried on by", &s.students), ("followed today in", &s.regions)] {
            if !text.is_empty() {
                println!("  {:<19}{}", format!("{title}:"), pick(text, lang));
            }
        }
        println!();
    }
    if let Some(u) = &data.usul {
        let names = names(data, lang);
        let labels: Vec<String> = u.rows.iter().map(|r| pick(&r.label, lang)).collect();
        let w = width(labels.iter().map(|l| l.chars().count()));
        let c = width(names.iter().map(|(_, n)| n.chars().count()));
        println!("{}   (● yes  ◐ in part  ○ no)\n", pick(&u.title, lang));
        print!("{:w$}", "");
        for (_, n) in &names {
            print!("{n:^c$}");
        }
        println!();
        for (row, label) in u.rows.iter().zip(&labels) {
            print!("{label:<w$}");
            for (s, _) in &names {
                let mark = match row.positions.get(s).map(|x| x.use_.as_str()) { Some("yes") => "●", Some("limited") => "◐", Some("no") => "○", _ => "?" };
                print!("{mark:^c$}");
            }
            println!();
        }
    }
    0
}

fn scholar(data: &Data, a: &Args) -> u8 {
    let lang = a.lang.as_str();
    let Some(s) = &data.scholars else {
        eprintln!("this data has no scholars");
        return 1;
    };
    let one = |words: &str| -> Result<String, u8> {
        match s.find(words).first() {
            Some(id) => Ok(id.to_string()),
            None => {
                eprintln!("no scholar matches {words:?}");
                Err(1)
            }
        }
    };
    let words = a.words[1..].join(" ");
    if words.is_empty() {
        let groups = s.by_generation();
        if a.json {
            return dump(json!(groups.iter().map(|(g, ps)| json!({"generation": g,
                "people": ps.iter().map(|p| json!({"id": p.id, "name": s.name(&p.id, lang, true), "died": p.died})).collect::<Vec<_>>()}))
                .collect::<Vec<_>>()));
        }
        for (g, ps) in groups {
            let title = s.generations.iter().find(|x| x.id == g).map(|x| pick(&x.name, lang)).unwrap_or(g);
            println!("{title}");
            for p in ps {
                let died = p.died.map(|d| format!("  (d. {d} AH / {} CE)", fiqhboard::scholars::ce(d))).unwrap_or_default();
                println!("  {}{died}", s.name(&p.id, lang, true));
            }
            println!();
        }
        return 0;
    }
    let id = match one(&words) { Ok(id) => id, Err(c) => return c };
    if let Some(other) = &a.chain {
        let to = match one(other) { Ok(id) => id, Err(c) => return c };
        let line = s.teaching_chain(&id, &to);
        if a.json {
            return dump(json!(line));
        }
        if line.is_empty() {
            println!("no line of teaching joins them in this data");
            return 1;
        }
        println!("{}", line.iter().map(|p| s.name(p, lang, true)).collect::<Vec<_>>().join("  →  "));
        return 0;
    }
    let p = s.person(&id).unwrap();
    if a.json {
        return dump(json!({"person": p, "teachers": s.teachers(&id), "students": s.students(&id), "meetings": s.meetings_of(&id)}));
    }
    println!("{}  {}", s.name(&id, lang, true), pick(&p.name, "ar"));
    if let Some(d) = p.died {
        println!("  died {d} AH / {} CE", fiqhboard::scholars::ce(d));
    }
    if !p.life.is_empty() {
        println!("  {}", pick(&p.life, lang));
    }
    for (title, links, up) in [("teachers", s.teachers(&id), true), ("students", s.students(&id), false)] {
        if !links.is_empty() {
            let who: Vec<String> = links.iter().map(|l| s.name(if up { &l.from } else { &l.to }, lang, true)).collect();
            println!("  {title}: {}", who.join(", "));
        }
    }
    for m in s.meetings_of(&id) {
        println!("  met: {}", pick(&m.about, lang));
    }
    0
}
