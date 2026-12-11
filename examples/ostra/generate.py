"""Ostra identity: masters, manual sheets and brand.json from one model.

    python3 generate.py            # writes masters/, sheets/ and brand.json next to this file

Standard library only. Geometry lives in emblem.py (the MODEL block); this file only
composes it. Every number printed on a sheet is formatted from the model.
"""
import json
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import emblem as E

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_tools"))
from svglib import Outline, contrast, num, svg_doc, write  # noqa: E402

HERE = Path(__file__).resolve().parent
VERSION = "1.0"

LO, MID, HI, ACCENT = (E.TONES[k][0] for k in ("lo", "mid", "hi", "accent"))
KELP = E.KELP
BLACK = "#000000"
BURN = "#3A2518"          # hot-brand iron on pine: the stamp's single colour
WOOD, WOOD_DARK = "#C9A57A", "#B38E62"
SANS = "Archivo, 'Arial Narrow', Arial, sans-serif"
MONO = "'JetBrains Mono', Menlo, Consolas, monospace"
TITLES = [Outline(HERE / "outlines" / f"title-0{i}.json") for i in range(1, 10)]
NAME = E.NAME

# Switch sizes proven on sheet 04 (ink width of the seal).
TIERS = {"full": 160, "simplified": 64, "micro": 24, "favicon": 16}
EMBLEM = 240.0            # master canvas: the seal's ink is the full 240 × 240 box
CLEAR_IDEAL, CLEAR_MIN = 2, 1   # clear space in rope bands, measured from the rope's outer edge


# ---- composing the seal ----------------------------------------------------------
def seal(tier="full", mode="colour", ids=False, deltas=None, ground=True):
    """Markup for one seal on the 240-unit canvas.

    mode: colour | one (single ink, body removed) | reversed (pearl ink + mid body, for slate)
    """
    if mode == "reversed" and deltas is None:
        deltas = E.REVERSED_DELTA
    L = E.emblem_layers(tier, deltas)
    if mode == "colour":
        ink, body, field, accent = LO, MID, HI, ACCENT
    elif mode == "reversed":
        ink, body, field, accent = HI, MID, None, ACCENT
    else:
        ink, body, field, accent = mode, None, None, mode
    solid = tier in ("micro", "favicon")

    def g(name, parts):
        parts = [p for p in parts if p]
        if not parts:
            return ""
        return (f'<g id="{name}">' if ids else "<g>") + "".join(parts) + "</g>"

    def path(fill, d, rule=None):
        if not d or fill is None:
            return ""
        extra = f' fill-rule="{rule}"' if rule else ""
        return f'<path fill="{fill}"{extra} d="{d}"/>'

    out = []
    if ground and field:
        out.append(g("ground", [path(field, L["ground"])]))
    out.append(g("rope", [path(ink, L["rope"]), path(ink, L["rings"], "evenodd")]))
    out.append(g("tide", [path(ink, L["tides"])]))
    if solid:
        out.append(g("shell", [path(ink, L["body"] + L["growth"], "evenodd")]))
    else:
        out.append(g("shell", [path(body, L["body"]), path(ink, L["outline"], "evenodd"),
                               path(ink, L["growth"] + L["ribs"] + L["hinge"])]))
    out.append(g("text", [path(ink, L["name"] + L["sub"]), path(accent, L["separators"])]))
    return "".join(o for o in out if o)


SHEET_DEFS = {}


def ref(tier="full", mode="colour", ground=True, deltas=None):
    """A <use> reference to a seal defined once per sheet (keeps sheets small)."""
    key = f"s-{tier}-{mode.lstrip('#')}-{'g' if ground else 'n'}"
    if key not in SHEET_DEFS:
        SHEET_DEFS[key] = f'<g id="{key}">{seal(tier, mode, ground=ground, deltas=deltas)}</g>'
    return f'<use href="#{key}"/>'


def place(markup, x, y, size):
    """Place a 240-unit seal so its ink box is size × size at (x, y)."""
    return f'<g transform="translate({num(x)} {num(y)}) scale({num(size / EMBLEM, 4)})">{markup}</g>'


# ---- sheet language --------------------------------------------------------------
# Ostra's sheets read like a tide table: pearl paper, slate type, a slate header strip
# carrying the sheet number, and the emblem's own tide lines used as rules.
W, H = 1200, 800


def text(x, y, s, size=15, fill=LO, weight=400, anchor="start", family=SANS, spacing=0):
    extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
    extra += f' font-weight="{weight}"' if weight != 400 else ""
    extra += f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{num(x)}" y="{num(y)}" font-family="{family}" font-size="{size}" '
            f'fill="{fill}"{extra}>{escape(str(s))}</text>')


def lines(x, y, rows, size=14, fill=LO, gap=None, **kw):
    gap = gap or size * 1.45
    return "".join(text(x, y + i * gap, r, size, fill, **kw) for i, r in enumerate(rows))


def tide_rule(x, y, w, fill=LO):
    """Three tide lines of falling length: the sheets' only ornament, taken from the seal."""
    t = E.TIDE_W
    return "".join(f'<rect x="{num(x)}" y="{num(y + i * 5)}" width="{num(w * (1 - 0.18 * i))}" height="{num(t)}" fill="{fill}"/>'
                   for i in range(3))


def sheet(n, title, body, desc):
    t = TITLES[n - 1]
    d, _ = E.straight_text(t, 56, 132, 30)
    head = [
        f'<rect width="{W}" height="{H}" fill="{HI}"/>',
        f'<rect width="{W}" height="56" fill="{LO}"/>',
        text(56, 35, f"OSTRA  ·  RÍA DE VADAL  ·  IDENTITY MANUAL v{VERSION}", 13, HI, 600, spacing=1.6),
        text(W - 56, 35, f"SHEET {n:02d} / 09", 13, HI, 600, "end", spacing=1.6),
        f'<path fill="{LO}" d="{d}"/>',
        tide_rule(56, 152, 300),
        text(56, H - 30, "Fictional brand generated with Inkset. Every measurement on this sheet is formatted from emblem.py.", 12, MID),
    ]
    defs = "<defs>" + "".join(SHEET_DEFS.values()) + "</defs>"
    SHEET_DEFS.clear()
    return svg_doc(f"0 0 {W} {H}", f"Ostra · {title}", [defs] + head + body, desc)


def caption(x, y, head, rows, w=None):
    out = [text(x, y, head.upper(), 12, ACCENT if head.startswith("Rejected") else LO, 700, spacing=1.2)]
    out.append(lines(x, y + 22, rows, 14))
    return "".join(out)


# ---- sheet 01: routes --------------------------------------------------------------
def sketch_open_shell(ink):
    return (f'<g fill="none" stroke="{ink}" stroke-width="6" stroke-linejoin="round">'
            '<path d="M40 150 Q120 210 200 150 Q120 170 40 150Z"/>'
            '<path d="M40 150 Q50 70 120 60 Q190 70 200 150"/></g>'
            f'<circle cx="120" cy="150" r="20" fill="{ink}"/>')


def sketch_stencil(ink):
    d, w = E.straight_text(NAME, 0, 0, 46, 0.12)
    s = 200 / w
    tide = "".join(f'<rect x="20" y="{150 + 14 * i}" width="{200 - 40 * i}" height="5" fill="{ink}"/>' for i in range(3))
    return f'<path fill="{ink}" transform="translate(20 125) scale({num(s, 4)})" d="{d}"/>{tide}'


def sketch_scallop(ink):
    sh = E.shell(E.OUTLINE_W * 1.6, E.GROWTH_W, 0, (), ribs=False, scale=1.25, origin=(124, 46))
    umbo = sh["umbo"]
    rays = []
    for i in range(13):
        a = math.radians(48 + i * 7)
        start = (umbo[0] + 9 * math.cos(a), umbo[1] + 9 * math.sin(a))
        far = (umbo[0] + 200 * math.cos(a), umbo[1] + 200 * math.sin(a))
        hit = E.polyline_hit(start, far, sh["inner"] + sh["inner"][:1])
        if hit:
            rays.append(E.ribbon([start, hit], 2.4, 0.6))
    return f'<path fill="{ink}" fill-rule="evenodd" d="{sh["outline"]}"/><path fill="{ink}" d="{"".join(rays)}"/>'


def sheet_routes():
    cards = [
        ("Obvious answer", sketch_open_shell(MID), ["Open shell with a pearl.", "Every seafood brand lands here.", "Logged so no route repeats it."]),
        ("Route A · chosen", ref("full", LO), ["Seal: rope, engraved oyster,", "name on the arc. Holds the crate,", "the tag and the sticker."]),
        ("Route B", sketch_stencil(LO), ["Stencil wordmark + tide lines.", "Strong on wood, but no", "shellfish signal under 2 m."]),
        ("Rejected · radial ribs", sketch_scallop(LO), ["Radial hatching on the shell.", "Reads as a scallop: Camino de", "Santiago, fuel stations."]),
    ]
    body = []
    for i, (head, art, rows) in enumerate(cards):
        x = 56 + i * 276
        frame = ACCENT if i == 1 else LO
        body.append(f'<rect x="{x}" y="196" width="252" height="300" fill="#FFFFFF" stroke="{frame}" stroke-width="{2 if i == 1 else 1}"'
                    + ('' if i == 1 else ' stroke-dasharray="5 4"') + "/>")
        body.append(place(art, x + 16, 216, 220) if i == 1 else f'<g transform="translate({x + 6} 226)">{art}</g>')
        if i == 0:
            body.append(f'<path d="M{x + 30} 230L{x + 222} 470M{x + 222} 230L{x + 30} 470" stroke="{ACCENT}" stroke-width="3"/>')
        body.append(caption(x, 532, head, rows))
    body.append(lines(56, 680, ["Also avoided: anchors, generic wave badges and the vintage 'EST.' badge. Near-miss caught in",
                                "review: a rope drawn as separate lozenges reads as a laurel wreath; the turns must touch.",
                                "Same height, one ink, same paper: only structure changes between routes."], 15))
    return sheet(1, "Three routes", body, "Four drawings at the same visible height: the obvious answer, the chosen seal, a stencil route and the rejected scallop-like shell.")


# ---- sheet 02: construction -------------------------------------------------------
def guides_markup():
    cx, cy = E.C
    dash = 'stroke-dasharray="3 3"'
    circles = "".join(f'<circle cx="{cx}" cy="{cy}" r="{num(r)}" fill="none" stroke="{ACCENT}" stroke-width="0.45" {dash}/>'
                      for r in (E.ROPE_R, E.FRAME_R, E.INNER_R, E.NAME_BASE_R, E.SUB_BASE_R,
                                E.NAME_BASE_R + E.NAME_CAP / 2, E.SUB_BASE_R - E.SUB_CAP / 2))
    base, _, to_e = E.shell_model()
    pts = "".join(f'<circle cx="{num(to_e(p)[0])}" cy="{num(to_e(p)[1])}" r="1.3" fill="{ACCENT}"/>' for p in E.SHELL_POINTS)
    pole = to_e(E.GROWTH_POLE)
    umbo = to_e((0, 0))
    axis_end = to_e((0, 110))
    stages = "".join(
        f'<path fill="none" stroke="{ACCENT}" stroke-width="0.35" {dash} d="{E.bezier_path([to_e(q) for q in E.lamella(base, E.normals(base, True), s, 0, 0)], True)}"/>'
        for s in E.GROWTH_STEPS)
    light = to_e((-60, 10))
    return (f'<g id="guides">{circles}<path d="M{cx} 0V240M0 {cy}H240" stroke="{ACCENT}" stroke-width="0.35" {dash}/>'
            f'<path d="M{num(pole[0])} {num(pole[1])}L{num(axis_end[0])} {num(axis_end[1])}" stroke="{ACCENT}" stroke-width="0.5"/>'
            f'<circle cx="{num(pole[0])}" cy="{num(pole[1])}" r="2" fill="none" stroke="{ACCENT}" stroke-width="0.6"/>'
            f'<circle cx="{num(umbo[0])}" cy="{num(umbo[1])}" r="2" fill="{ACCENT}"/>'
            f'{pts}'
            f'<path d="M{num(light[0])} {num(light[1])}l9 9m0 0h-5m5 0v-5" stroke="{ACCENT}" stroke-width="0.7" fill="none"/></g>')


def rope_detail(x, y, size):
    """An 8× window on the rope at 12 o'clock with crossing labels."""
    win = 22.0
    k = size / win
    sx, sy = E.C[0] - win / 2, E.C[1] - E.ROPE_R - win / 2
    _, crossings = E.rope()
    pitch = 2 * math.pi * E.ROPE_R / E.ROPE_TURNS
    labels = []
    for m, over, under in crossings[-1:] + crossings[:2]:
        s = (m if m < E.ROPE_TURNS // 2 else m - E.ROPE_TURNS) * pitch
        a = s / E.ROPE_R - math.pi / 2
        px, py = E.C[0] + E.ROPE_R * math.cos(a), E.C[1] + E.ROPE_R * math.sin(a)
        lx, ly = x + (px - sx) * k, y + (py - sy) * k
        if x <= lx <= x + size:
            labels.append(f'<circle cx="{num(lx)}" cy="{num(ly)}" r="4" fill="{ACCENT}"/>'
                          + text(x + size + 14, y + 18 + 20 * len(labels), f"turn {m}: {'AB'[over]} in front of {'AB'[under]}", 12, LO, 600))
    clip = f'<clipPath id="rope-window"><rect x="{x}" y="{y}" width="{size}" height="{size}"/></clipPath>'
    art = f'<g transform="translate({num(x)} {num(y)}) scale({num(k, 4)}) translate({num(-sx)} {num(-sy)})">{ref("full", "colour")}</g>'
    return (clip + f'<g clip-path="url(#rope-window)">{art}</g>'
            + f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="none" stroke="{LO}"/>' + "".join(labels))


def sheet_construction():
    size = 540
    x0, y0 = 56, 184
    body = [f'<g transform="translate({x0} {y0}) scale({num(size / EMBLEM, 4)})">'
            + seal("full", "colour", ids=True) + guides_markup() + "</g>"]
    tx = 660
    notes = [
        ("Unit", [f"1u = {num(E.U)} master units; the seal is {num(EMBLEM / E.U)}u wide."]),
        ("Rope", [f"Centreline r {E.u(E.ROPE_R)}, band {E.u(E.ROPE_W)}, lay {E.ROPE_LAY}° to the axis.",
                  f"{E.ROPE_TURNS} turns, strands A and B alternating; groove {E.u(E.ROPE_GAP)} where each",
                  "strand passes behind its neighbour. Band edges are true arcs."]),
        ("Rings and text", [f"Frame r {E.u(E.FRAME_R)}, inner ring r {E.u(E.INNER_R)}, both {E.u(E.RULE_W)}.",
                            f"OSTRA cap {E.u(E.NAME_CAP)} on r {E.u(E.NAME_BASE_R)}; RÍA DE VADAL cap {E.u(E.SUB_CAP)}",
                            f"on r {E.u(E.SUB_BASE_R)}. Spacing measured on the mid-cap radius."]),
        ("Shell", [f"{len(E.SHELL_POINTS)} designed points (dots), tilt {E.SHELL_TILT}°, frill {E.FRILL_WAVES} waves.",
                   f"Lamellae: outline scaled about the pole (ring) at {', '.join(num(s) for s in E.GROWTH_STEPS)}.",
                   f"Light from upper left; plate shadows from {E.SHADE_FROM}° right of the axis."]),
    ]
    y = 214
    for head, rows in notes:
        body.append(caption(tx, y, head, rows))
        y += 30 + 21 * len(rows) + 14
    body.append(text(tx, 588, "ROPE AT 8×, 12 O'CLOCK", 12, LO, 700, spacing=1.2))
    body.append(rope_detail(tx, 600, 130))
    body.append(lines(tx + 300, 616, ["Each turn is the front half of a", "strand; the groove is where it goes",
                                       "behind the other one. Strand width", "follows the lay so the groove stays", "constant: a real gap, never a", "white stroke on top."], 13))
    return sheet(2, "Construction", body, "The colour master with its construction guides: rope, rings, text baselines, the shell's points, growth pole and stages, and an 8× view of three rope crossings.")


# ---- sheet 03: inventory, tones and one-ink collapse ----------------------------------
INVENTORY = [
    ("Rope (2 strands)", "Frame; laid rope, not laurel", "1", "lo", "full"),
    ("Frame + inner ring", "Holds the text band", "2", "lo", "simplified"),
    ("Pearl field", "Ground for sticker use", "0", "hi", "simplified"),
    ("Tide lines", "Place: the ría", "3", "lo", "simplified"),
    ("Shell body", "Silhouette mass", "4", "mid", "favicon"),
    ("Shell outline", "Reads the frilled lip", "5", "lo", "simplified"),
    ("Lamellae (5)", "Oyster, not clam", "6", "lo", "micro (1)"),
    ("Plate shadows", "Volume, light upper left", "7", "lo", "full"),
    ("Hinge", "Bivalve beak", "6", "lo", "simplified"),
    ("OSTRA arc", "Name", "8", "lo", "simplified"),
    ("RÍA DE VADAL arc", "Origin", "8", "lo", "full"),
    ("Separators", "The one accent", "8", "accent", "simplified"),
]


def sheet_inventory():
    body = []
    cols = (56, 236, 440, 480, 540)
    heads = ("Shape", "Job", "z", "Tone", "Survives to")
    y = 214
    for x, h in zip(cols, heads):
        body.append(text(x, y, h.upper(), 12, LO, 700, spacing=1.2))
    for i, row in enumerate(INVENTORY):
        yy = y + 30 + i * 27
        if i % 2 == 0:
            body.append(f'<rect x="48" y="{yy - 18}" width="600" height="27" fill="#FFFFFF" fill-opacity="0.55"/>')
        for x, v in zip(cols, row):
            body.append(text(x, yy, v, 14, ACCENT if v == "accent" else LO))
    shapes = seal("full", "colour").count("Z")
    body.append(text(56, y + 30 + 12 * 27 + 16, f"{len(INVENTORY)} rows, {shapes} closed shapes: illustrated-emblem tier.", 14, LO, 600))
    # tones
    tx = 700
    body.append(text(tx, y, "TONES AND ONE-INK COLLAPSE", 12, LO, 700, spacing=1.2))
    for i, (key, (hex_, name, collapse)) in enumerate(E.TONES.items()):
        yy = y + 24 + i * 58
        body.append(f'<rect x="{tx}" y="{yy}" width="46" height="46" fill="{hex_}" stroke="{LO}" stroke-width="0.5"/>')
        body.append(text(tx + 60, yy + 19, f"{key}  ·  {name}  {hex_}", 14, LO, 600))
        body.append(text(tx + 60, yy + 39, f"one ink: {collapse}", 13, LO))
    # three versions
    vy = 500
    for i, (label, art, bg) in enumerate([("Colour", ref("full", "colour"), None),
                                          ("Stamp, one ink", ref("full", BURN), WOOD),
                                          ("Greyscale proof", ref("full", "colour"), None)]):
        x = tx + i * 162
        if bg:
            body.append(f'<rect x="{x}" y="{vy}" width="150" height="150" fill="{bg}"/>')
        body.append(f'<g{" filter=\"url(#grey)\"" if i == 2 else ""}>{place(art, x + 5, vy + 5, 140)}</g>')
        body.append(text(x, vy + 172, label, 13, LO, 600))
    body.insert(0, '<filter id="grey"><feColorMatrix type="saturate" values="0"/></filter>')
    body.append(text(tx, vy + 196, "lo, mid and hi stay three distinct greys: the steps are real.", 13, LO))
    return sheet(3, "Shapes, tones, one ink", body, "Shape inventory with job, z-order, tone and smallest tier; the four tone tokens with their one-ink collapse rules; the seal in colour, as a one-ink brand stamp on wood, and desaturated.")


# ---- sheet 04: responsive set ------------------------------------------------------
LADDER = (16, 24, 32, 48, 64, 96, 128, 160, 200)


def tier_for(px):
    for name in ("full", "simplified", "micro", "favicon"):
        if px >= TIERS[name]:
            return name
    return "favicon"


def sheet_tiers():
    body = []
    x = 56
    for name, label in (("full", "Full"), ("simplified", "Simplified"), ("micro", "Micro"), ("favicon", "Favicon")):
        body.append(place(ref(name, "colour"), x, 184, 124))
        body.append(text(x, 330, f"{label}  ≥ {TIERS[name]} px", 15, LO, 700))
        x += 180
    body.append(lines(800, 200, ["Each tier is drawn from the model with shapes",
                                 "removed, never scaled from the tier above.",
                                 f"Full: every line ≥ 1 px at {TIERS['full']} px.",
                                 f"Simplified: lines {E.u(E.SIMPLE_LINE)}, 1 px at {TIERS['simplified']} px.",
                                 f"Micro: lamella cut {E.u(E.MICRO_CUT_W)}, 1 px at {TIERS['micro']} px.",
                                 "Favicon: ring and silhouette only."], 14))
    ladder = [px for px in LADDER if px <= 160]
    base1, base2 = 560, 716
    body.append(text(56, 384, "RIGHT TIER FOR EACH SIZE  ·  VIEW AT 100 %", 12, LO, 700, spacing=1.2))
    body.append(text(56, 606, "FULL TIER FORCED", 12, ACCENT, 700, spacing=1.2))
    x = 56
    for px in ladder:
        body.append(place(ref(tier_for(px), "colour"), x, base1 - px, px))
        body.append(text(x, base1 + 20, f"{px}", 12, LO))
        if px <= 96:
            body.append(place(ref("full", "colour"), x, base2 - px, px))
        x += px + 26
    body.append(lines(880, 640, ["At 64 px the rope is a grey band and", "RÍA DE VADAL is 2.7 px tall.",
                                 "Print sizes wait for a stamp proof."], 13))
    return sheet(4, "From seal to favicon", body, "The four tiers and a reduction ladder from 16 to 160 px using the right tier for each size, compared with the full tier forced at small sizes.")


# ---- sheet 05: clear space and minimums ---------------------------------------------
def sheet_clearspace():
    body = []
    unit = E.ROPE_W                       # the rope band is the clear-space unit
    size = 310
    k = size / EMBLEM
    for i, (mult, label) in enumerate(((CLEAR_IDEAL, f"Ideal: {num(CLEAR_IDEAL)} rope bands"),
                                       (CLEAR_MIN, f"Minimum: {num(CLEAR_MIN)} rope band"))):
        x, y = 96 + i * 440, 214
        m = unit * mult * k
        body.append(f'<rect x="{num(x - m)}" y="{num(y - m)}" width="{num(size + 2 * m)}" height="{num(size + 2 * m)}" fill="#FFFFFF" stroke="{ACCENT}" stroke-dasharray="5 4"/>')
        body.append(place(ref("full", "colour"), x, y, size))
        # dimension on the right side: from the rope's outer edge to the box
        body.append(f'<path d="M{num(x + size)} {num(y + size / 2)}H{num(x + size + m)}" stroke="{ACCENT}" stroke-width="2"/>'
                    f'<path d="M{num(x + size)} {num(y + size / 2 - 8)}v16M{num(x + size + m)} {num(y + size / 2 - 8)}v16" stroke="{ACCENT}" stroke-width="1.5"/>')
        body.append(text(x - m, y + size + m + 34, label, 15, LO, 700))
        body.append(text(x - m, y + size + m + 56, f"{num(mult * unit / E.U)}u from the rope's outer edge = {num(mult * unit / EMBLEM * 100, 1)} % of the seal width", 13, LO))
    rows = [("Full seal", f"≥ {TIERS['full']} px", "≥ 40 mm (proposed, pending stamp proof)"),
            ("Simplified", f"{TIERS['simplified']}–{TIERS['full'] - 1} px", "≥ 18 mm (proposed)"),
            ("Micro", f"{TIERS['micro']}–{TIERS['simplified'] - 1} px", "embroidery: ask the maker"),
            ("Favicon", f"{TIERS['favicon']} px", "screen only")]
    tx = 990
    body.append(text(tx, 214, "MINIMUMS", 12, LO, 700, spacing=1.2))
    for i, (a, b, c) in enumerate(rows):
        body.append(text(tx, 246 + i * 86, a, 15, LO, 700))
        body.append(text(tx, 266 + i * 86, b, 14, LO))
        body.append(lines(tx, 284 + i * 86, c.split(", "), 12, MID, 15))
    return sheet(5, "Clear space and minimums", body, "Clear space measured in rope bands from the seal's outer edge, ideal and minimum, and the minimum size per tier.")


# ---- sheet 06: colour and value matrix ----------------------------------------------
GROUNDS = [("White paper", "#FFFFFF", "full", "colour", "Colour seal"),
           ("Cool pearl", HI, "full", "colour", "Colour seal, field merges"),
           ("Kelp (medium)", KELP, "full", "reversed", "Reversed: pearl + mid"),
           ("Estuary slate (dark)", LO, "full", "reversed", "Reversed: pearl + mid"),
           ("Buoy orange", ACCENT, "simplified", LO, "One ink slate, no accent"),
           ("Pine crate", WOOD, "full", BURN, "Brand stamp, one ink")]


def sheet_colour():
    body = []
    palette = [("lo", LO, "Estuary Slate"), ("mid", MID, "Tidal Slate"), ("hi", HI, "Cool Pearl"),
               ("accent", ACCENT, "Buoy Orange"), ("support", KELP, "Kelp")]
    for i, (role, hex_, name) in enumerate(palette):
        x = 56 + i * 216
        body.append(f'<rect x="{x}" y="196" width="200" height="74" fill="{hex_}" stroke="{LO}" stroke-width="0.5"/>')
        body.append(text(x, 292, f"{name}", 15, LO, 700))
        body.append(text(x, 311, f"{role} · {hex_}", 13, LO, family=MONO))
        body.append(text(x, 329, f"on pearl {contrast(hex_, HI):.2f}:1 · on slate {contrast(hex_, LO):.2f}:1", 12, LO))
    body.append(text(56, 372, "VALUE MATRIX: THE GROUND DECIDES THE FILE", 12, LO, 700, spacing=1.2))
    for i, (label, bg, tier, mode, rule) in enumerate(GROUNDS):
        x = 56 + i * 180
        body.append(f'<rect x="{x}" y="388" width="168" height="168" fill="{bg}" stroke="{LO}" stroke-width="0.5"/>')
        body.append(place(ref(tier, mode, ground=mode == "colour" and bg != HI), x + 14, 402, 140))
        body.append(text(x, 578, label, 14, LO, 700))
        body.append(text(x, 597, rule, 13, LO))
    body.append(lines(56, 650, ["Photographs: place the colour seal with its pearl field; never the one-ink file on an image.",
                                "Contrast ratios computed with the WCAG 2.2 formula by generate.py. Logos are exempt from 1.4.3; text set beside them is not.",
                                "Print values (CMYK, spot, burn depth) stay pending until a physical proof is approved."], 14))
    return sheet(6, "Colour on every ground", body, "Five colours with contrast ratios and a value matrix that names which seal file goes on white, pearl, kelp, slate, orange and pine.")


# ---- sheet 07: typography -------------------------------------------------------------
def sheet_type():
    body = []
    d, w = E.straight_text(NAME, 56, 290, 70, 0.14)
    body.append(f'<path fill="{LO}" d="{d}"/>')
    body.append(caption(56, 330, "Name · Zilla Slab Bold", [f"{NAME.credit()}", f"Outlined; tracking {num(E.NAME_TRACK * 1000, 0)}/1000 on the arc,",
                                                          "TR and RA kerned on the arc at 512 px."]))
    sub = Outline(HERE / "outlines" / "arc-ria-de-vadal.json")
    d2, _ = E.straight_text(sub, 640, 270, 34, E.SUB_TRACK)
    body.append(f'<path fill="{LO}" d="{d2}"/>')
    body.append(caption(640, 330, "Origin line · Archivo SemiBold", [sub.credit(), f"Tracking {num(E.SUB_TRACK * 1000, 0)}/1000; the acute on Í", "is checked against the frame ring."]))
    body.append(text(56, 470, "READING TYPE FOR LABELS, MENUS, INVOICES", 12, LO, 700, spacing=1.2))
    specimen = [("Crate label", "OSTRA PLANA · N.º 3 · 24 unidades", 26, 700),
                ("Tag line", "Lote 26-341 · Recogida 09 dic · Consumir antes del 15 dic", 17, 400),
                ("Menu", "Ostra plana de la Ría de Vadal, 6 u.", 22, 500),
                ("Accent test", "ÁÉÍÓÚ ÑÇ ¿Qué? ¡Sí! 0123456789 °C", 20, 400)]
    for i, (role, sample, size, weight) in enumerate(specimen):
        y = 510 + i * 50
        body.append(text(56, y, role, 13, MID))
        body.append(text(200, y, sample, size, LO, weight))
    body.append(lines(820, 510, ["Archivo (SIL OFL) for all reading text;", "fallback Arial Narrow, then Arial.",
                                 "Zilla Slab only inside the seal and", "for one-word crate stencils."], 14))
    return sheet(7, "Typography", body, "The outlined name and origin line with their font sources, and a reading-type specimen with Spanish accents and numerals.")


# ---- sheet 08: misuse ---------------------------------------------------------------------
def misuse_cards():
    full = ref("full", "colour")
    cards = [
        ("Stretched", f'<g transform="translate(40 0) scale(0.66 1)">{full}</g>', "Scale uniformly."),
        ("Rotated", f'<g transform="rotate(18 120 120)">{full}</g>', "Keep the name level."),
        ("Recoloured rope", seal("full", "colour").replace(f'<g><path fill="{LO}" d="M', f'<g><path fill="{ACCENT}" d="M', 1), "Accent only on separators."),
        ("Drop shadow", f'<circle cx="128" cy="128" r="117" fill="#00000055"/>{full}', "Flat on its ground."),
        ("Inverted, not reversed", f'<g filter="url(#invert)">{full}</g>', "Use the reversed file."),
        ("Full tier at 32 px", "SMALL", "Use micro below 64 px."),
        ("Shell cut out of the seal", '<g transform="translate(-14 16)">' + E_shell_only() + "</g>", "The seal is one unit; use micro."),
        ("One-ink on a photo", "PHOTO", "Colour seal with its field."),
        ("Added 'EST.' badge", f'{full}<rect x="70" y="200" width="100" height="30" fill="{ACCENT}"/>' + text(120, 221, "EST. 2026", 15, HI, 700, "middle"), "Nothing joins the seal."),
        ("Font swapped", seal_text_swapped(), "Outlined master only."),
    ]
    return cards


def E_shell_only():
    L = E.emblem_layers("full")
    return (f'<path fill="{MID}" d="{L["body"]}"/><path fill="{LO}" fill-rule="evenodd" d="{L["outline"]}"/>'
            f'<path fill="{LO}" d="{L["growth"]}{L["ribs"]}{L["hinge"]}"/>')


def seal_text_swapped():
    L = E.emblem_layers("full")
    return (f'<path fill="{HI}" d="{L["ground"]}"/><path fill="{LO}" d="{L["rope"]}"/>'
            f'<path fill="{LO}" fill-rule="evenodd" d="{L["rings"]}"/><path fill="{LO}" d="{L["tides"]}"/>'
            + E_shell_only()
            + f'<text x="120" y="68" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="26" fill="{LO}">Ostra</text>')


def sheet_misuse():
    body = ['<filter id="invert"><feColorMatrix type="matrix" values="-1 0 0 0 1 0 -1 0 0 1 0 0 -1 0 1 0 0 0 1 0"/></filter>']
    for i, (label, art, fix) in enumerate(misuse_cards()):
        col, row = i % 5, i // 5
        x, y = 56 + col * 222, 200 + row * 286
        body.append(f'<rect x="{x}" y="{y}" width="200" height="200" fill="#FFFFFF"/>')
        if art == "SMALL":
            body.append(place(ref("full", "colour"), x + 84, y + 84, 32))
        elif art == "PHOTO":
            body.append(f'<rect x="{x}" y="{y}" width="200" height="200" fill="#7C8A86"/>'
                        + "".join(f'<rect x="{x}" y="{y + 20 * j}" width="200" height="10" fill="#{["5E6E6A","94A29D","6B7A76","A9B4AE","56635F"][j % 5]}"/>' for j in range(10))
                        + place(ref("full", LO), x + 20, y + 20, 160))
        else:
            body.append(place(art, x + 20, y + 20, 160))
        body.append(f'<path d="M{x + 168} {y + 12}l20 20m0 -20l-20 20" stroke="{ACCENT}" stroke-width="3"/>')
        body.append(text(x, y + 224, f"{i + 1:02d}  {label}", 14, LO, 700))
        body.append(text(x, y + 243, f"Fix: {fix}", 13, LO))
    return sheet(8, "Misuse", body, "Ten plausible errors, each with its correction and the right file.")


# ---- sheet 09: applications ------------------------------------------------------------------
def crate(x, y):
    planks = (f'<rect x="{x}" y="{y}" width="420" height="218" fill="#7A5B3A"/>'
              + "".join(f'<rect x="{x}" y="{y + i * 74}" width="420" height="70" fill="{WOOD if i % 2 else WOOD_DARK}"/>' for i in range(3)))
    grain = "".join(f'<path d="M{x} {y + 12 + i * 13} q105 {(-1) ** i * 4} 210 0 t210 0" fill="none" stroke="#9C7A52" stroke-width="0.8"/>' for i in range(16))
    return (planks + grain + place(ref("full", BURN), x + 150, y + 30, 160)
            + text(x + 372, y + 112, "N.º 3", 30, BURN, 700, "middle") + text(x + 372, y + 140, "24 u", 20, BURN, 600, "middle"))


def neck_tag(x, y):
    return (f'<path d="M{x} {y + 18}L{x + 18} {y}H{x + 200}V{y + 280}H{x}Z" fill="#FFFFFF" stroke="{LO}" stroke-width="0.6"/>'
            f'<circle cx="{x + 28}" cy="{y + 28}" r="7" fill="{HI}" stroke="{LO}" stroke-width="0.6"/>'
            + place(ref("simplified", BLACK), x + 50, y + 40, 100)
            + lines(x + 20, y + 176, ["LOTE 26-341", "Recogida 09 dic 2026", "Consumir antes del 15 dic", "Conservar 2–8 °C"], 13, BLACK))


def sticker(x, y):
    r = 92
    return (f'<circle cx="{x + r}" cy="{y + r}" r="{r}" fill="#FFFFFF" stroke="{MID}" stroke-width="0.8" stroke-dasharray="3 3"/>'
            + place(ref("full", "colour"), x + 8, y + 8, 2 * r - 16))


def van(x, y):
    return (f'<rect x="{x}" y="{y}" width="330" height="230" rx="10" fill="{LO}"/>'
            f'<rect x="{x + 20}" y="{y + 16}" width="150" height="70" rx="6" fill="#33454D"/>'
            f'<rect x="{x}" y="{y + 196}" width="330" height="14" fill="{KELP}"/>'
            + place(ref("full", "reversed"), x + 200, y + 40, 110)
            + text(x + 20, y + 130, "Ostras de la Ría de Vadal", 17, HI, 700)
            + text(x + 20, y + 154, "Pedidos 986 000 341", 15, HI)
            + text(x + 20, y + 176, "ostra.example", 15, ACCENT, 600))


def avatar(x, y):
    # 120 px is in the simplified range (64–159 px). Its ring sits on the crop edge: one ring, not two.
    k = EMBLEM / (2 * (E.SIMPLE_RING_R + E.SIMPLE_RING_W / 2))
    k2 = EMBLEM / (2 * (E.MICRO_RING_R + E.MICRO_RING_W / 2))
    return (f'<circle cx="{x + 60}" cy="{y + 60}" r="60" fill="{LO}"/>' + place(ref("simplified", "reversed"), x + 60 - 60 * k, y + 60 - 60 * k, 120 * k)
            + f'<circle cx="{x + 170}" cy="{y + 100}" r="16" fill="{LO}"/>' + place(ref("micro", "reversed"), x + 170 - 16 * k2, y + 100 - 16 * k2, 32 * k2))


def sheet_applications():
    body = [crate(56, 196), text(56, 440, "Crate side, pine. Hot brand, one colour, full seal 40 mm.", 13, LO),
            neck_tag(510, 196), text(510, 500, "Neck tag, thermal print, simplified.", 13, LO),
            sticker(760, 200), text(760, 410, "Market sticker, full colour, 60 mm.", 13, LO),
            van(56, 480), text(56, 728, "Delivery van door, reversed seal.", 13, LO),
            avatar(760, 470), text(760, 610, "Avatar 120 px (simplified) and 32 px (micro).", 13, LO)]
    return sheet(9, "Applications", body, "The seal on a branded pine crate, a thermal neck tag, a market sticker, a delivery van door and social avatars.")


# ---- masters, brand.json --------------------------------------------------------------------
INK_R = {"full": E.ROPE_R + E.ROPE_W / 2, "simplified": E.SIMPLE_RING_R + E.SIMPLE_RING_W / 2,
         "micro": E.MICRO_RING_R + E.MICRO_RING_W / 2, "favicon": E.MICRO_RING_R + E.MICRO_RING_W / 2}
ICON_MARK = 0.58          # mark diameter / icon side: inside Android 66/108 and the maskable 40 % circle


def tight(tier):
    """viewBox tight to the seal's ink: the ring's outer edge."""
    r = INK_R[tier]
    return f"{num(E.C[0] - r)} {num(E.C[1] - r)} {num(2 * r)} {num(2 * r)}"


def master(title, markup, view):
    return svg_doc(view, title, [markup])


def icon_box():
    """App icon canvas in seal units: the micro ring fills ICON_MARK of the side. No transforms."""
    side = 2 * INK_R["micro"] / ICON_MARK
    return E.C[0] - side / 2, side


def app_icon_layers():
    x0, side = icon_box()
    view = f"{num(x0)} {num(x0)} {num(side)} {num(side)}"
    background = f'<rect x="{num(x0)}" y="{num(x0)}" width="{num(side)}" height="{num(side)}" fill="{LO}"/>'
    foreground = seal("micro", "reversed", ids=True)
    return {
        "masters/ostra_icon_app-foreground.svg": master("Ostra app icon, foreground layer", foreground, view),
        "masters/ostra_icon_app-background.svg": master("Ostra app icon, background layer", background, view),
        "masters/ostra_icon_app_1024.svg": master("Ostra app icon, unmasked square (export at 1024 px)",
                                                  background + foreground, view),
    }


def masters():
    files = {}
    for tier in ("full", "simplified", "micro"):
        files[f"masters/ostra_emblem_{tier}_colour.svg"] = master("Ostra", seal(tier, "colour", ids=True), tight(tier))
        files[f"masters/ostra_emblem_{tier}_one-black.svg"] = master("Ostra", seal(tier, BLACK, ids=True), tight(tier))
    files["masters/ostra_emblem_full_reversed-pearl.svg"] = master("Ostra", seal("full", "reversed", ids=True), tight("full"))
    files["masters/ostra_emblem_favicon_one-black.svg"] = master("Ostra", seal("favicon", BLACK, ids=True), tight("favicon"))
    files.update(app_icon_layers())
    return dict(sorted(files.items()))


def brand_json():
    """Machine-readable identity. Schema: plugins/inkset/scripts/check_svg.py load_manifest()."""
    files = {}
    for path in masters():
        entry = {"role": "master", "padding": 0}
        tier = next((t for t in TIERS if f"_{t}_" in path), None)
        if tier:
            entry["mark"] = tier
            entry["min_size"] = TIERS[tier]
        if "one-black" in path:
            entry["role"] = "one-color"
            if tier != "favicon":
                entry["optical_variant"] = {
                    "of": f"masters/ostra_emblem_{tier}_colour.svg", "max_delta": 0,
                    "reason": "one-ink collapse: pearl field and shell body removed so the ground shows; "
                              "every remaining node is identical"}
        if "reversed" in path:
            entry["role"] = "negative"
            entry["optical_variant"] = {
                "of": "masters/ostra_emblem_full_colour.svg",
                "max_delta": round(max(abs(v) for v in E.REVERSED_DELTA.values()) * 1.25, 2),
                "reason": "pearl lines on slate spread optically; lines thinned, rope gaps opened: "
                          + ", ".join(f"{k} {num(v / E.U, 3)}u" for k, v in E.REVERSED_DELTA.items())}
        if "_icon_" in path:
            entry = {"role": "master", "mark": "app-icon-" + ("background" if "background" in path else "square"),
                     "padding": 0, "min_size": 48}
            if "foreground" in path:
                entry = {"role": "icon", "mark": "app-icon-foreground", "targets": ["android", "maskable"],
                         "min_size": 48}
        if path.endswith("full_colour.svg"):
            entry["micro"] = "masters/ostra_emblem_micro_colour.svg"
        files[path] = entry
    for path in SHEET_FILES:
        files[path] = {"role": "sheet"}
    data = {
        "brand": "ostra",
        "id_prefix": "",
        "name": "Ostra",
        "spelling": "Ostra, capital O. Full line: Ostra · Ría de Vadal.",
        "version": VERSION,
        "typology": "integrated emblem with a responsive set",
        "palette": {"ink": LO, "paper": HI, "mid": MID, "accent": ACCENT, "black": BLACK},
        "palette_roles": {k: {"name": v[1], "srgb": v[0], "one_ink": v[2], "cmyk": None, "spot": None,
                              "status": "proposed: pending physical proof"} for k, v in E.TONES.items()},
        "support_colours": {"kelp": KELP, "burn": BURN},
        "language": "en",
        "type": {
            "display": {"family": "Zilla Slab", "weight": 700, "license": "SIL OFL 1.1",
                        "source": "https://github.com/google/fonts/tree/main/ofl/zillaslab",
                        "fallback": ["Rockwell", "Georgia", "serif"], "use": "seal name, crate stencils, sheet titles"},
            "reading": {"family": "Archivo", "weight": 400, "license": "SIL OFL 1.1",
                        "source": "https://github.com/google/fonts/tree/main/ofl/archivo",
                        "fallback": ["Arial Narrow", "Arial", "sans-serif"], "use": "labels, menus, invoices, manual text"},
        },
        "theme": {"page": HI, "text": LO, "muted": MID, "accent": ACCENT, "rule": LO, "header": LO, "header_text": HI},
        "outlined_text": {"name": NAME.credit(),
                          "origin_line": Outline(HERE / "outlines" / "arc-ria-de-vadal.json").credit()},
        "unit": {"u": E.U, "clear_space_ideal_u": CLEAR_IDEAL * E.ROPE_W / E.U,
                 "clear_space_min_u": CLEAR_MIN * E.ROPE_W / E.U, "measured_from": "outer edge of the rope"},
        "tiers": {name: {"min_px": px} for name, px in TIERS.items()},
        "files": files,
        "pending": ["Stamp proof on pine at 30, 40 and 60 mm", "CMYK and spot values from an approved print",
                    "Thermal printer test of the simplified tier at 25 mm"],
    }
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


SHEET_FILES = ["sheets/01-routes.svg", "sheets/02-construction.svg", "sheets/03-inventory.svg",
               "sheets/04-tiers.svg", "sheets/05-clearspace.svg", "sheets/06-colour.svg",
               "sheets/07-type.svg", "sheets/08-misuse.svg", "sheets/09-applications.svg"]


def main():
    files = masters()
    files.update({
        "sheets/01-routes.svg": sheet_routes(),
        "sheets/02-construction.svg": sheet_construction(),
        "sheets/03-inventory.svg": sheet_inventory(),
        "sheets/04-tiers.svg": sheet_tiers(),
        "sheets/05-clearspace.svg": sheet_clearspace(),
        "sheets/06-colour.svg": sheet_colour(),
        "sheets/07-type.svg": sheet_type(),
        "sheets/08-misuse.svg": sheet_misuse(),
        "sheets/09-applications.svg": sheet_applications(),
        "brand.json": brand_json(),
    })
    for name in write(HERE, files):
        print(name)


if __name__ == "__main__":
    main()
