//! Large figures for the graphs. It only sends its drawings: dotop has the values and the place.
mod host;
use host::Call;
use std::io::{self, Write};

const CHARACTERS: &str = "0123456789.%";
/// From small to large; dotop takes the largest that fits. Each size has a line per row of dots, with the characters in the order above.
const SIZES: [&[&str]; 3] = [
    &[
        "### .#. ### ### #.# ### ### ### ### ### . #.#",
        "#.# ##. ..# ..# #.# #.. #.. ..# #.# #.# . ..#",
        "#.# .#. ..# .## #.# ### ### ..# ### #.# . .#.",
        "#.# .#. ### ..# ### ..# #.# .#. #.# ### . .#.",
        "#.# .#. #.. ..# ..# ..# #.# .#. #.# ..# . #..",
        "### ### ### ### ..# ### ### .#. ### ### # #.#",
    ],
    &[
        ".###. ..##. .###. .###. ...## ##### .###. ##### .###. .###. .. ##..#",
        "##.## .###. ##.## ##.## ..### ##... ##.## ##### ##.## ##.## .. ##..#",
        "##.## ####. ...## ...## .#.## ##... ##... ...## ##.## ##.## .. ...#.",
        "##.## ..##. ...## ..##. ##.## ####. ####. ...## .###. ##.## .. ..#..",
        "##.## ..##. ..##. ...## ##### ...## ##.## ..##. ##.## .#### .. ..#..",
        "##.## ..##. .##.. ...## ##### ...## ##.## ..##. ##.## ...## .. .#...",
        "##.## ..##. ##... ##.## ...## ##.## ##.## .##.. ##.## ##.## ## #..##",
        ".###. .#### ##### .###. ...## .###. .###. .##.. .###. .###. ## #..##",
    ],
    &[
        ".#####. ..###.. .#####. .#####. ##...## ####### .#####. ####### .#####. .#####. .. ##...##",
        "####### .####.. ####### ####### ##...## ####### ####### ####### ####### ####### .. ##...##",
        "##...## ..###.. ##...## ##...## ##...## ##..... ##..... .....## ##...## ##...## .. ....##.",
        "##...## ..###.. .....## .....## ##...## ##..... ##..... ....##. ##...## ##...## .. ....##.",
        "##...## ..###.. ....##. ..####. ####### ######. ######. ....##. .#####. ####### .. ...##..",
        "##...## ..###.. ...##.. ..####. ####### ####### ####### ...##.. .#####. .###### .. ...##..",
        "##...## ..###.. ..##... .....## .....## .....## ##...## ...##.. ##...## .....## .. ..##...",
        "##...## ..###.. .##.... ##...## .....## ##...## ##...## ..##... ##...## .....## .. ..##...",
        "####### ####### ####### ####### .....## ####### ####### ..##... ####### ####### ## ##...##",
        ".#####. ####### ####### .#####. .....## .#####. .#####. ..##... .#####. .#####. ## ##...##",
    ],
];

/// The same for the ASCII style, as on a calculator: its seven lines are top, upper left, upper right, middle, lower left, lower right and bottom.
const LINES: [&str; 10] = ["1110111", "0010010", "1011101", "1011011", "0111010", "1101011", "1101111", "1010010", "1111111", "1111011"];
/// Width and height of each half, in characters.
const ASCII: [(usize, usize); 2] = [(1, 1), (3, 2)];
fn ascii() -> impl Iterator<Item = String> {
    ASCII.iter().enumerate().flat_map(|(size, &(wide, half))| {
        let digits = LINES.iter().enumerate().map(move |(digit, lines)| {
            let on = |i: usize, ch: &'static str| if lines.as_bytes()[i] == b'1' { ch } else { " " };
            let mut rows = vec![format!(" {} ", on(0, "_").repeat(wide))];
            for (left, right, end) in [(1, 2, 3), (4, 5, 6)] {
                for row in 1..=half { rows.push(format!("{}{}{}", on(left, "|"), if row == half { on(end, "_") } else { " " }.repeat(wide), on(right, "|"))); }
            }
            format!("ascii {size} {digit} {}", rows.join(","))
        });
        let height = half * 2 + 1;
        let signs = [format!("ascii {size} . {}.", " ,".repeat(height - 1)), format!("ascii {size} % {}", if half == 1 { "   ,o /,/ o" } else { "     ,o   /,   / ,  /  , /  o" })];
        digits.chain(signs)
    })
}

fn glyphs() -> impl Iterator<Item = String> {
    SIZES.iter().enumerate().flat_map(|(size, rows)| CHARACTERS.chars().enumerate().map(move |(i, ch)| {
        let drawing: Vec<_> = rows.iter().map(|row| row.split(' ').nth(i).unwrap_or(".")).collect();
        format!("glyph {size} {ch} {}", drawing.join("/"))
    }))
}

/// Cells of the figures in each style, made by tools/make-numbers.py. A line with only a name starts a style.
const FIGURES: &str = include_str!("figures.txt");
/// Its styles, the first one by default, with their names in English and Spanish.
const STYLES: [(&str, &str, &str); 8] = [
    ("segments", "Segments", "Segmentos"), ("hexagon", "Hexagon", "Hexágono"), ("mosaic", "Mosaic", "Mosaico"), ("gems", "Gems", "Gemas"),
    ("round", "Round", "Redondo"), ("thin", "Thin", "Fino"), ("tracks", "Tracks", "Pistas"), ("sunset", "Sunset", "Atardecer"),
];
/// The cells of a style and its figures, of one size or of both.
fn figures(style: &str, sizes: usize) -> impl Iterator<Item = &'static str> {
    let style = STYLES.iter().find(|s| s.0 == style).unwrap_or(&STYLES[0]).0;
    FIGURES.lines().skip_while(move |l| *l != style).skip(1).take_while(|l| l.contains(' ')).filter(move |l| sizes > 1 || l.starts_with("tile s") || l.starts_with("figure 0"))
}
/// Everything that is said to dotop.
fn lines(call: &Call) -> Vec<String> {
    let mut all = vec!["DOTOP/1 numbers".to_string(), "name BIGN".into(), "about The percentages of CPU, GPU and RAM in figures that you can read from afar, in eight styles.|Los porcentajes de CPU, GPU y RAM en cifras que se leen de lejos, con ocho estilos.".into()];
    if call.draws_cells() {
        let values: Vec<_> = STYLES.iter().map(|s| format!("{}={}", s.0, call.tr(s.1, s.2))).collect();
        all.push(format!("option style {}|{}", call.tr("BIGN style", "Estilo de BIGN"), values.join("|")));
        all.push(format!("option glow {}|soft={}|strong={}|off={}", call.tr("BIGN glow", "Halo de BIGN"), call.tr("Soft", "Suave"), call.tr("Strong", "Intenso"), call.tr("Off", "Sin halo")));
        all.push(format!("glow {}", match call.option("glow") { Some("off") => 0, Some("strong") => 100, _ => 60 }));
        all.push(format!("option size {}|normal={}|large={}", call.tr("BIGN size", "Tamaño de BIGN"), call.tr("Normal", "Normal"), call.tr("Large", "Grande")));
        // The large one also needs the other, for the windows without room.
        let sizes = if call.option("size") == Some("large") { 2 } else { 1 };
        all.extend(figures(call.option("style").unwrap_or_default(), sizes).map(String::from));
        // For the windows that cannot keep drawings, one or two of the old sizes. The sign is ordinary text there too.
        all.extend(glyphs().chain(ascii()).filter(|l| (0..sizes).any(|n| l.starts_with(&format!("glyph {n}")) || l.starts_with(&format!("ascii {n}"))) && l.split(' ').nth(2) != Some("%")));
    } else { all.extend(glyphs().chain(ascii())); }
    // Nothing else to say: what has been sent stays valid.
    all.extend(["large cpu gpu ram modules".into(), "keep".into()]);
    all
}

fn run(call: &Call) -> io::Result<()> {
    let mut out = io::stdout().lock();
    for line in lines(call) { writeln!(out, "{line}")?; }
    out.flush()
}

fn main() {
    let call = Call::read();
    if call.action.is_some() { std::process::exit(2); } // this module has none
    // It has said `keep`: what was sent stays valid, so it ends here and takes no memory.
    let _ = run(&call);
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn every_character_is_a_clean_rectangle() {
        for rows in SIZES {
            let widths = |row: &str| row.split(' ').map(str::len).collect::<Vec<_>>();
            assert!(rows.iter().all(|r| widths(r) == widths(rows[0]) && widths(r).len() == CHARACTERS.len()));
            assert!(rows.iter().all(|r| r.bytes().all(|b| matches!(b, b'#' | b'.' | b' '))));
        }
        let all: Vec<_> = glyphs().collect();
        assert_eq!((all.len(), all[1].as_str()), (36, "glyph 0 1 .#./##./.#./.#./.#./###"));
        assert!(all.iter().all(|l| l.len() < 256));
        let text: Vec<_> = ascii().collect();
        assert_eq!((text.len(), text[2].as_str(), text[4].as_str()), (24, "ascii 0 2  _ , _|,|_ ", "ascii 0 4    ,|_|,  |"));
        assert_eq!((text[12].as_str(), text[10].as_str()), ("ascii 1 0  ___ ,|   |,|   |,|   |,|___|", "ascii 0 .  , ,."));
    }
    #[test]
    fn every_style_draws_every_figure_with_few_cells() {
        for (style, ..) in STYLES {
            let all: Vec<_> = figures(style, 2).collect();
            for (size, letter, side) in [("0", 's', 3), ("1", 'l', 5)] {
                let cells: Vec<_> = all.iter().filter_map(|l| l.strip_prefix("tile ")?.split_once(' ')).filter(|c| c.0.starts_with(letter)).collect();
                let drawn: Vec<Vec<&str>> = all.iter().filter_map(|l| l.strip_prefix("figure ")).map(|l| l.split(' ').collect()).filter(|l: &Vec<&str>| l[0] == size).collect();
                // The window has room for 96, and the icons need theirs.
                assert!((20..=38).contains(&cells.len()) && cells.iter().all(|c| c.1.len() == 128), "{style} {size} {}", cells.len());
                assert_eq!(drawn.iter().map(|l| l[1]).collect::<String>(), "0123456789.", "{style} {size}");
                for l in drawn { assert!(l[2].split('/').count() == side && l[2].split(['/', ',']).all(|n| n == "-" || cells.iter().any(|c| c.0 == n)), "{l:?}"); }
            }
            assert!(figures(style, 1).count() < all.len() && figures(style, 1).all(|l| !l.starts_with("figure 1") && l.len() < 256) && all.iter().all(|l| l.len() < 256));
        }
        assert!(figures("other", 1).eq(figures("segments", 1)) && !figures("thin", 1).eq(figures("segments", 1)));
    }
    #[test]
    fn it_starts_with_segments_a_soft_glow_and_the_normal_size() {
        let new = |args: &str| lines(&Call::parse(format!("run --dotop 1.0.0 {args}").split_whitespace().map(String::from)));
        let start = new("");
        assert!(start == new("--option style=segments --option glow=soft --option size=normal") && start.contains(&"glow 60".into()) && !start.iter().any(|l| l.starts_with("figure 1")));
        assert!(new("--option glow=off").contains(&"glow 0".into()) && new("--option size=large").iter().any(|l| l.starts_with("figure 1")));
    }
    #[test]
    fn without_cells_it_says_the_plain_figures() {
        let old = lines(&Call::default());
        assert!(old.len() == 65 && old.iter().all(|l| l.len() < 256) && !old.iter().any(|l| l.starts_with("option") || l.starts_with("tile")));
    }
}
