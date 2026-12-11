"""Tessera identity: masters, sheets and brand.json from one model.

    python3 generate.py              # write masters/, sheets/, brand.json
    python3 generate.py --previews   # also render previews/*.png with headless Chrome

Standard library only. The wordmark outlines were frozen once from Alegreya Sans SC
(SIL OFL 1.1) with examples/_tools/outline_text.py; this script never reads a font.
"""
import argparse
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_tools"))
from svglib import Outline, contrast, num, svg_doc, write  # noqa: E402

VERSION = "1.0"

# =============================================================================
# MODEL. Every dimension of the mark, in u. 1u = 1 viewBox unit in the masters.
# Sheets and the manual format their numbers from these constants.
# =============================================================================
TIERS = {
    # R disc radius, T border tile depth, F field tile size, G mortar joint,
    # N tiles in the border ring, S smallest cut piece kept (share of a whole tile)
    "full":       dict(R=60, T=7.0, F=7.0, G=1.5, N=42, S=0.10),
    "simplified": dict(R=60, T=11.0, F=12.0, G=2.6, N=26, S=0.35),
    "micro":      dict(R=60, T=19.0, F=None, G=8.0, N=10, S=0.0),
}
SOCKET_DEG = -45          # the empty socket in the border ring, measured from +x, y down
LIFT = 1.15               # the lifted tile sits LIFT tile depths outside the ring
LIFT_TURN = 14            # degrees the lifted tile is turned while it is being set
ANDAMENTO = 1.0          # rows ripple out from the socket: arc centre at this x (R - T/2) along SOCKET_DEG
STAGGER = 0.5             # alternate rows shift by half a tile: running bond
SHARD_MIN = 0.18          # cut pieces smaller than this share of a whole tile are left out
NEGATIVE_GAP = 0.3        # optical delta: the reversed file opens every joint by 0.3u
JOINT_FLOOR_PX = 1.0      # a joint narrower than this on screen is antialiased into grey
PRINT_JOINT_MM = 0.2      # proposed print floor for a joint, pending a press proof
LADDER = (512, 256, 128, 96, 64, 48, 32, 24, 16)
PRECISION = 2
APP_ICON_REACH = 0.30     # farthest ink from the icon centre, share of the side (Android: 33/108 = 0.306)

PALETTE = {
    "lapis":       ("#1F3B7A", "Lapis", "Main tesserae; primary ink; text on light grounds"),
    "lapis_light": ("#2F4F97", "Azurite", "Tonal variation in the field (one tile in four)"),
    "lapis_deep":  ("#13244D", "Lapis deep", "Border ring; dark grounds"),
    "gold":        ("#C79A3B", "Smalti gold", "The tile being set; foil; never text"),
    "mortar":      ("#D7D9D4", "Lime mortar", "Light ground; mortar shows through the joints"),
    "marble":      ("#F3F4F1", "Marble", "Paper and the reversed mark"),
    "tufa":        ("#2F2D2B", "Tufa", "Text, dark grounds, one-ink black"),
}
HEX = {k: v[0] for k, v in PALETTE.items()}


def u(v):
    return f"{num(v)}u"


# =============================================================================
# Plane geometry
# =============================================================================
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def scale_v(a, k):
    return (a[0] * k, a[1] * k)


def rotate(p, deg, c=(0, 0)):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def area(poly):
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def clip(poly, a, b):
    """Keep the part of a convex or concave polygon left of the directed line a→b."""
    def side(p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if sp * sq < 0:
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def tidy(poly, eps=0.5, flat=0.02):
    """Drop points closer than eps to the previous one, and points that sit within
    `flat` of the straight line through their neighbours (clipping leaves both)."""
    pts = []
    for p in poly:
        if not pts or math.dist(p, pts[-1]) > eps:
            pts.append(p)
    if len(pts) > 1 and math.dist(pts[0], pts[-1]) <= eps:
        pts.pop()
    changed = True
    while changed and len(pts) > 3:
        changed = False
        for i in range(len(pts)):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            base = math.dist(a, c)
            if base and abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / base < flat:
                del pts[i]
                changed = True
                break
    return pts


def radial_corner(center, r, deg, offset):
    """Point on the circle (center, r) where a ray at `deg`, shifted sideways by
    `offset`, crosses it. Shifting both joints of a tile by ±G/2 keeps every joint
    exactly G wide, however the rows curve."""
    a = math.radians(deg)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    t = math.sqrt(max(r * r - offset * offset, 0))
    return add(center, add(scale_v(d, t), scale_v(n, offset)))


def path(poly):
    pts = [f"{num(x, PRECISION)} {num(y, PRECISION)}" for x, y in poly]
    return "M" + "L".join(pts) + "Z"


# =============================================================================
# The mark
# =============================================================================
def build_mark(tier, gap_delta=0.0, seated=False):
    """Return the tiles of one tier, grouped as they are laid: border, rows, lifted.
    seated=True puts the gold tile back in its socket (only used on the misuse plate)."""
    m = TIERS[tier]
    R, T, F, G, N = m["R"], m["T"], m["F"], m["G"] + gap_delta, m["N"]
    C = (0.0, 0.0)
    step = 360 / N
    socket = 0                      # the ring starts on the socket, centred on SOCKET_DEG

    border, lifted = [], None
    for i in range(N):
        a0 = SOCKET_DEG - step / 2 + i * step
        a1 = a0 + step
        tile = [radial_corner(C, R, a0, G / 2), radial_corner(C, R, a1, -G / 2),
                radial_corner(C, R - T, a1, -G / 2), radial_corner(C, R - T, a0, G / 2)]
        if i == socket and not seated:
            mid = (a0 + a1) / 2
            shift = scale_v((math.cos(math.radians(mid)), math.sin(math.radians(mid))), LIFT * T)
            c = centroid(tile)
            lifted = [rotate(add(p, shift), LIFT_TURN, add(c, shift)) for p in tile]
            continue
        border.append(tile)

    # The field inside the ring: the polygon of the border tiles' inner faces, set
    # back by one more joint. Rows are clipped against it, as a mosaicist cuts the
    # last tessera of each row against the border.
    inner = R - T - G
    field = [radial_corner(C, inner, SOCKET_DEG - step / 2 + i * step, 0) for i in range(N)]
    if F is None:                   # micro tier: the ring and the lifted tile only
        return {"border": border, "rows": [], "lifted": lifted, "field": field, "socket": socket,
                "R": R, "T": T, "F": F, "G": G, "N": N}

    rows = []
    sa = math.radians(SOCKET_DEG)
    P = (ANDAMENTO * (R - T / 2) * math.cos(sa), ANDAMENTO * (R - T / 2) * math.sin(sa))
    d_near = math.dist(P, C) - inner
    d_far = math.dist(P, C) + inner
    k = 0
    rho = max(d_near - F * 0.35, G)
    whole = F * F
    while rho < d_far:
        r0, r1 = rho, rho + F
        mid_r = (r0 + r1) / 2
        dstep = math.degrees((F + G) / mid_r)
        base = math.degrees(math.atan2(C[1] - P[1], C[0] - P[0]))
        span = 120
        count = math.ceil(span / dstep)
        # Even rows put a joint on the axis through the disc centre; odd rows put a
        # tile there. Away from the axis the joints drift, as they do on a real floor.
        start = base - (count + (STAGGER if k % 2 else 0) + F / (2 * (F + G))) * dstep
        row = []
        a = start
        while a < base + span:
            b = a + math.degrees(F / mid_r)
            tile = [radial_corner(P, r0, a, G / 2), radial_corner(P, r1, a, G / 2),
                    radial_corner(P, r1, b, -G / 2), radial_corner(P, r0, b, -G / 2)]
            for p, q in zip(field, field[1:] + field[:1]):
                tile = clip(tile, p, q)
                if not tile:
                    break
            if tile and area(tile) >= m["S"] * whole:
                row.append(tidy(tile))
            a += dstep
        if row:
            rows.append(row)
        rho += F + G
        k += 1
    return {"border": border, "rows": rows, "lifted": lifted, "field": field, "socket": socket,
            "R": R, "T": T, "F": F, "G": G, "N": N}


def ink_box(mark):
    pts = [p for t in mark["border"] for p in t] + (mark["lifted"] or [])
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def tone_of(row, i):
    """Seeded tonal variation: one field tile in four is azurite."""
    return "lapis_light" if (row * 7 + i * 3) % 4 == 0 else "lapis"


def mark_svg(mark, scheme, ids=True, place=None):
    """Markup for one mark. scheme maps 'border', 'field', 'field_alt', 'lifted' to hex.
    With ids, the border, each row and the lifted tile get stable ids, so a video or
    a script can lay the floor tile by tile. Sheets that repeat the mark omit them."""
    def gid(name):
        return f' id="tessera-{name}"' if ids else ""

    def path(poly):
        if place:
            k, tx, ty = place
            poly = [(x * k + tx, y * k + ty) for x, y in poly]
        return globals()["path"](poly)
    out = [f'<g{gid("mark")}>', f'<g{gid("border")} fill="{scheme["border"]}">']
    out += [f'<path d="{path(t)}"/>' for t in mark["border"]]
    out.append("</g>")
    for r, row in enumerate(mark["rows"]):
        out.append(f'<g{gid(f"row-{r + 1:02d}")}>')
        for i, t in enumerate(row):
            key = "field_alt" if tone_of(r, i) == "lapis_light" else "field"
            out.append(f'<path fill="{scheme[key]}" d="{path(t)}"/>')
        out.append("</g>")
    if mark["lifted"]:
        out.append(f'<path{gid("lifted")} fill="{scheme["lifted"]}" d="{path(mark["lifted"])}"/>')
    out.append("</g>")
    return "\n".join(out)


SCHEMES = {
    "positive": dict(border=HEX["lapis_deep"], field=HEX["lapis"], field_alt=HEX["lapis_light"], lifted=HEX["gold"]),
    "negative": dict(border=HEX["marble"], field=HEX["marble"], field_alt=HEX["mortar"], lifted=HEX["gold"]),
    "one-color": dict(border=HEX["tufa"], field=HEX["tufa"], field_alt=HEX["tufa"], lifted=HEX["tufa"]),
    "foil": dict(border=HEX["gold"], field=HEX["gold"], field_alt=HEX["gold"], lifted=HEX["gold"]),
    "black": dict(border="#000000", field="#000000", field_alt="#000000", lifted="#000000"),
}


def switch_px(tier):
    """Smallest ladder size (disc diameter) at which this tier's joint stays >= 1 px."""
    m = TIERS[tier]
    need = JOINT_FLOOR_PX * 2 * m["R"] / m["G"]
    return min(s for s in LADDER if s >= need)


SWITCH_PX = {tier: switch_px(tier) for tier in TIERS}


def tier_for(size_px):
    """The most detailed tier whose joint survives at this disc diameter."""
    return next(t for t in TIERS if SWITCH_PX[t] <= size_px)


def mark_file(tier, scheme, gap_delta=0.0, title="Tessera"):
    m = build_mark(tier, gap_delta)
    x, y, w, h = ink_box(m)
    box = f"{num(x)} {num(y)} {num(w)} {num(h)}"
    return svg_doc(box, title, [mark_svg(m, SCHEMES[scheme])]), m




# =============================================================================
# Name: Alegreya Sans SC Medium, outlined, respaced, one letter redrawn
# =============================================================================
NAME = Outline(HERE / "outlines" / "name.json")
DESCRIPTOR = Outline(HERE / "outlines" / "descriptor.json")
# Extra space after each pair, font units (1000/em). Inscriptions are set open;
# the R–A pair is tighter because the A's left diagonal already opens the space.
NAME_TRACK = {"TE": 50, "ES": 74, "SS": 70, "SE": 74, "ER": 72, "RA": 38}
A_TILE = 92               # the A loses its bar; one tessera of this size sits in the counter
DESC_TRACK = 80           # descriptor letter-spacing, font units; its size follows the name's measure
CAP = 642                 # measured cap height of the name, font units

import re  # noqa: E402

_TOKEN = re.compile(r"[MLHVQCZ]|-?\d*\.?\d+")
_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "Z": 0}


def shift_path(d, dx, dy=0.0, k=1.0, box=None):
    """Scale by k, then translate, an absolute path (M L H V Q C Z, implicit repeats).
    If `box` (a list [x0, y0, x1, y1]) is given, grow it to the exact ink extent."""
    out, cmd, nums = [], None, []
    pen = [0.0, 0.0]

    def grow(x, y):
        if box is not None:
            box[0], box[1] = min(box[0], x), min(box[1], y)
            box[2], box[3] = max(box[2], x), max(box[3], y)
    def flush():
        if cmd is None:
            return
        n = _ARITY[cmd]
        vals = [float(v) for v in nums]
        for i in range(0, len(vals), n or 1):
            chunk = vals[i:i + n]
            if cmd == "H":
                pen[0] = chunk[0]
                chunk = [chunk[0] * k + dx]
                grow(chunk[0], pen[1] * k + dy)
            elif cmd == "V":
                pen[1] = chunk[0]
                chunk = [chunk[0] * k + dy]
                grow(pen[0] * k + dx, chunk[0])
            else:
                if cmd == "Q" and box is not None:
                    for axis in (0, 1):
                        p0, p1, p2 = pen[axis], chunk[axis], chunk[2 + axis]
                        den = p0 - 2 * p1 + p2
                        if den:
                            tt = (p0 - p1) / den
                            if 0 < tt < 1:
                                o = 1 - axis
                                q0, q1, q2 = pen[o], chunk[o], chunk[2 + o]
                                v = (1 - tt) ** 2 * p0 + 2 * (1 - tt) * tt * p1 + tt * tt * p2
                                w = (1 - tt) ** 2 * q0 + 2 * (1 - tt) * tt * q1 + tt * tt * q2
                                xy = (v, w) if axis == 0 else (w, v)
                                grow(xy[0] * k + dx, xy[1] * k + dy)
                if chunk:
                    pen[:] = chunk[-2:]
                    grow(chunk[-2] * k + dx, chunk[-1] * k + dy)
                chunk = [v * k + (dx if j % 2 == 0 else dy) for j, v in enumerate(chunk)]
            out.append((cmd if i == 0 else "") + " ".join(num(v) for v in chunk))
        if n == 0:
            out.append("Z")
    for tok in _TOKEN.findall(d):
        if tok.isalpha():
            flush()
            cmd, nums = tok, []
        else:
            nums.append(tok)
    flush()
    return " ".join(out).replace(" Z", "Z")


def polygons(d):
    """Polygons of a path drawn only with straight segments (M L H V Z)."""
    polys, cur, cmd, nums = [], [], None, []
    def flush():
        nonlocal cur
        vals = [float(v) for v in nums]
        if cmd in "ML":
            for i in range(0, len(vals), 2):
                cur.append((vals[i], vals[i + 1]))
        elif cmd == "H":
            cur += [(v, cur[-1][1]) for v in vals]
        elif cmd == "V":
            cur += [(cur[-1][0], v) for v in vals]
        elif cmd == "Z":
            polys.append(cur)
            cur = []
    for tok in _TOKEN.findall(d):
        if tok.isalpha():
            if cmd:
                flush()
            cmd, nums = tok, []
        else:
            nums.append(tok)
    flush()
    return polys


def barless_a(d):
    """Remove the crossbar of the A: splice the counter into the outer contour.
    Returns the new outline and the centre of the old bar (where the tile sits)."""
    outer, counter = polygons(d)
    bar_bottom = [p for p in outer if -200 < p[1] < -100 and min(c[0] for c in counter) < p[0] < max(c[0] for c in counter)]
    bar_top = max(counter, key=lambda p: p[1] if abs(p[0] - sum(c[0] for c in counter) / len(counter)) < 40 else -1e9)
    i = outer.index(bar_bottom[0])
    ring = [p for p in counter if p != bar_top]
    start = ring.index(max(ring, key=lambda p: (p[1], p[0])))  # lower right corner of the counter
    ring = ring[start:] + ring[:start]
    new = outer[:i] + ring + outer[i + 1:]
    centre = (bar_top[0], (bar_top[1] + bar_bottom[0][1]) / 2)
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in new) + "Z", centre


def name_paths():
    """Glyph paths of the finished name, baseline at y = 0, ink from x = 0."""
    out, extra = [], 0.0
    text = NAME.data["text"]
    tile = None
    for i, g in enumerate(NAME.glyphs):
        if i:
            extra += NAME_TRACK.get(text[i - 1] + text[i], 60)
        d = g["d"]
        if g["char"] == "A":
            d, (cx, cy) = barless_a(d)
            h = A_TILE / 2
            sq = [rotate((cx + x, cy + y), LIFT_TURN, (cx, cy)) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]
            tile = shift_path(path(sq), extra)
        out.append((g["char"], shift_path(d, extra)))
    left = min(x for x, _ in polygons(out[0][1])[0])
    right = max(x for x, _ in polygons(out[-1][1])[0])
    return out, tile, right - left, left


def name_svg(x, y_baseline, cap_px, fill, tile_fill=None, ids=False, box=None):
    s = cap_px / CAP
    glyphs, tile, _, left = name_paths()
    dx = x - left * s
    body = "".join(f'<path d="{shift_path(d, dx, y_baseline, s, box)}"/>' for _, d in glyphs)
    tile_markup = f'<path fill="{tile_fill or fill}" d="{shift_path(tile, dx, y_baseline, s, box)}"/>'
    return f'<g{' id="tessera-name"' if ids else ''} fill="{fill}">{body}{tile_markup}</g>'



def name_width(cap_px):
    return name_paths()[2] * cap_px / CAP


def descriptor_svg(x, y_baseline, height_px, fill, ids=False, box=None):
    """Descriptor in small caps; height_px is the small-cap height."""
    s = height_px / 458
    extra, parts = 0.0, []
    for g in DESCRIPTOR.glyphs:
        if g["d"]:
            parts.append(f'<path d="{shift_path(g["d"], x - 10 * s + extra * s, y_baseline, s, box)}"/>')
        extra += DESC_TRACK
    return f'<g{' id="tessera-descriptor"' if ids else ''} fill="{fill}">{"".join(parts)}</g>'



def descriptor_width(height_px):
    return (DESCRIPTOR.advance + DESC_TRACK * (len(DESCRIPTOR.glyphs) - 1)) * height_px / 458


# =============================================================================
# Lockups. Proportions relative to the disc diameter D.
# =============================================================================
LOCKUP = dict(cap=0.25, gap=0.24, lead=0.62)   # name cap / D, gap / D, descriptor baseline below name / cap
# The descriptor is set to the measure of the name: its small-cap height is
# whatever makes "MOSAIC CONSERVATION" exactly as wide as "TESSERA".


def desc_height(cap_px):
    return name_width(cap_px) * 458 / (DESCRIPTOR.advance + DESC_TRACK * (len(DESCRIPTOR.glyphs) - 1))


def place_mark(m, x, y, d_px, scheme, ids=False):
    """Place a mark so its disc (diameter 2R) spans d_px, disc top-left at x, y.
    Coordinates are written out flat: no transform survives into the file."""
    s = d_px / (2 * m["R"])
    return mark_svg(m, SCHEMES[scheme], ids, (s, x + m["R"] * s, y + m["R"] * s)).replace(chr(10), "")


def lockup_horizontal(x, y, d_px, scheme, tier="full", ink=None, desc=True, ids=False, box=None):
    """Symbol left, name and descriptor right. Returns markup and total width.
    The text block is centred on the disc centre, not on the ink box."""
    m = build_mark(tier)
    ink = ink or (HEX["tufa"] if scheme != "negative" else HEX["marble"])
    cap = LOCKUP["cap"] * d_px
    tx = x + d_px + LOCKUP["gap"] * d_px
    dh = desc_height(cap)
    block = cap + (LOCKUP["lead"] * cap + dh if desc else 0)
    top = y + d_px / 2 - block / 2
    tile_fill = HEX["gold"] if scheme in ("positive", "negative") else ink
    parts = [place_mark(m, x, y, d_px, scheme, ids), name_svg(tx, top + cap, cap, ink, tile_fill, ids, box)]
    width = tx - x + name_width(cap)
    if desc:
        parts.append(descriptor_svg(tx, top + block, dh, ink, ids, box))
        width = max(width, tx - x + descriptor_width(dh))
    return "".join(parts), width


def lockup_stacked(cx, y, d_px, scheme, tier="full", ink=None, box=None):
    m = build_mark(tier)
    ink = ink or (HEX["tufa"] if scheme != "negative" else HEX["marble"])
    cap = LOCKUP["cap"] * d_px * 0.9
    tile_fill = HEX["gold"] if scheme in ("positive", "negative") else ink
    ny = y + d_px + 0.30 * d_px + cap
    dh = desc_height(cap)
    return "".join([
        place_mark(m, cx - d_px / 2, y, d_px, scheme, True),
        name_svg(cx - name_width(cap) / 2, ny, cap, ink, tile_fill, True, box),
        descriptor_svg(cx - descriptor_width(dh) / 2, ny + LOCKUP["lead"] * cap + dh, dh, ink, True, box),
    ]), ny + LOCKUP["lead"] * cap + dh - y


# =============================================================================
# Plates: Tessera's own sheet language. Landscape conservation plates, 1600 × 1000,
# numbered on a lapis tessera, mortar-grey cards, lapis callouts, gold only for the
# tile being set. Live text uses Alegreya / Alegreya Sans with humanist fallbacks.
# =============================================================================
from xml.sax.saxutils import escape  # noqa: E402

SERIF = "Alegreya, 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif"
SANS = "'Alegreya Sans', 'Gill Sans', 'Gill Sans MT', Calibri, sans-serif"
PW, PH, M = 1600, 1000, 56
RULE = "#BFC3BC"
PLATES = ["Routes", "Construction", "Shapes and sizes", "Space and minimums",
          "Colour", "Typography", "Misuse", "Applications"]


def t(x, y, s, size=16, fill=None, fam=SANS, weight=None, anchor=None, ls=None, italic=False):
    attrs = f'x="{num(x)}" y="{num(y)}" font-family="{fam}" font-size="{size}" fill="{fill or HEX["tufa"]}"'
    if weight:
        attrs += f' font-weight="{weight}"'
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    if ls:
        attrs += f' letter-spacing="{ls}"'
    if italic:
        attrs += ' font-style="italic"'
    return f"<text {attrs}>{escape(str(s))}</text>"


def caps(x, y, s, size=12, fill=None, anchor=None):
    return t(x, y, str(s).upper(), size, fill, SANS, 500, anchor, ls=1.6)


def rect(x, y, w, h, fill, stroke=None, sw=1, dash=None, rx=0):
    a = f'x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if rx:
        a += f' rx="{rx}"'
    return f"<rect {a}/>"


def line(x1, y1, x2, y2, stroke=RULE, sw=1, dash=None):
    a = f'd="M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}" stroke="{stroke}" stroke-width="{sw}" fill="none"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    return f"<path {a}/>"


def callout(n, x, y, tx, ty):
    """Numbered lapis tile with a leader to (tx, ty)."""
    return (line(x, y, tx, ty, HEX["lapis"], 1.2) + f'<circle cx="{num(tx)}" cy="{num(ty)}" r="3" fill="{HEX["lapis"]}"/>'
            + rect(x - 13, y - 13, 26, 26, HEX["lapis"]) + t(x, y + 5, n, 14, HEX["marble"], SANS, 600, "middle"))


def plate(n, title, lede, body):
    head = [
        rect(0, 0, PW, PH, HEX["marble"]),
        rect(M, 44, 36, 36, HEX["lapis"]), t(M + 18, 68, f"{n:02d}", 15, HEX["marble"], SANS, 600, "middle"),
        caps(M + 52, 67, "Tessera  ·  Identity standards", 13),
        caps(PW - M, 67, f"Plate {n:02d} of {len(PLATES):02d}  ·  {PLATES[n - 1]}", 13, anchor="end"),
        line(M, 100, PW - M, 100),
        t(M - 2, 160, title, 44, HEX["tufa"], SERIF),
        t(M, 196, lede, 18, HEX["tufa"], SANS),
        line(M, 928, PW - M, 928),
        t(M, 958, "Every number on this plate is printed from the model in generate.py.", 13),
        t(PW - M, 958, f"Tessera identity v{VERSION}  ·  fictional studio  ·  December 2026", 13, anchor="end"),
    ]
    g = ['<g id="tessera-annotations">'] + head + ["</g>"] + body
    return svg_doc(f"0 0 {PW} {PH}", f"Tessera plate {n:02d}: {PLATES[n - 1]}", g)


# ---- Plate 01: routes --------------------------------------------------------
def route_grid(x, y, s, ink):
    """Control: the obvious answer, a 3 × 3 grid with one square missing."""
    out, k = [], s / 3
    for i in range(3):
        for j in range(3):
            if (i, j) != (2, 0):
                out.append(rect(x + i * k + 4, y + j * k + 4, k - 8, k - 8, ink))
    return "".join(out)


def route_line(x, y, s, ink):
    """Route B: a single row of tesserae on an S-curve."""
    out, n = [], 11
    for i in range(n):
        u0 = i / (n - 1)
        cx = x + u0 * s
        cy = y + s / 2 + math.sin(u0 * math.pi * 2) * s * 0.18
        ang = math.degrees(math.atan(math.cos(u0 * math.pi * 2) * 0.36 * math.pi))
        k = s / n * 0.78
        sq = [rotate((cx + a, cy + b), ang, (cx, cy)) for a, b in ((-k / 2, -k / 2), (k / 2, -k / 2), (k / 2, k / 2), (-k / 2, k / 2))]
        out.append(f'<path fill="{ink}" d="{path(sq)}"/>')
    return "".join(out)


def route_t(x, y, s, ink):
    """Route C: a T monogram laid in tesserae."""
    out, k, g = [], s / 7, s / 7 * 0.16
    for i in range(7):
        out.append(rect(x + i * k + g, y + g, k - 2 * g, k - 2 * g, ink))
    for j in range(1, 7):
        out.append(rect(x + 3 * k + g, y + j * k + g, k - 2 * g, k - 2 * g, ink))
    return "".join(out)


def plate_routes():
    body = []
    cards = [
        ("Control: the obvious answer", "A 3 × 3 grid with a gap. Any tiling firm, any app.", None),
        ("A  ·  Andamento disc", "Rows ripple from the empty socket; one gold tile is being set.", "chosen"),
        ("B  ·  A row on a curve", "Says 'mosaic' but not 'restoration'. Wide, weak as an avatar.", None),
        ("C  ·  T in tesserae", "Pixel art: reads as a game icon, not a floor.", None),
    ]
    w = (PW - 2 * M - 3 * 24) / 4
    for i, (head, verdict, chosen) in enumerate(cards):
        x = M + i * (w + 24)
        body.append(rect(x, 240, w, 440, HEX["mortar"]))
        if chosen:
            body.append(rect(x, 240, w, 6, HEX["gold"]))
        cx, cy, s = x + w / 2, 460, 250
        if i == 0:
            body.append(route_grid(cx - s / 2, cy - s / 2, s, "#111111"))
        elif i == 1:
            body.append(place_mark(build_mark("full"), cx - s / 2, cy - s / 2, s, "black"))
        elif i == 2:
            body.append(route_line(cx - s / 2 - 10, cy - s / 2, s + 20, "#111111"))
        else:
            body.append(route_t(cx - s / 2, cy - s / 2, s, "#111111"))
        body.append(t(x, 716, head, 21, HEX["tufa"], SERIF))
        body.append(lines(x, 744, verdict, 44, 15))
        body.append(caps(x, 800, "Selected" if chosen else ("Control" if i == 0 else "Set aside"), 12,
                         HEX["lapis"] if chosen else HEX["tufa"]))
    body.append(t(M, 850, "Written before sketching: “A grid of squares with one missing.” Every route had to differ from it in structure, not finish.", 17, fam=SERIF, italic=True))
    body.append(t(M, 880, "All four are drawn in one black at the same visible height. Route A was the only one where the missing tile tells the studio's job.", 15))
    return plate(1, "Four drawings, one question", "Which shape could only belong to a studio that fills losses in old floors?", body)


# ---- Plate 05: colour -------------------------------------------------------------
GROUNDS = [
    ("Marble or white", HEX["marble"], "positive", "full colour"),
    ("Lime mortar", HEX["mortar"], "positive", "full colour"),
    ("Mid grey, stone, photo", "#8E8B86", "one-color-marble", "marble, one colour"),
    ("Lapis", HEX["lapis"], "negative", "reversed: marble + gold"),
    ("Tufa or black", HEX["tufa"], "negative", "reversed: marble + gold"),
    ("Gold foil", HEX["gold"], "one-color-lapis", "lapis deep, one colour"),
]
SCHEMES["one-color-marble"] = dict(border=HEX["marble"], field=HEX["marble"], field_alt=HEX["marble"], lifted=HEX["marble"])
SCHEMES["one-color-lapis"] = dict(border=HEX["lapis_deep"], field=HEX["lapis_deep"], field_alt=HEX["lapis_deep"], lifted=HEX["lapis_deep"])


def plate_colour():
    body = []
    x = M
    for key, (hx, name, role) in PALETTE.items():
        body.append(rect(x, 240, 150, 120, hx, "#00000022" if key == "marble" else None))
        body.append(t(x, 386, name, 17, fam=SERIF))
        body.append(t(x, 406, hx, 13))
        body.append(t(x, 424, f"{contrast(hx, HEX['marble']):.1f}:1 on marble", 12))
        x += 150 + (PW - 2 * M - 7 * 150) / 6
    body.append(caps(M, 470, "Value matrix: which file goes on which ground", 12))
    w = (PW - 2 * M - 5 * 16) / 6
    for i, (g, hx, scheme, label) in enumerate(GROUNDS):
        gx = M + i * (w + 16)
        body.append(rect(gx, 486, w, 200, hx, "#00000022" if hx == HEX["marble"] else None))
        gap = NEGATIVE_GAP if scheme == "negative" else 0
        body.append(place_mark(build_mark("full", gap), gx + w / 2 - 70, 516, 140, scheme))
        body.append(t(gx, 712, g, 15, weight=600))
        body.append(t(gx, 732, label, 13))
    body.append(caps(M, 790, "One-ink collapse", 12))
    rows = [("Lapis, azurite, lapis deep", "the ink"), ("Gold tile", "the ink: its shape carries it"), ("Mortar joints", "holes: the ground shows")]
    for i, (a, b) in enumerate(rows):
        body.append(t(M, 820 + i * 26, a, 15, weight=600))
        body.append(t(M + 280, 820 + i * 26, f"→ {b}", 15))
    body.append(t(820, 820, f"Reversed files open every joint by {u(NEGATIVE_GAP)}: light glass on a dark ground", 15))
    body.append(t(820, 842, "spreads and closes the mortar lines. Gold is never used for text", 15))
    body.append(t(820, 864, f"({contrast(HEX['gold'], HEX['marble']):.1f}:1 on marble); body text is tufa or lapis.", 15))
    return plate(5, "Colour from the material", "Lapis and azurite glass, smalti gold, lime mortar and tufa: the palette of the floors the studio treats.", body)


# ---- Plate 06: typography ---------------------------------------------------------
def raw_name(x, y, cap_px, fill):
    s = cap_px / CAP
    paths = "".join(f'<path d="{g["d"]}"/>' for g in NAME.glyphs)
    return f'<g transform="translate({num(x - 19 * s)} {num(y)}) scale({num(s, 5)})" fill="{fill}">{paths}</g>'


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def lines(x, y, text, width, size=15, lead=21, **kw):
    return "".join(t(x, y + i * lead, ln, size, **kw) for i, ln in enumerate(wrap(text, width)))


# ---- Plate 02: construction --------------------------------------------------
def plate_construction():
    m = build_mark("full")
    f = TIERS["full"]
    D, x0, y0 = 580, M + 50, 280
    s = D / (2 * m["R"])
    cx, cy = x0 + D / 2, y0 + D / 2
    sa = math.radians(SOCKET_DEG)
    P = (ANDAMENTO * (m["R"] - m["T"] / 2) * math.cos(sa), ANDAMENTO * (m["R"] - m["T"] / 2) * math.sin(sa))
    body = [place_mark(m, x0, y0, D, "positive", ids=True)]
    g = [f'<defs><clipPath id="tessera-disc-clip"><circle r="{m["R"] + 14}"/></clipPath></defs>',
         f'<g id="tessera-guides" transform="translate({num(cx)} {num(cy)}) scale({num(s, 5)})" fill="none" stroke="{HEX["gold"]}" stroke-width="{num(1.2 / s, 4)}">',
         f'<circle r="{m["R"]}"/><circle r="{m["R"] - m["T"]}" stroke-dasharray="{num(4 / s)} {num(3 / s)}"/>',
         f'<path d="{path(m["field"])}" stroke="{HEX["tufa"]}" stroke-dasharray="{num(2 / s)} {num(3 / s)}"/>',
         '<g clip-path="url(#tessera-disc-clip)">']
    for k in (2, 5, 8, 11):
        r = k * (f["F"] + f["G"])
        g.append(f'<circle cx="{num(P[0])}" cy="{num(P[1])}" r="{num(r)}" stroke-dasharray="{num(5 / s)} {num(4 / s)}"/>')
    ex, ey = math.cos(sa) * (m["R"] + 12), math.sin(sa) * (m["R"] + 12)
    g.append(f'<path d="M{num(-ex)} {num(-ey)}L{num(ex)} {num(ey)}" stroke="{HEX["tufa"]}"/></g>')
    g.append(f'<circle cx="{num(P[0])}" cy="{num(P[1])}" r="{num(4 / s)}" fill="{HEX["gold"]}" stroke="none"/>')
    g.append("</g>")
    body += g
    px, py = cx + P[0] * s, cy + P[1] * s
    lc = centroid(m["lifted"])
    lx, ly = cx + lc[0] * s, cy + lc[1] * s
    a1 = math.radians(205)
    body.append(callout(1, x0 - 24, y0 + 60, cx + m["R"] * s * math.cos(a1), cy + m["R"] * s * math.sin(a1) - 2))
    a2 = math.radians(150)
    body.append(callout(2, x0 - 24, y0 + D - 60, cx + (m["R"] - m["T"] - m["G"]) * s * math.cos(a2), cy + (m["R"] - m["T"] - m["G"]) * s * math.sin(a2)))
    body.append(callout(3, px - 190, y0 - 34, px, py))
    body.append(callout(4, lx + 70, ly - 30, lx + 8, ly - 4))

    notes = [
        ("Disc and ring", f"Radius R = {u(f['R'])}. The ring is {f['N']} tiles, {u(f['T'])} deep, cut on rays from the centre."),
        ("The field", f"Bounded by the ring's inner faces less one joint. Tiles of {u(f['F'])}; cut pieces under {int(f['S'] * 100)}% of a tile are left out."),
        ("Andamento", f"Rows are arcs around the empty socket at {SOCKET_DEG}°, pitch {u(f['F'] + f['G'])}. Alternate rows shift by half a tile."),
        ("The tile being set", f"Lifted {num(LIFT)} tile depths out of its socket and turned {LIFT_TURN}°. Smalti gold, the only warm colour."),
    ]
    tx, ty = 800, 290
    for i, (h, d) in enumerate(notes, 1):
        body.append(rect(tx, ty - 19, 26, 26, HEX["lapis"]) + t(tx + 13, ty, i, 14, HEX["marble"], SANS, 600, "middle"))
        body.append(t(tx + 42, ty, h, 21, fam=SERIF))
        body.append(lines(tx + 42, ty + 26, d, 70, 15))
        ty += 82

    # 8x detail of three joints in the field
    vx, vy, vw = 18.0, 8.0, 18.0
    dx, dy, dw = 800, 640, 240
    body.append(caps(dx, dy - 14, f"Detail at {num(dw / vw / s, 1)}× plate scale, {num(dw / vw, 1)}× the master", 12))
    body.append(rect(dx - 1, dy - 1, dw + 2, dw + 2, "none", HEX["tufa"]))
    body.append(f'<svg x="{dx}" y="{dy}" width="{dw}" height="{dw}" viewBox="{num(vx)} {num(vy)} {num(vw)} {num(vw)}">'
                f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vw}" fill="{HEX["mortar"]}"/>{mark_svg(m, SCHEMES["positive"], ids=False)}</svg>')
    body.append(t(dx + dw + 24, dy + 24, f"Joint G = {u(f['G'])}", 18, weight=600))
    body.append(lines(dx + dw + 24, dy + 52, f"Constant across every row, however tight the curve: both sides of a joint are rays shifted by ±{u(f['G'] / 2)}.", 40, 15))
    body.append(lines(dx + dw + 24, dy + 160, "The grid is for audits and large-format rebuilds. Everyone else uses the master files.", 40, 15, fam=SERIF, italic=True))
    return plate(2, "Construction", f"One model draws every tile: {sum(map(len, m['rows'])) + len(m['border']) + 1} pieces in the full tier, no hand-placed shape.", body)


# ---- Plate 03: shapes, tiers and the reduction ladder -----------------------------
INVENTORY = [
    ("Disc silhouette", "Reads as one round object at 16 px", "silhouette", "micro"),
    ("Border ring", "Frames the floor; the socket is cut from it", "primary", "micro"),
    ("Empty socket", "The loss: the studio's subject", "counter", "micro"),
    ("Lifted gold tile", "The act of restoration", "primary", "micro"),
    ("Field rows", "Andamento: rows that follow the work", "secondary", "simplified"),
    ("Tonal variation", "Hand-laid glass, never two tiles alike", "texture", "full"),
]


def tier_range(tier):
    order = list(TIERS)
    i = order.index(tier)
    hi = SWITCH_PX[order[i - 1]] - 1 if i else None
    return f"{SWITCH_PX[tier]}–{hi} px" if hi else f"{SWITCH_PX[tier]} px and up"


def plate_tiers():
    body = []
    cols = [("Shape family", 0), ("Job", 200), ("Level", 580), ("Smallest tier", 720)]
    x0, y0 = M, 250
    for h, dx in cols:
        body.append(caps(x0 + dx, y0, h, 12))
    body.append(line(x0, y0 + 10, x0 + 880, y0 + 10, HEX["tufa"]))
    for i, row in enumerate(INVENTORY):
        y = y0 + 38 + i * 30
        for (h, dx), val in zip(cols, row):
            body.append(t(x0 + dx, y, val, 15))
        body.append(line(x0, y + 10, x0 + 880, y + 10))
    tx = 1000
    for i, tier in enumerate(TIERS):
        m = build_mark(tier)
        x = tx + i * 185
        body.append(place_mark(m, x, 240, 150, "positive"))
        body.append(t(x, 424, tier.capitalize(), 19, fam=SERIF))
        n = len(m["border"]) + sum(map(len, m["rows"])) + 1
        body.append(t(x, 446, f"{n} pieces  ·  joint {u(TIERS[tier]['G'])}", 13))
        body.append(caps(x, 468, tier_range(tier), 12, HEX["lapis"]))
    sizes = [s for s in LADDER if s <= 96]
    ly = 540
    body.append(caps(M, ly - 18, f"Reduction ladder: disc diameter, drawn 1:1 at 100%. Joint in px under each. Gold frame: the tier to use (joint ≥ {num(JOINT_FLOOR_PX)} px).", 12))
    for r, tier in enumerate(TIERS):
        y = ly + r * 124
        body.append(t(M, y + 56, tier.capitalize(), 17, fam=SERIF))
        m = build_mark(tier)
        x = M + 150
        for sz in sizes:
            top = y + 48 - sz / 2
            body.append(place_mark(m, x, top, sz, "positive"))
            if tier_for(sz) == tier:
                body.append(rect(x - 6, top - 8, sz + 16, sz + 14, "none", HEX["gold"], 2))
            gap_px = TIERS[tier]["G"] * sz / (2 * m["R"])
            body.append(t(x, y + 116, f"{sz} px · {num(gap_px, 1)}", 12, HEX["tufa"] if gap_px >= JOINT_FLOOR_PX else "#8A8784"))
            x += max(sz, 70) + 70
    body.append(lines(1210, 700, "Switch sizes are not chosen by eye: generate.py picks the smallest ladder step where the tier's joint is still a whole pixel.", 34, 16, 23, fam=SERIF, italic=True))
    return plate(3, "Shapes, tiers and the ladder", "The mark sheds detail in a fixed order as it shrinks: texture first, then the field, never the socket.", body)


# ---- Plate 04: clear space and minimums ------------------------------------------
CLEAR = dict(ideal=0.25, minimum=0.125)   # × disc diameter, from the ink
DESC_FLOOR = dict(px=6.0, mm=1.2)         # smallest legible small-cap height of the descriptor


def min_sizes():
    out = []
    for tier in TIERS:
        m = TIERS[tier]
        mm = max(math.ceil(PRINT_JOINT_MM * 2 * m["R"] / m["G"]), 5)
        out.append((f"Symbol, {tier}", SWITCH_PX[tier], mm))
    ratio = LOCKUP["cap"] * desc_height(100) / 100      # descriptor height per unit of D
    px = min(s for s in LADDER if s >= DESC_FLOOR["px"] / ratio)
    out.append(("Horizontal lockup", px, math.ceil(DESC_FLOOR["mm"] / ratio)))
    return out


def plate_space():
    body = []
    m = build_mark("full")
    D = 280
    x, y = M + 120, 320
    X, Xm = D * CLEAR["ideal"], D * CLEAR["minimum"]
    ix, iy, iw, ih = ink_box(m)
    s = D / (2 * m["R"])
    ink = (x + (ix + m["R"]) * s, y + (iy + m["R"]) * s, iw * s, ih * s)
    body.append(rect(ink[0] - X, ink[1] - X, ink[2] + 2 * X, ink[3] + 2 * X, "none", HEX["lapis"], 1.4, "6 5"))
    body.append(rect(ink[0] - Xm, ink[1] - Xm, ink[2] + 2 * Xm, ink[3] + 2 * Xm, "none", HEX["gold"], 1.4))
    body.append(place_mark(m, x, y, D, "positive"))
    ly = ink[1] + ink[3] + X + 40
    body.append(line(ink[0] - X, ly, ink[0] - X + 28, ly, HEX["lapis"], 2, "6 5"))
    body.append(t(ink[0] - X + 40, ly + 5, f"Ideal: X = D/4 = {u(2 * m['R'] * CLEAR['ideal'])}", 15, weight=600))
    body.append(line(ink[0] - X, ly + 28, ink[0] - X + 28, ly + 28, HEX["gold"], 2))
    body.append(t(ink[0] - X + 40, ly + 33, f"Minimum: D/8 = {u(2 * m['R'] * CLEAR['minimum'])}, about two ring tiles", 15))
    body.append(t(ink[0] - X, ly + 64, "Measured from the ink, including the lifted tile.", 15))
    lx, lyy, d = 840, 300, 150
    mk, w = lockup_horizontal(lx, lyy, d, "positive")
    Xl = d * CLEAR["ideal"]
    lift_top = lyy + (iy + m["R"]) * d / (2 * m["R"])
    body.append(rect(lx - Xl, lift_top - Xl, w + 2 * Xl, d + (lyy - lift_top) + 2 * Xl, "none", HEX["lapis"], 1.4, "6 5"))
    body.append(mk)
    body.append(t(lx - Xl, lyy + d + Xl + 36, "The lockup takes X from its own disc. Users never rebuild it; use the files.", 15))
    ty = 640
    cols = (("File", 0), ("Screen", 250), ("Print", 400), ("Measured as", 520))
    for h, dx in cols:
        body.append(caps(lx - Xl + dx, ty, h, 12))
    body.append(line(lx - Xl, ty + 10, PW - M, ty + 10, HEX["tufa"]))
    for i, (name, px, mm) in enumerate(min_sizes()):
        yy = ty + 40 + i * 32
        body += [t(lx - Xl, yy, name, 15), t(lx - Xl + 250, yy, f"{px} px", 15), t(lx - Xl + 400, yy, f"{mm} mm*", 15),
                 t(lx - Xl + 520, yy, "disc diameter", 15), line(lx - Xl, yy + 11, PW - M, yy + 11)]
    body.append(lines(lx - Xl, ty + 196, f"* Proposed: symbols keep a {num(PRINT_JOINT_MM)} mm joint (5 mm floor); the lockup keeps a {num(DESC_FLOOR['mm'])} mm descriptor ({num(DESC_FLOOR['px'])} px on screen). Confirm with a press proof.", 90, 13, 19))
    return plate(4, "Space and minimums", "One unit taken from the mark itself: the disc diameter D. It can be measured on any reproduction.", body)


# ---- Plate 06: typography ---------------------------------------------------------
def plate_type():
    body = []
    cap = 64
    src = NAME.data["source"]
    steps = [("1  ·  Set", f"{src['family']} Medium {src['version'].split(';')[0].replace('Version ', 'v')}, SIL OFL 1.1, the font's own spacing."),
             ("2  ·  Spaced", "Open inscriptional spacing. Pair values, font units: " + "  ".join(f"{k} +{v}" for k, v in NAME_TRACK.items())),
             ("3  ·  Redrawn", f"The A drops its bar; one {A_TILE}-unit tessera sits in the counter, turned {LIFT_TURN}° like the tile being set.")]
    for i, (h, d) in enumerate(steps):
        y = 250 + i * 200
        body.append(caps(M, y, h, 12, HEX["lapis"]))
        base = y + 30 + cap
        if i == 0:
            body.append(raw_name(M, base, cap, HEX["tufa"]))
        elif i == 1:
            _, _, _, left = name_paths()
            extra, parts = 0.0, []
            for j, g in enumerate(NAME.glyphs):
                if j:
                    extra += NAME_TRACK.get(NAME.data["text"][j - 1] + NAME.data["text"][j], 60)
                parts.append(f'<path d="{shift_path(g["d"], extra)}"/>')
            s = cap / CAP
            body.append(f'<g transform="translate({num(M - left * s)} {num(base)}) scale({num(s, 5)})" fill="{HEX["tufa"]}">{"".join(parts)}</g>')
        else:
            body.append(name_svg(M, base, cap, HEX["tufa"], HEX["gold"]))
        body.append(lines(M, base + 34, d, 80, 15))
    body.append(line(860, 240, 860, 900))
    body.append(caps(900, 250, "Reading type: Alegreya and Alegreya Sans, SIL OFL 1.1", 12))
    samples = [("Report title", "Condition survey of the Orpheus floor", 32, SERIF, None),
               ("Section", "Losses, lifted tesserae and old repairs", 22, SERIF, "italic"),
               ("Body", "Tesserae in the north-east quadrant have lost their bedding mortar.", 16, SERIF, None),
               ("Caption", "Fig. 4  ·  Raking light, 1:5", 13, SANS, None),
               ("Label", "SITE HOARDING  ·  WORKS IN PROGRESS", 13, SANS, "caps")]
    y = 290
    for role, text, size, fam, style in samples:
        body.append(caps(900, y, role, 11, HEX["lapis"]))
        body.append(t(900, y + size + 10, text, size, fam=fam, italic=style == "italic", ls=1.4 if style == "caps" else None))
        y += size + 62
    body.append(t(900, 860, "Fallbacks: Palatino Linotype or Palatino for Alegreya; Gill Sans or Calibri for Alegreya Sans.", 13))
    body.append(t(900, 882, "Glyph check: Íñigo, pingüino, Ελληνικά, 1:5, 0.2 mm, 1–3%.", 13))
    return plate(6, "Typography", "The name is set, then spaced, then one letter is redrawn. Reports are set in the same family.", body)


# ---- Plate 07: misuse --------------------------------------------------------------
def plate_misuse():
    m = build_mark("full")
    ms = build_mark("simplified")
    mm = build_mark("micro")
    mn = build_mark("full", NEGATIVE_GAP)
    d = 92
    pos = place_mark(m, 0, 0, d, "positive")
    neg_on = lambda ground: f'<rect x="-6" y="-6" width="104" height="104" fill="{ground}"/>' + place_mark(mn, 0, 0, d, "negative")
    fake = (f'<rect x="-6" y="-6" width="104" height="104" fill="{HEX["lapis_deep"]}"/>'
            f'<circle cx="46" cy="46" r="46" fill="{HEX["lapis"]}"/>'
            + place_mark(m, 0, 0, d, "positive").replace("<path ", f'<path stroke="{HEX["marble"]}" stroke-width="1.6" '))
    cells = [
        ("Stretched", f'<g transform="scale(1.32 0.82) translate(-6 18)">{pos}</g>', pos, "Scale proportionally, from a corner."),
        ("Socket filled in", place_mark(build_mark("full", seated=True), 0, 0, d, "positive"), pos, "The gold tile stays lifted: it is the studio's job."),
        ("Full tier at 24 px", place_mark(m, 34, 34, 24, "positive"), place_mark(mm, 34, 34, 24, "positive"), f"Below {SWITCH_PX['simplified']} px use the micro file."),
        ("Rotated", f'<g transform="rotate(130 46 46)">{pos}</g>', pos, "The socket always sits up and to the right."),
        ("Gold field", place_mark(m, 0, 0, d, "foil"), pos, "Gold is one tile, or foil for the whole mark."),
        ("Joints faked with white lines", fake, neg_on(HEX["lapis_deep"]), "Joints are holes. On dark grounds use the reversed file."),
        ("Inside a container", f'<circle cx="46" cy="46" r="56" fill="{HEX["lapis"]}"/>{place_mark(mn, 8, 8, 76, "negative")}', pos, "The disc is already the shape."),
        ("Drop shadow", f'<g opacity="0.35" transform="translate(6 7)">{place_mark(m, 0, 0, d, "one-color")}</g>{pos}', pos, "Flat, always."),
        ("Lockup rebuilt", place_mark(ms, 0, 30, 40, "positive") + t(48, 58, "Tessera", 19, HEX["tufa"], "Georgia, serif"),
         place_mark(ms, 0, 30, 40, "positive") + name_svg(50, 56, 10, HEX["tufa"], HEX["gold"]), "Use the lockup file; never reset the name."),
        ("Positive on lapis", f'<rect x="-6" y="-6" width="104" height="104" fill="{HEX["lapis"]}"/>' + pos, neg_on(HEX["lapis"]), "Lapis grounds take the reversed file."),
    ]
    body = []
    cw = (PW - 2 * M - 24) / 2
    for i, (title, bad, good, fix) in enumerate(cells):
        col, row = i % 2, i // 2
        x, y = M + col * (cw + 24), 236 + row * 136
        body.append(rect(x, y, cw, 120, HEX["mortar"]))
        bx, gx = x + 20, x + 160
        body.append(f'<g transform="translate({num(bx)} {num(y + 14)})">{bad}</g>')
        body.append(f'<g transform="translate({num(gx)} {num(y + 14)})">{good}</g>')
        body.append(rect(x, y, 26, 26, HEX["tufa"]) + f'<path d="M{num(x + 8)} {num(y + 8)}l10 10m0 -10l-10 10" stroke="{HEX["marble"]}" stroke-width="2"/>')
        body.append(rect(gx - 20, y, 26, 26, HEX["lapis"]) + f'<path d="M{num(gx - 13)} {num(y + 13)}l4 5l8 -10" stroke="{HEX["marble"]}" stroke-width="2" fill="none"/>')
        body.append(t(x + 300, y + 48, f"{i + 1:02d}  {title}", 19, fam=SERIF))
        body.append(t(x + 300, y + 74, fix, 15))
    return plate(7, "Ten plausible mistakes", "Left: the mistake. Right: the fix, drawn from the real file.", body)


# ---- Plate 08: applications ---------------------------------------------------------
def plate_applications():
    body = []
    mn = build_mark("full", NEGATIVE_GAP)
    hx, hy, hw, hh = M, 236, 700, 350
    body.append(rect(hx, hy, hw, hh, HEX["lapis_deep"]))
    body.append(place_mark(mn, hx + 50, hy + 50, 250, "negative"))
    body.append(t(hx + 340, hy + 120, "Conservation", 40, HEX["marble"], SERIF))
    body.append(t(hx + 340, hy + 166, "in progress", 40, HEX["marble"], SERIF, italic=True))
    body.append(t(hx + 340, hy + 214, "The Orpheus floor is being lifted,", 17, HEX["marble"]))
    body.append(t(hx + 340, hy + 238, "cleaned and relaid in its own room.", 17, HEX["marble"]))
    body.append(name_svg(hx + 340, hy + 304, 22, HEX["marble"], HEX["gold"]))
    body.append(caps(hx, hy + hh + 26, "Site hoarding · 2400 × 1200 mm · full tier, reversed", 12))
    cx, cy, cw, ch = 800, 236, 247, 350
    body.append(rect(cx, cy, cw, ch, HEX["marble"], "#00000026"))
    body.append(rect(cx, cy, cw, 8, HEX["lapis"]))
    body.append(place_mark(build_mark("simplified"), cx + 22, cy + 34, 64, "positive"))
    body.append(t(cx + 22, cy + 170, "Condition survey", 22, HEX["tufa"], SERIF))
    body.append(t(cx + 22, cy + 196, "The Orpheus floor", 17, HEX["tufa"], SERIF, italic=True))
    body.append(t(cx + 22, cy + 222, "Villa at Los Arcos, room 4", 13))
    body.append(t(cx + 22, cy + 320, "Report TS-26-041  ·  December 2026", 11))
    body.append(caps(cx, cy + ch + 26, "Report cover · A4", 12))
    bx, by = 1090, 236
    body.append(rect(bx, by, 220, 140, HEX["lapis_deep"]))
    body.append(place_mark(build_mark("simplified"), bx + 70, by + 30, 80, "foil"))
    body.append(rect(bx + 234, by, 220, 140, HEX["marble"], "#00000026"))
    body.append(name_svg(bx + 250, by + 40, 14, HEX["tufa"], HEX["gold"]))
    body.append(t(bx + 250, by + 82, "Lucía Ferrán", 15, fam=SERIF))
    body.append(t(bx + 250, by + 100, "Mosaic conservator", 12))
    body.append(t(bx + 250, by + 124, "studio@tessera.example", 12))
    body.append(caps(bx, by + 166, "Card · 85 × 55 mm · gold foil, one spot", 12))
    # avatars: circle crop, ink inside the inscribed circle
    ax, ay = 1090, 450
    for i, sz in enumerate((136, 48, 32, 25)):
        tier = tier_for(sz * 0.66)
        x = ax + (0 if i == 0 else 160 + (i - 1) * 74)
        cyy = ay + 68
        body.append(f'<circle cx="{num(x + sz / 2)}" cy="{num(cyy)}" r="{num(sz / 2)}" fill="{HEX["lapis_deep"]}"/>')
        body.append(place_mark(build_mark(tier, NEGATIVE_GAP), x + sz * 0.15, cyy - sz * 0.33, sz * 0.66, "negative"))
        if i:
            body.append(t(x, ay + 160, f"{sz} px", 12))
    body.append(caps(ax, ay + 186, f"Avatar · tier chosen by the ladder · smallest {math.ceil(SWITCH_PX['micro'] / 0.66)} px", 12))
    # second row: site tag (one colour), browser tab, e-mail signature
    ry = 680
    body.append(rect(M, ry, 260, 150, "#FFFFFF", "#00000026"))
    body.append(f'<circle cx="{M + 236}" cy="{ry + 24}" r="7" fill="none" stroke="{HEX["tufa"]}" stroke-width="1.5"/>')
    body.append(place_mark(build_mark("simplified"), M + 18, ry + 18, 60, "one-color"))
    body.append(t(M + 92, ry + 44, "OBJECT TAG", 12, ls=1.6, weight=500))
    body.append(t(M + 92, ry + 66, "Panel 3 · tessera bag 14", 13))
    body.append(t(M + 18, ry + 116, "Lifted 11.12.2026  ·  north-east quadrant", 13))
    body.append(caps(M, ry + 176, "Tyvek tag · one colour", 12))
    tx = M + 300
    body.append(rect(tx, ry, 420, 150, HEX["mortar"]))
    body.append(rect(tx + 14, ry + 16, 220, 34, HEX["marble"], rx=6))
    body.append(place_mark(build_mark("micro"), tx + 26, ry + 25, 16, "positive"))
    body.append(t(tx + 52, ry + 38, "Tessera · Projects", 13))
    body.append(rect(tx + 14, ry + 50, 392, 86, HEX["marble"]))
    body.append(t(tx + 30, ry + 92, "Favicon: micro file at 16 px (joint 1.1 px).", 14))
    body.append(caps(tx, ry + 176, "Browser tab · micro tier", 12))
    ex = tx + 460
    body.append(rect(ex, ry, PW - M - ex, 150, "#FFFFFF", "#00000026"))
    body.append(t(ex + 20, ry + 40, "Lucía Ferrán", 15, fam=SERIF))
    body.append(t(ex + 20, ry + 60, "Mosaic conservator, Tessera", 13))
    mk, _ = lockup_horizontal(ex + 20, ry + 80, 48, "positive", "simplified", desc=False)
    body.append(mk)
    body.append(caps(ex, ry + 176, "E-mail signature · lockup without descriptor", 12))
    return plate(8, "Applications", "Places the mark has to work: a building site, a report, a hand, a feed, a tag and a tab.", body)


# =============================================================================
# Output
# =============================================================================
def mark_box(m, x, y, d_px):
    """Exact ink box of a placed mark, as [x0, y0, x1, y1]."""
    s = d_px / (2 * m["R"])
    ix, iy, iw, ih = ink_box(m)
    ox, oy = x + m["R"] * s, y + m["R"] * s
    return [ox + ix * s, oy + iy * s, ox + (ix + iw) * s, oy + (iy + ih) * s]


def boxed(box, title, body):
    x0, y0, x1, y1 = box
    return svg_doc(f"{num(x0)} {num(y0)} {num(x1 - x0)} {num(y1 - y0)}", title, body)


def masters():
    files = {}
    for tier in TIERS:
        for scheme, colour, gap in (("positive", "lapis", 0), ("negative", "marble", NEGATIVE_GAP),
                                    ("one-color", "tufa", 0), ("foil", "gold", 0)):
            if tier == "micro" and scheme == "foil":
                continue
            variant = tier if scheme == "positive" else f"{tier}-{scheme}"
            doc, _ = mark_file(tier, scheme, gap)
            files[f"masters/tessera_symbol_{variant}_{colour}.svg"] = doc
    m = build_mark("full")
    for scheme, colour in (("positive", "lapis"), ("negative", "marble"), ("one-color", "tufa")):
        box = mark_box(build_mark("full", NEGATIVE_GAP if scheme == "negative" else 0), 0, 0, 240)
        markup, _ = lockup_horizontal(0, 0, 240, scheme, ids=True, box=box)
        if scheme == "negative":
            markup = markup.replace(mark_svg(m, SCHEMES["negative"], True, (2, 120, 120)).replace(chr(10), ""),
                                    place_mark(build_mark("full", NEGATIVE_GAP), 0, 0, 240, "negative", True))
        variant = "horizontal" if scheme == "positive" else f"horizontal-{scheme}"
        files[f"masters/tessera_lockup_{variant}_{colour}.svg"] = boxed(box, "Tessera, mosaic conservation", [markup])
    box = mark_box(m, 300 - 120, 0, 240)
    markup, _ = lockup_stacked(300, 0, 240, "positive", box=box)
    files["masters/tessera_lockup_stacked_lapis.svg"] = boxed(box, "Tessera, mosaic conservation", [markup])
    box = [1e9, 1e9, -1e9, -1e9]
    markup = name_svg(0, 0, 100, HEX["tufa"], HEX["gold"], True, box)
    files["masters/tessera_name_wordmark_tufa.svg"] = boxed(box, "Tessera", [markup])
    # App icon: unmasked layers. The foreground keeps its ink inside the Android
    # 66/108 circle, which also satisfies the maskable 40% circle and Material 20/24.
    files["masters/tessera_appicon-background_1024_lapis.svg"] = svg_doc(
        "0 0 1024 1024", "Tessera app icon background", [f'<rect width="1024" height="1024" fill="{HEX["lapis_deep"]}"/>'])
    ms = build_mark("simplified", NEGATIVE_GAP)
    reach = max(math.hypot(x, y) for t in ms["border"] + [ms["lifted"]] for x, y in t)
    d = 2 * ms["R"] * (APP_ICON_REACH * 1024) / reach
    files["masters/tessera_appicon-foreground_1024_marble.svg"] = svg_doc(
        "0 0 1024 1024", "Tessera", [place_mark(ms, 512 - d / 2, 512 - d / 2, d, "negative", True)])
    return files


def plates():
    return {
        "sheets/01-routes.svg": plate_routes(),
        "sheets/02-construction.svg": plate_construction(),
        "sheets/03-tiers.svg": plate_tiers(),
        "sheets/04-space.svg": plate_space(),
        "sheets/05-colour.svg": plate_colour(),
        "sheets/06-type.svg": plate_type(),
        "sheets/07-misuse.svg": plate_misuse(),
        "sheets/08-applications.svg": plate_applications(),
    }


def file_specs(files):
    """The checker's view of each master: role, mark family, declared variants, sizes."""
    specs = {}
    for rel in sorted(k for k in files if k.startswith("masters/")):
        name = Path(rel).name
        spec = {}
        if "_symbol_" in name:
            tier = next(t for t in TIERS if f"_symbol_{t}" in name)
            spec["mark"] = f"symbol-{tier}"
            spec["min_size"] = SWITCH_PX[tier]
            if tier != "micro":
                spec["micro"] = f"masters/tessera_symbol_micro_lapis.svg"
            if "-negative" in name:
                spec |= {"role": "negative", "optical_variant": {
                    "of": f"tessera_symbol_{tier}_lapis.svg", "max_delta": NEGATIVE_GAP,
                    "reason": f"joints opened by {NEGATIVE_GAP}u for light glass on a dark ground"}}
            elif "-one-color" in name or "-foil" in name:
                spec["role"] = "one-color"
            else:
                spec["role"] = "master"
        elif "_appicon-foreground" in name:
            spec = {"role": "icon", "targets": ["material", "android", "maskable"]}
        elif "_appicon-background" in name:
            spec = {"role": "icon", "reason": "background layer of an adaptive icon: a full-bleed square by design"}
        elif "_lockup_" in name:
            lockup_px = next(px for n, px, _ in min_sizes() if n == "Horizontal lockup")
            spec = {"role": "negative" if "-negative" in name else ("one-color" if "-one-color" in name else "master"),
                    "mark": "lockup-" + ("stacked" if "stacked" in name else "horizontal"),
                    "min_size": lockup_px if "stacked" not in name else round(lockup_px * 1.75)}
            if "-negative" in name:
                spec |= {"optical_variant": {
                    "of": "tessera_lockup_horizontal_lapis.svg", "max_delta": NEGATIVE_GAP,
                    "reason": "the symbol inside uses the reversed tiles with opened joints"}}
        else:
            spec = {"role": "master", "mark": "name"}
        specs[rel] = spec
    return specs


def brand_json(files):
    import json
    f = TIERS["full"]
    data = {
        "brand": "tessera", "name": "Tessera", "version": VERSION, "language": "en", "status": "fictional example",
        "id_prefix": "tessera-",
        "palette": {"ink": HEX["lapis_deep"], "paper": HEX["marble"]} | {k: v for k, v in HEX.items()},
        "colours": [{"role": k, "name": v[1], "hex": v[0], "use": v[2], "cmyk": None, "spot": None,
                     "status": "proposed"} for k, v in PALETTE.items()],
        "unit": {"name": "u", "viewbox_units": 1, "defined_by": "disc radius / 60"},
        "type": {
            "display": {"family": "Alegreya", "fallback": ["Palatino Linotype", "Palatino", "Book Antiqua", "Georgia"],
                        "license": "OFL-1.1", "use": "report titles, plate titles"},
            "body": {"family": "Alegreya", "fallback": ["Palatino Linotype", "Palatino", "Georgia"],
                     "license": "OFL-1.1", "use": "reports, running text"},
            "ui": {"family": "Alegreya Sans", "fallback": ["Gill Sans", "Gill Sans MT", "Calibri"],
                   "license": "OFL-1.1", "use": "labels, captions, interface"},
            "wordmark": {"family": NAME.data["source"]["family"], "style": "Medium",
                         "version": NAME.data["source"]["version"].split(";")[0], "license": "OFL-1.1", "outlined": True,
                         "modifications": f"respaced {NAME_TRACK}; A without bar plus {A_TILE}-unit tile turned {LIFT_TURN} deg"},
            "descriptor": {"family": DESCRIPTOR.data["source"]["family"], "style": "Regular",
                           "version": DESCRIPTOR.data["source"]["version"].split(";")[0], "license": "OFL-1.1",
                           "outlined": True, "modifications": f"tracking +{DESC_TRACK}; set to the measure of the name"},
        },
        "theme": {"display_font": "Alegreya", "reading_font": "Alegreya", "ui_font": "Alegreya Sans",
                  "fallback_serif": "Palatino Linotype, Palatino, Book Antiqua, Georgia, serif",
                  "fallback_sans": "Gill Sans, Gill Sans MT, Calibri, sans-serif",
                  "colors": {"ink": HEX["lapis"], "text": HEX["tufa"], "paper": HEX["marble"],
                             "accent": HEX["gold"], "rule": HEX["mortar"], "dark": HEX["lapis_deep"]}},
        "model": dict(f) | {"socket_deg": SOCKET_DEG, "lift": LIFT, "lift_turn_deg": LIFT_TURN,
                            "joint_floor_px": JOINT_FLOOR_PX, "print_joint_mm": PRINT_JOINT_MM},
        "clear_space": {"unit": "disc diameter D", "ideal": CLEAR["ideal"], "minimum": CLEAR["minimum"], "measured_from": "ink"},
        "tiers": {t: {"min_disc_px": SWITCH_PX[t], "joint_u": TIERS[t]["G"]} for t in TIERS},
        "min_sizes": [{"file": n, "px": px, "mm": mm, "measured": "disc diameter", "mm_status": "proposed"} for n, px, mm in min_sizes()],
        "variants": {"negative": {"optical_delta": f"joints +{NEGATIVE_GAP}u", "reason": "light glass on a dark ground closes the mortar lines"}},
        "files": file_specs(files),
    }
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def render_previews(paths, out):
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not Path(chrome).exists():
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        print("previews skipped: no Chrome found")
        return
    out.mkdir(exist_ok=True)
    for rel in paths:
        src = HERE / rel
        vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', src.read_text()).group(1).split()]
        w, h = int(vb[2]), int(vb[3])
        tmp = Path(tempfile.mkdtemp()) / "p.html"
        tmp.write_text(f'<html><body style="margin:0"><img src="file://{src}" width="{w}" height="{h}" style="display:block"></body></html>')
        dst = out / (src.stem + ".png")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        f"--screenshot={dst}", f"--window-size={w},{h}", f"file://{tmp}"], capture_output=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--previews", action="store_true")
    args = parser.parse_args()
    files = masters() | plates()
    files["brand.json"] = brand_json(files)
    for rel in list(files):
        if rel.endswith(".svg"):
            files[rel] = (files[rel].replace('aria-labelledby="title desc"', 'aria-labelledby="tessera-title tessera-desc"')
                          .replace('aria-labelledby="title"', 'aria-labelledby="tessera-title"')
                          .replace('<title id="title">', '<title id="tessera-title">')
                          .replace('<desc id="desc">', '<desc id="tessera-desc">'))
    for rel in write(HERE, files):
        print(rel)
    if args.previews:
        render_previews(sorted(k for k in files if k.startswith("sheets/")), HERE / "previews")


if __name__ == "__main__":
    main()
