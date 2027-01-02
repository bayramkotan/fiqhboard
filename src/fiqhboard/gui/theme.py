"""Visual identity of fiqhboard, shared with isnady.

Lapis blue for structure, gold for the accent, as in illuminated manuscripts. Arabic is set in Amiri
(bundled, SIL OFL), a naskh in the Bulaq press tradition; interface chrome keeps the system font.

Thirteen named themes; "system" follows the light or dark scheme of the desktop, with a light theme and a dark theme
of the reader's choice (Preferences → Look). Every colour of a theme can be overridden, separately for the light
themes and the dark ones (Preferences → Colours, as in isnady); the fonts of the interface, of the reading text and
of Arabic are the reader's too (Preferences → Fonts).
Answer colours: each answer of a row gets its own colour, so the eye sees who stands with whom. The words are
always written as well; the colour only helps.
"""

from dataclasses import dataclass, replace
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory

from fiqhboard import config

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT_DIR = ASSETS / "fonts"
ICON_DIR = ASSETS / "icons"
ARABIC_FAMILY = "Amiri"          # the bundled face; the reader may choose another (config "arabic.family")


@dataclass(frozen=True)
class Tokens:
    dark: bool
    window: str        # app background
    surface: str       # cards, inputs
    border: str
    ink: str           # main text
    muted: str         # secondary text
    lapis: str         # primary
    lapis_soft: str    # hover / selected backgrounds
    gold: str          # accent
    gilt: str          # soft gold background
    sidebar: str
    sidebar_ink: str
    sidebar_muted: str
    sidebar_selected: str
    pill: str


LIGHT = Tokens(
    dark=False, window="#EEF1F5", surface="#FFFFFF", border="#D9DFE7", ink="#18212C", muted="#5B6878",
    lapis="#1D4777", lapis_soft="#E3EBF5", gold="#A47E24", gilt="#F2E2B3",
    sidebar="#14304F", sidebar_ink="#F1F4F8", sidebar_muted="#9DB0C6", sidebar_selected="#22466F",
    pill="#EDF1F6",
)
DARK = Tokens(
    dark=True, window="#10151C", surface="#18202A", border="#2A3542", ink="#E4E9EF", muted="#8E9BAA",
    lapis="#7FAEE0", lapis_soft="#1F2C3B", gold="#D6B25E", gilt="#4B3C17",
    sidebar="#0B1522", sidebar_ink="#E4E9EF", sidebar_muted="#7D8FA5", sidebar_selected="#1A2D45",
    pill="#222C38",
)
PAPER = Tokens(
    dark=False, window="#F3EEE4", surface="#FFFCF6", border="#E2D8C8", ink="#2B241C", muted="#776A59",
    lapis="#8A3B1F", lapis_soft="#F1E2D4", gold="#A8792A", gilt="#F3DFAE",
    sidebar="#3A2A1E", sidebar_ink="#F6EEE3", sidebar_muted="#BCAA93", sidebar_selected="#55402E",
    pill="#EFE6D8",
)
SLATE = Tokens(
    dark=False, window="#F5F6F8", surface="#FFFFFF", border="#E2E5EA", ink="#111827", muted="#646B78",
    lapis="#4338CA", lapis_soft="#ECEDFE", gold="#C2700A", gilt="#FCE7C2",
    sidebar="#FFFFFF", sidebar_ink="#111827", sidebar_muted="#646B78", sidebar_selected="#ECEDFE",
    pill="#F0F2F5",
)
EMERALD = Tokens(
    dark=False, window="#EFF5F2", surface="#FFFFFF", border="#D3E2DB", ink="#13241D", muted="#58706A",
    lapis="#0F6E66", lapis_soft="#DCF0EA", gold="#B0741C", gilt="#F6E1B2",
    sidebar="#0B3B33", sidebar_ink="#EAF6F2", sidebar_muted="#93BCB1", sidebar_selected="#14544A",
    pill="#E7F1ED",
)
MIDNIGHT = Tokens(
    dark=True, window="#0D1117", surface="#161B22", border="#2A313C", ink="#E6EDF3", muted="#8B949E",
    lapis="#5CC8BC", lapis_soft="#16302E", gold="#E3B341", gilt="#4A3A12",
    sidebar="#090C10", sidebar_ink="#E6EDF3", sidebar_muted="#7D8590", sidebar_selected="#18242C",
    pill="#21262D",
)
CONTRAST = Tokens(
    dark=True, window="#000000", surface="#0B0B0B", border="#BDBDBD", ink="#FFFFFF", muted="#D4D4D4",
    lapis="#FFD400", lapis_soft="#2E2A00", gold="#FFD400", gilt="#5C4D00",
    sidebar="#000000", sidebar_ink="#FFFFFF", sidebar_muted="#D4D4D4", sidebar_selected="#262626",
    pill="#1A1A1A",
)
SAND = Tokens(
    dark=False, window="#F4EFE6", surface="#FFFDF9", border="#E4DACA", ink="#2A2118", muted="#7A6B58",
    lapis="#2E5E7E", lapis_soft="#E2ECF1", gold="#B4812E", gilt="#F4E3BE",
    sidebar="#E9DFCF", sidebar_ink="#2A2118", sidebar_muted="#7A6B58", sidebar_selected="#DCCDB5",
    pill="#EFE7DA",
)
ROSE = Tokens(
    dark=False, window="#F7F1F2", surface="#FFFFFF", border="#E8D9DC", ink="#2A1C20", muted="#7D6468",
    lapis="#8E2F4A", lapis_soft="#F5E1E7", gold="#A8742A", gilt="#F4E1BC",
    sidebar="#3B1B26", sidebar_ink="#F8EDF0", sidebar_muted="#C29AA6", sidebar_selected="#58293A",
    pill="#F2E8EA",
)
OCEAN = Tokens(
    dark=False, window="#EDF3F7", surface="#FFFFFF", border="#D2E0EA", ink="#0F2230", muted="#557083",
    lapis="#0A6A9A", lapis_soft="#DDEEF7", gold="#C08A1E", gilt="#F7E6B8",
    sidebar="#0B3A55", sidebar_ink="#EAF4FA", sidebar_muted="#8FB6CD", sidebar_selected="#145170",
    pill="#E5EEF4",
)
OLIVE = Tokens(
    dark=False, window="#F1F1E8", surface="#FFFFFA", border="#DADBC8", ink="#22241A", muted="#6A6D57",
    lapis="#55622A", lapis_soft="#E8EBD5", gold="#A86F22", gilt="#F2DFB4",
    sidebar="#2F3519", sidebar_ink="#F2F3E6", sidebar_muted="#AFB58D", sidebar_selected="#444C26",
    pill="#EAEBDD",
)
COFFEE = Tokens(
    dark=True, window="#17120E", surface="#211A14", border="#3A2E24", ink="#EDE3D6", muted="#A8988A",
    lapis="#D9A066", lapis_soft="#35281C", gold="#E6C277", gilt="#4A3816",
    sidebar="#100C09", sidebar_ink="#EDE3D6", sidebar_muted="#8F7E6E", sidebar_selected="#2C2118",
    pill="#2A2119",
)
INK = Tokens(
    dark=True, window="#12131A", surface="#1A1C25", border="#2E3140", ink="#E7E8F0", muted="#9094A8",
    lapis="#A49AF5", lapis_soft="#262640", gold="#E8B960", gilt="#463714",
    sidebar="#0C0D12", sidebar_ink="#E7E8F0", sidebar_muted="#7E8296", sidebar_selected="#20223A",
    pill="#232532",
)
THEMES = {   # key: (name, description, tokens)
    "light": ("Lapis", "Lapis and gold of illuminated manuscripts", LIGHT),
    "dark": ("Lapis Night", "The same, by night", DARK),
    "paper": ("Paper", "Warm cream and ink, for long reading", PAPER),
    "slate": ("Slate", "Quiet and modern, a light sidebar", SLATE),
    "emerald": ("Emerald", "Green and gold", EMERALD),
    "midnight": ("Midnight", "Deep dark with teal", MIDNIGHT),
    "contrast": ("High Contrast", "Black, white and yellow, for low vision", CONTRAST),
    "sand": ("Sand", "Desert sand with a light sidebar", SAND),
    "rose": ("Rose", "Deep rose and gold", ROSE),
    "ocean": ("Ocean", "Sea blue and sunlit gold", OCEAN),
    "olive": ("Olive", "Olive green of Andalusian gardens", OLIVE),
    "coffee": ("Coffee", "Warm brown by night", COFFEE),
    "ink": ("Ink", "Violet ink by night", INK),
}
LIGHT_THEMES = tuple(k for k, v in THEMES.items() if not v[2].dark)
DARK_THEMES = tuple(k for k, v in THEMES.items() if v[2].dark)

# The colours a reader may override (Preferences → Colours): token, label, what it paints.
COLOR_TOKENS = (
    ("window", "Background", "behind the pages"),
    ("surface", "Cards", "rows, cards, fields"),
    ("border", "Borders", "lines around cards and fields"),
    ("ink", "Text", "the main text"),
    ("muted", "Quiet text", "hints, notes, labels"),
    ("lapis", "Accent", "buttons, links, selection"),
    ("gold", "Gold", "headings, the selected row, marks"),
    ("sidebar", "Sidebar", "the navigation on the left"),
    ("sidebar_ink", "Sidebar text", "the words in the sidebar"),
)

# One colour per answer of a row, in the row's answer order: (strong, soft background). Four palettes (config
# "view.answer_palette"): classic; colorblind (Okabe–Ito hues: told apart without red/green); soft; mono (one hue,
# the words alone tell the answers apart).
ANSWER_PALETTES = {
    "classic": {
        False: [("#1D6B4F", "#E1F1EA"), ("#9A3B2E", "#F6E3DF"), ("#8A6512", "#F5EBCF"), ("#4A3F8C", "#E8E5F6")],
        True: [("#7FD0A8", "#173328"), ("#EE9A8B", "#3A1F1B"), ("#E5C46A", "#3A2F12"), ("#AFA4F0", "#26223F")],
    },
    "colorblind": {
        False: [("#005A8E", "#DCEBF5"), ("#A65400", "#F8E6D3"), ("#6B4A8A", "#ECE3F3"), ("#00705A", "#D8F0EA")],
        True: [("#56B4E9", "#12283A"), ("#E69F00", "#3A2A0C"), ("#CC79A7", "#35202E"), ("#2FC8A4", "#10302A")],
    },
    "soft": {
        False: [("#3F6E5C", "#EAF3EE"), ("#8A5149", "#F6ECEA"), ("#7E6A3A", "#F4EFE2"), ("#5C5684", "#EEEDF5")],
        True: [("#A6CDB9", "#1C2B24"), ("#E0B3AC", "#2F2321"), ("#D8C794", "#2E2A1C"), ("#C1BCE6", "#24223A")],
    },
    "mono": {
        False: [("#1D4777", "#E3EBF5"), ("#34577F", "#EAF0F6"), ("#4D6886", "#EEF2F6"), ("#5F738A", "#F1F3F6")],
        True: [("#A9CBEF", "#1B2939"), ("#93B6DB", "#1D2A38"), ("#7FA0C4", "#1F2A36"), ("#6E8CAD", "#212A34")],
    },
}
ANSWER_PALETTE_NAMES = {"classic": "Classic", "colorblind": "Colour-blind safe", "soft": "Soft", "mono": "One colour"}
ANSWER_COLORS = ANSWER_PALETTES["classic"]

# A question whose answers form a scale (any part < a quarter < the whole head) is shaded in one hue, light to deep,
# so the eye reads "more" and not "another".
SCALE_COLORS = {
    False: [("#2F6299", "#E8EFF8"), ("#1D4777", "#D2DFEE"), ("#FFFFFF", "#1D4777"), ("#FFFFFF", "#0E2742")],
    True: [("#A9CBEF", "#1B2939"), ("#D6E6F7", "#2A4566"), ("#0D1A29", "#7FAEE0"), ("#0D1A29", "#B8D4F2")],
}

_current: Tokens = LIGHT
TEXT_SCALE_MIN, TEXT_SCALE_MAX, TEXT_SCALE_STEP = 0.8, 1.6, 0.1


def current() -> Tokens:
    return _current


def answer_palette() -> str:
    value = config.get("view.answer_palette")
    return value if value in ANSWER_PALETTES else "classic"


def answer_color(index: int) -> tuple[str, str]:
    palette = ANSWER_PALETTES[answer_palette()][_current.dark]
    return palette[index % len(palette)]


def scale_color(index: int) -> tuple[str, str]:
    palette = SCALE_COLORS[_current.dark]
    return palette[min(index, len(palette) - 1)]


def theme_mode() -> str:
    return config.get("view.theme")


def set_theme_mode(mode: str) -> None:
    config.set("view.theme", mode if mode in config.THEMES else "system")


def text_scale() -> float:
    return float(config.get("view.text_scale"))


def set_text_scale(value: float) -> float:
    value = round(min(max(value, TEXT_SCALE_MIN), TEXT_SCALE_MAX), 2)
    config.set("view.text_scale", value)
    return value


def load_fonts() -> bool:
    ok = False
    for name in ("Amiri-Regular.ttf", "Amiri-Bold.ttf"):
        path = FONT_DIR / name
        if path.exists() and QFontDatabase.addApplicationFont(str(path)) != -1:
            ok = True
    return ok


def pt(size: float) -> float:
    """A point size times the reader's text size (View → Text size)."""
    return round(size * text_scale(), 1)


def arabic_scale() -> float:
    return float(config.get("view.arabic_scale"))


def arabic_family() -> str:
    """The face every Arabic text is set in: the reader's choice (Preferences → Fonts), Amiri by default."""
    return config.get("arabic.family") or ARABIC_FAMILY


def reading_family() -> str:
    """The face of the reading text (questions, answers, notes, definitions); "" = the interface font."""
    return config.get("reading.family") or ""


def book_size() -> float:
    """The point size of a book's text in the reader (Preferences → Reading), times the reader's text size."""
    return round(float(config.get("reading.book_size")) * text_scale(), 1)


def book_line() -> int:
    """The line height of a book's text, in percent of the font size."""
    return int(config.get("reading.book_line"))


def arabic_font(point_size: float, bold: bool = False) -> QFont:
    font = QFont(arabic_family())
    font.setPointSizeF(round(pt(point_size) * arabic_scale(), 1))
    font.setBold(bold)
    return font


def font_css(font: QFont) -> str:
    """The font as style-sheet text. A widget with its own style sheet ignores setFont()."""
    weight = "700" if font.bold() else "400"
    return f"font-family: '{font.family()}'; font-size: {font.pointSizeF():.1f}pt; font-weight: {weight};"


def _is_dark_scheme() -> bool:
    hints = QGuiApplication.styleHints()
    if getattr(hints, "colorScheme", None) is not None:
        return hints.colorScheme() == Qt.ColorScheme.Dark
    return QGuiApplication.palette().color(QPalette.ColorRole.Window).lightness() < 128


def _palette(t: Tokens) -> QPalette:
    p = QPalette()
    role = QPalette.ColorRole
    p.setColor(role.Window, QColor(t.window))
    p.setColor(role.WindowText, QColor(t.ink))
    p.setColor(role.Base, QColor(t.surface))
    p.setColor(role.AlternateBase, QColor(t.window))
    p.setColor(role.Text, QColor(t.ink))
    p.setColor(role.Button, QColor(t.surface))
    p.setColor(role.ButtonText, QColor(t.ink))
    p.setColor(role.Highlight, QColor(t.lapis))
    p.setColor(role.HighlightedText, QColor(t.surface if not t.dark else t.window))
    p.setColor(role.ToolTipBase, QColor(t.surface))
    p.setColor(role.ToolTipText, QColor(t.ink))
    p.setColor(role.PlaceholderText, QColor(t.muted))
    p.setColor(role.Link, QColor(t.lapis))
    for r in (role.Text, role.WindowText, role.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, r, QColor(t.muted))
    return p


def _icon(name: str, t: Tokens) -> str:
    return (ICON_DIR / f"{name}-{'dark' if t.dark else 'light'}.svg").as_posix()


def stylesheet(t: Tokens) -> str:
    chevron = _icon("chevron", t)
    on_lapis = t.surface if not t.dark else t.window
    s = text_scale()
    arabic = arabic_family()
    body = reading_family()
    reading = f"font-family: '{body}';" if body else ""
    return f"""
    QMainWindow, QWidget#Page {{ background: {t.window}; }}
    QMenuBar {{ background: {t.window}; color: {t.ink}; border-bottom: 1px solid {t.border}; padding: 2px 6px; }}
    QMenuBar::item {{ background: transparent; padding: 5px 10px; border-radius: 5px; }}
    QMenuBar::item:selected {{ background: {t.lapis_soft}; }}
    QMenu {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; padding: 6px 0; }}
    QMenu::item {{ padding: 6px 28px 6px 26px; }}
    QMenu::item:selected {{ background: {t.lapis_soft}; color: {t.ink}; }}
    QMenu::item:disabled {{ color: {t.muted}; }}
    QMenu::separator {{ height: 1px; background: {t.border}; margin: 5px 12px; }}
    QMenu::indicator {{ width: 14px; height: 14px; left: 7px; }}
    QToolTip {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; padding: 4px 6px; }}
    QDialog {{ background: {t.window}; }}

    /* sidebar */
    QFrame#Sidebar {{ background: {t.sidebar}; border: none;
                      border-right: 1px solid {t.border if t.sidebar.upper() == t.surface.upper() else t.sidebar}; }}
    QLabel#Wordmark {{ color: {t.sidebar_ink}; }}
    QLabel#WordmarkArabic {{ color: {t.gold}; }}
    QLabel#SidebarFooter {{ color: {t.sidebar_muted}; font-size: 8.5pt; }}
    QLabel#SidebarHeading {{ color: {t.gold}; font-size: 10pt; font-weight: 700; letter-spacing: 0.8px;
                             padding: 2px 26px 4px 26px; }}
    QListWidget#Nav {{ background: transparent; border: none; outline: none; color: {t.sidebar_ink};
                       padding: 0 12px; }}
    QListWidget#Nav::item {{ padding-left: 8px; margin: 1px 2px; border-radius: 8px; color: {t.sidebar_muted};
                             font-size: 9pt; }}
    QListWidget#Nav::item:hover {{ background: {t.sidebar_selected}; color: {t.sidebar_ink}; }}
    QListWidget#Nav::item:selected {{ background: {t.sidebar_selected}; color: {t.sidebar_ink};
                                      border-left: 3px solid {t.gold}; }}
    QTreeWidget#Topics {{ background: transparent; border: none; outline: none; color: {t.sidebar_ink};
                          font-size: 10.5pt; }}
    QTreeWidget#Topics::item {{ padding: 6px 6px; border-radius: 7px; }}
    QTreeWidget#Topics::item:hover {{ background: {t.sidebar_selected}; color: {t.sidebar_ink}; }}
    QTreeWidget#Topics::item:selected {{ background: {t.sidebar_selected}; color: {t.sidebar_ink}; }}
    QTreeWidget#Topics::branch, QTreeWidget#Topics::branch:selected {{ background: transparent; border: none; }}

    /* page head */
    QLabel#Crumbs {{ color: {t.muted}; font-size: {8.5 * s:.1f}pt; font-weight: 600; letter-spacing: 0.4px; }}
    QLabel#PageTitle {{ color: {t.ink}; font-family: '{arabic}'; font-size: {24 * s:.1f}pt; font-weight: 700; }}
    QLabel#Section {{ color: {t.ink}; font-family: '{arabic}'; font-size: {15 * s:.1f}pt; font-weight: 700; }}
    QLabel#Hint {{ color: {t.muted}; font-size: {9 * s:.1f}pt; }}
    QLabel#PageTitleArabic {{ color: {t.gold}; }}
    QLabel#Lead {{ color: {t.muted}; {reading} font-size: {10.5 * s:.1f}pt; }}
    QFrame#Draft {{ background: {t.gilt}; border: 1px solid {t.gold}; border-radius: 9px; }}
    QFrame#Draft QLabel {{ color: {t.ink}; background: transparent; font-size: {9 * s:.1f}pt; }}

    /* controls */
    QPushButton#Segment {{ background: {t.surface}; color: {t.muted}; border: 1.5px solid {t.border};
                          border-radius: 8px; padding: 5px 14px; font-weight: 600; }}
    QPushButton#Segment:hover {{ border-color: {t.lapis}; color: {t.ink}; }}
    QPushButton#Segment:checked {{ background: {t.lapis}; color: {on_lapis}; border-color: {t.lapis}; }}
    QLabel#FilterTitle {{ color: {t.muted}; font-size: 8.5pt; font-weight: 600; letter-spacing: 0.3px; }}
    QLabel#Summary {{ color: {t.muted}; }}
    QLineEdit {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 9px;
                 padding: 7px 12px; }}
    QLineEdit:focus {{ border: 1.5px solid {t.lapis}; }}
    QComboBox {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 7px;
                 padding: 5px 10px; min-height: 18px; combobox-popup: 0; }}
    QComboBox::drop-down {{ border: none; width: 24px; }}
    QComboBox::down-arrow {{ image: url("{chevron}"); width: 12px; height: 12px; }}
    QPushButton#Link {{ background: transparent; color: {t.lapis}; border: none; padding: 2px 4px; font-weight: 600;
                        text-align: left; }}
    QPushButton#Link:hover {{ color: {t.gold}; }}

    /* the matrix */
    QScrollArea#Scroll, QWidget#ScrollBody {{ background: {t.window}; border: none; }}
    QLabel#SchoolHead {{ color: {t.ink}; font-weight: 700; font-size: {10.5 * s:.1f}pt; }}
    QLabel#SchoolHeadArabic {{ color: {t.gold}; }}
    QFrame#Row {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 12px; }}
    QFrame#Row:hover {{ border-color: {t.lapis}; }}
    QFrame#Row[selected="true"] {{ border: 2px solid {t.gold}; }}
    QFrame#Row QLabel {{ background: transparent; }}
    QLabel#Question {{ color: {t.ink}; {reading} font-weight: 600; font-size: {10.5 * s:.1f}pt; }}
    QLabel#Agree {{ color: {t.lapis}; background: {t.lapis_soft}; border-radius: 8px; padding: 1px 9px;
                   font-size: {8.5 * s:.1f}pt; font-weight: 700; }}
    QLabel#Differ {{ color: {t.gold}; border: 1px solid {t.gold}; border-radius: 8px; padding: 1px 9px;
                    font-size: {8.5 * s:.1f}pt; font-weight: 700; }}
    QLabel#Term {{ color: {t.muted}; font-size: {9 * s:.1f}pt; }}
    QLabel#Basis {{ color: {t.muted}; font-size: {8 * s:.1f}pt; }}
    QLabel#DraftTag {{ color: {t.gold}; font-size: {7.5 * s:.1f}pt; font-weight: 700; letter-spacing: 0.4px; }}
    QLabel#OtherTag {{ color: {t.lapis}; font-size: {8 * s:.1f}pt; font-weight: 700; }}

    /* the drawer */
    QFrame#Drawer {{ background: {t.surface}; border: none; border-left: 1px solid {t.border}; }}
    QFrame#Drawer QLabel {{ background: transparent; }}
    QLabel#DrawerTitle {{ color: {t.ink}; font-weight: 700; font-size: {12 * s:.1f}pt; }}
    QLabel#DrawerHeading {{ color: {t.gold}; font-weight: 700; font-size: {8.5 * s:.1f}pt; letter-spacing: 0.6px;
                           margin-top: 8px; }}
    QLabel#DrawerText {{ color: {t.ink}; {reading} font-size: {10 * s:.1f}pt; }}
    QLabel#DrawerMuted {{ color: {t.muted}; font-size: {9 * s:.1f}pt; }}
    QFrame#Quote {{ border: none; border-left: 3px solid {t.gold}; background: {t.window}; border-radius: 4px; }}
    QFrame#Passage {{ border: none; border-right: 2px solid {t.border}; background: {t.window}; border-radius: 3px; }}
    QFrame#SchoolCard {{ background: {t.window}; border: 1px solid {t.border}; border-radius: 9px; }}

    /* glossary and sources */
    QFrame#Card {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 12px; }}
    QFrame#Card QLabel {{ background: transparent; }}
    QLabel#CardTitle {{ color: {t.lapis}; font-weight: 700; font-size: {11 * s:.1f}pt; }}
    QLabel#CardText {{ color: {t.ink}; {reading} font-size: {10 * s:.1f}pt; }}
    QLabel#Pill {{ background: {t.pill}; color: {t.ink}; border-radius: 7px; padding: 2px 10px; font-size: 8.5pt; }}

    /* the top bar */
    QFrame#TopBar {{ background: {t.window}; border: none; border-bottom: 1px solid {t.border}; }}
    QLineEdit#SearchField {{ background: {t.surface}; border: 1.5px solid {t.border}; border-radius: 12px;
                             padding: 9px 14px; font-size: {11 * s:.1f}pt; }}
    QLineEdit#SearchField:focus {{ border-color: {t.lapis}; }}
    QPushButton#Primary {{ background: {t.lapis}; color: {on_lapis}; border: none; border-radius: 11px;
                           padding: 9px 20px; font-weight: 700; }}
    QPushButton#Primary:hover {{ background: {t.gold}; }}
    QPushButton#Ghost {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 9px;
                         padding: 6px 12px; font-weight: 600; }}
    QPushButton#Ghost:hover {{ border-color: {t.lapis}; color: {t.lapis}; }}
    QPushButton#Ghost:disabled {{ color: {t.muted}; border-color: {t.border}; }}
    QToolButton#Ghost {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border}; border-radius: 9px;
                         padding: 6px 12px; font-weight: 600; }}
    QToolButton#Ghost:hover {{ border-color: {t.lapis}; color: {t.lapis}; }}
    QToolButton#Ghost::menu-indicator {{ image: none; width: 0; }}
    QPushButton#Star {{ background: transparent; border: none; color: {t.muted}; font-size: {14 * s:.1f}pt;
                        padding: 0 4px; }}
    QPushButton#Star:hover {{ color: {t.gold}; }}
    QPushButton#Star:checked {{ color: {t.gold}; }}

    /* sidebar: history and language pickers */
    QPushButton#NavArrow {{ background: transparent; color: {t.sidebar_ink}; border: 1px solid {t.sidebar_selected};
                            border-radius: 9px; padding: 3px 14px; font-size: 11pt; }}
    QPushButton#NavArrow:hover {{ background: {t.sidebar_selected}; }}
    QPushButton#NavArrow:disabled {{ color: {t.sidebar_muted}; border-color: transparent; }}
    QComboBox#SideCombo {{ background: transparent; color: {t.sidebar_ink}; border: 1px solid {t.sidebar_selected};
                           border-radius: 9px; padding: 4px 10px; font-size: 8.5pt; }}
    QComboBox#SideCombo QAbstractItemView {{ background: {t.surface}; color: {t.ink};
                                             selection-background-color: {t.lapis_soft}; }}
    QLabel#SideLabel {{ color: {t.sidebar_muted}; font-size: 8pt; }}
    QComboBox#TopCombo {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                          border-radius: 10px; padding: 7px 12px; min-width: 130px; }}
    QComboBox#TopCombo:hover, QComboBox#TopCombo:focus {{ border-color: {t.lapis}; }}
    QComboBox#TopCombo::drop-down {{ border: none; width: 22px; }}
    QComboBox#TopCombo QAbstractItemView {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                                            selection-background-color: {t.lapis_soft}; selection-color: {t.ink};
                                            outline: none; padding: 4px; }}

    /* the start page */
    QFrame#Tile {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 14px; }}
    QFrame#Tile QLabel {{ background: transparent; }}
    QLabel#TileValue {{ color: {t.lapis}; font-family: '{arabic}'; font-size: {24 * s:.1f}pt; font-weight: 700; }}
    QLabel#TileLabel {{ color: {t.muted}; font-size: {8.5 * s:.1f}pt; font-weight: 600; }}
    QFrame#TopicCard {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 14px; }}
    QFrame#TopicCard:hover {{ border-color: {t.gold}; }}
    QFrame#TopicCard QLabel {{ background: transparent; }}
    QLabel#CardPath {{ color: {t.muted}; font-size: {8 * s:.1f}pt; font-weight: 700; letter-spacing: 0.5px; }}
    QFrame#Today {{ background: {t.surface}; border: 1px solid {t.border}; border-left: 4px solid {t.gold};
                    border-radius: 14px; }}
    QFrame#Today QLabel {{ background: transparent; }}
    QLabel#TodayKicker {{ color: {t.gold}; font-size: {9 * s:.1f}pt; font-weight: 800; }}
    QLabel#TodayQuestion {{ color: {t.ink}; {reading} }}
    QLabel#TodaySchool {{ color: {t.muted}; font-size: {8.5 * s:.1f}pt; font-weight: 700; }}
    QPushButton#Chip {{ background: transparent; color: {t.muted}; border: 1px solid {t.border}; border-radius: 13px;
                        padding: 4px 12px; }}
    QPushButton#Chip:hover {{ color: {t.lapis}; border-color: {t.lapis}; }}
    QPushButton#Chip:checked {{ background: {t.lapis}; color: {on_lapis}; border-color: {t.lapis}; }}
    QLineEdit#TreeFilter {{ background: transparent; color: {t.sidebar_ink}; border: 1px solid {t.sidebar_selected};
                            border-radius: 9px; padding: 5px 10px; margin: 2px 12px 4px 18px; font-size: 8.5pt; }}
    QLineEdit#TreeFilter:focus {{ border-color: {t.gold}; }}

    /* search results and saved questions */
    QFrame#Hit {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 12px; }}
    QFrame#Hit:hover {{ border-color: {t.lapis}; }}
    QFrame#Hit QLabel {{ background: transparent; }}
    QLabel#Kind {{ color: {t.gold}; font-size: {7.5 * s:.1f}pt; font-weight: 800; letter-spacing: 0.7px; }}
    QLineEdit#Note {{ background: {t.window}; border: 1px dashed {t.border}; border-radius: 8px; padding: 5px 10px; }}
    QLineEdit#Note:focus {{ border: 1.5px solid {t.lapis}; background: {t.surface}; }}
    QLabel#Empty {{ color: {t.muted}; font-size: {11 * s:.1f}pt; }}

    /* Preferences (preferences.py): a section list on the left, one page per section */
    QFrame#PrefSide {{ background: {t.surface}; border: none; border-right: 1px solid {t.border}; }}
    QLabel#PrefHead {{ color: {t.ink}; font-family: '{arabic}'; font-size: {17 * s:.1f}pt; font-weight: 700;
                       padding: 0 6px 6px 6px; }}
    QLabel#PrefNote {{ color: {t.muted}; font-size: {8.5 * s:.1f}pt; padding: 0 4px; }}
    QListWidget#PrefNav {{ background: transparent; border: none; outline: none; }}
    QListWidget#PrefNav::item {{ color: {t.muted}; padding-left: 12px; margin: 1px 0; border-radius: 9px;
                                 font-size: {10 * s:.1f}pt; font-weight: 600; }}
    QListWidget#PrefNav::item:hover {{ background: {t.pill}; color: {t.ink}; }}
    QListWidget#PrefNav::item:selected {{ background: {t.lapis_soft}; color: {t.lapis}; border-left: 3px solid {t.gold}; }}
    QSlider::groove:horizontal {{ height: 6px; background: {t.pill}; border: 1px solid {t.border}; border-radius: 3px; }}
    QSlider::sub-page:horizontal {{ background: {t.lapis}; border-radius: 3px; }}
    QSlider::handle:horizontal {{ background: {t.surface}; border: 2px solid {t.lapis}; width: 14px; height: 14px;
                                  margin: -6px 0; border-radius: 9px; }}
    QSlider::handle:horizontal:hover {{ border-color: {t.gold}; }}
    QComboBox QAbstractItemView {{ background: {t.surface}; color: {t.ink}; border: 1px solid {t.border};
                                   selection-background-color: {t.lapis_soft}; selection-color: {t.ink}; outline: none; }}
    QPushButton#Ghost:disabled, QPushButton:disabled {{ color: {t.muted}; }}

    QSplitter::handle {{ background: {t.border}; }}
    QScrollBar:vertical {{ background: transparent; width: 11px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {t.border}; border-radius: 4px; min-height: 36px; }}
    QScrollBar::handle:vertical:hover {{ background: {t.muted}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
    QStatusBar {{ background: {t.window}; color: {t.muted}; }}
    QStatusBar::item {{ border: none; }}
    /* the command line: the strip above every page and the Command line page (cli_hint.py, cli_page.py) */
    QFrame#CliStrip {{ background: {t.window}; border: none; border-bottom: 1px solid {t.border}; }}
    QFrame#CliHint {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 9px; }}
    QFrame#CliHint:hover {{ border-color: {t.gold}; }}
    QLabel#CliPrompt {{ color: {t.gold}; background: transparent; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-weight: 700; }}
    QLabel#CliText {{ color: {t.ink}; background: transparent; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: {9.5 * s:.1f}pt; }}
    QPushButton#CliStripButton, QPushButton#CliCopy, QPushButton#CliRun, QPushButton#CliPackage {{ background: transparent; color: {t.lapis};
        border: 1px solid {t.border}; border-radius: 8px; padding: 3px 10px; font-size: {9 * s:.1f}pt; font-weight: 600; }}
    QPushButton#CliStripButton:hover, QPushButton#CliCopy:hover, QPushButton#CliRun:hover, QPushButton#CliPackage:hover {{
        border-color: {t.gold}; background: {t.lapis_soft}; }}
    QPushButton#CliRun {{ background: {t.lapis}; color: {on_lapis}; border-color: {t.lapis}; }}
    QPushButton#CliRun:hover {{ background: {t.gold}; border-color: {t.gold}; color: {on_lapis}; }}
    QFrame#CliLine {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 10px; }}
    QLabel#CliLineText {{ color: {t.ink}; background: transparent; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: {9.5 * s:.1f}pt; }}
    QFrame#CliTerm {{ background: #0A1626; border: 1px solid rgba(214, 178, 94, 0.28); border-radius: 12px; }}
    QFrame#CliTermBar {{ background: #0F2036; border: none; border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        border-top-left-radius: 12px; border-top-right-radius: 12px; }}
    QLabel#CliTermTitle {{ color: #8E9BAA; background: transparent; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: {9 * s:.1f}pt; }}
    QPushButton#CliTermCopy {{ background: transparent; color: #D6B25E; border: 1px solid rgba(214, 178, 94, 0.35); border-radius: 7px;
        padding: 2px 10px; font-size: {8.5 * s:.1f}pt; font-weight: 600; }}
    QPushButton#CliTermCopy:hover {{ background: rgba(214, 178, 94, 0.12); }}
    QTextBrowser#CliTermBody {{ background: #0A1626; color: #C9D3DE; border: none; padding: 10px 14px;
        border-bottom-left-radius: 12px; border-bottom-right-radius: 12px; }}
    QLabel#CliGroup {{ color: {t.gold}; font-size: {12 * s:.1f}pt; font-weight: 700; padding-top: 14px; }}
    QLabel#CliName {{ color: {t.ink}; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: {11 * s:.1f}pt; font-weight: 700; }}
    QLabel#CliUsage {{ color: {t.muted}; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: {9 * s:.1f}pt; }}
    QLabel#CliExample {{ color: {t.ink}; font-family: "JetBrains Mono", "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace; font-size: {9.5 * s:.1f}pt; }}
    """


def _mix(a: str, b: str, amount: float) -> str:
    """Colour a moved `amount` (0…1) of the way towards colour b."""
    ca, cb = QColor(a), QColor(b)
    parts = [round(x + (y - x) * amount) for x, y in
             ((ca.red(), cb.red()), (ca.green(), cb.green()), (ca.blue(), cb.blue()))]
    return "#{:02X}{:02X}{:02X}".format(*parts)


def overrides(dark: bool) -> dict[str, str]:
    """The reader's own colours for the light themes or the dark ones ({token: "#RRGGBB"}; empty = none)."""
    scheme = "dark" if dark else "light"
    found = {}
    for token, _label, _what in COLOR_TOKENS:
        value = config.get(f"colors.{scheme}.{token}")
        if value:
            found[token] = value
    return found


def customized(t: Tokens) -> Tokens:
    """The theme with the reader's colours laid over it. The soft colours that go with an overridden one (the
    selection behind the accent, the gilt behind the gold, the sidebar's quiet text and selection) follow it."""
    own = overrides(t.dark)
    if not own:
        return t
    t = replace(t, **own)
    derived = {}
    if "lapis" in own or "surface" in own:
        derived["lapis_soft"] = _mix(t.surface, t.lapis, 0.16 if not t.dark else 0.22)
    if "gold" in own or "surface" in own:
        derived["gilt"] = _mix(t.surface, t.gold, 0.3)
    if "sidebar" in own or "sidebar_ink" in own:
        derived["sidebar_muted"] = _mix(t.sidebar, t.sidebar_ink, 0.6)
        derived["sidebar_selected"] = _mix(t.sidebar, t.sidebar_ink, 0.12)
    if "window" in own or "surface" in own:
        derived["pill"] = _mix(t.surface, t.window, 0.7)
    return replace(t, **derived) if derived else t


def resolve(mode: str | None = None) -> str:
    """The theme key in use: the one chosen, or for "system" the light or dark theme chosen for the desktop's scheme."""
    mode = mode or theme_mode()
    if mode in THEMES:
        return mode
    key = config.get("view.theme_dark" if _is_dark_scheme() else "view.theme_light")
    return key if key in THEMES else ("dark" if _is_dark_scheme() else "light")


def interface_font(app: QApplication) -> QFont:
    """The system font, with the reader's face and size (Preferences → Fonts) where they chose one."""
    global _system_font
    if _system_font is None:
        _system_font = QFont(app.font())
    font = QFont(_system_font)
    family, size = config.get("ui.family"), int(config.get("ui.size") or 0)
    if family:
        font.setFamily(family)
    if size:
        font.setPointSize(size)
    return font


_system_font: QFont | None = None


def apply(app: QApplication, mode: str | None = None) -> Tokens:
    """Apply the chosen theme (default: the saved choice; "system" follows the desktop), the reader's colours over it
    and the reader's interface font."""
    global _current
    if "Fusion" in QStyleFactory.keys() and app.style().name().lower() != "fusion":
        app.setStyle("Fusion")
    _current = customized(THEMES[resolve(mode)][2])
    app.setFont(interface_font(app))
    app.setPalette(_palette(_current))
    app.setStyleSheet(stylesheet(_current))
    return _current
