"""Visual identity of fiqhboard, shared with isnady.

Lapis blue for structure, gold for the accent, as in illuminated manuscripts. Arabic is set in Amiri
(bundled, SIL OFL), a naskh in the Bulaq press tradition; interface chrome keeps the system font.

Seven named themes; "system" follows the light or dark scheme of the desktop.
Answer colours: each answer of a row gets its own colour, so the eye sees who stands with whom. The words are
always written as well; the colour only helps.
"""

from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory

from fiqhboard import config

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT_DIR = ASSETS / "fonts"
ICON_DIR = ASSETS / "icons"
ARABIC_FAMILY = "Amiri"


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
THEMES = {   # key: (name, description, tokens)
    "light": ("Lapis", "Lapis and gold of illuminated manuscripts", LIGHT),
    "dark": ("Lapis Night", "The same, by night", DARK),
    "paper": ("Paper", "Warm cream and ink, for long reading", PAPER),
    "slate": ("Slate", "Quiet and modern, a light sidebar", SLATE),
    "emerald": ("Emerald", "Green and gold", EMERALD),
    "midnight": ("Midnight", "Deep dark with teal", MIDNIGHT),
    "contrast": ("High Contrast", "Black, white and yellow, for low vision", CONTRAST),
}

# One colour per answer of a row, in the row's answer order: (strong, soft background).
ANSWER_COLORS = {
    False: [("#1D6B4F", "#E1F1EA"), ("#9A3B2E", "#F6E3DF"), ("#8A6512", "#F5EBCF"), ("#4A3F8C", "#E8E5F6")],
    True: [("#7FD0A8", "#173328"), ("#EE9A8B", "#3A1F1B"), ("#E5C46A", "#3A2F12"), ("#AFA4F0", "#26223F")],
}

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


def answer_color(index: int) -> tuple[str, str]:
    palette = ANSWER_COLORS[_current.dark]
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


def arabic_font(point_size: float, bold: bool = False) -> QFont:
    font = QFont(ARABIC_FAMILY)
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
    QLabel#PageTitle {{ color: {t.ink}; font-family: '{ARABIC_FAMILY}'; font-size: {24 * s:.1f}pt; font-weight: 700; }}
    QLabel#Section {{ color: {t.ink}; font-family: '{ARABIC_FAMILY}'; font-size: {15 * s:.1f}pt; font-weight: 700; }}
    QLabel#Hint {{ color: {t.muted}; font-size: {9 * s:.1f}pt; }}
    QLabel#PageTitleArabic {{ color: {t.gold}; }}
    QLabel#Lead {{ color: {t.muted}; font-size: {10.5 * s:.1f}pt; }}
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
    QLabel#Question {{ color: {t.ink}; font-weight: 600; font-size: {10.5 * s:.1f}pt; }}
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
    QLabel#DrawerText {{ color: {t.ink}; font-size: {10 * s:.1f}pt; }}
    QLabel#DrawerMuted {{ color: {t.muted}; font-size: {9 * s:.1f}pt; }}
    QFrame#Quote {{ border: none; border-left: 3px solid {t.gold}; background: {t.window}; border-radius: 4px; }}
    QFrame#Passage {{ border: none; border-right: 2px solid {t.border}; background: {t.window}; border-radius: 3px; }}
    QFrame#SchoolCard {{ background: {t.window}; border: 1px solid {t.border}; border-radius: 9px; }}

    /* glossary and sources */
    QFrame#Card {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 12px; }}
    QFrame#Card QLabel {{ background: transparent; }}
    QLabel#CardTitle {{ color: {t.lapis}; font-weight: 700; font-size: {11 * s:.1f}pt; }}
    QLabel#CardText {{ color: {t.ink}; font-size: {10 * s:.1f}pt; }}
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
    QLabel#TileValue {{ color: {t.lapis}; font-family: '{ARABIC_FAMILY}'; font-size: {24 * s:.1f}pt; font-weight: 700; }}
    QLabel#TileLabel {{ color: {t.muted}; font-size: {8.5 * s:.1f}pt; font-weight: 600; }}
    QFrame#TopicCard {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 14px; }}
    QFrame#TopicCard:hover {{ border-color: {t.gold}; }}
    QFrame#TopicCard QLabel {{ background: transparent; }}
    QLabel#CardPath {{ color: {t.muted}; font-size: {8 * s:.1f}pt; font-weight: 700; letter-spacing: 0.5px; }}
    QFrame#Today {{ background: {t.surface}; border: 1px solid {t.border}; border-left: 4px solid {t.gold};
                    border-radius: 14px; }}
    QFrame#Today QLabel {{ background: transparent; }}
    QLabel#TodayKicker {{ color: {t.gold}; font-size: {9 * s:.1f}pt; font-weight: 800; }}
    QLabel#TodayQuestion {{ color: {t.ink}; }}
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


def apply(app: QApplication, mode: str | None = None) -> Tokens:
    """Apply the chosen theme (default: the saved choice; "system" follows the desktop)."""
    global _current
    if "Fusion" in QStyleFactory.keys() and app.style().name().lower() != "fusion":
        app.setStyle("Fusion")
    mode = mode or theme_mode()
    _current = THEMES[mode][2] if mode in THEMES else (DARK if _is_dark_scheme() else LIGHT)
    app.setPalette(_palette(_current))
    app.setStyleSheet(stylesheet(_current))
    return _current
