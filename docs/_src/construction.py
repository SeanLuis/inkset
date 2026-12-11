"""Write docs/assets/handoff-construction.svg: the HANDOFF symbol drawn over its own construction.

Geometry is read from examples/handoff/masters/handoff.svg: piece one is built on two circles
(r 5 and r 11) centred on the origin, piece two is piece one turned 180 degrees about the midpoint
between the two centres. Straight edges run at 1:3 (tangents) and 2:1 (cuts).

Run from the repository root: python3 docs/_src/construction.py
"""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[2]
MASTER = ROOT / "examples/handoff/masters/handoff.svg"
OUT = ROOT / "docs/assets/handoff-construction.svg"

INK, BLUE, GUIDE = "#0B0C0D", "#2E5BFF", "#0B0C0D"
C1 = (0.0, 0.0)
C2 = (22.14, -15.81)          # 180-degree image of C1 about M
M = ((C1[0] + C2[0]) / 2, (C1[1] + C2[1]) / 2)
VB = (-34.0, -50.0, 90.0, 74.0)  # x, y, w, h


def turn(p):
    return (2 * M[0] - p[0], 2 * M[1] - p[1])


def line_through(p, q, ext=120.0):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    return (p[0] - ux * ext, p[1] - uy * ext, p[0] + ux * ext, p[1] + uy * ext)


# Point pairs on the straight edges of piece one (from the master path).
tangents_1 = [((6.96, -7.59), (-1.58, -4.74)),   # r5 top, 1:3
              ((1.58, 4.74), (9.17, 2.21)),      # r5 bottom, 1:3
              ((-3.48, -10.44), (10.75, -15.18)),  # r11 top, 1:3
              ((5.38, 9.8), (3.48, 10.44))]      # r11 bottom, 1:3
cuts_1 = [((10.75, -15.18), (6.96, -7.59)),      # 2:1
          ((9.17, 2.21), (5.38, 9.8))]

tangents = tangents_1 + [(turn(a), turn(b)) for a, b in tangents_1]
cuts = cuts_1 + [(turn(a), turn(b)) for a, b in cuts_1]

mark_d = MASTER.read_text().split(' d="')[1].split('"')[0]

parts = []
# Axis through both centres.
x1, y1, x2, y2 = line_through(C1, C2)
parts.append(f'<line class="g axis" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" pathLength="1"/>')
# Circles.
i = 0
for c in (C1, C2):
    for r in (5, 11):
        parts.append(f'<circle class="g circ c{i}" cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r}" pathLength="1"/>')
        i += 1
# Tangents and cuts.
for i, (a, b) in enumerate(tangents):
    x1, y1, x2, y2 = line_through(a, b)
    parts.append(f'<line class="g tan t{i}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" pathLength="1"/>')
for i, (a, b) in enumerate(cuts):
    x1, y1, x2, y2 = line_through(a, b, 40)
    parts.append(f'<line class="g cut k{i}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" pathLength="1"/>')
# Centres.
for c in (C1, C2):
    parts.append(f'<circle class="dot" cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="0.7"/>')

ease = "cubic-bezier(0.16,1,0.3,1)"
style = f"""
.g{{fill:none;stroke-width:.17;stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.4s {ease} backwards}}
.axis{{stroke:{BLUE};animation-delay:.15s}}
.circ{{stroke:{BLUE}}}
.c0{{animation-delay:.55s}}.c1{{animation-delay:.7s}}.c2{{animation-delay:.85s}}.c3{{animation-delay:1s}}
.tan{{stroke:{GUIDE};stroke-opacity:.32}}
.t0{{animation-delay:1.1s}}.t1{{animation-delay:1.15s}}.t2{{animation-delay:1.2s}}.t3{{animation-delay:1.25s}}
.t4{{animation-delay:1.3s}}.t5{{animation-delay:1.35s}}.t6{{animation-delay:1.4s}}.t7{{animation-delay:1.45s}}
.cut{{stroke:{BLUE};stroke-opacity:.7;animation-duration:.9s}}
.k0{{animation-delay:1.6s}}.k1{{animation-delay:1.68s}}.k2{{animation-delay:1.76s}}.k3{{animation-delay:1.84s}}
.dot{{fill:{BLUE};animation:pop .5s {ease} .05s backwards}}
.mark{{fill:{INK};animation:ink 1.1s {ease} 2.1s backwards}}
@keyframes draw{{from{{stroke-dashoffset:1}}}}
@keyframes pop{{from{{opacity:0}}}}
@keyframes ink{{from{{opacity:0;transform:translate(0,1.5px)}}}}
@media (prefers-reduced-motion:reduce){{.g,.dot,.mark{{animation:none}}}}
"""

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}" role="img" '
       f'aria-labelledby="t"><title id="t">The HANDOFF symbol on its construction: two circles of radius 5 and 11 '
       f'per piece, a 1:3 axis, tangents at 1:3 and cuts at 2:1</title><style>{style}</style>'
       + "".join(parts) + f'<path class="mark" d="{mark_d}"/></svg>\n')
OUT.write_text(svg)
print(f"wrote {OUT.relative_to(ROOT)} ({len(svg)} bytes)")

# Inline copy for the page, so the drawing animates as part of the document.
inline = (svg.replace('<svg xmlns="http://www.w3.org/2000/svg"', '<svg class="cx" xmlns="http://www.w3.org/2000/svg"')
             .replace('id="t"', 'id="cx-t"').replace('aria-labelledby="t"', 'aria-labelledby="cx-t"'))
for cls in ("g", "axis", "circ", "tan", "cut", "dot", "mark"):
    inline = inline.replace("." + cls + "{", ".cx ." + cls + "{")
for n in list(range(4)) + list(range(8)):
    pass
import re
inline = re.sub(r"\.(c\d|t\d|k\d)\{", r".cx .\1{", inline)
html = ROOT / "docs/index.html"
h = html.read_text()
a, b = "<!--construction:start-->", "<!--construction:end-->"
h = h.split(a)[0] + a + inline.strip() + b + h.split(b)[1]
html.write_text(h)
print("inlined into docs/index.html")
