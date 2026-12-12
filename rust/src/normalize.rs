//! Text folding for search — the same rules as fiqhboard's Python core (core/normalize.py, NORMALIZER_VERSION 1).
//!
//! Arabic: diacritics (harakat, tanwin, shadda, sukun, Quranic marks), tatweel and superscript alef are removed;
//! alef forms become bare alef; alef maqsura and hamza-on-ya become ya; hamza-on-waw becomes waw; ta marbuta
//! becomes ha; Persian kaf/ya become Arabic ones; Arabic-Indic digits become 0-9.
//! Latin scripts: lower-cased, accents removed, dotless ı folded to i, apostrophes and ʿayn/hamza signs removed.

use unicode_normalization::char::is_combining_mark;
use unicode_normalization::UnicodeNormalization;

fn removed(c: char) -> bool {
    let u = c as u32;
    matches!(u, 0x0610..=0x061A | 0x064B..=0x065F | 0x06D6..=0x06DC | 0x06DF..=0x06E8 | 0x06EA..=0x06ED)
        || matches!(c, '\u{0640}' | '\u{0670}' | '\'' | '`' | '\u{2018}' | '\u{2019}' | '\u{02BF}' | '\u{02BE}' | '\u{02BC}')
}

fn mapped(c: char) -> Option<char> {
    Some(match c {
        '\u{0623}' | '\u{0625}' | '\u{0622}' | '\u{0671}' => '\u{0627}',
        '\u{0649}' | '\u{0626}' | '\u{06CC}' => '\u{064A}',
        '\u{0624}' => '\u{0648}',
        '\u{0629}' => '\u{0647}',
        '\u{06A9}' => '\u{0643}',
        '\u{0131}' => 'i',
        '\u{0660}'..='\u{0669}' => char::from_digit(c as u32 - 0x0660, 10)?,
        '\u{06F0}'..='\u{06F9}' => char::from_digit(c as u32 - 0x06F0, 10)?,
        _ => return None,
    })
}

/// The text folded for search.
pub fn normalize(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    for c in text.chars() {
        if removed(c) {
            continue;
        }
        if let Some(m) = mapped(c) {
            out.push(m);
        } else if (0x0600..=0x06FF).contains(&(c as u32)) {
            out.push(c);
        } else {
            for d in c.nfkd().filter(|d| !is_combining_mark(*d)) {
                for l in d.to_lowercase() {
                    out.push(if l == '\u{0131}' { 'i' } else { l });
                }
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::normalize;

    #[test]
    fn folds_like_the_python_core() {
        assert_eq!(normalize("النِّيَّة"), normalize("النية"));
        assert_eq!(normalize("wājib"), "wajib");
        assert_eq!(normalize("Mu'ādh"), "muadh");
        assert_eq!(normalize("Müslim Işık"), "muslim isik");
        assert_eq!(normalize("أإآ ة ى ٣"), "ااا ه ي 3");
    }
}
