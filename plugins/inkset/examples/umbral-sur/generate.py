"""Regenerate every Umbral Sur file with the Python 3 standard library.

    python3 generate.py --out .

One MODEL block drives the masters, the optical and micro variants, every sheet
and brand.json. No measurement is typed twice: each number printed on a sheet is
formatted from the constants below, so a change to the model cannot leave a stale
caption behind.
"""
import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

# ---- MODEL -------------------------------------------------------------------
U = 4                       # module u, in master units
CX = CY = 12 * U            # common centre of the four semicircles
OUTER = (10 * U, 6 * U)     # outer radius of each band
BAND = 2 * U                # band thickness = channel width
BASE = 22 * U               # y of every left foot
FEET = (18 * U, 20 * U)     # y of the right feet, outer band first: the step
SIDE = 2 * OUTER[0]         # ink width and height
ORIGIN = CX - OUTER[0]      # ink box starts here on both axes
CLEAR_IDEAL = 2 * U         # one band
CLEAR_MIN = 1 * U           # half a band, for crowded interfaces only

# Reversed optical variant: light ink on a dark ground spreads, so the bands
# get thinner by moving each inner edge outward.
NEGATIVE_DELTA = 0.5        # master units added to each inner radius

# Micro variant for ink widths below MICRO_BELOW px: two bands and one channel
# of 10 units instead of 8, so each stays at least 2 px wide at 16 px.
MICRO_OUTER = (10 * U, 5 * U)
MICRO_BAND = 2.5 * U
MICRO_BELOW = 24            # px of ink width

PRECISION = 2
ID = "umbralsur-"          # prefix for every id, so inlined files never collide

# Colour roles, taken from the brief: a municipal reading room. Bookcloth green
# for the mark, index-card white for paper, date-stamp violet for annotation only.
INK = "#1F4D3F"
PAPER = "#F4F6F3"
STAMP = "#5A3E9B"
RULE = "#C9D3CC"
BLACK = "#000000"
SANS = "'Atkinson Hyperlegible', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def n(value):
    text = f"{float(value):.{PRECISION}f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def u(value):
    """A master length expressed in modules, for captions."""
    return f"{n(value / U)}u"


# ---- Geometry ----------------------------------------------------------------
def band(radius, thickness, right_foot, inner_delta=0.0):
    inner = radius - thickness + inner_delta
    return (f"M{n(CX - radius)} {n(BASE)}V{n(CY)}A{n(radius)} {n(radius)} 0 0 1 {n(CX + radius)} {n(CY)}"
            f"V{n(right_foot)}H{n(CX + inner)}V{n(CY)}"
            f"A{n(inner)} {n(inner)} 0 0 0 {n(CX - inner)} {n(CY)}V{n(BASE)}Z")


def outline(variant="master"):
    if variant == "micro":
        return "".join(band(r, MICRO_BAND, foot) for r, foot in zip(MICRO_OUTER, FEET))
    delta = NEGATIVE_DELTA if variant == "negative" else 0.0
    return "".join(band(r, BAND, foot, delta) for r, foot in zip(OUTER, FEET))


def mark(color, variant="master"):
    return f'<path fill="{color}" d="{outline(variant)}"/>'


def at(x, y, width, markup):
    """Place master-unit markup so the ink box lands at (x, y) with the given width."""
    return (f'<g transform="translate({n(x)} {n(y)}) scale({width / SIDE:.4f}) '
            f'translate({n(-ORIGIN)} {n(-ORIGIN)})">{markup}</g>')


def place(x, y, width, color=INK, variant="master"):
    return at(x, y, width, mark(color, variant))


# ---- SVG helpers -------------------------------------------------------------
def text(x, y, content, size=16, color=INK, weight=400, anchor="start"):
    extra = f' font-weight="{weight}"' if weight != 400 else ""
    extra += f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{SANS}" font-size="{size}" '
            f'fill="{color}"{extra}>{escape(content)}</text>')


def svg(box, title, body, desc=None):
    labels = f"{ID}title {ID}desc" if desc else f"{ID}title"
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" role="img" '
            f'aria-labelledby="{labels}"><title id="{ID}title">{escape(title)}</title>')
    if desc:
        head += f'<desc id="{ID}desc">{escape(desc)}</desc>'
    return head + "\n" + "\n".join(body) + "\n</svg>\n"


def dim_h(x1, x2, y, label, color=STAMP):
    """Horizontal dimension line with end ticks and a centred label above it."""
    return (f'<path d="M{n(x1)} {n(y)}H{n(x2)} M{n(x1)} {n(y - 5)}v10 M{n(x2)} {n(y - 5)}v10" '
            f'stroke="{color}" stroke-width="1.5" fill="none"/>'
            + text((x1 + x2) / 2, y - 9, label, 14, color, 600, "middle"))


def dim_v(x, y1, y2, label, color=STAMP):
    return (f'<path d="M{n(x)} {n(y1)}V{n(y2)} M{n(x - 5)} {n(y1)}h10 M{n(x - 5)} {n(y2)}h10" '
            f'stroke="{color}" stroke-width="1.5" fill="none"/>'
            + text(x + 10, (y1 + y2) / 2 + 5, label, 14, color, 600))


# ---- Sheets ------------------------------------------------------------------
def construction():
    W, H = 960, 600
    x0, y0, k = 72, 120, 4                      # k sheet px per master unit
    to_x = lambda v: x0 + (v - ORIGIN) * k      # noqa: E731
    to_y = lambda v: y0 + (v - ORIGIN) * k      # noqa: E731
    cols = SIDE // U
    grid = " ".join([f"M{n(x0 + i * U * k)} {y0}v{SIDE * k}" for i in range(cols + 1)]
                    + [f"M{x0} {n(y0 + j * U * k)}h{SIDE * k}" for j in range(cols + 1)])
    r_out, r_in = OUTER[0], OUTER[0] - BAND
    body = [
        f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
        text(72, 64, "Umbral Sur · construction", 30, INK, 700),
        text(72, 92, f"Master units; 1u = {U}. The delivered SVG is cropped to the ink box.", 15),
        f'<g id="{ID}guides"><path d="{grid}" stroke="{RULE}" stroke-width="1" fill="none"/>'
        f'<path d="M{x0} {n(to_y(CY))}h{SIDE * k} M{n(to_x(CX))} {y0}v{SIDE * k}" stroke="{STAMP}" '
        f'stroke-dasharray="4 5" fill="none"/></g>',
        f'<g id="{ID}mark">{place(x0, y0, SIDE * k)}</g>',
        f'<g id="{ID}annotations">',
        f'<circle cx="{n(to_x(CX))}" cy="{n(to_y(CY))}" r="4" fill="{STAMP}"/>',
        f'<path d="M{n(to_x(CX))} {n(to_y(CY))}L{n(to_x(CX - (r_out + 3) * 0.7071))} {n(to_y(CY - (r_out + 3) * 0.7071))}" stroke="{STAMP}" stroke-width="1.5"/>',
        text(to_x(CX - (r_out + 4) * 0.7071) - 4, to_y(CY - (r_out + 4) * 0.7071), f"R {u(r_out)}", 14, STAMP, 600, "end"),
        dim_h(to_x(CX - r_out), to_x(CX - r_in), to_y(CY) - 16, u(BAND)),
        dim_h(to_x(CX - r_in), to_x(CX - OUTER[1]), to_y(CY) + 30, u(OUTER[0] - BAND - OUTER[1])),
        dim_v(to_x(ORIGIN + SIDE) + 14, to_y(FEET[0]), to_y(BASE), u(BASE - FEET[0])),
        dim_v(to_x(CX + OUTER[1]) + 14, to_y(FEET[1]), to_y(BASE), u(BASE - FEET[1])),
        "</g>",
    ]
    rows = [
        ("Two arcs, one centre", f"Outer radii {u(OUTER[0])} and {u(OUTER[1])}, centre ({n(CX)}, {n(CY)})."),
        ("Band equals channel", f"Each band and the channel between them measure {u(BAND)}."),
        ("A step on the right", f"Right feet stop {u(BASE - FEET[0])} and {u(BASE - FEET[1])} above the base."),
        ("Tangent joins", "Every arc meets its vertical where the radius is horizontal."),
        ("Clear space", f"Ideal {u(CLEAR_IDEAL)} (one band), minimum {u(CLEAR_MIN)}, from the ink."),
    ]
    y = 160
    for i, (head, detail) in enumerate(rows, 1):
        body += [text(512, y, f"{i}", 15, STAMP, 700), text(536, y, head, 19, INK, 700),
                 text(536, y + 24, detail, 15)]
        y += 72
    body.append(text(72, H - 30, "Edition 2.0 · fictional case · generated by generate.py", 13))
    return svg(f"0 0 {W} {H}", "Umbral Sur construction sheet", body,
               "The master outline on its 4-unit grid with radii, band, channel and step dimensions.")


def reductions():
    sizes = (12, 16, 20, 24, 32, 48)
    W, H = 560, 270
    body = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
            text(20, 30, "Master", 14, INK, 700), text(20, 140, "Micro", 14, INK, 700)]
    x = 20
    for s in sizes:
        body += [place(x, 72 - s / 2, s), place(x, 182 - s / 2, s, INK, "micro"),
                 text(x, 112, f"{s} px", 13), text(x, 222, f"{s} px", 13)]
        if s < MICRO_BELOW:
            body.append(f'<path d="M{x} 232h{max(s, 30)}" stroke="{STAMP}" stroke-width="3"/>')
        x += max(s, 30) + 52
    body.append(text(20, 260, f"Violet bar: the file to use. Micro below {MICRO_BELOW} px of ink width. View at 100%.", 12, STAMP))
    return svg(f"0 0 {W} {H}", f"Reduction ladder, view at {W} px wide", body,
               f"Master and micro symbol from 12 to 48 px. At 16 px the master channel is {n(16 * BAND / SIDE)} px; the micro channel is {n(16 * (MICRO_OUTER[0] - MICRO_BAND - MICRO_OUTER[1]) / SIDE)} px.")


def clearspace():
    W, H = 720, 230
    body = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']
    s = 1.25
    side = SIDE * s
    cases = ((40, CLEAR_IDEAL, f"Ideal: {u(CLEAR_IDEAL)}"), (290, CLEAR_MIN, f"Minimum: {u(CLEAR_MIN)}"),
             (540, CLEAR_MIN / 4, "Too tight"))
    for x, gap, label in cases:
        y = 70
        ok = gap >= CLEAR_MIN
        g = gap * s
        reserve = (CLEAR_IDEAL if gap >= CLEAR_IDEAL else CLEAR_MIN) * s
        body += [text(x - 10, 38, label, 16, INK if ok else STAMP, 700),
                 f'<rect x="{n(x - reserve)}" y="{n(y - reserve)}" width="{n(side + 2 * reserve)}" '
                 f'height="{n(side + 2 * reserve)}" fill="none" stroke="{STAMP}" stroke-dasharray="3 3"/>',
                 place(x, y, side),
                 f'<rect x="{n(x + side + g)}" y="{y}" width="4" height="{n(side)}" fill="{INK}"/>']
    body.append(text(30, H - 14, "Measured from the ink, never from the SVG edge. The rule stands for any neighbour: text, edge, photo.", 13))
    return svg(f"0 0 {W} {H}", "Umbral Sur clear space", body)


def misuse():
    W, H = 900, 330
    body = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']
    tile = 120
    channel = band(OUTER[0] - BAND, BAND, FEET[0])
    errors = [
        ("Stretched", f'<g transform="translate(-8 22) scale(1.35 0.75)">{place(20, 20, 80)}</g>'),
        ("Channel filled", at(20, 20, 80, mark(INK) + f'<path fill="{INK}" d="{channel}"/>')),
        ("Outlined", at(20, 20, 80, f'<path fill="none" stroke="{INK}" stroke-width="2" d="{outline()}"/>')),
        ("Low contrast", f'<rect x="10" y="10" width="100" height="100" fill="#7F9A8E"/>{place(20, 20, 80)}'),
        ("Rotated", f'<g transform="rotate(90 60 60)">{place(20, 20, 80)}</g>'),
        ("Annotation colour", place(20, 20, 80, STAMP)),
    ]
    fixes = ["Scale uniformly", "Use symbol.svg", "Use one-color.svg", "Ink on paper only",
             "Feet point down", "Ink or paper only"]
    for i, ((label, art), fix) in enumerate(zip(errors, fixes)):
        x = 24 + i * 148
        body += [f'<g transform="translate({x} 30)">{art}</g>',
                 f'<path d="M{x + 8} 38L{x + 112} 142 M{x + 112} 38L{x + 8} 142" stroke="{STAMP}" stroke-width="2" opacity="0.8"/>',
                 text(x, 186, label, 15, INK, 700), text(x, 210, fix, 13, STAMP, 600)]
    body.append(text(24, 270, "Every error has a file that solves it. Ask the room's design lead before any other deviation;", 14))
    body.append(text(24, 292, "an approved exception is recorded in the manual's change log with date and reason.", 14))
    return svg(f"0 0 {W} {H}", "Umbral Sur misuse page", body)


def applications():
    W, H = 640, 260
    body = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
            f'<rect x="20" y="20" width="440" height="156" fill="{INK}"/>',
            place(44, 54, 72, PAPER, "negative"),
            text(144, 82, "Umbral Sur", 32, PAPER, 700),
            text(144, 120, "Reading room · open until 21:00", 19, PAPER),
            f'<circle cx="554" cy="98" r="70" fill="{INK}"/>',
            place(519, 63, 70, PAPER, "negative"),
            text(20, 210, "Entrance plaque 440 × 156", 15),
            text(486, 210, "Avatar, 140 ⌀", 15)]
    return svg(f"0 0 {W} {H}", "Umbral Sur entrance plaque and avatar", body)


def brand_json():
    """Manifest read by scripts/check_svg.py --manifest and by other tools."""
    return json.dumps({
        "brand": "umbralsur",
        "name": "Umbral Sur",
        "version": "2.0",
        "id_prefix": ID,
        "unit": {"u": U, "unit": "master units"},
        "palette": {"ink": INK, "paper": PAPER, "annotation": STAMP, "rule": RULE, "black": BLACK,
                    "misuse-low-contrast-ground": "#7F9A8E"},
        "type": {"sheets": "Atkinson Hyperlegible (SIL OFL), fallback Segoe UI, Helvetica Neue, Arial"},
        "clear_space": {"ideal_u": CLEAR_IDEAL / U, "minimum_u": CLEAR_MIN / U, "from": "ink"},
        "files": {
            "symbol.svg": {"role": "master", "mark": "symbol", "padding": 0, "min_size": MICRO_BELOW,
                           "micro": "symbol-micro.svg"},
            "negative.svg": {"role": "negative", "mark": "symbol",
                             "optical_variant": {"of": "symbol.svg", "max_delta": 0.8,
                                                 "reason": f"inner radii +{n(NEGATIVE_DELTA)} so light ink on dark does not spread"}},
            "one-color.svg": {"role": "one-color", "mark": "symbol"},
            "symbol-micro.svg": {"role": "positive", "mark": "symbol", "min_size": 12,
                                 "optical_variant": {"of": "symbol.svg", "max_delta": 9,
                                                     "reason": f"band and channel {n(MICRO_BAND)} instead of {n(BAND)} below {MICRO_BELOW} px"}},
            "construction.svg": {"role": "sheet"}, "reductions.svg": {"role": "sheet"},
            "clearspace.svg": {"role": "sheet"}, "misuse.svg": {"role": "sheet"},
            "applications.svg": {"role": "sheet"},
        },
    }, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    box = f"{n(ORIGIN)} {n(ORIGIN)} {n(SIDE)} {n(SIDE)}"
    files = {
        "symbol.svg": svg(box, "Umbral Sur", [mark(INK)]),
        "negative.svg": svg(box, "Umbral Sur", [mark(PAPER, "negative")]),
        "one-color.svg": svg(box, "Umbral Sur", [mark(BLACK)]),
        "symbol-micro.svg": svg(box, "Umbral Sur", [mark(INK, "micro")]),
        "construction.svg": construction(),
        "reductions.svg": reductions(),
        "clearspace.svg": clearspace(),
        "misuse.svg": misuse(),
        "applications.svg": applications(),
        "brand.json": brand_json(),
    }
    for name, content in files.items():
        (out / name).write_text(content, encoding="utf-8")
        print(name)


if __name__ == "__main__":
    main()
