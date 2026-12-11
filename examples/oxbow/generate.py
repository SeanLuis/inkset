"""OXBOW identity: masters, manual sheets, brand.json and previews.

    python3 generate.py              # write masters/, sheets/ and brand.json
    python3 generate.py --previews   # also render previews/*.png with headless Chrome

Standard library only. The wordmark outlines come from outlines/*.json, written
once by examples/_tools/outline_text.py from Archivo (SIL OFL 1.1). Every number
printed on a sheet is formatted from the MODEL block below.
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_tools"))
sys.path.insert(0, str(HERE))
from svglib import contrast, num, svg_doc, write  # noqa: E402
import geometry as geo  # noqa: E402

# ============================================================== MODEL
VERSION = "1.0"
OUTLINE_MASTER = HERE / "outlines/oxbow_wght900_wdth118.json"     # positive art
OUTLINE_REVERSED = HERE / "outlines/oxbow_wght850_wdth118.json"   # reversed art, optical variant
LAKE_GLYPH = 3                 # the second O: "oxB-O-w", the bend in the word
LAKE = {"neck_deg": -45, "gap_deg": 95, "band": 0.30, "radius": 1.0}    # ratios of the counter
MICRO_MARK_LAKE = {"neck_deg": -45, "gap_deg": 110, "band": 0.40, "radius": 1.08}
SPACING = {2: -18, 3: -10, 4: -6}   # hand kerning added to each glyph's x, font units, cumulative
PRECISION = 1                  # decimals in master path data

SCREEN_MIN_PX = 2.0            # narrowest white feature (the lake band) on screen
MARK_MIN_BAND_PX = 3.0         # the mark alone carries the idea, so its lake gets a whole extra pixel
THERMAL_DPI = 203              # shipping-label printers
THERMAL_MIN_DOTS = 3           # lake band on a thermal label
HULL_DISTANCE_M = 40           # dock crew reading distance
CAP_MM_PER_M = 25.4 / 3.048    # sign-industry rule of thumb: 1 in of cap height per 10 ft
CLEAR_IDEAL_S = 2              # clear space, in stems of the B (s)
CLEAR_MIN_S = 1

INK = "#14181B"       # Barge Black
SIGNAL = "#FFC20E"    # Signal Yellow
SURVEY = "#2557D6"    # Survey Blue: annotations, links, maps
SILT = "#5B6762"      # Silt: secondary text, rules
FOG = "#DCE3E4"       # River Fog: light panels
HULL = "#F5F7F7"      # Hull White: paper, reversed art
BLACK = "#000000"
PALETTE = [
    ("ink", "Barge Black", INK, "Wordmark, text, hulls, dark fields"),
    ("signal", "Signal Yellow", SIGNAL, "Cargo boxes, hull band, app icon field"),
    ("survey", "Survey Blue", SURVEY, "Maps, links, technical annotation"),
    ("silt", "Silt", SILT, "Secondary text, rules on light grounds"),
    ("fog", "River Fog", FOG, "Panels, tables, quiet grounds"),
    ("paper", "Hull White", HULL, "Paper, reversed wordmark"),
]

SANS = "Archivo, 'Helvetica Neue', Arial, sans-serif"
MONO = "'IBM Plex Mono', Menlo, Consolas, monospace"
W, H = 1188, 840               # sheet size (A-series ratio)
MARGIN = 48


# ============================================================== WORDMARK GEOMETRY
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def glyph_contours(data):
    """Contours per glyph with hand spacing applied (font units)."""
    shift, out = 0.0, []
    for i, g in enumerate(data["glyphs"]):
        shift += SPACING.get(i, 0)
        out.append([geo.translate(c, shift) for c in geo.parse(g["d"])])
    return out


def split_o(contours):
    cs = sorted(contours, key=lambda c: -(geo.bbox(c)[2] - geo.bbox(c)[0]))
    return cs[0], cs[1]


def lake_path(counter, params):
    x0, y0, x1, y1 = geo.bbox(counter)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = x1 - x0
    r_out = 0.5 * min(w, y1 - y0) * params["radius"]
    band = params["band"] * w
    clockwise = geo.signed_area(counter) > 0
    d, info = geo.horseshoe(cx, cy, r_out, band, params["neck_deg"], params["gap_deg"], clockwise, PRECISION)
    info.update(cx=cx, cy=cy, r_out=r_out, band=band, counter=(x0, y0, x1, y1))
    return d, info


def word(data, lake=True, params=LAKE):
    """Return path data, exact-ish ink box and the lake construction info."""
    glyphs = glyph_contours(data)
    parts, info, all_contours = [], None, []
    for i, contours in enumerate(glyphs):
        if i == LAKE_GLYPH and lake:
            outer, counter = split_o(contours)
            d, info = lake_path(counter, params)
            parts.append(geo.path_data(outer, places=PRECISION) + d)
            all_contours.append(outer)
        else:
            parts.extend(geo.path_data(c, places=PRECISION) for c in contours)
            all_contours.extend(contours)
    boxes = [geo.bbox(c) for c in all_contours]
    box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    return "".join(parts), box, info, glyphs


def mark(data, params):
    """The lake O on its own, for favicon and app icon."""
    glyphs = glyph_contours(data)
    outer, counter = split_o(glyphs[LAKE_GLYPH])
    d, info = lake_path(counter, params)
    return geo.path_data(outer, places=PRECISION) + d, geo.bbox(outer), info


MASTER = load(OUTLINE_MASTER)
REVERSED = load(OUTLINE_REVERSED)
WORD_D, WORD_BOX, LAKE_INFO, GLYPHS = word(MASTER)
MICRO_D, MICRO_BOX, _, _ = word(MASTER, lake=False)
REV_D, REV_BOX, REV_LAKE, _ = word(REVERSED)
MARK_D, MARK_BOX, MARK_INFO = mark(MASTER, LAKE)
MICRO_MARK_D, MICRO_MARK_BOX, MICRO_MARK_INFO = mark(MASTER, MICRO_MARK_LAKE)

CAP = MASTER["metrics"]["cap_height"]
WORD_W = WORD_BOX[2] - WORD_BOX[0]
WORD_H = WORD_BOX[3] - WORD_BOX[1]


def b_stem():
    """Stem of the B: from its outer left edge to the left edge of its counters."""
    b = GLYPHS[2]
    outer = max(b, key=lambda c: geo.bbox(c)[2] - geo.bbox(c)[0])
    counters = [c for c in b if c is not outer]
    return min(geo.bbox(c)[0] for c in counters) - geo.bbox(outer)[0]


S = b_stem()
O_FIRST = geo.bbox(max(GLYPHS[0], key=lambda c: geo.bbox(c)[2] - geo.bbox(c)[0]))
OVERSHOOT_TOP = -CAP - O_FIRST[1]          # positive: how far the O rises above the cap line
OVERSHOOT_BOTTOM = O_FIRST[3]              # below the baseline
BAND = LAKE_INFO["band"]
MIN_WORD_PX = math.ceil(SCREEN_MIN_PX * WORD_W / BAND)
MIN_WORD_MM_THERMAL = math.ceil(THERMAL_MIN_DOTS * 25.4 / THERMAL_DPI * WORD_W / BAND)
HULL_CAP_MM = round(HULL_DISTANCE_M * CAP_MM_PER_M / 10) * 10
HULL_WORD_MM = round(HULL_CAP_MM * WORD_W / CAP / 10) * 10
MARK_W = MARK_BOX[2] - MARK_BOX[0]
MIN_MARK_PX = math.ceil(MARK_MIN_BAND_PX * MARK_W / BAND)
MICRO_MARK_BAND = MICRO_MARK_INFO["band"]
MICRO_MARK_MIN_PX = math.ceil(SCREEN_MIN_PX * MARK_W / MICRO_MARK_BAND)


def u(v):
    """Whole font units for sheet text (svglib.num strips zeros from integers)."""
    return str(int(round(v)))


# ============================================================== DRAWING HELPERS
def T(x, y, s, size=14, color=INK, family=SANS, weight=400, anchor="start", spacing=None, stretch=None):
    extra = ""
    if weight != 400:
        extra += f' font-weight="{weight}"'
    if anchor != "start":
        extra += f' text-anchor="{anchor}"'
    if spacing:
        extra += f' letter-spacing="{spacing}"'
    if stretch:
        extra += f' font-stretch="{stretch}"'
    return (f'<text x="{num(x)}" y="{num(y)}" font-family="{family}" font-size="{size}" '
            f'fill="{color}"{extra}>{escape(str(s))}</text>')


def R(x, y, w, h, fill="none", stroke=None, sw=1, rx=0, dash=None, extra=""):
    a = f'x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
    if rx:
        a += f' rx="{rx}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    return f"<rect {a}{extra}/>"


def L(d, color=INK, sw=1, dash=None, extra=""):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{a}{extra}/>'


def place(d, box, x, y, width=None, height=None, color=INK, extra=""):
    """Place path data so its ink box starts at (x, y) with the given width or height."""
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = width / bw if width else height / bh
    return (f'<g transform="translate({num(x)} {num(y)}) scale({num(s, 5)}) '
            f'translate({num(-box[0])} {num(-box[1])})"{extra}><path d="{d}" fill="{color}"/></g>')


def place_word(x, y, width=None, height=None, color=INK, d=WORD_D, box=WORD_BOX, extra=""):
    return place(d, box, x, y, width, height, color, extra)


def scale_of(box, width=None, height=None):
    return width / (box[2] - box[0]) if width else height / (box[3] - box[1])


def page(n, title, body, kicker):
    """OXBOW sheet: a freight-manifest page. Black header strip, reference code, data rules."""
    head = [
        R(0, 0, W, H, HULL),
        R(0, 0, W, 56, INK),
        T(MARGIN, 35, "OXBOW  RIVER FREIGHT CO-OP", 13, HULL, MONO, 500, spacing=1.5),
        T(W - MARGIN, 35, f"OX-{n:02d}  /  IDENTITY STANDARDS  v{VERSION}", 13, SIGNAL, MONO, 500, "end", 1.5),
        T(MARGIN, 118, title, 40, INK, SANS, 800, stretch="expanded"),
        T(MARGIN, 146, kicker, 15, SILT, SANS),
        R(MARGIN, 166, W - 2 * MARGIN, 3, INK),
    ]
    foot = [
        R(MARGIN, H - 54, W - 2 * MARGIN, 1, SILT),
        T(MARGIN, H - 30, "Fictional brand · Inkset example · generated by examples/oxbow/generate.py", 12, SILT, MONO),
        T(W - MARGIN, H - 30, f"{n:02d} / 08", 12, INK, MONO, 600, "end"),
    ]
    return svg_doc(f"0 0 {W} {H}", f"OXBOW identity standards, sheet {n:02d}: {title}", head + body + foot)


def tag(x, y, label, color=INK, bg=SIGNAL):
    w = 9 + 7.6 * len(label)
    return R(x, y - 13, w, 19, bg) + T(x + 5, y + 1, label, 11.5, color, MONO, 600, spacing=0.5)


# ============================================================== SHEETS
def sheet_routes():
    body = ['<g id="annotations">']
    body.append(T(MARGIN, 210, "Obvious answer for river freight, written down first so every route differs from it in structure:", 15, INK))
    # obvious answer, drawn small and greyed
    ox, oy = MARGIN, 232
    body.append(R(ox, oy, 340, 150, FOG))
    body.append(f'<g transform="translate({ox + 34} {oy + 34})" fill="none" stroke="{SILT}" stroke-width="7" stroke-linecap="round">'
                f'<circle cx="40" cy="12" r="10"/><path d="M40 22V82 M18 40H62 M6 62Q12 88 40 88Q68 88 74 62"/></g>')
    body.append(T(ox + 132, oy + 86, "OXBOW", 34, SILT, SANS, 300, spacing=9))
    body.append(T(ox, oy + 172, "Anchor or wave + light wide geometric sans.", 13, SILT))
    body.append(T(ox, oy + 190, "Fits any port, ferry or logistics firm. Rejected.", 13, SILT))
    body.append("</g>")
    # three routes
    routes = [
        ("A", "Lake in the bend", "The second O's counter becomes a horseshoe lake cut off\nfrom the flow: an oxbow, drawn inside the word itself.",
         place_word(0, 0, width=300), "Chosen. Owns the name; one letter carries it;\ndegrades to a plain O below the switch size."),
        ("B", "Meander through the word", "A white channel winds through every letter, like a river\ncrossing the plain.",
         place_word(0, 0, width=300, d=MICRO_D, box=MICRO_BOX) +
         f'<path d="M-6 22C40 6 60 40 104 26S170 6 214 24S280 40 306 20" fill="none" stroke="{HULL}" stroke-width="5"/>',
         "Rejected. Cuts every letter; the channel fills in on a\n203 dpi label; reads as a generic swoosh."),
        ("C", "Container block", "OX over BOW in a stacked block sized like a container door.",
         None,
         "Rejected. Splits the name into 'OX' and 'BOW'; too tall\nfor a hull band; reads as two words."),
    ]
    for i, (key, name, idea, drawing, verdict) in enumerate(routes):
        x = MARGIN + 400
        y = 216 + i * 186
        chosen = i == 0
        body.append(f'<g id="route-{key.lower()}">')
        body.append(R(x, y, 692, 168, "#FFFFFF", INK if chosen else SILT, 3 if chosen else 1, dash=None if chosen else "6 5"))
        body.append(R(x, y, 46, 168, INK if chosen else FOG))
        body.append(T(x + 23, y + 40, key, 26, SIGNAL if chosen else INK, SANS, 800, "middle"))
        if drawing is None:
            body.append(block_route(x + 70, y + 26))
        else:
            body.append(f'<g transform="translate({x + 70} {y + 44})">{drawing}</g>')
        body.append(T(x + 400, y + 34, name, 19, INK, SANS, 700))
        for k, line in enumerate(wrap(idea.replace("\n", " "), 40)):
            body.append(T(x + 400, y + 60 + k * 18, line, 13, INK))
        for k, line in enumerate(wrap(verdict.replace("\n", " "), 40)):
            body.append(T(x + 400, y + 118 + k * 18, line, 13, SURVEY if chosen else SILT, SANS, 600 if chosen else 400))
        body.append("</g>")
    body.append(T(MARGIN, 470, "Test used for every route", 15, INK, SANS, 700))
    for k, line in enumerate(["1. Hull at 40 m: read the name in", "   under 2 seconds.",
                              "2. Thermal label, 203 dpi, black:", "   every counter survives.",
                              "3. 16 px favicon: one derived", "   shape still belongs to OXBOW."]):
        body.append(T(MARGIN, 498 + k * 21, line, 13.5, INK, MONO))
    return page(1, "Three routes, one name", body, "OX-01 · Explore. Black on white, same visible height. Palette changes are not routes.")


def block_route(x, y):
    """Route C: stacked OX / BOW, both lines set to the same width."""
    data = MASTER
    glyphs = glyph_contours(data)
    def line(indices):
        cs = [c for i in indices for c in glyphs[i]]
        boxes = [geo.bbox(c) for c in cs]
        box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        return "".join(geo.path_data(c) for c in cs), box
    d1, b1 = line([0, 1])
    d2, b2 = line([2, 3, 4])
    width = 150
    h1 = (b1[3] - b1[1]) * width / (b1[2] - b1[0])
    out = place(d1, b1, x, y, width=width)
    out += place(d2, b2, x, y + h1 + 8, width=width)
    return out


def sheet_construction():
    body = []
    s = 0.15                                   # word scale on this sheet
    x0, base = MARGIN, 330
    ox = x0 - WORD_BOX[0] * s

    def X(v):
        return ox + v * s

    def Y(v):
        return base + v * s
    gx1 = X(WORD_BOX[2]) + 14
    body.append('<g id="guides">')
    for yv, dash in ((0, None), (-CAP, None), (-CAP - OVERSHOOT_TOP, "3 3"), (OVERSHOOT_BOTTOM, "3 3")):
        body.append(L(f"M{num(x0 - 8)} {num(Y(yv))}H{num(gx1)}", SURVEY, 1, dash))
    body.append(T(gx1 + 8, Y(-CAP) - 2, f"cap −{CAP}", 11.5, SURVEY, MONO, 600))
    body.append(T(gx1 + 8, Y(-CAP) + 12, f"O +{u(OVERSHOOT_TOP)}", 11.5, SURVEY, MONO))
    body.append(T(gx1 + 8, Y(0) - 2, "baseline 0", 11.5, SURVEY, MONO, 600))
    body.append(T(gx1 + 8, Y(0) + 12, f"O +{u(OVERSHOOT_BOTTOM)}", 11.5, SURVEY, MONO))
    for i, g in enumerate(MASTER["glyphs"]):
        xa = X(g["x"] + sum(v for k, v in SPACING.items() if k <= i))
        body.append(L(f"M{num(xa)} {num(Y(-CAP) - 14)}V{num(Y(0) + 14)}", SILT, 0.6, "2 3"))
    body.append("</g>")
    body.append('<g id="mark">' + place_word(x0, Y(WORD_BOX[1]), width=WORD_W * s) + "</g>")
    body.append('<g id="annotations">')
    b_outer = max(GLYPHS[2], key=lambda c: geo.bbox(c)[2] - geo.bbox(c)[0])
    bx = X(geo.bbox(b_outer)[0])
    body.append(R(bx, Y(-CAP) - 26, S * s, 8, SIGNAL))
    body.append(T(bx, Y(-CAP) - 34, f"s = B stem = {u(S)}", 11.5, INK, MONO, 600))
    for i, dv in SPACING.items():
        xa = X(MASTER["glyphs"][i]["x"] + sum(v for k, v in SPACING.items() if k <= i))
        body.append(T(xa, Y(0) + 30, f"{dv:+d}", 11.5, SURVEY, MONO, 600, "middle"))
    body.append(T(x0, Y(0) + 52, "Hand kerning (font units) added after HarfBuzz shaping with the font's own kerning.", 12, SILT))
    body.append("</g>")

    # enlarged lake O, right column
    z = 0.30
    o_outer, o_counter = split_o(GLYPHS[LAKE_GLYPH])
    ob = geo.bbox(o_outer)
    px, py, pw, ph = 846, 196, 294, 300
    cx0 = px + pw / 2
    cy0 = py + 24 + (ob[3] - ob[1]) * z / 2 + (LAKE_INFO["cy"] - (ob[1] + ob[3]) / 2) * z
    oxl, oyl = cx0 - LAKE_INFO["cx"] * z, cy0 - LAKE_INFO["cy"] * z
    body.append(R(px, py, pw, ph, "#FFFFFF", FOG))
    body.append(T(px + 14, py + ph - 14, "Second O, enlarged ×2", 11.5, SILT, MONO))
    lake_d = geo.horseshoe(LAKE_INFO["cx"], LAKE_INFO["cy"], LAKE_INFO["r_out"], BAND, LAKE["neck_deg"], LAKE["gap_deg"],
                           geo.signed_area(o_counter) > 0)[0]
    body.append(f'<g id="mark-zoom" transform="translate({num(oxl)} {num(oyl)}) scale({z})">'
                f'<path d="{geo.path_data(o_outer) + lake_d}" fill="{INK}"/></g>')
    ro, ri, rm = LAKE_INFO["r_out"] * z, LAKE_INFO["r_in"] * z, LAKE_INFO["r_mid"] * z
    body.append('<g id="guides-zoom">')
    body.append(f'<path d="{geo.path_data(o_counter)}" transform="translate({num(oxl)} {num(oyl)}) scale({z})" '
                f'fill="none" stroke="{SIGNAL}" stroke-width="{num(2.5 / z)}" stroke-dasharray="{num(7 / z)} {num(5 / z)}"/>')
    for r, dash in ((ro, None), (ri, None), (rm, "2 3")):
        body.append(f'<circle cx="{num(cx0)}" cy="{num(cy0)}" r="{num(r)}" fill="none" stroke="{SURVEY}" stroke-width="1"'
                    + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    for a in (LAKE["neck_deg"], LAKE["neck_deg"] + LAKE["gap_deg"] / 2, LAKE["neck_deg"] - LAKE["gap_deg"] / 2):
        e = (cx0 + (ro + 34) * math.cos(math.radians(a)), cy0 + (ro + 34) * math.sin(math.radians(a)))
        body.append(L(f"M{num(cx0)} {num(cy0)}L{num(e[0])} {num(e[1])}", SURVEY, 1, None if a == LAKE["neck_deg"] else "4 3"))
    for end in LAKE_INFO["ends"]:
        body.append(f'<circle cx="{num(cx0 + (end[0] - LAKE_INFO["cx"]) * z)}" cy="{num(cy0 + (end[1] - LAKE_INFO["cy"]) * z)}" '
                    f'r="2.5" fill="{SURVEY}"/>')
    body.append(f'<circle cx="{num(cx0)}" cy="{num(cy0)}" r="3" fill="{SURVEY}"/>')
    body.append("</g>")

    notes = [
        ("01", "Counter kept as the reference",
         f"Archivo's O counter, {u(LAKE_INFO['counter'][2] - LAKE_INFO['counter'][0])} × {u(LAKE_INFO['counter'][3] - LAKE_INFO['counter'][1])} units (yellow dash)."),
        ("02", "Lake outer bank", f"Circle on the counter centre, r = {u(LAKE_INFO['r_out'])}: half the counter × {num(LAKE['radius'], 2)}."),
        ("03", "Uniform band, round ends", f"Band {u(BAND)} = {num(LAKE['band'], 2)} × counter width. End radius {u(LAKE_INFO['cap'])}."),
        ("04", "Neck faces downstream", f"Opening {LAKE['gap_deg']}° between end centres, centred at {LAKE['neck_deg']}°: up and right, toward the W."),
        ("05", "Overshoot stays the font's", f"The O rises {u(OVERSHOOT_TOP)} and drops {u(OVERSHOOT_BOTTOM)} units: {num(100 * OVERSHOOT_TOP / CAP, 1)}% of cap {CAP}."),
    ]
    body.append('<g id="notes">')
    for k, (n, head, text) in enumerate(notes):
        y = 450 + k * 56
        body.append(T(MARGIN, y, n, 13, SURVEY, MONO, 700))
        body.append(T(MARGIN + 34, y, head, 16, INK, SANS, 700))
        body.append(T(MARGIN + 34, y + 21, text, 13, INK))
    body.append("</g>")
    ux = 846
    body.append(T(ux, 540, "UNITS", 11, SILT, MONO, 600, spacing=1))
    for k, line in enumerate([f"Archivo, {MASTER['units_per_em']} units/em",
                              f"wght {u(MASTER['axes']['wght'])} · wdth {u(MASTER['axes']['wdth'])}",
                              f"Ink box {u(WORD_W)} × {u(WORD_H)}", f"s = {u(S)}"]):
        body.append(T(ux, 562 + k * 20, line, 13, INK, MONO))
    for k, line in enumerate(["The grid is for large-format", "rebuilds and audits only.", "Everyone else uses the files."]):
        body.append(T(ux, 664 + k * 18, line, 13, SILT))
    return page(2, "Construction of the bend", body, "OX-02 · Grid. Archivo outlines; one letter redrawn. All values in font units from the model.")


def sheet_refine():
    body = []
    # before / after
    raw_outer, raw_counter = split_o(GLYPHS[LAKE_GLYPH])
    raw_d = geo.path_data(raw_outer) + geo.path_data(raw_counter)
    pairs = [("Font O", raw_d), ("Lake O, positive", MARK_D)]
    for k, (label, d) in enumerate(pairs):
        x = MARGIN + k * 190
        body.append(R(x, 196, 170, 170, "#FFFFFF", FOG))
        body.append(place(d, MARK_BOX, x + 25, 221 + (120 - 120 * (MARK_BOX[3] - MARK_BOX[1]) / MARK_W) / 2, width=120))
        body.append(T(x, 390, label, 13, INK, SANS, 600))
    rev_mark_d, rev_mark_box, rev_info = mark(REVERSED, LAKE)
    x = MARGIN + 380
    body.append(R(x, 196, 170, 170, INK))
    body.append(place(rev_mark_d, rev_mark_box, x + 25, 221 + 4, width=120, color=HULL))
    body.append(T(x, 390, "Reversed, optical variant", 13, INK, SANS, 600))
    body.append(T(MARGIN + 580, 212, "Reversed art is redrawn, not inverted", 17, INK, SANS, 700))
    lines = [f"Light on dark spreads. The reversed file is outlined from wght {u(REVERSED['axes']['wght'])}",
             f"instead of {u(MASTER['axes']['wght'])}: stems lose {u(S - b_stem_of(REVERSED))} units each and the lake",
             f"band follows its wider counter ({u(BAND)} → {u(REV_LAKE['band'])} units).",
             "Judge both on their real grounds at the minimum size."]
    for k, line in enumerate(lines):
        body.append(T(MARGIN + 580, 240 + k * 20, line, 13.5, INK))
    # reduction ladder
    body.append(T(MARGIN, 446, "Switch size: where the lake stops being a lake", 17, INK, SANS, 700))
    body.append(T(MARGIN, 468, f"Rule: the lake band must stay ≥ {num(SCREEN_MIN_PX, 1)} px on screen and ≥ {THERMAL_MIN_DOTS} dots at {THERMAL_DPI} dpi. "
                  f"Band = {u(BAND)} of {u(WORD_W)} units, so master ≥ {MIN_WORD_PX} px or {MIN_WORD_MM_THERMAL} mm wide.", 13, INK))
    widths = sorted({48, 64, MIN_WORD_PX, 120, 160, 240})
    x = MARGIN
    body.append('<g id="ladder">')
    for wpx in widths:
        use_master = wpx >= MIN_WORD_PX
        hh = wpx * WORD_H / WORD_W
        body.append(place_word(x, 520 - hh, width=wpx))
        body.append(place_word(x, 600 - hh, width=wpx, d=MICRO_D, box=MICRO_BOX))
        body.append(T(x, 628, f"{wpx} px", 12, INK, MONO, 600))
        body.append(T(x, 646, "master" if use_master else "micro", 12, SURVEY if use_master else SILT, MONO))
        x += wpx + 26
    body.append("</g>")
    body.append(T(MARGIN, 690, f"Upper row: master. Lower row: oxbow_wordmark_micro, the font's own O. Below {MIN_WORD_PX} px the band is under "
                  f"{num(SCREEN_MIN_PX, 1)} px and closes;", 13, INK))
    body.append(T(MARGIN, 709, "the micro file keeps the name legible instead of showing a filled O. Real-pixel render: previews/oxbow_reduction_1x.png.", 13, INK))
    body.append(T(MARGIN, 748, f"Mark alone (favicon, app): lake band ≥ {num(MARK_MIN_BAND_PX, 0)} px, so oxbow_mark_positive ≥ {MIN_MARK_PX} px; "
                  f"{MICRO_MARK_MIN_PX}–{MIN_MARK_PX - 1} px use oxbow_mark_micro (band {num(MICRO_MARK_LAKE['band'], 2)} × counter).", 13, INK, SANS, 600))
    return page(3, "Refine: optics and the switch", body, "OX-03 · Refine. Positive, reversed and micro drawn from the same outlines.")


def b_stem_of(data):
    b = [c for c in geo.parse(data["glyphs"][2]["d"])]
    outer = max(b, key=lambda c: geo.bbox(c)[2] - geo.bbox(c)[0])
    return min(geo.bbox(c)[0] for c in b if c is not outer) - geo.bbox(outer)[0]


def sheet_clearspace():
    body = []
    width = 380
    k = width / WORD_W
    sk = S * k
    hh = WORD_H * k
    for i, (label, mult) in enumerate((("Ideal", CLEAR_IDEAL_S), ("Minimum", CLEAR_MIN_S))):
        gap = mult * sk
        zx, zy = MARGIN + i * 560, 200
        x, y = zx + gap, zy + gap
        body.append(R(zx, zy, width + 2 * gap, hh + 2 * gap, SIGNAL if i == 0 else FOG))
        body.append(f'<g id="mark-{label.lower()}">' + place_word(x, y, width=width) + "</g>")
        for j in range(mult):          # s modules: left of the ink and above it
            body.append(R(zx + j * sk, y + hh / 2 - sk / 2, sk, sk, "none", INK, 1, dash="3 2"))
            body.append(R(x + width / 2 - sk / 2, zy + j * sk, sk, sk, "none", INK, 1, dash="3 2"))
        body.append(T(zx, zy + hh + 2 * gap + 30, f"{label}: {mult}s on every side, from the ink", 15, INK, SANS, 700))
        body.append(T(zx, zy + hh + 2 * gap + 50, f"s = stem of the B = {num(100 * S / CAP, 1)}% of cap height", 13, INK))
    body.append(T(MARGIN, 440, "Use the ideal wherever the layout allows. The minimum is for hull bands, label headers and app bars only.", 14, INK))
    # minimum size table
    body.append(T(MARGIN, 520, "MINIMUM SIZES", 12, SILT, MONO, 600, spacing=1.5))
    rows = [
        ("File", "Screen", "Thermal label 203 dpi", "Below that"),
        ("oxbow_wordmark_positive / reversed", f"{MIN_WORD_PX} px wide", f"{MIN_WORD_MM_THERMAL} mm wide", "wordmark_micro"),
        ("oxbow_wordmark_micro", "48 px wide", "18 mm wide", "mark alone"),
        ("oxbow_mark_positive", f"{MIN_MARK_PX} px wide", "—", "mark_micro"),
        ("oxbow_mark_micro", f"{MICRO_MARK_MIN_PX} px wide", "—", "not used smaller"),
        ("Hull, read at 40 m", f"cap {HULL_CAP_MM} mm", f"word ≈ {HULL_WORD_MM} mm long", "pending site test"),
    ]
    cols = [MARGIN, MARGIN + 380, MARGIN + 560, MARGIN + 800]
    for r, row in enumerate(rows):
        y = 562 + r * 30
        if r == 0:
            body.append(R(MARGIN, y - 20, W - 2 * MARGIN, 28, INK))
        else:
            body.append(R(MARGIN, y + 9, W - 2 * MARGIN, 1, FOG))
        for c, cell in enumerate(row):
            body.append(T(cols[c] + 8, y, cell, 13, HULL if r == 0 else INK, MONO if c else SANS, 600 if r == 0 else 400))
    return page(4, "Clear space and minimum sizes", body,
                "OX-04 · System. One unit, s, taken from the mark itself, so anyone can find it on any reproduction.")


def value_matrix():
    grounds = [
        ("White", "#FFFFFF", "positive, ink", INK, "signal yellow"),
        ("Light", FOG, "positive, ink", INK, "silt, survey"),
        ("Medium", SILT, "reversed, paper", HULL, "ink, signal"),
        ("Dark", INK, "reversed, paper or signal", HULL, "survey blue"),
        ("Brand: signal", SIGNAL, "positive, ink", INK, "paper, survey"),
        ("Photo", "#7F8C8A", "reversed on an ink panel", HULL, "directly on detail"),
    ]
    return grounds


def sheet_colour():
    body = []
    x = MARGIN
    for i, (role, name, hex_, use) in enumerate(PALETTE):
        cw = (W - 2 * MARGIN - 5 * 12) / 6
        cx = x + i * (cw + 12)
        body.append(R(cx, 192, cw, 150, hex_, SILT if hex_ in (HULL, FOG) else None, 1))
        txt = HULL if contrast(hex_, HULL) > contrast(hex_, INK) else INK
        body.append(T(cx + 12, 222, name, 15, txt, SANS, 700))
        body.append(T(cx + 12, 242, hex_, 13, txt, MONO))
        body.append(T(cx + 12, 324, f"{num(contrast(hex_, HULL), 2)}:1 on paper", 11.5, txt, MONO))
        body.append(T(cx + 12, 338, f"{num(contrast(hex_, INK), 2)}:1 on ink", 11.5, txt, MONO))
        body.append(T(cx, 362, role.upper(), 11, SILT, MONO, 600, spacing=1))
        for k, line in enumerate(wrap(use, 26)):
            body.append(T(cx, 380 + k * 16, line, 12, INK))
    body.append(T(MARGIN, 450, "VALUE MATRIX: CHOOSE THE FILE BY HOW LIGHT THE GROUND IS", 12, SILT, MONO, 600, spacing=1.5))
    for i, (ground, hex_, file, color, banned) in enumerate(value_matrix()):
        cw = (W - 2 * MARGIN - 5 * 12) / 6
        cx = MARGIN + i * (cw + 12)
        if ground == "Photo":
            body.append(photo(cx, 470, cw, 150))
            body.append(R(cx + 18, 470 + 52, cw - 36, 46, INK))
            body.append(place_word(cx + 28, 470 + 62, width=cw - 56, d=REV_D, box=REV_BOX, color=HULL))
        else:
            body.append(R(cx, 470, cw, 150, hex_, SILT if hex_ in ("#FFFFFF",) else None, 1))
            d, box = (WORD_D, WORD_BOX) if color == INK else (REV_D, REV_BOX)
            body.append(place_word(cx + 22, 470 + 62, width=cw - 44, d=d, box=box, color=color))
        body.append(T(cx, 642, ground, 14, INK, SANS, 700))
        body.append(T(cx, 661, file, 12, INK))
        ratio = contrast(color, hex_ if ground != "Photo" else INK)
        body.append(T(cx, 679, f"{num(ratio, 2)}:1", 12, SURVEY, MONO, 600))
        body.append(T(cx, 697, f"Not: {banned}", 12, SILT))
    body.append(T(MARGIN, 742, "Logo-on-colour floor: 3:1 between the wordmark and its ground. Text on the same grounds follows WCAG 2.2 AA (4.5:1).", 13, INK))
    body.append(T(MARGIN, 762, "Print values (CMYK, spot) are pending a drawdown on the real substrate; sRGB is the reference for screens only.", 13, SILT))
    return page(5, "Colour by value", body, "OX-05 · System. Roles, contrast computed by generate.py with the WCAG 2.2 luminance formula.")


def photo(x, y, w, h):
    """A deterministic stand-in for a riverside photo: banded water and a quay."""
    out = [R(x, y, w, h, "#7F8C8A")]
    for k in range(9):
        yy = y + 8 + k * 16
        shade = ["#6E7C79", "#9AA7A3", "#58625F", "#B7C0BC"][k % 4]
        out.append(f'<path d="M{num(x)} {num(yy)}q{num(w / 4)} -6 {num(w / 2)} 0t{num(w / 2)} 0v8q-{num(w / 4)} 6 -{num(w / 2)} 0t-{num(w / 2)} 0z" fill="{shade}"/>')
    out.append(R(x, y + h - 30, w, 30, "#3E4643"))
    return "".join(out)


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > width and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    return lines + [cur]


def sheet_type():
    body = []
    body.append(T(MARGIN, 210, "WORDMARK SOURCE", 12, SILT, MONO, 600, spacing=1.5))
    body.append(place_word(MARGIN, 230, width=560))
    src = MASTER["source"]
    facts = [
        f"{src['family']} · {src['version']} · SIL Open Font License 1.1",
        f"Instance wght {u(MASTER['axes']['wght'])}, wdth {u(MASTER['axes']['wdth'])}; reversed art wght {u(REVERSED['axes']['wght'])}",
        "Shaped with HarfBuzz (font kerning), outlined, then edited:",
        f"  · second O: counter redrawn as the lake (OX-02)",
        f"  · hand kerning {', '.join(f'{MASTER['glyphs'][k]['char']} {v:+d}' for k, v in SPACING.items())} units",
        "Spelling rule: OXBOW, one word, all capitals, in running text 'Oxbow'.",
    ]
    for k, line in enumerate(facts):
        body.append(T(MARGIN, 350 + k * 21, line, 13.5, INK, MONO if line.startswith("  ") else SANS))
    body.append(T(640, 210, "READING TYPE", 12, SILT, MONO, 600, spacing=1.5))
    roles = [
        ("Display", "Barge 14 leaves Mill Quay", 32, 800, SANS, "Archivo ExtraBold, wdth 112", "32/36 px · 28/32 pt"),
        ("Body", "Pallets are lashed and weighed before boarding.", 17, 400, SANS, "Archivo Regular, wdth 100", "17/26 px · 10/14 pt"),
        ("Data", "OX-14 · MILL QUAY → WEIR 3 · 06:40", 15, 500, MONO, "IBM Plex Mono Medium", "15/22 px · 8/11 pt"),
        ("Label", "DOCK CREW ONLY", 13, 700, SANS, "Archivo Bold, wdth 125, +8% tracking", "13 px · 7 pt caps"),
    ]
    y = 250
    for role, sample, size, weight, fam, spec, sizes in roles:
        body.append(T(640, y, role.upper(), 11, SURVEY, MONO, 600, spacing=1))
        body.append(T(640, y + size + 6, sample, size, INK, fam, weight, stretch="expanded" if role == "Display" else None,
                      spacing="1.2" if role == "Label" else None))
        body.append(T(640, y + size + 28, f"{spec}  ·  {sizes}", 12, SILT, MONO))
        y += size + 70
    body.append(R(MARGIN, 520, 540, 1, FOG))
    body.append(T(MARGIN, 552, "Glyph test, every role: Ääkkönen Ø 1/2 ½ 0O 1Il → № 14 · £ € $ · 06:40", 14, INK))
    body.append(T(MARGIN, 580, "Fallbacks (verified on this sheet's render): Archivo → Helvetica Neue → Arial;", 13, SILT))
    body.append(T(MARGIN, 598, "IBM Plex Mono → Menlo → Consolas. Both families are OFL: free to embed and redistribute.", 13, SILT))
    body.append(T(MARGIN, 636, "Never set OXBOW in live type. The lake exists only in the files.", 15, INK, SANS, 700))
    return page(6, "Typography", body, "OX-06 · Type. One family for words and the wordmark source, one monospace for manifests.")


def misuse_cases():
    """(error label, markup builder(x, y, w), fix)"""
    ww = 200
    def base(x, y, **kw):
        return place_word(x, y, width=ww, **kw)
    h = WORD_H * ww / WORD_W
    cases = [
        ("Stretched to fit", lambda x, y: f'<g transform="translate({num(x)} {num(y)}) scale(1.0 1.45) translate({num(-x)} {num(-y)})">{base(x, y)}</g>',
         "Scale uniformly; pick a size from OX-04."),
        ("Outlined letters", lambda x, y: base(x, y).replace(f'fill="{INK}"', f'fill="none" stroke="{INK}" stroke-width="22"'),
         "Use solid ink files only."),
        ("Re-spaced wide", lambda x, y: respaced(x, y, ww * 0.82, 60), "Spacing is fixed in the master."),
        ("Font O at full size", lambda x, y: base(x, y, d=MICRO_D, box=MICRO_BOX),
         f"Micro file only below {MIN_WORD_PX} px."),
        ("Lake filled with 'water'", lambda x, y: base(x, y) + lake_fill(x, y, ww), "The lake is a hole: the ground shows."),
        ("Yellow on white", lambda x, y: base(x, y, color=SIGNAL), f"{num(contrast(SIGNAL, '#FFFFFF'), 2)}:1. Use ink on white."),
        ("Drop shadow", lambda x, y: base(x + 6, y + 6, color="#8B9592") + base(x, y), "Flat colour, always."),
        ("Rotated with the hull", lambda x, y: f'<g transform="rotate(-8 {num(x + ww / 2)} {num(y + h / 2)})">{base(x, y)}</g>',
         "Horizontal; follow the waterline."),
        ("Anchor added", lambda x, y: anchor(x, y + 4, h - 8) + place_word(x + 46, y + 6, width=ww - 50),
         "The name is the mark. Nothing added."),
        ("Retyped in a font", lambda x, y: T(x, y + h - 2, "OXBOW", h * 1.2, INK, "'Arial Black', Arial, sans-serif", 900),
         "Use the files; the lake is drawn."),
        ("Lake mirrored", lambda x, y: base(x, y, d=mirrored_word(), box=WORD_BOX), "Neck faces up-right, downstream."),
        ("On a busy photo", lambda x, y: photo(x - 10, y - 22, ww + 20, h + 44) + base(x, y, d=REV_D, box=REV_BOX, color=HULL),
         "Put it on an ink panel (OX-05)."),
    ]
    return cases


def respaced(x, y, width, extra):
    out, cur = [], x
    k = width / WORD_W
    for i, contours in enumerate(GLYPHS):
        cs = contours
        if i == LAKE_GLYPH:
            outer, counter = split_o(contours)
            d = geo.path_data(outer) + lake_path(counter, LAKE)[0]
        else:
            d = "".join(geo.path_data(c) for c in cs)
        box = (min(geo.bbox(c)[0] for c in cs), WORD_BOX[1], max(geo.bbox(c)[2] for c in cs), WORD_BOX[3])
        out.append(place(d, box, cur, y, width=(box[2] - box[0]) * k))
        cur += (box[2] - box[0]) * k + extra * k * 4
    return "".join(out)


def lake_fill(x, y, ww):
    k = ww / WORD_W
    return (f'<g transform="translate({num(x)} {num(y)}) scale({num(k, 5)}) translate({num(-WORD_BOX[0])} {num(-WORD_BOX[1])})">'
            f'<path d="{geo.horseshoe(LAKE_INFO["cx"], LAKE_INFO["cy"], LAKE_INFO["r_out"], BAND, LAKE["neck_deg"], LAKE["gap_deg"])[0]}" fill="{SURVEY}"/></g>')


def mirrored_word():
    glyphs = GLYPHS
    parts = []
    for i, contours in enumerate(glyphs):
        if i == LAKE_GLYPH:
            outer, counter = split_o(contours)
            p = dict(LAKE, neck_deg=180 - LAKE["neck_deg"])
            parts.append(geo.path_data(outer) + lake_path(counter, p)[0])
        else:
            parts.extend(geo.path_data(c) for c in contours)
    return "".join(parts)


def anchor(x, y, h):
    k = h / 90
    return (f'<g transform="translate({num(x)} {num(y)}) scale({num(k, 4)})" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round">'
            f'<circle cx="40" cy="12" r="9"/><path d="M40 21V82 M20 38H60 M8 60Q14 86 40 86Q66 86 72 60"/></g>')


def sheet_misuse():
    body = []
    cases = misuse_cases()
    cw, ch = 252, 176
    for i, (label, draw, fix) in enumerate(cases):
        col, row = i % 4, i // 4
        x = MARGIN + col * (cw + 20)
        y = 186 + row * (ch + 18)
        body.append(f'<g id="misuse-{i + 1:02d}">')
        body.append(R(x, y, cw, ch, "#FFFFFF", FOG))
        body.append(f'<g clip-path="url(#cell{i})">{draw(x + 26, y + 46)}</g>')
        body.append(f'<clipPath id="cell{i}"><rect x="{x}" y="{y}" width="{cw}" height="{ch - 58}"/></clipPath>')
        body.append(L(f"M{x + cw - 34} {y + 12}l18 18m0 -18l-18 18", "#D3261C", 3))
        body.append(R(x, y + ch - 58, cw, 58, FOG))
        body.append(T(x + 12, y + ch - 36, f"{i + 1:02d}  {label}", 13.5, INK, SANS, 700))
        body.append(T(x + 12, y + ch - 16, fix, 12, SURVEY, SANS, 600))
        body.append("</g>")
    return page(7, "Misuse, each with its fix", body,
                "OX-07 · Twelve plausible errors drawn from the master. Approve anything else through the exception procedure.")


def sheet_applications():
    body = []
    # 1. hull side: black hull, yellow sheer band, reversed wordmark, ideal clear space inside the hull
    hx, hy, hw = MARGIN, 196, 700
    word_w = 250
    body.append('<g id="hull">')
    body.append(R(hx, hy, hw, 230, "#BFD0D6"))
    body.append(R(hx + 120, hy + 30, 140, 40, "#E9EEEF"))
    body.append(R(hx + 270, hy + 44, 90, 26, "#E9EEEF"))
    body.append(f'<path d="M{hx + 30} {hy + 70}H{hx + hw - 20}L{hx + hw - 70} {hy + 200}H{hx + 80}Z" fill="{INK}"/>')
    body.append(R(hx + 38, hy + 70, hw - 66, 14, SIGNAL))
    body.append(R(hx, hy + 175, hw, 55, "#6F8D97"))
    gap = (175 - 84 - word_w * WORD_H / WORD_W) / 2
    body.append(place_word(hx + 240, hy + 84 + gap, width=word_w, d=REV_D, box=REV_BOX, color=HULL))
    body.append(T(hx + 110, hy + 150, "OX-14", 13, SIGNAL, MONO, 600))
    body.append("</g>")
    body.append(T(hx, hy + 254, f"Hull side, reversed art on Barge Black. Cap height {HULL_CAP_MM} mm for {HULL_DISTANCE_M} m reading "
                  f"(word ≈ {HULL_WORD_MM} mm).", 12.5, INK))
    body.append(T(hx, hy + 272, "Ideal clear space (2s) to the sheer band and to the waterline.", 12.5, INK))
    # 2. thermal label 4x6 in, one colour black
    lx, ly, lw, lh = 790, 196, 152, 228
    body.append('<g id="label">')
    body.append(R(lx, ly, lw, lh, "#FFFFFF", SILT))
    body.append(place_word(lx + 12, ly + 12, width=lw - 24, color=BLACK))
    body.append(R(lx + 12, ly + 38, lw - 24, 2, BLACK))
    for k, line in enumerate(["TO  Weir 3 Bakehouse", "    14 Lock Lane", "FROM  Mill Quay hub", "BARGE OX-14 · 06:40"]):
        body.append(T(lx + 12, ly + 58 + k * 14, line, 8.5, BLACK, MONO, 600))
    bars = "".join(R(lx + 14 + j * 2.5, ly + 128, 1.2 + (j * 7 % 3) * 0.7, 52, BLACK) for j in range(49))
    body.append(bars)
    body.append(T(lx + lw / 2, ly + 196, "OX 0014 2206 4471", 9, BLACK, MONO, 600, "middle"))
    body.append(T(lx + 12, ly + 218, "1 / 2 · 18.4 kg", 9, BLACK, MONO))
    body.append("</g>")
    body.append(T(lx, ly + 254, f"Label 102 × 152 mm, 203 dpi, black only.", 12.5, INK))
    body.append(T(lx, ly + 272, f"Wordmark ≥ {MIN_WORD_MM_THERMAL} mm wide.", 12.5, INK))
    # 3. cargo bike box
    bx, by = MARGIN, 506
    body.append('<g id="cargo-bike">')
    body.append(R(bx, by, 360, 190, SIGNAL, rx=6))
    body.append(place_word(bx + 30, by + 30, width=300))
    body.append(T(bx + 30, by + 120, "Last mile · zero exhaust", 16, INK, SANS, 700))
    body.append(T(bx + 30, by + 146, "oxbow.coop/track  ·  OX-B07", 14, INK, MONO, 500))
    body.append(f'<circle cx="{bx + 70}" cy="{by + 222}" r="26" fill="none" stroke="{INK}" stroke-width="8"/>')
    body.append(f'<circle cx="{bx + 300}" cy="{by + 222}" r="26" fill="none" stroke="{INK}" stroke-width="8"/>')
    body.append("</g>")
    body.append(T(bx + 380, by + 30, "Cargo-bike box,", 12.5, INK))
    body.append(T(bx + 380, by + 48, "900 × 480 mm vinyl.", 12.5, INK))
    body.append(T(bx + 380, by + 66, "Ink on Signal Yellow.", 12.5, INK))
    # 4. app icon: unmasked layer + masked preview + favicon sizes
    ax, ay = 620, 520
    body.append('<g id="app-icon">')
    body.append(R(ax, ay, 170, 170, SIGNAL))
    mw = 170 * 0.56
    body.append(place(MARK_D, MARK_BOX, ax + (170 - mw) / 2, ay + (170 - mw * (MARK_BOX[3] - MARK_BOX[1]) / MARK_W) / 2, width=mw))
    body.append(f'<circle cx="{ax + 85}" cy="{ay + 85}" r="{170 * 0.4}" fill="none" stroke="{SURVEY}" stroke-dasharray="4 3"/>')
    body.append(R(ax + 190, ay, 120, 120, SIGNAL, rx=27))
    mw2 = 120 * 0.56
    body.append(place(MARK_D, MARK_BOX, ax + 190 + (120 - mw2) / 2, ay + (120 - mw2 * (MARK_BOX[3] - MARK_BOX[1]) / MARK_W) / 2, width=mw2))
    for k, sz in enumerate((32, 16)):
        fx = ax + 330 + k * 48
        d, box = (MARK_D, MARK_BOX) if sz >= MIN_MARK_PX else (MICRO_MARK_D, MICRO_MARK_BOX)
        body.append(R(fx, ay + 4, sz, sz, SIGNAL))
        body.append(place(d, box, fx + sz * 0.1, ay + 4 + sz * 0.18, width=sz * 0.8))
        body.append(T(fx, ay + 56, f"{sz}", 11, INK, MONO))
    body.append("</g>")
    body.append(T(ax, ay + 198, "Unmasked 1024 layer (left; dashed = maskable 40% circle), masked preview,", 12.5, INK))
    body.append(T(ax, ay + 216, f"favicons: 32 px uses oxbow_mark_positive, 16 px oxbow_mark_micro.", 12.5, INK))
    return page(8, "Applications", body, "OX-08 · The four uses from the brief, at their real proportions.")


# ============================================================== MASTERS
def master(d, box, color, title):
    vb = f"{num(box[0], 1)} {num(box[1], 1)} {num(box[2] - box[0], 1)} {num(box[3] - box[1], 1)}"
    return svg_doc(vb, title, [f'<path d="{d}" fill="{color}"/>'])


def app_icon():
    size = 1024
    mw = size * 0.56
    mh = mw * (MARK_BOX[3] - MARK_BOX[1]) / MARK_W
    return svg_doc(f"0 0 {size} {size}", "OXBOW", [R(0, 0, size, size, SIGNAL),
                   place(MARK_D, MARK_BOX, (size - mw) / 2, (size - mh) / 2, width=mw)])


def masters():
    v = f"v{VERSION}"
    return {
        f"masters/oxbow_wordmark_positive_ink_{v}.svg": master(WORD_D, WORD_BOX, INK, "OXBOW"),
        f"masters/oxbow_wordmark_reversed_paper_{v}.svg": master(REV_D, REV_BOX, HULL, "OXBOW"),
        f"masters/oxbow_wordmark_reversed_signal_{v}.svg": master(REV_D, REV_BOX, SIGNAL, "OXBOW"),
        f"masters/oxbow_wordmark_one-color_black_{v}.svg": master(WORD_D, WORD_BOX, BLACK, "OXBOW"),
        f"masters/oxbow_wordmark_micro_ink_{v}.svg": master(MICRO_D, MICRO_BOX, INK, "OXBOW"),
        f"masters/oxbow_mark_positive_ink_{v}.svg": master(MARK_D, MARK_BOX, INK, "OXBOW"),
        f"masters/oxbow_mark_micro_ink_{v}.svg": master(MICRO_MARK_D, MICRO_MARK_BOX, INK, "OXBOW"),
        f"masters/oxbow_app-icon_layer_signal_1024px_{v}.svg": app_icon(),
    }


def brand_json(files):
    v = f"v{VERSION}"
    roles = {"positive": "positive", "reversed": "negative", "one-color": "one-color", "micro": "positive", "app-icon": "icon"}
    entries = []
    mins = {
        "wordmark_positive": {"value": MIN_WORD_PX, "unit": "px", "measured": "ink width", "print_mm_203dpi": MIN_WORD_MM_THERMAL},
        "wordmark_reversed": {"value": MIN_WORD_PX, "unit": "px", "measured": "ink width"},
        "wordmark_one-color": {"value": MIN_WORD_MM_THERMAL, "unit": "mm", "measured": "ink width at 203 dpi"},
        "wordmark_micro": {"value": 48, "unit": "px", "measured": "ink width"},
        "mark_positive": {"value": MIN_MARK_PX, "unit": "px", "measured": "ink width"},
        "mark_micro": {"value": MICRO_MARK_MIN_PX, "unit": "px", "measured": "ink width"},
        "app-icon_layer": {"value": 1024, "unit": "px", "measured": "canvas, unmasked"},
    }
    for path in sorted(f for f in files if f.startswith("masters/")):
        name = Path(path).stem
        part, variant = name.split("_")[1], name.split("_")[2]
        entries.append({"path": path, "role": roles.get(variant, roles.get(part, "positive")),
                        "min_size": mins.get(f"{part}_{variant}"), "colour": name.split("_")[3]})
    data = {
        "brand": "oxbow", "name": "OXBOW", "version": VERSION, "status": "fictional example",
        "spelling": "OXBOW in the wordmark; 'Oxbow' in running text",
        "unit": {"name": "s", "font_units": round(S, 1), "defined_by": "stem of the B in the wordmark",
                 "share_of_cap_height": round(S / CAP, 3)},
        "clear_space_s": {"ideal": CLEAR_IDEAL_S, "minimum": CLEAR_MIN_S, "measured_from": "ink, every side"},
        "palette": [{"role": r, "name": n, "hex": h, "cmyk": None, "spot": None, "status": "proposed; print values pending drawdown"}
                    for r, n, h, _ in PALETTE],
        "type": [
            {"role": "wordmark source", "family": "Archivo", "version": MASTER["source"]["version"], "license": "OFL-1.1",
             "axes": MASTER["axes"], "modified": "second O counter redrawn as the lake; hand kerning"},
            {"role": "display/body/label", "family": "Archivo", "license": "OFL-1.1", "fallback": "Helvetica Neue, Arial"},
            {"role": "data", "family": "IBM Plex Mono", "license": "OFL-1.1", "fallback": "Menlo, Consolas"},
        ],
        "fonts": {"display": {"family": "Archivo", "weight": 800, "stretch": "112%", "fallback": "'Helvetica Neue', Arial, sans-serif"},
                  "body": {"family": "Archivo", "weight": 400, "fallback": "'Helvetica Neue', Arial, sans-serif"},
                  "mono": {"family": "IBM Plex Mono", "weight": 500, "fallback": "Menlo, Consolas, monospace"},
                  "sources": {"Archivo": "https://github.com/google/fonts/tree/main/ofl/archivo",
                              "IBM Plex Mono": "https://github.com/google/fonts/tree/main/ofl/ibmplexmono"}},
        "theme": {"ink": INK, "paper": HULL, "accent": SIGNAL, "annotation": SURVEY, "muted": SILT, "panel": FOG},
        "files": entries,
        "variants": {
            "reversed": {"optical_delta": f"outlined from wght {u(REVERSED['axes']['wght'])} instead of {u(MASTER['axes']['wght'])}; "
                         f"stems -{u(S - b_stem_of(REVERSED))} units; lake band {u(REV_LAKE['band'])} instead of {u(BAND)}",
                         "reason": "light on dark spreads"},
            "micro": {"optical_delta": "font O restored (no lake)", "switch_below": {"value": MIN_WORD_PX, "unit": "px"},
                      "reason": f"lake band under {num(SCREEN_MIN_PX, 1)} px closes"},
            "mark_micro": {"optical_delta": f"band {MICRO_MARK_LAKE['band']} x counter, opening {MICRO_MARK_LAKE['gap_deg']} deg",
                           "switch_below": {"value": MIN_MARK_PX, "unit": "px"}},
        },
        "lake": {"glyph": "second O", "neck_deg": LAKE["neck_deg"], "gap_deg": LAKE["gap_deg"],
                 "band_units": round(BAND, 1), "outer_radius_units": round(LAKE_INFO["r_out"], 1)},
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def sheets():
    return {
        "sheets/oxbow_01_routes.svg": sheet_routes(),
        "sheets/oxbow_02_construction.svg": sheet_construction(),
        "sheets/oxbow_03_refine.svg": sheet_refine(),
        "sheets/oxbow_04_clearspace.svg": sheet_clearspace(),
        "sheets/oxbow_05_colour.svg": sheet_colour(),
        "sheets/oxbow_06_type.svg": sheet_type(),
        "sheets/oxbow_07_misuse.svg": sheet_misuse(),
        "sheets/oxbow_08_applications.svg": sheet_applications(),
    }


def reduction_1x():
    """Real-pixel ladder for the preview: rendered at 1x, nothing scaled afterwards."""
    widths = sorted({48, 64, MIN_WORD_PX, 120, 160})
    w = sum(widths) + 28 * len(widths) + 20
    body = [R(0, 0, w, 120, "#FFFFFF")]
    x = 14
    for wpx in widths:
        hh = wpx * WORD_H / WORD_W
        body.append(place_word(x, 40 - hh, width=wpx))
        body.append(place_word(x, 90 - hh, width=wpx, d=MICRO_D, box=MICRO_BOX))
        body.append(T(x, 112, f"{wpx}", 10, SILT, MONO))
        x += wpx + 28
    return svg_doc(f"0 0 {w} 120", "OXBOW reduction ladder at 1x", body)


# ============================================================== PREVIEWS
def chrome():
    for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "chromium", "google-chrome"):
        if Path(c).exists() or shutil.which(c):
            return c
    return None


def render(svg_path, png_path, scale=1.0):
    exe = chrome()
    if not exe:
        print("Chrome not found: previews skipped")
        return
    text = svg_path.read_text(encoding="utf-8")
    vb = [float(v) for v in text.split('viewBox="')[1].split('"')[0].split()]
    w, h = int(round(vb[2] * scale)), int(round(vb[3] * scale))
    tmp = Path(tempfile.mkdtemp()) / "p.html"
    tmp.write_text(f'<html><body style="margin:0"><img src="file://{svg_path}" width="{w}" height="{h}" '
                   f'style="display:block"></body></html>', encoding="utf-8")
    png_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    f"--screenshot={png_path}", f"--window-size={w},{h}", f"file://{tmp}"], capture_output=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--previews", action="store_true")
    args = parser.parse_args()
    files = {}
    files.update(masters())
    files.update(sheets())
    files["previews/oxbow_reduction_1x.svg"] = reduction_1x()
    files["brand.json"] = brand_json(files)
    for name in write(args.out, files):
        print(name)
    if args.previews:
        for name in sorted(files):
            if name.startswith("sheets/"):
                render(args.out / name, args.out / "previews" / (Path(name).stem + ".png"))
        render(args.out / "previews/oxbow_reduction_1x.svg", args.out / "previews/oxbow_reduction_1x.png", 1.0)
        render(args.out / "previews/oxbow_reduction_1x.svg", args.out / "previews/oxbow_reduction_2x.png", 2.0)
        print("previews written")


if __name__ == "__main__":
    main()
