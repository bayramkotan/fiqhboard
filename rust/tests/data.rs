//! The bundled data reads, and holds together the way fiqhboard's validator requires.

use fiqhboard::{normalize, Agreement, Data, SCHOOLS};

#[test]
fn bundled_data_reads_and_holds_together() {
    let d = Data::bundled().expect("the bundled data reads");
    assert_eq!(d.schools.iter().map(|s| s.id.as_str()).collect::<Vec<_>>(), SCHOOLS);
    assert!(d.topics.len() >= 6);
    for (t, q) in d.questions() {
        assert!(q.answers.len() >= 2, "{}/{}", t.id, q.id);
        for s in SCHOOLS {
            let p = q.positions.get(s).unwrap_or_else(|| panic!("{}/{} has no {s}", t.id, q.id));
            assert!(q.answer(&p.answer).is_some(), "{}/{} {s}: unknown answer", t.id, q.id);
            if let Some(term) = &p.term {
                assert!(d.school_terms[s].contains_key(term), "{}/{} {s}: {term} not in its own dictionary", t.id, q.id);
            }
            assert!(d.bases.contains_key(&p.basis));
            assert!(!d.cite(&p.sources).is_empty(), "{}/{} {s}: no source", t.id, q.id);
        }
    }
    for s in SCHOOLS {
        assert!(d.relied_basis(s).is_some(), "{s} has a relied-upon basis");
    }
}

#[test]
fn questions_agreement_and_search() {
    let d = Data::bundled().unwrap();
    let niyya = d.topic("wudu.obligatory").unwrap().question("niyya").unwrap();
    assert_eq!(niyya.agreement(), Agreement::Differ);
    assert_eq!(niyya.alone().as_deref(), Some("hanafi"));
    let fatiha = d.topic("salat.recitation").unwrap().question("fatiha").unwrap();
    assert_eq!(fatiha.positions["hanafi"].term.as_deref(), Some("wajib"));
    let hits = d.search("النية", "en", 50);
    assert!(hits.iter().any(|h| h.kind == "question" && h.id == "wudu.obligatory/niyya"));
    assert!(d.search("wajib", "en", 50).iter().any(|h| h.kind == "term" && h.id == "wajib"));
    assert!(d.search("zzzz-nothing", "en", 50).is_empty());
    let pairs = d.pairwise(None);
    let (same, of) = pairs[&("hanafi".to_string(), "hanafi".to_string())];
    assert_eq!(same, of);
    assert_eq!(normalize("wājib"), "wajib");
}

#[test]
fn schools_and_usul() {
    let d = Data::bundled().unwrap();
    let hanafi = d.school("hanafi").unwrap();
    assert_eq!((hanafi.born, hanafi.died), (Some(80), Some(150)));
    let usul = d.usul.as_ref().unwrap();
    let medina = usul.rows.iter().find(|r| r.id == "amal_madina").unwrap();
    assert_eq!(medina.positions["maliki"].use_, "yes");
}

#[test]
fn a_folder_reads_the_same_and_stays_inside() {
    let folder = concat!(env!("CARGO_MANIFEST_DIR"), "/data");
    let d = Data::from_dir(folder).unwrap();
    assert_eq!(d.topics.len(), Data::bundled().unwrap().topics.len());
    assert!(Data::from_dir("/nonexistent-folder").is_err());
}

#[test]
fn scholars_read_and_chains_run() {
    let d = Data::bundled().unwrap();
    let s = d.scholars.as_ref().expect("scholars.json is in the catalog");
    assert!(s.people.len() >= 50);
    for l in &s.links {
        assert!(s.person(&l.from).is_some() && s.person(&l.to).is_some(), "{} → {}", l.from, l.to);
    }
    let line = s.teaching_chain("prophet", "abu_hanifa");
    assert_eq!(line.first().map(String::as_str), Some("prophet"));
    assert_eq!(line.last().map(String::as_str), Some("abu_hanifa"));
    assert!(s.ancestors("abu_hanifa").contains("prophet"));
    assert_eq!(s.find("hanifa").first().copied(), Some("abu_hanifa"));
    assert_eq!(fiqhboard::scholars::ce(150), 767);
}

#[test]
fn diagrams_are_read() {
    let d = Data::bundled().unwrap();
    assert!(!d.diagrams.is_empty());
    assert!(d.diagrams[0]["trees"]["hanafi"]["root"].is_object());
}

#[test]
fn figures_are_read() {
    let data = fiqhboard::Data::bundled().unwrap();
    assert!(!data.figures.is_empty());
    for f in &data.figures {
        assert!(data.topic(&f.topic).is_some(), "figure {} names an unknown topic", f.id);
        assert!(f.svg.starts_with("<svg"));
    }
    assert_eq!(data.figures_for("salat.times").len(), 1);
}
