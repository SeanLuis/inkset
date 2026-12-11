"""Lido Brava identity: every master, sheet and brand.json from one model.

    python3 generate.py            # writes masters/, sheets/ and brand.json here
    python3 generate.py --out DIR  # writes the same tree somewhere else

Standard library only. Type comes from outlines/*.json (built once with
tools/build_atlas.py and examples/_tools/outline_text.py from SIL OFL fonts), so
nothing depends on the fonts installed where the SVG is opened.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_tools"))
from svglib import contrast, num, svg_doc, write  # noqa: E402

# =============================================================================
# MODEL. Every dimension in u. One master viewBox unit = 1u. The symbol sits on a
# 24u grid so that at 24 px every straight edge lands on a whole pixel.
# =============================================================================
VERSION = "1.1"
# A pool ladder seen from the water: two rails rise out of the pool, crook outward
# over the coping and come down onto the deck. The coping runs behind the rails;
# where a rail passes in front of it, the coping is cut by GAP, so the rails
# visibly go over an edge. Two rungs stand in the water below the coping.
RAIL = 3.0                 # rail, rung and coping thickness; also the clear-space unit R
HOOK_R = 3.5               # crook centreline radius (outer 5u, inner 2u)
LEG_1 = 10.5               # left rail centreline (x)
LEG_GAP = 11.0             # centreline distance between the rails (8u of water between them)
HOOK_CY = 5.0              # crook centre (y); ink top = HOOK_CY - HOOK_R - RAIL/2 = 0
COPING = (10.0, 13.0)      # coping band (top, bottom): the pool edge the rails go over
GAP = 1.0                  # cut in the coping either side of each rail
DECK_OUT = 2.0             # coping continues this far beyond the deck anchors
RUNGS = (19.5, 26.5)       # rung centrelines, in the water
FOOT = 32.0                # rails end; the master is a 32 × 32u square, on-pixel at 32 px
NEG_DELTA = 0.18           # reversed file: rail width minus this (6 % of RAIL)
OVERSHOOT = 0.3            # the crooks rise this far above the name's cap line (in the two-line lockup)

# Micro: the same construction redrawn on a 16 px grid (rail 2 px, gaps 1 px), with
# no middle coping piece, so every edge is a whole pixel at 16 px.
MICRO = dict(rail=2.0, hook_r=1.5, leg_1=5.0, leg_gap=6.0, hook_cy=2.5, coping=(5.0, 7.0), gap=1.0,
             deck_out=1.0, rungs=(9.0, 13.0), foot=16.0, middle=False)
MICRO_BELOW_PX = 32        # the 1u coping cut is 1 px at 32 px; below that use the micro
APP_ICON_SYMBOL = 0.47     # symbol height as a share of the 1024 icon canvas (Android 66 dp safe circle)

# Name: Barlow Condensed SemiBold, outlined, hand-spaced.
NAME_TRACK = 26            # font units added after every glyph (2.6 % of the em)
NAME_SPACE = -64           # word space tightened by this (font units)
NAME_PAIRS = {"LI": -10, "DO": 0, "AV": 6, "VA": 6, "RA": -4}   # adjustments after font kerning
GAP_SYMBOL_NAME = 2 * RAIL  # 6u (2 R) from the end of the coping to the L
NAME_TOP, NAME_BASE = COPING[0], RUNGS[0] + RAIL / 2   # horizontal: cap line on the coping top, baseline on
                                                     # the first rung's underside; centred on the symbol
TWO_LINE_CAP = 14.0        # each line; LIDO from the crook top (less overshoot), BRAVA down to the foot
STACK_CAP = 8.5           # cap height of the name in the stacked lockup
STACK_GAP = 5.0            # symbol foot to name cap line

# Clear space and minimums.
CLEAR_IDEAL = 3 * RAIL     # 9u = the hook's outer diameter
CLEAR_MIN = 1 * RAIL       # 3u = one rail
MIN_SIZES = {              # lockup: (screen px, print mm, what is measured)
    "symbol": (32, 9, "symbol height; below it, the micro"),
    "symbol micro": (16, 5, "symbol height, on whole pixels"),
    "horizontal": (24, 7, "lockup height (symbol height)"),
    "two-line": (32, 9, "lockup height"),
    "stacked": (48, 14, "symbol height"),
}

# Colour. Roles first, values second.
PALETTE = [
    ("Lido Blue", "#0A6EBD", "Primary mark colour on Tile White; app icon field"),
    ("Deep End", "#0B2A4A", "Signage panels, body text, dark fields"),
    ("Tile White", "#F2F6F7", "Ground; reversed mark on Blue, Deep End and Red"),
    ("Lifeguard Red", "#E23B2E", "Safety information and swim caps only"),
    ("Lane Yellow", "#F4C21B", "Highlights: the current session, the water temperature"),
    ("Grout", "#C9D3D8", "Rules, tables and the tile grid; never the mark"),
]
BLUE, DEEP, TILE, RED, YELLOW, GROUT = (hex_ for _, hex_, _ in PALETTE)
BLACK = "#000000"
PROCESS = {  # print values are proposals until a press proof exists
    "Lido Blue": "PANTONE 2186 C (proposed) · CMYK 95 50 0 0 (proposed)",
    "Deep End": "PANTONE 2965 C (proposed) · CMYK 100 75 30 45 (proposed)",
    "Lifeguard Red": "PANTONE 7625 C (proposed) · CMYK 0 85 80 0 (proposed)",
    "Lane Yellow": "PANTONE 123 C (proposed) · CMYK 0 22 95 0 (proposed)",
}


def u(value):
    """Format a model value for sheet text: 7.5 -> '7.5u'."""
    return f"{num(value)}u"


# =============================================================================
# Geometry
# =============================================================================
def ladder(rail, hook_r, leg_1, leg_gap, hook_cy, coping, gap, deck_out, rungs, foot, middle=True, k=1.0):
    """The symbol as one compound path (nonzero-safe counters), scaled by k.

    Outline, clockwise from the bottom-left of the left coping: deck, left crook,
    first rung, right crook, right coping, down the right rail, last rung, down
    the left rail, back up through the left crook. Counters between rungs run the
    other way. The middle coping piece floats behind the rails.
    """
    h = rail / 2
    l1, l2 = leg_1, leg_1 + leg_gap
    a1, a2 = l1 - 2 * hook_r, l2 + 2 * hook_r            # deck anchor centrelines
    ro, ri = hook_r + h, hook_r - h
    c0, c1 = coping
    top, bottom = rungs[0] - h, rungs[-1] + h
    x_l0, x_l1 = a1 - h - deck_out, l1 - h - gap         # left coping
    x_r0, x_r1 = l2 + h + gap, a2 + h + deck_out         # right coping
    n = lambda v: num(v * k)
    d = (f"M{n(x_l0)} {n(c1)}V{n(c0)}H{n(a1 - h)}V{n(hook_cy)}A{n(ro)} {n(ro)} 0 0 1 {n(l1 + h)} {n(hook_cy)}"
         f"V{n(top)}H{n(l2 - h)}V{n(hook_cy)}A{n(ro)} {n(ro)} 0 0 1 {n(a2 + h)} {n(hook_cy)}"
         f"V{n(c0)}H{n(x_r1)}V{n(c1)}H{n(x_r0)}"
         + (f"V{n(c0)}H{n(a2 - h)}" if x_r0 < a2 - h else "") +
         f"V{n(hook_cy)}"
         f"A{n(ri)} {n(ri)} 0 0 0 {n(l2 + h)} {n(hook_cy)}V{n(foot)}H{n(l2 - h)}V{n(bottom)}H{n(l1 + h)}"
         f"V{n(foot)}H{n(l1 - h)}V{n(hook_cy)}A{n(ri)} {n(ri)} 0 0 0 {n(a1 + h)} {n(hook_cy)}"
         + (f"V{n(c0)}H{n(x_l1)}" if x_l1 > a1 + h else "") + f"V{n(c1)}Z")
    for upper, lower in zip(rungs, rungs[1:]):
        d += f"M{n(l1 + h)} {n(upper + h)}V{n(lower - h)}H{n(l2 - h)}V{n(upper + h)}Z"
    if middle:
        d += f"M{n(l1 + h + gap)} {n(c0)}H{n(l2 - h - gap)}V{n(c1)}H{n(l1 + h + gap)}Z"
    return d


def master_params(rail=RAIL):
    return dict(rail=rail, hook_r=HOOK_R, leg_1=LEG_1, leg_gap=LEG_GAP, hook_cy=HOOK_CY, coping=COPING, gap=GAP,
                deck_out=DECK_OUT, rungs=RUNGS, foot=FOOT)


def symbol_path(rail=RAIL, k=1.0):
    """Thinner rails (reversed file) keep centrelines, so cuts and counters open slightly."""
    return ladder(**master_params(rail), k=k)


def micro_path():
    return ladder(**MICRO)


SYMBOL_BOX = (0.0, 0.0, LEG_1 + LEG_GAP + 2 * HOOK_R + RAIL / 2 + DECK_OUT, FOOT)     # 32 × 32
MICRO_BOX = (0.0, 0.0, 16.0, 16.0)


def symbol_markup(color, rail=RAIL):
    return f'<path fill="{color}" d="{symbol_path(rail)}"/>'


# ---- path transform for font outlines (absolute M L H V Q C Z, implicit repeats) ----
TOKEN = re.compile(r"[MLHVQCZ]|-?\d*\.?\d+(?:e-?\d+)?")
ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "Z": 0}


def transform_path(d, scale, tx, ty):
    out, cmd, i, tokens = [], None, 0, TOKEN.findall(d)
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            out.append(cmd)
            if cmd == "Z":
                continue
        elif cmd == "M":
            cmd = "L"
            out.append("L")
        args = [float(t) for t in tokens[i:i + ARITY[cmd]]]
        i += ARITY[cmd]
        if cmd == "H":
            out.append(num(args[0] * scale + tx))
        elif cmd == "V":
            out.append(num(args[0] * scale + ty))
        else:
            out.append(" ".join(num(v * scale + (tx if k % 2 == 0 else ty)) for k, v in enumerate(args)))
    text = ""
    for part in out:
        text += part if part.isalpha() else (part if text[-1:].isalpha() else " " + part)
    return text


def path_xs(d, axis=0):
    """Every x (axis 0) or y (axis 1) coordinate of an absolute path, control points included."""
    xs, cmd, i, tokens = [], None, 0, TOKEN.findall(d)
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd == "Z":
                continue
        elif cmd == "M":
            cmd = "L"
        args = [float(t) for t in tokens[i:i + ARITY[cmd]]]
        i += ARITY[cmd]
        if cmd == ("H", "V")[axis]:
            xs.append(args[0])
        elif cmd not in "HV":
            xs.extend(args[axis::2])
    return xs


def ink_box(markup, w, h):
    """(x, y, w, h) covering the symbol box and every font outline in the markup.

    Font outlines overshoot the cap line and the baseline (round letters), so a
    viewBox taken from the cap height would clip them.
    """
    x0, y0, x1, y1 = 0.0, 0.0, w, h
    for d in re.findall(r' d="([^"]+)"', markup):
        if "A" in d:          # symbol paths: their extent is the symbol box, already inside (0, 0, w, h)
            continue
        xs, ys = path_xs(d), path_xs(d, 1)
        x0, x1, y0, y1 = min(x0, *xs), max(x1, *xs), min(y0, *ys), max(y1, *ys)
    return x0, y0, x1 - x0, y1 - y0


# ---- the name ------------------------------------------------------------------------
class Name:
    """LIDO BRAVA from outline_text.py output, re-spaced by the model."""

    def __init__(self, weight="semibold"):
        data = json.loads((HERE / "outlines" / f"name-{weight}.json").read_text(encoding="utf-8"))
        self.data, self.cap = data, data["metrics"]["cap_height"]
        self.glyphs, shift, text = [], 0.0, data["text"]
        for i, g in enumerate(data["glyphs"]):
            if i:
                shift += NAME_TRACK + NAME_PAIRS.get(text[i - 1] + text[i], 0)
                if text[i - 1] == " ":
                    shift += NAME_SPACE
            self.glyphs.append((g["char"], g["d"], shift))
        last = data["glyphs"][-1]
        self.ink_left = self._ink_x(data["glyphs"][0]["d"], min)
        self.ink_right = self._ink_x(last["d"], max) + shift

    @staticmethod
    def _ink_x(d, pick):
        return pick(path_xs(d))

    def lines(self):
        """Split into words: [(word, [(char, d, shift)])]."""
        words, current = [], []
        for item in self.glyphs:
            if item[0] == " ":
                words.append(current)
                current = []
            else:
                current.append(item)
        return words + [current]

    def path(self, x, baseline, cap, glyphs=None):
        """Outline with the ink's left edge at x and cap height `cap`."""
        glyphs = glyphs or [g for g in self.glyphs if g[0] != " "]
        s = cap / self.cap
        left = self._ink_x(glyphs[0][1], min) + glyphs[0][2]
        return " ".join(transform_path(d, s, x - left * s + shift * s, baseline) for _, d, shift in glyphs)

    def width(self, cap, glyphs=None):
        glyphs = glyphs or [g for g in self.glyphs if g[0] != " "]
        s = cap / self.cap
        return (self._ink_x(glyphs[-1][1], max) + glyphs[-1][2] - self._ink_x(glyphs[0][1], min) - glyphs[0][2]) * s


NAME = Name("semibold")
NAME_NEG = Name("medium")       # reversed lockups use the Medium cut: optical thinning of the name
NAME_CAP = NAME_BASE - NAME_TOP


# ---- lockups ----------------------------------------------------------------------------
def lockup(kind, color, negative=False):
    """Return (markup, width, height) in u, origin at the top-left of the ink."""
    name = NAME_NEG if negative else NAME
    rail = RAIL - NEG_DELTA if negative else RAIL
    sym = symbol_markup(color, rail)
    x = SYMBOL_BOX[2] + GAP_SYMBOL_NAME
    if kind == "horizontal":
        d = name.path(x, NAME_BASE, NAME_CAP)
        return sym + f'<path fill="{color}" d="{d}"/>', x + name.width(NAME_CAP), FOOT
    if kind == "two-line":
        cap = TWO_LINE_CAP
        lido, brava = name.lines()
        d = name.path(x, OVERSHOOT + cap, cap, lido) + " " + name.path(x, FOOT, cap, brava)
        width = x + max(name.width(cap, lido), name.width(cap, brava))
        return sym + f'<path fill="{color}" d="{d}"/>', width, FOOT
    if kind == "stacked":
        w_name = name.width(STACK_CAP)
        width = max(w_name, SYMBOL_BOX[2])
        sx = (width - SYMBOL_BOX[2]) / 2
        d = name.path((width - w_name) / 2, FOOT + STACK_GAP + STACK_CAP, STACK_CAP)
        sym = f'<path fill="{color}" d="{shift_path(symbol_path(rail), sx, 0)}"/>'
        return sym + f'<path fill="{color}" d="{d}"/>', width, FOOT + STACK_GAP + STACK_CAP
    raise ValueError(kind)


def shift_path(d, dx, dy):
    """Translate a path made of M H V A Z (the symbol's own commands)."""
    out = []
    for cmd, args in re.findall(r"([MHVAZ])([^MHVAZ]*)", d):
        v = [float(a) for a in args.split()] if args.strip() else []
        if cmd == "M":
            out.append(f"M{num(v[0] + dx)} {num(v[1] + dy)}")
        elif cmd == "H":
            out.append(f"H{num(v[0] + dx)}")
        elif cmd == "V":
            out.append(f"V{num(v[0] + dy)}")
        elif cmd == "A":
            out.append(f"A{num(v[0])} {num(v[1])} {num(v[2])} {int(v[3])} {int(v[4])} {num(v[5] + dx)} {num(v[6] + dy)}")
        else:
            out.append("Z")
    return "".join(out)


# =============================================================================
# Sheet typesetting: captions are outlines from the atlases, placed with <use>.
# =============================================================================
class Face:
    def __init__(self, key, file):
        self.key = key
        self.data = json.loads((HERE / "outlines" / file).read_text(encoding="utf-8"))
        self.upm = self.data["units_per_em"]
        self.glyphs, self.kern = self.data["glyphs"], self.data["kerning"]

    def advance(self, text, size, track=0.0):
        total, prev = 0.0, None
        for ch in text:
            g = self.glyphs.get(ch) or self.glyphs["?"]
            if prev is not None:
                total += self.kern.get(prev + ch, 0) + track * self.upm
            total += g["advance"]
            prev = ch
        return total * size / self.upm


COND = Face("c", "atlas-barlowcondensed-semibold.json")
COND_M = Face("m", "atlas-barlowcondensed-medium.json")
BODY = Face("r", "atlas-barlow-regular.json")
BODY_B = Face("b", "atlas-barlow-semibold.json")


class Sheet:
    """One manual page: a tile-grid ground, lane-line rules, outlined captions."""
    W, H, TILE = 1440, 960, 48

    def __init__(self, number, title, kicker):
        self.number, self.title, self.kicker = number, title, kicker
        self.defs, self.layers = {}, {"ground": [], "guides": [], "mark": [], "annotations": []}

    def add(self, layer, markup):
        self.layers[layer].append(markup)

    def text(self, face, content, x, y, size, fill=DEEP, track=0.0, anchor="start", layer="annotations"):
        if anchor != "start":
            w = face.advance(content, size, track)
            x -= w if anchor == "end" else w / 2
        s = size / face.upm
        parts, prev, pen = [], None, 0.0
        for ch in content:
            g = face.glyphs.get(ch) or face.glyphs["?"]
            if prev is not None:
                pen += face.kern.get(prev + ch, 0) + track * face.upm
            if g["d"]:
                gid = f"lidobrava-{face.key}{ord(ch):x}"
                self.defs.setdefault(gid, g["d"])
                parts.append(f'<use href="#{gid}" transform="translate({num(x + pen * s)} {num(y)}) scale({num(s, 4)})"/>')
            pen += g["advance"]
            prev = ch
        self.add(layer, f'<g fill="{fill}">{"".join(parts)}</g>')
        return pen * s

    def para(self, face, lines, x, y, size, leading, fill=DEEP, layer="annotations"):
        for i, line in enumerate(lines):
            self.text(face, line, x, y + i * leading, size, fill, layer=layer)
        return y + len(lines) * leading

    def lane(self, x, y, length, color=DEEP, weight=6, layer="ground"):
        """A pool-floor lane line ending in a T, the sheets' divider."""
        t = weight * 4
        self.add(layer, f'<path fill="{color}" d="M{x} {y}h{length - weight}v{-(t - weight) / 2}h{weight}v{t}h{-weight}'
                        f'v{-(t - weight) / 2}H{x}Z"/>')

    def render(self):
        g = self.TILE
        grid = " ".join(f"M{x} 0V{self.H}" for x in range(g, self.W, g)) + " " + \
               " ".join(f"M0 {y}H{self.W}" for y in range(g, self.H, g))
        head = [f'<rect width="{self.W}" height="{self.H}" fill="{TILE}"/>',
                f'<path d="{grid}" stroke="{GROUT}" stroke-width="1" stroke-opacity="0.55" fill="none"/>']
        sheet = Sheet.__new__(Sheet)
        sheet.defs, sheet.layers = self.defs, {"chrome": []}
        Sheet.text(sheet, COND, f"{self.number:02d}", 48, 118, 96, BLUE, layer="chrome")
        Sheet.text(sheet, COND, self.title.upper(), 168, 84, 44, DEEP, 0.01, layer="chrome")
        Sheet.text(sheet, BODY, self.kicker, 168, 116, 20, DEEP, layer="chrome")
        Sheet.text(sheet, COND_M, "LIDO BRAVA  ·  IDENTITY MANUAL", 1392, 66, 16, DEEP, 0.08, "end", layer="chrome")
        Sheet.text(sheet, BODY, f"v{VERSION}  ·  fictional brand, example for Inkset", 1392, 924, 14, DEEP, anchor="end",
                   layer="chrome")
        Sheet.lane(sheet, 48, 152, 1344, DEEP, 6, layer="chrome")
        defs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in sorted(self.defs.items()))
        body = head + [f"<defs>{defs}</defs>", f'<g id="chrome">{"".join(sheet.layers["chrome"])}</g>']
        for name in ("ground", "guides", "mark", "annotations"):   # stable layer ids for animation
            if self.layers[name]:
                body.append(f'<g id="{name}">{"".join(self.layers[name])}</g>')
        return svg_doc(f"0 0 {self.W} {self.H}", f"Lido Brava {self.number:02d}: {self.title}", body, self.kicker)


def place(markup, x, y, scale):
    return f'<g transform="translate({num(x)} {num(y)}) scale({num(scale, 4)})">{markup}</g>'


# =============================================================================
# Sheets
# =============================================================================
def symbol_at(cx, cy, height, color, rail=RAIL, drawing=None, box=SYMBOL_BOX):
    """The symbol centred on (cx, cy) by its ink box, `height` px tall."""
    k = height / box[3]
    markup = drawing(color) if drawing else symbol_markup(color, rail)
    return place(markup, cx - box[2] * k / 2, cy - height / 2, k)


def micro_markup(color):
    return f'<path fill="{color}" d="{micro_path()}"/>'


def wrap(face, text, size, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if line and face.advance(trial, size) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def _sketch(d, color):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="butt"/>'


def route_side(color):
    """Side view: deck slab and wall, one rail crooks over the edge, treads toward the wall."""
    return (f'<path d="M0 10H14V32" fill="none" stroke="{color}" stroke-width="3"/>'
            + _sketch("M6 8.5V6A6 6 0 0 1 18 6V32 M18 18.5H15.5 M18 26.5H15.5", color))


def route_quarter(color):
    """Three-quarter view: two side profiles one behind the other, joined by treads."""
    return (f'<path d="M0 12.5H32" stroke="{color}" stroke-width="3"/>'
            + _sketch("M4 11V7A4 4 0 0 1 12 7V32 M17 11V7A4 4 0 0 1 25 7V32 M12 21H25 M12 28H25", color))


def route_obvious(color):
    """Sun over a wave: drawn only to be rejected."""
    return (f'<circle cx="16" cy="12" r="6" fill="{color}"/>'
            f'<path d="M0 24q4-3.6 8 0t8 0 8 0 8 0" fill="none" stroke="{color}" stroke-width="2.6"/>')


def sheet_sketches():
    s = Sheet(1, "Explore", "Three ladders that differ in structure, black on white, same visible height, plus the answer everyone draws first.")
    routes = [("A", "Over the coping", symbol_markup, "Front view: the rails crook outward onto the deck and pass in front of "
               "the coping, which is cut around them. Reads as a pool ladder in one look; no other script's letter.", True),
              ("B", "Side view", route_side, "One rail over the wall. Accurate, but at 24 px it is a walking cane "
               "beside a corner; the ladder needs its second rail.", False),
              ("C", "Three-quarter", route_quarter, "Two profiles joined by treads. At 24 px the bars and the edge "
               "line form a glyph close to the CJK characters gan and ce. Rejected on the script check.", False),
              ("×", "Obvious answer", route_obvious, "Sun over a wave: every beach bar, surf school and resort. "
               "Written down first so no route drifts back towards it.", False)]
    box = (0, 0, 32, 32)
    for i, (letter, name, draw, note, chosen) in enumerate(routes):
        x = 48 + i * 340
        stroke = f'stroke="{BLUE}" stroke-width="4"' if chosen else f'stroke="{DEEP}" stroke-width="1.5" stroke-dasharray="6 6"'
        s.add("ground", f'<rect x="{x}" y="196" width="320" height="320" fill="#FFFFFF" {stroke}/>')
        s.add("mark", symbol_at(x + 160, 356, 220, BLACK, drawing=draw, box=box))
        if letter == "×":
            s.add("annotations", f'<path d="M{x + 24} 220L{x + 296} 492M{x + 296} 220L{x + 24} 492" stroke="{RED}" stroke-width="3"/>')
        s.add("mark", symbol_at(x + 16, 560, 32, BLACK, drawing=draw, box=box))
        s.add("mark", symbol_at(x + 50, 568, 16, BLACK, drawing=draw, box=box))
        s.text(BODY, "32 and 16 px, true size", x + 72, 573, 14)
        s.text(COND, f"{letter}  {name.upper()}", x, 632, 30, BLUE if chosen else DEEP, 0.02)
        s.para(BODY, wrap(BODY, note, 17, 300), x, 666, 17, 26)
    s.add("annotations", f'<rect x="48" y="808" width="1344" height="80" fill="{YELLOW}"/>')
    s.text(COND, "SELECTED: A", 72, 858, 30, DEEP, 0.02)
    s.text(BODY, "Keep: two rails crooked outward, the coping cut around them, two rungs in the water.", 260, 856, 20)
    return s.render()


def sheet_construction():
    s = Sheet(2, "Construction", "The master on its unit grid. Every number on this page is printed from the model in generate.py.")
    k, ox, oy = 19, 72, 196
    cols, rows = int(SYMBOL_BOX[2]), int(SYMBOL_BOX[3])
    s.add("ground", f'<rect x="{ox}" y="{oy}" width="{cols * k}" height="{rows * k}" fill="#FFFFFF"/>')
    grid = " ".join(f"M{ox + i * k} {oy}v{rows * k}" for i in range(cols + 1)) + " " + \
           " ".join(f"M{ox} {oy + j * k}h{cols * k}" for j in range(rows + 1))
    s.add("guides", f'<path d="{grid}" stroke="{GROUT}" stroke-width="1" fill="none"/>')
    edge = f'<rect x="-2" y="{COPING[0]}" width="{cols + 4}" height="{COPING[1] - COPING[0]}" fill="{YELLOW}" fill-opacity="0.45"/>'
    s.add("guides", place(edge, ox, oy, k))
    s.add("mark", place(symbol_markup(BLUE), ox, oy, k))
    l1, l2 = LEG_1, LEG_1 + LEG_GAP
    w = 1.2 / k
    dash = f'stroke-dasharray="{4 / k} {4 / k}"'
    guides = [f"M{l1} -1.5V{FOOT + 1.5}", f"M{l2} -1.5V{FOOT + 1.5}"] + [f"M-1.5 {r}H{cols + 1.5}" for r in RUNGS] + \
             [f"M{l1 - 2 * HOOK_R} -1.5V{COPING[0]}", f"M{l2 + 2 * HOOK_R} -1.5V{COPING[0]}"]
    marks = "".join(f'<path d="{g}" stroke="{RED}" stroke-width="{w}" {dash} fill="none"/>' for g in guides)
    for cx in (l1 - HOOK_R, l2 + HOOK_R):
        marks += (f'<circle cx="{cx}" cy="{HOOK_CY}" r="{HOOK_R}" fill="none" stroke="{RED}" stroke-width="{w}"/>'
                  f'<circle cx="{cx}" cy="{HOOK_CY}" r="{3 / k}" fill="{RED}"/>')
    for gx in (l1 - RAIL / 2 - GAP, l1 + RAIL / 2, l2 - RAIL / 2 - GAP, l2 + RAIL / 2):   # the four coping cuts
        marks += f'<rect x="{gx}" y="{COPING[0] - 0.6}" width="{GAP}" height="{COPING[1] - COPING[0] + 1.2}" fill="{RED}" fill-opacity="0.35"/>'
    s.add("guides", place(marks, ox, oy, k))
    right = ox + cols * k
    s.text(COND, f"R {u(HOOK_R)}", ox + (l1 - HOOK_R) * k - 22, oy - 12, 16, RED)
    s.text(BODY, f"1u = {k} px on this page  ·  grid {cols} × {rows}u  ·  yellow: the coping, y {num(COPING[0])}–{num(COPING[1])}"
           f"  ·  red: the {u(GAP)} cuts", ox, oy + rows * k + 34, 15)
    rows_ = [("Rail, rung, coping", u(RAIL), "clear-space unit R"),
             ("Crook radius", u(HOOK_R), f"outer {u(HOOK_R + RAIL / 2)} · inner {u(HOOK_R - RAIL / 2)}"),
             ("Rail centrelines", f"{num(l1)} / {num(l2)}", f"{u(LEG_GAP - RAIL)} of water between"),
             ("Deck anchors", f"x {num(l1 - 2 * HOOK_R)} / {num(l2 + 2 * HOOK_R)}", "crooks turn outward"),
             ("Coping", f"y {num(COPING[0])}–{num(COPING[1])}", f"runs {u(DECK_OUT)} past the anchors"),
             ("Coping cuts", u(GAP), "either side of each rail"),
             ("Rungs", " / ".join(num(r) for r in RUNGS), f"{u(RUNGS[1] - RUNGS[0])} pitch, in the water"),
             ("Ink box", f"{u(SYMBOL_BOX[2])} × {u(SYMBOL_BOX[3])}", "viewBox tight to ink")]
    tx = 760
    s.text(COND, "MEASUREMENTS", tx, 220, 26, BLUE, 0.03)
    for i, (label, value, note) in enumerate(rows_):
        ty = 272 + i * 46
        s.add("ground", f'<path d="M{tx} {ty + 15}H1392" stroke="{GROUT}" stroke-width="1.5"/>')
        s.text(BODY, label, tx, ty, 18)
        s.text(COND, value, tx + 210, ty, 21, DEEP, 0.02)
        s.text(BODY, note, tx + 390, ty, 15)
    s.para(BODY, wrap(BODY, "Every straight edge sits on a whole unit, so the master is on-pixel at 32 px. The crooks are "
                      "concentric arcs with the rail width as the radial step. The coping is the pool edge: it runs behind "
                      f"the rails and is cut {u(GAP)} either side of each one, so the rails read as passing in front of it "
                      "and over it. The water starts under the coping; both rungs stand in it.", 17, 632), tx, 680, 17, 27)
    return s.render()


def ladder_row(s, x, base, heights, drawing, box, color=DEEP):
    for h in heights:
        w = h * box[2] / box[3]
        s.add("mark", place(drawing(color), x, base - h, h / box[3]))
        s.text(BODY, f"{h}", x, base + 22, 14)
        x += max(w, 18) + 30
    return x


def sheet_reductions():
    s = Sheet(3, "Refine and reduce", f"Find the first failure; change only what failed. The micro drawing takes over below {MICRO_BELOW_PX} px.")
    heights = (96, 64, 48, 32, 24, 16)
    s.text(COND, "MASTER", 48, 216, 22, BLUE, 0.04)
    ladder_row(s, 48, 340, heights, symbol_markup, SYMBOL_BOX)
    s.text(COND, "MICRO, DRAWN ON 16 PX", 48, 410, 22, BLUE, 0.04)
    ladder_row(s, 48, 534, heights, micro_markup, MICRO_BOX)
    px24 = 24 / FOOT
    note = (f"First failure: at 24 px the {u(GAP)} coping cuts are {num(px24 * GAP)} px, so the coping fuses into the "
            "rails and the ladder becomes a cross. The micro keeps the crooks, deck ends and two rungs, drops the "
            "middle coping piece and puts every edge on a whole pixel at 16 px.")
    s.para(BODY, wrap(BODY, note, 17, 640), 48, 594, 17, 27)
    for i, (title, drawing, box) in enumerate((("MASTER AT 16 PX", symbol_markup, SYMBOL_BOX),
                                               ("MICRO AT 16 PX", micro_markup, MICRO_BOX))):
        z, x0, y0 = 18, 768 + i * 320, 196
        k = 16 / box[3] * z
        s.add("ground", f'<rect x="{x0}" y="{y0}" width="{16 * z}" height="{16 * z}" fill="#FFFFFF"/>')
        s.add("mark", place(drawing(BLUE), x0 + round((16 - 16 * box[2] / box[3]) / 2) * z, y0, k))
        grid = " ".join(f"M{x0 + j * z} {y0}v{16 * z}M{x0} {y0 + j * z}h{16 * z}" for j in range(17))
        s.add("guides", f'<path d="{grid}" stroke="{DEEP}" stroke-opacity="0.3" stroke-width="1" fill="none"/>')
        s.text(COND, title, x0, y0 + 16 * z + 30, 20, DEEP, 0.04)
    s.para(BODY, ["Grey: the 16 px pixel grid at 18×. Master edges fall inside pixels;",
                  "micro edges sit on them, so the micro renders crisp."], 768, 548, 15, 22)
    y = 668
    s.lane(48, y, 1344, GROUT, 4)
    s.text(COND, "POSITIVE AND REVERSED", 48, y + 50, 22, BLUE, 0.04)
    s.add("ground", f'<rect x="48" y="{y + 70}" width="260" height="190" fill="#FFFFFF"/>')
    s.add("ground", f'<rect x="308" y="{y + 70}" width="260" height="190" fill="{DEEP}"/>')
    s.add("mark", symbol_at(178, y + 165, 150, BLUE))
    s.add("mark", symbol_at(438, y + 165, 150, TILE, RAIL - NEG_DELTA))
    s.para(BODY, wrap(BODY, f"The reversed file is drawn, not inverted: rails and rungs are {u(RAIL - NEG_DELTA)} instead of "
                      f"{u(RAIL)} (−{num(NEG_DELTA / RAIL * 100, 0)} %), and the name uses the Medium cut. Light on "
                      "Deep End spreads; at equal geometry the reversed ladder looks one weight heavier.", 17, 380),
           600, y + 96, 17, 27)
    s.text(COND, "PRINT LADDER, MM", 1020, y + 50, 22, BLUE, 0.04)
    x = 1020
    for mm in (5, 6, 8, 10, 12):
        h = mm * 3.78
        small = mm < 9
        drawing, box = (micro_markup, MICRO_BOX) if small else (symbol_markup, SYMBOL_BOX)
        s.add("mark", place(drawing(DEEP), x, y + 160 - h, h / box[3]))
        s.text(BODY, f"{mm}", x, y + 184, 14)
        x += h * box[2] / box[3] + 26
    s.text(BODY, "Print ladder: proportion on screen only. Print minimums wait for a press proof.", 600, y + 240, 15, RED)
    return s.render()


def sheet_lockups():
    s = Sheet(4, "Lockups and clear space", "Three lockups, drawn once. Users pick a file; nobody rebuilds a lockup.")

    def show(kind, x, y, scale, title):
        markup, w, h = lockup(kind, BLUE)
        ideal, minimum = CLEAR_IDEAL * scale, CLEAR_MIN * scale
        s.text(COND, title, x, y, 22, BLUE, 0.04)
        x0, y0 = x + ideal, y + 24 + ideal
        s.add("guides", f'<rect x="{x0 - ideal}" y="{y0 - ideal}" width="{w * scale + 2 * ideal}" height="{h * scale + 2 * ideal}" '
                        f'fill="#FFFFFF" stroke="{RED}" stroke-width="1.5" stroke-dasharray="6 5"/>')
        s.add("guides", f'<rect x="{x0 - minimum}" y="{y0 - minimum}" width="{w * scale + 2 * minimum}" '
                        f'height="{h * scale + 2 * minimum}" fill="none" stroke="{DEEP}" stroke-width="1" stroke-opacity="0.5"/>')
        s.add("mark", place(markup, x0, y0, scale))
        return y0 + h * scale + ideal

    bottom = show("horizontal", 48, 206, 4.2, "HORIZONTAL  ·  PRIMARY")
    show("two-line", 48, bottom + 40, 4.2, "TWO-LINE  ·  NARROW SPACES")
    show("stacked", 1010, 206, 4.2, "STACKED  ·  CAPS, SQUARE FORMATS")
    s.add("guides", f'<rect x="1010" y="640" width="{RAIL * 6}" height="18" fill="{RED}"/>')
    s.text(COND, "R", 1040, 656, 20, RED)
    s.para(BODY, [f"Red dashed: ideal clear space, {u(CLEAR_IDEAL)} (3 R).",
                  f"Thin line: minimum, {u(CLEAR_MIN)} (1 R). R = one rail.",
                  "Measured from the ink on every side; the unit", "comes from the mark, so it scales with it."],
           1070, 656, 16, 24)
    y = 752
    s.lane(48, y - 14, 1344, GROUT, 4)
    cols = (48, 300, 480, 720)
    for c, head in zip(cols, ("LOCKUP", "SCREEN MIN.", "PRINT MIN. (PROPOSED)", "MEASURED ON")):
        s.text(COND, head, c, y + 24, 16, BLUE, 0.06)
    for i, (kind, (px, mm, what)) in enumerate(MIN_SIZES.items()):
        yy = y + 52 + i * 24
        for c, v, f in zip(cols, (kind.capitalize(), f"{px} px", f"{mm} mm", what), (BODY_B, BODY, BODY, BODY)):
            s.text(f, v, c, yy, 16)
    return s.render()


def sheet_colour():
    s = Sheet(5, "Colour and value", "Choose the mark colour by how light or dark the ground is, not by taste.")
    for i, (name, hex_, role) in enumerate(PALETTE):
        x, y = 48 + (i % 3) * 452, 196 + (i // 3) * 176
        s.add("ground", f'<rect x="{x}" y="{y}" width="112" height="144" fill="{hex_}" stroke="{GROUT}" stroke-width="1"/>')
        s.text(COND, name.upper(), x + 132, y + 28, 24, DEEP, 0.03)
        r, g, b = (int(hex_[j:j + 2], 16) for j in (1, 3, 5))
        s.text(BODY, f"{hex_}  ·  RGB {r} {g} {b}", x + 132, y + 56, 16)
        ratios = [f"{contrast(hex_, g):.1f}:1 on {n}" for g, n in ((TILE, "Tile"), (DEEP, "Deep End")) if g != hex_]
        s.text(BODY, "  ·  ".join(ratios), x + 132, y + 80, 15)
        s.para(BODY, wrap(BODY, role, 15, 290), x + 132, y + 106, 15, 21)
    y = 570
    s.lane(48, y, 1344, GROUT, 4)
    s.text(COND, "VALUE MATRIX", 48, y + 48, 22, BLUE, 0.04)
    grounds = [("Tile White", TILE, BLUE, "Lido Blue"), ("Light photo", "#BFD7E3", DEEP, "Deep End"),
               ("Lido Blue", BLUE, TILE, "Tile White*"), ("Deep End", DEEP, TILE, "Tile White*"),
               ("Lifeguard Red", RED, TILE, "Tile White*"), ("Lane Yellow", YELLOW, DEEP, "Deep End"),
               ("Dark photo", "#22323F", TILE, "Tile White*")]
    for i, (gname, ground, ink, label) in enumerate(grounds):
        x = 48 + i * 192
        s.add("ground", f'<rect x="{x}" y="{y + 68}" width="176" height="150" fill="{ground}" stroke="{GROUT}" stroke-width="1"/>')
        s.add("mark", symbol_at(x + 88, y + 143, 104, ink, RAIL - NEG_DELTA if ink == TILE else RAIL))
        ratio = contrast(ink, ground)
        s.text(BODY_B, gname, x, y + 246, 15)
        s.text(BODY, f"mark: {label}", x, y + 268, 15)
        s.text(BODY, f"{ratio:.1f}:1", x, y + 290, 15)
    s.para(BODY, [f"* reversed file. Never Lido Blue on Deep End ({contrast(BLUE, DEEP):.1f}:1) or on Lifeguard Red "
                  f"({contrast(BLUE, RED):.1f}:1). On photos, place the mark on a flat area;",
                  "if the image has none, use a Tile White or Deep End field. Print references in brand.json are proposals until a press proof."],
           48, 892, 15, 22)
    return s.render()


def sheet_type():
    s = Sheet(6, "Typography", "Barlow Condensed speaks on signs; Barlow reads in paragraphs. Both SIL Open Font License.")
    s.text(COND, "BARLOW CONDENSED SEMIBOLD  ·  SIGNS, NUMBERS, LABELS", 48, 214, 18, BLUE, 0.06)
    s.text(COND, "WATER 14 °C", 44, 352, 150, DEEP, 0.005)
    s.text(COND, "LANES 1–6  ·  OPEN 07:00–21:00", 48, 420, 50, DEEP, 0.02)
    s.text(COND_M, "ABCDEFGHIJKLMNOPQRSTUVWXYZ  0123456789  ÑÉÁ", 48, 470, 30, DEEP, 0.04)
    s.text(COND, "BARLOW REGULAR / SEMIBOLD  ·  READING", 820, 214, 18, BLUE, 0.06)
    s.para(BODY, wrap(BODY, "The sea fills the pool on the rising tide and drains it on the falling one. The water follows "
                      "the bay: 26 °C in August, 11 °C in February. The winter club swims every morning at 07:30, all year.",
                      21, 560), 820, 262, 21, 33)
    s.text(BODY_B, "Lockers and first aid are on the left.", 820, 440, 21)
    y = 540
    s.lane(48, y, 1344, GROUT, 4)
    cols = (48, 270, 560, 790, 940, 1160)
    for c, h in zip(cols, ("ROLE", "FACE", "SIZE / LEADING", "TRACKING", "CASE", "SUBSTITUTE")):
        s.text(COND, h, c, y + 46, 16, BLUE, 0.06)
    rows = [("Sign heading", "Barlow Condensed SemiBold", "cap ≥ 60 mm", "+1 %", "Capitals", "Arial Narrow Bold"),
            ("Timetable", "Barlow Condensed Medium", "32 / 40 px", "+2 %", "Capitals", "Arial Narrow"),
            ("Screen heading", "Barlow SemiBold", "28 / 34 px", "0", "Sentence", "Arial Bold"),
            ("Body", "Barlow Regular", "18 / 28 px", "0", "Sentence", "Arial"),
            ("Label", "Barlow Condensed SemiBold", "14 / 18 px", "+8 %", "Capitals", "Arial Narrow Bold")]
    for i, row in enumerate(rows):
        yy = y + 84 + i * 32
        for j, (c, v) in enumerate(zip(cols, row)):
            s.text(BODY_B if j == 0 else BODY, v, c, yy, 16)
    s.para(BODY, ["LIDO BRAVA is never typed. It is an outlined drawing with its own spacing (track +26/1000, word space −64/1000);",
                  "typed in Barlow Condensed it comes out looser and loses its alignment to the coping and the rung.",
                  "Source: github.com/google/fonts, ofl/barlow and ofl/barlowcondensed, version 1.408. Distribute under the OFL."],
           48, 832, 16, 25)
    return s.render()


def sheet_misuse():
    s = Sheet(7, "Misuse", "Ten plausible mistakes and their fixes. Anything not covered goes to the identity owner (manual, Exceptions).")
    horiz, hw, hh = lockup("horizontal", BLUE)
    sym = symbol_markup(BLUE)
    sw, sh = SYMBOL_BOX[2], SYMBOL_BOX[3]
    typed_x = SYMBOL_BOX[2] + GAP_SYMBOL_NAME
    cases = [
        ("Stretched", f'<g transform="scale(1.4 0.75)">{horiz}</g>', (hw * 1.4, hh * 0.75), "Scale both axes together."),
        ("Rounded ends", f'<path d="{symbol_path()}" fill="{BLUE}" stroke="{BLUE}" stroke-width="2" '
                         f'stroke-linejoin="round"/>', (sw, sh), "Rails end flat. Use the file."),
        ("Micro used large", micro_markup(BLUE), (16, 16), f"Micro only below {MICRO_BELOW_PX} px tall."),
        ("Name dropped", sym + f'<path fill="{BLUE}" d="{NAME.path(typed_x, FOOT, NAME_CAP)}"/>', (hw, sh),
         "Cap line on the coping top."),
        ("Red mark", horiz.replace(BLUE, RED), (hw, hh), "Red is for safety notices."),
        ("Outlined", f'<g fill="none" stroke="{BLUE}" stroke-width="0.6">{horiz.replace(f"fill=\"{BLUE}\"", "")}</g>',
         (hw, hh), "Solid fills only."),
        ("Wave added", sym + f'<path d="M-2 35q3.4-3 6.75 0t6.75 0 6.75 0 6.75 0" fill="none" stroke="{BLUE}" stroke-width="1.6"/>',
         (sw + 2, 37), "The coping already says pool."),
        ("Inside a circle", f'<circle cx="{sw / 2}" cy="{sh / 2}" r="{sh * 0.68}" fill="{BLUE}"/>' + symbol_markup(TILE),
         (sw, sh), "No containers; keep clear space."),
        ("Tilted", f'<g transform="rotate(-14 {hw / 2} {hh / 2})">{horiz}</g>', (hw, hh * 1.6), "Always upright."),
        ("Typed name", sym, (hw, hh), "Use the outlined lockup file."),
    ]
    for i, (title, art, (aw, ah), fix) in enumerate(cases):
        col, row = i % 5, i // 5
        x, y = 48 + col * 272, 196 + row * 352
        s.add("ground", f'<rect x="{x}" y="{y}" width="256" height="232" fill="#FFFFFF" stroke="{GROUT}" stroke-width="1"/>')
        scale = min(200 / aw, 150 / ah)
        s.add("mark", place(art, x + 128 - aw * scale / 2, y + 120 - ah * scale / 2, scale))
        if title == "Typed name":
            s.text(BODY, "Lido Brava", x + 128 - aw * scale / 2 + typed_x * scale, y + 120 - ah * scale / 2 + NAME_BASE * scale,
                   NAME_CAP * scale * 1.4, BLUE)
        s.add("annotations", f'<path d="M{x + 218} {y + 16}l22 22m0 -22l-22 22" stroke="{RED}" stroke-width="4"/>')
        s.text(COND, f"{i + 1:02d}  {title.upper()}", x, y + 266, 20, DEEP, 0.03)
        s.text(BODY, fix, x, y + 292, 16)
    return s.render()


def sheet_applications():
    s = Sheet(8, "Applications", "Real content at real proportions. Each piece names the file it uses.")
    # 1. Entrance sign, 2400 × 600 mm enamel, drawn at 0.3 px/mm.
    x, y, k = 48, 196, 0.3
    W, H = 2400 * k, 600 * k
    s.add("ground", f'<rect x="{x}" y="{y}" width="{W}" height="{H}" fill="{DEEP}"/>')
    markup, w, h = lockup("horizontal", TILE, negative=True)
    sc = H * 0.5 / h
    s.add("mark", place(markup, x + H * 0.25, y + H * 0.25, sc))
    s.add("annotations", f'<rect x="{x + W - 150}" y="{y}" width="150" height="{H}" fill="{YELLOW}"/>')
    s.text(COND, "14 °C", x + W - 75, y + 92, 52, DEEP, 0.01, "middle")
    s.text(COND_M, "WATER TODAY", x + W - 75, y + 122, 17, DEEP, 0.06, "middle")
    s.text(BODY, "Entrance sign, enamel, 2400 × 600 mm  ·  " + fname("lockup-horizontal", "reversed", "tile").split("/")[1], x, y + H + 26, 15)
    # 2. Silicone swim cap, one colour.
    cx, top = 1110, 206
    cap = (f'<path d="M{cx - 170} {top + 190}C{cx - 170} {top - 30} {cx + 170} {top - 30} {cx + 170} {top + 190}'
           f'C{cx + 90} {top + 214} {cx - 90} {top + 214} {cx - 170} {top + 190}Z" fill="{RED}"/>')
    s.add("ground", cap)
    st, sw_, sh_ = lockup("stacked", TILE, negative=True)
    sc = 120 / sh_
    s.add("mark", place(st, cx - sw_ * sc / 2, top + 50, sc))
    s.text(BODY, "Silicone swim cap, one colour  ·  lockup-stacked_reversed", cx - 170, top + 244, 15)
    # 3. Wristband 250 × 25 mm at 2.6 px/mm.
    x, y, k = 48, 470, 2.6
    s.add("ground", f'<rect x="{x}" y="{y}" width="{250 * k}" height="{25 * k}" rx="{10 * k}" fill="{BLUE}"/>')
    sc = 25 * k * 0.56 / h
    s.add("mark", place(markup, x + 16 * k, y + 25 * k * 0.22, sc))
    s.text(COND, "LOCKER 112", x + 250 * k - 20 * k, y + 25 * k * 0.66, 26, TILE, 0.04, "end")
    s.text(BODY, f"Wristband 250 × 25 mm: lockup {num(25 * 0.56)} mm tall (minimum {MIN_SIZES['horizontal'][1]} mm, proposed)",
           x, y + 25 * k + 26, 15)
    # 4. Lane timetable board.
    x, y = 48, 604
    s.add("ground", f'<rect x="{x}" y="{y}" width="780" height="290" fill="{DEEP}"/>')
    s.add("mark", place(lockup("horizontal", TILE, True)[0], x + 28, y + 22, 1.5))
    s.text(COND_M, "TODAY", x + 752, y + 54, 22, YELLOW, 0.06, "end")
    sessions = [("06:30", "Winter club", "1–2", False), ("07:30", "Open swim", "1–6", True),
                ("09:00", "School lessons", "5–6", False), ("12:00", "Lane swimming", "1–4", False),
                ("18:30", "Water polo", "5–6", False)]
    for i, (t, what, lanes, now) in enumerate(sessions):
        yy = y + 112 + i * 38
        if now:
            s.add("annotations", f'<rect x="{x + 16}" y="{yy - 29}" width="748" height="38" fill="{YELLOW}"/>')
        col = DEEP if now else TILE
        s.text(COND_M, t, x + 28, yy, 28, col, 0.02)
        s.text(COND_M, what.upper(), x + 140, yy, 28, col, 0.02)
        s.text(COND_M, f"LANES {lanes}", x + 752, yy, 28, col, 0.02, "end")
    s.text(BODY, "Lane timetable, 1200 × 450 mm, Barlow Condensed Medium; yellow marks the session in progress", x, y + 290 + 24, 15)
    # 5. App icon.
    x, y = 880, 556
    s.add("ground", f'<rect x="{x}" y="{y}" width="260" height="260" fill="{BLUE}"/>')
    s.add("mark", symbol_at(x + 130, y + 130, 260 * APP_ICON_SYMBOL, TILE, RAIL - NEG_DELTA))
    s.add("ground", f'<rect x="{x + 290}" y="{y}" width="120" height="120" rx="27" fill="{BLUE}"/>')
    s.add("mark", symbol_at(x + 350, y + 60, 120 * APP_ICON_SYMBOL, TILE, RAIL - NEG_DELTA))
    s.add("ground", f'<rect x="{x + 290}" y="{y + 150}" width="40" height="40" rx="9" fill="{BLUE}"/>')
    s.add("mark", symbol_at(x + 310, y + 170, 16, TILE, drawing=micro_markup, box=MICRO_BOX))
    s.para(BODY, [f"App icon: unmasked 1024 master, symbol {num(APP_ICON_SYMBOL * 100, 0)} % of the canvas;",
                  "120 and 40 px previews. At 40 px the 16 px micro is used."], x, y + 290, 15, 22)
    return s.render()


# =============================================================================
# Masters and brand.json
# =============================================================================
def box_str(box, pad=0.0):
    x, y, w, h = box
    return f"{num(x - pad)} {num(y - pad)} {num(w + 2 * pad)} {num(h + 2 * pad)}"


def fname(role, variant, colour, size=None):
    """brand_role_variant_colour[_size]_version.svg, as the manual's file table names them."""
    return f"masters/lidobrava_{role}_{variant}_{colour}{'_' + size if size else ''}_v{VERSION}.svg"


def masters():
    files = {}
    title = "Lido Brava"
    variants = [("positive", "blue", BLUE, RAIL), ("reversed", "tile", TILE, RAIL - NEG_DELTA), ("onecolor", "black", BLACK, RAIL)]
    for variant, cname, color, rail in variants:
        files[fname("symbol", variant, cname)] = svg_doc(box_str(SYMBOL_BOX), title, [symbol_markup(color, rail)])
        for kind in ("horizontal", "two-line", "stacked"):
            markup, w, h = lockup(kind, color, negative=(variant == "reversed"))
            files[fname(f"lockup-{kind}", variant, cname)] = svg_doc(box_str(ink_box(markup, w, h)), title, [markup])
    for variant, cname, color in (("positive", "blue", BLUE), ("reversed", "tile", TILE), ("onecolor", "black", BLACK)):
        files[fname("symbol-micro", variant, cname, "16px")] = svg_doc(box_str(MICRO_BOX), title, [micro_markup(color)])
    name = f'<path fill="{BLUE}" d="{NAME.path(0, NAME_CAP, NAME_CAP)}"/>'
    files[fname("name", "positive", "blue")] = svg_doc(box_str(ink_box(name, NAME.width(NAME_CAP), NAME_CAP)), title, [name])
    # App icon: 1024 unmasked square. Symbol 47 % of the height so its far corners stay inside
    # the Android adaptive 66 dp safe circle (33 dp of 108) and the 40 % maskable circle.
    scale = 1024 * APP_ICON_SYMBOL / SYMBOL_BOX[3]
    ox = (1024 - SYMBOL_BOX[2] * scale) / 2
    oy = (1024 - SYMBOL_BOX[3] * scale) / 2
    sym = shift_path(scale_symbol(scale, RAIL - NEG_DELTA), ox, oy)
    files[fname("appicon", "unmasked", "blue", "1024px")] = svg_doc(
        "0 0 1024 1024", title, [f'<rect width="1024" height="1024" fill="{BLUE}"/>',
                                 f'<path fill="{TILE}" d="{sym}"/>'])
    # Foreground layer alone (Android adaptive / layered icons); the background layer is a flat Lido Blue fill.
    files[fname("appicon-foreground", "reversed", "tile", "1024px")] = svg_doc(
        "0 0 1024 1024", title, [f'<path fill="{TILE}" d="{sym}"/>'])
    return files


def scale_symbol(k, rail):
    """The symbol path rebuilt at a scale (no transforms in distribution files)."""
    return symbol_path(rail, k)


def brand_json():
    """Manual data plus the check_svg.py manifest schema (palette roles, files keyed by path)."""
    min_px = {"symbol": 32, "two-line": MIN_SIZES["two-line"][0], "horizontal": MIN_SIZES["horizontal"][0],
              "stacked": round(MIN_SIZES["stacked"][0] * (FOOT + STACK_GAP + STACK_CAP) / FOOT)}
    files = {}
    for variant, colour in (("positive", "blue"), ("reversed", "tile"), ("onecolor", "black")):
        role = {"positive": "master", "reversed": "negative", "onecolor": "one-color"}[variant]
        for mark in ("symbol", "lockup-horizontal", "lockup-two-line", "lockup-stacked"):
            entry = {"role": role, "mark": mark, "padding": 0, "min_size": min_px[mark.replace("lockup-", "")]}
            if variant == "positive" and mark == "symbol":
                entry["micro"] = fname("symbol-micro", "positive", "blue", "16px")
            if variant == "reversed":
                cut = mark != "symbol"
                entry["optical_variant"] = {
                    "of": fname(mark, "positive", "blue"),
                    "max_delta": 3.0 if cut else NEG_DELTA,
                    "reason": f"rails, rungs and coping {num(RAIL - NEG_DELTA)}u instead of {num(RAIL)}u"
                              + ("; name in Barlow Condensed Medium" if cut else "")
                              + ": light on Deep End spreads"}
            files[fname(mark, variant, colour)] = entry
        files[fname("symbol-micro", variant, colour, "16px")] = {"role": {"master": "icon"}.get(role, role),
                                                                  "mark": "symbol-micro", "min_size": 16}
    files[fname("name", "positive", "blue")] = {"role": "master", "mark": "name", "padding": 0}
    files[fname("appicon", "unmasked", "blue", "1024px")] = {"role": "icon", "mark": "appicon"}
    files[fname("appicon-foreground", "reversed", "tile", "1024px")] = {"role": "icon", "mark": "appicon-fg",
                                                                        "targets": ["android", "maskable"]}
    for sheet in ("01-explore", "02-construction", "03-refine-reduce", "04-lockups-clearspace", "05-colour-value",
                  "06-typography", "07-misuse", "08-applications"):
        files[f"sheets/{sheet}.svg"] = {"role": "sheet"}
    return json.dumps({
        "brand": "lidobrava", "name": "Lido Brava", "version": VERSION, "status": "fictional example",
        "id_prefix": "lidobrava-",
        "palette": {"ink": BLUE, "paper": TILE, "dark": DEEP, "accent": YELLOW, "alert": RED, "rule": GROUT,
                    "black": BLACK},
        "colours": [{"name": n, "hex": h, "role": r, "print": PROCESS.get(n, "screen only"),
                     "contrast_on_tile_white": round(contrast(h, TILE), 2)} for n, h, r in PALETTE],
        "type": {
            "display": {"family": "Barlow Condensed", "weights": [500, 600], "role": "signs, numbers, labels, headings",
                        "fallback": "'Arial Narrow', sans-serif",
                        "source": "https://github.com/google/fonts/tree/main/ofl/barlowcondensed",
                        "license": "SIL OFL 1.1", "version": "1.408"},
            "reading": {"family": "Barlow", "weights": [400, 600], "role": "paragraphs, screen text",
                        "fallback": "Arial, sans-serif", "source": "https://github.com/google/fonts/tree/main/ofl/barlow",
                        "license": "SIL OFL 1.1", "version": "1.408"},
            "logotype": {"drawing": "outlined from Barlow Condensed SemiBold; reversed lockups use Medium",
                     "tracking_per_1000": NAME_TRACK, "word_space_per_1000": NAME_SPACE, "pairs": NAME_PAIRS,
                     "horizontal_lockup": {"cap_line_y": NAME_TOP, "baseline_y": NAME_BASE, "gap_u": GAP_SYMBOL_NAME}},
        },
        "unit": {"name": "u", "master_viewbox_units": 1, "R": RAIL},
        "clear_space": {"ideal": CLEAR_IDEAL, "minimum": CLEAR_MIN, "unit": "u", "measured_from": "ink"},
        "minimum_sizes": {k: {"screen_px": v[0], "print_mm_proposed": v[1], "measure": v[2]} for k, v in MIN_SIZES.items()},
        "micro": {"file": fname("symbol-micro", "positive", "blue", "16px"), "use_below_px": MICRO_BELOW_PX},
        "app_icon": {"composite": fname("appicon", "unmasked", "blue", "1024px"),
                     "foreground": fname("appicon-foreground", "reversed", "tile", "1024px"),
                     "background": BLUE, "symbol_height": f"{num(APP_ICON_SYMBOL * 100, 0)} % of the canvas"},
        "files": files,
        "pending": ["press proof for CMYK/Pantone values", "print minimum sizes", "enamel sign sample at 10 m",
                    "silicone cap print test", "script-resemblance read by a second reader"],
    }, indent=2, ensure_ascii=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=HERE)
    out = parser.parse_args().out
    files = masters()
    sheets = [sheet_sketches, sheet_construction, sheet_reductions, sheet_lockups, sheet_colour, sheet_type,
              sheet_misuse, sheet_applications]
    names = ["01-explore", "02-construction", "03-refine-reduce", "04-lockups-clearspace", "05-colour-value",
             "06-typography", "07-misuse", "08-applications"]
    for name, fn in zip(names, sheets):
        files[f"sheets/{name}.svg"] = fn()
    for path in list(files):   # brand-prefixed ids, so two inlined files never collide
        if path.endswith(".svg"):
            files[path] = (files[path].replace('aria-labelledby="title desc"', 'aria-labelledby="lidobrava-title lidobrava-desc"')
                           .replace('aria-labelledby="title"', 'aria-labelledby="lidobrava-title"')
                           .replace('id="title"', 'id="lidobrava-title"').replace('id="desc"', 'id="lidobrava-desc"'))
    files["brand.json"] = brand_json()
    for path in write(out, files):
        print(path)


if __name__ == "__main__":
    main()
