"""Write src/fiqhboard/assets/data/figures.json: the drawings shown at the head of a topic.

    python tools/make_figures.py

Each figure is plain SVG built here from a few shapes — faceless pictograms in the app's lapis and gold — with a caption
in English, Turkish and Arabic. A drawing shows only what all four schools share (the verse, the order of the rites);
where they differ, the caption says so and points to the questions below it. The file sits beside catalog.json, so the
data download carries it; versions that do not know it simply leave it unread.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src/fiqhboard/assets/data/figures.json"

PAPER = "#EAF0F6"
LAPIS = "#1F4C7D"
NIGHT = "#14304F"
GOLD = "#C9962B"
MIST = "#A9BCD0"
W = 18  # limb width of the pictograms


def svg(width, height, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
            f'<rect width="{width}" height="{height}" rx="18" fill="{PAPER}"/>{body}</svg>')


def limb(points, color=LAPIS, width=W):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round"/>')


def head(x, y, r=17, color=LAPIS):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def badge(x, y, n):
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="{NIGHT}"/>'
            f'<text x="{x}" y="{y + 5.5}" text-anchor="middle" font-family="Inter, Segoe UI, sans-serif" '
            f'font-size="16" font-weight="700" fill="#fff">{n}</text>')


def ground(x0, x1, y):
    return f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{MIST}" stroke-width="3" stroke-linecap="round"/>'


def g(dx, body):
    return f'<g transform="translate({dx},0)">{body}</g>'


# ---- the four washings of al-Māʾida 5:6 -------------------------------------------------------------------------
def front(hl):
    """A front-facing pictogram; hl names the part drawn in gold."""
    c = 90
    parts = []
    face = GOLD if hl == "face" else LAPIS
    parts.append(head(c, 62, 19, face))
    if hl == "head":  # the wiping: a gold cap and a hand passing over it
        parts.append(f'<path d="M{c-21},58 A21,21 0 0 1 {c+21},58" fill="none" stroke="{GOLD}" stroke-width="7" '
                     f'stroke-linecap="round"/>')
        parts.append(limb([(c + 46, 74), (c + 34, 46), (c + 8, 36)], GOLD, 11))
    parts.append(limb([(c, 92), (c, 162)]))                       # trunk
    parts.append(limb([(c - 26, 98), (c + 26, 98)]))              # shoulders
    arm = GOLD if hl == "arms" else LAPIS
    for s in (-1, 1):
        parts.append(limb([(c + 26 * s, 98), (c + 34 * s, 132)]))                      # upper arm
        parts.append(limb([(c + 34 * s, 132), (c + 40 * s, 168)], arm))               # forearm and hand
        if hl == "arms":
            parts.append(f'<circle cx="{c + 34 * s}" cy="132" r="9" fill="{GOLD}"/>')  # the elbow, included
    foot = GOLD if hl == "feet" else LAPIS
    for s in (-1, 1):
        parts.append(limb([(c, 162), (c + 16 * s, 200), (c + 18 * s, 238)]))
        parts.append(limb([(c + 18 * s, 232), (c + 18 * s, 246), (c + 30 * s, 248)], foot))
        if hl == "feet":
            parts.append(f'<circle cx="{c + 18 * s}" cy="232" r="9" fill="{GOLD}"/>')  # the ankle, included
    return "".join(parts)


def wudu():
    body = ""
    for i, hl in enumerate(("face", "arms", "head", "feet")):
        body += g(i * 180, ground(30, 150, 258) + front(hl) + badge(26, 28, i + 1))
    return svg(720, 280, body, "wudu")


# ---- the postures of the prayer ---------------------------------------------------------------------------------
def standing():
    return (head(90, 58) + limb([(90, 84), (90, 156)]) + limb([(90, 156), (90, 204), (90, 244), (110, 246)])
            + limb([(92, 98), (110, 128), (112, 158)]))


def bowing():
    return (head(40, 118) + limb([(64, 124), (126, 124)]) + limb([(126, 124), (128, 186), (130, 244), (150, 246)])
            + limb([(74, 126), (100, 160), (124, 186)]))


def prostration():
    return (head(46, 230, 16) + limb([(68, 224), (116, 182)]) + limb([(116, 182), (132, 246), (162, 246)])
            + limb([(76, 216), (64, 240), (44, 248)], width=14))


def sitting():
    return (head(112, 116) + limb([(112, 142), (116, 210)]) + limb([(116, 210), (70, 222), (62, 246), (130, 246)])
            + limb([(112, 154), (96, 188), (76, 214)]))


def postures():
    body = ""
    for i, fig in enumerate((standing, bowing, prostration, sitting)):
        body += g(i * 180, ground(20, 160, 258) + fig() + badge(26, 28, i + 1))
    return svg(720, 280, body, "salat")


# ---- tayammum ---------------------------------------------------------------------------------------------------
def palm(x, y, angle=0, color=LAPIS, scale=1.0):
    """An open palm seen from above: a rounded hand with four fingers and a thumb, rotated by angle degrees."""
    k = scale
    fingers = "".join(f'<rect x="{-21 + i * 11}" y="-50" width="9" height="34" rx="4.5" fill="{color}"/>'
                      for i in range(4))
    return (f'<g transform="translate({x},{y}) rotate({angle}) scale({k})">'
            f'<rect x="-23" y="-22" width="46" height="44" rx="14" fill="{color}"/>{fingers}'
            f'<rect x="18" y="-14" width="9" height="28" rx="4.5" fill="{color}" transform="rotate(-35 22 0)"/></g>')


def tayammum():
    body = ""
    # 1 both palms pressed on clean earth
    p1 = (f'<rect x="20" y="186" width="200" height="40" rx="12" fill="{MIST}"/>'
          f'<path d="M34,186 q20,-10 40,0 t40,0 t40,0 t40,0" fill="none" stroke="#8FA6BE" stroke-width="3"/>'
          + palm(84, 170, -8, GOLD) + palm(156, 170, 8, GOLD) + badge(26, 28, 1))
    # 2 the palms passing over the face
    p2 = (head(120, 140, 46, LAPIS) + f'<circle cx="120" cy="146" r="30" fill="{GOLD}" opacity="0.9"/>'
          + palm(58, 150, -20, LAPIS, 0.8) + palm(182, 150, 20, LAPIS, 0.8) + badge(26, 28, 2))
    # 3 one palm passing over the other hand and forearm
    p3 = (limb([(40, 200), (190, 150)], LAPIS, 30) + palm(205, 142, 72, LAPIS, 0.8)
          + limb([(70, 190), (200, 148)], GOLD, 8) + palm(120, 140, 160, GOLD, 0.8) + badge(26, 28, 3))
    for i, part in enumerate((p1, p2, p3)):
        body += g(i * 240, part)
    return svg(720, 260, body, "tayammum")


# ---- the prayer times and the shadow ------------------------------------------------------------------------------
def times():
    ar = 'font-family="Amiri, serif" font-size="20" fill="#14304F" text-anchor="middle"'
    body = ground(30, 470, 220)
    body += f'<path d="M60,220 A190,150 0 0 1 440,220" fill="none" stroke="{MIST}" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>'
    for x, y, color in ((250, 70, GOLD), (378, 128, GOLD), (440, 220, NIGHT)):
        body += f'<circle cx="{x}" cy="{y}" r="8" fill="{color}"/>'
    body += f'<circle cx="250" cy="70" r="22" fill="{GOLD}" opacity="0.25"/>'
    body += f'<text x="48" y="268" {ar}>الفجر</text><text x="250" y="48" {ar}>الظهر</text>'
    body += f'<text x="392" y="112" {ar}>العصر</text><text x="430" y="198" {ar}>المغرب</text>'
    body += f'<circle cx="474" cy="238" r="7" fill="{NIGHT}"/><text x="474" y="268" {ar}>العشاء</text>'
    body += f'<circle cx="48" cy="238" r="7" fill="{NIGHT}"/>'
    # the shadow: a stick and its shadow, once and twice its length
    x0, y0 = 520, 220
    body += f'<line x1="500" y1="{y0}" x2="700" y2="{y0}" stroke="{MIST}" stroke-width="3" stroke-linecap="round"/>'
    body += limb([(x0, y0), (x0, y0 - 60)], NIGHT, 8)
    body += limb([(x0, y0 + 14), (x0 + 60, y0 + 14)], GOLD, 8) + badge(x0 + 30, y0 + 40, 1)
    body += limb([(x0, y0 + 14), (x0 + 120, y0 + 14)], GOLD, 3) + badge(x0 + 120, y0 + 40, 2)
    body += f'<line x1="{x0}" y1="{y0-60}" x2="{x0+60}" y2="{y0}" stroke="{GOLD}" stroke-width="2" stroke-dasharray="4 5"/>'
    body += f'<line x1="{x0}" y1="{y0-60}" x2="{x0+120}" y2="{y0}" stroke="{GOLD}" stroke-width="2" stroke-dasharray="4 5" opacity="0.6"/>'
    return svg(720, 290, body, "prayer times")


# ---- the days of the Hajj -------------------------------------------------------------------------------------------
def hajj():
    ar = 'font-family="Amiri, serif" font-size="22" fill="#14304F" text-anchor="middle"'
    places = {"makka": (90, 150, "مكة"), "mina": (270, 90, "منى"), "arafat": (630, 150, "عرفات"),
              "muzdalifa": (450, 210, "مزدلفة")}
    body = ""
    legs = [("makka", "mina", "8"), ("mina", "arafat", "9"), ("arafat", "muzdalifa", "9"),
            ("muzdalifa", "mina", "10"), ("mina", "makka", "10")]
    for i, (a, b, day) in enumerate(legs):
        (x1, y1, _), (x2, y2, _) = places[a], places[b]
        bend = (-45, -35, 30, 35, 60)[i]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + bend
        body += (f'<path d="M{x1},{y1} Q{mx},{my} {x2},{y2}" fill="none" stroke="{GOLD}" stroke-width="4" '
                 f'stroke-linecap="round" opacity="{0.55 if i == 4 else 1}"/>')
        tx, ty = (x1 + 2 * mx + x2) / 4, (y1 + 2 * my + y2) / 4
        body += badge(tx, ty, day)
    for x, y, name in places.values():
        body += f'<circle cx="{x}" cy="{y}" r="16" fill="{LAPIS}"/><circle cx="{x}" cy="{y}" r="6" fill="{PAPER}"/>'
        body += f'<text x="{x}" y="{y + 44 if y > 120 else y - 26}" {ar}>{name}</text>'
    return svg(720, 280, body, "hajj")


# ---- the funeral prayer -----------------------------------------------------------------------------------------------
def person(x, y, k, color=LAPIS):
    """A small standing pictogram, feet at (x, y), scaled by k."""
    return f'<g transform="translate({x - 90 * k},{y - 246 * k}) scale({k})">{standing().replace(LAPIS, color)}</g>'


def janaza():
    body = ground(30, 690, 236)
    # the shrouded body, lying before the imam with the qibla beyond it
    body += f'<rect x="470" y="196" width="200" height="40" rx="20" fill="{MIST}"/>'
    body += '<rect x="470" y="196" width="200" height="40" rx="20" fill="none" stroke="#8FA6BE" stroke-width="3"/>'
    for x in (520, 570, 620):
        body += f'<line x1="{x}" y1="198" x2="{x}" y2="234" stroke="#8FA6BE" stroke-width="3"/>'
    body += person(420, 236, 0.78, NIGHT)                        # the imam
    for x in (300, 220, 140):                                    # the rows behind him
        body += person(x, 236, 0.62)
    # the four takbirs, said standing
    for i in range(4):
        body += badge(250 + i * 48, 40, i + 1)
    body += f'<path d="M226,60 Q340,92 454,60" fill="none" stroke="{GOLD}" stroke-width="3" stroke-dasharray="3 7" stroke-linecap="round"/>'
    return svg(720, 270, body, "funeral prayer")


# ---- the thresholds of zakat on gold and silver ------------------------------------------------------------------
def coins(x, y, n, color, rim):
    return "".join(f'<ellipse cx="{x}" cy="{y - i * 11}" rx="34" ry="11" fill="{color}" stroke="{rim}" stroke-width="2.5"/>'
                   for i in range(n))


def zakat():
    ar = 'font-family="Amiri, serif" font-size="24" fill="#14304F" text-anchor="middle"'
    num = 'font-family="Inter, Segoe UI, sans-serif" font-size="30" font-weight="700" fill="#14304F" text-anchor="middle"'
    body = ground(40, 680, 220)
    body += coins(150, 208, 7, GOLD, "#A87B1F")
    body += f'<text x="150" y="70" {num}>20</text><text x="150" y="102" {ar}>مثقالًا ذهبًا</text>'
    body += coins(360, 208, 11, "#C9D3DE", "#8FA6BE")
    body += f'<text x="360" y="40" {num}>200</text><text x="360" y="72" {ar}>درهم فضة</text>'
    # a year passes, then a quarter of a tenth
    body += f'<circle cx="570" cy="140" r="56" fill="none" stroke="{MIST}" stroke-width="10"/>'
    body += (f'<path d="M570,84 A56,56 0 1 1 569.9,84" fill="none" stroke="{LAPIS}" stroke-width="10" '
             f'stroke-linecap="round" stroke-dasharray="330 22"/>')
    body += f'<text x="570" y="150" {num}>2.5%</text><text x="570" y="250" {ar}>ربع العشر بعد الحول</text>'
    return svg(720, 270, body, "zakat")


def caption(en, tr, ar):
    return {"en": en, "tr": tr, "ar": ar}


FIGURES = [
    {"id": "wudu.four", "topic": "wudu.obligatory", "svg": wudu(),
     "caption": caption(
         "The four washings the verse names (al-Māʾida 5:6): 1 the face, 2 the arms with the elbows, 3 wiping the "
         "head, 4 the feet with the ankles. How much of the head, and what else is obligatory, the schools answer "
         "differently below.",
         "Âyetin (Mâide 5:6) saydığı dört farz: 1 yüz, 2 dirseklerle birlikte kollar, 3 başı mesh, 4 topuklarla "
         "birlikte ayaklar. Başın ne kadarı ve başka neyin farz olduğu, aşağıda mezheplere göre farklı cevaplanır.",
         "الفروض الأربعة التي ذكرتها آية المائدة ٥: ٦: ١ الوجه، ٢ اليدان مع المرفقين، ٣ مسح الرأس، ٤ الرجلان مع "
         "الكعبين. وقدر الممسوح من الرأس وما سوى ذلك من الفروض تختلف فيه المذاهب أدناه.")},
    {"id": "salat.postures", "topic": "salat.acts", "svg": postures(),
     "caption": caption(
         "The postures of each unit: 1 standing, 2 bowing, 3 prostration, 4 sitting. Where the hands rest while "
         "standing is a question of its own (the recitation topic).",
         "Her rekâtın duruşları: 1 kıyam, 2 rükû, 3 secde, 4 oturuş. Kıyamda ellerin nerede durduğu ayrı bir "
         "sorudur (kıraat konusu).",
         "هيئات الركعة: ١ القيام، ٢ الركوع، ٣ السجود، ٤ الجلوس. وموضع اليدين في القيام مسألة مستقلة في باب "
         "القراءة.")},
    {"id": "tayammum.steps", "topic": "tayammum", "svg": tayammum(),
     "caption": caption(
         "Tayammum: 1 the palms on clean earth, 2 wiping the face, 3 wiping the hands and arms. How many strikes, and "
         "whether the wiping reaches the elbows, the schools answer differently below.",
         "Teyemmüm: 1 avuçları temiz toprağa vurmak, 2 yüzü mesh, 3 elleri ve kolları mesh. Kaç vuruş olduğu ve "
         "meshin dirseklere ulaşıp ulaşmadığı aşağıda mezheplere göre farklı cevaplanır.",
         "التيمم: ١ ضرب الكفين على الصعيد الطيب، ٢ مسح الوجه، ٣ مسح اليدين. وعدد الضربات وبلوغ المسح المرفقين "
         "تختلف فيه المذاهب أدناه.")},
    {"id": "salat.times", "topic": "salat.times", "svg": times(),
     "caption": caption(
         "The five times on the sun's path. On the right, the noon shadow question: the afternoon begins when a thing's "
         "shadow equals it (1) for three schools, when it is twice its length (2) for Abū Ḥanīfa — besides the "
         "shadow at noon.",
         "Güneşin yolunda beş vakit. Sağda öğle sorusu: ikindi, zeval gölgesi hariç bir şeyin gölgesi kendisi kadar "
         "olunca (1) üç mezhebe göre, iki katı olunca (2) Ebû Hanîfe'ye göre girer.",
         "الأوقات الخمسة على مسير الشمس. وعلى اليمين مسألة الظل: يدخل العصر إذا صار ظل الشيء مثله (١) عند "
         "الثلاثة، ومثليه (٢) عند أبي حنيفة، سوى فيء الزوال.")},
    {"id": "hajj.days", "topic": "hajj.rites", "svg": hajj(),
     "caption": caption(
         "The days of the Hajj: on the 8th to Minā, on the 9th to ʿArafa and at sunset to Muzdalifa, on the 10th back "
         "to Minā for the stoning, the sacrifice and shaving, then to Makka for the visiting circuit.",
         "Haccın günleri: 8'inde Mina'ya, 9'unda Arafat'a ve gün batınca Müzdelife'ye, 10'unda cemre, kurban ve "
         "tıraş için yeniden Mina'ya, sonra ifâda tavafı için Mekke'ye.",
         "أيام الحج: في الثامن إلى منى، وفي التاسع إلى عرفة ثم عند الغروب إلى مزدلفة، وفي العاشر إلى منى للرمي "
         "والنحر والحلق، ثم إلى مكة لطواف الإفاضة.")},
    {"id": "janaza.rows", "topic": "salat.janaza", "svg": janaza(),
     "caption": caption(
         "The funeral prayer: the body before the imam, the rows behind him. It is prayed standing, with four "
         "takbīrs and no bowing or prostration. Whether it is held in a mosque, and the Fātiḥa in it, the schools "
         "answer differently below.",
         "Cenaze namazı: cenaze imamın önünde, saflar arkasında. Ayakta, dört tekbirle kılınır; rükû ve secde yoktur. "
         "Mescitte kılınıp kılınmayacağı ve içinde Fâtiha okunması aşağıda mezheplere göre farklı cevaplanır.",
         "صلاة الجنازة: الميت أمام الإمام والصفوف خلفه، تصلى قيامًا بأربع تكبيرات بلا ركوع ولا سجود. وفعلها في "
         "المسجد وقراءة الفاتحة فيها تختلف فيه المذاهب أدناه.")},
    {"id": "zakat.thresholds", "topic": "zakat.wealth", "svg": zakat(),
     "caption": caption(
         "The thresholds: twenty mithqāls of gold, two hundred dirhams of silver; once a year has passed, a quarter "
         "of a tenth is due. Jewellery, a child's wealth and debts the schools answer differently below.",
         "Nisaplar: yirmi miskal altın, iki yüz dirhem gümüş; bir yıl geçince kırkta bir verilir. Ziynet, çocuğun "
         "malı ve borçlar aşağıda mezheplere göre farklı cevaplanır.",
         "النصاب: عشرون مثقالًا من الذهب ومئتا درهم من الفضة، وفيها ربع العشر إذا حال الحول. والحلي ومال الصبي "
         "والدين تختلف فيها المذاهب أدناه.")},
]

if __name__ == "__main__":
    OUT.write_text(json.dumps({"format": 1, "figures": FIGURES}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(FIGURES)} figures)")
