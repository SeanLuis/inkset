"""OXBOW outline geometry: parse font outlines, draw the oxbow lake, measure.

Pure standard library. Units are font units (Archivo, 1000 upm), baseline at
y = 0, y pointing down, so the cap line sits at y = -cap_height.
"""
import math
import re

TOKEN = re.compile(r"[MLHVQCZ]|-?\d*\.?\d+(?:e-?\d+)?")


# ---------------------------------------------------------------- parsing
def parse(d):
    """Path data (M L H V Q C Z, absolute) -> list of closed contours of segments.

    A segment is ("L", p0, p1), ("Q", p0, c, p1) or ("C", p0, c1, c2, p1).
    """
    tokens = TOKEN.findall(d)
    contours, segs, cmd, i = [], [], None, 0
    start = cur = None
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd == "Z":
                if cur != start:
                    segs.append(("L", cur, start))
                contours.append(segs)
                segs, cur = [], start
            continue
        if cmd == "M":
            start = cur = (float(tokens[i]), float(tokens[i + 1]))
            i += 2
            cmd = "L"          # extra pairs after M are line-tos
        elif cmd == "L":
            p = (float(tokens[i]), float(tokens[i + 1]))
            segs.append(("L", cur, p))
            cur = p
            i += 2
        elif cmd == "H":
            p = (float(tokens[i]), cur[1])
            segs.append(("L", cur, p))
            cur = p
            i += 1
        elif cmd == "V":
            p = (cur[0], float(tokens[i]))
            segs.append(("L", cur, p))
            cur = p
            i += 1
        elif cmd == "Q":
            c = (float(tokens[i]), float(tokens[i + 1]))
            p = (float(tokens[i + 2]), float(tokens[i + 3]))
            segs.append(("Q", cur, c, p))
            cur = p
            i += 4
        elif cmd == "C":
            c1 = (float(tokens[i]), float(tokens[i + 1]))
            c2 = (float(tokens[i + 2]), float(tokens[i + 3]))
            p = (float(tokens[i + 4]), float(tokens[i + 5]))
            segs.append(("C", cur, c1, c2, p))
            cur = p
            i += 6
    if segs:
        contours.append(segs)
    return contours


def point(seg, t):
    kind, *pts = seg
    if kind == "L":
        (x0, y0), (x1, y1) = pts
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    if kind == "Q":
        (x0, y0), (cx, cy), (x1, y1) = pts
        u = 1 - t
        return u * u * x0 + 2 * u * t * cx + t * t * x1, u * u * y0 + 2 * u * t * cy + t * t * y1
    (x0, y0), (ax, ay), (bx, by), (x1, y1) = pts
    u = 1 - t
    return (u ** 3 * x0 + 3 * u * u * t * ax + 3 * u * t * t * bx + t ** 3 * x1,
            u ** 3 * y0 + 3 * u * u * t * ay + 3 * u * t * t * by + t ** 3 * y1)


def sample(contour, n=24):
    return [point(s, k / n) for s in contour for k in range(n)]


def bbox(contour):
    pts = sample(contour, 48)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def signed_area(contour):
    pts = sample(contour)
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def translate(contour, dx, dy=0.0):
    return [(kind, *[(x + dx, y + dy) for x, y in pts]) for kind, *pts in contour]


# ---------------------------------------------------------------- output
def fmt(v, places=1):
    text = f"{v:.{places}f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def path_data(contour, close=True, places=1):
    p0 = contour[0][1]
    out = [f"M{fmt(p0[0], places)} {fmt(p0[1], places)}"]
    for kind, *pts in contour:
        coords = " ".join(f"{fmt(x, places)} {fmt(y, places)}" for x, y in pts[1:])
        out.append(f"{kind}{coords}")
    return "".join(out) + ("Z" if close else "")


def horseshoe(cx, cy, r_out, band, neck_angle, gap_deg, clockwise=True, places=1):
    """Closed path of a uniform-width curved lake with round ends.

    The band runs between radius r_out and r_out - band around (cx, cy), leaving an
    opening of `gap_deg` degrees (measured between the centres of the two round
    ends) centred on `neck_angle` (degrees, y down, 0 = right, -90 = up).
    `clockwise` sets the winding so the lake matches the hole direction of the font.
    """
    r_in = r_out - band
    r_mid = r_out - band / 2
    cap = band / 2
    a1 = math.radians(neck_angle + gap_deg / 2)        # end where the band starts
    a2 = math.radians(neck_angle - gap_deg / 2 + 360)  # other end, long way round
    p = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))  # noqa: E731
    o1, o2, i1, i2 = p(r_out, a1), p(r_out, a2), p(r_in, a1), p(r_in, a2)
    f = lambda pt: f"{fmt(pt[0], places)} {fmt(pt[1], places)}"  # noqa: E731
    R, ri, c = fmt(r_out, places), fmt(r_in, places), fmt(cap, places)
    span = math.degrees(a2 - a1)
    large = 1 if span > 180 else 0
    # outer arc a1 -> a2 (positive angle = sweep 1), round end, inner arc back, round end
    d = (f"M{f(o1)}A{R} {R} 0 {large} 1 {f(o2)}"
         f"A{c} {c} 0 0 1 {f(i2)}"
         f"A{ri} {ri} 0 {large} 0 {f(i1)}"
         f"A{c} {c} 0 0 1 {f(o1)}Z")
    if not clockwise:
        d = (f"M{f(o1)}A{c} {c} 0 0 0 {f(i1)}"
             f"A{ri} {ri} 0 {large} 1 {f(i2)}"
             f"A{c} {c} 0 0 0 {f(o2)}"
             f"A{R} {R} 0 {large} 0 {f(o1)}Z")
    return d, {"r_in": r_in, "r_mid": r_mid, "cap": cap,
               "ends": (p(r_mid, a1), p(r_mid, a2)),
               "neck_ink": 2 * r_mid * math.sin(math.radians(gap_deg / 2)) - band}
