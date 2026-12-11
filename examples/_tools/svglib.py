"""Low-level helpers shared by the example generators (Python standard library only).

This module holds plumbing, not design: no layouts, colours or type choices live
here. Every brand composes its own sheets in its own generate.py.
"""
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

__all__ = ["num", "svg_doc", "Outline", "luminance", "contrast", "write", "polar", "transform_path"]


def num(value, places=2):
    """Format a coordinate with a fixed maximum precision and no trailing zeros."""
    text = f"{float(value):.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def svg_doc(view_box, title, body, desc=None, extra=""):
    """A standalone SVG with an accessible name. `body` is a list of markup strings."""
    labels = "title desc" if desc else "title"
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" role="img" '
            f'aria-labelledby="{labels}"{extra}><title id="title">{escape(title)}</title>')
    if desc:
        head += f'<desc id="desc">{escape(desc)}</desc>'
    return head + "\n" + "\n".join(body) + "\n</svg>\n"


class Outline:
    """Glyph outlines written by outline_text.py (font units, baseline y = 0, y down)."""

    def __init__(self, path):
        self.data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.glyphs = self.data["glyphs"]
        self.upm = self.data["units_per_em"]
        self.cap_height = self.data["metrics"]["cap_height"]

    @property
    def advance(self):
        return self.data["advance"]

    def glyph(self, index):
        return self.glyphs[index]

    def credit(self):
        s = self.data["source"]
        axes = ", ".join(f"{k} {num(v, 0)}" for k, v in self.data["axes"].items())
        return f'{s["family"]} {s["version"]}' + (f" ({axes})" if axes else "") + " · SIL OFL 1.1"


def luminance(hex_color):
    """WCAG 2.2 relative luminance of an sRGB hex colour."""
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def write(folder, files):
    """Write {relative path: text} under folder and return the sorted paths."""
    folder = Path(folder)
    for rel, content in files.items():
        target = folder / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return sorted(files)


def polar(cx, cy, r, degrees):
    a = math.radians(degrees)
    return cx + r * math.cos(a), cy + r * math.sin(a)


TOKEN = re.compile(r"[MLHVCQZ]|-?\d*\.?\d+(?:e-?\d+)?")


def transform_path(d, fn):
    """Apply a point function to absolute M/L/H/V/C/Q/Z path data (as written by fontTools)."""
    toks, out, i, cur, start = TOKEN.findall(d), [], 0, (0.0, 0.0), (0.0, 0.0)
    cmd = None
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd == "Z":
                out.append("Z")
                cur = start
                continue
        if cmd in "ML":
            cur = (float(toks[i]), float(toks[i + 1]))
            i += 2
            if cmd == "M":
                start = cur
            p = fn(cur)
            out.append(f"{cmd}{num(p[0])} {num(p[1])}")
            cmd = "L" if cmd == "M" else cmd
        elif cmd in "HV":
            cur = (float(toks[i]), cur[1]) if cmd == "H" else (cur[0], float(toks[i]))
            i += 1
            p = fn(cur)
            out.append(f"L{num(p[0])} {num(p[1])}")
        elif cmd in "CQ":
            k = 6 if cmd == "C" else 4
            vals = [float(v) for v in toks[i:i + k]]
            i += k
            pts = [fn((vals[j], vals[j + 1])) for j in range(0, k, 2)]
            cur = (vals[-2], vals[-1])
            out.append(cmd + " ".join(f"{num(p[0])} {num(p[1])}" for p in pts))
    return "".join(out)
