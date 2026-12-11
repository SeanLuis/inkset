"""KERV. Symbol master and construction sheet for a track-and-field brand.

The symbol is a staggered start. On a curved track every lane runs the same
distance, so outer lanes start further round the bend. Here three lanes each
sweep an arc whose length equals the inner lane's half turn, then run a common
straight to one finish line:  sweep_k * m_k = sweep_0 * m_0  (m = lane centre radius).

Run from this folder:  python3 generate.py
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_tools"))
from svglib import num, svg_doc, write  # noqa: E402

# ---- MODEL (drawing units, y down, centre of the bend at the origin) ----
R0 = 5          # inner radius of lane 1 (the counter)
LANE = 4        # lane width
GAP = 2         # lane line between lanes
LANES = 3
SWEEP0 = 180    # inner lane: a half turn of the bend, in degrees
STRAIGHT = 9    # common straight from the end of the bend to the finish line
INK = "#000000"
PAPER = "#FFFFFF"
GUIDE = "#2E5BFF"
ID = "kerv-"


def inner(k):
    return R0 + k * (LANE + GAP)


def centre(k):
    return inner(k) + LANE / 2


def sweep(k):
    """Equal-distance stagger: arc length on the lane centre line is constant."""
    return SWEEP0 * centre(0) / centre(k)


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def lane_path(k):
    ri, ro = inner(k), inner(k) + LANE
    start = 90 + sweep(k)
    large = 1 if sweep(k) > 180 else 0
    xo, yo = polar(ro, start)
    xi, yi = polar(ri, start)
    return (f"M{num(xo)} {num(yo)}A{num(ro)} {num(ro)} 0 {large} 0 0 {num(ro)}"
            f"H{num(STRAIGHT)}V{num(ri)}H0A{num(ri)} {num(ri)} 0 {large} 1 {num(xi)} {num(yi)}Z")


SYMBOL = " ".join(lane_path(k) for k in range(LANES))
OUTER = inner(LANES - 1) + LANE


def ink_box():
    """Exact ink box: arc extremes that fall inside each sweep, plus the end points."""
    xs, ys = [STRAIGHT], []
    for k in range(LANES):
        ri, ro = inner(k), inner(k) + LANE
        a0, a1 = 90, 90 + sweep(k)
        for r in (ri, ro):
            for deg in [a0, a1] + [d for d in (90, 180, 270) if a0 <= d <= a1]:
                x, y = polar(r, deg)
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


BOX = ink_box()

# ---- sheet helpers ----
SANS = "Archivo, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Menlo, Consolas, monospace"


def text(s, x, y, size=18, anchor="start", weight=400, fill="#111111", mono=False, extra=""):
    fam = MONO if mono else SANS
    return (f'<text x="{num(x)}" y="{num(y)}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}"{extra}>{s}</text>')


def place(cx, cy, scale):
    """Transform that puts the ink box centred on (cx, cy)."""
    bx, by, bw, bh = BOX
    return f"translate({num(cx - (bx + bw / 2) * scale)} {num(cy - (by + bh / 2) * scale)}) scale({num(scale)})"


def label_r(k):
    """Angle labels sit just outside their own lane, where no outer lane passes."""
    return inner(k) + LANE + 2.6


def sheet():
    W, H = 1600, 1000
    k = 17.0
    lx, rx, cy = 420, 1180, 470
    b = []
    b.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    b.append(text("KERV", 80, 92, 54, weight=800, extra=' letter-spacing="-1.5"'))
    b.append(text("Symbol in one ink, with its construction", 80, 126, 20, fill="#555555"))
    b.append(text("TRACK &amp; FIELD · PROPOSAL", W - 80, 92, 16, "end", mono=True, fill="#555555"))
    b.append(f'<path d="M80 150H{W - 80}" stroke="#111111" stroke-width="1.5"/>')
    b.append(f'<path d="M800 180V770" stroke="#DDDDDD" stroke-width="1"/>')
    b.append(text("Symbol", 80, 200, 18, weight=800))
    b.append(text("Construction", 840, 200, 18, weight=800))

    # Left: the master, black.
    b.append(f'<path d="{SYMBOL}" fill="{INK}" transform="{place(lx, cy, k)}"/>')

    # Right: construction, in drawing units inside one transform, clipped to the panel.
    t = place(rx, cy, k)
    b.append('<defs><clipPath id="kerv-panel"><rect x="820" y="215" width="720" height="545"/></clipPath></defs>')
    g = [f'<g clip-path="url(#kerv-panel)"><g transform="{t}">']
    hair = 1.0 / k
    # unit grid
    bx, by, bw, bh = BOX
    gx0, gx1 = math.floor(bx) - 12, math.ceil(bx + bw) + 12
    gy0, gy1 = math.floor(by) - 8, math.ceil(by + bh) + 8
    minor = "".join(f"M{x} {gy0}V{gy1}" for x in range(gx0, gx1 + 1)) + "".join(f"M{gx0} {y}H{gx1}" for y in range(gy0, gy1 + 1))
    g.append(f'<path d="{minor}" stroke="#000000" stroke-opacity="0.06" stroke-width="{num(hair)}" fill="none"/>')
    # lanes as a light fill with the outline
    g.append(f'<path d="{SYMBOL}" fill="#000000" fill-opacity="0.08" stroke="{INK}" stroke-width="{num(1.4 * hair)}"/>')
    # concentric lane edges, full circles
    for kk in range(LANES):
        for r in (inner(kk), inner(kk) + LANE):
            g.append(f'<circle cx="0" cy="0" r="{num(r)}" fill="none" stroke="{GUIDE}" stroke-opacity="0.55" stroke-width="{num(hair)}"/>')
    # straights: every lane edge runs to the finish line
    for kk in range(LANES):
        for r in (inner(kk), inner(kk) + LANE):
            g.append(f'<path d="M0 {num(r)}H{num(STRAIGHT + 4)}" stroke="{GUIDE}" stroke-opacity="0.55" stroke-width="{num(hair)}"/>')
    # end of the bend (tangent points) and the finish line
    g.append(f'<path d="M0 {num(-R0)}V{num(OUTER + 1.2)}" stroke="{GUIDE}" stroke-width="{num(hair)}" stroke-dasharray="{num(4 * hair)} {num(4 * hair)}"/>')
    g.append(f'<path d="M{num(STRAIGHT)} {num(-6)}V{num(OUTER + 3)}" stroke="{INK}" stroke-width="{num(1.4 * hair)}"/>')
    # staggered starts: radial lines at each start angle
    for kk in range(LANES):
        x, y = polar(label_r(kk) - 1.3, 90 + sweep(kk))
        g.append(f'<path d="M0 0L{num(x)} {num(y)}" stroke="{GUIDE}" stroke-width="{num(1.4 * hair)}"/>')
    # centre
    c = 0.8
    g.append(f'<path d="M{-c} 0H{c}M0 {-c}V{c}" stroke="{INK}" stroke-width="{num(1.4 * hair)}"/>')
    g.append("</g></g>")
    b += g

    # Labels placed in page coordinates from the same model.
    def page(x, y):
        bxx, byy, bww, bhh = BOX
        return rx - (bxx + bww / 2) * k + x * k, cy - (byy + bhh / 2) * k + y * k

    for kk in range(LANES):
        if sweep(kk) >= 180:
            # The half-turn start cut is vertical at the top; label it inside the open counter.
            px, py = page(0.8, -inner(kk) - LANE / 2)
            b.append(text(f"{sweep(kk):.1f}°", px, py + 5, 15, "start", 800, GUIDE, extra=' paint-order="stroke" stroke="#FFFFFF" stroke-width="5"'))
            continue
        x, y = polar(label_r(kk), 90 + sweep(kk))
        px, py = page(x, y)
        b.append(text(f"{sweep(kk):.1f}°", px, py + 5, 15, "middle", 800, GUIDE, extra=' paint-order="stroke" stroke="#FFFFFF" stroke-width="5"'))
    px, py = page(STRAIGHT, -6.6)
    b.append(text("finish", px, py, 14, "middle", 400, "#111111", mono=True))
    px, py = page(0, OUTER + 2.4)
    b.append(text("end of bend", px, py, 14, "middle", 400, GUIDE, mono=True, extra=' paint-order="stroke" stroke="#FFFFFF" stroke-width="5"'))
    px, py = page(1.3, -1.2)
    b.append(text("C", px, py, 14, "start", 800, "#111111"))

    # Footer: reductions at real size and the measurements, formatted from the model.
    b.append(f'<path d="M80 800H{W - 80}" stroke="#111111" stroke-width="1.5"/>')
    b.append(text("At real size", 80, 840, 18, weight=800))
    x = 80
    for px_h in (16, 24, 32, 48):
        s = px_h / BOX[3]
        b.append(f'<path d="{SYMBOL}" fill="{INK}" transform="translate({num(x - BOX[0] * s)} {num(905 - px_h - BOX[1] * s)}) scale({num(s)})"/>')
        b.append(text(f"{px_h} px", x, 935, 13, mono=True, fill="#555555"))
        x += max(px_h * BOX[2] / BOX[3], 40) + 46
    rows = [
        ("Lane / lane line", f"{num(LANE)} u / {num(GAP)} u"),
        ("Inner radius", f"{num(R0)} u"),
        ("Start sweeps", " · ".join(f"{sweep(kk):.1f}°" for kk in range(LANES))),
        ("Rule", f"sweep × centre radius = {num(SWEEP0 * centre(0))}"),
        ("Straight to finish", f"{num(STRAIGHT)} u"),
    ]
    y = 838
    for label, val in rows:
        b.append(text(label, 840, y, 16, fill="#333333"))
        b.append(text(val, W - 80, y, 16, "end", mono=True))
        y += 28
    return svg_doc(f"0 0 {W} {H}", "KERV · symbol and construction", b)


def master():
    bx, by, bw, bh = BOX
    return svg_doc(f"{num(bx)} {num(by)} {num(bw)} {num(bh)}", "KERV symbol", [f'<path fill="{INK}" d="{SYMBOL}"/>'])


if __name__ == "__main__":
    files = {"masters/kerv-symbol.svg": master(), "symbol-study.svg": sheet()}
    for key, svg in list(files.items()):
        files[key] = svg.replace('"title"', f'"{ID}{Path(key).stem}-title"')
    manifest = {
        "brand": "KERV",
        "status": "proposal",
        "id_prefix": ID,
        "palette": {"ink": INK, "paper": PAPER},
        "files": {
            "masters/kerv-symbol.svg": {"role": "one-color", "min_size": 16, "padding": 0},
            "symbol-study.svg": {"role": "sheet"},
        },
    }
    files["brand.json"] = json.dumps(manifest, indent=2) + "\n"
    write(HERE, files)
    print("box", [round(v, 3) for v in BOX], "sweeps", [round(sweep(k), 2) for k in range(LANES)])
