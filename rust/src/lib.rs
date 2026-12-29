//! # fiqhboard
//!
//! Comparative fiqh of the four Sunni schools — Hanafi, Maliki, Shafi'i and Hanbali — as data you can read from
//! Rust: one question per row, every school's answer in its own terms, the basis it rests on (the school's
//! relied-upon view), the book it comes from and the evidence behind it.
//!
//! The data is the same as the fiqhboard desktop application's (PyPI: `fiqhboard`), compiled into this crate.
//! It is checked by fiqhboard's validator before every release; this crate reads it, it never changes it.
//!
//! ```
//! use fiqhboard::{Data, Agreement};
//!
//! let data = Data::bundled().unwrap();
//! let topic = data.topic("wudu.obligatory").unwrap();
//! let niyya = topic.question("niyya").unwrap();
//! assert_eq!(niyya.agreement(), Agreement::Differ);
//! let hanafi = &niyya.positions["hanafi"];
//! println!("{}", niyya.answer_label(&hanafi.answer, "en"));
//! ```
//!
//! **For learning, not fatwa.** The data is a pilot: every position is a draft until its volume and page are
//! checked. Agreement of the four schools here is not ijmāʿ.

use serde::Deserialize;
use serde_json::Value;
use std::collections::{BTreeMap, HashMap};
use std::fmt;
use std::path::Path;

mod normalize;
pub use normalize::normalize;

pub mod scholars;
pub use scholars::Scholars;

mod bundled {
    include!(concat!(env!("OUT_DIR"), "/bundled.rs"));
}

/// The four schools, in their historical order.
pub const SCHOOLS: [&str; 4] = ["hanafi", "maliki", "shafii", "hanbali"];
/// The content languages every text is given in.
pub const LANGUAGES: [&str; 3] = ["en", "tr", "ar"];
/// The crate's version: the same as fiqhboard's on PyPI, npm and GitHub.
pub const VERSION: &str = env!("CARGO_PKG_VERSION");

/// A text in each language: `{"en": …, "tr": …, "ar": …}` (a value may also be a list, as a topic's path).
pub type Text = BTreeMap<String, Value>;

/// The text in `lang`, falling back to English, then to any language there is.
pub fn pick(text: &Text, lang: &str) -> String {
    let value = text.get(lang).filter(|v| !is_empty(v)).or_else(|| text.get("en")).or_else(|| text.values().next());
    match value {
        Some(Value::String(s)) => s.clone(),
        Some(Value::Array(items)) => items.iter().filter_map(Value::as_str).collect::<Vec<_>>().join(" › "),
        Some(other) => other.to_string(),
        None => String::new(),
    }
}

fn is_empty(v: &Value) -> bool {
    match v {
        Value::String(s) => s.is_empty(),
        Value::Array(a) => a.is_empty(),
        Value::Null => true,
        _ => false,
    }
}

/// Why the data could not be read.
#[derive(Debug)]
pub enum Error {
    Missing(String),
    Json { file: String, error: serde_json::Error },
    Io { file: String, error: std::io::Error },
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Error::Missing(file) => write!(f, "{file} is missing"),
            Error::Json { file, error } => write!(f, "{file}: {error}"),
            Error::Io { file, error } => write!(f, "{file}: {error}"),
        }
    }
}

impl std::error::Error for Error {}

// ------------------------------------------------------------------ the data
#[derive(Debug, Clone, Deserialize)]
pub struct School {
    pub id: String,
    pub name: Text,
    #[serde(default)]
    pub founder: Text,
    #[serde(default)]
    pub born: Option<i64>,
    #[serde(default)]
    pub died: Option<i64>,
    #[serde(default)]
    pub city: Text,
    #[serde(default)]
    pub students: Text,
    #[serde(default)]
    pub regions: Text,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Basis {
    pub latin: String,
    pub ar: String,
    #[serde(default)]
    pub school: Option<String>,
    /// The school's relied-upon view (al-muftā bihi, al-mashhūr, al-aṣaḥḥ, al-madhhab).
    #[serde(default)]
    pub relied: bool,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Work {
    pub id: String,
    #[serde(default)]
    pub school: Option<String>,
    pub title: String,
    #[serde(default)]
    pub title_ar: String,
    pub author: String,
    #[serde(default)]
    pub author_ar: String,
    #[serde(default)]
    pub died: Option<Value>,
    /// The printed edition the volume and page numbers refer to.
    #[serde(default)]
    pub edition: Option<String>,
    /// The OpenITI version of the text the passages were read in.
    #[serde(default)]
    pub openiti: Option<String>,
    /// The work's permanent id in the Open Islamic Repo, such as `oir-000053`.
    #[serde(default)]
    pub oir: Option<String>,
    /// The work's page there: `https://openislamicrepo.com/<oir>`.
    #[serde(default)]
    pub oir_url: Option<String>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Evidence {
    pub id: String,
    pub kind: String,
    #[serde(rename = "ref")]
    pub reference: Text,
    pub ar: String,
    #[serde(default)]
    pub text: Text,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Term {
    pub id: String,
    pub latin: String,
    pub ar: String,
    pub kind: String,
    #[serde(default)]
    pub root: Option<String>,
    pub def: Text,
    #[serde(default)]
    pub see: Vec<String>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Source {
    pub work: String,
    #[serde(default)]
    pub vol: Option<Value>,
    #[serde(default)]
    pub page: Option<Value>,
    /// The passage itself, as the edition prints it.
    #[serde(default)]
    pub quote: Option<String>,
}

/// Another view inside the school, under its relied-upon one.
#[derive(Debug, Clone, Deserialize)]
pub struct View {
    pub answer: String,
    #[serde(default)]
    pub term: Option<String>,
    pub basis: String,
    #[serde(default)]
    pub sources: Vec<Source>,
    #[serde(default)]
    pub note: Option<Text>,
}

/// One school's answer to one question.
#[derive(Debug, Clone, Deserialize)]
pub struct Position {
    pub answer: String,
    /// A term from the school's own dictionary, never another school's.
    #[serde(default)]
    pub term: Option<String>,
    pub basis: String,
    #[serde(default)]
    pub sources: Vec<Source>,
    #[serde(default = "draft")]
    pub status: String,
    #[serde(default)]
    pub note: Option<Text>,
    #[serde(default)]
    pub other_views: Vec<View>,
}

fn draft() -> String {
    "draft".into()
}

#[derive(Debug, Clone, Deserialize)]
pub struct Answer {
    pub id: String,
    pub label: Text,
}

/// Whether the four schools give the same answer to a question.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Agreement {
    Agree,
    Differ,
}

/// One row: a question every school can answer.
#[derive(Debug, Clone, Deserialize)]
pub struct Question {
    pub id: String,
    pub text: Text,
    pub answers: Vec<Answer>,
    pub positions: BTreeMap<String, Position>,
    #[serde(default)]
    pub terms: Vec<String>,
    #[serde(default)]
    pub evidence: Vec<String>,
    /// The answers form a scale, in this order.
    #[serde(default)]
    pub ordered: bool,
}

impl Question {
    pub fn agreement(&self) -> Agreement {
        let mut answers = self.positions.values().map(|p| p.answer.as_str());
        let first = answers.next();
        if answers.all(|a| Some(a) == first) { Agreement::Agree } else { Agreement::Differ }
    }

    /// The schools grouped by the answer they give, the largest group first (ties: the order of the answers).
    pub fn groups(&self) -> Vec<(String, Vec<String>)> {
        let mut out: Vec<(String, Vec<String>)> = Vec::new();
        for school in SCHOOLS {
            if let Some(p) = self.positions.get(school) {
                match out.iter_mut().find(|(a, _)| *a == p.answer) {
                    Some((_, schools)) => schools.push(school.to_string()),
                    None => out.push((p.answer.clone(), vec![school.to_string()])),
                }
            }
        }
        let order = |a: &str| self.answers.iter().position(|x| x.id == a).unwrap_or(usize::MAX);
        out.sort_by(|x, y| y.1.len().cmp(&x.1.len()).then(order(&x.0).cmp(&order(&y.0))));
        out
    }

    /// The one school that stands alone against the other three, if there is one.
    pub fn alone(&self) -> Option<String> {
        let g = self.groups();
        (g.len() == 2 && g[1].1.len() == 1).then(|| g[1].1[0].clone())
    }

    pub fn answer(&self, id: &str) -> Option<&Answer> {
        self.answers.iter().find(|a| a.id == id)
    }

    pub fn answer_label(&self, id: &str, lang: &str) -> String {
        self.answer(id).map(|a| pick(&a.label, lang)).unwrap_or_else(|| id.to_string())
    }
}

/// A drawing shown at the head of a topic (figures.json): self-contained SVG and a caption in each language.
#[derive(Debug, Clone, Deserialize)]
pub struct Figure {
    pub id: String,
    pub topic: String,
    pub svg: String,
    pub caption: Text,
}

#[derive(Debug, Clone, Deserialize)]
struct Figures {
    figures: Vec<Figure>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Topic {
    pub id: String,
    pub path: Text,
    pub title: Text,
    #[serde(default)]
    pub lead: Text,
    pub questions: Vec<Question>,
}

impl Topic {
    pub fn question(&self, id: &str) -> Option<&Question> {
        self.questions.iter().find(|q| q.id == id)
    }
}

/// One source of law in the usul table, each school's use of it: "yes", "limited" or "no".
#[derive(Debug, Clone, Deserialize)]
pub struct UsulCell {
    #[serde(rename = "use")]
    pub use_: String,
    #[serde(default)]
    pub note: Option<Text>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct UsulRow {
    pub id: String,
    pub label: Text,
    #[serde(default)]
    pub term: Option<String>,
    pub positions: BTreeMap<String, UsulCell>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Usul {
    pub title: Text,
    #[serde(default)]
    pub lead: Text,
    pub rows: Vec<UsulRow>,
}

#[derive(Debug, Clone, Deserialize)]
struct Catalog {
    #[serde(default)]
    status: Option<String>,
    #[serde(default)]
    note: Text,
    schools: Vec<School>,
    #[serde(default)]
    bases: BTreeMap<String, Basis>,
    topics: Vec<String>,
    #[serde(default)]
    usul: Option<String>,
    #[serde(default)]
    scholars: Option<String>,
    #[serde(default)]
    diagrams: Vec<String>,
}

#[derive(Debug, Clone, Deserialize)]
struct SchoolTerms {
    terms: Vec<SchoolTerm>,
}

#[derive(Debug, Clone, Deserialize)]
struct SchoolTerm {
    id: String,
    def: Text,
}

/// Everything fiqhboard knows: the schools, the topics with their questions, the glossary, the works and the
/// evidence, and the usul table.
#[derive(Debug, Clone)]
pub struct Data {
    pub status: String,
    pub note: Text,
    pub schools: Vec<School>,
    pub bases: BTreeMap<String, Basis>,
    pub works: Vec<Work>,
    pub evidence: Vec<Evidence>,
    pub glossary: Vec<Term>,
    /// school → term id → the school's own definition.
    pub school_terms: HashMap<String, HashMap<String, Text>>,
    pub topics: Vec<Topic>,
    pub usul: Option<Usul>,
    /// The scholars page: people, teaching links and meetings (al-Dhahabī's Siyar).
    pub scholars: Option<Scholars>,
    /// The decision diagrams (diagrams/*.json), one tree per school, as the data gives them.
    pub diagrams: Vec<Value>,
    /// The drawings at the head of topics (figures.json; empty when the data has none).
    pub figures: Vec<Figure>,
}

impl Data {
    /// The data compiled into this crate (the same as the fiqhboard application of this version).
    pub fn bundled() -> Result<Data, Error> {
        let files: HashMap<&str, &str> = bundled::FILES.iter().copied().collect();
        Data::read(|rel| files.get(rel).map(|s| s.to_string()).ok_or_else(|| Error::Missing(rel.to_string())))
    }

    /// A data folder in the same format (a clone of fiqhboard-data). Check it with `fqb validate` first: this
    /// crate reads the format, fiqhboard's validator holds its rules.
    pub fn from_dir(folder: impl AsRef<Path>) -> Result<Data, Error> {
        let folder = folder.as_ref().to_path_buf();
        Data::read(move |rel| {
            if rel.split('/').any(|part| part == "..") {
                return Err(Error::Missing(rel.to_string()));
            }
            std::fs::read_to_string(folder.join(rel)).map_err(|error| match error.kind() {
                std::io::ErrorKind::NotFound => Error::Missing(rel.to_string()),
                _ => Error::Io { file: rel.to_string(), error },
            })
        })
    }

    fn read(get: impl Fn(&str) -> Result<String, Error>) -> Result<Data, Error> {
        fn parse<T: serde::de::DeserializeOwned>(rel: &str, text: String) -> Result<T, Error> {
            serde_json::from_str(&text).map_err(|error| Error::Json { file: rel.to_string(), error })
        }
        let catalog: Catalog = parse("catalog.json", get("catalog.json")?)?;
        let mut topics = Vec::new();
        for rel in &catalog.topics {
            topics.push(parse::<Topic>(rel, get(rel)?)?);
        }
        let mut school_terms = HashMap::new();
        for school in SCHOOLS {
            let rel = format!("terms/{school}.json");
            let own: SchoolTerms = parse(&rel, get(&rel)?)?;
            school_terms.insert(school.to_string(), own.terms.into_iter().map(|t| (t.id, t.def)).collect());
        }
        let usul = match &catalog.usul {
            Some(rel) => Some(parse::<Usul>(rel, get(rel)?)?),
            None => None,
        };
        let scholars = match &catalog.scholars {
            Some(rel) => Some(parse::<Scholars>(rel, get(rel)?)?),
            None => None,
        };
        let diagrams = catalog
            .diagrams
            .iter()
            .map(|rel| parse::<Value>(rel, get(rel)?))
            .collect::<Result<Vec<_>, _>>()?;
        let figures = match get("figures.json") {
            Ok(text) => parse::<Figures>("figures.json", text)?.figures,
            Err(Error::Missing(_)) => Vec::new(),
            Err(e) => return Err(e),
        };
        let mut schools = catalog.schools;
        schools.sort_by_key(|s| SCHOOLS.iter().position(|x| *x == s.id).unwrap_or(usize::MAX));
        Ok(Data {
            status: catalog.status.unwrap_or_else(draft),
            note: catalog.note,
            schools,
            bases: catalog.bases,
            works: parse("works.json", get("works.json")?)?,
            evidence: parse("evidence.json", get("evidence.json")?)?,
            glossary: parse("terms/general.json", get("terms/general.json")?)?,
            school_terms,
            topics,
            usul,
            scholars,
            diagrams,
            figures,
        })
    }

    /// The drawings shown at the head of a topic, in file order.
    pub fn figures_for(&self, topic: &str) -> Vec<&Figure> {
        self.figures.iter().filter(|f| f.topic == topic).collect()
    }

    pub fn topic(&self, id: &str) -> Option<&Topic> {
        self.topics.iter().find(|t| t.id == id)
    }

    pub fn school(&self, id: &str) -> Option<&School> {
        self.schools.iter().find(|s| s.id == id)
    }

    pub fn term(&self, id: &str) -> Option<&Term> {
        self.glossary.iter().find(|t| t.id == id)
    }

    pub fn work(&self, id: &str) -> Option<&Work> {
        self.works.iter().find(|w| w.id == id)
    }

    pub fn evidence(&self, id: &str) -> Option<&Evidence> {
        self.evidence.iter().find(|e| e.id == id)
    }

    /// The school's relied-upon basis, as marked in catalog.json (never guessed).
    pub fn relied_basis(&self, school: &str) -> Option<&Basis> {
        self.bases.values().find(|b| b.relied && b.school.as_deref() == Some(school))
    }

    /// "al-Qudūrī, al-Mukhtaṣar" plus volume and page when known; several sources joined by "; ".
    pub fn cite(&self, sources: &[Source]) -> String {
        let show = |v: &Option<Value>| match v {
            Some(Value::String(s)) if !s.is_empty() => Some(s.clone()),
            Some(Value::Number(n)) => Some(n.to_string()),
            _ => None,
        };
        sources
            .iter()
            .filter_map(|s| {
                let w = self.work(&s.work)?;
                let mut text = format!("{}, {}", w.author, w.title);
                match (show(&s.vol), show(&s.page)) {
                    (Some(v), Some(p)) => text += &format!(", {v}/{p}"),
                    (None, Some(p)) => text += &format!(", p. {p}"),
                    (Some(v), None) => text += &format!(", vol. {v}"),
                    (None, None) => {}
                }
                Some(text)
            })
            .collect::<Vec<_>>()
            .join("; ")
    }

    /// Every question with its topic.
    pub fn questions(&self) -> impl Iterator<Item = (&Topic, &Question)> {
        self.topics.iter().flat_map(|t| t.questions.iter().map(move |q| (t, q)))
    }

    /// How often two schools give the same answer: (same, out of), over every question (or the topics given).
    pub fn pairwise(&self, topics: Option<&[&str]>) -> BTreeMap<(String, String), (usize, usize)> {
        let mut out = BTreeMap::new();
        for (t, q) in self.questions() {
            if topics.is_some_and(|only| !only.contains(&t.id.as_str())) {
                continue;
            }
            for a in SCHOOLS {
                for b in SCHOOLS {
                    let (Some(pa), Some(pb)) = (q.positions.get(a), q.positions.get(b)) else { continue };
                    let cell = out.entry((a.to_string(), b.to_string())).or_insert((0, 0));
                    cell.1 += 1;
                    if pa.answer == pb.answer {
                        cell.0 += 1;
                    }
                }
            }
        }
        out
    }

    /// Search questions, topics, terms, evidence and works; Arabic diacritics and letter forms, case and accents
    /// are ignored (النية finds النِّيَّة, wajib finds wājib). Every word must be found.
    pub fn search(&self, query: &str, lang: &str, limit: usize) -> Vec<Hit> {
        let words: Vec<String> = normalize(query).split_whitespace().map(str::to_string).collect();
        if words.is_empty() {
            return Vec::new();
        }
        let all = |text: &str| {
            let n = normalize(text);
            words.iter().all(|w| n.contains(w.as_str()))
        };
        let joined = |text: &Text| text.values().map(|v| v.as_str().map(str::to_string).unwrap_or_else(|| v.to_string()))
            .collect::<Vec<_>>().join(" ");
        let mut hits = Vec::new();
        for (t, q) in self.questions() {
            let mut hay = vec![joined(&q.text)];
            hay.extend(q.answers.iter().map(|a| joined(&a.label)));
            hay.extend(q.positions.values().filter_map(|p| p.note.as_ref()).map(joined));
            if all(&hay.join(" ")) {
                hits.push(Hit { kind: "question", id: format!("{}/{}", t.id, q.id), title: pick(&q.text, lang) });
            }
        }
        for t in &self.topics {
            if all(&format!("{} {} {}", t.id, joined(&t.title), joined(&t.lead))) {
                hits.push(Hit { kind: "topic", id: t.id.clone(), title: pick(&t.title, lang) });
            }
        }
        for g in &self.glossary {
            let senses: Vec<String> = self.school_terms.values().filter_map(|m| m.get(&g.id)).map(joined).collect();
            if all(&format!("{} {} {} {} {}", g.id, g.latin, g.ar, joined(&g.def), senses.join(" "))) {
                hits.push(Hit { kind: "term", id: g.id.clone(), title: format!("{}  {}", g.latin, g.ar) });
            }
        }
        for e in &self.evidence {
            if all(&format!("{} {} {} {}", e.id, e.ar, joined(&e.reference), joined(&e.text))) {
                hits.push(Hit { kind: "evidence", id: e.id.clone(), title: pick(&e.reference, lang) });
            }
        }
        for w in &self.works {
            if all(&format!("{} {} {} {} {}", w.id, w.title, w.title_ar, w.author, w.author_ar)) {
                hits.push(Hit { kind: "work", id: w.id.clone(), title: format!("{}, {}", w.author, w.title) });
            }
        }
        hits.truncate(limit);
        hits
    }
}

/// A search result: its kind ("question", "topic", "term", "evidence", "work"), its id and its title.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Hit {
    pub kind: &'static str,
    pub id: String,
    pub title: String,
}
