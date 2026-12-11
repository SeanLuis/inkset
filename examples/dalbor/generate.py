"""DALBOR. Stage 3, second pass: three symbol routes, different in structure, against the sector's obvious answer.

The first pass (Counterfoil, Coil, d·b) was rejected by the client and deleted. Every route is drawn
from one model in u (12u ink height) and shown at the same visible height.

  1  Furrow   lines     three planted rows; the last one turns out of the field (the lot leaves its plot)
  2  Crate    object    the produce crate from the front: handle slot and vents (the lot, where the brand is stamped)
  3  Fruit    silhouette + void   a fruit with its knocked-out sticker (the record travels on the produce)

Run from this folder:  python3 generate.py
"""
import functools
import math
import re
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_tools"))
from svglib import num, svg_doc, transform_path, write  # noqa: E402

# ---- MODEL (drawing units, y down) ----
U = 8                 # drawing units per u
H = 12                # ink height of every route, in u
INK = "#000000"
PAPER = "#FFFFFF"
GREY = "#6B6B6B"

# Second pass (the first pass, Counterfoil / Coil / d·b, was rejected and deleted).
# Every route is written in u (12u ink height) and scaled to drawing units by scale_d().

# Route 1 · Furrow: three planted rows; the last one does not end, it leaves the field
F_ROW = 2             # row width
F_GAP = 1.5           # path between rows
F_LEN = 9             # row length (rounded ends, radius F_ROW / 2)
F_TURN = 3            # outer radius where the last row turns out of the field
F_OUT = 13            # x where the leaving line ends

# Route 2 · Crate: the produce crate seen from the front, handle slot and vents
C_W = 13              # crate width
C_FRAME = 2           # side posts and bottom rail
C_R = 1               # outer corner radius
C_HANDLE = (4, 1.8, 9, 3.8)        # handle slot x0, y0, x1, y1 (rounded ends)
C_VENTS = ((5.5, 7), (8.5, 10))    # vent slots, y0..y1, between the side posts

# Route 3 · Fruit with its label: one fruit, the sticker that carries the record to the shelf
R_R = 4.8             # radius of the two lobes
R_LOBE = 1.6          # half distance between lobe centres (the dimple at the top)
R_CY = 7.2            # lobe centre height
R_STICKER = (8.6, 8.4, 1.7, 1.15)  # sticker centre x, y, rx, ry (knocked out)

def p(v):
    """u to drawing units."""
    return num(v * U)


_NUM = re.compile(r"[A-Za-z]|-?\d*\.?\d+")


def scale_d(d, k=U):
    """Scale path data written in u (absolute commands, arcs included) to drawing units."""
    out, cmd, i, toks = [], None, 0, _NUM.findall(d)
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            out.append(t)
            i += 1
            continue
        if cmd == "A":
            rx, ry, rot, la, sw, x, y = toks[i:i + 7]
            out.append(f"{num(float(rx) * k)} {num(float(ry) * k)} {rot} {la} {sw} {num(float(x) * k)} {num(float(y) * k)} ")
            i += 7
        else:
            out.append(num(float(t) * k) + " ")
            i += 1
    return "".join(out).replace(" Z", "Z").replace(" ", " ").strip()


def stadium(x0, y0, x1, y1):
    """Horizontal slot with round ends, clockwise."""
    r = (y1 - y0) / 2
    return f"M{x0 + r} {y0}H{x1 - r}A{r} {r} 0 0 1 {x1 - r} {y1}H{x0 + r}A{r} {r} 0 0 1 {x0 + r} {y0}Z"


def route_furrow():
    r = F_ROW / 2
    d = ""
    for i in range(2):
        x = i * (F_ROW + F_GAP)
        d += f"M{x} {r}A{r} {r} 0 0 1 {x + F_ROW} {r}V{F_LEN - r}A{r} {r} 0 0 1 {x} {F_LEN - r}Z"
    x = 2 * (F_ROW + F_GAP)                       # the third row turns out of the field
    cy = H - F_TURN                               # centre of the turn
    cx = x + F_TURN
    inner = F_TURN - F_ROW
    d += (f"M{x} {r}A{r} {r} 0 0 1 {x + F_ROW} {r}V{cy}A{inner} {inner} 0 0 0 {cx} {cy + inner}"
          f"H{F_OUT - r}A{r} {r} 0 0 1 {F_OUT - r} {H}H{cx}A{F_TURN} {F_TURN} 0 0 1 {x} {cy}Z")
    return scale_d(d), F_OUT


def route_crate():
    w, r, f = C_W, C_R, C_FRAME
    d = f"M{r} 0H{w - r}A{r} {r} 0 0 1 {w} {r}V{H - r}A{r} {r} 0 0 1 {w - r} {H}H{r}A{r} {r} 0 0 1 0 {H - r}V{r}A{r} {r} 0 0 1 {r} 0Z"
    d += stadium(*C_HANDLE)
    for y0, y1 in C_VENTS:
        d += f"M{f} {y0}H{w - f}V{y1}H{f}Z"
    return scale_d(d), w


def route_fruit():
    c1, c2 = R_R, R_R + 2 * R_LOBE               # lobe centres x (left ink edge at x = 0)
    mx = (c1 + c2) / 2
    dy = math.sqrt(R_R ** 2 - R_LOBE ** 2)
    top, bot = R_CY - dy, R_CY + dy
    d = (f"M{mx} {top}A{R_R} {R_R} 0 1 0 {mx} {bot}"          # left lobe, counter-clockwise
         f"A{R_R} {R_R} 0 1 0 {mx} {top}Z")                    # right lobe
    # stalk, counter-clockwise like the body so the overlap stays ink (nonzero)
    d += f"M{mx - 0.5} {top + 0.8}H{mx + 0.5}L{mx + 1.3} 0H{mx + 0.3}Z"
    sx, sy, rx, ry = R_STICKER                                 # sticker, clockwise: a hole
    d += f"M{sx - rx} {sy}A{rx} {ry} 0 1 1 {sx + rx} {sy}A{rx} {ry} 0 1 1 {sx - rx} {sy}Z"
    return scale_d(d), c2 + R_R


ROUTES = {
    "1-furrow": dict(build=route_furrow, title="DALBOR route 1, furrow", rule="evenodd",
                     name="1 · Furrow", op="Field rows; one row leaves",
                     fact="Each lot followed out of its plot"),
    "2-crate": dict(build=route_crate, title="DALBOR route 2, crate", rule="evenodd",
                    name="2 · Crate", op="The crate, from the front",
                    fact="The lot is the unit; the brand is on it"),
    "3-fruit": dict(build=route_fruit, title="DALBOR route 3, fruit with label", rule="nonzero",
                    name="3 · Fruit with label", op="Fruit + the sticker",
                    fact="The record travels on the produce"),
}
for key, r in ROUTES.items():
    r["d"], r["w"] = r["build"]()


def master(key):
    r = ROUTES[key]
    return svg_doc(f"0 0 {p(r['w'])} {p(H)}", r["title"],
                   [f'<path fill="{INK}" fill-rule="{r["rule"]}" d="{r["d"]}"/>'])


# ---- Control: the obvious answer ----
def control(cx, cy, height):
    """Leaf with network nodes inside a ring. Sheet-only drawing, not a master."""
    k = height / 12
    out = [f'<g transform="translate({num(cx)} {num(cy)}) scale({num(k)})">',
           f'<path fill-rule="evenodd" fill="{INK}" d="M-6 0a6 6 0 1 0 12 0a6 6 0 1 0-12 0Z'
           f'M-5.1 0a5.1 5.1 0 1 1 10.2 0a5.1 5.1 0 1 1-10.2 0Z"/>',
           '<g transform="rotate(40)">',
           f'<path fill="{INK}" d="M0-4.2Q3.6 0 0 4.2Q-3.6 0 0-4.2Z"/>',
           f'<path d="M0-3V3.4M0-1.6L1.3-2.6M0 0.6L-1.3-0.4M0 2.4L1.2 1.6" stroke="{PAPER}" stroke-width="0.45" fill="none"/>']
    for y in (-1.6, 0.6, 2.4):
        out.append(f'<circle cx="0" cy="{y}" r="0.6" fill="{PAPER}"/>')
    out.append("</g></g>")
    return "".join(out)


# ---- sheet helpers ----
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "Menlo, Consolas, monospace"


def text(s, x, y, size=16, anchor="start", weight=400, fill="#111111", mono=False):
    fam = MONO if mono else SANS
    return (f'<text x="{num(x)}" y="{num(y)}" font-family="{fam}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{s}</text>')


def place(key, cx, cy, height, extra=""):
    """A route centred on (cx, cy) with the given visible height in px."""
    r = ROUTES[key]
    k = height / (H * U)
    w = r["w"] * U * k
    return (f'<path fill="{INK}" fill-rule="{r["rule"]}" d="{r["d"]}" '
            f'transform="translate({num(cx - w / 2)} {num(cy - height / 2)}) scale({num(k, 4)})"{extra}/>')


def qr_placeholder(x, y, size, seed=7):
    """A QR-like placeholder: 25 modules with three finder patterns. Not a scannable code."""
    n = 25
    m = size / n
    rnd = random.Random(seed)
    cells = []

    def finder(fx, fy):
        return [(fx + i, fy + j) for i in range(7) for j in range(7)
                if i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4)]

    taken = set()
    for fx, fy in ((0, 0), (n - 7, 0), (0, n - 7)):
        for c in finder(fx, fy):
            cells.append(c)
        for i in range(-1, 8):
            for j in range(-1, 8):
                taken.add((fx + i, fy + j))
    for i in range(n):
        for j in range(n):
            if (i, j) not in taken and rnd.random() < 0.48:
                cells.append((i, j))
    d = "".join(f"M{num(x + i * m)} {num(y + j * m)}h{num(m)}v{num(m)}h{num(-m)}z" for i, j in cells)
    qz = 4 * m
    return (f'<path d="{d}" fill="{INK}"/>'
            f'<rect x="{num(x - qz)}" y="{num(y - qz)}" width="{num(size + 2 * qz)}" height="{num(size + 2 * qz)}" '
            f'fill="none" stroke="{GREY}" stroke-width="0.8" stroke-dasharray="3 3"/>'), qz


def seal_placeholder(cx, cy, d):
    """A generic round certification label: double ring, text band, number. Not a real seal."""
    r = d / 2
    return (f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r - 1)}" fill="none" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r * 0.66)}" fill="none" stroke="{INK}" stroke-width="1.2"/>'
            f'<path d="M{num(cx - r * 0.34)} {num(cy + r * 0.02)}l{num(r * 0.2)} {num(r * 0.2)}l{num(r * 0.42)} {num(-r * 0.44)}" '
            f'fill="none" stroke="{INK}" stroke-width="{num(r * 0.14)}"/>'
            + text("CERTIFIED", cx, cy - r * 0.74, max(6, d * 0.1), "middle", 700)
            + text("GGN 0000000000000", cx, cy + r * 0.86, max(5, d * 0.075), "middle", 400, mono=True))


def thermal_filter():
    """203 dpi direct thermal, badly printed: 1-dot bleed, speckle dropout."""
    return ('<filter id="thermal" x="-10%" y="-10%" width="120%" height="120%">'
            '<feMorphology operator="dilate" radius="0.9" in="SourceGraphic" result="bleed"/>'
            '<feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="1" seed="4" result="noise"/>'
            '<feColorMatrix in="noise" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -30 20.6" result="holes"/>'
            '<feComposite in="bleed" in2="holes" operator="in"/>'
            '</filter>')


def sheet():
    W, Hh = 1600, 1240
    cols = [230, 590, 950, 1310]
    keys = [None] + list(ROUTES)
    b = [f'<rect width="{W}" height="{Hh}" fill="{PAPER}"/>',
         f'<defs>{thermal_filter()}</defs>',
         text("DALBOR", 60, 74, 40, weight=700),
         text("Stage 3, second pass · three routes in one ink, same visible height, against the obvious answer", 60, 104, 18, fill="#555555"),
         text("PROPOSAL · NOT APPROVED", W - 60, 74, 13, "end", mono=True, fill="#555555"),
         f'<path d="M60 124H{W - 60}" stroke="#111111" stroke-width="1.5"/>']
    for x in cols[1:]:
        b.append(f'<path d="M{x - 180} 140V{Hh - 40}" stroke="#E2E2E2"/>')

    # Row 1: same visible height, 168 px
    row1 = 300
    b.append(text("1 · Same visible height (168 px)", 60, 160, 14, weight=700, mono=True))
    for x, key in zip(cols, keys):
        if key is None:
            b.append(control(x, row1, 168))
            b.append(text("Control · the obvious answer", x, 420, 16, "middle", 700))
            b.append(text("Leaf + network nodes in a ring", x, 442, 14, "middle", fill="#555555"))
        else:
            r = ROUTES[key]
            b.append(place(key, x, row1, 168))
            b.append(text(r["name"], x, 420, 16, "middle", 700))
            b.append(text(r["op"], x, 442, 13, "middle", fill="#555555"))
            b.append(text(r["fact"], x, 460, 13, "middle", fill="#555555"))

    # Row 2: actual size
    row2 = 520
    b.append(text("2 · Actual size on screen: 48 · 32 · 24 · 16 px", 60, 486, 14, weight=700, mono=True))
    for x, key in zip(cols, keys):
        sx = x - 110
        for hpx in (48, 32, 24, 16):
            if key is None:
                b.append(control(sx + hpx / 2, row2, hpx))
                sx += hpx + 22
            else:
                w = ROUTES[key]["w"] * hpx / H
                b.append(place(key, sx + w / 2, row2, hpx))
                sx += w + 22

    # Row 3: on pack, beside a QR and a certification label
    row3 = 700
    b.append(text("3 · On pack: QR (dashed = 4-module quiet zone) and a generic certification label", 60, 600, 14, weight=700, mono=True))
    for x, key in zip(cols, keys):
        q = 96
        qx = x - 150
        qr, qz = qr_placeholder(qx, row3 - q / 2, q)
        b.append(qr)
        mx = qx + q + qz + 34
        mh = 62
        if key is None:
            b.append(control(mx + mh / 2, row3, mh))
            mw = mh
        else:
            mw = ROUTES[key]["w"] * mh / H
            b.append(place(key, mx + mw / 2, row3, mh))
        b.append(seal_placeholder(mx + mw + 52, row3, 62))
    b.append(text("Placeholders: the QR pattern is not a scannable code; the round label is not a real certification mark.",
                  60, 790, 12, fill="#777777"))

    # Row 4: simulated thermal label
    row4 = 930
    b.append(text("4 · Simulated 203 dpi direct thermal: 12 mm mark = 96 dots, 1-dot bleed, speckle, one dead heater (white streak)",
                  60, 836, 14, weight=700, mono=True))
    for i, (x, key) in enumerate(zip(cols, keys)):
        hpx = 96
        b.append(f'<rect x="{x - 150}" y="{row4 - 70}" width="300" height="140" fill="#F7F7F2" stroke="#DDDDDD"/>')
        g = [f'<g filter="url(#thermal)">']
        if key is None:
            g.append(control(x, row4, hpx))
        else:
            g.append(place(key, x, row4, hpx))
        g.append("</g>")
        b.append("".join(g))
        streak_x = x - 8 + 5 * i
        b.append(f'<rect x="{streak_x}" y="{row4 - 66}" width="1.2" height="132" fill="#F7F7F2"/>')
    b.append(text("Simulation only. Real printing on the warehouse printer and media is pending.", 60, 1030, 12, fill="#777777"))

    # Row 5: legend of what each route must keep
    b.append(text("Carrying feature to keep if chosen", 60, 1080, 14, weight=700, mono=True))
    notes = [("Control", "none: could belong to any agri or blockchain firm"),
             ("1", "the last row turning out of the field"),
             ("2", "crate silhouette + the handle slot"),
             ("3", "fruit silhouette + the knocked-out sticker")]
    for (k, t), x in zip(notes, cols):
        b.append(text(k, x, 1110, 14, "middle", 700))
        b.append(text(t, x, 1132, 12.5, "middle", fill="#555555"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR stage 3 routes", b)


def main():
    files = {f"routes/route-{k}.svg": master(k) for k in ROUTES}
    files["routes/routes-sheet.svg"] = sheet()
    for path in write(HERE, files):
        print(path)


# =====================================================================
# STAGE 4 · route 1 (Furrow), chosen by the client 2026-12-11 ("me voy por la 1")
# =====================================================================
M = 12                # drawing units per module
ROWS_H = 8            # ink height in modules: 8 divides 16, 24 and 32, so every straight edge lands on whole pixels

# Variant study: the sketch read as the letters "llL". Same invariant (field rows, the last one turns out of
# the field), different proportions, counts and ends, all on the 8-module height.
VARIANTS = {
    #       rows, row width, gap, ends,     turn outer radius, tail end x (modules)
    "B": dict(n=4, rw=1, gap=1, ends="flat", turn=2, out=10),
    "E": dict(n=5, rw=1, gap=1, ends="flat", turn=2, out=12),
    "F": dict(n=3, rw=2, gap=1, ends="flat", turn=3, out=11),
    "G": dict(n=3, rw=2, gap=1, ends="round", turn=3, out=11),
}


def furrow_d(n, rw, gap, ends, turn, out, h=ROWS_H):
    """Rows of a field seen from above; the last row turns right at the bottom and leaves. Units: modules."""
    r = rw / 2
    d = ""
    for i in range(n - 1):
        x = i * (rw + gap)
        if ends == "round":
            d += f"M{x} {r}A{r} {r} 0 0 1 {x + rw} {r}V{h - r}A{r} {r} 0 0 1 {x} {h - r}Z"
        else:
            d += f"M{x} 0H{x + rw}V{h}H{x}Z"
    x = (n - 1) * (rw + gap)
    cy, cx = h - turn, x + turn
    inner = turn - rw
    top = f"M{x} {r}A{r} {r} 0 0 1 {x + rw} {r}" if ends == "round" else f"M{x} 0H{x + rw}"
    tail = (f"H{out - r}A{r} {r} 0 0 1 {out - r} {h}" if ends == "round" else f"H{out}V{h}")
    d += (top + f"V{cy}A{inner} {inner} 0 0 0 {cx} {cy + inner}" + tail +
          f"H{cx}A{turn} {turn} 0 0 1 {x} {cy}Z")
    return d


def parcel_d(rw=2, gap=1, n=3, slope=0.5, right=10, out=14, slope_r=0.0):
    """Horizontal rows of a plot whose left edge is the slanted field boundary; the bottom row runs on
    past the plot to x = out (the lot leaving). Units: modules, height n*rw + (n-1)*gap."""
    h = n * rw + (n - 1) * gap
    d = ""
    for i in range(n):
        y0, y1 = i * (rw + gap), i * (rw + gap) + rw
        xl0, xl1 = (h - y0) * slope, (h - y1) * slope
        xr0, xr1 = right - (h - y0) * slope_r, right - (h - y1) * slope_r
        if i == n - 1:
            xr0 = xr1 = out
        d += f"M{num(xl0)} {y0}H{num(xr0)}L{num(xr1)} {y1}H{num(xl1)}Z"
    return d


def variant_sheet():
    W, Hh = 1600, 820
    b = [f'<rect width="{W}" height="{Hh}" fill="{PAPER}"/>',
         text("DALBOR", 60, 74, 40, weight=700),
         text("Stage 4 · route 1 (Furrow): which drawing reads as a field, not as letters", 60, 104, 18, fill="#555555"),
         text("STUDY · PROPOSAL", W - 60, 74, 13, "end", mono=True, fill="#555555"),
         f'<path d="M60 124H{W - 60}" stroke="#111111" stroke-width="1.5"/>',
         '<defs><filter id="blur"><feGaussianBlur stdDeviation="4"/></filter></defs>']
    sketch = ROUTES["1-furrow"]
    cols = [60 + i * 300 for i in range(5)]  # five columns
    items = [("sketch", None), ("B", VARIANTS["B"]), ("F", VARIANTS["F"]), ("H", "H"), ("I", "I")]
    for x, (key, v) in zip(cols, items):
        if v in ("H", "I"):
            kw = dict(slope=0.5) if v == "H" else dict(slope=0.5, slope_r=0.5, right=12, out=16)
            d0 = parcel_d(**kw)
            w, hh = kw.get("out", 14) * M, ROWS_H * M
            d = scale_d(d0, M)
            label = f"{v}: 3 rows across a slanted plot edge" if v == "H" else f"{v}: plot as a parallelogram"
        elif v is None:
            d, w, hh = sketch["d"], sketch["w"] * U, H * U
            label = "Sketch: 3 round rows, 2 : 1.5 : 9"
        else:
            d, w, hh = scale_d(furrow_d(**v), M), v["out"] * M, ROWS_H * M
            label = f'{key}: {v["n"]} rows, {v["rw"]} m, gap {v["gap"]} m, {v["ends"]} ends'
        for y0, hpx, extra in ((170, 160, ""), (420, 120, ' filter="url(#blur)"')):
            k = hpx / hh
            b.append(f'<path fill="{INK}" d="{scale_d(d, k) if False else d}" transform="translate({x} {y0}) scale({num(k, 4)})"{extra}/>')
        sx = x
        for hpx in (32, 24, 16):
            k = hpx / hh
            b.append(f'<path fill="{INK}" d="{d}" transform="translate({sx} {640 - hpx}) scale({num(k, 4)})"/>')
            sx += w * k + 18
        b.append(text(label, x, 365, 13, mono=True, fill="#111111"))
    b.append(text("Row 1: 160 px · row 2: blur 4 px at 120 px (read from 2 m) · row 3: 32, 24 and 16 px", 60, 700, 13, mono=True, fill="#555555"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR route 1 variant study", b)


# ---- chosen variant: F (client 2026-12-11, "me voy por F") ----
CHOSEN = "F"
SYM = VARIANTS[CHOSEN]


def symbol_geometry():
    """Derived values of the chosen variant, in modules."""
    v = SYM
    last_x = (v["n"] - 1) * (v["rw"] + v["gap"])
    cx, cy = last_x + v["turn"], ROWS_H - v["turn"]
    return dict(width=v["out"], height=ROWS_H, row=v["rw"], gap=v["gap"], rows=v["n"], last_x=last_x,
                centre=(cx, cy), outer=v["turn"], inner=v["turn"] - v["rw"], tail=v["out"] - cx)


def symbol_d(k=M):
    return scale_d(furrow_d(**SYM), k)


def symbol_master():
    g = symbol_geometry()
    return svg_doc(f"0 0 {num(g['width'] * M)} {num(g['height'] * M)}", "DALBOR",
                   [f'<path fill="{INK}" d="{symbol_d()}"/>'],
                   desc="DALBOR symbol: three field rows; the last one turns out of the field.").replace(
        'aria-labelledby="title desc"', 'aria-labelledby="dalbor-title dalbor-desc"').replace(
        'id="title"', 'id="dalbor-title"').replace('id="desc"', 'id="dalbor-desc"')


RED = "#E0301E"
BLUE = "#2E5BFF"


def header(sub, W, Hh, status="SYMBOL F · PROPOSED, AWAITING APPROVAL"):
    return [f'<rect width="{W}" height="{Hh}" fill="{PAPER}"/>',
            text("DALBOR", 60, 74, 40, weight=700),
            text(sub, 60, 104, 18, fill="#555555"),
            text(status, W - 60, 74, 13, "end", mono=True, fill="#555555"),
            f'<path d="M60 124H{W - 60}" stroke="#111111" stroke-width="1.5"/>']


def dim(x0, y0, x1, y1, label, off=(0, -10), anchor="middle", colour=RED):
    tick = (f"M{num(x0)} {num(y0 - 6)}V{num(y0 + 6)}M{num(x1)} {num(y1 - 6)}V{num(y1 + 6)}" if y0 == y1
            else f"M{num(x0 - 6)} {num(y0)}H{num(x0 + 6)}M{num(x1 - 6)} {num(y1)}H{num(x1 + 6)}")
    return (f'<path d="M{num(x0)} {num(y0)}L{num(x1)} {num(y1)}{tick}" stroke="{colour}" stroke-width="1.3" fill="none"/>'
            + text(label, (x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], 14, anchor, fill=colour, mono=True))


def construction_sheet():
    W, Hh = 1600, 1000
    g = symbol_geometry()
    k = 52                                     # px per module
    ox, oy = 140, 230
    b = header("Stage 4 · symbol F: construction and measurements (from generate.py)", W, Hh)
    gw, gh = g["width"], g["height"]
    grid = "".join(f"M{ox + i * k} {oy}V{oy + gh * k}" for i in range(gw + 1)) + \
           "".join(f"M{ox} {oy + j * k}H{ox + gw * k}" for j in range(gh + 1))
    b.append(f'<path d="{grid}" stroke="{BLUE}" stroke-opacity="0.22" stroke-width="1" fill="none"/>')
    for i in range(gw):
        b.append(text(str(i), ox + i * k + k / 2, oy - 8, 11, "middle", mono=True, fill=BLUE))
    for j in range(gh):
        b.append(text(str(j), ox - 10, oy + j * k + k / 2 + 4, 11, "end", mono=True, fill=BLUE))
    b.append(f'<path fill="{INK}" fill-opacity="0.9" d="{symbol_d(k)}" transform="translate({ox} {oy})"/>')
    # turn: centre and radii
    cx, cy = g["centre"]
    px, py = ox + cx * k, oy + cy * k
    b.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{RED}"/>')
    b.append(f'<circle cx="{px}" cy="{py}" r="{g["outer"] * k}" fill="none" stroke="{RED}" stroke-width="1" stroke-dasharray="5 4"/>')
    b.append(f'<circle cx="{px}" cy="{py}" r="{g["inner"] * k}" fill="none" stroke="{RED}" stroke-width="1" stroke-dasharray="5 4"/>')
    b.append(text(f"C ({cx}, {cy})", px + 10, py - 22, 14, fill=RED, mono=True))
    a = math.radians(35)                       # radius drawn down-right, where it ends in white
    ex, ey = px + g["outer"] * k * math.cos(a), py + g["outer"] * k * math.sin(a)
    b.append(f'<path d="M{px} {py}L{num(ex)} {num(ey)}M{px} {py}V{py - g["inner"] * k}" stroke="{RED}" stroke-width="1.3"/>')
    b.append(text(f"R {g['outer']} m", ex + 8, ey + 14, 14, fill=RED, mono=True))
    b.append(text(f"r {g['inner']} m", px + 8, py - g["inner"] * k - 8, 14, fill=RED, mono=True))
    # dimensions
    yb = oy + gh * k + 40
    b.append(dim(ox, yb, ox + g["row"] * k, yb, f"{g['row']} m", (0, 20)))
    b.append(dim(ox + g["row"] * k, yb, ox + (g["row"] + g["gap"]) * k, yb, f"{g['gap']} m", (0, 20)))
    b.append(dim(ox, yb + 46, ox + gw * k, yb + 46, f"{gw} m", (0, 20)))
    b.append(dim(ox - 50, oy, ox - 50, oy + gh * k, f"{gh} m", (-10, 4), "end"))
    b.append(dim(ox + cx * k, oy + gh * k + 20, ox + gw * k, oy + gh * k + 20, f"tail {g['tail']} m", (0, 22)))

    # measurement table and recipe, formatted from the model
    tx, ty = 830, 200
    rows = [("Module m", f"1/{gh} of the height; at 16 / 24 / 32 px m = {16 // gh} / {24 // gh} / {32 // gh} px"),
            ("Ink box", f"{gw} × {gh} m"),
            ("Rows", f"{g['rows']}, each {g['row']} m wide, straight ends"),
            ("Paths between rows", f"{g['gap']} m"),
            ("Turn of the last row", f"C ({cx}, {cy}); R {g['outer']} m and r {g['inner']} m, concentric: the row stays {g['row']} m"),
            ("Tail", f"leaves the turn at x = {cx} m, ends flat at x = {gw} m ({g['tail']} m)"),
            ("Thinnest ink", f"{g['row']} m (rows and tail)"),
            ("Narrowest white", f"{g['gap']} m (the paths between rows)"),
            ("Curves", "two arcs on C; all other edges on the module grid")]
    b.append(text("Measurements", tx, ty, 18, weight=700))
    for i, (a_, v) in enumerate(rows):
        b.append(text(a_, tx, ty + 34 + i * 28, 14, weight=700))
        b.append(text(v, tx + 200, ty + 34 + i * 28, 14))
    ry = ty + 34 + len(rows) * 28 + 30
    b.append(text("Rebuild in an empty file", tx, ry, 18, weight=700))
    steps = [f"1. Draw a grid of {gw} × {gh} squares (m).",
             f"2. Rows 1 and 2: rectangles x 0–{g['row']} and {g['row'] + g['gap']}–{2 * g['row'] + g['gap']}, full height.",
             f"3. Row 3: x {g['last_x']}–{g['last_x'] + g['row']} from the top down to y = {cy}.",
             f"4. Turn: quarter rings on C ({cx}, {cy}), radii {g['inner']} and {g['outer']}, to y = {cy + g['inner']} and {gh}.",
             f"5. Tail: rectangle x {cx}–{gw}, y {cy + g['inner']}–{gh}. Union all, one ink."]
    for i, t in enumerate(steps):
        b.append(text(t, tx, ry + 30 + i * 26, 14))
    # actual sizes
    sy = 780
    b.append(text("Master at 120 · 64 · 32 · 16 px", 60, sy, 14, weight=700, mono=True))
    x = 60
    for hpx in (120, 64, 32, 16):
        kk = hpx / gh
        b.append(f'<path fill="{INK}" d="{symbol_d(kk)}" transform="translate({x} {sy + 20 + 120 - hpx})"/>')
        x += gw * kk + 40
    b.append(text("The grid is for rebuilding and checking only; reproduce from masters/dalbor-symbol.svg.", 60, Hh - 30, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR symbol construction", b)


def raster_png(hpx, out):
    """Render the master at exactly hpx tall with Chrome; returns PNG bytes (the real screen raster)."""
    import subprocess, tempfile
    g = symbol_geometry()
    wpx = g["width"] * hpx // g["height"]
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "s.svg"
        src.write_text(svg_doc(f"0 0 {wpx} {hpx}", "raster", [f'<rect width="{wpx}" height="{hpx}" fill="#fff"/>',
                                                              f'<path fill="#000" d="{symbol_d(hpx / g["height"])}"/>']))
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={wpx},{hpx}", f"--screenshot={out}", src.as_uri()],
                       check=True, capture_output=True)
    return Path(out).read_bytes(), wpx


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def reduction_sheet():
    import base64
    W, Hh = 1600, 900
    g = symbol_geometry()
    b = header("Stage 4 · symbol F: reduction at 16, 24 and 32 px", W, Hh)
    b.append('<defs><filter id="blur2m"><feGaussianBlur stdDeviation="5"/></filter></defs>')
    # actual size
    b.append(text("Actual size", 60, 170, 14, weight=700, mono=True))
    x = 70
    for hpx in (16, 24, 32):
        kk = hpx / g["height"]
        b.append(f'<path fill="{INK}" d="{symbol_d(kk)}" transform="translate({x} {230 - hpx})"/>')
        b.append(text(str(hpx), x, 252, 11, mono=True, fill="#777777"))
        x += g["width"] * kk + 30
    # real rasters, magnified
    b.append(text("Chrome rasters at 16, 24, 32 px, magnified (each square = 1 px)", 60, 310, 14, weight=700, mono=True))
    x = 70
    tmpdir = HERE / "symbol"
    for hpx, zoom in ((16, 14), (24, 10), (32, 8)):
        png, wpx = raster_png(hpx, str(tmpdir / f".raster{hpx}.png"))
        (tmpdir / f".raster{hpx}.png").unlink()
        uri = "data:image/png;base64," + base64.b64encode(png).decode()
        b.append(f'<image href="{uri}" x="{x}" y="340" width="{wpx * zoom}" height="{hpx * zoom}" style="image-rendering:pixelated"/>')
        grid = "".join(f"M{x + i * zoom} 340V{340 + hpx * zoom}" for i in range(wpx + 1)) + \
               "".join(f"M{x} {340 + j * zoom}H{x + wpx * zoom}" for j in range(hpx + 1))
        b.append(f'<path d="{grid}" stroke="{BLUE}" stroke-opacity="0.25" stroke-width="0.6" fill="none"/>')
        m = hpx // g["height"]
        b.append(text(f"{hpx} px · m = {m} px · rows {g['row'] * m} px · paths {g['gap'] * m} px", x, 340 + hpx * zoom + 24, 12, mono=True, fill="#555555"))
        x += wpx * zoom + 60
    # blur
    b.append(f'<path fill="{INK}" d="{symbol_d(180 / g["height"])}" filter="url(#blur2m)" transform="translate(1250 160)"/>')
    b.append(text("blur 5 px at 180 px (≈ read at 2 m)", 1250, 365, 12, mono=True, fill="#555555"))
    b.append(text("Straight edges sit on whole pixels at all three sizes (8 modules tall). Only the turn is antialiased.",
                  60, Hh - 50, 13, fill="#555555"))
    b.append(text("Screen test only. Real 203 dpi thermal print and crate emboss are pending.", 60, Hh - 28, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR symbol reduction", b)


def main4():
    files = {"symbol/variants.svg": variant_sheet(),
             "masters/dalbor-symbol.svg": symbol_master(),
             "symbol/construction.svg": construction_sheet(),
             "symbol/reduction.svg": reduction_sheet()}
    for path in write(HERE, files):
        print(path)


# =====================================================================
# STAGE 5 · wordmark and lockups for symbol F (approved by client 2026-12-11, "si continua")
# =====================================================================
import json  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / "plugins/inkset/scripts"))
from svgpath import parse_path  # noqa: E402

LU = 10               # lockup files: 120 drawing units per module, so the letters keep their detail
FAMILIES = {          # study inputs, outlined once with examples/_tools/outline_text.py (HarfBuzz kern)
    "barlow": ("outlines/dalbor_barlow-semibold.json", "Barlow SemiBold"),
    "plex": ("outlines/dalbor_plex-sans-600.json", "IBM Plex Sans 600"),
    "atkinson": ("outlines/dalbor_atkinson-next-600.json", "Atkinson Hyperlegible Next 600"),
}
STUDY_CAP_M = 4       # cap height used to compare families in the lockup
STUDY_GAP_M = 3

_TOK = re.compile(r"[MLHVQCAZ]|-?\d*\.?\d+(?:e-?\d+)?")


def affine(d, k=1.0, dx=0.0, dy=0.0):
    """Scale by k, then move by (dx, dy). Absolute path data with M L H V Q C A Z; H and V become L."""
    toks, out, i, cmd = _TOK.findall(d), [], 0, None
    cur = (0.0, 0.0)
    start = cur

    def P(x, y):
        return f"{num(x * k + dx)} {num(y * k + dy)}"
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd == "Z":
                out.append("Z")
                cur = start
                continue
        f = [float(t) for t in toks[i:i + {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "A": 7}[cmd]]]
        if cmd == "M":
            cur = start = (f[0], f[1])
            out.append("M" + P(*cur))
            i += 2
            cmd = "L"
        elif cmd == "L":
            cur = (f[0], f[1])
            out.append("L" + P(*cur))
            i += 2
        elif cmd == "H":
            cur = (f[0], cur[1])
            out.append("L" + P(*cur))
            i += 1
        elif cmd == "V":
            cur = (cur[0], f[0])
            out.append("L" + P(*cur))
            i += 1
        elif cmd == "Q":
            cur = (f[2], f[3])
            out.append("Q" + P(f[0], f[1]) + " " + P(*cur))
            i += 4
        elif cmd == "C":
            cur = (f[4], f[5])
            out.append("C" + P(f[0], f[1]) + " " + P(f[2], f[3]) + " " + P(*cur))
            i += 6
        elif cmd == "A":
            cur = (f[5], f[6])
            out.append(f"A{num(f[0] * k)} {num(f[1] * k)} {num(f[2], 0)} {int(f[3])} {int(f[4])} " + P(*cur))
            i += 7
    return "".join(out)


def load_outline(path):
    return json.loads((HERE / path).read_text(encoding="utf-8"))


def bbox(d):
    xs, ys = [], []
    for sub in parse_path(d):
        b = sub.bbox()
        xs += [b[0], b[2]]
        ys += [b[1], b[3]]
    return min(xs), min(ys), max(xs), max(ys)


def runs_at(d, y):
    """Ink intervals along the horizontal line y (nonzero winding, curves flattened)."""
    xs = []
    for sub in parse_path(d):
        for seg in sub.segments:
            pts = seg.flatten(16)
            for a, b in zip(pts, pts[1:]):
                if (a.imag <= y < b.imag) or (b.imag <= y < a.imag):
                    xs.append((a.real + (y - a.imag) * (b.real - a.real) / (b.imag - a.imag), 1 if b.imag > a.imag else -1))
    xs.sort()
    out, w, x0 = [], 0, None
    for x, step in xs:
        if w == 0:
            x0 = x
        w += step
        if w == 0:
            out.append((x0, x))
    return out


def stem_of(data, ch="L"):
    g = next(g for g in data["glyphs"] if g["char"] == ch)
    r = runs_at(g["d"], -data["metrics"]["cap_height"] / 2)[0]
    return r[1] - r[0], r[0]


def word_from(data, track=0, glyph_d=None):
    """The word in font units, baseline y = 0. glyph_d may replace a glyph's path: {index: d}."""
    parts = []
    for i, g in enumerate(data["glyphs"]):
        d = (glyph_d or {}).get(i, g["d"])
        parts.append(affine(d, 1, i * track, 0))
    d = "".join(parts)
    return d, bbox(d)


def lockup(word_d, wbox, cap_units, cap_m, gap_m, align="base", sym=None):
    """Symbol F + word. Symbol drawn ×LU (120 units per module). Returns (d, width, height)."""
    u = M * LU
    g = symbol_geometry()
    k = cap_m * u / cap_units
    base = g["height"] * u if align == "base" else (g["height"] + cap_m) / 2 * u
    ox = (g["width"] + gap_m) * u - wbox[0] * k
    d = (sym or symbol_d(u)) + affine(word_d, k, ox, base)
    # the O overshoots the baseline (font overshoot), so the file is that much taller than the symbol
    return d, (g["width"] + gap_m) * u + (wbox[2] - wbox[0]) * k, max(g["height"] * u, base + wbox[3] * k)


def family_sheet():
    W, Hh = 1600, 900
    b = header("Stage 5 · which family sits beside symbol F: same cap height, gap and baseline", W, Hh,
               status="STUDY · PROPOSAL")
    y = 170
    for key, (path, label) in FAMILIES.items():
        data = load_outline(path)
        cap = data["metrics"]["cap_height"]
        d, box = word_from(data)
        ld, lw, lh = lockup(d, box, cap, STUDY_CAP_M, STUDY_GAP_M)
        kk = 120 / lh
        b.append(f'<path fill="{INK}" d="{affine(ld, kk, 60, y)}"/>')
        st, _ = stem_of(data)
        b.append(text(f"{label} · stem/cap {num(st / cap, 3)} · {data['source']['version']} · SIL OFL 1.1",
                      60, y + 150, 13, mono=True, fill="#555555"))
        # small
        ks = 24 / lh
        b.append(f'<path fill="{INK}" d="{affine(ld, ks, 1000, y + 40)}"/>')
        b.append(text("24 px", 1000, y + 84, 11, mono=True, fill="#777777"))
        y += 230
    b.append(text(f"All three: caps {STUDY_CAP_M} m on the symbol's baseline, gap {STUDY_GAP_M} m, HarfBuzz kerning, no tracking, no edits.",
                  60, Hh - 30, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR family study", b)


# ---- chosen: Atkinson Hyperlegible Next ----
WORD_FONT = "outlines/dalbor_atkinson-next-700.json"   # wght 700; 600 compared in the wordmark sheet
WORD_FONT_ALT = "outlines/dalbor_atkinson-next-600.json"
FONT_FILE = "AtkinsonHyperlegibleNext[wght].ttf"
TURN_IN = 0.5         # the L's inner turn radius, in stems (symbol: r 1 m on a 2 m row)
TURN_OUT = 1.5        # the L's outer turn, in stems horizontally (symbol: R 3 m on a 2 m row)
CAP_M = 4             # horizontal lockup: cap height in modules
GAP_M = 3             # horizontal lockup: tail end to D stem, in modules
CAPS_TESTED = (4, 5)
GAPS_TESTED = (2, 3)
STACK_CAP_M = 3
STACK_GAP_M = 2
STACKS_TESTED = (3, 4)
DOT_MM = 0.125        # 203 dpi
MIN_DOTS = 3          # thinnest ink on a thermal label (research note; real print pending)


def l_glyph(data):
    """The font's L, measured: stem left x0, stem s, foot f, right x1, cap."""
    i, g = next((i, g) for i, g in enumerate(data["glyphs"]) if g["char"] == "L")
    cap = data["metrics"]["cap_height"]
    s, x0 = stem_of(data)
    sub = parse_path(g["d"])[0]
    xs = [seg.end.real for seg in sub.segments]
    x1 = max(xs)
    foot = [seg for seg in sub.segments if abs(seg.start.real - x1) < 0.01 and abs(seg.end.real - x1) < 0.01]
    f = abs(foot[0].start.imag - foot[0].end.imag)
    return i, dict(x0=x0, s=s, f=f, x1=x1, cap=cap)


def turned_l(data):
    """DALBOR's L: the stem turns into the foot like the symbol's last row (concentric centre, same ratios)."""
    i, m = l_glyph(data)
    x0, s, f, x1, cap = m["x0"], m["s"], m["f"], m["x1"], m["cap"]
    r = TURN_IN * s
    rx, ry = s + r, f + r                                     # outer: keeps the stem s and the foot f exactly
    cx = x0 + s + r
    d = (f"M{num(x0)} {-cap}H{num(x0 + s)}V{num(-(f + r))}A{num(r)} {num(r)} 0 0 0 {num(cx)} {num(-f)}"
         f"H{num(x1)}V0H{num(cx)}A{num(rx)} {num(ry)} 0 0 1 {num(x0)} {num(-(f + r))}Z")
    return i, d, dict(m, r=r, rx=rx, ry=ry)


def pair_gaps(data, track, glyph_d=None, rows=40):
    cap = data["metrics"]["cap_height"]
    gl = []
    for i, g in enumerate(data["glyphs"]):
        d = (glyph_d or {}).get(i, g["d"])
        gl.append((g["char"], affine(d, 1, i * track, 0)))
    out = []
    for (c1, d1), (c2, d2) in zip(gl, gl[1:]):
        gaps = []
        for r in range(rows):
            y = -cap * (r + 0.5) / rows
            a, b = runs_at(d1, y), runs_at(d2, y)
            if a and b:
                gaps.append(b[0][0] - a[-1][1])
        out.append((c1 + c2, min(gaps), sum(gaps) / len(gaps)))
    return out


def word_track(data, glyph_d):
    """Smallest tracking (multiple of 5 u) that makes the narrowest white between letters ≥ the word's thinnest
    bar: ink and white then reach the thermal 3-dot rule at the same size, so no gap closes before the ink fails."""
    d, box = word_from(data, 0, glyph_d)
    bar = thinnest_bar(d, box)
    t = 0
    while min(n for _, n, _ in pair_gaps(data, t, glyph_d)) < bar:
        t += 5
    return t


@functools.lru_cache(maxsize=None)
def word(font=None, track=None):
    """The DALBOR wordmark in font units. Returns (d, box, info). font/track override for the negative."""
    data = load_outline(font or WORD_FONT)
    li, ld, lm = turned_l(data)
    track = word_track(data, {li: ld}) if track is None else track
    d, box = word_from(data, track, {li: ld})
    return d, box, dict(data=data, track=track, l=lm, stem=stem_of(data)[0], cap=data["metrics"]["cap_height"],
                        glyph_d={li: ld})


@functools.lru_cache(maxsize=None)
def thinnest_bar(d, box, samples=500):
    """Thinnest straight ink along vertical lines that repeats over >= 3 neighbouring samples (a bar, not a sliver)."""
    seen = {}
    for i in range(samples):
        x = box[0] + (box[2] - box[0]) * (i + 0.5) / samples
        ys = []
        for sub in parse_path(d):
            for seg in sub.segments:
                pts = seg.flatten(16)
                for a, b in zip(pts, pts[1:]):
                    if (a.real <= x < b.real) or (b.real <= x < a.real):
                        ys.append((a.imag + (x - a.real) * (b.imag - a.imag) / (b.real - a.real), 1 if b.real > a.real else -1))
        ys.sort()
        w, y0 = 0, None
        for y, st in ys:
            if w == 0:
                y0 = y
            w += st
            if w == 0:
                seen.setdefault(round(y - y0), set()).add(i)
    for t in sorted(seen):
        c = sorted(seen[t])
        if any(c[j + 2] - c[j] == 2 for j in range(len(c) - 2)):
            return t


@functools.lru_cache(maxsize=None)
def horizontal(cap_m=CAP_M, gap_m=GAP_M, negative=False):
    d, box, info = word(*neg_word_args()) if negative else word()
    ld, w, h = lockup(d, box, info["cap"], cap_m, gap_m, sym=symbol_neg_d(M * LU) if negative else None)
    return ld, w, h


@functools.lru_cache(maxsize=None)
def stacked(cap_m=STACK_CAP_M, gap_m=STACK_GAP_M, negative=False):
    d, box, info = word(*neg_word_args()) if negative else word()
    u = M * LU
    g = symbol_geometry()
    k = cap_m * u / info["cap"]
    ww = (box[2] - box[0]) * k
    width = max(ww, g["width"] * u)
    sym = affine(symbol_neg_d(u) if negative else symbol_d(u), 1, (width - g["width"] * u) / 2, 0)
    base = (g["height"] + gap_m + cap_m) * u
    return sym + affine(d, k, (width - ww) / 2 - box[0] * k, base), width, base + box[3] * k


def mark_file(d, w, h, desc):
    return svg_doc(f"0 0 {num(w)} {num(h)}", "DALBOR", [f'<path fill="{INK}" d="{d}"/>'], desc=desc).replace(
        'aria-labelledby="title desc"', 'aria-labelledby="dalbor-title dalbor-desc"').replace(
        'id="title"', 'id="dalbor-title"').replace('id="desc"', 'id="dalbor-desc"')


def dim_h(x0, x1, y, label, below=True):
    return (f'<path d="M{num(x0)} {num(y)}H{num(x1)}M{num(x0)} {num(y - 5)}V{num(y + 5)}M{num(x1)} {num(y - 5)}V{num(y + 5)}" '
            f'stroke="{RED}" stroke-width="1.2"/>' + text(label, (x0 + x1) / 2, y + (18 if below else -8), 13, "middle", fill=RED, mono=True))


def dim_v(x, y0, y1, label, right=True):
    return (f'<path d="M{num(x)} {num(y0)}V{num(y1)}M{num(x - 5)} {num(y0)}H{num(x + 5)}M{num(x - 5)} {num(y1)}H{num(x + 5)}" '
            f'stroke="{RED}" stroke-width="1.2"/>' + text(label, x + (8 if right else -8), (y0 + y1) / 2 + 4, 13,
                                                          "start" if right else "end", fill=RED, mono=True))


def wordmark_sheet():
    W, Hh = 1600, 1060
    d, box, info = word()
    data, cap, stem, lm = info["data"], info["cap"], info["stem"], info["l"]
    bar = thinnest_bar(d, box)
    b = header("Stage 5 · wordmark: Atkinson Hyperlegible Next 700, the L takes the symbol's turn (from generate.py)", W, Hh,
               status="PROPOSAL · AWAITING APPROVAL")
    k = 150 / cap
    ox, base = 120 - box[0] * k, 330
    b.append(f'<path d="M60 {base}H{W - 60}M60 {num(base - cap * k)}H{W - 60}" stroke="{BLUE}" stroke-opacity="0.5"/>')
    b.append(f'<path fill="{INK}" d="{affine(d, k, ox, base)}"/>')
    b.append(dim_v(95, base - cap * k, base, f"cap {cap} u", right=False))
    # the L's turn, measured
    li = next(i for i, g in enumerate(data["glyphs"]) if g["char"] == "L")
    lx = ox + li * info["track"] * k
    cxp, cyp = lx + (lm["x0"] + lm["s"] + lm["r"]) * k, base - (lm["f"] + lm["r"]) * k
    b.append(f'<circle cx="{num(cxp)}" cy="{num(cyp)}" r="3.5" fill="{RED}"/>')
    b.append(f'<ellipse cx="{num(cxp)}" cy="{num(cyp)}" rx="{num(lm["rx"] * k)}" ry="{num(lm["ry"] * k)}" fill="none" stroke="{RED}" stroke-dasharray="4 3"/>')
    b.append(f'<circle cx="{num(cxp)}" cy="{num(cyp)}" r="{num(lm["r"] * k)}" fill="none" stroke="{RED}" stroke-dasharray="4 3"/>')
    sx0 = lx + lm["x0"] * k
    b.append(dim_h(sx0, sx0 + stem * k, base - cap * k - 16, f"stem {num(stem, 0)} u", below=False))
    lines = [f"The L turns into its foot like the symbol's last row: inner radius {TURN_IN} stem ({num(lm['r'], 0)} u), outer {TURN_OUT} stem across "
             f"({num(lm['rx'], 0)} u) and r + foot down ({num(lm['ry'], 0)} u),",
             f"so the stem stays {num(lm['s'], 0)} u and the foot {num(lm['f'], 0)} u through the turn (symbol: row 2 m, r 1 m, R 3 m). All other letters are the font's.",
             f"Spacing: +{info['track']} u after each letter, the smallest step (5 u) that makes the narrowest white between letters ≥ the thinnest "
             f"bar ({bar} u): white and ink pass the 3-dot thermal rule at the same size."]
    for i, t in enumerate(lines):
        b.append(text(t, 60, base + 50 + i * 24, 14))
    # comparison: weight × L
    y = 520
    b.append(text("Control and change, same cap height", 60, y, 16, weight=700))
    variants = []
    for path, wl in ((WORD_FONT_ALT, "600"), (WORD_FONT, "700")):
        dd = load_outline(path)
        li_, ld_, _ = turned_l(dd)
        variants.append((f"{wl}, font L", dd, None))
        variants.append((f"{wl}, turned L" + ("  (chosen)" if path == WORD_FONT else ""), dd, {li_: ld_}))
    for j, (label, dd, gd) in enumerate(variants):
        t = word_track(dd, gd) if gd else 0
        wd, wb = word_from(dd, t, gd)
        kk = 44 / dd["metrics"]["cap_height"]
        x = 60 + (j % 2) * 420
        yy = y + 70 + (j // 2) * 100
        b.append(f'<path fill="{INK}" d="{affine(wd, kk, x - wb[0] * kk, yy)}"/>')
        b.append(text(label + (f", +{t} u" if t else ""), x, yy + 24, 12, mono=True, fill="#555555"))
    # spacing table
    tx, ty = 960, 520
    b.append(text("White between letters, font units", tx, ty, 16, weight=700))
    colx = (tx, tx + 70, tx + 180, tx + 280, tx + 400)
    for cx_, h_ in zip(colx, ("pair", "narrowest", "mean", "narrowest", "mean")):
        b.append(text(h_, cx_, ty + 30, 13, mono=True, fill="#555555"))
    b.append(text("track 0", colx[1], ty + 50, 13, mono=True, fill="#555555"))
    b.append(text(f"track +{info['track']}", colx[3], ty + 50, 13, mono=True, fill="#555555"))
    g0, g1 = pair_gaps(data, 0, info["glyph_d"]), pair_gaps(data, info["track"], info["glyph_d"])
    for i, ((pr, n0, m0), (_, n1, m1)) in enumerate(zip(g0, g1)):
        for cx_, v, f in zip(colx, (pr, f"{n0:.0f}", f"{m0:.0f}", f"{n1:.0f}", f"{m1:.0f}"),
                             ("#111111", RED if n0 < bar else "#111111", "#111111", "#111111", "#111111")):
            b.append(text(v, cx_, ty + 76 + i * 22, 13, mono=True, fill=f))
    # provenance and spelling
    py = 880
    src = data["source"]
    b.append(f'<path d="M60 {py - 30}H{W - 60}" stroke="#DDDDDD"/>')
    b.append(text("Provenance", 60, py, 15, weight=700))
    b.append(text(f'{src["family"]} · {src["version"]} · {FONT_FILE} · wght {num(data["axes"]["wght"], 0)} · SIL OFL 1.1 · '
                  f'Braille Institute · HarfBuzz ({", ".join(data["features"])})', 60, py + 24, 13, mono=True))
    b.append(text(f'Outlines frozen in {WORD_FONT}; one glyph redrawn (L). Data and lot codes: Atkinson Hyperlegible Mono (stage 6).',
                  60, py + 44, 13, mono=True))
    b.append(text("Spelling rule (proposal)", 60, py + 80, 15, weight=700))
    b.append(text("Wordmark: DALBOR, capitals, one word. Running text: Dalbor. No ® or ™ until a registration exists.", 60, py + 104, 14))
    b.append(text("Reproduce from the master files; never retype the name as a substitute for the wordmark.", 60, Hh - 30, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR wordmark", b)


def module_grid(x, y, cols, rows, k, op=0.18):
    g = "".join(f"M{num(x + i * k)} {num(y)}V{num(y + rows * k)}" for i in range(cols + 1)) + \
        "".join(f"M{num(x)} {num(y + j * k)}H{num(x + cols * k)}" for j in range(rows + 1))
    return f'<path d="{g}" stroke="{BLUE}" stroke-opacity="{op}" stroke-width="1" fill="none"/>'


def lockups_sheet():
    W, Hh = 1600, 1200
    u = M * LU
    g = symbol_geometry()
    b = header("Stage 5 · lockups on the symbol's module: horizontal and stacked (from generate.py)", W, Hh,
               status="PROPOSAL · AWAITING APPROVAL")
    hd, hw, hh = horizontal()
    km = 30
    ox, oy = 100, 200
    kk = km / u
    b.append(text("Horizontal (primary)", 60, 170, 16, weight=700))
    b.append(module_grid(ox, oy, math.ceil(hw / u), g["height"], km))
    b.append(f'<path fill="{INK}" d="{affine(hd, kk, ox, oy)}"/>')
    for r in (g["height"] - CAP_M, g["height"]):
        b.append(f'<path d="M{ox - 20} {oy + r * km}H{num(ox + hw * kk + 20)}" stroke="{RED}" stroke-dasharray="6 4"/>')
    b.append(dim_v(ox + hw * kk + 30, oy + (g["height"] - CAP_M) * km, oy + g["height"] * km, f"cap {CAP_M} m"))
    b.append(dim_v(ox - 30, oy, oy + g["height"] * km, f"{g['height']} m", right=False))
    b.append(dim_h(ox, ox + g["width"] * km, oy + g["height"] * km + 22, f"{g['width']} m"))
    b.append(dim_h(ox + g["width"] * km, ox + (g["width"] + GAP_M) * km, oy + g["height"] * km + 22, f"gap {GAP_M} m"))
    b.append(dim_h(ox, ox + hw * kk, oy - 16, f"{num(hw / u, 2)} m", below=False))
    b.append(text(f"The baseline is the symbol's ground line: the tail runs on into the name. Caps {CAP_M} m = half the symbol, "
                  f"so the symbol stays the larger element and its rows are not read as letters of the word.", 60, oy + g["height"] * km + 72, 14))
    # cap × gap study
    sy = 560
    b.append(text("Cap height and gap, same baseline", 60, sy, 16, weight=700))
    for j, (c, gp) in enumerate([(c, gp) for c in CAPS_TESTED for gp in GAPS_TESTED]):
        ld, lw, lh = horizontal(c, gp)
        k2 = 80 / lh
        x = 70 + (j % 2) * 760
        yy = sy + 30 + (j // 2) * 130
        b.append(f'<path fill="{INK}" d="{affine(ld, k2, x, yy)}"/>')
        chosen = (c, gp) == (CAP_M, GAP_M)
        b.append(text(f"cap {c} m · gap {gp} m" + ("  (chosen)" if chosen else ""), x, yy + 102, 12, mono=True,
                      fill="#111111" if chosen else "#555555"))
    b.append(text("Gap 2 m: the D joins the rows and the lockup reads as one string of bars. Cap 5 m: the word competes with the symbol.",
                  60, sy + 300, 14))
    # stacked
    ty = 900
    b.append(text("Stacked (square spaces: crate emboss, chest print, splash)", 60, ty, 16, weight=700))
    for j, c in enumerate(STACKS_TESTED):
        sd, sw, sh = stacked(c)
        k3 = 180 / sh
        x = 100 + j * 420
        b.append(f'<path fill="{INK}" d="{affine(sd, k3, x, ty + 20)}"/>')
        b.append(text(f"cap {c} m · gap {STACK_GAP_M} m · {num(sw / u, 2)} × {num(sh / u, 2)} m" + ("  (chosen)" if c == STACK_CAP_M else ""),
                      x, ty + 20 + sh * k3 + 22, 12, mono=True, fill="#111111" if c == STACK_CAP_M else "#555555"))
    b.append(text(f"Cap {STACK_CAP_M} m keeps the symbol dominant; the word is centred on the ink box.", 960, ty + 60, 14))
    b.append(text("Lockups are fixed artwork: reproduce from the master files, never re-compose.", 60, Hh - 24, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR lockups", b)


def thermal_dots_filter():
    """Drawn in dot units: 1 dot of bleed in total and isolated one-dot dropouts."""
    return ('<filter id="thermal5" x="-5%" y="-10%" width="110%" height="120%">'
            '<feMorphology operator="dilate" radius="0.5" in="SourceGraphic" result="bleed"/>'
            '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="4" result="noise"/>'
            '<feColorMatrix in="noise" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -30 23.5" result="holes"/>'
            '<feComposite in="bleed" in2="holes" operator="in"/></filter>')


def min_height(ratio, minimum, step):
    return step * math.ceil(minimum / ratio / step)


@functools.lru_cache(maxsize=None)
def lockup_minimums():
    d, box, info = word()
    u = M * LU
    bar = thinnest_bar(d, box)
    _, _, sh = stacked()
    thin_h = bar / info["cap"] * CAP_M / symbol_geometry()["height"]
    thin_s = bar / info["cap"] * STACK_CAP_M / (sh / u)
    return bar, thin_h, thin_s


def reduction5_sheet():
    W, Hh = 1600, 1080
    u = M * LU
    hd, hw, hh = horizontal()
    sd, sw, sh = stacked()
    bar, thin_h, thin_s = lockup_minimums()
    b = header("Stage 5 · reduction: lockups on screen and simulated 203 dpi direct thermal", W, Hh,
               status="PROPOSAL · AWAITING APPROVAL")
    b.append(f'<defs>{thermal_dots_filter()}</defs>')
    y = 190
    b.append(text("Screen, actual size (lockup height in px)", 60, y - 20, 16, weight=700))
    x = 70
    hmin = min_height(thin_h, 1.5, 8)
    for hpx in (16, 24, 32, 48):
        k = hpx / hh
        b.append(f'<path fill="{INK}" d="{affine(hd, k, x, y + 48 - hpx)}"/>')
        below = hpx < hmin
        b.append(text(str(hpx), x, y + 70, 11, mono=True, fill=RED if below else "#777777"))
        if below:
            b.append(text("below minimum", x, y + 86, 11, mono=True, fill=RED))
        x += hw * k + 40
    smin = min_height(thin_s, 1.5, 4)
    x, y2 = 70, y + 130
    for hpx in (48, 64, 96):
        k = hpx / sh
        b.append(f'<path fill="{INK}" d="{affine(sd, k, x, y2 + 96 - hpx)}"/>')
        below = hpx < smin
        b.append(text(str(hpx), x, y2 + 118, 11, mono=True, fill=RED if below else "#777777"))
        if below:
            b.append(text("below minimum", x, y2 + 134, 11, mono=True, fill=RED))
        x += sw * k + 50
    ty = 520
    b.append(text(f"Simulated 203 dpi direct thermal (1 dot = {DOT_MM} mm): 1 dot of bleed, isolated dropouts, ×5 with the dot grid",
                  60, ty - 20, 16, weight=700))
    for dots in (32, 40):
        k = dots / hh
        zoom = 5
        x = 70
        b.append(f'<rect x="{x - 10}" y="{ty}" width="{num(hw * k * zoom + 20)}" height="{dots * zoom + 20}" fill="#F7F7F2" stroke="#DDDDDD"/>')
        b.append(f'<g transform="translate({x} {ty + 10}) scale({zoom})"><g filter="url(#thermal5)"><path fill="{INK}" d="{affine(hd, k)}"/></g></g>')
        b.append(module_grid(x, ty + 10, math.ceil(hw * k), dots, zoom, op=0.2))
        ok = dots * thin_h >= MIN_DOTS
        b.append(text(f"{dots} dots = {num(dots * DOT_MM, 1)} mm tall · thinnest ink {num(dots * thin_h, 1)} dots: "
                      + ("passes" if ok else "fails") + f" the {MIN_DOTS}-dot rule", x, ty + dots * zoom + 44, 13, mono=True,
                      fill="#111111" if ok else RED))
        ty += dots * zoom + 80
    mx, my = 1010, 520
    b.append(text("Measured minimums (inputs for stage 6)", mx, my - 20, 16, weight=700))
    g = symbol_geometry()
    sym_ratio = g["gap"] / g["height"]                        # narrowest feature of the symbol: the 1 m paths
    rows = [("", "thinnest / H", "screen ≥ 1.5 px", f"thermal ≥ {MIN_DOTS} dots"),
            ("symbol", f"{num(sym_ratio, 3)} (path)", f"{min_height(sym_ratio, 1.5, 8)} px",
             f"{min_height(sym_ratio, MIN_DOTS, 8)} dots = {num(min_height(sym_ratio, MIN_DOTS, 8) * DOT_MM, 1)} mm"),
            ("horizontal", f"{num(thin_h, 3)}", f"{min_height(thin_h, 1.5, 8)} px",
             f"{min_height(thin_h, MIN_DOTS, 8)} dots = {num(min_height(thin_h, MIN_DOTS, 8) * DOT_MM, 1)} mm"),
            ("stacked", f"{num(thin_s, 3)}", f"{min_height(thin_s, 1.5, 4)} px",
             f"{min_height(thin_s, MIN_DOTS, 8)} dots = {num(min_height(thin_s, MIN_DOTS, 8) * DOT_MM, 1)} mm")]
    for j, r in enumerate(rows):
        for cx_, v in zip((mx, mx + 110, mx + 250, mx + 390), r):
            b.append(text(v, cx_, my + 14 + j * 24, 13, mono=True, fill="#555555" if j == 0 else "#111111"))
    b.append(text(f"H = lockup height (symbol height). Word: thinnest ink = the {bar} u bars, found on the outline.", mx, my + 130, 13))
    b.append(text("Symbol: its 1 m paths are the narrowest feature (white).", mx, my + 150, 13))
    b.append(text("Below a lockup's minimum, use the symbol alone.", mx, my + 170, 13, weight=700))
    b.append(text("Simulation only. A real print on the client's printer and media is pending.", 60, Hh - 24, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR lockup reduction", b)


def main5():
    d, box, info = word()
    assert min(n for _, n, _ in pair_gaps(info["data"], info["track"], info["glyph_d"])) >= thinnest_bar(d, box)
    hd, hw, hh = horizontal()
    sd, sw, sh = stacked()
    files = {"logotype/families.svg": family_sheet(),
             "masters/dalbor-wordmark.svg": mark_file(affine(d, 1, -box[0], -box[1]), box[2] - box[0], box[3] - box[1], "DALBOR wordmark."),
             "masters/dalbor-lockup-horizontal.svg": mark_file(hd, hw, hh, "DALBOR symbol and wordmark, horizontal."),
             "masters/dalbor-lockup-stacked.svg": mark_file(sd, sw, sh, "DALBOR symbol and wordmark, stacked."),
             "logotype/wordmark.svg": wordmark_sheet(),
             "logotype/lockups.svg": lockups_sheet(),
             "logotype/reduction.svg": reduction5_sheet()}
    for path in write(HERE, files):
        print(path)
    print("track", info["track"], "stem", info["stem"], "L", info["l"])


# =====================================================================
# STAGE 6 · system: colour, negatives, type, clear space, minimums (wordmark and lockups approved 2026-12-11, "si dale")
# =====================================================================
import base64  # noqa: E402

# ---- colour (OKLCH is the model; hex is derived) ----
PALETTE = [
    # role, name, OKLCH, noun from the brief
    ("ink", "Furrow", (0.24, 0.025, 50), "turned soil of the rows: the symbol's own subject"),
    ("paper", "Label white", None, "the thermal label stock; plain white, not cream"),
    ("signal", "Crate orange", (0.64, 0.17, 50), "hi-vis workwear and warehouse safety orange; unused in the sector map"),
]
RAMP_L = (0.97, 0.92, 0.84, 0.74, 0.64, 0.54, 0.44, 0.34)   # neutral ramp, hue of the soil, low chroma
RAMP_C, RAMP_H = 0.010, 50


def ramp_c(L):
    """Chroma tapers toward white (rule from references/colour.md §3): 0.010 in the middle, 0.003 at L 0.97."""
    return round(RAMP_C - (RAMP_C - 0.003) * max(0.0, (L - 0.64) / (0.97 - 0.64)), 4)
DARK = dict(ground=(0.19, 0.02, 50), text=(0.93, 0.008, 50), signal=(0.72, 0.15, 52))
STATUS = [("success", (0.52, 0.13, 145)), ("warning", (0.82, 0.15, 90)), ("error", (0.52, 0.18, 25)), ("info", (0.52, 0.12, 250))]
SECTOR = [  # site, colours read from the site's CSS with Firecrawl branding (2026-12-11), main first
    ("TE-FOOD", ["#3FB8C4", "#FFD91E"]), ("FoodLogiQ (Trustwell)", ["#003F70", "#00B9BB"]),
    ("Farmforce", ["#F8BC28", "#0B2534"]), ("Agricolus", ["#546F54", "#65BC7B"]),
    ("Cropin", ["#04A5D9", "#B8FF5A"]), ("iFoodDS", ["#518D6F", "#24788F"]),
    ("TELUS Agriculture (Muddy Boots)", ["#2B8000", "#4B286D"]), ("Trace One", ["#48D597", "#003349"])]
CVD = {"protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
       "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
       "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900))}


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _enc(c):
    c = min(1.0, max(0.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def rgb_hex(rgb):
    return "#" + "".join(f"{round(_enc(c) * 255):02X}" for c in rgb)


def from_oklch(L, C, hdeg):
    a, b = C * math.cos(math.radians(hdeg)), C * math.sin(math.radians(hdeg))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return rgb_hex((4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
                    -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
                    -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_))


def oklab(h):
    r, g, b = (_lin(c) for c in hex_rgb(h))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def oklch_of(h):
    L, A, B = oklab(h)
    return round(L, 3), round(math.hypot(A, B), 3), round(math.degrees(math.atan2(B, A)) % 360)


def lum(h):
    r, g, b = (_lin(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    ya, yb = sorted((lum(a), lum(b)))
    return (yb + 0.05) / (ya + 0.05)


def simulate(h, kind):
    r, g, b = (_lin(c) for c in hex_rgb(h))
    m = CVD[kind]
    return rgb_hex(tuple(sum(m[i][j] * v for j, v in enumerate((r, g, b))) for i in range(3)))


def delta_e(a, b):
    return math.dist(oklab(a), oklab(b))


def colours():
    c = {}
    for role, name, lch, _ in PALETTE:
        c[role] = from_oklch(*lch) if lch else "#FFFFFF"
    c["black"] = "#000000"
    for i, L in enumerate(RAMP_L):
        c[f"neutral-{i + 1}"] = from_oklch(L, ramp_c(L), RAMP_H)
    for k, v in DARK.items():
        c[f"dark-{k}"] = from_oklch(*v)
    for k, v in STATUS:
        c[f"status-{k}"] = from_oklch(*v)
    return c


def contrast_pairs():
    c = colours()
    pairs = [("ink", "paper", 4.5, "text"), ("ink", "signal", 4.5, "text on the signal"),
             ("signal", "paper", 3.0, "graphics, large areas (not text)"), ("neutral-6", "paper", 4.5, "captions"),
             ("dark-text", "dark-ground", 4.5, "dark UI text"), ("dark-signal", "dark-ground", 3.0, "dark UI graphics"),
             ("paper", "ink", 4.5, "negative files on ink")]
    return [(a, b, ratio(c[a], c[b]), need, use) for a, b, need, use in pairs]


def cvd_check():
    """Pairs that must stay distinct: ink/paper, ink/signal, signal/paper. ΔE_OK in each simulation."""
    c = colours()
    out = []
    for a, b in (("ink", "signal"), ("signal", "paper"), ("ink", "paper")):
        out.append((a, b, {k: delta_e(simulate(c[a], k), simulate(c[b], k)) for k in CVD}))
    return out


# ---- negative: an optical variant, not an inverted copy ----
NEG_DELTA_M = 0.0625  # each edge of the symbol moves in by 1/16 m (3% of the 2 m row per side): light on dark spreads
NEG_FONT = "outlines/dalbor_atkinson-next-650.json"     # the word drops from wght 700 to 650 for the same reason


def neg_word_args():
    return NEG_FONT, word()[2]["track"]


def furrow_offset_d(dl, n, rw, gap, ends, turn, out, h=ROWS_H):
    """furrow_d with every edge moved inwards by dl (modules). dl = 0 gives the master."""
    d = ""
    for i in range(n - 1):
        x = i * (rw + gap)
        d += f"M{x + dl} {dl}H{x + rw - dl}V{h - dl}H{x + dl}Z"
    x = (n - 1) * (rw + gap)
    cy, cx = h - turn, x + turn
    inner, outer = turn - rw + dl, turn - dl
    d += (f"M{x + dl} {dl}H{x + rw - dl}V{cy}A{inner} {inner} 0 0 0 {cx} {cy + inner}"
          f"H{out - dl}V{h - dl}H{cx}A{outer} {outer} 0 0 1 {x + dl} {cy}Z")
    return d


def symbol_neg_d(k=M):
    return scale_d(furrow_offset_d(NEG_DELTA_M, **SYM), k)


def mark_file_c(d, w, h, desc, colour, ground=None):
    body = []
    if ground:
        pass                                   # negatives ship without a ground: the ground is the layout's
    body.append(f'<path fill="{colour}" d="{d}"/>')
    return svg_doc(f"0 0 {num(w)} {num(h)}", "DALBOR", body, desc=desc).replace(
        'aria-labelledby="title desc"', 'aria-labelledby="dalbor-title dalbor-desc"').replace(
        'id="title"', 'id="dalbor-title"').replace('id="desc"', 'id="dalbor-desc"')


def max_node_delta(d1, d2):
    a = [seg.end for sub in parse_path(d1) for seg in sub.segments]
    b = [seg.end for sub in parse_path(d2) for seg in sub.segments]
    if len(a) != len(b):
        return None
    return max(abs(p - q) for p, q in zip(a, b))


# ---- clear space ----
X_NAME = "X = one row of the symbol (2 m)"
CLEAR_IDEAL_X = 2     # in X, from the ink on every side
CLEAR_MIN_X = 1


def x_units(file_height_m):
    """X in modules for any file: one row = 2 m of the symbol at its height in that file."""
    return symbol_geometry()["row"]


# ---- type ----
TYPE_STYLES = [  # role, family, weight, size/leading per medium, tracking, features
    ("Display", "Atkinson Hyperlegible Next", 700, "32/36 px · 24/28 pt", "−1%", "lnum"),
    ("Heading", "Atkinson Hyperlegible Next", 700, "20/26 px · 14/18 pt", "0", "lnum"),
    ("Body", "Atkinson Hyperlegible Next", 400, "16/24 px · 10/14 pt", "0", "—"),
    ("Label caps", "Atkinson Hyperlegible Next", 700, "12/16 px · 8/10 pt", "+6%", "case"),
    ("Data, lot codes", "Atkinson Hyperlegible Mono", 500, "14/20 px · 9/12 pt", "0", "fixed width, slashed zero"),
    ("Thermal label", "Atkinson Hyperlegible Next / Mono", 700, "cap ≥ 2.5 mm (20 dots: bars ≥ 3 dots)", "+2%", "positive only"),
]
FALLBACK = "'Atkinson Hyperlegible Next', Verdana, 'Segoe UI', Arial, sans-serif"
FALLBACK_MONO = "'Atkinson Hyperlegible Mono', Menlo, Consolas, 'Courier New', monospace"


def font_face():
    return ("<style>@font-face{font-family:'AHN';src:url('../fonts/AtkinsonHyperlegibleNext%5Bwght%5D.ttf')}"
            "@font-face{font-family:'AHM';src:url('../fonts/AtkinsonHyperlegibleMono%5Bwght%5D.ttf')}"
            ".n{font-family:'AHN',Verdana,sans-serif}.m{font-family:'AHM',Menlo,monospace}</style>")


def t(s_, x, y, size, cls="n", weight=400, fill=None, anchor="start", extra=""):
    from xml.sax.saxutils import escape
    return (f'<text class="{cls}" x="{num(x)}" y="{num(y)}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill or colours()["ink"]}" text-anchor="{anchor}"{extra}>{escape(s_)}</text>')


# ---- sheets ----
def colour_sheet():
    W, Hh = 1600, 1640
    c = colours()
    b = header("Stage 6 · colour: roles, contrast, colour-vision check, sector map and value matrix (from generate.py)", W, Hh,
               status="PROPOSED · PRINT VALUES PENDING")
    # swatches
    y = 160
    b.append(text("Roles", 60, y, 18, weight=700))
    for i, (role, name, lch, noun) in enumerate(PALETTE):
        x = 60 + i * 300
        hx = c[role]
        L, C, H_ = oklch_of(hx)
        b.append(f'<rect x="{x}" y="{y + 20}" width="270" height="150" fill="{hx}" stroke="#CCCCCC"/>')
        b.append(text(f"{name} · {role}", x, y + 196, 15, weight=700))
        b.append(text(f"{hx} · oklch {L} {C} {H_}", x, y + 216, 13, mono=True))
        for j, line in enumerate(wrap(noun, 38)):
            b.append(text(line, x, y + 236 + j * 18, 12.5, fill="#555555"))
    # ramp
    rx, ry = 980, y + 20
    b.append(text("Neutral ramp (soil hue; chroma 0.010, tapering to 0.003 at the light end)", rx, y, 15, weight=700))
    for i, L in enumerate(RAMP_L):
        hx = c[f"neutral-{i + 1}"]
        b.append(f'<rect x="{rx + i * 68}" y="{ry}" width="64" height="70" fill="{hx}"/>')
        b.append(text(f"{i + 1}", rx + i * 68 + 4, ry + 86, 11, mono=True))
        b.append(text(hx, rx + i * 68 + 4, ry + 100, 9.5, mono=True, fill="#555555"))
    b.append(text("Status (dashboard only, always with icon and label; never the signal)", rx, ry + 140, 13, weight=700))
    for i, (k, v) in enumerate(STATUS):
        b.append(f'<rect x="{rx + i * 136}" y="{ry + 152}" width="128" height="34" fill="{c["status-" + k]}"/>')
        b.append(text(f"{k} {c['status-' + k]}", rx + i * 136, ry + 202, 11, mono=True))
    # contrast table
    cy = 470
    b.append(text("Contrast (WCAG 2.2 ratio, measured from the hex values)", 60, cy, 15, weight=700))
    for i, (a, bb, r, need, use) in enumerate(contrast_pairs()):
        yy = cy + 26 + i * 24
        ok = r >= need
        b.append(f'<rect x="60" y="{yy - 14}" width="34" height="18" fill="{c[bb]}" stroke="#CCCCCC"/>'
                 f'<rect x="68" y="{yy - 10}" width="18" height="10" fill="{c[a]}"/>')
        b.append(text(f"{a} on {bb}", 104, yy, 13, mono=True))
        b.append(text(f"{r:.2f}:1", 340, yy, 13, mono=True, fill="#111111" if ok else RED))
        b.append(text(f"needs {need}:1 · {use}", 430, yy, 13, fill="#555555"))
    # CVD
    vx = 860
    b.append(text("Colour-vision simulation (Machado 2009, severity 1.0)", vx, cy, 15, weight=700))
    roles = ["ink", "signal", "paper"]
    for j, kind in enumerate(["normal"] + list(CVD)):
        yy = cy + 20 + j * 38
        b.append(text(kind, vx, yy + 22, 12, mono=True))
        for i, role in enumerate(roles):
            hx = c[role] if kind == "normal" else simulate(c[role], kind)
            b.append(f'<rect x="{vx + 120 + i * 64}" y="{yy}" width="60" height="30" fill="{hx}" stroke="#CCCCCC"/>')
    for i, (a, bb, d) in enumerate(cvd_check()):
        worst = min(d.values())
        b.append(text(f"{a}/{bb}: ΔE_OK min {worst:.2f} (needs ≥ 0.10)", vx + 340, cy + 44 + i * 26, 12.5, mono=True,
                      fill="#111111" if worst >= 0.10 else RED))
    # sector map
    my = 740
    b.append(text("Sector map: main site colours of 8 traceability and agri-software firms (Firecrawl branding, 2026-12-11)", 60, my, 15, weight=700))
    px0, py0, pw, ph = 100, my + 30, 760, 300
    b.append(f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="none" stroke="#CCCCCC"/>')
    for hh_ in range(0, 361, 60):
        b.append(text(f"{hh_}°", px0 + pw * hh_ / 360, py0 + ph + 18, 11, "middle", mono=True, fill="#777777"))
    for ll in (0.2, 0.5, 0.8):
        b.append(text(f"L {ll}", px0 - 8, py0 + ph * (1 - ll) + 4, 11, "end", mono=True, fill="#777777"))
    b.append(text("hue (OKLCH)", px0 + pw / 2, py0 + ph + 36, 11, "middle", mono=True, fill="#777777"))
    for site, cols in SECTOR:
        for k_, hx in enumerate(cols):
            L, C, H_ = oklch_of(hx)
            r_ = 9 if k_ == 0 else 6
            b.append(f'<circle cx="{num(px0 + pw * H_ / 360)}" cy="{num(py0 + ph * (1 - L))}" r="{r_}" fill="{hx}" stroke="#555555" stroke-width="0.8"/>')
    for role in ("ink", "signal"):
        L, C, H_ = oklch_of(c[role])
        xx, yy = px0 + pw * H_ / 360, py0 + ph * (1 - L)
        b.append(f'<rect x="{num(xx - 10)}" y="{num(yy - 10)}" width="20" height="20" fill="{c[role]}" stroke="{RED}" stroke-width="2.5"/>')
        b.append(text(f"DALBOR {role}", xx + 16, yy + 5, 12, weight=700, fill=RED))
    notes = ["Greens: 5 of 8. Teal, cyan or blue: 6 of 8. Navy: 3. Yellow: 2.",
             "Orange: none. Dark warm brown: none.",
             "DALBOR takes the empty warm side: soil for the ink,",
             "crate orange for the one signal.",
             "Circles: large = main colour, small = second colour.",
             "Squares: DALBOR."]
    for i, n_ in enumerate(notes):
        b.append(text(n_, 920, my + 60 + i * 22, 13.5))
    # value matrix
    vy = 1130
    b.append(text("Value matrix: which file and colour on which ground (horizontal lockup shown)", 60, vy, 15, weight=700))
    grounds = [("White", c["paper"], "positive, Furrow ink", c["ink"], False),
               ("Light (neutral 1–3)", c["neutral-2"], "positive, Furrow ink", c["ink"], False),
               ("Medium (neutral 4–5)", c["neutral-5"], "positive, Furrow ink", c["ink"], False),
               ("Dark (Furrow, neutral 7–8)", c["ink"], "negative, Label white", c["paper"], True),
               ("Crate orange", c["signal"], "positive, Furrow ink", c["ink"], False),
               ("Photograph (stand-in)", None, "negative on a Furrow plate", c["paper"], True)]
    hd, hw, hh = horizontal()
    nd, nw, nh = horizontal(negative=True)
    for i, (name, gcol, rule, mcol, neg) in enumerate(grounds):
        x = 60 + (i % 3) * 500
        yy = vy + 24 + (i // 3) * 220
        if gcol:
            b.append(f'<rect x="{x}" y="{yy}" width="470" height="150" fill="{gcol}" stroke="#CCCCCC"/>')
        else:
            b.append(f'<defs><filter id="photo" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="9"/>'
                     f'<feColorMatrix values="0.6 0 0 0 0.25  0.5 0.2 0 0 0.25  0.2 0.2 0 0 0.12  0 0 0 0 1"/></filter></defs>'
                     f'<rect x="{x}" y="{yy}" width="470" height="150" filter="url(#photo)"/>')
            b.append(f'<rect x="{x + 40}" y="{yy + 35}" width="300" height="80" fill="{c["ink"]}"/>')
        k = 50 / hh
        dd = nd if neg else hd
        ox = x + 60 if gcol else x + 60
        b.append(f'<path fill="{mcol}" d="{affine(dd, k, ox, yy + 50)}"/>')
        b.append(text(name, x, yy + 172, 13.5, weight=700))
        b.append(text(rule, x, yy + 190, 12.5, fill="#555555"))
    b.append(text("Never: the signal as the logo colour; the positive on dark grounds; the logo straight on a busy photo; the negative "
                  "recoloured from the positive. One ink (thermal, emboss, stamp): black or the single ink available, positive only.",
                  60, Hh - 30, 12.5, fill="#555555"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR colour", b)


def wrap(s_, n):
    out, line = [], ""
    for w in s_.split():
        if len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


def negative_sheet():
    W, Hh = 1600, 760
    c = colours()
    b = header("Stage 6 · negative files: an optical variant, not an inverted copy", W, Hh, status="PROPOSED · AWAITING APPROVAL")
    g = symbol_geometry()
    for j, (label, dpos, dneg) in enumerate((("symbol", symbol_d(), symbol_neg_d()),)):
        pass
    # large comparison on Furrow: left = positive recoloured (wrong), right = negative file (right)
    y = 170
    for i, (lab, d_, col) in enumerate((("Positive recoloured white (not to use)", symbol_d(), c["paper"]),
                                        (f"Negative file: edges in by {num(NEG_DELTA_M, 4)} m (1/16 m)", symbol_neg_d(), c["paper"]),
                                        ("Positive on white, for reference", symbol_d(), c["ink"]))):
        x = 60 + i * 500
        ground = c["ink"] if i < 2 else c["paper"]
        b.append(f'<rect x="{x}" y="{y}" width="460" height="320" fill="{ground}" stroke="#CCCCCC"/>')
        k = 240 / (g["height"] * M)
        b.append(f'<path fill="{col}" d="{affine(d_, k, x + 70, y + 40)}"/>')
        b.append(text(lab, x, y + 345, 13.5, weight=700 if i == 1 else 400))
    # small sizes
    sy = 600
    b.append(text("At 32 · 24 · 16 px on Furrow: positive recoloured (left of each pair) and negative file (right)", 60, sy - 20, 14, weight=700))
    b.append(f'<rect x="60" y="{sy}" width="900" height="100" fill="{c["ink"]}"/>')
    x = 100
    for hpx in (32, 24, 16):
        for j, d_ in enumerate((symbol_d(), symbol_neg_d())):
            k = hpx / (g["height"] * M)
            b.append(f'<path fill="{c["paper"]}" d="{affine(d_, k, x, sy + 56 - hpx)}"/>')
            b.append(text(("pos." if j == 0 else "neg.") + f" {hpx}", x, sy + 84, 11, mono=True, fill=c["neutral-3"]))
            x += max(g["width"] * k, 40) + 40
        x += 60
    b.append(text(f"The word in negative files is outlined from wght 650 instead of 700, same tracking (+{word()[2]['track']} u).",
                  1000, sy + 20, 13))
    b.append(text("Judged on screen. On dark fabric and banners the delta is to confirm on a printed sample.", 1000, sy + 42, 13, fill="#555555"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR negative", b)


def type_sheet():
    W, Hh = 1600, 1300
    c = colours()
    b = [font_face()] + header("Stage 6 · typography: one family for reading and data, with a fallback (from generate.py)", W, Hh,
                               status="PROPOSED · AWAITING APPROVAL")
    y = 170
    b.append(text("Job sheet", 60, y, 16, weight=700))
    jobs = ["Grower, tablet in sun with gloves: 16–20 px, high contrast, large targets",
            "Warehouse: thermal labels 203 dpi, read at 2 m, lot codes that must not be misread (0/O, 1/I/l, 5/S, 8/B)",
            "Buyer and auditor: dense dashboards and PDF audits, tabular figures",
            "Consumer: 2-second phone read after a QR scan",
            "Languages: English, German, French and Spanish names, units and dates",
            "Who sets it: the client's staff in Google Docs and Word, so the family must be free and installable"]
    for i, j_ in enumerate(jobs):
        b.append(text("· " + j_, 60, y + 28 + i * 22, 13.5))
    sy = 360
    b.append(t("Lot 24-0711-B · Tomates de rama · Grower: Finca Los Álamos", 60, sy, 34, weight=700))
    b.append(t("Harvested 11.07.2026 05:40 · Cold chain 2.1–4.0 °C · 3 handovers, 0 breaks", 60, sy + 40, 20))
    b.append(t("Each lot is followed from the plot to the shop: grower, harvest date, treatments, warehouses, trucks and temperature, "
               "recorded once and never edited.", 60, sy + 76, 16))
    b.append(t("Ernte · Lieferkette · Kühlkette  ·  Récolte · Entrepôt · Traçabilité  ·  Cosecha · Almacén · Año", 60, sy + 104, 16))
    b.append(t("LOT 0O 1Il 5S 8B 2Z", 60, sy + 170, 40, cls="m", weight=500))
    b.append(t("(01)08412345678905(10)24-0711-B(13)260711", 60, sy + 210, 20, cls="m", weight=500))
    b.append(text("Atkinson Hyperlegible Mono: slashed zero, I with serifs, l with a tail; the lot code cannot be misread.", 60, sy + 236, 13, fill="#555555"))
    b.append(t("0123456789  0123456789", 900, sy + 170, 30, weight=700))
    b.append(text("Next 700 figures (proportional) beside Mono (fixed width) for tables", 900, sy + 196, 13, fill="#555555"))
    # style table
    ty = 700
    b.append(text("Styles", 60, ty, 16, weight=700))
    cols = (60, 250, 560, 640, 900, 1000)
    for cx_, h_ in zip(cols, ("Role", "Family", "Weight", "Size / leading (screen · print)", "Tracking", "Features")):
        b.append(text(h_, cx_, ty + 28, 12.5, mono=True, fill="#555555"))
    for i, (role, fam, wgt, size, tr, feat) in enumerate(TYPE_STYLES):
        yy = ty + 54 + i * 26
        for cx_, v in zip(cols, (role, fam, str(wgt), size, tr, feat)):
            b.append(text(v, cx_, yy, 13))
    # samples per style
    ex = 1180
    b.append(t("Display 32", ex, ty + 50, 32, weight=700))
    b.append(t("Heading 20", ex, ty + 84, 20, weight=700))
    b.append(t("Body 16 for reading", ex, ty + 110, 16))
    b.append(t("LABEL CAPS 12", ex, ty + 134, 12, weight=700, extra=' letter-spacing="0.72"'))
    b.append(t("24-0711-B · 14", ex, ty + 160, 14, cls="m", weight=500))
    py = 1000
    b.append(text("Licence and files", 60, py, 16, weight=700))
    lic = ["Atkinson Hyperlegible Next 2.001 and Atkinson Hyperlegible Mono, Braille Institute, SIL OFL 1.1: free to use, embed, print, "
           "and redistribute; no Reserved Font Name to rename.",
           "Files and licence texts: fonts/. Also on Google Fonts, so staff can install it or pick it in Google Docs.",
           f"Fallback (no font installed): {FALLBACK}. Data: {FALLBACK_MONO}.",
           "Wordmark is artwork from outlines (masters/); never retype DALBOR in the reading face."]
    for i, l_ in enumerate(lic):
        b.append(text(l_, 60, py + 28 + i * 22, 13.5))
    b.append(text("Live text on this sheet uses the font files in fonts/; if they fail to load, the fallback shows in Verdana.", 60, Hh - 30, 12, fill="#777777"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR type", b)


def clear_space_sheet():
    W, Hh = 1600, 1100
    c = colours()
    u = M * LU
    g = symbol_geometry()
    X = g["row"]
    b = header(f"Stage 6 · clear space and minimum sizes. {X_NAME}; ideal {CLEAR_IDEAL_X}X, minimum {CLEAR_MIN_X}X, from the ink",
               W, Hh, status="PROPOSED · AWAITING APPROVAL")
    km = 12

    def zone(d_, w, h, x, y, label):
        k = km / u
        out = []
        for mult, col, op in ((CLEAR_IDEAL_X, BLUE, 0.10), (CLEAR_MIN_X, RED, 0.12)):
            pad = mult * X * km
            out.append(f'<rect x="{num(x - pad)}" y="{num(y - pad)}" width="{num(w * k + 2 * pad)}" height="{num(h * k + 2 * pad)}" '
                       f'fill="{col}" fill-opacity="{op}" stroke="{col}" stroke-dasharray="5 4"/>')
        out.append(f'<path fill="{c["ink"]}" d="{affine(d_, k, x, y)}"/>')
        pad = CLEAR_IDEAL_X * X * km
        out.append(f'<rect x="{num(x)}" y="{num(y - pad - 22)}" width="{num(X * km)}" height="8" fill="{RED}"/>')
        out.append(text("X", x + X * km + 6, y - pad - 14, 12, mono=True, fill=RED))
        out.append(text(label, x - pad, y + h * k + pad + 22, 13, weight=700))
        return out
    hd, hw, hh = horizontal()
    sd, sw, sh = stacked()
    b.insert(0, font_face())
    b += zone(symbol_d(u), g["width"] * u, g["height"] * u, 120, 280, "Symbol")
    b += zone(hd, hw, hh, 430, 280, "Horizontal lockup")
    b += zone(sd, sw, sh, 1110, 280, "Stacked lockup")
    b.append(text(f"Blue: ideal {CLEAR_IDEAL_X}X. Red: minimum {CLEAR_MIN_X}X. X is one row of the symbol in the file being used, "
                  "measured from the ink (the files have no built-in margin).", 60, 166, 13.5))

    # neighbours at the minimum
    ny = 620
    nx = 60
    b.append(text("At the minimum (1X): beside a QR quiet zone, a page edge and a line of text", nx, ny - 20, 14, weight=700))
    k = 60 / hh
    X_px = X * M * LU * k
    b.append(f'<rect x="{nx}" y="{ny}" width="780" height="190" fill="#FFFFFF" stroke="#999999"/>')
    lx, ly = nx + X_px, ny + X_px
    b.append(f'<path fill="{c["ink"]}" d="{affine(hd, k, lx, ly)}"/>')
    qx = lx + hw * k + X_px
    qr, qz = qr_placeholder(qx + 4 * 4, ny + X_px + 16, 100)
    b.append(qr)
    b.append(t("Lot 24-0711-B · harvested 11.07.2026", lx, ly + 60 + X_px + 16, 16))
    b.append(text("edge", nx + 4, ny + 14, 10, mono=True, fill="#999999"))
    b.append(text("The QR keeps its own 4-module quiet zone (dashed); the logo's clear space may touch it, never overlap.",
                  nx, ny + 216, 12.5, fill="#555555"))
    # minimums table
    my = 900
    bar, thin_h, thin_s = lockup_minimums()
    sym_ratio = g["gap"] / g["height"]
    rows = [("File", "Measured as", "Screen", "Thermal 203 dpi", "Print / emboss", "Below the minimum"),
            ("Symbol", "ink height", f"{min_height(sym_ratio, 1.5, 8)} px", f"{num(min_height(sym_ratio, MIN_DOTS, 8) * DOT_MM, 1)} mm",
             "6 mm (to test)", "not used smaller"),
            ("Horizontal lockup", "ink height", f"{min_height(thin_h, 1.5, 8)} px", f"{num(min_height(thin_h, MIN_DOTS, 8) * DOT_MM, 1)} mm",
             "8 mm (to test)", "symbol alone"),
            ("Stacked lockup", "ink height", f"{min_height(thin_s, 1.5, 4)} px", f"{num(min_height(thin_s, MIN_DOTS, 8) * DOT_MM, 1)} mm",
             "20 mm (to test)", "horizontal or symbol"),
            ("Negative files", "ink height", "not measured yet", "not used (thermal is positive only)", "to test", "positive on a plate")]
    cols = (60, 260, 420, 560, 760, 960)
    b.append(text("Minimum sizes (rules)", 60, my - 20, 15, weight=700))
    for j, r in enumerate(rows):
        for cx_, v in zip(cols, r):
            b.append(text(v, cx_, my + 10 + j * 24, 13, mono=j == 0, weight=700 if j == 0 else 400,
                          fill="#555555" if j == 0 else "#111111"))
    b.append(text("Screen and thermal values come from measurement (thinnest ink ≥ 1.5 px; ≥ 3 dots). Print and emboss values are "
                  "starting points marked 'to test' until a sample is printed or moulded.", 60, Hh - 30, 12.5, fill="#555555"))
    return svg_doc(f"0 0 {W} {Hh}", "DALBOR clear space and minimums", b)


def brand_json(files):
    c = colours()
    bar, thin_h, thin_s = lockup_minimums()
    g = symbol_geometry()
    sym_ratio = g["gap"] / g["height"]
    hd, hw, hh = horizontal()
    nd, nw, nh = horizontal(negative=True)
    sd, sw, sh = stacked()
    snd, snw, snh = stacked(negative=True)
    delta_sym = max_node_delta(symbol_d(), symbol_neg_d())
    data = {
        "brand": "dalbor", "name": "DALBOR", "version": "0.6", "status": "proposal; stage 6 awaiting client approval",
        "id_prefix": "dalbor-",
        "spelling": "DALBOR in the wordmark; Dalbor in running text; no ® or ™ until a registration exists",
        "unit": {"name": "m", "viewbox_units": M, "defined_by": "1/8 of the symbol's height", "lockup_viewbox_units": M * LU},
        "clear_space_X": {"X": "one row of the symbol (2 m)", "ideal": CLEAR_IDEAL_X, "minimum": CLEAR_MIN_X, "measured_from": "ink, every side"},
        "palette": {"ink": c["ink"], "paper": c["paper"], "black": c["black"], "signal": c["signal"]},
        "palette_spec": [{"role": role, "name": name, "hex": c[role], "oklch": list(oklch_of(c[role])), "noun": noun,
                          "cmyk": None, "spot": None, "status": "proposed; print values pending a drawdown on the real stock"}
                         for role, name, _, noun in PALETTE],
        "neutral_ramp": {f"neutral-{i + 1}": c[f"neutral-{i + 1}"] for i in range(len(RAMP_L))},
        "dark": {k: c[f"dark-{k}"] for k in DARK},
        "status_colours": {k: c[f"status-{k}"] for k, _ in STATUS},
        "contrast": [{"fg": a, "bg": b_, "ratio": round(r, 2), "needs": need, "use": use} for a, b_, r, need, use in contrast_pairs()],
        "type": [
            {"role": "wordmark source", "family": "Atkinson Hyperlegible Next", "version": "Version 2.001", "license": "OFL-1.1",
             "axes": {"wght": 700}, "modified": "L redrawn with the symbol's turn; tracking +%d u" % word()[2]["track"]},
            {"role": "reading and UI", "family": "Atkinson Hyperlegible Next", "license": "OFL-1.1", "file": "fonts/AtkinsonHyperlegibleNext[wght].ttf",
             "fallback": FALLBACK},
            {"role": "data and lot codes", "family": "Atkinson Hyperlegible Mono", "license": "OFL-1.1",
             "file": "fonts/AtkinsonHyperlegibleMono[wght].ttf", "fallback": FALLBACK_MONO}],
        "styles": [dict(zip(("role", "family", "weight", "size", "tracking", "features"), s_)) for s_ in TYPE_STYLES],
        "minimums": {
            "symbol": {"screen_px": min_height(sym_ratio, 1.5, 8), "thermal_mm": min_height(sym_ratio, MIN_DOTS, 8) * DOT_MM},
            "lockup-horizontal": {"screen_px": min_height(thin_h, 1.5, 8), "thermal_mm": min_height(thin_h, MIN_DOTS, 8) * DOT_MM,
                                  "fallback": "symbol"},
            "lockup-stacked": {"screen_px": min_height(thin_s, 1.5, 4), "thermal_mm": min_height(thin_s, MIN_DOTS, 8) * DOT_MM,
                               "fallback": "lockup-horizontal or symbol"}},
        "files": {},
        "variants": {"negative": {"optical_delta": f"symbol edges in by {NEG_DELTA_M} m; word from wght 650",
                                  "reason": "light on dark spreads (irradiation)"}},
    }
    mins = data["minimums"]
    for path in files:
        if not path.startswith("masters/"):
            continue
        name = path.split("/")[1]
        mark = "symbol" if "symbol" in name else ("wordmark" if "wordmark" in name else
                                                  "lockup-horizontal" if "horizontal" in name else "lockup-stacked")
        entry = {"role": "negative" if "negative" in name else "master", "mark": mark}
        if mark in mins:
            entry["min_size"] = mins[mark]["screen_px"]
        if "negative" in name:
            master = path.replace("-negative", "")
            pos = {"symbol": symbol_d(), "lockup-horizontal": hd, "lockup-stacked": sd}.get(mark)
            neg = {"symbol": symbol_neg_d(), "lockup-horizontal": nd, "lockup-stacked": snd}.get(mark)
            delta = max_node_delta(pos, neg) if pos else None
            entry["optical_variant"] = {"of": master, "max_delta": round((delta or 0) + 0.5, 1),
                                        "reason": data["variants"]["negative"]["optical_delta"]}
        if "-furrow" in name:
            entry["role"] = "master"
        data["files"][path] = entry
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def main6():
    c = colours()
    g = symbol_geometry()
    u = M * LU
    hd, hw, hh = horizontal()
    nd, nw, nh = horizontal(negative=True)
    sd, sw, sh = stacked()
    snd, snw, snh = stacked(negative=True)
    files = {
        "masters/dalbor-symbol-negative.svg": mark_file_c(symbol_neg_d(), g["width"] * M, g["height"] * M,
                                                          "DALBOR symbol, negative (for dark grounds).", c["paper"]),
        # negatives keep the positive's viewBox, so swapping files never moves a layout
        "masters/dalbor-lockup-horizontal-negative.svg": mark_file_c(nd, hw, hh, "DALBOR horizontal lockup, negative.", c["paper"]),
        "masters/dalbor-lockup-stacked-negative.svg": mark_file_c(snd, sw, sh, "DALBOR stacked lockup, negative.", c["paper"]),
        "masters/dalbor-symbol-furrow.svg": mark_file_c(symbol_d(), g["width"] * M, g["height"] * M, "DALBOR symbol in Furrow.", c["ink"]),
        "masters/dalbor-lockup-horizontal-furrow.svg": mark_file_c(hd, hw, hh, "DALBOR horizontal lockup in Furrow.", c["ink"]),
        "masters/dalbor-lockup-stacked-furrow.svg": mark_file_c(sd, sw, sh, "DALBOR stacked lockup in Furrow.", c["ink"]),
        "system/colour.svg": colour_sheet(),
        "system/negative.svg": negative_sheet(),
        "system/type.svg": type_sheet(),
        "system/clear-space.svg": clear_space_sheet(),
    }
    allfiles = list(files) + ["masters/dalbor-symbol.svg", "masters/dalbor-wordmark.svg",
                              "masters/dalbor-lockup-horizontal.svg", "masters/dalbor-lockup-stacked.svg"]
    files["brand.json"] = brand_json(allfiles)
    for path in write(HERE, files):
        print(path)
    for a, b_, r, need, use in contrast_pairs():
        print(f"{a:>12} on {b_:<12} {r:5.2f}  needs {need}")
    for a, b_, d in cvd_check():
        print(a, b_, {k: round(v, 3) for k, v in d.items()})


# =====================================================================
# STAGE 7 · applications (system approved by client 2026-12-11, "continua")
# =====================================================================
from xml.sax.saxutils import escape as _esc  # noqa: E402

DPMM = 8              # 203 dpi direct thermal: 8 dots per mm
SAMPLE = dict(lot="24-0711-B", product_es="Tomate en rama", product_en="Vine tomatoes", grower="Finca Los Álamos",
              coop="Cooperativa Campo Sur", origin="ES · Almería", harvest="11.07.2026", net="5 kg", cls="Cat. I",
              gtin="08412345678905", sscc="384123450000000018", temp="2.1–4.0 °C", ggn="4049929000000")


def tt(s_, x, y, size, weight=400, mono=False, fill="#000000", anchor="start", spacing=None):
    fam = "'AHM',Menlo,monospace" if mono else "'AHN',Verdana,sans-serif"
    ls = f' letter-spacing="{num(spacing)}"' if spacing else ""
    return (f'<text x="{num(x)}" y="{num(y)}" font-family="{fam}" font-size="{num(size)}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{_esc(s_)}</text>')


def barcode_placeholder(x, y, w, h, seed, hr, size):
    """A GS1-128-like bar pattern: NOT a scannable code (bars are random). Human-readable line below."""
    import random as _r
    rnd = _r.Random(seed)
    xs, cx, out = [], x + 10 * (w / 400), []
    mod = w / 400
    while cx < x + w - 12 * mod:
        bw = rnd.choice((1, 1, 2, 2, 3, 4)) * mod
        out.append(f"M{num(cx)} {num(y)}h{num(bw)}v{num(h)}h{num(-bw)}z")
        cx += bw + rnd.choice((1, 1, 2, 3)) * mod
    return (f'<path d="{"".join(out)}" fill="#000000"/>' + tt(hr, x + w / 2, y + h + size * 1.15, size, anchor="middle", mono=True))


def lockup_at(d, file_h, height, x, y, colour):
    return f'<path fill="{colour}" d="{affine(d, height / file_h, x, y)}"/>'


def case_label(sim=False):
    """Case label 100 × 70 mm, drawn in dots (1 unit = 1 dot = 0.125 mm). One ink, positive only."""
    W_, H_ = 100 * DPMM, 70 * DPMM
    hd, hw, hh = horizontal()
    m = 4 * DPMM                                       # 4 mm margin
    b = [f'<rect width="{W_}" height="{H_}" fill="#FFFFFF"/>', '<g filter="url(#thermal5)">' if sim else "<g>"]
    lock_h = 6 * DPMM                                  # 6 mm ≥ 5 mm minimum; 48 dots = 8 × 6, so the module is 6 dots
    b.append(lockup_at(hd, hh, lock_h, m, m, "#000000"))
    q = 22 * DPMM
    qz_ = q * 4 / 25
    qx = W_ - 2 * DPMM - qz_ - q                       # quiet zone ends 2 mm inside the label edge
    qy = m + lock_h + 3 * DPMM - 10
    b.append(f'<path d="M{m} {m + lock_h + 3 * DPMM}H{num(qx - qz_ - 2 * DPMM)}" stroke="#000000" stroke-width="3"/>')
    y0 = m + lock_h + 3 * DPMM + 30
    b.append(tt(f"{SAMPLE['product_en']} · {SAMPLE['product_es']}", m, y0, 28, 700))
    b.append(tt(f"{SAMPLE['cls']} · {SAMPLE['net']} · {SAMPLE['origin']}", m, y0 + 34, 24))
    b.append(tt("GROWER", m, y0 + 78, 18, 700, spacing=1.2))
    b.append(tt(SAMPLE["grower"], m, y0 + 104, 26))
    b.append(tt("HARVEST", m + 300, y0 + 78, 18, 700, spacing=1.2))
    b.append(tt(SAMPLE["harvest"], m + 300, y0 + 104, 26, mono=True))
    b.append(tt("LOT", m, y0 + 150, 18, 700, spacing=1.2))
    b.append(tt(SAMPLE["lot"], m, y0 + 196, 48, 700, mono=True))
    qr, qz = qr_placeholder(qx, qy, q, seed=11)
    b.append(qr)
    b.append(barcode_placeholder(m, H_ - m - 15 * DPMM, W_ - 2 * m, 9 * DPMM, 5,
                                 f"(01){SAMPLE['gtin']}(10){SAMPLE['lot']}(13)260711", 20))
    b.append("</g>")
    return W_, H_, b


def pallet_label(sim=False):
    """GS1 logistic label, A6 105 × 148 mm, in dots. Free-format top, text middle, barcodes bottom (SSCC last)."""
    W_, H_ = 105 * DPMM, 148 * DPMM
    hd, hw, hh = horizontal()
    m = 5 * DPMM
    b = [f'<rect width="{W_}" height="{H_}" fill="#FFFFFF"/>', '<g filter="url(#thermal5)">' if sim else "<g>"]
    lock_h = 8 * DPMM                                  # 64 dots, module 8 dots
    b.append(lockup_at(hd, hh, lock_h, m, m, "#000000"))
    b.append(tt(SAMPLE["coop"], W_ - m, m + 24, 22, 700, anchor="end"))
    b.append(tt("Almería, ES", W_ - m, m + 50, 20, anchor="end"))
    y = m + lock_h + 4 * DPMM
    b.append(f'<path d="M0 {y}H{W_}" stroke="#000000" stroke-width="4"/>')
    rows = [("SSCC", SAMPLE["sscc"]), ("CONTENT (GTIN)", SAMPLE["gtin"]), ("COUNT", "84 cases"),
            ("BATCH / LOT", SAMPLE["lot"]), ("HARVEST", SAMPLE["harvest"]), ("NET WEIGHT", "420 kg")]
    for i, (k, v) in enumerate(rows):
        yy = y + 50 + i * 76
        b.append(tt(k, m, yy, 18, 700, spacing=1.2))
        b.append(tt(v, m, yy + 34, 32 if k in ("SSCC", "BATCH / LOT") else 28, 700 if k == "BATCH / LOT" else 400, mono=True))
    q = 24 * DPMM
    qr, qz = qr_placeholder(W_ - m - q, y + 40, q, seed=21)
    b.append(qr)
    b.append(tt("lot record", W_ - m - q / 2, y + 40 + q + q * 4 / 25 + 26, 18, anchor="middle"))
    bh = 13 * DPMM
    by = H_ - m - 2 * (bh + 60) - 10                   # barcodes sit at the foot, the SSCC last (GS1)
    b.append(f'<path d="M0 {by}H{W_}" stroke="#000000" stroke-width="4"/>')
    b.append(barcode_placeholder(m, by + 20, W_ - 2 * m, 13 * DPMM, 7, f"(02){SAMPLE['gtin']}(37)84(10){SAMPLE['lot']}", 20))
    b.append(barcode_placeholder(m, by + 20 + 13 * DPMM + 60, W_ - 2 * m, 13 * DPMM, 9, f"(00){SAMPLE['sscc']}", 20))
    b.append("</g>")
    return W_, H_, b


def label_sheet(name, builder, title, notes):
    W_, H_, _ = builder()
    zoom = 1.0
    pad = 60
    SW = 2 * W_ * zoom + 3 * pad + 40
    SH = H_ * zoom + 380
    b = [font_face()] + header(title, SW, SH, status="PROPOSED · SAMPLE DATA · CODES ARE PLACEHOLDERS")
    b.append(f'<defs>{thermal_dots_filter()}</defs>')
    for i, sim in enumerate((False, True)):
        x = pad + i * (W_ * zoom + pad + 40)
        _, _, body = builder(sim)
        b.append(f'<g transform="translate({x} 170) scale({zoom})"><rect x="-1" y="-1" width="{W_ + 2}" height="{H_ + 2}" fill="none" stroke="#999999"/>{"".join(body)}</g>')
        b.append(text("As designed (1 px = 1 dot)" if not sim else "Simulated print: 1 dot of bleed, isolated dropouts", x, 170 + H_ * zoom + 26, 14, weight=700))
    for j, n_ in enumerate(notes):
        b.append(text(n_, pad, 170 + H_ * zoom + 60 + j * 22, 13.5))
    b.append(text("QR and barcodes are placeholders (random patterns), not scannable codes. Data is sample data. Real print pending.",
                  pad, SH - 24, 12, fill="#777777"))
    return svg_doc(f"0 0 {num(SW)} {num(SH)}", f"DALBOR {name}", b)


def pack_sheet():
    """Punnet top label, 90 × 60 mm, printed in Furrow + Crate orange on white. Drawn at 6 px per mm."""
    c = colours()
    k = 6
    W_, H_ = 90 * k, 60 * k
    SW, SH = 1600, 980
    b = [font_face()] + header("Stage 7 · pack: punnet top label with the consumer QR (90 × 60 mm)", SW, SH,
                               status="PROPOSED · SAMPLE DATA · CODES ARE PLACEHOLDERS")
    g = symbol_geometry()
    for i, scale_ in enumerate((1.6, 1.0)):
        ox, oy = (60, 170) if i == 0 else (1000, 170)
        body = [f'<rect width="{W_}" height="{H_}" rx="{3 * k}" fill="{c["paper"]}" stroke="#BBBBBB"/>',
                f'<path d="M0 {51 * k}H{W_}V{H_ - 3 * k}A{3 * k} {3 * k} 0 0 1 {W_ - 3 * k} {H_}H{3 * k}A{3 * k} {3 * k} 0 0 1 0 {H_ - 3 * k}Z" fill="{c["ink"]}"/>']
        # left column, 6–50 mm: product, languages, grower, weight, certification
        body.append(tt(SAMPLE["product_en"], 6 * k, 12 * k, 5.5 * k, 700, fill=c["ink"]))
        body.append(tt(f"{SAMPLE['product_es']} · Strauchtomaten", 6 * k, 17 * k, 2.6 * k, fill=c["ink"]))
        body.append(tt("Tomates en grappe", 6 * k, 20.5 * k, 2.6 * k, fill=c["ink"]))
        body.append(tt(f"Grown by {SAMPLE['grower']}", 6 * k, 25.5 * k, 2.8 * k, fill=c["neutral-7"]))
        body.append(tt(SAMPLE["origin"], 6 * k, 29 * k, 2.8 * k, fill=c["neutral-7"]))
        body.append(tt("500 g", 6 * k, 40 * k, 5 * k, 700, fill=c["ink"]))
        body.append(seal_placeholder(42 * k, 40 * k, 10 * k))
        # right column: QR 18 mm, its quiet zone inside the label, then the symbol and the call to action
        q = 18 * k
        qz_mm = 4 * 18 / 25
        qx, qy = W_ - (5 + qz_mm) * k - q, (5 + qz_mm) * k
        qr, qz = qr_placeholder(qx, qy, q, seed=31)
        body.append(qr)
        sym_h = 4 * k                                      # 4 mm symbol (minimum 3 mm), 1X below the quiet zone
        sy_ = qy + q + qz + 1 * k
        body.append(f'<path fill="{c["ink"]}" d="{affine(symbol_d(), sym_h / (g["height"] * M), qx, sy_)}"/>')
        body.append(tt("Scan to see", qx, sy_ + sym_h + 3.4 * k, 2.6 * k, 700, fill=c["ink"]))
        body.append(tt("where it grew", qx, sy_ + sym_h + 6.6 * k, 2.6 * k, 700, fill=c["ink"]))
        # bottom band: the signal used once
        body.append(f'<rect x="{6 * k}" y="{53.5 * k}" width="{4 * k}" height="{4 * k}" fill="{c["signal"]}"/>')
        body.append(tt(f"Lot {SAMPLE['lot']} · picked 11.07 · kept 2–4 °C", 12 * k, 56.8 * k, 2.8 * k, fill=c["paper"]))
        b.append(f'<g transform="translate({ox} {oy}) scale({scale_})">{"".join(body)}</g>')
        b.append(text("×1.6 for reading" if i == 0 else "1:1 at 6 px/mm (screen proof)", ox, oy + H_ * scale_ + 24, 13, weight=700))
    notes = ["QR 18 mm with its 4-module quiet zone inside the label. The symbol sits under it at 4 mm (min 3 mm), clear of the quiet zone,",
             "with a short call to action: the symbol says who answers the scan, the QR does the work.",
             "The certification label has its own corner, away from the QR, so neither is read as part of the other (test T2).",
             "Furrow + one square of Crate orange + white: three inks on the pack; the signal appears once.",
             "The consumer page behind the QR is not part of this stage."]
    for j, n_ in enumerate(notes):
        b.append(text(n_, 60, 800 + j * 22, 13.5))
    b.append(text("QR and certification label are placeholders. Print colours pending a drawdown on the film or board.", 60, SH - 24, 12, fill="#777777"))
    return svg_doc(f"0 0 {SW} {SH}", "DALBOR pack", b)


# ---- icons ----
ICON_TILE = "signal"   # tile colour role
ICON_MARK = "ink"      # symbol colour role on the tile (ink on signal 4.63:1)


def icon_layer(size, module, colour):
    g = symbol_geometry()
    w, h = g["width"] * module, g["height"] * module
    x, y = (size - w) / 2, (size - h) / 2
    return f'<path fill="{colour}" d="{affine(symbol_d(), module / M, x, y)}"/>'


def icon_files():
    c = colours()
    out = {}
    tile = c[ICON_TILE]
    mark = c[ICON_MARK]
    # Apple: unmasked 1024 square, the system applies the mask
    out["icons/dalbor-app-1024.svg"] = svg_doc("0 0 1024 1024", "DALBOR app icon",
                                               [f'<rect width="1024" height="1024" fill="{tile}"/>', icon_layer(1024, 56, mark)])
    # Android adaptive: 108 dp layers; foreground inside the 66 dp safe circle; monochrome layer for themed icons
    out["icons/dalbor-android-foreground.svg"] = svg_doc("0 0 108 108", "DALBOR adaptive icon foreground", [icon_layer(108, 4.5, mark)])
    out["icons/dalbor-android-background.svg"] = svg_doc("0 0 108 108", "DALBOR adaptive icon background",
                                                         [f'<rect width="108" height="108" fill="{tile}"/>'])
    out["icons/dalbor-android-monochrome.svg"] = svg_doc("0 0 108 108", "DALBOR adaptive icon monochrome", [icon_layer(108, 4.5, "#000000")])
    # Web maskable: foreground inside the 40% circle, background separate
    out["icons/dalbor-maskable-foreground.svg"] = svg_doc("0 0 512 512", "DALBOR maskable icon foreground", [icon_layer(512, 28, mark)])
    out["icons/dalbor-maskable.svg"] = svg_doc("0 0 512 512", "DALBOR maskable icon",
                                               [f'<rect width="512" height="512" fill="{tile}"/>', icon_layer(512, 28, mark)])
    # Favicons: the module is a whole pixel (1 px at 16, 2 px at 32), so every straight edge is on the pixel grid
    for size, mod in ((16, 1), (32, 2)):
        out[f"icons/favicon-{size}.svg"] = svg_doc(f"0 0 {size} {size}", "DALBOR favicon",
                                                   [f'<path fill="{mark}" d="{affine(symbol_d(), mod / M, (size - 11 * mod) // 2, (size - 8 * mod) // 2)}"/>'])
    out["icons/favicon.svg"] = svg_doc("0 0 32 32", "DALBOR favicon",
                                       [f'<style>path{{fill:{mark}}}@media (prefers-color-scheme:dark){{path{{fill:{c["paper"]}}}}}</style>',
                                        f'<path d="{affine(symbol_d(), 2 / M, 5, 8)}"/>'])
    for k_ in list(out):
        out[k_] = out[k_].replace('aria-labelledby="title"', 'aria-labelledby="dalbor-title"').replace('id="title"', 'id="dalbor-title"')
    return out


def png_of(svg_path, w, h, out):
    import subprocess
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000",
                    f"--window-size={w},{h}", f"--screenshot={out}", Path(svg_path).resolve().as_uri()], check=True, capture_output=True)


def icons_sheet():
    c = colours()
    SW, SH = 1600, 1180
    b = header("Stage 7 · app icon, adaptive and maskable layers, favicon", SW, SH, status="PROPOSED · AWAITING APPROVAL")
    g = symbol_geometry()
    tile = c[ICON_TILE]
    mark = c[ICON_MARK]

    def icon(x, y, size, shape):
        mod = size * 56 / 1024
        clip = {"square": f'<rect x="{x}" y="{y}" width="{size}" height="{size}"/>',
                "rounded": f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size * 0.225}"/>',
                "circle": f'<circle cx="{x + size / 2}" cy="{y + size / 2}" r="{size / 2}"/>'}[shape]
        cid = f"cl{abs(hash((x, y, size, shape))) % 10 ** 8}"
        return (f'<defs><clipPath id="{cid}">{clip}</clipPath></defs><g clip-path="url(#{cid})">'
                f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{tile}"/>'
                f'<path fill="{mark}" d="{affine(symbol_d(), mod / M, x + (size - 11 * mod) / 2, y + (size - 8 * mod) / 2)}"/></g>')
    b.append(text("App icon: Crate orange tile, Furrow symbol (ink on signal 4.63:1). Unmasked 1024 square for Apple; the system masks it.", 60, 160, 14))
    for i, shape in enumerate(("square", "rounded", "circle")):
        b.append(icon(60 + i * 260, 190, 220, shape))
        b.append(text({"square": "unmasked 1024 (as delivered)", "rounded": "iOS / macOS mask", "circle": "Android circle mask"}[shape],
                      60 + i * 260, 434, 12.5, mono=True))
    # safe zones
    sx = 900
    b.append(f'<rect x="{sx}" y="190" width="220" height="220" fill="{tile}"/>')
    b.append(f'<path fill="{mark}" d="{affine(symbol_d(), (220 * 4.5 / 108) / M, sx + (220 - 11 * 220 * 4.5 / 108) / 2, 190 + (220 - 8 * 220 * 4.5 / 108) / 2)}"/>')
    b.append(f'<circle cx="{sx + 110}" cy="300" r="{220 * 33 / 108}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="5 4"/>')
    b.append(text("Android 108 dp: logo 49.5 dp", sx, 434, 12.5, mono=True))
    b.append(text("wide, inside the 66 dp circle", sx, 452, 12.5, mono=True))
    sx2 = 1200
    b.append(f'<rect x="{sx2}" y="190" width="220" height="220" fill="{tile}"/>')
    b.append(f'<path fill="{mark}" d="{affine(symbol_d(), (220 * 28 / 512) / M, sx2 + (220 - 11 * 220 * 28 / 512) / 2, 190 + (220 - 8 * 220 * 28 / 512) / 2)}"/>')
    b.append(f'<circle cx="{sx2 + 110}" cy="300" r="{220 * 0.4}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="5 4"/>')
    b.append(text("Maskable 512: inside", sx2, 434, 12.5, mono=True))
    b.append(text("the 40% circle", sx2, 452, 12.5, mono=True))
    # home screens
    hy = 490
    for j, (ground, label) in enumerate(((c["neutral-2"], "light home screen"), (c["dark-ground"], "dark home screen"))):
        x0 = 60 + j * 760
        b.append(f'<rect x="{x0}" y="{hy}" width="720" height="200" rx="16" fill="{ground}"/>')
        for k_, col in enumerate(("#4A7BD0", "#3BA55C", None, "#E9E9EE", "#222222")):
            xx = x0 + 40 + k_ * 136
            if col is None:
                b.append(icon(xx, hy + 40, 96, "rounded"))
            else:
                b.append(f'<rect x="{xx}" y="{hy + 40}" width="96" height="96" rx="21.6" fill="{col}"/>')
        b.append(text(label + " (other icons are neutral stand-ins)", x0, hy + 230, 12.5, mono=True))
    # favicon rasters
    fy = 790
    b.append(text("Favicons in a browser tab: module = 1 px at 16, 2 px at 32 (every straight edge on the pixel grid); SVG favicon switches to white in dark mode",
                  60, fy, 14))
    for j, (ground, txtc) in enumerate((("#F1F1F3", "#222222"), ("#2B2B30", "#EEEEEE"))):
        x0 = 60 + j * 760
        b.append(f'<rect x="{x0}" y="{fy + 20}" width="720" height="56" rx="10" fill="{ground}"/>')
        col = mark if j == 0 else c["paper"]
        b.append(f'<path fill="{col}" d="{affine(symbol_d(), 1 / M, x0 + 20, fy + 20 + 24)}"/>')
        b.append(f'<text x="{x0 + 44}" y="{fy + 20 + 33}" font-family="Helvetica, Arial" font-size="14" fill="{txtc}">Dalbor · Lots</text>')
        b.append(f'<path fill="{col}" d="{affine(symbol_d(), 2 / M, x0 + 240, fy + 20 + 20)}"/>')
        b.append(f'<text x="{x0 + 270}" y="{fy + 20 + 33}" font-family="Helvetica, Arial" font-size="14" fill="{txtc}">32 px (retina tab)</text>')
    # magnified 16 px raster
    b.append(text("16 px favicon, each square 1 px:", 60, fy + 130, 13, weight=700))
    z = 12
    gx, gy = 60, fy + 145
    b.append(f'<rect x="{gx}" y="{gy}" width="{16 * z}" height="{16 * z}" fill="#FFFFFF" stroke="#CCCCCC"/>')
    b.append(f'<path fill="{mark}" d="{affine(symbol_d(), z / M, gx + 2 * z, gy + 4 * z)}"/>')  # module 1 px × z
    grid = "".join(f"M{gx + i * z} {gy}V{gy + 16 * z}M{gx} {gy + i * z}H{gx + 16 * z}" for i in range(17))
    b.append(f'<path d="{grid}" stroke="{BLUE}" stroke-opacity="0.25" stroke-width="0.6" fill="none"/>')
    b.append(text("At 16 px the rows are 2 px and the paths 1 px; only the turn is antialiased.", 280, fy + 170, 13))
    b.append(text("Files: icons/ (SVG layers; PNG exports at 16, 32, 180, 192, 512 and 1024 px).", 280, fy + 194, 13))
    b.append(text("Icon judged on screen against neutral stand-ins; not yet tested on real devices with themed icons.", 60, SH - 24, 12, fill="#777777"))
    return svg_doc(f"0 0 {SW} {SH}", "DALBOR icons", b)


def dashboard():
    """Buyer/auditor dashboard, 1440 × 900, light UI. Sample data."""
    c = colours()
    W_, H_ = 1440, 900
    hd, hw, hh = horizontal(negative=True)
    b = [font_face(), f'<rect width="{W_}" height="{H_}" fill="{c["neutral-1"]}"/>']
    # header
    b.append(f'<rect width="{W_}" height="64" fill="{c["ink"]}"/>')
    b.append(lockup_at(hd, hh, 28, 32, 18, c["paper"]))
    for i, item in enumerate(("Lots", "Growers", "Warehouses", "Audits")):
        b.append(tt(item, 420 + i * 120, 39, 15, 700 if i == 0 else 400, fill=c["paper"] if i == 0 else c["neutral-3"]))
    b.append(f'<rect x="420" y="58" width="36" height="3" fill="{c["signal"]}"/>')
    b.append(tt("Cooperativa Campo Sur", W_ - 32, 39, 14, fill=c["neutral-3"], anchor="end"))
    # lot title
    b.append(tt("Lot", 32, 112, 14, 700, fill=c["neutral-6"]))
    b.append(tt(SAMPLE["lot"], 32, 148, 32, 700, mono=True, fill=c["ink"]))
    b.append(tt(f"{SAMPLE['product_en']} · {SAMPLE['grower']} · harvested {SAMPLE['harvest']} 05:40", 32, 176, 16, fill=c["neutral-7"]))
    # primary action: the one use of the signal
    b.append(f'<rect x="{W_ - 252}" y="112" width="220" height="44" rx="6" fill="{c["signal"]}"/>')
    b.append(tt("Export audit PDF", W_ - 142, 140, 16, 700, fill=c["ink"], anchor="middle"))
    b.append(f'<rect x="{W_ - 412}" y="112" width="148" height="44" rx="6" fill="{c["paper"]}" stroke="{c["neutral-4"]}"/>')
    b.append(tt("Share link", W_ - 338, 140, 16, 700, fill=c["ink"], anchor="middle"))
    # journey: plot to shop, the symbol's idea as UI (rows -> one line)
    jy = 230
    b.append(f'<rect x="32" y="{jy - 20}" width="{W_ - 64}" height="170" rx="8" fill="{c["paper"]}" stroke="{c["neutral-3"]}"/>')
    b.append(tt("Journey", 56, jy + 12, 16, 700, fill=c["ink"]))
    stops = [("Plot", "Finca Los Álamos · P-07", "11.07 05:40"), ("Packhouse", "Campo Sur · Níjar", "11.07 09:12"),
             ("Cold store", "Campo Sur · CS-2", "11.07 10:30"), ("Truck", "Plate 1234-KLM · 1,840 km", "12.07 06:00"),
             ("DC", "Buyer DC · Köln", "13.07 22:15"), ("Shop", "Store 0412", "14.07 07:50")]
    x0, x1 = 150, W_ - 150                           # inset: the widest stop label (≈ 180 px) stays inside the card
    b.append(f'<path d="M{x0} {jy + 70}H{x1}" stroke="{c["ink"]}" stroke-width="4"/>')
    for i, (k_, v, tm) in enumerate(stops):
        xx = x0 + (x1 - x0) * i / (len(stops) - 1)
        b.append(f'<rect x="{xx - 8}" y="{jy + 62}" width="16" height="16" fill="{c["ink"]}"/>')
        b.append(tt(k_, xx, jy + 50, 14, 700, fill=c["ink"], anchor="middle"))
        b.append(tt(v, xx, jy + 104, 13, fill=c["neutral-7"], anchor="middle"))
        b.append(tt(tm, xx, jy + 124, 13, mono=True, fill=c["neutral-6"], anchor="middle"))
    # temperature chart
    ty, tx, tw, th = 430, 32, 860, 300
    b.append(f'<rect x="{tx}" y="{ty - 20}" width="{tw}" height="{th + 80}" rx="8" fill="{c["paper"]}" stroke="{c["neutral-3"]}"/>')
    b.append(tt("Temperature, packhouse to shop", tx + 24, ty + 12, 16, 700, fill=c["ink"]))
    b.append(tt(f"Target 2.0–4.0 °C · recorded {SAMPLE['temp']} · 0 excursions", tx + 24, ty + 34, 13, fill=c["neutral-7"]))
    px0, py0, pw, ph = tx + 60, ty + 60, tw - 100, th - 60

    def py(v):
        return py0 + ph * (1 - (v - 0) / 8)
    b.append(f'<rect x="{px0}" y="{py(4)}" width="{pw}" height="{py(2) - py(4)}" fill="{c["status-success"]}" fill-opacity="0.12"/>')
    for v in (0, 2, 4, 6, 8):
        b.append(f'<path d="M{px0} {py(v)}H{px0 + pw}" stroke="{c["neutral-3"]}" stroke-width="1"/>')
        b.append(tt(f"{v} °C", px0 - 10, py(v) + 4, 12, mono=True, fill=c["neutral-6"], anchor="end"))
    import random as _r
    rnd = _r.Random(3)
    pts, v = [], 3.0
    for i in range(80):
        v += rnd.uniform(-0.18, 0.18)
        v = min(3.9, max(2.15, v))
        pts.append((px0 + pw * i / 79, py(v)))
    b.append(f'<path d="M{" L".join(f"{num(x)} {num(y)}" for x, y in pts)}" fill="none" stroke="{c["ink"]}" stroke-width="2.5"/>')
    for i, lab in enumerate(("11.07", "12.07", "13.07", "14.07")):
        b.append(tt(lab, px0 + pw * i / 3, py0 + ph + 22, 12, mono=True, fill=c["neutral-6"], anchor="middle"))
    # records table
    rx, ry, rw = 924, 430, W_ - 924 - 32
    b.append(f'<rect x="{rx}" y="{ry - 20}" width="{rw}" height="380" rx="8" fill="{c["paper"]}" stroke="{c["neutral-3"]}"/>')
    b.append(tt("Records", rx + 24, ry + 12, 16, 700, fill=c["ink"]))
    rows = [("Treatment log", "signed", "success"), ("GLOBALG.A.P. GGN", "valid to 03.2027", "success"),
            ("Residue analysis", "pending lab", "warning"), ("Cold chain", "no breaks", "success"),
            ("Handover CS-2 → truck", "signed by both", "success"), ("Record hash", "unchanged since 11.07", "info")]
    icons = {"success": "M-5 0l3.5 3.5L5-4", "warning": "M0-5V1M0 3.5V4.5", "info": "M0-1V4M0-4V-3"}
    for i, (k_, v, st) in enumerate(rows):
        yy = ry + 56 + i * 50
        b.append(f'<path d="M{rx + 24} {yy + 16}H{rx + rw - 24}" stroke="{c["neutral-2"]}"/>')
        b.append(tt(k_, rx + 24, yy, 14, fill=c["ink"]))
        col = c["status-" + st]
        b.append(f'<circle cx="{rx + rw - 190}" cy="{yy - 5}" r="9" fill="{col}"/>'
                 f'<path d="{icons[st]}" transform="translate({rx + rw - 190} {yy - 5})" stroke="{"#000000" if st == "warning" else "#FFFFFF"}" '
                 f'stroke-width="2" fill="none" stroke-linecap="round"/>')
        b.append(tt(v, rx + rw - 172, yy, 13, fill=c["neutral-7"]))
    b.append(tt("Sample data. Status colours appear with an icon and a label, never alone.", 32, H_ - 24, 12, fill=c["neutral-6"]))
    return W_, H_, b


def dashboard_sheet():
    W_, H_, body = dashboard()
    return svg_doc(f"0 0 {W_} {H_}", "DALBOR dashboard", body)


def main7():
    files = {"applications/case-label.svg": label_sheet("case label", case_label,
                 "Stage 7 · case label, 100 × 70 mm, 203 dpi direct thermal, one ink",
                 ["Lockup 6 mm tall (minimum 5 mm): 48 dots, so the symbol's module is exactly 6 dots.",
                  "Lot code in Atkinson Hyperlegible Mono, 48 dots (cap ≈ 4.3 mm): arm's-length reading; 0, O, 1, I and l cannot be confused.",
                  "At 2 m the brand and the layout are recognised, not the lot code: that would need a ≈ 17 mm cap (25 mm per 3 m), which does not fit.",
                  "Field names in label caps, values below; QR 22 mm with its quiet zone inside the label; GS1-128 strip at the foot."]),
             "applications/pallet-label.svg": label_sheet("pallet label", pallet_label,
                 "Stage 7 · pallet label, GS1 logistic label A6 (105 × 148 mm), 203 dpi, one ink",
                 ["GS1 order: free-format top (DALBOR + shipper), human-readable middle, barcodes bottom with the SSCC last.",
                  "Lockup 8 mm tall (64 dots, module 8 dots). The QR links the pallet to its lot record."]),
             "applications/pack.svg": pack_sheet(),
             "applications/icons.svg": icons_sheet(),
             "applications/dashboard.svg": dashboard_sheet()}
    files.update(icon_files())
    for path in write(HERE, files):
        print(path)
    # register the icon layers in brand.json so check_svg.py --manifest tests the platform safe zones
    bj = json.loads((HERE / "brand.json").read_text())
    bj["files"].update({
        "icons/dalbor-android-foreground.svg": {"role": "icon", "mark": "icon-android", "targets": ["android"]},
        "icons/dalbor-android-monochrome.svg": {"role": "icon", "mark": "icon-android", "targets": ["android"]},
        "icons/dalbor-maskable-foreground.svg": {"role": "icon", "mark": "icon-maskable", "targets": ["maskable"]},
        "icons/favicon-16.svg": {"role": "icon", "mark": "favicon-16", "min_size": 16},
        "icons/favicon-32.svg": {"role": "icon", "mark": "favicon-32", "min_size": 32}})
    (HERE / "brand.json").write_text(json.dumps(bj, indent=2, ensure_ascii=False) + "\n")
    for size in (16, 32):
        png_of(HERE / f"icons/favicon-{size}.svg", size, size, str(HERE / f"icons/favicon-{size}.png"))
    for size in (180, 192, 512, 1024):
        src = HERE / ("icons/dalbor-app-1024.svg" if size in (180, 1024) else "icons/dalbor-maskable.svg")
        png_of(src, size, size, str(HERE / f"icons/dalbor-{size}.png"))


# =====================================================================
# README overview (built from the approved files; no new design)
# =====================================================================
def overview():
    c = colours()
    W_, H_ = 1600, 1230
    hd, hw, hh = horizontal()
    nd, nw, nh = horizontal(negative=True)
    b = [f'<rect width="{W_}" height="{H_}" fill="{c["neutral-1"]}"/>']
    # row 1: positive and negative lockups, palette
    b.append(f'<rect x="40" y="40" width="740" height="300" fill="{c["paper"]}"/>')
    b.append(lockup_at(hd, hh, 96, 90, 142, c["ink"]))
    b.append(f'<rect x="820" y="40" width="740" height="300" fill="{c["ink"]}"/>')
    b.append(lockup_at(nd, nh, 96, 870, 142, c["paper"]))
    for i, role in enumerate(("ink", "signal", "paper")):
        b.append(f'<rect x="{870 + i * 70}" y="276" width="56" height="28" fill="{c[role]}" stroke="{c["neutral-6"]}"/>')

    def crop(path, sx, sy, sw, sh, x, y, w):
        k = w / sw
        return (f'<svg x="{x}" y="{y}" width="{num(w)}" height="{num(sh * k)}" viewBox="{sx} {sy} {sw} {sh}">'
                f'<image href="{path}" x="0" y="0"/></svg>')
    # row 2: case label, pack, app icon
    b.append(crop("applications/case-label.png", 60, 170, 800, 560, 40, 380, 500))
    b.append(crop("applications/pack.png", 60, 170, 864, 576, 570, 380, 525))
    b.append(f'<svg x="1140" y="380" width="312" height="312" viewBox="0 0 1024 1024"><defs><clipPath id="sq"><rect width="1024" height="1024" rx="230"/></clipPath></defs>'
             f'<image href="icons/dalbor-1024.png" width="1024" height="1024" clip-path="url(#sq)"/></svg>')
    # row 3: dashboard and pallet label
    b.append(crop("applications/dashboard.png", 0, 0, 1440, 900, 40, 770, 600))
    b.append(crop("applications/pallet-label.png", 60, 170, 840, 1184, 680, 770, 300))
    b.append(f'<rect x="1020" y="770" width="540" height="420" fill="{c["paper"]}"/>')
    b.append(crop("symbol/construction.png", 110, 195, 700, 560, 1040, 780, 500))
    return svg_doc(f"0 0 {W_} {H_}", "DALBOR overview", b)


def main_readme():
    files = {"overview.svg": overview()}
    for path in write(HERE, files):
        print(path)
    png_of(HERE / "overview.svg", 1600, 1230, str(HERE / "overview.png"))


if __name__ == "__main__":
    # python3 generate.py            all stages
    # python3 generate.py 7          only stage 7 (stages share the cached model)
    stages = {"3": main, "4": main4, "5": main5, "6": main6, "7": main7, "readme": main_readme}
    for key in (sys.argv[1:] or list(stages)):
        stages[key]()
