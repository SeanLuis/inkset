#!/usr/bin/env python3
"""Check SVG logo files: structure, geometry, colour, portability and, with --render, pixels.

Usage
  python3 check_svg.py FILE... [--role master|positive|negative|one-color|icon|sheet]
                       [--sizes 16,24,32,48] [--grid N] [--precision N] [--manifest brand.json]
                       [--render] [--sheet OUT.png] [--zoom auto|x,y,w,h] [--allow-text] [--json]

  python3 check_svg.py examples/umbral-sur/*.svg
  python3 check_svg.py symbol.svg symbol-negative.svg --manifest brand.json --render
  python3 check_svg.py symbol.svg --sheet out/symbol.png --zoom auto      # then open the PNG
  python3 check_svg.py app-icon.svg --role icon --grid 1 --sizes 16,24,48

Exit status: 1 when any ERROR is reported, 0 otherwise. Warnings never fail the run.
The report starts with one line per check class and its counts, then the details per
file, then one documented fix per class that fired. `--help` lists every check and fix.

Roles
  master     the drawing of record; must be tight to ink unless brand.json declares padding
  positive, negative, one-color
             distribution files: outlines only, flat, no live text, no fake counters
  icon       app/web icon or micro variant: pixel grid (C-4) and, for targets declared in
             brand.json, platform safe zones (C-16)
  sheet      construction, clear-space or reduction sheets: live text and backgrounds are
             allowed (warnings only); node-level checks and render probes are skipped
  Precedence: --role, then the role in brand.json, then the file name: *-negative,
  *-reversed -> negative; *-one-color, *-mono -> one-color; *-positive -> positive;
  *-micro, *-icon, favicon -> icon; *-sheet, construction, clearspace, reductions,
  applications, misuse, specimen -> sheet; a file with live text over a full-canvas
  background -> sheet; anything else -> master.

Sizes are rendered heights in px (the width follows the viewBox aspect ratio).

Rendering (C-12..C-15) needs headless Chrome or Chromium. It is looked up in the
INKSET_CHROME environment variable (set it empty to disable), then
/Applications/Google Chrome.app/Contents/MacOS/Google Chrome, then chromium,
chromium-browser, google-chrome, google-chrome-stable and chrome on PATH. Without one,
render checks are skipped with a WARNING. Two recipes, verified with Chrome 158 on macOS:

  1. PNG contact sheet (C-15):
     chrome --headless=new --hide-scrollbars --force-device-scale-factor=1 \\
            --virtual-time-budget=10000 --window-size=W,H --screenshot=OUT.png file:///abs/sheet.html
  2. Numbers from pixels (C-12..C-14):
     chrome --headless=new --virtual-time-budget=10000 --dump-dom file:///abs/probe.html
     probe.html loads each SVG from a data:image/svg+xml;base64 URL into an <img>, draws it
     into a <canvas> and reads getImageData (a data: URL does not taint the canvas). The
     page writes JSON into <pre id="out">, which --dump-dom prints to stdout.
  Both runs use a throwaway --user-data-dir so they never touch a running browser.

brand.json: see load_manifest() for the schema and tests/fixtures/brand.example.json.
"""
from __future__ import annotations

import argparse
import base64
import copy
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from array import array
from collections import Counter, deque, namedtuple
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgpath import (  # noqa: E402
    IDENTITY, Arc, Cubic, Line, PathError, is_conformal, mean_scale, multiply,
    parse_path, parse_transform, points_path_data, scale_and_skew, shape_path_data, union_box,
)

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
SVG = "{%s}" % SVG_NS
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

ROLES = ("master", "positive", "negative", "one-color", "icon", "sheet")
DISTRIBUTION = {"positive", "negative", "one-color"}
MARK_ROLES = DISTRIBUTION | {"master", "icon"}
FAMILY_ROLES = DISTRIBUTION | {"master"}

Check = namedtuple("Check", "title fix caveat")
CHECKS = {
    "S": Check("structure",
               "Use one <svg> root in the SVG namespace with a positive viewBox; keep ids unique and every #reference resolvable.", ""),
    "C-1": Check("viewBox vs ink",
                 "Crop the viewBox to the ink box (or to the padding declared in brand.json) and centre the ink; nothing may cross the edge.", ""),
    "C-2": Check("strokes vs outlines",
                 "Expand strokes to filled outlines in distribution files (keep the stroked master); set stroke-linejoin and stroke-miterlimit explicitly.", ""),
    "C-3": Check("transforms and structure",
                 "Flatten transforms into the coordinates, delete hidden and empty elements, keep groups at most 2 deep.", ""),
    "C-4": Check("precision and pixel grid",
                 "Round coordinates to --precision decimals; for icons put nodes on the grid and axis-aligned edges on whole pixels at every size.", ""),
    "C-5": Check("node hygiene",
                 "Delete duplicate and collinear nodes, retract or extend zero-length handles, merge tiny segments, drop degenerate subpaths.", ""),
    "C-6": Check("smoothness",
                 "Align the handles of near-smooth nodes (G1) or make a deliberate corner; give each arc a radius that reaches its end point.",
                 "curvature jumps are a heuristic"),
    "C-7": Check("open paths and loose ends",
                 "Close filled subpaths with Z; end every stroked line on other geometry or mark it data-free.",
                 "loose ends: curves flattened to 16 pieces"),
    "C-8": Check("colour inventory",
                 "Use palette colours only; a one-color file has exactly one paint; replace opacity, blend modes, gradients and filters with solid ink.", ""),
    "C-9": Check("fake counters",
                 "Cut counters as holes (evenodd subpath or boolean difference) and delete paper-coloured shapes and background rectangles.",
                 "heuristic: box overlap in paint order"),
    "C-10": Check("portability",
                  "Strip editor namespaces, metadata and comments; outline live text; embed no rasters; prefix ids and classes with the brand.", ""),
    "C-11": Check("variant family",
                  "Derive variants from the master geometry, or declare the optical variant (of, max_delta, reason) in brand.json.", ""),
    "C-12": Check("pixel probe",
                  "Open counters and widen gaps at the failing size, or ship a micro variant from that size down.",
                  "render, a few seconds; gap widths are a heuristic (about +-8%)"),
    "C-13": Check("fill-rule probe",
                  "Make holes independent of winding: reverse inner subpaths and resolve overlapping subpaths with a union or difference.", "render"),
    "C-14": Check("overlap probe",
                  "Union overlapping shapes of the same colour into one outline.", "render"),
    "C-15": Check("contact sheet",
                  "Open the PNG and read every cell; fix what the numbers missed.", "render"),
    "C-16": Check("icon safe zones",
                  "Scale or move the ink into the live area or safe zone of each declared target.",
                  "only targets declared in brand.json; circle zones sample curves"),
}
RENDER_CHECKS = ("C-12", "C-13", "C-14", "C-15")

SHAPE_TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
GROUP_TAGS = {"g", "a", "switch", "svg"}
NON_RENDERED = {"defs", "clipPath", "mask", "symbol", "pattern", "marker", "linearGradient",
                "radialGradient", "filter", "metadata", "title", "desc", "style", "script", "font",
                "font-face", "foreignObject"}
GEOMETRY_ATTRS = ("d", "points", "x", "y", "width", "height", "cx", "cy", "r", "rx", "ry",
                  "x1", "y1", "x2", "y2", "transform", "viewBox")
EDITOR_NAMESPACES = {
    "http://www.inkscape.org/namespaces/inkscape": "inkscape",
    "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd": "sodipodi",
    "http://www.bohemiancoding.com/sketch/ns": "sketch",
    "http://ns.adobe.com/AdobeIllustrator/10.0/": "Illustrator (i:pgf)",
    "http://ns.adobe.com/Extensibility/1.0/": "Illustrator",
    "http://ns.adobe.com/SaveForWeb/1.0/": "Illustrator",
    "http://www.serif.com/": "Affinity",
    "http://www.figma.com/figma/ns": "Figma",
}
KNOWN_NAMESPACES = {SVG_NS, XLINK_NS, "http://www.w3.org/XML/1998/namespace"}
GENERIC_ID = re.compile(r"^(title|desc|description|path|g|group|layer|svg|clip|clippath|mask|"
                        r"gradient|lineargradient|radialgradient|filter|shape|rect|circle|a|b|c|"
                        r"logo|icon|symbol|mark|defs|style|image|pattern|use|text)[-_]?\d*$", re.I)
NUMBER = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")

INHERITED = {"fill", "stroke", "stroke-width", "stroke-linejoin", "stroke-miterlimit",
             "stroke-linecap", "fill-rule", "fill-opacity", "stroke-opacity", "visibility", "color"}
PROPERTIES = INHERITED | {"opacity", "display", "filter", "clip-path", "mask", "mix-blend-mode",
                          "vector-effect"}
DEFAULT_STYLE = {"fill": "black", "stroke": "none", "stroke-width": "1", "stroke-linejoin": "miter",
                 "stroke-miterlimit": "4", "stroke-linecap": "butt", "fill-rule": "nonzero",
                 "fill-opacity": "1", "stroke-opacity": "1", "visibility": "visible", "color": "black"}

SHEET_STEMS = ("construction", "clearspace", "clear-space", "reductions", "applications",
               "misuse", "specimen", "contact-sheet", "sheet")
ROLE_SUFFIXES = (
    ("negative", r"negative|reversed|reverse|knockout"),
    ("one-color", r"one-?colou?r|mono|1c"),
    ("positive", r"positive"),
    ("icon", r"micro|icon|favicon"),
    ("sheet", r"sheet"),
)

REFERENCE_PX = 512          # longer side of the reference render for C-12
KINK_RANGE = (0.5, 8.0)     # degrees: an "almost smooth" node (C-6)
BACKGROUNDS = (("white", "#FFFFFF"), ("black", "#000000"), ("ink", None), ("50% gray", "#808080"))


# == colours ==================================================================

NAMED_COLOURS = {
    "black": "#000000", "white": "#FFFFFF", "red": "#FF0000", "green": "#008000", "blue": "#0000FF",
    "gray": "#808080", "grey": "#808080", "silver": "#C0C0C0", "yellow": "#FFFF00",
    "orange": "#FFA500", "navy": "#000080", "teal": "#008080", "maroon": "#800000",
    "purple": "#800080", "lime": "#00FF00", "aqua": "#00FFFF", "cyan": "#00FFFF",
    "fuchsia": "#FF00FF", "magenta": "#FF00FF", "olive": "#808000",
}


def parse_colour(value):
    """Return (#RRGGBB or the raw value, alpha) for a CSS colour; (None, 0) for none/transparent."""
    v = value.strip()
    low = v.lower()
    if low in ("none", "transparent"):
        return None, 0.0
    if low in NAMED_COLOURS:
        return NAMED_COLOURS[low], 1.0
    match = re.fullmatch(r"#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", low)
    if match:
        digits = match.group(1)
        if len(digits) in (3, 4):
            digits = "".join(ch * 2 for ch in digits)
        alpha = int(digits[6:8], 16) / 255 if len(digits) == 8 else 1.0
        return "#" + digits[:6].upper(), alpha
    match = re.fullmatch(r"rgba?\(([^)]*)\)", low)
    if match:
        parts = [p for p in re.split(r"[\s,/]+", match.group(1)) if p]
        if len(parts) in (3, 4):
            def channel(p):
                return round(float(p[:-1]) * 2.55) if p.endswith("%") else round(float(p))
            rgb = [max(0, min(255, channel(p))) for p in parts[:3]]
            alpha = 1.0
            if len(parts) == 4:
                alpha = float(parts[3][:-1]) / 100 if parts[3].endswith("%") else float(parts[3])
            return "#%02X%02X%02X" % tuple(rgb), alpha
    return v, 1.0


def rgb(hex_colour):
    return tuple(int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))


def luminance(hex_colour):
    """WCAG relative luminance, or None for non-hex paints."""
    if not (hex_colour and hex_colour.startswith("#") and len(hex_colour) == 7):
        return None
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb(hex_colour))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


# == brand.json ===============================================================

@dataclass
class FileSpec:
    role: str | None = None
    mark: str | None = None
    variant_of: str | None = None
    max_delta: float | None = None
    reason: str | None = None
    padding: tuple | None = None
    min_size: int | None = None
    targets: tuple = ()
    micro: str | None = None


@dataclass
class Manifest:
    path: Path
    brand: str = ""
    id_prefix: str = ""
    palette: dict = field(default_factory=dict)
    files: dict = field(default_factory=dict)

    def spec_for(self, file):
        try:
            key = Path(file).resolve().relative_to(self.path.parent.resolve()).as_posix()
        except ValueError:
            key = Path(file).name
        return self.files.get(key) or self.files.get(Path(file).name) or FileSpec()


def load_manifest(path):
    """Read brand.json. Every key is optional:

    {
      "brand": "umbralsur",                  name used in messages
      "id_prefix": "umbralsur-",             ids and CSS classes must start with it (C-10)
      "palette": {"ink": "#174B45", "paper": "#F7F3E9", "black": "#000000"},
          role -> sRGB hex. Every paint in a mark file must be one of these (C-8).
          'ink' is the brand ink: contact-sheet background, ground of negatives (C-9).
          'paper' is the light ground: a shape in this colour over ink is a fake counter (C-9).
      "files": {                             keys are paths relative to brand.json
        "symbol.svg": {"role": "master", "mark": "symbol", "padding": 0, "min_size": 16,
                       "micro": "symbol-micro.svg"},
        "symbol-negative.svg": {"role": "negative", "mark": "symbol",
                                "optical_variant": {"of": "symbol.svg", "max_delta": 0.5,
                                                    "reason": "knockouts thinned for reversed use"}},
        "symbol-micro.svg": {"role": "icon", "mark": "symbol", "targets": ["material", "maskable"]}
      }
    }

    role        overrides the role inferred from the file name
    mark        family name: files of one mark must share geometry (C-11)
    optical_variant
                {"of": master file, "max_delta": viewBox units, "reason": text} declares an
                optical variant: its nodes may move up to max_delta (straight-line distance)
                from the master's. "delta" is read as the reason when "reason" is absent.
    padding     clear space built into the viewBox, in viewBox units, as a number or
                [top, right, bottom, left]; a master defaults to 0 (tight to ink) (C-1)
    min_size    smallest supported height in px; counters must survive down to it (C-12)
    micro       micro variant shown in the contact sheet next to this file (C-15)
    targets     icon platforms checked by C-16: "material", "android", "maskable"
    Other keys (version, type, clear_space, ...) are ignored, so the file can also feed the manual.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    palette = {}
    for role, value in data.get("palette", {}).items():
        colour, _ = parse_colour(value)
        if not (colour and colour.startswith("#")):
            raise ValueError(f"palette role {role!r}: {value!r} is not a hex colour")
        palette[role] = colour
    files = {}
    for name, entry in data.get("files", {}).items():
        if entry.get("role") not in (None, *ROLES):
            raise ValueError(f"{name}: unknown role {entry['role']!r}")
        padding = entry.get("padding")
        if isinstance(padding, (int, float)):
            padding = (float(padding),) * 4
        elif padding is not None:
            padding = tuple(float(v) for v in padding)
            if len(padding) != 4:
                raise ValueError(f"{name}: padding takes one number or [top, right, bottom, left]")
        variant = entry.get("optical_variant") or {}
        if variant and not variant.get("of"):
            raise ValueError(f"{name}: optical_variant needs 'of' (the master file)")
        max_delta = variant.get("max_delta")
        if max_delta is not None and not isinstance(max_delta, (int, float)):
            raise ValueError(f"{name}: optical_variant max_delta must be a number of viewBox units")
        files[name] = FileSpec(role=entry.get("role"), mark=entry.get("mark"),
                               variant_of=variant.get("of"), max_delta=max_delta,
                               reason=variant.get("reason") or variant.get("delta"), padding=padding,
                               min_size=entry.get("min_size"), targets=tuple(entry.get("targets", ())),
                               micro=entry.get("micro"))
    return Manifest(Path(path), data.get("brand", ""), data.get("id_prefix", ""), palette, files)


# == document model ===========================================================

def local_name(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def namespace(tag):
    return tag[1:].split("}", 1)[0] if isinstance(tag, str) and tag.startswith("{") else ""


def number(value, default=0.0):
    """Parse a length in user units ('12', '12px'); raises ValueError on other units."""
    if value is None or not value.strip():
        return default
    return float(value.strip().removesuffix("px"))


def fmt(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def fmt_point(p):
    return f"{fmt(p.real)},{fmt(p.imag)}"


@dataclass
class Shape:
    element: ET.Element
    tag: str
    label: str
    subpaths: list
    fill: str | None
    stroke: str | None
    alpha: float               # lowest of opacity x fill/stroke opacity x colour alpha
    stroke_width: float        # in viewBox units
    linejoin: str
    miterlimit: float
    fill_rule: str
    ctm: tuple
    free: bool
    non_scaling: bool

    @property
    def paint(self):
        return self.fill or self.stroke

    def box(self):
        box = union_box(sp.bbox() for sp in self.subpaths)
        if box and self.stroke:
            h = self.stroke_width / 2
            box = (box[0] - h, box[1] - h, box[2] + h, box[3] + h)
        return box

    def segments(self):
        return [s for sp in self.subpaths for s in sp.drawn()]


class CssRules:
    """Simple selectors only: tag, .class, #id, tag.class, *. Others are listed as unsupported."""

    SELECTOR = re.compile(r"^(\*|[A-Za-z][\w-]*)?(#[\w-]+)?((?:\.[\w-]+)*)$")

    def __init__(self, texts):
        self.rules, self.unsupported, self.classes = [], [], set()
        order = 0
        for text in texts:
            text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
            text = re.sub(r"@[^{;]*;", "", text)
            for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
                declarations = parse_declarations(body)
                for selector in selectors.split(","):
                    selector = selector.strip()
                    match = self.SELECTOR.match(selector)
                    if not selector or selector.startswith("@"):
                        continue
                    if not match:
                        self.unsupported.append(selector)
                        continue
                    tag, ident, classes = match.groups()
                    classes = [c for c in classes.split(".") if c]
                    self.classes.update(classes)
                    specificity = (bool(ident), len(classes), bool(tag and tag != "*"))
                    self.rules.append((specificity, order, tag, ident, classes, declarations))
                    order += 1
        self.rules.sort(key=lambda r: (r[0], r[1]))

    def declarations(self, el):
        out = {}
        tag, ident = local_name(el.tag), el.get("id")
        classes = set((el.get("class") or "").split())
        for _, _, rtag, rid, rclasses, decl in self.rules:
            if rtag not in (None, "*", tag) or (rid and rid[1:] != ident) or not classes.issuperset(rclasses):
                continue
            out.update(decl)
        return out


def parse_declarations(text):
    out = {}
    for item in (text or "").split(";"):
        if ":" in item:
            key, value = item.split(":", 1)
            out[key.strip().lower()] = value.strip().removesuffix("!important").strip()
    return out


class Document:
    """Parsed SVG with every drawn shape resolved to viewBox coordinates and computed style."""

    def __init__(self, path):
        self.path = Path(path)
        self.problems = []          # structure errors found while loading (check S)
        self.shapes, self.texts, self.images, self.hidden = [], [], [], []
        self.transforms, self.empty_groups = [], []
        self.max_depth = 0
        self.uses_clip_or_mask, self.blend_modes, self.filters = [], [], []
        self.root, self.viewbox = None, None
        self.data = self.path.read_bytes()
        try:
            parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
            self.root = ET.fromstring(self.data, parser=parser)
        except ET.ParseError as error:
            self.problems.append(f"XML does not parse: {error}")
            return
        self.ids = {}
        self.labels = {}
        counts = Counter()
        for el in self.root.iter():
            if not isinstance(el.tag, str):
                continue
            tag = local_name(el.tag)
            counts[tag] += 1
            ident = el.get("id")
            self.labels[el] = f"{tag}#{ident}" if ident else f"{tag} #{counts[tag]}"
            if ident:
                if ident in self.ids:
                    self.problems.append(f"duplicate id: {ident}")
                self.ids.setdefault(ident, el)
        self.css = CssRules(el.text or "" for el in self.root.iter() if local_name(el.tag) == "style")
        self.viewbox = self._viewbox()
        base = dict(DEFAULT_STYLE)
        base.update(self._own_style(self.root))
        self._walk(self.root, IDENTITY, base, 1.0, 0, self.root.get("data-free") is not None, ())

    def _viewbox(self):
        raw = self.root.get("viewBox")
        if raw is None:
            return None
        try:
            box = tuple(float(v) for v in re.split(r"[\s,]+", raw.strip()))
        except ValueError:
            return None
        if len(box) != 4 or not all(map(math.isfinite, box)) or min(box[2:]) <= 0:
            return None
        return box

    def _own_style(self, el):
        out = {k: v for k, v in el.attrib.items() if k in PROPERTIES}
        out.update({k: v for k, v in self.css.declarations(el).items() if k in PROPERTIES})
        out.update({k: v for k, v in parse_declarations(el.get("style")).items() if k in PROPERTIES})
        return out

    def _walk(self, el, ctm, style, opacity, depth, free, stack):
        for child in el:
            self._visit(child, ctm, style, opacity, depth, free, stack)

    def _visit(self, el, ctm, parent_style, opacity, depth, free, stack):
        if not isinstance(el.tag, str):
            return
        tag = local_name(el.tag)
        if tag in NON_RENDERED and not (tag == "symbol" and stack):
            return
        label = self.labels.get(el, tag)
        own = self._own_style(el)
        style = {k: v for k, v in parent_style.items() if k in INHERITED}
        style.update({k: (parent_style.get(k, DEFAULT_STYLE.get(k, "")) if v == "inherit" else v)
                      for k, v in own.items()})
        if style.get("display") == "none":
            self.hidden.append((label, "display:none"))
            return
        try:
            opacity *= float(own.get("opacity", 1))
        except ValueError:
            pass
        if opacity <= 0:
            self.hidden.append((label, "opacity 0"))
            return
        for prop, bucket in (("clip-path", self.uses_clip_or_mask), ("mask", self.uses_clip_or_mask),
                             ("filter", self.filters), ("mix-blend-mode", self.blend_modes)):
            if own.get(prop, "none") not in ("none", "normal"):
                bucket.append(f"{label} ({prop})")
        if el.get("transform"):
            try:
                local = parse_transform(el.get("transform"))
            except PathError as error:
                self.problems.append(f"{label}: {error}")
                local = IDENTITY
            self.transforms.append((label, local))
            ctm = multiply(ctm, local)
        free = free or el.get("data-free") is not None
        if tag in GROUP_TAGS or tag == "symbol":
            if tag == "svg":
                ctm = multiply(ctm, (1, 0, 0, 1, number(el.get("x")), number(el.get("y"))))
            drawn_before = len(self.shapes) + len(self.texts) + len(self.images)
            self.max_depth = max(self.max_depth, depth + 1)
            self._walk(el, ctm, style, opacity, depth + 1, free, stack)
            if len(self.shapes) + len(self.texts) + len(self.images) == drawn_before and tag != "symbol":
                self.empty_groups.append(label)
        elif tag == "use":
            href = el.get("href") or el.get("{%s}href" % XLINK_NS) or ""
            target = self.ids.get(href[1:]) if href.startswith("#") else None
            if target is None or href in stack:
                if href in stack:
                    self.problems.append(f"{label}: recursive reference {href}")
                return
            ctm = multiply(ctm, (1, 0, 0, 1, number(el.get("x")), number(el.get("y"))))
            self._visit(target, ctm, style, opacity, depth, free, stack + (href,))
        elif tag in SHAPE_TAGS:
            if style.get("visibility") in ("hidden", "collapse"):
                self.hidden.append((label, "visibility:hidden"))
                return
            self._add_shape(el, tag, label, ctm, style, opacity, free)
        elif tag == "text":
            self.texts.append((label, "".join(el.itertext()).strip()))
        elif tag == "image":
            self.images.append(label)

    def _add_shape(self, el, tag, label, ctm, style, opacity, free):
        try:
            if tag == "path":
                if not (el.get("d") or "").strip():
                    self.problems.append(f"{label}: empty path data")
                    return
                subpaths = parse_path(el.get("d"))
            elif tag in ("polyline", "polygon"):
                subpaths = parse_path(points_path_data(el.get("points"), tag == "polygon"))
            else:
                subpaths = parse_path(shape_path_data(tag, lambda name: number(el.get(name))))
        except (PathError, ValueError) as error:
            self.problems.append(f"{label}: {error}")
            return
        fill, fill_alpha = parse_colour(self._paint(style, "fill"))
        stroke, stroke_alpha = parse_colour(self._paint(style, "stroke"))
        if tag in ("line", "polyline"):
            fill = None
        try:
            width = number(style.get("stroke-width"), 1.0)
        except ValueError:
            width = 1.0
        if width <= 0:
            stroke = None
        non_scaling = style.get("vector-effect") == "non-scaling-stroke"
        alphas = [opacity * fill_alpha * float_or(style.get("fill-opacity"), 1)] if fill else []
        if stroke:
            alphas.append(opacity * stroke_alpha * float_or(style.get("stroke-opacity"), 1))
        self.shapes.append(Shape(
            element=el, tag=tag, label=label, subpaths=[sp.transformed(ctm) for sp in subpaths],
            fill=fill, stroke=stroke, alpha=min(alphas, default=0.0),
            stroke_width=width * (1.0 if non_scaling else mean_scale(ctm)),
            linejoin=style.get("stroke-linejoin", "miter"),
            miterlimit=float_or(style.get("stroke-miterlimit"), 4.0),
            fill_rule=style.get("fill-rule", "nonzero"), ctm=ctm, free=free, non_scaling=non_scaling))

    @staticmethod
    def _paint(style, prop):
        value = style.get(prop, DEFAULT_STYLE[prop])
        if value.strip().lower() == "currentcolor":
            value = style.get("color", "black")
        return value

    def ink_box(self):
        return union_box(s.box() for s in self.shapes)

    def size_unit(self):
        return max(self.viewbox[2], self.viewbox[3]) if self.viewbox else 100.0


def float_or(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


# == report model =============================================================

@dataclass
class Finding:
    check: str
    severity: str        # "error" or "warning"
    label: str           # summary key, e.g. "counters closed at 16 px"
    message: str
    at: complex | None = None


class FileReport:
    def __init__(self, doc, role, role_source, spec):
        self.doc, self.role, self.role_source, self.spec = doc, role, role_source, spec
        self.findings, self.notes = [], []
        self.metrics = {}
        self.zoom_points = []      # (point, caption) for C-15 crops

    def add(self, check, error, message, label=None, at=None):
        severity = "error" if error else "warning"
        self.findings.append(Finding(check, severity, label or CHECKS[check].title, message, at))

    def note(self, text):
        self.notes.append(text)

    @property
    def errors(self):
        return sum(f.severity == "error" for f in self.findings)


@dataclass
class Options:
    sizes: list
    grid: float | None = None
    precision: int = 2
    allow_text: bool = False
    render: bool = False
    sheet: Path | None = None
    zoom: str | None = None


# == role inference ===========================================================

def infer_role(doc):
    stem = doc.path.stem.lower()
    for role, pattern in ROLE_SUFFIXES:
        if re.fullmatch(rf"(.*[-_])?({pattern})", stem):
            return role, "file name"
    if any(stem == s or stem.startswith(s + "-") or stem.endswith("-" + s) for s in SHEET_STEMS):
        return "sheet", "file name"
    if doc.texts and any(is_background(s, doc) for s in doc.shapes):
        return "sheet", "content: live text over a background"
    return "master", "default"


def is_background(shape, doc):
    """A filled shape whose own area covers at least 98% of the viewBox."""
    if not doc.viewbox or not shape.fill:
        return False
    vx, vy, vw, vh = doc.viewbox
    box = shape.box()
    if box[0] > vx + 0.01 * vw or box[1] > vy + 0.01 * vh or box[2] < vx + 0.99 * vw or box[3] < vy + 0.99 * vh:
        return False
    return filled_area(shape) >= 0.98 * vw * vh


def background_shapes(doc):
    """Full-canvas shapes with other ink painted over them."""
    return [s for i, s in enumerate(doc.shapes)
            if is_background(s, doc) and any(boxes_overlap(s.box(), t.box()) for t in doc.shapes[i + 1:])]


def filled_area(shape):
    """Net area enclosed by the subpaths (opposite winding subtracts)."""
    return abs(sum(signed_area(sp) for sp in shape.subpaths))


def signed_area(subpath):
    """Shoelace area of the subpath, curves flattened to 16 pieces; positive is clockwise on screen."""
    pts = [subpath.start] + [p for seg in subpath.segments
                             for p in ([seg.end] if isinstance(seg, Line) else seg.flatten(16)[1:])]
    return sum((a.conjugate() * b).imag for a, b in zip(pts, pts[1:] + pts[:1])) / 2


# == geometry checks (C-1 .. C-10, C-16) ======================================

def check_structure(rep, opts):
    doc = rep.doc
    for problem in doc.problems:
        rep.add("S", True, problem)
    if doc.root is None:
        return
    if doc.root.tag != SVG + "svg":
        rep.add("S", True, "the root element must be <svg> in the SVG namespace")
    if doc.viewbox is None:
        rep.add("S", True, "a viewBox of four numbers with positive width and height is required")
    references = set()
    for el in doc.root.iter():
        for key, value in el.attrib.items():
            if local_name(key) == "href" and value.startswith("#"):
                references.add(value[1:])
            if key in ("aria-labelledby", "aria-describedby"):
                references.update(value.split())
            for url in re.findall(r"url\(\s*['\"]?#([^)'\"]+)['\"]?\s*\)", value):
                references.add(url)
        if local_name(el.tag) == "style" and el.text:
            references.update(re.findall(r"url\(\s*['\"]?#([^)'\"]+)['\"]?\s*\)", el.text))
        if local_name(el.tag) in ("script", "foreignObject"):
            rep.add("S", True, f"<{local_name(el.tag)}> breaks the static SVG contract: remove it")
    for ident in sorted(references - set(doc.ids)):
        rep.add("S", True, f"reference to #{ident} has no target")
    if not doc.shapes and not doc.texts and not doc.images:
        rep.add("S", True, "no visible geometry")


def check_viewbox_ink(rep, opts):
    doc = rep.doc
    ink = doc.ink_box()
    if not doc.viewbox or not ink:
        return
    vx, vy, vw, vh = doc.viewbox
    iw, ih = ink[2] - ink[0], ink[3] - ink[1]
    pads = {"top": ink[1] - vy, "right": vx + vw - ink[2], "bottom": vy + vh - ink[3], "left": ink[0] - vx}
    pct = {k: 100 * v / (ih if k in ("top", "bottom") else iw) if (ih if k in ("top", "bottom") else iw) else 0
           for k, v in pads.items()}
    rep.metrics["ink_box"] = [round(v, 4) for v in ink]
    rep.metrics["padding"] = {k: round(v, 4) for k, v in pads.items()}
    rep.note(f"ink box {fmt(ink[0])},{fmt(ink[1])} -> {fmt(ink[2])},{fmt(ink[3])} ({fmt(iw)} x {fmt(ih)} u, "
             f"strokes included); padding t/r/b/l {'/'.join(fmt(pads[k]) for k in pads)} u "
             f"({'/'.join(fmt(round(pct[k])) for k in pads)}% of ink)")
    if doc.texts:
        rep.note("live text is not measured by the geometry checks; --render measures it")
    tol = 1e-3 * doc.size_unit()
    clipped = [k for k, v in pads.items() if v < -tol]
    if clipped:
        rep.add("C-1", rep.role != "sheet", f"ink crosses the viewBox on the {', '.join(clipped)} side "
                f"({', '.join(fmt(-pads[k]) + ' u' for k in clipped)}): it will be clipped", "ink outside the viewBox")
    if rep.role not in MARK_ROLES:
        return
    declared = rep.spec.padding if rep.spec.padding is not None else ((0.0,) * 4 if rep.role == "master" else None)
    if declared is not None:
        off = [(k, pads[k], d) for k, d in zip(pads, declared) if abs(pads[k] - d) > 5 * tol]
        if off:
            source = "brand.json" if rep.spec.padding is not None else "the master default (tight to ink)"
            rep.add("C-1", False, "padding differs from " + source + ": " + ", ".join(
                f"{k} {fmt(v)} u (expected {fmt(d)})" for k, v, d in off), "padding contract")
    elif abs(pads["left"] - pads["right"]) > 0.01 * iw or abs(pads["top"] - pads["bottom"]) > 0.01 * ih:
        rep.add("C-1", False, f"asymmetric padding t/r/b/l {'/'.join(fmt(pads[k]) for k in pads)} u: "
                "centre the ink or declare the padding in brand.json", "asymmetric padding")


def check_strokes(rep, opts):
    stroked = [s for s in rep.doc.shapes if s.stroke]
    if not stroked or rep.role == "sheet":
        return
    if rep.role in DISTRIBUTION:
        for s in stroked:
            rep.add("C-2", False, f"{s.label} is stroked ({fmt(s.stroke_width)} u): vendors, vinyl and "
                    "embroidery need outlines", "stroked elements in a distribution file")
    else:
        rep.note(f"{len(stroked)} stroked element(s); expand them on the distribution copies")
    for s in stroked:
        if not is_conformal(s.ctm) and not s.non_scaling:
            rep.add("C-2", False, f"{s.label}: stroke under non-uniform scale or skew changes width with "
                    "direction", "strokes under non-uniform scale")
        if s.linejoin not in ("miter", "miter-clip", "arcs"):
            continue
        beveled = []
        for sp in s.subpaths:
            for node in sp.nodes():
                interior = 180 - node.turn
                if interior > 1e-6 and 1 / math.sin(math.radians(interior) / 2) > s.miterlimit:
                    beveled.append((interior, node.point))
        if beveled:
            angle, at = min(beveled, key=lambda b: b[0])
            rep.add("C-2", False, f"{s.label}: {len(beveled)} corner(s) exceed stroke-miterlimit {fmt(s.miterlimit)} "
                    f"and render bevelled (sharpest {angle:.0f} deg at {fmt_point(at)}); set stroke-linejoin "
                    "or raise the limit", "miter joins that fall back to bevel", at)


def check_transforms(rep, opts):
    doc, mark = rep.doc, rep.role in MARK_ROLES
    for label, m in doc.transforms:
        sx, sy, skew = scale_and_skew(m)
        if not is_conformal(m):
            rep.add("C-3", mark, f"{label}: non-uniform scale or skew (sx {fmt(sx)}, sy {fmt(sy)}, skew "
                    f"{skew:.1f} deg)", "non-uniform scale or skew")
        elif mark:
            rep.add("C-3", False, f"{label} carries transform; flatten it into the coordinates", "transforms to flatten")
    if mark and doc.max_depth > 2:
        rep.add("C-3", False, f"groups nest {doc.max_depth} deep (keep at most 2)", "deep nesting")
    for label in doc.empty_groups:
        rep.add("C-3", False, f"{label} draws nothing: delete it", "empty groups")
    for label, why in doc.hidden:
        rep.add("C-3", False, f"{label} is hidden ({why}): delete it", "hidden elements")


def check_precision_grid(rep, opts):
    doc = rep.doc
    if rep.role == "sheet" or doc.root is None:
        return
    too_precise, most = 0, 0
    for el in doc.root.iter():
        for attr in GEOMETRY_ATTRS:
            for token in NUMBER.findall(el.get(attr) or ""):
                mantissa = re.split(r"[eE]", token)[0]
                decimals = len(mantissa.split(".")[1]) if "." in mantissa else 0
                if decimals > opts.precision:
                    too_precise += 1
                    most = max(most, decimals)
    if too_precise:
        rep.add("C-4", False, f"{too_precise} number(s) carry more than {opts.precision} decimals (up to {most}); "
                f"round them", "numbers beyond --precision")
    if opts.grid:
        off = [p for s in doc.shapes for sp in s.subpaths for p in [sp.start] + [g.end for g in sp.segments]
               if any(abs(v / opts.grid - round(v / opts.grid)) * opts.grid > 1e-6 for v in (p.real, p.imag))]
        if off:
            rep.add("C-4", False, f"{len(off)} node(s) off the {fmt(opts.grid)} u grid, e.g. {fmt_point(off[0])}",
                    "nodes off the grid", off[0])
    if (opts.grid or rep.role == "icon") and doc.viewbox:
        check_pixel_edges(rep, opts)


def check_pixel_edges(rep, opts):
    """Axis-aligned edges that fall between pixels blur (Material's 'on pixel' rule)."""
    vx, vy, vw, vh = rep.doc.viewbox
    edges = set()
    for s in rep.doc.shapes:
        half = s.stroke_width / 2 if s.stroke else 0.0
        for seg in s.segments():
            if not isinstance(seg, Line):
                continue
            if abs(seg.start.real - seg.end.real) < 1e-9:
                edges.update(("x", seg.start.real + d) for d in ((-half, half) if half else (0,)))
            elif abs(seg.start.imag - seg.end.imag) < 1e-9:
                edges.update(("y", seg.start.imag + d) for d in ((-half, half) if half else (0,)))
    for size in opts.sizes:
        scale = size / vh
        blurred = []
        for axis, value in sorted(edges):
            px = (value - (vx if axis == "x" else vy)) * scale
            if abs(px - round(px)) > 0.25:
                blurred.append((axis, value, px))
        if blurred:
            axis, value, px = blurred[0]
            rep.add("C-4", False, f"{len(blurred)} axis-aligned edge(s) fall between pixels at {size} px, e.g. "
                    f"{axis}={fmt(value)} u -> {px:.2f} px", f"edges between pixels at {size} px")


def check_nodes(rep, opts):
    if rep.role == "sheet":
        return
    tiny = 0.001 * rep.doc.size_unit()
    for s in rep.doc.shapes:
        for sp in s.subpaths:
            for seg in sp.segments:
                if seg.is_degenerate():
                    rep.add("C-5", False, f"{s.label}: zero-length segment at {fmt_point(seg.start)}",
                            "duplicate points", seg.start)
                    continue
                if seg.length() < tiny:
                    rep.add("C-5", False, f"{s.label}: segment of {seg.length():.3f} u at {fmt_point(seg.start)} "
                            f"(under {fmt(tiny)} u)", "tiny segments", seg.start)
                if isinstance(seg, Cubic):
                    for handle, anchor in ((seg.c1, seg.start), (seg.c2, seg.end)):
                        if abs(handle - anchor) < 1e-9:
                            rep.add("C-5", False, f"{s.label}: zero-length handle at {fmt_point(anchor)}",
                                    "zero-length handles", anchor)
            for node in sp.nodes():
                if isinstance(node.incoming, Line) and isinstance(node.outgoing, Line) and node.turn < 0.01:
                    rep.add("C-5", False, f"{s.label}: redundant node on a straight run at {fmt_point(node.point)}",
                            "collinear nodes", node.point)
            if s.fill and not s.stroke and abs(signed_area(sp)) < tiny * tiny:
                rep.add("C-5", False, f"{s.label}: subpath at {fmt_point(sp.start)} encloses no area",
                        "degenerate subpaths", sp.start)


def corners(doc):
    """(interior angle, point) of every deliberate corner, sharpest first."""
    found = [(180 - node.turn, node.point) for s in doc.shapes for sp in s.subpaths
             for node in sp.nodes() if node.turn > KINK_RANGE[1]]
    return sorted(found, key=lambda c: c[0])


def check_smoothness(rep, opts):
    if rep.role == "sheet":
        return
    for s in rep.doc.shapes:
        for sp in s.subpaths:
            for node in sp.nodes():
                turn = node.turn
                if KINK_RANGE[0] < turn <= KINK_RANGE[1]:
                    rep.add("C-6", False, f"{s.label}: almost smooth node, {turn:.1f} deg kink at {fmt_point(node.point)}",
                            "almost smooth nodes", node.point)
                elif turn <= KINK_RANGE[0] and not isinstance(node.incoming, Line) and not isinstance(node.outgoing, Line):
                    k_in, k_out = abs(node.incoming.curvature(1.0)), abs(node.outgoing.curvature(0.0))
                    low, high = sorted((k_in, k_out))
                    if low > 1e-9 and high / low > 4:
                        rep.add("C-6", False, f"{s.label}: curvature jumps x{high / low:.1f} across the smooth node at "
                                f"{fmt_point(node.point)} (shoulder risk; heuristic)", "curvature jumps", node.point)
            for seg in sp.segments:
                if isinstance(seg, Arc) and seg.radius_scale > 1.001:
                    rx, ry = seg.radii()
                    rep.add("C-6", False, f"{s.label}: arc from {fmt_point(seg.start)} is too small for its chord; "
                            f"renderers scale it x{seg.radius_scale:.3f} to radius {fmt(rx)}"
                            + ("" if abs(rx - ry) < 1e-6 else f"/{fmt(ry)}"), "arcs scaled up", seg.start)
    rep.zoom_points.extend((p, f"corner {a:.0f} deg") for a, p in corners(rep.doc)[:3] if a < 89)


def check_open_paths(rep, opts):
    if rep.role == "sheet":
        return
    doc = rep.doc
    for s in doc.shapes:
        for sp in s.subpaths:
            if sp.closed or not sp.segments:
                continue
            gap = abs(sp.end - sp.start)
            if s.fill and gap > 1e-6:
                rep.add("C-7", True, f"{s.label}: filled subpath from {fmt_point(sp.start)} is open (ends "
                        f"{fmt(gap)} u away); close it with Z", "open filled subpaths", sp.start)
            elif s.fill:
                rep.add("C-7", False, f"{s.label}: subpath returns to {fmt_point(sp.start)} without Z", "closed without Z",
                        sp.start)
            elif s.stroke and not s.free:
                for end in loose_ends(doc, s, sp):
                    rep.add("C-7", False, f"{s.label}: loose end at {fmt_point(end)}; end it on other geometry or "
                            "add data-free", "loose ends", end)


def loose_ends(doc, shape, subpath):
    tol = max(shape.stroke_width / 2, 0.002 * doc.size_unit())
    ends = []
    for end, own in ((subpath.start, subpath.segments[0]), (subpath.end, subpath.segments[-1])):
        touching = False
        for other in doc.shapes:
            for sp in other.subpaths:
                for seg in sp.segments:
                    if seg is own:
                        continue
                    pts = [seg.start, seg.end] if isinstance(seg, Line) else seg.flatten(16)
                    if any(point_segment_distance(end, a, b) <= tol for a, b in zip(pts, pts[1:])):
                        touching = True
                        break
                if touching:
                    break
            if touching:
                break
        if not touching:
            ends.append(end)
    return ends


def point_segment_distance(p, a, b):
    ab = b - a
    if abs(ab) < 1e-12:
        return abs(p - a)
    t = max(0.0, min(1.0, ((p - a) * ab.conjugate()).real / abs(ab) ** 2))
    return abs(p - (a + ab * t))


def check_colours(rep, opts, manifest):
    doc, mark = rep.doc, rep.role in MARK_ROLES
    paints = Counter()
    for s in doc.shapes:
        if s.fill:
            paints[(s.fill, "fill")] += 1
        if s.stroke:
            paints[(s.stroke, "stroke")] += 1
    if paints:
        rep.note("paints: " + ", ".join(f"{p} x{n} ({kind})" for (p, kind), n in paints.most_common()))
    distinct = {p for p, _ in paints}
    rep.metrics["paints"] = sorted(distinct)
    if rep.role == "one-color" and len(distinct) > 1:
        rep.add("C-8", True, f"a one-color file must use exactly one paint; found {len(distinct)}: "
                + ", ".join(sorted(distinct)), "one-color with several paints")
    if manifest and manifest.palette:
        allowed = set(manifest.palette.values())
        for paint in sorted(distinct - allowed):
            hint = ""
            if paint.startswith("#"):
                role, hexv = min(manifest.palette.items(), key=lambda kv: sum((a - b) ** 2 for a, b in zip(rgb(kv[1]), rgb(paint))))
                hint = f" (closest: {role} {hexv})"
            rep.add("C-8", mark, f"{paint} is not in the brand palette{hint}", "colours outside the palette")
    for paint in sorted(p for p in distinct if not p.startswith("#") and not p.startswith("url(")):
        rep.add("C-8", mark, f"unrecognised paint {paint!r}", "unrecognised paints")
    if not mark:
        return
    for s in doc.shapes:
        if s.alpha < 0.999:
            rep.add("C-8", False, f"{s.label} has opacity {s.alpha:.2f}: print, vinyl and embroidery need solid ink",
                    "opacity below 1")
    for paint in sorted(p for p in distinct if p.startswith("url(")):
        rep.add("C-8", False, f"gradient or pattern paint {paint}: plan a solid fallback", "gradients and patterns")
    for item in doc.blend_modes:
        rep.add("C-8", False, f"{item}: blend modes do not survive print or most converters", "blend modes")
    for item in doc.filters:
        rep.add("C-8", False, f"{item}: filters do not survive print, vinyl or embroidery", "filters")


def ground_colours(role, manifest):
    """Paint that reads as ground (a fake counter) for this role."""
    palette = manifest.palette if manifest else {}
    if role == "negative":
        named = palette.get("ink")
        return lambda p: p == named or ((luminance(p) is not None) and luminance(p) <= 0.1)
    named = palette.get("paper")
    return lambda p: p == named or ((luminance(p) is not None) and luminance(p) >= 0.85)


def check_fake_counters(rep, opts, manifest):
    doc, role = rep.doc, rep.role
    if role not in MARK_ROLES:
        return
    strict = role in ("negative", "one-color")
    is_ground = ground_colours(role, manifest)
    backgrounds = background_shapes(doc)
    for i, top in enumerate(doc.shapes):
        if top in backgrounds:
            if role != "icon":
                rep.add("C-9", strict, f"{top.label} paints a full-canvas background ({top.fill}); the ground must "
                        "show through", "background rectangles")
            continue
        if not top.fill or not is_ground(top.fill):
            continue
        box = top.box()
        under = [s for s in doc.shapes[:i] if s.paint and s.paint != top.fill and boxes_overlap(box, s.box())]
        if under:
            rep.add("C-9", strict, f"{top.label} paints {top.fill} over {under[-1].label}: a fake counter; cut a hole "
                    "instead", "fake counters (ground-coloured shapes over ink)",
                    complex((box[0] + box[2]) / 2, (box[1] + box[3]) / 2))


def boxes_overlap(a, b):
    return a and b and min(a[2], b[2]) - max(a[0], b[0]) > 1e-9 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-9


def check_portability(rep, opts, manifest):
    doc, mark = rep.doc, rep.role in MARK_ROLES
    if doc.root is None:
        return
    text = doc.data.decode("utf-8", "replace")
    editors = set()
    for el in doc.root.iter():
        for name in [el.tag, *el.attrib]:
            ns = namespace(name)
            if ns and ns not in KNOWN_NAMESPACES:
                editors.add(EDITOR_NAMESPACES.get(ns, ns))
    for prefix, uri in re.findall(r"xmlns:([\w.-]+)\s*=\s*[\"']([^\"']+)", text):
        if uri not in KNOWN_NAMESPACES:
            editors.add(EDITOR_NAMESPACES.get(uri, prefix))
    if editors:
        rep.add("C-10", False, "editor namespaces or attributes: " + ", ".join(sorted(editors)), "editor namespaces")
    tags = Counter(local_name(el.tag) for el in doc.root.iter() if isinstance(el.tag, str))
    if tags["metadata"]:
        rep.add("C-10", False, "<metadata> block: delete it", "metadata")
    comments = sum(1 for el in doc.root.iter() if el.tag is ET.Comment)
    if comments:
        rep.add("C-10", False, f"{comments} comment(s): delete them from delivered files", "comments")
    for label in doc.images:
        rep.add("C-10", mark, f"{label} embeds or links a raster image", "raster images")
    for el in doc.root.iter():
        for key, value in el.attrib.items():
            if local_name(key) == "href" and not value.startswith("#"):
                kind = "data: URI" if value.startswith("data:") else "external link"
                rep.add("C-10", False, f"{doc.labels.get(el, '?')} has a {kind}", "data URIs and external links")
            elif re.search(r"url\(\s*['\"]?(?!#)", value):
                rep.add("C-10", False, f"{doc.labels.get(el, '?')}: url() points outside the file", "data URIs and external links")
    prefix = manifest.id_prefix if manifest else ""
    if doc.css.classes:
        clashing = sorted(c for c in doc.css.classes if not (prefix and c.startswith(prefix)))
        if clashing:
            rep.add("C-10", False, "<style> classes collide when two SVGs are inlined in one page: ."
                    + ", .".join(clashing), "unprefixed CSS classes")
    if doc.css.unsupported:
        rep.add("C-10", False, "CSS selectors not resolved by this checker: " + ", ".join(doc.css.unsupported[:5]),
                "unsupported CSS")
    if prefix:
        bad_ids = sorted(i for i in doc.ids if not i.startswith(prefix))
    else:
        bad_ids = sorted(i for i in doc.ids if GENERIC_ID.match(i))
    if bad_ids:
        why = f"do not start with {prefix!r}" if prefix else "are generic and collide when inlined"
        rep.add("C-10", False, f"ids {why}: " + ", ".join(bad_ids[:8]), "ids without a brand prefix")
    if doc.texts and rep.role == "sheet":
        rep.add("C-10", False, f"{len(doc.texts)} live text element(s): check the fonts where the sheet is "
                "viewed, or outline them", "live text in sheets")
    for label, content in doc.texts if rep.role != "sheet" else ():
        if opts.allow_text:
            rep.add("C-10", False, f"{label} is live text ({content[:30]!r}), allowed by --allow-text", "live text")
        else:
            rep.add("C-10", True, f"{label} is live text ({content[:30]!r}): convert it to outlines "
                    "(or pass --allow-text)", "live text in a mark file")
    if mark:
        for item in doc.uses_clip_or_mask:
            rep.add("C-10", False, f"{item}: resolve clipping and masks into outlines", "clip paths and masks")
    nodes = sum(len(sp.segments) + 1 for s in doc.shapes for sp in s.subpaths)
    rep.metrics.update(bytes=len(doc.data), nodes=nodes)
    rep.note(f"{len(doc.data)} bytes, {len(doc.shapes)} shape(s), {nodes} node(s)")
    if mark and (len(doc.data) > 30_000 or nodes > 500):
        rep.add("C-10", False, f"heavy for a mark: {len(doc.data)} bytes, {nodes} nodes (heuristic limits 30 KB, "
                "500 nodes)", "heavy files")


def check_safe_zones(rep, opts):
    doc = rep.doc
    if rep.role != "icon" or not doc.viewbox or not doc.shapes:
        return
    vx, vy, vw, vh = doc.viewbox
    ink = doc.ink_box()
    side = min(vw, vh)
    centre = complex(vx + vw / 2, vy + vh / 2)
    reach = max(farthest(s, centre) for s in doc.shapes)
    rep.note(f"farthest ink from the centre: {100 * reach / side:.1f}% of the canvas side")
    if not rep.spec.targets:
        rep.note("no icon targets declared in brand.json: platform safe zones not checked")
    for target in rep.spec.targets:
        if target == "material":
            if abs(vw - vh) > 1e-6:
                rep.note("material live area skipped: the canvas is not square")
                continue
            inset = vw * 2 / 24
            live = (vx + inset, vy + inset, vx + vw - inset, vy + vh - inset)
            if ink[0] < live[0] - 1e-6 or ink[1] < live[1] - 1e-6 or ink[2] > live[2] + 1e-6 or ink[3] > live[3] + 1e-6:
                rep.add("C-16", True, "ink leaves the Material live area (20/24 of the canvas)", "outside Material live area")
        elif target == "android":
            if reach > side * 33 / 108 + 1e-6:
                rep.add("C-16", True, f"ink reaches {108 * reach / side:.1f} dp from the centre; Android adaptive "
                        "icons only guarantee a 66 dp circle (33 dp radius) of 108", "outside Android 66/108 safe zone")
        elif target == "maskable":
            if reach > side * 0.4 + 1e-6:
                rep.add("C-16", True, f"ink reaches {100 * reach / side:.1f}% of the side from the centre; "
                        "maskable icons keep content in a 40% radius circle", "outside maskable 40% circle")
        else:
            rep.add("C-16", True, f"unknown icon target {target!r} (use material, android, maskable)", "unknown targets")


def farthest(shape, centre):
    pts = [p for seg in shape.segments() for p in ((seg.start, seg.end) if isinstance(seg, Line) else seg.flatten(32))]
    pts += [sp.start for sp in shape.subpaths]
    return max(abs(p - centre) for p in pts) + (shape.stroke_width / 2 if shape.stroke else 0.0)


# == variant family (C-11) ====================================================

def family_key(rep):
    if rep.spec.mark:
        return rep.spec.mark
    stem = rep.doc.path.stem.lower()
    for _, pattern in ROLE_SUFFIXES:
        stem = re.sub(rf"(^|[-_])({pattern})$", "", stem)
    return (str(rep.doc.path.parent.resolve()), stem)


def check_families(reports, opts):
    groups = {}
    for rep in reports:
        if rep.role in FAMILY_ROLES and rep.doc.viewbox and rep.doc.shapes:
            groups.setdefault(family_key(rep), []).append(rep)
    for key in [k for k in groups if isinstance(k, tuple) and k[1] == ""]:
        siblings = [k for k in groups if isinstance(k, tuple) and k[0] == key[0] and k[1]]
        if len(siblings) == 1:  # files named only by role (negative.svg) join the one mark in their folder
            groups[siblings[0]].extend(groups.pop(key))
    tol = 0.5 * 10 ** -opts.precision
    for members in groups.values():
        if len(members) < 2:
            continue
        by_name = {r.doc.path.name: r for r in members}
        originals = [r for r in members if r.spec.variant_of is None]
        reference = (next((by_name[r.spec.variant_of] for r in members if r.spec.variant_of in by_name), None)
                     or next((r for r in originals if r.role == "master"), None)
                     or next((r for r in originals if r.role == "positive"), None)
                     or (originals or members)[0])
        for rep in members:
            if rep is reference:
                continue
            declared = rep.spec.variant_of is not None
            master = by_name.get(rep.spec.variant_of, reference)
            ref_kinds, ref_points = geometry_signature(master.doc)
            kinds, points = geometry_signature(rep.doc)
            name = master.doc.path.name
            if rep.doc.viewbox != master.doc.viewbox:
                rep.add("C-11", False, f"viewBox {' '.join(fmt(v) for v in rep.doc.viewbox)} differs from {name}",
                        "viewBox differs within a family")
            if kinds != ref_kinds:
                rep.add("C-11", not declared, f"construction differs from {name} ({len(kinds)} vs {len(ref_kinds)} "
                        "segments)" + ("; declared optical variant: compare it visually" if declared else ""),
                        "geometry differs from the master")
                continue
            delta = max((abs(a - b) for a, b in zip(points, ref_points)), default=0.0)
            if delta <= tol:
                rep.note(f"geometry matches {name}")
            elif declared and rep.spec.max_delta is None:
                rep.add("C-11", False, f"declared optical variant of {name} moves nodes up to {fmt(delta)} u "
                        f"({rep.spec.reason or 'no reason given'}); add max_delta to bound it", "unbounded optical variants")
            elif declared and delta <= rep.spec.max_delta + tol:
                rep.note(f"declared optical variant of {name}: nodes move up to {fmt(delta)} u "
                         f"(max {fmt(rep.spec.max_delta)}; {rep.spec.reason or 'no reason given'})")
            else:
                limit = f" (declared max {fmt(rep.spec.max_delta)})" if declared and rep.spec.max_delta is not None else ""
                rep.add("C-11", True, f"nodes move up to {fmt(delta)} u from {name}{limit}",
                        "geometry differs from the master")


def geometry_signature(doc):
    """Segment kinds and points (relative to the viewBox origin) in drawing order."""
    origin = complex(doc.viewbox[0], doc.viewbox[1])
    kinds, points = [], []
    for s in doc.shapes:
        for sp in s.subpaths:
            kinds.append("M")
            points.append(sp.start - origin)
            for seg in sp.segments:
                kinds.append(seg.kind)
                if isinstance(seg, Arc):
                    points.extend((seg.end - origin, seg.centre - origin, complex(*seg.radii())))
                else:
                    points.extend(p - origin for p in seg.controls()[1:])
            kinds.append("Z" if sp.closed else "")
    return kinds, points


# == rendering (C-12 .. C-15) =================================================

CHROME_CANDIDATES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                     "/Applications/Chromium.app/Contents/MacOS/Chromium")
CHROME_NAMES = ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome")


def find_chrome():
    if "INKSET_CHROME" in os.environ:
        value = os.environ["INKSET_CHROME"]
        return value if value and Path(value).exists() else None
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    for name in CHROME_NAMES:
        if shutil.which(name):
            return shutil.which(name)
    return None


class Chrome:
    def __init__(self, binary):
        self.binary = binary

    def _run(self, *args, timeout=180):
        with tempfile.TemporaryDirectory(prefix="inkset-chrome-") as profile:
            command = [self.binary, "--headless=new", "--disable-gpu", "--no-first-run",
                       "--no-default-browser-check", "--hide-scrollbars", "--force-device-scale-factor=1",
                       f"--user-data-dir={profile}", "--virtual-time-budget=10000", *args]
            return subprocess.run(command, capture_output=True, timeout=timeout, check=False).stdout

    def dump_dom(self, page):
        return self._run("--dump-dom", page.resolve().as_uri()).decode("utf-8", "replace")

    def screenshot(self, page, png, width, height):
        self._run(f"--screenshot={png.resolve()}", f"--window-size={width},{height}", page.resolve().as_uri())
        return png.exists()


PROBE_PAGE = """<!doctype html><meta charset="utf-8"><body><pre id="out">pending</pre>
<script id="jobs" type="application/json">%s</script>
<script>
const out = document.getElementById('out');
const jobs = JSON.parse(document.getElementById('jobs').textContent);
function b64(bytes) {
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(s);
}
async function render(job) {
  const img = new Image();
  img.src = 'data:image/svg+xml;base64,' + job.svg;
  await img.decode();
  const canvas = document.createElement('canvas');
  canvas.width = job.w; canvas.height = job.h;
  const g = canvas.getContext('2d', {willReadFrequently: true});
  g.drawImage(img, 0, 0, job.w, job.h);
  let px = g.getImageData(0, 0, job.w, job.h).data;
  if (!job.rgba) { const a = new Uint8Array(job.w * job.h); for (let i = 0; i < a.length; i++) a[i] = px[i * 4 + 3]; px = a; }
  return {w: job.w, h: job.h, data: b64(px)};
}
(async () => {
  const res = {};
  for (const job of jobs) { try { res[job.id] = await render(job); } catch (e) { res[job.id] = {error: String(e)}; } }
  out.textContent = JSON.stringify(res);
})();
</script>"""


@dataclass
class Raster:
    w: int
    h: int
    alpha: bytes
    rgba: bytes | None = None

    def mask(self):
        """1 for ink (alpha >= 128), 0 for ground."""
        return self.alpha.translate(bytes(0 if a < 128 else 1 for a in range(256)))


def svg_variant(doc, width, height, css=None, viewbox=None, hide=(), translucent=()):
    """Base64 SVG of doc at width x height px. hide / translucent hold id()s of elements to make
    invisible or 50% opaque; css is injected as a <style>; viewbox replaces the viewBox."""
    root = copy.deepcopy(doc.root)
    for original, clone in zip(doc.root.iter(), root.iter()):
        if id(original) in translucent:
            clone.set("style", (clone.get("style") or "") + ";opacity:1;fill-opacity:.5;stroke-opacity:.5")
        elif id(original) in hide:
            clone.set("style", (clone.get("style") or "") + ";visibility:hidden")
    root.set("width", str(width))
    root.set("height", str(height))
    if viewbox:
        root.set("viewBox", " ".join(repr(float(v)) for v in viewbox))
    if css:
        style = ET.Element(SVG + "style")
        style.text = css
        root.insert(0, style)
    return base64.b64encode(ET.tostring(root, encoding="unicode").encode()).decode()


def rasterize(chrome, jobs, workdir):
    """Render jobs [{id, svg, w, h, rgba}] in one Chrome run. Returns {id: Raster or error string}."""
    page = Path(workdir) / "probe.html"
    page.write_text(PROBE_PAGE % json.dumps(jobs).replace("</", "<\\/"), encoding="utf-8")
    dom = chrome.dump_dom(page)
    match = re.search(r'<pre id="out">(.*?)</pre>', dom, re.S)
    if not match or match.group(1).strip() == "pending":
        return {job["id"]: "Chrome returned no result" for job in jobs}
    results = {}
    for key, value in json.loads(html.unescape(match.group(1))).items():
        if "error" in value:
            results[key] = value["error"]
            continue
        data = base64.b64decode(value["data"])
        rgba = data if len(data) == 4 * value["w"] * value["h"] else None
        results[key] = Raster(value["w"], value["h"], rgba[3::4] if rgba else data, rgba)
    return results


def size_dims(doc, height):
    vw, vh = doc.viewbox[2], doc.viewbox[3]
    return max(1, round(height * vw / vh)), height


def reference_dims(doc):
    vw, vh = doc.viewbox[2], doc.viewbox[3]
    scale = REFERENCE_PX / max(vw, vh)
    return max(1, round(vw * scale)), max(1, round(vh * scale))


def probe_jobs(index, rep, opts):
    """Render jobs for one file: every size, a reference, both fill rules and one per shared colour.
    Background shapes (reported by C-9) are hidden so they do not count as ink."""
    doc = rep.doc
    ground = {id(s.element) for s in background_shapes(doc)}
    shapes = [s for s in doc.shapes if id(s.element) not in ground]
    jobs = []
    for size in opts.sizes:
        w, h = size_dims(doc, size)
        jobs.append({"id": f"{index}:s{size}", "svg": svg_variant(doc, w, h, hide=ground), "w": w, "h": h, "rgba": True})
    rw, rh = reference_dims(doc)
    jobs.append({"id": f"{index}:ref", "svg": svg_variant(doc, rw, rh, hide=ground), "w": rw, "h": rh, "rgba": False})
    for rule in ("evenodd", "nonzero"):
        css = f"*{{fill-rule:{rule}!important;clip-rule:{rule}!important}}"
        jobs.append({"id": f"{index}:{rule}", "svg": svg_variant(doc, rw, rh, css, hide=ground),
                     "w": rw, "h": rh, "rgba": False})
    drawable = {id(el) for el in doc.root.iter() if local_name(el.tag) in SHAPE_TAGS | {"text", "image"}}
    shared = [p for p, n in Counter(s.paint for s in shapes if s.paint).items() if n > 1]
    for k, paint in enumerate(shared):
        keep = {id(s.element) for s in shapes if s.paint == paint}
        jobs.append({"id": f"{index}:over{k}", "svg": svg_variant(doc, rw, rh, hide=drawable - keep, translucent=keep),
                     "w": rw, "h": rh, "rgba": False, "paint": paint})
    if ground:
        rep.note("pixel probe hides the background shape(s) reported by C-9")
    return jobs


def enclosed_counters(mask, w, h, min_area):
    """Areas of ground components that do not touch the border (counters)."""
    seen = bytearray(w * h)
    def flood(start):
        queue, area = deque([start]), 0
        seen[start] = 1
        while queue:
            i = queue.popleft()
            area += 1
            x = i % w
            for j in (i - w, i + w, i - 1 if x else -1, i + 1 if x < w - 1 else -1):
                if 0 <= j < w * h and not seen[j] and not mask[j]:
                    seen[j] = 1
                    queue.append(j)
        return area
    for x in range(w):
        for i in (x, (h - 1) * w + x):
            if not mask[i] and not seen[i]:
                flood(i)
    for y in range(h):
        for i in (y * w, y * w + w - 1):
            if not mask[i] and not seen[i]:
                flood(i)
    areas = []
    for i in range(w * h):
        if not mask[i] and not seen[i]:
            area = flood(i)
            if area >= min_area:
                areas.append(area)
    return areas


_DIRECTIONS = ((1, 0), (0, 1), (1, 1), (-1, 1))


def _lines(w, h, dx, dy):
    """(start index, stride, length) of every scan line in direction (dx, dy)."""
    if (dx, dy) == (1, 0):
        return [(y * w, 1, w) for y in range(h)]
    if (dx, dy) == (0, 1):
        return [(x, w, h) for x in range(w)]
    if (dx, dy) == (1, 1):
        return [(x, w + 1, min(w - x, h)) for x in range(w)] + [(y * w, w + 1, min(w, h - y)) for y in range(1, h)]
    return [(x, w - 1, min(x + 1, h)) for x in range(w)] + [(y * w + w - 1, w - 1, min(w, h - y)) for y in range(1, h)]


def thin_runs(mask, w, h, value, limit=3):
    """Narrowest symmetric runs of `value` pixels, as [(width px, x, y)], narrowest first.

    A run is a stretch of `value` bounded on both ends by the other value along a row,
    column or diagonal. It counts as a width only when the parallel runs a quarter-width
    away on either side match each other: true for channels, necks and round counters,
    false at the apex of a curve or the tapering tip of a spike. Diagonal runs overestimate
    widths by up to 8%. Heuristic.
    """
    if w < 3 or h < 3:
        return []
    pattern = re.compile(re.escape(bytes([value])) + b"+")
    candidates, lengths = [], []
    for d, (dx, dy) in enumerate(_DIRECTIONS):
        step = math.hypot(dx, dy)
        runlen = array("f", bytes(4 * w * h))
        for start, stride, n in _lines(w, h, dx, dy):
            line = mask[start:start + stride * (n - 1) + 1:stride]
            for m in pattern.finditer(line):
                if m.start() == 0 or m.end() == n:
                    continue
                count = m.end() - m.start()
                width = count * step
                runlen[start + m.start() * stride:start + m.end() * stride:stride] = array("f", [width]) * count
                candidates.append((width, start + ((m.start() + m.end() - 1) // 2) * stride, d))
        lengths.append(runlen)
    candidates.sort()
    found = []
    spacing = max(w, h) / 20
    for width, centre, d in candidates:
        dx, dy = _DIRECTIONS[d]
        k = max(1, round(max(2.0, width / 4) / math.hypot(dx, dy)))
        x, y = centre % w, centre // w
        sides = []
        for sign in (1, -1):
            nx, ny = x - sign * k * dy, y + sign * k * dx       # step along the perpendicular
            sides.append(lengths[d][ny * w + nx] if 0 <= nx < w and 0 <= ny < h else 0.0)
        if min(sides) <= 0 or abs(sides[0] - sides[1]) > max(1.5, 0.1 * width):
            continue
        if all(math.hypot(x - fx, y - fy) > spacing for _, fx, fy in found):
            found.append((width, x, y))
            if len(found) >= limit:
                break
    return found


def check_render(rep, opts, rasters, index, jobs, ink_hex):
    """C-12 pixel probe, C-13 fill rule, C-14 overlaps for one file."""
    doc = rep.doc
    vx, vy, vw, vh = doc.viewbox
    missing = [j["id"] for j in jobs if not isinstance(rasters.get(j["id"]), Raster)]
    if missing:
        rep.add("C-12", False, f"render failed for {len(missing)} job(s): {rasters.get(missing[0])}", "render failures")
        return
    ref = rasters[f"{index}:ref"]
    ref_mask = ref.mask()
    unit_px = ref.h / vh                                # reference px per viewBox unit
    to_units = lambda x, y: complex(vx + (x + 0.5) / unit_px, vy + (y + 0.5) / unit_px)
    # a reference counter must cover at least half a pixel at the largest size: smaller specks are raster noise
    ref_counters = enclosed_counters(ref_mask, ref.w, ref.h, min_area=max(4, 0.5 * (ref.h / max(opts.sizes)) ** 2))
    thin_ink = thin_runs(ref_mask, ref.w, ref.h, 1)
    thin_gap = thin_runs(ref_mask, ref.w, ref.h, 0)
    rendered = alpha_box(ref.alpha, ref.w, ref.h)
    geometric = doc.ink_box()
    if rendered and geometric and not doc.texts:
        box_u = (vx + rendered[0] / unit_px, vy + rendered[1] / unit_px, vx + rendered[2] / unit_px, vy + rendered[3] / unit_px)
        clip = (max(geometric[0], vx), max(geometric[1], vy), min(geometric[2], vx + vw), min(geometric[3], vy + vh))
        drift = max(abs(a - b) for a, b in zip(box_u, clip))
        if drift > 1.5 / unit_px:
            rep.add("C-12", False, f"rendered ink box differs from the geometry by {fmt(drift)} u (strokes, markers, "
                    "filters or clipping): trust the render", "rendered box differs from geometry")
    min_size = rep.spec.min_size or min(opts.sizes)
    table = []
    for size in opts.sizes:
        r = rasters[f"{index}:s{size}"]
        mask = r.mask()
        counters = enclosed_counters(mask, r.w, r.h, min_area=2)
        coverage = sum(r.alpha) / 255 / (r.w * r.h)
        closed = len(ref_counters) - len(counters)
        if closed > 0:
            rep.add("C-12", size >= min_size, f"{closed} of {len(ref_counters)} counter(s) close at {size} px"
                    + ("" if size >= min_size else f" (below min_size {min_size})"), f"counters closed at {size} px")
        scale = size / ref.h
        ink_px = thin_ink[0][0] * scale if thin_ink else None
        gap_px = thin_gap[0][0] * scale if thin_gap else None
        for name, value, runs in (("strokes", ink_px, thin_ink), ("gaps", gap_px, thin_gap)):
            if value is not None and value < 1:
                at = to_units(runs[0][1], runs[0][2])
                rep.add("C-12", False, f"narrowest {name[:-1]} is {value:.2f} px at {size} px (at {fmt_point(at)}; "
                        "heuristic)", f"{name} under 1 px at {size} px", at)
        table.append(f"{size} px: ink {coverage:.0%}, counters {len(counters)}/{len(ref_counters)}, thinnest ink "
                     f"{'-' if ink_px is None else f'{ink_px:.2f}'} px, narrowest gap {'-' if gap_px is None else f'{gap_px:.2f}'} px")
    rep.note("pixel probe (reference %dx%d px): " % (ref.w, ref.h) + "; ".join(table))
    rep.metrics["render"] = {"counters_reference": len(ref_counters), "sizes": table}
    largest = rasters[f"{index}:s{max(opts.sizes)}"]
    visible = visible_ink(largest, ink_hex)
    rep.note("visible ink by background at %d px: " % max(opts.sizes)
             + ", ".join(f"{name} {share:.0%}" for name, share in visible.items()))
    target = "black" if rep.role == "negative" else "white"
    if rep.role in MARK_ROLES and visible.get(target, 1) < 0.5:
        rep.add("C-12", False, f"only {visible[target]:.0%} of the ink is visible on {target}, the ground this role "
                "is drawn for", "ink invisible on its ground")
    for width, x, y in sorted(thin_ink + thin_gap)[:3]:
        rep.zoom_points.append((to_units(x, y), f"{width / ref.h * min(opts.sizes):.2f} px at {min(opts.sizes)} px"))

    even, nonzero = rasters[f"{index}:evenodd"], rasters[f"{index}:nonzero"]
    diff = [i for i in range(len(even.alpha)) if abs(even.alpha[i] - nonzero.alpha[i]) > 127]
    if len(diff) >= 4:
        at = to_units(diff[len(diff) // 2] % ref.w, diff[len(diff) // 2] // ref.w)
        rep.add("C-13", False, f"{len(diff)} reference px change between nonzero and evenodd (around {fmt_point(at)}): "
                "holes depend on winding or subpaths overlap", "holes that depend on the fill rule", at)
    for job in jobs:
        if "paint" not in job:
            continue
        over = [i for i, a in enumerate(rasters[job["id"]].alpha) if a > 160]
        if len(over) >= 4:
            at = to_units(over[len(over) // 2] % ref.w, over[len(over) // 2] // ref.w)
            rep.add("C-14", False, f"shapes in {job['paint']} overlap over {len(over)} reference px (around "
                    f"{fmt_point(at)}): union them", "overlapping shapes of one colour", at)


def alpha_box(alpha, w, h):
    xs, ys = [], []
    for y in range(h):
        row = alpha[y * w:(y + 1) * w]
        if any(row):
            ys.append(y)
            nz = [x for x, a in enumerate(row) if a]
            xs.extend((nz[0], nz[-1] + 1))
    return (min(xs), ys[0], max(xs), ys[-1] + 1) if ys else None


def visible_ink(raster, ink_hex):
    """Share of ink pixels that differ clearly from each background colour."""
    out = {}
    pixels = [(raster.rgba[i:i + 3], raster.rgba[i + 3] / 255) for i in range(0, len(raster.rgba), 4)
              if raster.rgba[i + 3] >= 128]
    for name, hexv in BACKGROUNDS:
        bg = rgb(hexv or ink_hex)
        visible = sum(1 for colour, a in pixels
                      if max(abs(a * c + (1 - a) * b - b) for c, b in zip(colour, bg)) > 40)
        out[name] = visible / len(pixels) if pixels else 0.0
    return out


SHEET_SCRIPT = """<script id="imgs" type="application/json">%s</script>
<script>
const imgs = JSON.parse(document.getElementById('imgs').textContent);
const cache = {};
async function load(i) {
  if (!cache[i]) { const im = new Image(); im.src = 'data:image/svg+xml;base64,' + imgs[i]; await im.decode(); cache[i] = im; }
  return cache[i];
}
(async () => {
  for (const c of document.querySelectorAll('canvas[data-img]')) {
    const im = await load(+c.dataset.img);
    const w = +c.dataset.w, h = +c.dataset.h, mag = +c.dataset.mag;
    const src = document.createElement('canvas'); src.width = w; src.height = h;
    src.getContext('2d').drawImage(im, 0, 0, w, h);
    const [sx, sy, sw, sh] = c.dataset.crop ? c.dataset.crop.split(',').map(Number) : [0, 0, w, h];
    c.width = sw * mag; c.height = sh * mag;
    const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
    g.drawImage(src, sx, sy, sw, sh, 0, 0, sw * mag, sh * mag);
  }
})();
</script>"""


class SheetLayout:
    """Absolutely positioned HTML so the page size, and so the screenshot, is known in advance."""

    PAD, MAG, CAPTION, ZOOM = 16, 4, 18, 160

    def __init__(self):
        self.parts, self.images, self.height, self.width = [], [], 0, 0

    def image(self, svg_b64):
        self.images.append(svg_b64)
        return len(self.images) - 1

    def text(self, x, y, content, bold=False, colour="#222"):
        weight = "font-weight:600;" if bold else ""
        self.parts.append(f'<div style="position:absolute;left:{x}px;top:{y}px;{weight}color:{colour};'
                          f'white-space:nowrap">{html.escape(content)}</div>')

    def box(self, x, y, w, h, colour):
        self.parts.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
                          f'background:{colour}"></div>')

    def canvas(self, x, y, img, w, h, mag, crop=None):
        crop_attr = f' data-crop="{",".join(str(v) for v in crop)}"' if crop else ""
        self.parts.append(f'<canvas style="position:absolute;left:{x}px;top:{y}px" data-img="{img}" '
                          f'data-w="{w}" data-h="{h}" data-mag="{mag}"{crop_attr}></canvas>')

    def html(self):
        body = "\n".join(self.parts)
        return (f'<!doctype html><meta charset="utf-8"><body style="margin:0;width:{self.width}px;'
                f'height:{self.height}px;background:#fff;font:12px Helvetica,Arial,sans-serif;position:relative">'
                f"{body}{SHEET_SCRIPT % json.dumps(self.images)}</body>")


def build_sheet(rep, opts, ink_hex, micro):
    """C-15: sizes x backgrounds (actual size and x4 pixel view), then zoom crops at the smallest size."""
    L = SheetLayout()
    doc = rep.doc
    pad, mag = L.PAD, L.MAG
    sizes = sorted(opts.sizes)
    rows = [(doc, s, f"{s} px") for s in sizes] + [(micro, s, f"micro {s} px") for s in sizes if micro]
    wmax = max(size_dims(d, s)[0] for d, s, _ in rows)
    col_w = wmax * (1 + mag) + 3 * pad
    label_w = 88
    L.width = max(label_w + len(BACKGROUNDS) * col_w + pad, 3 * (2 * L.ZOOM + 3 * pad) + pad)
    L.text(pad, 12, f"{doc.path.name} - role {rep.role} - contact sheet (C-15)", bold=True)
    L.text(pad, 30, "Each cell: actual size, then x4 pixel view. Read every cell.", colour="#555")
    y = 56
    for i, (name, hexv) in enumerate(BACKGROUNDS):
        L.text(label_w + i * col_w + pad, y, f"{name} {hexv or ink_hex}")
    y += 22
    for d, size, caption in rows:
        w, h = size_dims(d, size)
        img = L.image(svg_variant(d, w, h))
        row_h = h * mag + 2 * pad
        L.text(pad, y + pad, caption)
        for i, (_, hexv) in enumerate(BACKGROUNDS):
            x0 = label_w + i * col_w
            L.box(x0, y, col_w, row_h, hexv or ink_hex)
            L.canvas(x0 + pad, y + pad, img, w, h, 1)
            L.canvas(x0 + 2 * pad + w, y + pad, img, w, h, mag)
        y += row_h + 4
    points = zoom_points(rep, opts)
    if points:
        size = sizes[0]
        w, h = size_dims(doc, size)
        img = L.image(svg_variant(doc, w, h))
        y += pad
        crop = min(10, w, h)
        zoom_mag = L.ZOOM // crop
        L.text(pad, y, f"Zoom: {crop} x {crop} px windows at {size} px, pixels (x{zoom_mag}) beside the vector outline",
               bold=True)
        y += 24
        block_w = 2 * L.ZOOM + 3 * pad
        per_row = max(1, (L.width - pad) // block_w)
        unit = doc.viewbox[3] / size                      # viewBox units per pixel at this size
        for n, (point, caption) in enumerate(points):
            bx = pad + (n % per_row) * block_w
            by = y + (n // per_row) * (L.ZOOM + L.CAPTION + 2 * pad)
            sx = int(max(0, min(w - crop, round((point.real - doc.viewbox[0]) / unit - crop / 2))))
            sy = int(max(0, min(h - crop, round((point.imag - doc.viewbox[1]) / unit - crop / 2))))
            window = (doc.viewbox[0] + sx * unit, doc.viewbox[1] + sy * unit, crop * unit, crop * unit)
            L.box(bx, by, block_w - pad, L.ZOOM + L.CAPTION + pad, "#F2F2F2")
            L.canvas(bx + pad // 2, by + pad // 2, img, w, h, zoom_mag, (sx, sy, crop, crop))
            vimg = L.image(svg_variant(doc, crop * zoom_mag, crop * zoom_mag, viewbox=window))
            L.canvas(bx + L.ZOOM + pad, by + pad // 2, vimg, crop * zoom_mag, crop * zoom_mag, 1)
            L.text(bx + pad // 2, by + L.ZOOM + pad // 2 + 2, f"{caption} at {fmt_point(point)}")
        y += ((len(points) - 1) // per_row + 1) * (L.ZOOM + L.CAPTION + 2 * pad)
    L.height = y + pad
    return L


def zoom_points(rep, opts):
    if not opts.zoom:
        return []
    if opts.zoom != "auto":
        x, y, w, h = (float(v) for v in opts.zoom.split(","))
        return [(complex(x + w / 2, y + h / 2), "requested window")]
    spacing = 5 * rep.doc.viewbox[3] / min(opts.sizes)   # half a 10 px crop at the smallest size
    distinct = []
    for point, caption in rep.zoom_points:
        if all(abs(point - other) >= spacing for other, _ in distinct):
            distinct.append((point, caption))
    return distinct[:6]


def sheet_path(opts, rep, count):
    if count == 1:
        return opts.sheet
    return opts.sheet.with_name(f"{opts.sheet.stem}-{rep.doc.path.stem}{opts.sheet.suffix or '.png'}")


def micro_variant(rep, docs_by_path):
    candidates = []
    if rep.spec.micro:
        candidates.append(rep.doc.path.parent / rep.spec.micro)
    candidates.append(rep.doc.path.with_name(f"{rep.doc.path.stem}-micro.svg"))
    for path in candidates:
        resolved = path.resolve()
        if resolved in docs_by_path:
            return docs_by_path[resolved]
        if path.exists():
            doc = Document(path)
            if doc.root is not None and doc.viewbox:
                return doc
    return None


def run_render(reports, opts, manifest, chrome, run_warnings):
    """Probe every renderable file in one Chrome run, then write contact sheets."""
    targets = [(i, rep) for i, rep in enumerate(reports)
               if rep.role != "sheet" and rep.doc.viewbox and rep.doc.root is not None and rep.doc.shapes]
    ink_hex = run_ink(reports, manifest)
    with tempfile.TemporaryDirectory(prefix="inkset-probe-") as workdir:
        jobs = {i: probe_jobs(i, rep, opts) for i, rep in targets}
        try:
            rasters = rasterize(chrome, [j for js in jobs.values() for j in js], workdir) if jobs else {}
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as error:
            run_warnings.append(f"render checks skipped: Chrome failed ({error})")
            return []
        for i, rep in targets:
            check_render(rep, opts, rasters, i, jobs[i], ink_hex)
        sheets = []
        if opts.sheet:
            docs_by_path = {rep.doc.path.resolve(): rep.doc for rep in reports}
            for _, rep in targets:
                out = sheet_path(opts, rep, len(targets))
                out.parent.mkdir(parents=True, exist_ok=True)
                layout = build_sheet(rep, opts, ink_hex, micro_variant(rep, docs_by_path))
                page = Path(workdir) / f"sheet-{len(sheets)}.html"
                page.write_text(layout.html(), encoding="utf-8")
                if chrome.screenshot(page, out, layout.width, layout.height):
                    rep.note(f"contact sheet written: {out} ({layout.width}x{layout.height} px); open it and read every cell")
                    rep.metrics["sheet"] = str(out)
                    sheets.append(str(out))
                else:
                    rep.add("C-15", False, f"Chrome did not write {out}", "contact sheet failures")
        return sheets


def run_ink(reports, manifest):
    if manifest and manifest.palette.get("ink"):
        return manifest.palette["ink"]
    for rep in reports:
        if rep.role in ("master", "positive", "one-color", "icon"):
            paints = Counter(s.paint for s in rep.doc.shapes if s.paint and s.paint.startswith("#"))
            if paints:
                return paints.most_common(1)[0][0]
    return "#333333"


# == running and printing =====================================================

GEOMETRY_CHECKS = (check_viewbox_ink, check_strokes, check_transforms, check_precision_grid,
                   check_nodes, check_smoothness, check_open_paths, check_safe_zones)
MANIFEST_CHECKS = (check_colours, check_fake_counters, check_portability)


def check_files(paths, opts, role=None, manifest=None):
    """Run every check. Returns (reports, run_warnings, render_status, sheets)."""
    reports = []
    for path in paths:
        doc = Document(path)
        spec = manifest.spec_for(path) if manifest else FileSpec()
        if role:
            chosen, source = role, "--role"
        elif spec.role:
            chosen, source = spec.role, "brand.json"
        elif doc.root is not None:
            chosen, source = infer_role(doc)
        else:
            chosen, source = "master", "default"
        rep = FileReport(doc, chosen, source, spec)
        check_structure(rep, opts)
        if doc.root is not None:
            for check in GEOMETRY_CHECKS:
                check(rep, opts)
            for check in MANIFEST_CHECKS:
                check(rep, opts, manifest)
        reports.append(rep)
    check_families(reports, opts)
    run_warnings, sheets = [], []
    if not opts.render:
        status = "off (use --render)"
    else:
        binary = find_chrome()
        if not binary:
            status = "skipped: no Chrome or Chromium found"
            run_warnings.append("render checks C-12..C-15 skipped: no Chrome or Chromium found "
                                "(set INKSET_CHROME or install Chrome)")
        else:
            status = f"Chrome at {binary}"
            sheets = run_render(reports, opts, manifest, Chrome(binary), run_warnings)
    return reports, run_warnings, status, sheets


def summary_rows(reports):
    rows = {}
    for rep in reports:
        for f in rep.findings:
            entry = rows.setdefault(f.check, {"errors": 0, "warnings": 0, "labels": Counter()})
            entry["errors" if f.severity == "error" else "warnings"] += 1
            entry["labels"][f.label] += 1
    return rows


def print_report(reports, run_warnings, status, opts):
    rows = summary_rows(reports)
    errors = sum(r["errors"] for r in rows.values())
    warnings = sum(r["warnings"] for r in rows.values())
    roles = Counter(rep.role for rep in reports)
    print(f"check_svg: {len(reports)} file(s) ({', '.join(f'{n} {r}' for r, n in roles.items())}), "
          f"{errors} error(s), {warnings} warning(s); render: {status}")
    for warning in run_warnings:
        print(f"WARNING: {warning}")
    print("\nSummary")
    for check_id, check in CHECKS.items():
        caveat = f" [{check.caveat}]" if check.caveat else ""
        if check_id in RENDER_CHECKS and not opts.render:
            print(f"  {check_id:<5} {check.title}: skipped (use --render){caveat}")
            continue
        if check_id == "C-15" and not opts.sheet:
            print(f"  {check_id:<5} {check.title}: not requested (use --sheet OUT.png)")
            continue
        row = rows.get(check_id)
        if not row:
            print(f"  {check_id:<5} {check.title}: 0{caveat}")
            continue
        counts = ", ".join(f"{n} {k[:-1] if n == 1 else k}" for k, n in (("errors", row["errors"]),
                                                                         ("warnings", row["warnings"])) if n)
        print(f"  {check_id:<5} {check.title}: {counts}{caveat}")
        for label, n in row["labels"].most_common():
            print(f"          {label}: {n}")
    print("\nDetails")
    for rep in reports:
        print(f"{rep.doc.path}  [role {rep.role}, {rep.role_source}]")
        for note in rep.notes:
            print(f"  - {note}")
        shown = Counter()
        for f in sorted(rep.findings, key=lambda f: (f.severity != "error", list(CHECKS).index(f.check))):
            shown[(f.check, f.label)] += 1
            if shown[(f.check, f.label)] > 5:
                continue
            print(f"  {f.severity.upper()}: {f.check} {f.message}")
        for (check_id, label), n in shown.items():
            if n > 5:
                print(f"  ... {n - 5} more '{label}' ({check_id})")
    if rows:
        print("\nHow to fix")
        for check_id in CHECKS:
            if check_id in rows:
                print(f"  {check_id:<5} {CHECKS[check_id].fix}")


def json_report(reports, run_warnings, status, sheets):
    rows = summary_rows(reports)
    return {
        "errors": sum(r["errors"] for r in rows.values()),
        "warnings": sum(r["warnings"] for r in rows.values()),
        "render": status,
        "run_warnings": run_warnings,
        "sheets": sheets,
        "summary": [{"check": c, "title": CHECKS[c].title, "errors": r["errors"], "warnings": r["warnings"],
                     "labels": dict(r["labels"])} for c, r in rows.items()],
        "files": [{
            "file": str(rep.doc.path), "role": rep.role, "role_source": rep.role_source,
            "notes": rep.notes, "metrics": rep.metrics,
            "findings": [{"check": f.check, "severity": f.severity, "label": f.label, "message": f.message,
                          "at": None if f.at is None else [round(f.at.real, 4), round(f.at.imag, 4)]}
                         for f in rep.findings],
        } for rep in reports],
    }


def parse_args(argv):
    epilog = "Checks and fixes:\n" + "\n".join(
        f"  {cid:<5} {c.title}{f' [{c.caveat}]' if c.caveat else ''}\n        fix: {c.fix}" for cid, c in CHECKS.items())
    parser = argparse.ArgumentParser(
        prog="check_svg.py", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=epilog,
        description="Check SVG logo files: structure, geometry, colour and portability; with --render, "
                    "pixels in headless Chrome. Exit 1 on errors. Roles, the brand.json schema and the "
                    "Chrome recipes are documented at the top of this script.")
    parser.add_argument("files", nargs="+", type=Path, metavar="FILE")
    parser.add_argument("--role", choices=ROLES, help="role for every FILE (default: brand.json, then file name)")
    parser.add_argument("--sizes", default="16,24,32,48", help="rendered heights in px (default 16,24,32,48)")
    parser.add_argument("--grid", type=float, help="icon grid in viewBox units: nodes must land on it")
    parser.add_argument("--precision", type=int, default=2, help="maximum decimals per coordinate (default 2)")
    parser.add_argument("--manifest", type=Path, metavar="brand.json", help="palette, roles, variants, min sizes")
    parser.add_argument("--render", action="store_true", help="run the Chrome probes C-12..C-14")
    parser.add_argument("--sheet", type=Path, metavar="OUT.png", help="write a contact sheet PNG (implies --render)")
    parser.add_argument("--zoom", metavar="auto|x,y,w,h",
                        help="add zoom crops to the sheet: auto = narrowest gaps/strokes and sharpest acute corners")
    parser.add_argument("--allow-text", action="store_true", help="live <text> in mark files is a warning, not an error")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    try:
        args.sizes = sorted({int(v) for v in args.sizes.split(",") if v.strip()})
        if not args.sizes or min(args.sizes) < 1:
            raise ValueError
    except ValueError:
        parser.error("--sizes takes positive integers, e.g. 16,24,32,48")
    if args.zoom and not args.sheet:
        parser.error("--zoom adds crops to the contact sheet: pass --sheet OUT.png too")
    if args.zoom and args.zoom != "auto" and len(NUMBER.findall(args.zoom)) != 4:
        parser.error("--zoom takes 'auto' or x,y,w,h in viewBox units")
    if args.grid is not None and args.grid <= 0:
        parser.error("--grid must be positive")
    for file in args.files:
        if not file.is_file():
            parser.error(f"no such file: {file}")
    return args


def main(argv=None):
    args = parse_args(argv)
    manifest = None
    if args.manifest:
        try:
            manifest = load_manifest(args.manifest)
        except (OSError, ValueError) as error:
            print(f"ERROR: cannot read {args.manifest}: {error}", file=sys.stderr)
            return 1
    opts = Options(sizes=args.sizes, grid=args.grid, precision=args.precision, allow_text=args.allow_text,
                   render=args.render or bool(args.sheet), sheet=args.sheet, zoom=args.zoom)
    reports, run_warnings, status, sheets = check_files(args.files, opts, args.role, manifest)
    if args.json:
        print(json.dumps(json_report(reports, run_warnings, status, sheets), indent=2))
    else:
        print_report(reports, run_warnings, status, opts)
    return 1 if any(rep.errors for rep in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
