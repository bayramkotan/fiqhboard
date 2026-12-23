//! The scholars behind the four schools: who learned from whom, who met whom where, their generations.
//!
//! Read from scholars.json (the catalog's `scholars`); every link and meeting carries the passage of
//! al-Dhahabī's *Siyar aʿlām al-nubalāʾ* it rests on. The same answers as the Python package's `Scholars`.

use crate::Text;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::{HashSet, VecDeque};

/// The generations, oldest first.
pub const GENERATIONS: [&str; 6] = ["prophet", "sahaba", "tabiun", "atba", "atba_atba", "later"];

/// A passage a person, link or meeting rests on.
#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct Cite {
    pub work: String,
    #[serde(default)]
    pub vol: Option<Value>,
    #[serde(default)]
    pub page: Option<Value>,
    #[serde(default)]
    pub section: Option<String>,
    #[serde(default)]
    pub quote: Option<String>,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct Person {
    pub id: String,
    pub name: Text,
    pub generation: String,
    #[serde(default)]
    pub role: Option<String>,
    #[serde(default)]
    pub honor: Option<String>,
    #[serde(default)]
    pub school: Option<String>,
    #[serde(default)]
    pub born: Option<i64>,
    #[serde(default)]
    pub died: Option<i64>,
    #[serde(default)]
    pub cities: Vec<String>,
    #[serde(default)]
    pub life: Text,
    #[serde(default)]
    pub works: Vec<Text>,
    #[serde(default)]
    pub nasab: Vec<String>,
    #[serde(default)]
    pub sources: Vec<Cite>,
}

/// Teacher (`from`) to student (`to`): `suhba` (companionship), `studied` or `narrated`.
#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct Link {
    pub from: String,
    pub to: String,
    pub kind: String,
    #[serde(default)]
    pub place: Option<String>,
    #[serde(default)]
    pub sources: Vec<Cite>,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct Meeting {
    pub people: Vec<String>,
    #[serde(default)]
    pub place: Option<String>,
    #[serde(default)]
    pub about: Text,
    #[serde(default)]
    pub sources: Vec<Cite>,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct Named {
    pub id: String,
    pub name: Text,
    #[serde(default)]
    pub def: Text,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct City {
    pub id: String,
    pub name: Text,
    pub lon: f64,
    pub lat: f64,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct Scholars {
    #[serde(default)]
    pub generations: Vec<Named>,
    #[serde(default)]
    pub kinds: Vec<Named>,
    #[serde(default)]
    pub roles: Vec<Named>,
    #[serde(default)]
    pub cities: Vec<City>,
    pub people: Vec<Person>,
    #[serde(default)]
    pub links: Vec<Link>,
    #[serde(default)]
    pub meetings: Vec<Meeting>,
}

/// The honorific after a name, short, in a language.
pub fn honor(code: &str, lang: &str) -> &'static str {
    match (lang, code) {
        ("tr", "saw") => "(s.a.v.)",
        ("tr", "ra") => "(r.a.)",
        ("tr", "raha") => "(r.anhâ)",
        ("tr", "rh") => "(rh.)",
        ("ar", "saw") => "ﷺ",
        ("ar", "ra") => "رضي الله عنه",
        ("ar", "raha") => "رضي الله عنها",
        ("ar", "rh") => "رحمه الله",
        (_, "saw") => "ﷺ",
        (_, "rh") => "(rh)",
        _ => "(r)",
    }
}

impl Scholars {
    pub fn person(&self, id: &str) -> Option<&Person> {
        self.people.iter().find(|p| p.id == id)
    }

    /// The name in a language, with the honorific when asked.
    pub fn name(&self, id: &str, lang: &str, with_honor: bool) -> String {
        let Some(p) = self.person(id) else { return id.to_string() };
        let mut text = crate::pick(&p.name, lang);
        if let (true, Some(h)) = (with_honor, &p.honor) {
            text.push(' ');
            text.push_str(honor(h, lang));
        }
        text
    }

    pub fn teachers(&self, id: &str) -> Vec<&Link> {
        self.links.iter().filter(|l| l.to == id).collect()
    }

    pub fn students(&self, id: &str) -> Vec<&Link> {
        self.links.iter().filter(|l| l.from == id).collect()
    }

    pub fn meetings_of(&self, id: &str) -> Vec<&Meeting> {
        self.meetings.iter().filter(|m| m.people.iter().any(|p| p == id)).collect()
    }

    /// People whose name (any language) or id contains the words, folded the core's way; prefix matches first.
    pub fn find(&self, words: &str) -> Vec<&str> {
        let q = crate::normalize(words);
        if q.is_empty() {
            return Vec::new();
        }
        let names = |p: &Person| {
            let mut n: Vec<String> = p.name.values().filter_map(Value::as_str).map(crate::normalize).collect();
            n.push(crate::normalize(&p.id));
            n
        };
        let mut hits: Vec<(bool, usize, &str)> = self
            .people
            .iter()
            .filter_map(|p| {
                let n = names(p);
                let inside: Vec<&String> = n.iter().filter(|x| x.contains(&q)).collect();
                if inside.is_empty() {
                    return None;
                }
                let prefix = n.iter().any(|x| x.starts_with(&q));
                Some((!prefix, inside.iter().map(|x| x.len()).min().unwrap_or(0), p.id.as_str()))
            })
            .collect();
        hits.sort();
        hits.into_iter().map(|h| h.2).collect()
    }

    fn bfs(&self, a: &str, b: &str, teaching_only: bool) -> Vec<String> {
        let mut prev: std::collections::HashMap<String, Option<String>> = Default::default();
        prev.insert(a.to_string(), None);
        let mut todo = VecDeque::from([a.to_string()]);
        while let Some(cur) = todo.pop_front() {
            if cur == b {
                let mut path = vec![cur.clone()];
                let mut at = prev[&cur].clone();
                while let Some(p) = at {
                    at = prev[&p].clone();
                    path.push(p);
                }
                path.reverse();
                return path;
            }
            for l in &self.links {
                if l.from == cur && (!teaching_only || l.kind == "suhba" || l.kind == "studied") && !prev.contains_key(&l.to) {
                    prev.insert(l.to.clone(), Some(cur.clone()));
                    todo.push_back(l.to.clone());
                }
            }
        }
        Vec::new()
    }

    /// The shortest line of teaching from A down to B (or from B down to A); empty when there is none.
    pub fn chain(&self, a: &str, b: &str) -> Vec<String> {
        let down = self.bfs(a, b, false);
        if !down.is_empty() {
            return down;
        }
        self.bfs(b, a, false)
    }

    /// From A down to B through companionship and study alone (no mere narration); the plain shortest line
    /// when study alone does not reach.
    pub fn teaching_chain(&self, a: &str, b: &str) -> Vec<String> {
        let line = self.bfs(a, b, true);
        if line.is_empty() { self.chain(a, b) } else { line }
    }

    /// Everyone above in the chains (teachers, their teachers … up to the Prophet ﷺ).
    pub fn ancestors(&self, id: &str) -> HashSet<String> {
        self.walk(id, true)
    }

    pub fn descendants(&self, id: &str) -> HashSet<String> {
        self.walk(id, false)
    }

    fn walk(&self, id: &str, up: bool) -> HashSet<String> {
        let mut seen = HashSet::new();
        let mut todo = vec![id.to_string()];
        while let Some(cur) = todo.pop() {
            for l in &self.links {
                let next = if up && l.to == cur { Some(&l.from) } else if !up && l.from == cur { Some(&l.to) } else { None };
                if let Some(n) = next {
                    if seen.insert(n.clone()) {
                        todo.push(n.clone());
                    }
                }
            }
        }
        seen.remove(id);
        seen
    }

    /// People grouped by generation, oldest generation first, each group by year of death.
    pub fn by_generation(&self) -> Vec<(String, Vec<&Person>)> {
        GENERATIONS
            .iter()
            .map(|g| {
                let mut ps: Vec<&Person> = self.people.iter().filter(|p| p.generation == *g).collect();
                ps.sort_by_key(|p| p.died.unwrap_or(i64::MAX));
                (g.to_string(), ps)
            })
            .filter(|(_, ps)| !ps.is_empty())
            .collect()
    }
}

/// The Common Era year a hijri year mostly falls in.
pub fn ce(ah: i64) -> i64 {
    (ah as f64 * 0.970229 + 621.5643).round() as i64
}
