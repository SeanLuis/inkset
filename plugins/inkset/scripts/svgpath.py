"""Exact geometry for SVG path data and basic shapes, standard library only.

    from svgpath import parse_path, parse_transform
    for subpath in parse_path("M8 88 V48 A40 40 0 0 1 88 48 V88 Z"):
        print(subpath.bbox(), subpath.closed, [n.turn for n in subpath.nodes()])

Points and vectors are complex numbers (x + yj, y pointing down as in SVG).
parse_path() reads M/L/H/V/C/S/Q/T/A/Z in absolute and relative form, with
implicit repeats and the compact number syntax ("1.5.5", "a1 1 0 01 2 2").
Quadratic segments become exact cubics. Arcs are converted to centre form
(SVG 2, appendix B.2.4) and keep a note when the radius had to be scaled up to
reach the end point. bbox() is exact: it evaluates every Bezier and arc
extremum, not a sampled outline.

Affine matrices are tuples (a, b, c, d, e, f) as in SVG's matrix().
"""
from __future__ import annotations

import math
import re

EPS = 1e-9
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


class PathError(ValueError):
    """Malformed path data or transform list."""


# -- affine matrices ---------------------------------------------------------

def multiply(m, n):
    """Return m x n: the transform that applies n first, then m."""
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D,
            a * E + c * F + e, b * E + d * F + f)


def apply(m, p):
    """Transform point p."""
    return complex(m[0] * p.real + m[2] * p.imag + m[4], m[1] * p.real + m[3] * p.imag + m[5])


def apply_linear(m, v):
    """Transform vector v (no translation)."""
    return complex(m[0] * v.real + m[2] * v.imag, m[1] * v.real + m[3] * v.imag)


def scale_and_skew(m):
    """Return (sx, sy, skew_degrees) of the linear part of m."""
    col_x, col_y = complex(m[0], m[1]), complex(m[2], m[3])
    sx, sy = abs(col_x), abs(col_y)
    if sx < EPS or sy < EPS:
        return sx, sy, 0.0
    cos = (col_x.real * col_y.real + col_x.imag * col_y.imag) / (sx * sy)
    return sx, sy, 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def is_conformal(m, tol=1e-6):
    """True when m only translates, rotates, reflects or scales uniformly."""
    sx, sy, skew = scale_and_skew(m)
    return abs(sx - sy) <= tol * max(sx, sy, 1.0) and abs(skew) <= 1e-4


def mean_scale(m):
    """Scale factor for lengths such as stroke widths (exact when conformal)."""
    return math.sqrt(abs(m[0] * m[3] - m[1] * m[2]))


_TRANSFORM = re.compile(r"\s*(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)\s*,?")
_NUMBER = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")


def parse_transform(text):
    """Parse an SVG transform list into one matrix."""
    m, pos, text = IDENTITY, 0, (text or "").strip()
    while pos < len(text):
        match = _TRANSFORM.match(text, pos)
        if not match:
            raise PathError(f"cannot read transform at {text[pos:pos + 20]!r}")
        name, args = match.group(1), [float(v) for v in _NUMBER.findall(match.group(2))]
        m = multiply(m, _transform_matrix(name, args))
        pos = match.end()
    return m


def _transform_matrix(name, args):
    count = len(args)
    if name == "matrix" and count == 6:
        return tuple(args)
    if name == "translate" and count in (1, 2):
        return (1.0, 0.0, 0.0, 1.0, args[0], args[1] if count == 2 else 0.0)
    if name == "scale" and count in (1, 2):
        return (args[0], 0.0, 0.0, args[1] if count == 2 else args[0], 0.0, 0.0)
    if name == "rotate" and count in (1, 3):
        a = math.radians(args[0])
        rot = (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0.0, 0.0)
        if count == 1:
            return rot
        cx, cy = args[1], args[2]
        return multiply(multiply((1, 0, 0, 1, cx, cy), rot), (1, 0, 0, 1, -cx, -cy))
    if name == "skewX" and count == 1:
        return (1.0, 0.0, math.tan(math.radians(args[0])), 1.0, 0.0, 0.0)
    if name == "skewY" and count == 1:
        return (1.0, math.tan(math.radians(args[0])), 0.0, 1.0, 0.0, 0.0)
    raise PathError(f"{name}() does not take {count} arguments")


# -- segments ----------------------------------------------------------------

def _roots_quadratic(a, b, c):
    """Real roots of a t^2 + b t + c = 0 (linear when a is ~0)."""
    if abs(a) < EPS:
        return [] if abs(b) < EPS else [-c / b]
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    root = math.sqrt(disc)
    return [(-b + root) / (2 * a), (-b - root) / (2 * a)]


def _box(points):
    xs = [p.real for p in points]
    ys = [p.imag for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def union_box(boxes):
    """Union of (x0, y0, x1, y1) boxes, or None for no boxes."""
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


class Segment:
    """Common interface. Subclasses define point(), d1(), d2() and _extrema()."""

    kind = "?"
    start: complex
    end: complex

    def bbox(self):
        ts = [0.0, 1.0] + [t for t in self._extrema() if 0.0 < t < 1.0]
        return _box([self.point(t) for t in ts])

    def curvature(self, t):
        """Signed curvature at t (0 for straight or degenerate)."""
        d1, d2 = self.d1(t), self.d2(t)
        speed = abs(d1)
        if speed < EPS:
            return 0.0
        return (d1.real * d2.imag - d1.imag * d2.real) / speed ** 3

    def flatten(self, pieces=16):
        return [self.point(i / pieces) for i in range(pieces + 1)]

    def length(self):
        pts = self.flatten(32)
        return sum(abs(b - a) for a, b in zip(pts, pts[1:]))

    def is_degenerate(self):
        return all(abs(p - self.start) < EPS for p in self.controls())

    def controls(self):
        return (self.start, self.end)


class Line(Segment):
    kind = "L"

    def __init__(self, start, end):
        self.start, self.end = start, end

    def point(self, t):
        return self.start + (self.end - self.start) * t

    def d1(self, t):
        return self.end - self.start

    def d2(self, t):
        return 0j

    def _extrema(self):
        return []

    def start_tangent(self):
        return self.end - self.start

    def end_tangent(self):
        return self.end - self.start

    def length(self):
        return abs(self.end - self.start)

    def transformed(self, m):
        return Line(apply(m, self.start), apply(m, self.end))


class Cubic(Segment):
    kind = "C"

    def __init__(self, p0, p1, p2, p3):
        self.start, self.c1, self.c2, self.end = p0, p1, p2, p3

    @classmethod
    def from_quadratic(cls, p0, q, p2):
        """Exact degree elevation of a quadratic Bezier."""
        return cls(p0, p0 + (q - p0) * (2 / 3), p2 + (q - p2) * (2 / 3), p2)

    def controls(self):
        return (self.start, self.c1, self.c2, self.end)

    def point(self, t):
        s = 1 - t
        return s ** 3 * self.start + 3 * s * s * t * self.c1 + 3 * s * t * t * self.c2 + t ** 3 * self.end

    def d1(self, t):
        s = 1 - t
        return 3 * (s * s * (self.c1 - self.start) + 2 * s * t * (self.c2 - self.c1) + t * t * (self.end - self.c2))

    def d2(self, t):
        return 6 * ((1 - t) * (self.c2 - 2 * self.c1 + self.start) + t * (self.end - 2 * self.c2 + self.c1))

    def _extrema(self):
        p0, p1, p2, p3 = self.controls()
        a = -p0 + 3 * p1 - 3 * p2 + p3
        b = 2 * (p0 - 2 * p1 + p2)
        c = p1 - p0
        return (_roots_quadratic(a.real, b.real, c.real) + _roots_quadratic(a.imag, b.imag, c.imag))

    def start_tangent(self):
        """Direction leaving the start; falls back past zero-length handles."""
        for p in (self.c1, self.c2, self.end):
            if abs(p - self.start) > EPS:
                return p - self.start
        return 0j

    def end_tangent(self):
        for p in (self.c2, self.c1, self.start):
            if abs(self.end - p) > EPS:
                return self.end - p
        return 0j

    def transformed(self, m):
        return Cubic(*(apply(m, p) for p in self.controls()))


class Arc(Segment):
    """Elliptical arc in centre form: point(theta) = centre + u cos(theta) + v sin(theta)."""

    kind = "A"

    def __init__(self, start, end, centre, u, v, theta, delta, radius_scale=1.0):
        self.start, self.end = start, end
        self.centre, self.u, self.v = centre, u, v
        self.theta, self.delta = theta, delta
        self.radius_scale = radius_scale

    @classmethod
    def from_endpoints(cls, p0, rx, ry, rotation, large, sweep, p1):
        """SVG endpoint parameters to centre form. Returns None when p0 == p1 and a Line when a radius is 0."""
        if abs(p1 - p0) < EPS:
            return None
        rx, ry = abs(rx), abs(ry)
        if rx < EPS or ry < EPS:
            return Line(p0, p1)
        phi = math.radians(rotation % 360)
        cos, sin = math.cos(phi), math.sin(phi)
        half = (p0 - p1) / 2
        x1 = cos * half.real + sin * half.imag
        y1 = -sin * half.real + cos * half.imag
        lam = (x1 / rx) ** 2 + (y1 / ry) ** 2
        scale = 1.0
        if lam > 1:
            scale = math.sqrt(lam)
            rx, ry = rx * scale, ry * scale
        num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
        den = rx * rx * y1 * y1 + ry * ry * x1 * x1
        coef = math.sqrt(max(0.0, num / den)) * (-1 if large == sweep else 1)
        cxp, cyp = coef * rx * y1 / ry, -coef * ry * x1 / rx
        centre = complex(cos * cxp - sin * cyp, sin * cxp + cos * cyp) + (p0 + p1) / 2
        a = complex((x1 - cxp) / rx, (y1 - cyp) / ry)
        b = complex((-x1 - cxp) / rx, (-y1 - cyp) / ry)
        theta = math.atan2(a.imag, a.real)
        delta = math.atan2(a.real * b.imag - a.imag * b.real, a.real * b.real + a.imag * b.imag)
        if sweep and delta < 0:
            delta += 2 * math.pi
        elif not sweep and delta > 0:
            delta -= 2 * math.pi
        u, v = complex(rx * cos, rx * sin), complex(-ry * sin, ry * cos)
        return cls(p0, p1, centre, u, v, theta, delta, scale)

    def _angle(self, t):
        return self.theta + self.delta * t

    def point(self, t):
        if t == 0:
            return self.start
        if t == 1:
            return self.end
        a = self._angle(t)
        return self.centre + self.u * math.cos(a) + self.v * math.sin(a)

    def d1(self, t):
        a = self._angle(t)
        return self.delta * (-self.u * math.sin(a) + self.v * math.cos(a))

    def d2(self, t):
        a = self._angle(t)
        return -self.delta ** 2 * (self.u * math.cos(a) + self.v * math.sin(a))

    def _extrema(self):
        ts = []
        for axis in (lambda z: z.real, lambda z: z.imag):
            base = math.atan2(axis(self.v), axis(self.u))
            for k in range(-4, 5):
                ts.append((base + k * math.pi - self.theta) / self.delta)
        return ts

    def start_tangent(self):
        return self.d1(0.0)

    def end_tangent(self):
        return self.d1(1.0)

    def radii(self):
        return abs(self.u), abs(self.v)

    def controls(self):
        return (self.start, self.end)

    def transformed(self, m):
        return Arc(apply(m, self.start), apply(m, self.end), apply(m, self.centre),
                   apply_linear(m, self.u), apply_linear(m, self.v), self.theta, self.delta,
                   self.radius_scale)


def turn_degrees(incoming, outgoing):
    """Angle between two direction vectors: 0 = straight through, 180 = reversal."""
    if abs(incoming) < EPS or abs(outgoing) < EPS:
        return 0.0
    cross = incoming.real * outgoing.imag - incoming.imag * outgoing.real
    dot = incoming.real * outgoing.real + incoming.imag * outgoing.imag
    return abs(math.degrees(math.atan2(cross, dot)))


class Node:
    """Junction where segment `incoming` hands over to segment `outgoing`."""

    def __init__(self, point, incoming, outgoing):
        self.point, self.incoming, self.outgoing = point, incoming, outgoing

    @property
    def turn(self):
        """Tangent turn in degrees; 0 is smooth, 180 - turn is the interior angle."""
        return turn_degrees(self.incoming.end_tangent(), self.outgoing.start_tangent())


class Subpath:
    def __init__(self, start):
        self.start = start
        self.segments = []
        self.closed = False

    @property
    def end(self):
        return self.segments[-1].end if self.segments else self.start

    def close(self):
        """Close with Z: add the implicit closing line when the pen is not at the start."""
        if abs(self.end - self.start) > EPS:
            self.segments.append(Line(self.end, self.start))
        self.closed = True

    def drawn(self):
        """Segments with non-zero extent (zero-length ones are hygiene findings, not geometry)."""
        return [s for s in self.segments if not s.is_degenerate()]

    def nodes(self):
        segs = self.drawn()
        pairs = list(zip(segs, segs[1:]))
        if self.closed and len(segs) > 1:
            pairs.append((segs[-1], segs[0]))
        return [Node(b.start, a, b) for a, b in pairs]

    def bbox(self):
        if not self.segments:
            return (self.start.real, self.start.imag, self.start.real, self.start.imag)
        return union_box(s.bbox() for s in self.segments)

    def transformed(self, m):
        out = Subpath(apply(m, self.start))
        out.segments = [s.transformed(m) for s in self.segments]
        out.closed = self.closed
        return out


# -- path data parser --------------------------------------------------------

_ARG_COUNT = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
_SEPARATORS = re.compile(r"[\s,]*")
_COMMAND = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")


class _Scanner:
    def __init__(self, text):
        self.text, self.pos = text, 0

    def skip(self):
        self.pos = _SEPARATORS.match(self.text, self.pos).end()

    def done(self):
        self.skip()
        return self.pos >= len(self.text)

    def command(self):
        self.skip()
        match = _COMMAND.match(self.text, self.pos)
        if not match:
            return None
        self.pos = match.end()
        return match.group()

    def at_number(self):
        self.skip()
        return bool(_NUMBER.match(self.text, self.pos))

    def number(self):
        self.skip()
        match = _NUMBER.match(self.text, self.pos)
        if not match:
            raise PathError(f"number expected at {self.text[self.pos:self.pos + 15]!r}")
        self.pos = match.end()
        return float(match.group())

    def flag(self):
        self.skip()
        char = self.text[self.pos:self.pos + 1]
        if char not in ("0", "1"):
            raise PathError(f"arc flag (0 or 1) expected at {self.text[self.pos:self.pos + 15]!r}")
        self.pos += 1
        return char == "1"

    def arguments(self, command):
        if command == "A":
            return [self.number(), self.number(), self.number(), self.flag(), self.flag(),
                    self.number(), self.number()]
        return [self.number() for _ in range(_ARG_COUNT[command])]


def parse_path(d):
    """Parse path data into a list of Subpath objects."""
    scan = _Scanner(d or "")
    subpaths, current = [], None
    pen = start = 0j
    last_cubic_c2 = last_quad_ctrl = None
    command = scan.command()
    if scan.done() and command is None:
        return []
    if command not in ("M", "m"):
        raise PathError("path data must start with M or m")
    while command:
        upper, relative = command.upper(), command.islower()
        if upper == "Z":
            if current is not None:
                current.close()
            pen = start
            last_cubic_c2 = last_quad_ctrl = None
        else:
            first = True
            while first or scan.at_number():
                args = scan.arguments(upper)
                base = pen if relative else 0j
                if upper == "M" and first:
                    pen = start = base + complex(args[0], args[1])
                    current = Subpath(pen)
                    subpaths.append(current)
                    last_cubic_c2 = last_quad_ctrl = None
                else:
                    if current is None or current.closed:
                        current = Subpath(pen)
                        subpaths.append(current)
                    step = "L" if upper == "M" else upper
                    pen, last_cubic_c2, last_quad_ctrl = _draw(
                        current, step, args, pen, base, relative, last_cubic_c2, last_quad_ctrl)
                first = False
        command = scan.command()
        if command is None and not scan.done():
            raise PathError(f"unexpected text at {scan.text[scan.pos:scan.pos + 15]!r}")
    return subpaths


def _draw(sub, cmd, a, pen, base, relative, last_c2, last_q):
    """Append one drawing command to sub. Returns (pen, cubic control, quadratic control)."""
    seg, c2, q = None, None, None
    if cmd == "L":
        seg = Line(pen, base + complex(a[0], a[1]))
    elif cmd == "H":
        seg = Line(pen, complex(a[0] + (pen.real if relative else 0), pen.imag))
    elif cmd == "V":
        seg = Line(pen, complex(pen.real, a[0] + (pen.imag if relative else 0)))
    elif cmd == "C":
        seg = Cubic(pen, base + complex(a[0], a[1]), base + complex(a[2], a[3]), base + complex(a[4], a[5]))
        c2 = seg.c2
    elif cmd == "S":
        c1 = 2 * pen - last_c2 if last_c2 is not None else pen
        seg = Cubic(pen, c1, base + complex(a[0], a[1]), base + complex(a[2], a[3]))
        c2 = seg.c2
    elif cmd == "Q":
        q = base + complex(a[0], a[1])
        seg = Cubic.from_quadratic(pen, q, base + complex(a[2], a[3]))
    elif cmd == "T":
        q = 2 * pen - last_q if last_q is not None else pen
        seg = Cubic.from_quadratic(pen, q, base + complex(a[0], a[1]))
    elif cmd == "A":
        end = base + complex(a[5], a[6])
        seg = Arc.from_endpoints(pen, a[0], a[1], a[2], a[3], a[4], end)
        if seg is None:  # zero-length arc: SVG omits it
            seg = Line(pen, end)
    sub.segments.append(seg)
    return seg.end, c2, q


# -- basic shapes ------------------------------------------------------------

def _f(v):
    return repr(float(v))


def shape_path_data(tag, attr):
    """Path data equivalent to a basic shape. attr(name) returns a float (0 when absent)."""
    if tag == "path":
        raise ValueError("use parse_path for <path>")
    if tag == "rect":
        x, y, w, h = attr("x"), attr("y"), attr("width"), attr("height")
        if w <= 0 or h <= 0:
            return ""
        rx, ry = attr("rx"), attr("ry")
        rx, ry = (rx or ry), (ry or rx)
        rx, ry = min(rx, w / 2), min(ry, h / 2)
        if rx <= 0 or ry <= 0:
            return f"M{_f(x)} {_f(y)}H{_f(x + w)}V{_f(y + h)}H{_f(x)}Z"
        arc = f"A{_f(rx)} {_f(ry)} 0 0 1 "
        return (f"M{_f(x + rx)} {_f(y)}H{_f(x + w - rx)}{arc}{_f(x + w)} {_f(y + ry)}"
                f"V{_f(y + h - ry)}{arc}{_f(x + w - rx)} {_f(y + h)}H{_f(x + rx)}"
                f"{arc}{_f(x)} {_f(y + h - ry)}V{_f(y + ry)}{arc}{_f(x + rx)} {_f(y)}Z")
    if tag in ("circle", "ellipse"):
        cx, cy = attr("cx"), attr("cy")
        rx = attr("r") if tag == "circle" else attr("rx")
        ry = attr("r") if tag == "circle" else attr("ry")
        if rx <= 0 or ry <= 0:
            return ""
        arc = f"A{_f(rx)} {_f(ry)} 0 0 1 "
        return f"M{_f(cx + rx)} {_f(cy)}{arc}{_f(cx - rx)} {_f(cy)}{arc}{_f(cx + rx)} {_f(cy)}Z"
    if tag == "line":
        return f"M{_f(attr('x1'))} {_f(attr('y1'))}L{_f(attr('x2'))} {_f(attr('y2'))}"
    raise ValueError(f"not a basic shape: {tag}")


def points_path_data(points, closed):
    """Path data for polyline/polygon `points`."""
    values = _NUMBER.findall(points or "")
    if len(values) < 4:
        return ""
    pairs = [f"{values[i]} {values[i + 1]}" for i in range(0, len(values) - 1, 2)]
    return "M" + "L".join(pairs) + ("Z" if closed else "")
