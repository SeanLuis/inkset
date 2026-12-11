"""Ostra emblem geometry: one model, every tier. Python 3 standard library only.

Everything the masters, sheets and manual print comes from the MODEL block below.
Coordinates are emblem units on a 240 × 240 canvas centred on (120, 120); 1u = 2.
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_tools"))
from svglib import Outline, num, transform_path  # noqa: E402

HERE = Path(__file__).resolve().parent

# ---- MODEL ---------------------------------------------------------------------
U = 2.0                      # 1u in emblem units
C = (120.0, 120.0)           # centre of the seal
PRECISION = 2

ROPE_R = 54 * U              # rope centreline radius
ROPE_W = 6 * U               # rope band width (outer edge 57u)
ROPE_TURNS = 68              # visible strand turns around the seal (strands A and B alternate)
ROPE_LAY = 40                # lay angle of each turn to the rope axis, degrees
ROPE_GAP = 0.6 * U           # groove where a strand passes behind its neighbour
ROPE_BOW = -0.07             # S-curvature of a turn, as a fraction of the pitch
ROPE_FIBRE = 0.0             # fibre slit along each turn (a hole: works in one ink)
ROPE_FIBRE_AT = 0.2          # slit offset toward the shadow side, fraction of strand width
ROPE_STEP = 1.6              # node spacing on strand edges

FRAME_R = 50 * U             # hairline frame outside the text band
INNER_R = 37 * U             # ring between text band and the shell field
RULE_W = 0.75 * U            # both rings

NAME_CAP = 8 * U             # OSTRA cap height on the top arc
NAME_BASE_R = 39.5 * U       # baseline radius (letters grow outward)
NAME_TRACK = 0.14            # tracking in em, applied on the mid-cap radius
SUB_CAP = 5 * U              # RÍA DE VADAL cap height on the bottom arc
SUB_BASE_R = 47 * U          # baseline radius (letters grow inward)
SUB_TRACK = 0.2
SEPARATOR_R = 43.5 * U       # diamonds at 3 and 9 o'clock
SEPARATOR = 1.6 * U          # half-diagonal of each diamond

SHELL_SCALE = 1.0
SHELL_TILT = -12             # degrees, hinge leans left
SHELL_ORIGIN = (124.0, 70.0) # where the umbo (hinge) sits
OUTLINE_W = 1.1 * U          # shell outline band
GROWTH_W = 0.8 * U           # growth line, full width
RIB_W = 0.75 * U             # plate-shadow contour line, full width
SHADOW_LINES = ((1.1 * U, 0.25), (2.2 * U, 0.62))   # (white before the line, shade needed)
SHADE_FROM, SHADE_SPAN = 20, 75   # degrees from the shell axis: lit left, shadowed right
TAPER = 0.35                 # engraving ends keep 35 % of full width
GROWTH_STEPS = (0.91, 0.82, 0.72, 0.6, 0.46)   # scale of each growth line about GROWTH_POLE
GROWTH_POLE = (0.0, -26.0)   # shell-local point the growth lines are scaled from
FRILL_AMP = 1.55             # lamella frill on the lower margin
FRILL_WAVES = 17
OUTLINE_STEP = 2.4           # node spacing on the shell curves: ≥ 6 nodes per frill wave
TIDE_W = 0.75 * U            # tide lines behind the shell
TIDE_YS = tuple(150 + 8 * i for i in range(6))      # 75u … 95u

# Shell outline, shell-local, umbo at (0, 0), clockwise. Designed, not traced.
SHELL_POINTS = [(0, 0), (7, 0), (15, 4), (26, 12), (36, 24), (42, 40), (44, 57), (40, 72),
                (31, 84), (18, 92), (3, 95), (-12, 93), (-26, 86), (-36, 74), (-41, 58),
                (-40, 40), (-34, 24), (-24, 11), (-13, 3), (-5, 0)]

# Simplified tier (64–159 px): same model, fewer shapes, heavier lines.
SIMPLE_RING_R, SIMPLE_RING_W = 54 * U, 5 * U
SIMPLE_INNER_R, SIMPLE_RULE_W = 39 * U, 2 * U
SIMPLE_CAP, SIMPLE_BASE_R = 9.5 * U, 41.2 * U
SIMPLE_SEP_R = 45.5 * U
SIMPLE_STEPS = (0.84, 0.64)
SIMPLE_LINE = 2 * U          # every line in this tier: 1 px at 64 px wide
SIMPLE_TIDES = (150, 164, 178)

# Micro tier (< 64 px): silhouette plus one carrying feature (the stacked lamellae).
MICRO_RING_R, MICRO_RING_W = 52 * U, 8 * U
MICRO_SCALE = 1.42
MICRO_STEPS = (0.84,)
MICRO_CUT_W = 6 * U          # 1.3 px at 24 px wide; below that use the favicon tier
MICRO_ORIGIN = None          # computed below: the shell's ink box is centred in the ring

# Tone tokens (sRGB). One-ink collapse is declared beside each.
TONES = {
    "lo":     ("#1D2B31", "Estuary Slate", "ink"),
    "mid":    ("#5B7480", "Tidal Slate", "removed: ground shows"),
    "hi":     ("#E3E9E8", "Cool Pearl", "removed: ground shows"),
    "accent": ("#E8582A", "Buoy Orange", "ink"),
}
KELP = "#3E5A3C"
PAPER = TONES["hi"][0]
INK = TONES["lo"][0]

# Reversed optical variant: pearl lines on slate spread visually, so thin them.
REVERSED_DELTA = {"OUTLINE_W": -0.15 * U, "GROWTH_W": -0.12 * U, "RIB_W": -0.08 * U,
                  "TIDE_W": -0.1 * U, "ROPE_GAP": +0.15 * U}


def u(value):
    """Format an emblem length in modules for sheet text."""
    return f"{num(value / U, 2)}u"


# ---- geometry helpers ------------------------------------------------------------
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def length(a):
    return math.hypot(a[0], a[1])


def unit(a):
    n = length(a) or 1.0
    return (a[0] / n, a[1] / n)


def rot(p, deg, origin=(0.0, 0.0)):
    a = math.radians(deg)
    x, y = p[0] - origin[0], p[1] - origin[1]
    return (origin[0] + x * math.cos(a) - y * math.sin(a), origin[1] + x * math.sin(a) + y * math.cos(a))


def catmull_closed(points, samples=10):
    """Dense samples on a closed centripetal-free uniform Catmull-Rom curve."""
    out, n = [], len(points)
    for i in range(n):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                   + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    return out


def bezier_path(points, closed=False, start=True):
    """Smooth cubic path through points (Catmull-Rom tangents). Returns path data."""
    clean = [points[0]] if points else []
    for p in points[1:]:
        if length(sub(p, clean[-1])) > 0.05:
            clean.append(p)
    if closed and len(clean) > 2 and length(sub(clean[0], clean[-1])) <= 0.05:
        clean.pop()
    points = clean
    n = len(points)
    if n < 2:
        return ""
    d = f"M{num(points[0][0])} {num(points[0][1])}" if start else ""
    last = n if closed else n - 1
    for i in range(last):
        p0 = points[i - 1] if (i > 0 or closed) else points[i]
        p1, p2 = points[i], points[(i + 1) % n]
        p3 = points[(i + 2) % n] if (i + 2 < n or closed) else p2
        c1 = add(p1, mul(sub(p2, p0), 1 / 6))
        c2 = sub(p2, mul(sub(p3, p1), 1 / 6))
        d += f"C{num(c1[0])} {num(c1[1])} {num(c2[0])} {num(c2[1])} {num(p2[0])} {num(p2[1])}"
    return d + ("Z" if closed else "")


def normals(points, closed=False):
    n, out = len(points), []
    for i in range(n):
        a = points[i - 1] if (i > 0 or closed) else points[i]
        b = points[(i + 1) % n] if (i < n - 1 or closed) else points[i]
        tx, ty = unit(sub(b, a))
        out.append((-ty, tx))
    return out


def resample(points, step):
    """Resample an open polyline at a constant spacing."""
    out, carry = [points[0]], 0.0
    for a, b in zip(points, points[1:]):
        seg = length(sub(b, a))
        pos = step - carry
        while pos <= seg:
            out.append(add(a, mul(sub(b, a), pos / seg)))
            pos += step
        carry = seg - (pos - step)
    if length(sub(out[-1], points[-1])) > step * 0.3:
        out.append(points[-1])
    else:
        out[-1] = points[-1]
    return out


def area(poly):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def ribbon(points, width, taper=1.0, step=1.6, point=False, orient=0):
    """Expand an open centreline into a filled outline.

    Butt ends with both ends at `taper` × width, or, with point=True, a burin stroke:
    full width at the start tapering to a point at the end.
    """
    pts = resample(points, step)
    if len(pts) < 3:
        return ""
    nor = normals(pts)
    total = len(pts) - 1
    left, right = [], []
    for i, (p, nv) in enumerate(zip(pts, nor)):
        t = i / total
        k = (1 - t) ** 0.8 + 0.04 if point else taper + (1 - taper) * math.sin(math.pi * t) ** 0.6
        half = width * k / 2
        left.append(add(p, mul(nv, half)))
        right.append(sub(p, mul(nv, half)))
    if orient and (area(left + right[::-1]) > 0) != (orient > 0):
        left, right = right, left                    # wind the outline the requested way
    back = bezier_path(right[::-1])
    if length(sub(left[-1], right[-1])) < 0.05:      # pointed end: continue without a zero-length line
        return bezier_path(left) + back[back.index("C"):] + "Z"
    return bezier_path(left) + "L" + back[1:] + "Z"


def circle_path(r, centre=C, clockwise=True):
    """A circle as four quarter arcs (four distinct nodes, one per extremum)."""
    cx, cy = centre
    pts = [(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)]
    if not clockwise:
        pts = [pts[0]] + pts[:0:-1]
    sweep = 1 if clockwise else 0
    d = f"M{num(pts[0][0])} {num(pts[0][1])}"
    for x, y in pts[1:] + pts[:1]:
        d += f"A{num(r)} {num(r)} 0 0 {sweep} {num(x)} {num(y)}"
    return d + "Z"


def band_ring(r, width):
    """A filled ring as two opposite-wound circles (works with nonzero and evenodd)."""
    return circle_path(r + width / 2) + circle_path(r - width / 2, clockwise=False)


def disk(r, centre=C):
    return circle_path(r, centre)


def inside(p, poly):
    x, y, hit = p[0], p[1], False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def seg_hit(a, b, poly):
    """First intersection of segment a→b with a closed polygon (parameter, point)."""
    best = None
    for p, q in zip(poly, poly[1:] + poly[:1]):
        r, s = sub(b, a), sub(q, p)
        den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-12:
            continue
        w = sub(p, a)
        t = (w[0] * s[1] - w[1] * s[0]) / den
        v = (w[0] * r[1] - w[1] * r[0]) / den
        if 0 <= t <= 1 and 0 <= v <= 1 and (best is None or t < best[0]):
            best = (t, add(a, mul(r, t)))
    return best


def clip_inside(curve, poly):
    """Longest run of an open polyline that lies inside poly, ends cut exactly on poly."""
    runs, cur = [], []
    for a, b in zip(curve, curve[1:]):
        ia, ib = inside(a, poly), inside(b, poly)
        if ia and not cur:
            cur = [a]
        if ia and ib:
            cur.append(b)
        elif ia and not ib:
            cur.append(seg_hit(a, b, poly)[1])
            runs.append(cur)
            cur = []
        elif not ia and ib:
            cur = [seg_hit(b, a, poly)[1], b]
    if cur:
        runs.append(cur)
    return max(runs, key=lambda r: sum(length(sub(q, p)) for p, q in zip(r, r[1:])), default=[])


# ---- path transform for glyph outlines -------------------------------------------
def glyph_bounds_x(d):
    xs = [float(v) for v in re.findall(r"-?\d*\.?\d+", d)[0::2]]
    return (min(xs), max(xs)) if xs else (0.0, 0.0)


def arc_text(outline, cap, base_r, track, top=True, kern=None):
    """Set outlined glyphs on a circle. Spacing is measured on the mid-cap radius."""
    scale = cap / outline.cap_height
    mid_r = base_r + cap / 2 if top else base_r - cap / 2
    kern = kern or {}
    pos, x = [], 0.0
    for i, g in enumerate(outline.glyphs):
        if i:
            x += track * outline.upm + kern.get(outline.glyphs[i - 1]["char"] + g["char"], 0)
        pos.append(x)
        x += g["advance"]
    total = x
    paths = []
    cx, cy = C
    for g, gx in zip(outline.glyphs, pos):
        if not g["d"]:
            continue
        centre = (gx + g["advance"] / 2 - total / 2) * scale       # arc length from the axis
        phi = (-math.pi / 2 + centre / mid_r) if top else (math.pi / 2 - centre / mid_r)
        ux, uy = math.cos(phi), math.sin(phi)
        rx, ry = (-uy, ux) if top else (uy, -ux)
        own = g["x"] + g["advance"] / 2

        def place(p, ux=ux, uy=uy, rx=rx, ry=ry, own=own):
            lx, ly = (p[0] - own) * scale, p[1] * scale
            if top:   # local y down points to the centre
                return (cx + base_r * ux + lx * rx - ly * ux, cy + base_r * uy + lx * ry - ly * uy)
            return (cx + base_r * ux + lx * rx + ly * ux, cy + base_r * uy + lx * ry + ly * uy)

        paths.append(transform_path(g["d"], place))
    return "".join(paths), math.degrees(total * scale / mid_r)


def straight_text(outline, x, y, cap, track=0.0):
    """Outlined glyphs on a straight baseline (for sheets and applications)."""
    scale = cap / outline.cap_height
    out, cursor = [], 0.0
    for i, g in enumerate(outline.glyphs):
        if i:
            cursor += track * outline.upm
        if g["d"]:
            dx = cursor - g["x"]
            out.append(transform_path(g["d"], lambda p, dx=dx: (x + (p[0] + dx) * scale, y + p[1] * scale)))
        cursor += g["advance"]
    return "".join(out), cursor * scale


# ---- rope: two strands, true over-under ------------------------------------------
def rope(rope_r=ROPE_R, rope_w=ROPE_W, turns=ROPE_TURNS, lay=ROPE_LAY, gap=ROPE_GAP, fibre=ROPE_FIBRE):
    """Two-strand laid rope, seen from the side.

    Only the front half of each strand turn is visible: an S-shaped band that runs from one
    edge of the rope to the other at the lay angle. Turns alternate strand A, strand B; each
    one passes in front of the other strand, which continues behind it and reappears on the
    far side of a narrow groove (`gap`). The band edges are true arcs, so the rope reads as one
    continuous object. A fibre slit along each turn, on its shadow side, sells the twist.
    Returns (path data, crossings) with crossings as (turn, over, under).
    """
    half_w = rope_w / 2
    circ = 2 * math.pi * rope_r
    pitch = circ / turns                              # along the axis, one turn to the next
    run = rope_w / math.tan(math.radians(lay))        # axial length of one turn
    width = pitch * math.sin(math.radians(lay)) - gap # strand width at the lay angle
    bow = ROPE_BOW * pitch                            # S-curvature of each turn

    def centre(s0, u):
        return (s0 + run * (u - 0.5) - bow * math.sin(2 * math.pi * u), rope_w * (u - 0.5))

    def to_ring(p):
        a = p[0] / rope_r - math.pi / 2
        r = rope_r + p[1]
        return (C[0] + r * math.cos(a), C[1] + r * math.sin(a))

    def edge(s0, side, u0=-0.4, u1=1.4, n=60):
        """One edge of a turn, clipped to the band exactly.

        The half-width follows the local angle of the turn, so the groove to the next turn
        (a copy shifted by one pitch along the axis) stays exactly `gap` wide everywhere.
        """
        pts = []
        for j in range(n + 1):
            u = u0 + (u1 - u0) * j / n
            c = centre(s0, u)
            d = unit(sub(centre(s0, u + 1e-4), c))
            nx, ny = -d[1], d[0]
            half = (pitch * abs(d[1]) - gap) / 2          # pitch × sin(local angle to the axis)
            pts.append((c[0] + nx * half * side, c[1] + ny * half * side))
        out = []
        for p, q in zip(pts, pts[1:]):
            for limit in (-half_w, half_w):
                if (p[1] - limit) * (q[1] - limit) < 0:
                    t = (limit - p[1]) / (q[1] - p[1])
                    out.append((p[0] + (q[0] - p[0]) * t, limit))
            if -half_w < q[1] < half_w:
                out.append(q)
        start = next(i for i, p in enumerate(out) if abs(p[1] + half_w) < 1e-9)
        end = next(i for i, p in enumerate(out) if abs(p[1] - half_w) < 1e-9)
        return resample(out[start:end + 1], ROPE_STEP)

    def arc(p_from, p_to, radius):
        sweep = 1 if p_to[0] > p_from[0] else 0
        q = to_ring(p_to)
        return f"A{num(radius)} {num(radius)} 0 0 {sweep} {num(q[0])} {num(q[1])}"

    pieces, crossings = [], []
    for i in range(turns):
        s0 = i * pitch
        left, right = edge(s0, 1), edge(s0, -1)
        d = bezier_path([to_ring(p) for p in left])
        d += arc(left[-1], right[-1], rope_r + half_w)
        d += bezier_path([to_ring(p) for p in right[::-1]], start=False)
        d += arc(right[0], left[0], rope_r - half_w) + "Z"
        if fibre:
            slit = [centre(s0, u) for u in (0.24 + 0.52 * j / 24 for j in range(25))]
            shift = -width * ROPE_FIBRE_AT
            nrm = normals(slit)
            slit = [add(p, mul(n, shift)) for p, n in zip(slit, nrm)]
            body = area([to_ring(p) for p in left] + [to_ring(p) for p in right[::-1]])
            d += ribbon([to_ring(p) for p in slit], fibre, 0.0, step=ROPE_STEP, orient=-1 if body > 0 else 1)
        pieces.append(d)
        crossings.append((i, i % 2, 1 - i % 2))
    return "".join(pieces), crossings


# ---- shell -----------------------------------------------------------------------
def shell_model(scale=SHELL_SCALE, tilt=SHELL_TILT, origin=SHELL_ORIGIN):
    """Smooth base outline (shell-local), its inward normals and the local→emblem map."""
    def to_emblem(p):
        q = rot((p[0] * scale, p[1] * scale), tilt)
        return (q[0] + origin[0], q[1] + origin[1])

    base = catmull_closed(SHELL_POINTS, 12)
    return base, normals(base, closed=True), to_emblem


def lamella(base, nor, s, phase, amp=FRILL_AMP):
    """One growth stage: the base outline scaled about GROWTH_POLE, with its own frill."""
    ymax = max(p[1] for p in base)
    total = len(base)
    out = []
    for i, (p, nv) in enumerate(zip(base, nor)):
        q = add(GROWTH_POLE, mul(sub(p, GROWTH_POLE), s))
        weight = max(0.0, (q[1] - 0.3 * ymax) / (0.7 * ymax)) ** 1.3       # frill grows toward the lip
        x = 2 * math.pi * FRILL_WAVES * i / total + phase
        wave = math.sin(x) + 0.35 * math.sin(2.6 * x + 1.1)
        out.append(add(q, mul(nv, -amp * s * s * weight * wave)))
    return out


def shell(outline_w=OUTLINE_W, growth_w=GROWTH_W, rib_w=RIB_W, steps=GROWTH_STEPS, ribs=True,
          scale=SHELL_SCALE, origin=SHELL_ORIGIN, clip_inset=None):
    """Shell body, outline band, growth lines and plate shadows. Returns a dict of path data.

    clip_inset: for the solid micro shell, growth lines become holes and must stop this far
    inside the silhouette instead of on the outline band.
    """
    base, nor, to_e = shell_model(scale, SHELL_TILT, origin)
    local = resample(lamella(base, nor, 1.0, 0.0) + lamella(base, nor, 1.0, 0.0)[:1], OUTLINE_STEP)[:-1]
    lnor = normals(local, closed=True)
    outer = [to_e(add(p, mul(n, -outline_w / 2))) for p, n in zip(local, lnor)]   # n points inward
    inner = [to_e(add(p, mul(n, outline_w / 2))) for p, n in zip(local, lnor)]
    centre = [to_e(p) for p in local]
    if clip_inset is not None:
        inner = [to_e(add(p, mul(n, clip_inset / scale))) for p, n in zip(local, lnor)]
        outer = centre
    body = bezier_path(outer, closed=True)
    band = bezier_path(outer, closed=True) + bezier_path(inner[::-1], closed=True)

    growth, growth_lines = [], []
    for i, s in enumerate(steps):
        stage = [to_e(p) for p in lamella(base, nor, s, 1.7 * (i + 1), FRILL_AMP * (1.6 - 0.12 * i))]
        top = min(range(len(stage)), key=lambda j: stage[j][1] - 0.2 * stage[j][0])
        curve = stage[top:] + stage[:top + 1]
        run = clip_inside(curve, inner)
        if len(run) > 3:
            growth_lines.append(run)
            if clip_inset is None:
                growth.append(ribbon(run, growth_w, TAPER, step=OUTLINE_STEP))
            else:   # a hole in the solid micro shell: full width, wound against the body
                growth.append(ribbon(run, growth_w, 1.0, step=OUTLINE_STEP, orient=-1 if area(outer) > 0 else 1))

    rib_paths = []
    if ribs and growth_lines:
        # Plate shadows. Each growth line is the edge of an older plate lying on the newer
        # one, so its shadow falls just outside it, toward the lip. The shadow is a contour
        # line parallel to the plate edge on the right (away from the light, upper left),
        # tapering to a point at both ends. Radial hatching was tried and rejected: it
        # turns the oyster into a scallop (see sheet 01).
        umbo = to_e((0.0, 0.0))
        axis = rot((0.0, 1.0), SHELL_TILT)

        def shade(p):
            v = sub(p, umbo)
            ang = math.degrees(math.atan2(axis[0] * v[1] - axis[1] * v[0], axis[0] * v[0] + axis[1] * v[1]))
            return min(1.0, max(0.0, (SHADE_FROM - ang) / SHADE_SPAN))

        for index, line in enumerate(growth_lines):
            pts = resample(line, 1.0)
            nor = normals(pts)
            for level, (gap, need) in enumerate(SHADOW_LINES):
                if index == 0 and level:       # the outermost band is too narrow for two
                    continue
                run = []
                for p, n in zip(pts + [None], nor + [None]):
                    ok = p is not None and shade(p) >= need
                    if ok:
                        out = n if length(sub(add(p, n), umbo)) > length(sub(p, umbo)) else mul(n, -1)
                        run.append(add(p, mul(out, growth_w / 2 + gap)))
                    elif len(run) > 6:
                        kept = clip_inside(run, inner)
                        if len(kept) > 6 and length(sub(kept[0], umbo)) > 24:
                            rib_paths.append(ribbon(kept, rib_w, 0.0, step=OUTLINE_STEP * 0.8))
                        run = []
                    else:
                        run = []
    k = 1.0 if clip_inset is None else 1.25        # the micro hinge is a hole: open it wider
    hinge = ("M" + " L".join(f"{num(p[0])} {num(p[1])}" for p in
             [to_e((-5 * k, 1.0 + 2 * (k - 1))), to_e((5 * k, 1.0 + 2 * (k - 1))), to_e((3 * k, 7 * k)),
              to_e((-3 * k, 7 * k))]) + "Z")
    return {"body": body, "outline": band, "growth": "".join(growth), "ribs": "".join(rib_paths),
            "hinge": hinge, "inner": inner, "outer": outer, "centre": centre,
            "growth_lines": growth_lines, "umbo": to_e((0.0, 0.0))}


def polyline_hit(a, b, line):
    """First point where segment a→b crosses an open polyline."""
    best = None
    for p, q in zip(line, line[1:]):
        hit = seg_hit(a, b, [p, q])
        if hit and (best is None or hit[0] < best[0]):
            best = hit
    return best[1] if best else None


def tide_lines(shell_outer, width=TIDE_W, ys=TIDE_YS, field_r=INNER_R - RULE_W / 2):
    """Horizontal lines behind the shell. Each ends on the ring and on the shell outline."""
    out, lines = [], []
    cx, cy = C
    for y in ys:
        dy = y - cy
        if abs(dy) >= field_r - width:
            continue
        half = math.sqrt(field_r ** 2 - dy ** 2)
        xs = [cx - half + 0.05 * i * half * 2 / 100 for i in range(0, 2001)]
        row = [(x, y) for x in xs]
        runs, cur = [], []
        for p in row:
            if not inside(p, shell_outer):
                cur.append(p)
            elif cur:
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
        for run in runs:
            if run[-1][0] - run[0][0] < 12:
                continue
            x0, x1 = run[0][0], run[-1][0]
            lines.append((x0, x1, y))
            out.append(f"M{num(x0)} {num(y - width / 2)}H{num(x1)}V{num(y + width / 2)}H{num(x0)}Z")
    return "".join(out), lines


def diamonds(radius=SEPARATOR_R, half=SEPARATOR):
    cx, cy = C
    out = []
    for x in (cx - radius, cx + radius):
        out.append(f"M{num(x)} {num(cy - half)}L{num(x + half * 0.72)} {num(cy)}L{num(x)} {num(cy + half)}"
                   f"L{num(x - half * 0.72)} {num(cy)}Z")
    return "".join(out)


# ---- tiers -----------------------------------------------------------------------
NAME = Outline(HERE / "outlines" / "name-ostra.json")
SUB = Outline(HERE / "outlines" / "arc-ria-de-vadal.json")
NAME_KERN = {"TR": -20, "RA": -10}          # font units, measured on the arc at 512 px


def micro_origin():
    """Umbo position that centres the scaled, tilted shell's ink box on the seal centre."""
    base, _, to_e = shell_model(MICRO_SCALE, SHELL_TILT, (0.0, 0.0))
    pts = [to_e(p) for p in base]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (C[0] - (min(xs) + max(xs)) / 2, C[1] - (min(ys) + max(ys)) / 2)


def emblem_layers(tier="full", deltas=None):
    """Path data per layer for one tier. deltas: dict of MODEL overrides (optical variants)."""
    d = dict(OUTLINE_W=OUTLINE_W, GROWTH_W=GROWTH_W, RIB_W=RIB_W, TIDE_W=TIDE_W, ROPE_GAP=ROPE_GAP)
    for key, value in (deltas or {}).items():
        d[key] += value
    layers = {}
    if tier == "full":
        layers["rope"], _ = rope(gap=d["ROPE_GAP"])
        layers["rings"] = band_ring(FRAME_R, RULE_W) + band_ring(INNER_R, RULE_W)
        sh = shell(d["OUTLINE_W"], d["GROWTH_W"], d["RIB_W"])
        tides, _ = tide_lines(sh["outer"], d["TIDE_W"])
        name, _ = arc_text(NAME, NAME_CAP, NAME_BASE_R, NAME_TRACK, True, NAME_KERN)
        subline, _ = arc_text(SUB, SUB_CAP, SUB_BASE_R, SUB_TRACK, False)
        layers.update(field=disk(INNER_R - RULE_W / 2), ground=disk(ROPE_R + ROPE_W / 2),
                      body=sh["body"], outline=sh["outline"], growth=sh["growth"], ribs=sh["ribs"],
                      hinge=sh["hinge"], tides=tides, name=name, sub=subline, separators=diamonds())
    elif tier == "simplified":
        # Drops: rope interlace, plate shadows, the bottom line of text, two lamellae.
        layers["rope"] = band_ring(SIMPLE_RING_R, SIMPLE_RING_W)
        layers["rings"] = band_ring(SIMPLE_INNER_R, SIMPLE_RULE_W)
        sh = shell(SIMPLE_LINE + d["OUTLINE_W"] - OUTLINE_W, SIMPLE_LINE + d["GROWTH_W"] - GROWTH_W, 0,
                   SIMPLE_STEPS, ribs=False)
        tides, _ = tide_lines(sh["outer"], SIMPLE_LINE + d["TIDE_W"] - TIDE_W, SIMPLE_TIDES, SIMPLE_INNER_R - SIMPLE_RULE_W / 2)
        name, _ = arc_text(NAME, SIMPLE_CAP, SIMPLE_BASE_R, NAME_TRACK, True, NAME_KERN)
        layers.update(field=disk(SIMPLE_INNER_R - SIMPLE_RULE_W / 2), ground=disk(SIMPLE_RING_R + SIMPLE_RING_W / 2),
                      body=sh["body"], outline=sh["outline"], growth=sh["growth"], ribs="",
                      hinge=sh["hinge"], tides=tides, name=name, sub="",
                      separators=diamonds(SIMPLE_SEP_R, SEPARATOR * 1.5))
    elif tier == "favicon":
        # 16 px: ring and silhouette only. The lamella cut would be 0.7 px and fuse.
        layers["rope"] = band_ring(MICRO_RING_R, MICRO_RING_W)
        sh = shell(0, MICRO_CUT_W, 0, (), ribs=False, scale=MICRO_SCALE, origin=micro_origin(), clip_inset=0)
        layers.update(rings="", field=disk(MICRO_RING_R - MICRO_RING_W / 2),
                      ground=disk(MICRO_RING_R + MICRO_RING_W / 2), body=sh["body"], outline="",
                      growth="", ribs="", hinge="", tides="", name="", sub="", separators="")
    else:
        # Micro: a solid shell whose two lamellae are holes, inside a heavy ring. No text.
        layers["rope"] = band_ring(MICRO_RING_R, MICRO_RING_W)
        sh = shell(0, MICRO_CUT_W, 0, MICRO_STEPS, ribs=False, scale=MICRO_SCALE,
                   origin=micro_origin(), clip_inset=MICRO_CUT_W * 1.1)
        layers.update(rings="", field=disk(MICRO_RING_R - MICRO_RING_W / 2),
                      ground=disk(MICRO_RING_R + MICRO_RING_W / 2), body=sh["body"], outline="",
                      growth=sh["growth"], ribs="", hinge="", tides="", name="", sub="",
                      separators="")
    return layers

