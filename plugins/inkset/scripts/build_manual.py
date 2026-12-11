"""Build a print-ready identity manual (HTML + PDF) from Markdown.

    python3 build_manual.py manual.md [--brand brand.json] [--out DIR]
                            [--size a4|letter] [--theme theme.css] [--fonts DIR]
                            [--instance 'Family:wght=600'] [--continuous]
                            [--cover dark|light|none] [--no-pdf]

Standard library plus headless Chrome or Chromium. The Markdown converter below
covers what manuals use: headings, paragraphs, bold, italic, code, links, images
(SVG stays vector), pipe tables, lists, blockquotes, rules and fenced code.

Layout: a cover built from the H1 and the first paragraph ("Intended use"), a
contents page with real page numbers (two passes: print, read the page of each
chapter from the PDF, print again), one chapter per H2 with a running head that
names it, "n / N" folios, figures and table rows that do not split.

Colours and families come from brand.json (palette roles, type roles) when it
is given. Fonts are only embedded if Chrome can find them: install them, list them
under "files" in the brand.json type role, or pass --fonts DIR. Variable fonts are
cut into static instances with fontTools when it is importable (Chrome would print
them as Type 3 drawings); otherwise the script prints the fonttools command. It
reports any brand family that did not reach the PDF. Verify with check_pdf.py.
"""
import argparse
from datetime import date
import html
import json
import os
from pathlib import Path
import re
import shutil
import string
import struct
import subprocess
import sys
import tempfile
import unicodedata
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_pdf import PDF, find_chrome  # noqa: E402

# ---- Markdown ------------------------------------------------------------------
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([\w+-]*)")
ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
HR = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
QUOTE = re.compile(r"^ {0,3}> ?")
ITEM = re.compile(r"^( {0,3})([-*+]|\d{1,9}[.)])([ \t]+|$)(.*)$")
TABLE_SEP = re.compile(r"^ {0,3}\|?[ \t]*:?-+:?[ \t]*(\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
HTML_BLOCK = re.compile(r"^ {0,3}<(?:/?[a-zA-Z][\w-]*[\s/>]|!--)")
ESCAPABLE = "\\`*_{}[]()#+-.!|>~<"
LINK_TAIL = r'\(\s*(?:<([^>\n]*)>|([^)\s]*))(?:\s+"([^"]*)")?\s*\)'


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"


def plain(fragment):
    """Visible text of an HTML fragment."""
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


class Markdown:
    """A small, predictable Markdown converter.

    link_hook(url) returns the href to use, or None to print the link as text.
    image_hook(src) returns (src, extra_style).
    """

    def __init__(self, link_hook=None, image_hook=None):
        self.link_hook = link_hook or (lambda url: url)
        self.image_hook = image_hook or (lambda src: (src, ""))
        self.ids = set()
        self.headings = []

    # -- inline ------------------------------------------------------------------
    def inline(self, text):
        slots = []

        def keep(fragment):
            slots.append(fragment)
            return f"\x00{len(slots) - 1}\x00"

        text = re.sub(r"(`+)(.+?)(?<!`)\1(?!`)",
                      lambda m: keep(f"<code>{html.escape(m.group(2).strip(), False)}</code>"),
                      text, flags=re.S)
        text = re.sub(r"\\\n", lambda m: keep("<br>\n"), text)
        text = re.sub(r"\\([%s])" % re.escape(ESCAPABLE),
                      lambda m: keep(html.escape(m.group(1))), text)

        def image(m):
            alt, src, title = m.group(1), m.group(2) or m.group(3) or "", m.group(4)
            src, style = self.image_hook(src)
            attrs = f' src="{html.escape(src)}" alt="{html.escape(plain(self._finish(alt)))}"'
            if title:
                attrs += f' title="{html.escape(title)}"'
            if style:
                attrs += f' style="{html.escape(style)}"'
            return keep(f"<img{attrs}>")

        text = re.sub(r"!\[([^\]]*)\]" + LINK_TAIL, image, text)

        def link(m):
            label, url, title = self._finish(m.group(1)), m.group(2) or m.group(3) or "", m.group(4)
            href = self.link_hook(url)
            if href is None:
                return keep(f'<span class="file-ref">{label}</span>')
            extra = f' title="{html.escape(title)}"' if title else ""
            return keep(f'<a href="{html.escape(href)}"{extra}>{label}</a>')

        text = re.sub(r"\[((?:[^\[\]]|\x00\d+\x00)*)\]" + LINK_TAIL, link, text)
        text = re.sub(r"<((?:https?|mailto):[^>\s]+)>",
                      lambda m: keep(f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>'),
                      text)
        text = self._finish(text)
        while "\x00" in text:
            text = re.sub(r"\x00(\d+)\x00", lambda m: slots[int(m.group(1))], text)
        return text

    @staticmethod
    def _finish(text):
        text = html.escape(text, quote=False)
        text = re.sub(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", r"<strong>\2</strong>", text, flags=re.S)
        text = re.sub(r"(?<![*\w])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![*\w])", r"<em>\1</em>", text, flags=re.S)
        text = re.sub(r"(?<![_\w])_(?=[^\s_])(.+?)(?<=[^\s_])_(?![_\w])", r"<em>\1</em>", text, flags=re.S)
        text = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<del>\1</del>", text, flags=re.S)
        return re.sub(r" {2,}\n", "<br>\n", text)

    # -- blocks ------------------------------------------------------------------
    def convert(self, source):
        """Markdown text -> HTML string."""
        return "\n".join(block["html"] for block in self.blocks(source))

    def blocks(self, source):
        """Markdown text -> list of {"kind", "html", ...} at the top level."""
        lines = source.replace("\r\n", "\n").replace("\t", "    ").split("\n")
        return self._blocks(lines)

    def _starts_block(self, line):
        return bool(FENCE.match(line) or ATX.match(line) or HR.match(line)
                    or QUOTE.match(line) or HTML_BLOCK.match(line)
                    or re.match(r"^ {0,3}([-*+]|1[.)])[ \t]+\S", line))

    def _heading(self, level, raw):
        raw = raw or ""
        custom = re.search(r"\s*\{#([\w-]+)\}\s*$", raw)
        if custom:
            raw = raw[:custom.start()]
        inner = self.inline(raw.strip())
        ident = custom.group(1) if custom else slugify(plain(inner))
        base, n = ident, 2
        while ident in self.ids:
            ident, n = f"{base}-{n}", n + 1
        self.ids.add(ident)
        self.headings.append((level, plain(inner), ident))
        return {"kind": f"h{level}", "level": level, "id": ident, "text": plain(inner),
                "inner": inner, "html": f'<h{level} id="{ident}">{inner}</h{level}>'}

    def _blocks(self, lines):
        out, i, n = [], 0, len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            fence = FENCE.match(line)
            if fence:
                mark, lang, body = fence.group(1), fence.group(2), []
                i += 1
                while i < n and not re.match(r"^ {0,3}%s%s*\s*$" % (re.escape(mark), re.escape(mark[0])), lines[i]):
                    body.append(lines[i])
                    i += 1
                i += 1
                cls = f' class="language-{lang}"' if lang else ""
                code = html.escape("\n".join(body), quote=False)
                out.append({"kind": "code", "html": f"<pre><code{cls}>{code}</code></pre>"})
                continue
            atx = ATX.match(line)
            if atx:
                out.append(self._heading(len(atx.group(1)), atx.group(2)))
                i += 1
                continue
            if HR.match(line):
                out.append({"kind": "hr", "html": "<hr>"})
                i += 1
                continue
            if QUOTE.match(line):
                body = []
                while i < n and lines[i].strip() and (QUOTE.match(lines[i]) or not self._starts_block(lines[i])):
                    body.append(QUOTE.sub("", lines[i], count=1))
                    i += 1
                inner = "\n".join(b["html"] for b in self._blocks(body))
                out.append({"kind": "blockquote", "html": f"<blockquote>\n{inner}\n</blockquote>"})
                continue
            if "|" in line and i + 1 < n and TABLE_SEP.match(lines[i + 1]) and "-" in lines[i + 1]:
                rows = [line, lines[i + 1]]
                i += 2
                while i < n and lines[i].strip() and "|" in lines[i]:
                    rows.append(lines[i])
                    i += 1
                out.append({"kind": "table", "html": self._table(rows)})
                continue
            item = ITEM.match(line)
            if item and (item.group(4).strip() or (i + 1 < n and lines[i + 1].startswith("  "))):
                block, i = self._list(lines, i)
                out.append(block)
                continue
            if HTML_BLOCK.match(line):
                body = []
                while i < n and lines[i].strip():
                    body.append(lines[i])
                    i += 1
                out.append({"kind": "html", "html": "\n".join(body)})
                continue
            para = [line.lstrip() if line.endswith("  ") else line.strip()]
            i += 1
            while i < n and lines[i].strip() and not self._starts_block(lines[i]):
                setext = SETEXT.match(lines[i])
                if setext:
                    break
                if "|" in lines[i] and i + 1 < n and TABLE_SEP.match(lines[i + 1]):
                    break
                para.append(lines[i].strip() if not lines[i].endswith("  ") else lines[i].lstrip())
                i += 1
            if i < n and SETEXT.match(lines[i]) and lines[i].strip():
                level = 1 if lines[i].strip()[0] == "=" else 2
                out.append(self._heading(level, " ".join(para)))
                i += 1
                continue
            out.append(self._paragraph("\n".join(para)))
        return out

    def _paragraph(self, text):
        only_image = re.fullmatch(r"!\[([^\]]*)\]" + LINK_TAIL, text.strip())
        if only_image:
            img = self.inline(text.strip())
            caption = only_image.group(4) or only_image.group(1)
            cap = f"<figcaption>{self.inline(caption)}</figcaption>" if caption else ""
            return {"kind": "figure", "html": f"<figure>{img}{cap}</figure>"}
        return {"kind": "p", "html": f"<p>{self.inline(text)}</p>", "text": text}

    @staticmethod
    def _cells(row):
        row = row.strip()
        if row.startswith("|"):
            row = row[1:]
        if row.endswith("|") and not row.endswith("\\|"):
            row = row[:-1]
        cells, buf, tick, i = [], "", False, 0
        while i < len(row):
            char = row[i]
            if char == "\\" and row[i + 1:i + 2] == "|":
                buf += "\\|"
                i += 2
                continue
            if char == "`":
                tick = not tick
            if char == "|" and not tick:
                cells.append(buf.strip())
                buf = ""
            else:
                buf += char
            i += 1
        cells.append(buf.strip())
        return cells

    def _table(self, rows):
        head, sep, body = self._cells(rows[0]), self._cells(rows[1]), [self._cells(r) for r in rows[2:]]
        aligns = []
        for cell in sep:
            cell = cell.strip()
            aligns.append("center" if cell.startswith(":") and cell.endswith(":")
                          else "right" if cell.endswith(":") else "left" if cell.startswith(":") else "")

        def row_html(cells, tag):
            cells = (cells + [""] * len(head))[:len(head)]
            parts = []
            for k, cell in enumerate(cells):
                align = aligns[k] if k < len(aligns) else ""
                style = f' style="text-align:{align}"' if align else ""
                parts.append(f"<{tag}{style}>{self.inline(cell)}</{tag}>")
            return "<tr>" + "".join(parts) + "</tr>"

        thead = row_html(head, "th")
        tbody = "\n".join(row_html(r, "td") for r in body)
        return f"<table>\n<thead>{thead}</thead>\n<tbody>\n{tbody}\n</tbody>\n</table>"

    def _list(self, lines, i):
        first = ITEM.match(lines[i])
        ordered = first.group(2)[0].isdigit()
        delimiter = first.group(2)[-1] if ordered else first.group(2)
        start = int(first.group(2)[:-1]) if ordered else 1
        items, loose, n = [], False, len(lines)
        while i < n:
            m = ITEM.match(lines[i])
            if not m or m.group(2)[0].isdigit() != ordered or (m.group(2)[-1] if ordered else m.group(2)) != delimiter:
                break
            width = len(m.group(1)) + len(m.group(2)) + (len(m.group(3)) if 0 < len(m.group(3)) <= 4 else 1)
            body = [m.group(4)]
            i += 1
            while i < n:
                line = lines[i]
                if not line.strip():
                    j = i
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and (len(lines[j]) - len(lines[j].lstrip()) >= width):
                        body.extend([""] * (j - i))
                        loose = True
                        i = j
                        continue
                    if j < n and ITEM.match(lines[j]) and len(ITEM.match(lines[j]).group(1)) < width:
                        loose = loose or bool(ITEM.match(lines[j])) and j > i
                    i = j
                    break
                indent = len(line) - len(line.lstrip())
                if indent >= width:
                    body.append(line[width:])
                elif ITEM.match(line) or self._starts_block(line):
                    break
                else:
                    body.append(line.strip())
                i += 1
            items.append(body)
            if i < n and not ITEM.match(lines[i]):
                break
        parts = []
        for body in items:
            blocks = self._blocks(body)
            if not loose:
                inner = "\n".join(b["html"][3:-4] if b["kind"] == "p" else b["html"] for b in blocks)
            else:
                inner = "\n".join(b["html"] for b in blocks)
            parts.append(f"<li>{inner}</li>")
        tag = "ol" if ordered else "ul"
        attr = f' start="{start}"' if ordered and start != 1 else ""
        return {"kind": tag, "html": f"<{tag}{attr}>\n" + "\n".join(parts) + f"\n</{tag}>"}, i


# ---- Brand tokens -----------------------------------------------------------------
GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif"}


def colour(value):
    if isinstance(value, dict):
        for key in ("hex", "srgb", "sRGB", "value", "rgb"):
            if isinstance(value.get(key), str):
                value = value[key]
                break
    if isinstance(value, str) and re.fullmatch(r"#(?:[0-9a-fA-F]{3}){1,2}", value.strip()):
        value = value.strip()
        return "#" + "".join(c * 2 for c in value[1:]) if len(value) == 4 else value
    return None


def luminance(hexv):
    channels = [int(hexv[k:k + 2], 16) / 255 for k in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def palette_roles(brand):
    raw = brand.get("palette") or brand.get("colour") or brand.get("color") or {}
    roles = {}
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict) and colour(item):
                roles[str(item.get("role") or item.get("name") or len(roles))] = colour(item)
    elif isinstance(raw, dict):
        for key, value in raw.items():
            if colour(value):
                roles[key] = colour(value)

    def pick(*names, default=None):
        for name in names:
            for key, value in roles.items():
                if key.lower() == name:
                    return value
        return default

    ink = pick("ink", "primary", "brand", "text", default=next(iter(roles.values()), "#1d1d1b"))
    paper = pick("paper", "background", "ground", "white", default="#ffffff")
    if contrast(ink, paper) < 3:
        paper = "#ffffff"
    accent = pick("accent", "signal", "highlight", default=ink)
    # Running text in a neutral warmed by the ink: brand colour for headings, not for paragraphs.
    text = f"color-mix(in oklab, {ink} 28%, #141414)"
    head = ink if contrast(ink, "#ffffff") >= 4.5 else "#1d1d1b"
    return {"ink": ink, "paper": paper, "accent": accent, "text": text, "head": head}


def family_list(spec):
    """Family names in order (family first, then fallbacks) from a string, a spec dict or a list."""
    if isinstance(spec, dict):
        family = spec.get("family")
        names = [family] if isinstance(family, str) and family.strip() else []
        fallback = spec.get("fallback") or spec.get("fallbacks") or []
        names += family_list(fallback)
        return [x for x in names if x]
    if isinstance(spec, list):
        return [x for item in spec for x in family_list(item)]
    if not isinstance(spec, str):
        return []
    spec = re.sub(r"\([^)]*\)", "", spec)
    spec = re.sub(r"\b(?:fallbacks?|then|or)\b:?", ",", spec, flags=re.I)
    return [x.strip(" ;.'\"") for x in re.split(r"[,;]", spec) if x.strip(" ;.'\"")]


BODY_ROLES = ("body", "reading", "text", "running", "sheets", "ui", "label", "caption")
HEAD_ROLES = ("display", "heading", "headline", "title")
ART_ROLES = ("logotype", "wordmark", "descriptor", "lockup", "logo", "monogram")
TYPE_META = {"name", "license", "licence", "source", "version", "note", "notes", "use", "role", "url",
             "family", "fallback", "fallbacks", "weight", "weights", "files", "axes", "style"}


def type_roles(brand):
    """{role: spec} from brand.json "type", whatever its shape.

    Accepts a string ("Family, fallback A, B"); a dict of roles (display, reading, body,
    logotype, ...) whose values are a string or {family, fallback, weights, files, axes};
    a single spec dict; or a list of specs with a "role" ("display/body/label").
    Keys that are metadata (name, license, ...) and values without a family are ignored.
    """
    raw = brand.get("type") or brand.get("typography") or {}

    def spec(value):
        if isinstance(value, str):
            names = family_list(value)
            return {"family": names[0], "fallback": names[1:]} if names else None
        if isinstance(value, dict) and isinstance(value.get("family"), str) and value["family"].strip():
            return value
        return None

    roles = {}
    if isinstance(raw, str):
        raw = {"body": raw}
    if isinstance(raw, list):
        for item in raw:
            found = spec(item)
            if found:
                role = item.get("role") if isinstance(item, dict) else None
                for name in re.split(r"[/,;]|\band\b", str(role or "body")):
                    if name.strip():
                        roles.setdefault(name.strip().lower(), found)
    elif isinstance(raw, dict):
        if spec(raw) and "family" in raw:
            return {"body": raw}
        for key, value in raw.items():
            key = str(key).lower()
            if key in TYPE_META and not isinstance(value, dict):
                continue
            found = spec(value)
            if found:
                roles[key] = found
    return roles


def font_stacks(brand):
    """(body family names, heading family names, {family: set(weights)}, [(spec, role)])."""
    roles = type_roles(brand)

    def pick(names):
        for name in names:
            if name in roles:
                return roles[name]
        return None

    text_roles = {k: v for k, v in roles.items() if not any(a in k for a in ART_ROLES)}
    body = pick(BODY_ROLES) or pick(HEAD_ROLES) or next(iter(text_roles.values()), None)
    head = pick(HEAD_ROLES) or body
    weights = {}
    for value in roles.values():
        family = value["family"].lower()
        for key in ("weight", "weights"):
            for w in value.get(key) if isinstance(value.get(key), list) else [value.get(key)]:
                if isinstance(w, (int, float)) or (isinstance(w, str) and w.isdigit()):
                    weights.setdefault(family, set()).add(int(w))
        axes = value.get("axes")
        if isinstance(axes, dict) and isinstance(axes.get("wght"), (int, float)):
            weights.setdefault(family, set()).add(int(axes["wght"]))
    return family_list(body) if body else [], family_list(head) if head else [], weights, list(roles.values())


def css_stack(names, generic="sans-serif"):
    out = []
    for name in names:
        out.append(name if name in GENERIC else '"%s"' % name.replace('"', ""))
    if not out or out[-1].strip('"') not in GENERIC:
        out.append(generic)
    return ", ".join(out)


# ---- Fonts supplied as files ---------------------------------------------------------
FONT_SUFFIXES = (".ttf", ".otf", ".ttc")


def font_info(path):
    """{family, weight, italic, axes: {tag: (min, default, max)}} from the name, OS/2 and fvar tables."""
    data = Path(path).read_bytes()
    base = 0
    if data[:4] == b"ttcf":
        base = struct.unpack(">I", data[12:16])[0]
    if data[base:base + 4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
        return None
    count = struct.unpack(">H", data[base + 4:base + 6])[0]
    tables = {}
    for k in range(count):
        tag, _, offset, length = struct.unpack(">4sIII", data[base + 12 + 16 * k: base + 28 + 16 * k])
        tables[tag] = (offset, length)
    names = {}
    if b"name" in tables:
        offset = tables[b"name"][0]
        _, entries, strings = struct.unpack(">HHH", data[offset:offset + 6])
        for k in range(entries):
            pid, eid, lid, nid, length, start = struct.unpack(">6H", data[offset + 6 + 12 * k: offset + 18 + 12 * k])
            raw = data[offset + strings + start: offset + strings + start + length]
            if pid == 3 and lid in (0x409, 0) or pid == 0:
                names.setdefault(nid, raw.decode("utf-16-be", "replace"))
            elif pid == 1 and lid == 0:
                names.setdefault(nid, raw.decode("latin-1"))
    info = {"family": names.get(16) or names.get(1) or Path(path).stem, "weight": 400, "italic": False, "axes": {}}
    if b"OS/2" in tables:
        offset = tables[b"OS/2"][0]
        info["weight"] = struct.unpack(">H", data[offset + 4:offset + 6])[0]
        info["italic"] = bool(struct.unpack(">H", data[offset + 62:offset + 64])[0] & 1)
    if b"fvar" in tables:
        offset = tables[b"fvar"][0]
        axes_at, _, axis_count, axis_size = struct.unpack(">HHHH", data[offset + 4:offset + 12])
        for k in range(axis_count):
            at = offset + axes_at + k * axis_size
            tag, lo, default, hi = struct.unpack(">4siii", data[at:at + 16])
            info["axes"][tag.decode("latin-1")] = (lo / 65536, default / 65536, hi / 65536)
    return info


def face_css(family, path, weight, italic):
    fmt = "opentype" if Path(path).suffix.lower() in (".otf", ".ttc") else "truetype"
    return (f'@font-face {{ font-family: "{family}"; src: url("{Path(path).resolve().as_uri()}") format("{fmt}"); '
            f'font-weight: {weight}; font-style: {"italic" if italic else "normal"}; }}')


def font_face(path):
    """(family, @font-face) for one font file, without instancing."""
    info = font_info(path)
    if not info:
        return None
    wght = info["axes"].get("wght")
    weight = f"{wght[0]:g} {wght[2]:g}" if wght else info["weight"]
    return info["family"], face_css(info["family"], path, weight, info["italic"])


def parse_instances(items):
    """["Family:wght=600,wdth=100", ...] -> {family lower: [{axis: value}]}."""
    out = {}
    for item in items or []:
        family, _, axes = str(item).rpartition(":")
        pins = {}
        for part in filter(None, re.split(r"[,\s]+", axes)):
            tag, _, number = part.partition("=")
            pins[tag.strip()] = float(number)
        if family and pins:
            out.setdefault(family.strip().lower(), []).append(pins)
    return out


def font_cache():
    root = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(root) / "inkset" / "fonts"


def load_fonts(paths, weights=None, instances=None):
    """@font-face rules for font files. Variable fonts are pinned to static instances with
    fontTools when it is importable (Chrome prints variable fonts as Type 3 drawings);
    without it they are used as they are and a note explains how to make instances.
    Returns (css, families, notes)."""
    weights, instances = weights or {}, instances or {}
    faces, families, notes = [], [], []
    for path in paths:
        info = font_info(path)
        if not info:
            continue
        family, key = info["family"], info["family"].lower()
        families.append(family)
        axes = info["axes"]
        if not axes:
            faces.append(face_css(family, path, info["weight"], info["italic"]))
            continue
        lo, default, hi = axes.get("wght", (400, 400, 400))
        wanted = [dict(p) for p in instances.get(key, [])]
        for w in sorted(weights.get(key, set()) | {400, 700}):
            if not any(p.get("wght") == w for p in wanted):
                wanted.append({"wght": w})
        pins_list = []
        for pins in wanted:
            full = {tag: pins.get(tag, d) for tag, (a, d, b) in axes.items()}
            full = {tag: min(max(v, axes[tag][0]), axes[tag][2]) for tag, v in full.items()}
            if full not in pins_list:
                pins_list.append(full)
        try:
            from fontTools.ttLib import TTFont
            from fontTools.varLib.instancer import instantiateVariableFont
        except ImportError:
            faces.append(face_css(family, path, f"{lo:g} {hi:g}", info["italic"]))
            example = " ".join(f"{t}={v:g}" for t, v in pins_list[0].items())
            notes.append(
                f"{Path(path).name} is a variable font; Chrome embeds variable fonts as Type 3 drawings. "
                "Install fontTools (pip install fonttools) and rebuild, or make static instances and pass their folder "
                f"with --fonts: fonttools varLib.instancer \"{path}\" {example} -o {slugify(family)}-{pins_list[0].get('wght', 400):g}.ttf")
            continue
        cache = font_cache()
        cache.mkdir(parents=True, exist_ok=True)
        stamp = int(Path(path).stat().st_mtime)
        for pins in pins_list:
            label = "-".join(f"{t}{v:g}" for t, v in sorted(pins.items()))
            target = cache / f"{slugify(family)}-{'italic-' if info['italic'] else ''}{label}-{stamp}.ttf"
            if not target.exists():
                font = TTFont(str(path))
                try:  # renames the instance (needs a STAT table)
                    instantiateVariableFont(font, pins, inplace=True, updateFontNames=True)
                except Exception:  # noqa: BLE001 - fontTools raises several types here
                    font = TTFont(str(path))
                    instantiateVariableFont(font, pins, inplace=True)
                font.save(str(target))
            faces.append(face_css(family, target, int(pins.get("wght", info["weight"])), info["italic"]))
    return "\n".join(faces), families, notes


# ---- Page model and stylesheet ---------------------------------------------------------
SIZES = {"a4": ("A4", 210, 297), "letter": ("letter", 215.9, 279.4)}

CSS = string.Template(r"""
@page {
  size: $size;
  margin: 23mm 18mm 21mm 18mm;
  @top-left { content: "$brand"; $box_top font-weight: 700; color: $head; }
  @top-right { content: "$doc"; $box_top }
  @bottom-left { content: "$footer"; $box_bottom }
  @bottom-right { content: counter(page) " / " counter(pages); $box_bottom font-variant-numeric: tabular-nums; }
}
@page cover {
  margin: 0;
  @top-left { content: none; } @top-right { content: none; }
  @bottom-left { content: none; } @bottom-right { content: none; }
}
$named_pages
:root {
  --ink: $ink; --paper: $paper; --accent: $accent; --text: $text; --head: $head;
  --muted: color-mix(in oklab, $text 62%, white);
  --rule: color-mix(in oklab, $ink 24%, white);
  --hair: color-mix(in oklab, $ink 12%, white);
  --tint: color-mix(in oklab, $paper 55%, white);
}
html {
  font-family: $body_font; font-size: 9.5pt; line-height: 1.45; color: var(--text);
  font-kerning: normal; font-variant-numeric: lining-nums; hyphens: auto;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; text-rendering: geometricPrecision;
}
body { margin: 0; counter-reset: figure; }
h1, h2, h3, h4 { font-family: $head_font; color: var(--head); break-after: avoid; }
h3 { font-size: 11.5pt; line-height: 1.25; margin: 7mm 0 2mm; }
h4 { font-size: 9.5pt; margin: 5mm 0 1.5mm; }
p, ul, ol, blockquote, pre { max-width: 122mm; }
p { margin: 0 0 3mm; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 3mm; padding-left: 5mm; }
li { margin: 0 0 1.2mm; }
li::marker { color: var(--ink); }
strong { font-weight: 700; color: var(--head); }
a { color: inherit; text-decoration: underline; text-decoration-thickness: 0.4pt; text-underline-offset: 1.6pt; text-decoration-color: var(--rule); }
code, .file-ref, pre {
  font-family: "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; font-size: 0.86em;
}
code { background: var(--tint); padding: 0.1em 0.3em; border-radius: 1.5pt; }
.file-ref { font-weight: 600; color: var(--head); white-space: nowrap; }
code { hyphens: none; }
td code, th code { white-space: nowrap; }
pre { background: var(--tint); padding: 3mm 4mm; white-space: pre-wrap; break-inside: avoid; }
pre code { background: none; padding: 0; }
blockquote { margin: 4mm 0 5mm; padding: 2.5mm 4mm; border-left: 2pt solid var(--ink); background: var(--tint); break-inside: avoid; }
blockquote p:last-child { margin-bottom: 0; }
hr { border: 0; border-top: 0.5pt solid var(--rule); margin: 6mm 0; }
table {
  width: 100%; border-collapse: collapse; margin: 3mm 0 7mm; font-size: 8.2pt; line-height: 1.35;
  font-variant-numeric: lining-nums tabular-nums;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { text-align: left; font-weight: 700; color: var(--head); border-bottom: 0.9pt solid var(--ink); padding: 0 3mm 1.6mm 0; vertical-align: bottom; }
td { border-bottom: 0.4pt solid var(--hair); padding: 1.7mm 3mm 1.7mm 0; vertical-align: top; }
th:last-child, td:last-child { padding-right: 0; }
figure { margin: 4mm 0 7mm; break-inside: avoid; counter-increment: figure; }
figure img { display: block; width: 100%; max-width: 100%; max-height: 170mm; height: auto; object-fit: contain; object-position: left top; }
figcaption { font-size: 7.8pt; line-height: 1.4; color: var(--muted); margin-top: 2.2mm; max-width: 122mm; }
figcaption::before { content: "Figure " counter(figure) "\2003"; font-weight: 700; color: var(--head); }
img { max-width: 100%; }

/* Cover */
.cover {
  page: cover; box-sizing: border-box; width: $page_w; height: $page_h; overflow: hidden;
  padding: 22mm 20mm 20mm; display: flex; flex-direction: column;
  background: $cover_bg; color: $cover_fg; break-after: page;
}
.cover .mark { width: 44mm; height: auto; display: block; }
.cover .titles { margin-top: auto; }
.cover .brand { font-family: $head_font; font-size: 40pt; line-height: 1.02; font-weight: 700; letter-spacing: -0.015em; margin: 0; color: $cover_fg; }
.cover .doc-title { font-family: $head_font; font-size: 17pt; line-height: 1.2; margin: 3mm 0 0; font-weight: 400; color: $cover_fg; }
.cover .meta { display: flex; gap: 10mm; font-size: 8.5pt; margin-top: 9mm; padding-top: 3mm; border-top: 0.8pt solid $cover_fg; font-variant-numeric: tabular-nums; }
.cover .meta b { display: block; font-weight: 700; }
.cover .use { font-size: 8.5pt; line-height: 1.45; max-width: 118mm; margin-top: 7mm; }
.cover .use strong { color: inherit; }

/* Contents and chapters */
.contents { page: contents; break-after: page; }
.chapter { break-before: page; }
.chapter.flow { break-before: auto; margin-top: 12mm; }
.chapter-head { border-top: 1.4pt solid var(--ink); padding-top: 2.6mm; margin: 0 0 9mm; break-inside: avoid; break-after: avoid; }
.flow .chapter-head { margin-bottom: 6mm; }
.flow .chapter-no { margin-bottom: 3mm; }
.chapter-no { display: block; font-size: 8.5pt; font-weight: 700; letter-spacing: 0.06em; color: var(--accent); font-variant-numeric: tabular-nums; margin-bottom: 7mm; }
.chapter-head h2 { font-size: 24pt; line-height: 1.08; letter-spacing: -0.012em; margin: 0; max-width: 150mm; }
.about { max-width: 122mm; margin: 0 0 10mm; font-size: 10.5pt; line-height: 1.45; }
.toc { list-style: none; padding: 0; margin: 0; max-width: none; }
.toc li { margin: 0; }
.toc a { display: flex; align-items: baseline; gap: 4mm; text-decoration: none; padding: 2.2mm 0; border-bottom: 0.4pt solid var(--hair); font-size: 11pt; }
.toc .n { width: 9mm; font-size: 8.5pt; font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }
.toc .t { flex: 1; color: var(--head); }
.toc .p { font-variant-numeric: tabular-nums; color: var(--muted); }
$fonts
$theme
""")


def css_string(text):
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def stylesheet(meta, chapters, tokens, body_font, head_font, size, cover, fonts_css, theme_css, continuous):
    page, width, height = SIZES[size]
    box = f"font-family: {body_font}; font-size: 7.2pt; color: color-mix(in oklab, {tokens['text']} 62%, white);"
    named = []
    if not continuous:
        named.append('@page contents { @top-right { content: "Contents"; %s vertical-align: bottom; padding-bottom: 5mm; } }' % box)
        for chapter in chapters:
            label = css_string(f"{chapter['no']}  {chapter['text']}")
            named.append('@page %s { @top-right { content: "%s"; %s vertical-align: bottom; padding-bottom: 5mm; } }'
                         % (chapter["page"], label, box))
    if cover == "dark":
        cover_bg, cover_fg = tokens["ink"], tokens["paper"] if contrast(tokens["ink"], tokens["paper"]) >= 4.5 else "#ffffff"
    else:
        cover_bg, cover_fg = tokens["paper"], tokens["head"]
    return CSS.substitute(
        size=page, page_w=f"{width}mm", page_h=f"{height}mm",
        brand=css_string(meta["brand"]), doc=css_string(meta["doc"]), footer=css_string(meta["footer"]),
        box_top=box + " vertical-align: bottom; padding-bottom: 5mm;",
        box_bottom=box + " vertical-align: top; padding-top: 5mm;",
        named_pages="\n".join(named), body_font=body_font, head_font=head_font,
        cover_bg=cover_bg, cover_fg=cover_fg, fonts=fonts_css, theme=theme_css, **tokens)


# ---- Document assembly ----------------------------------------------------------------------
def svg_width(path):
    try:
        head = Path(path).read_text(encoding="utf-8", errors="replace")[:4000]
    except OSError:
        return None
    root = re.search(r"<svg\b[^>]*>", head)
    if not root or re.search(r"\swidth=", root.group(0)):
        return None
    box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)', root.group(0))
    return float(box.group(1)) if box else None


def build_html(md_path, brand=None, brand_dir=None, out_dir=None, size="a4", theme_css="",
               fonts_dir=None, continuous=False, cover="auto", lang=None, page_numbers=None, instances=None):
    md_path = Path(md_path).resolve()
    src_dir = md_path.parent
    out_dir = Path(out_dir).resolve() if out_dir else src_dir
    brand = brand or {}
    brand_dir = Path(brand_dir) if brand_dir else src_dir
    same_dir = out_dir == src_dir

    def local(url):
        parts = urlsplit(url)
        return not (parts.scheme or url.startswith("#") or url.startswith("//") or not parts.path)

    def target(url):
        return (src_dir / unquote(urlsplit(url).path)).resolve()

    def link_hook(url):
        # A PDF cannot carry its folder: Chrome would write an absolute file:// path.
        return None if local(url) else url

    def image_hook(src):
        style = ""
        path = target(src) if local(src) else None
        if path and path.suffix.lower() == ".svg":
            width = svg_width(path)
            if width:
                style = f"width: {width:g}px"
        if path and not same_dir:
            src = path.as_uri()
        return src, style

    md = Markdown(link_hook, image_hook)
    blocks = md.blocks(md_path.read_text(encoding="utf-8"))

    title_block = next((b for b in blocks if b["kind"] == "h1"), None)
    title = title_block["text"] if title_block else md_path.stem
    parts = [p.strip() for p in re.split(r"\s+[·|—–]\s+", title) if p.strip()]
    brand_name = str(brand.get("name") or parts[0])
    rest = parts[1:] if parts and parts[0] == brand_name or len(parts) > 1 else parts
    version = str(brand.get("version") or "")
    if rest and re.fullmatch(r"v?\d+(?:\.\d+)*\w*", rest[-1]):
        version = version or rest[-1].lstrip("v")
        rest = rest[:-1]
    doc_title = " · ".join(rest) or "Identity manual"

    intro, chapters, current = [], [], None
    for block in blocks:
        if block is title_block:
            continue
        if block["kind"] == "h2":
            no = f"{len(chapters) + 1:02d}"
            current = {"no": no, "id": block["id"], "text": block["text"], "inner": block["inner"],
                       "page": f"ch{no}", "blocks": []}
            chapters.append(current)
        elif current is None:
            intro.append(block)
        else:
            current["blocks"].append(block)

    tokens = palette_roles(brand)
    body_names, head_names, weights, specs = font_stacks(brand)
    paths = []
    for spec in specs:  # files listed in brand.json, relative to it
        files = spec.get("files") or []
        for item in files if isinstance(files, list) else [files]:
            target = (brand_dir / str(item)).resolve()
            paths += sorted(target.glob("*")) if target.is_dir() else [target] if target.exists() else []
    if fonts_dir:
        paths += sorted(Path(fonts_dir).glob("*"))
    paths = list(dict.fromkeys(p for p in paths if p.suffix.lower() in FONT_SUFFIXES))
    fonts_css, supplied, font_notes = load_fonts(paths, weights, parse_instances(instances))
    body_font = css_stack(body_names or ["Helvetica Neue", "Arial"])
    head_font = css_stack(head_names or body_names or ["Helvetica Neue", "Arial"])

    files = brand.get("files") if isinstance(brand.get("files"), dict) else {}

    def file_for(role):
        for name, info in files.items():
            if isinstance(info, dict) and info.get("role") == role and not info.get("use_below_px"):
                path = (brand_dir / name).resolve()
                if path.exists():
                    return path
        return None

    if cover == "auto":
        cover = "dark" if file_for("negative") else "light"
    mark = None if cover == "none" else file_for("negative" if cover == "dark" else "positive") or file_for("master")
    if cover == "none":
        cover = "light"

    def uri(path):
        return path.as_uri() if not same_dir else os.path.relpath(path, out_dir).replace(os.sep, "/")

    use = intro[0]["html"] if intro and intro[0]["kind"] == "p" else ""
    about = "\n".join(b["html"] for b in (intro[1:] if use else intro))
    meta_cells = [("Edition", html.escape(version or "—")), ("Contents", f"{len(chapters)} chapters"),
                  ("Built", date.today().isoformat())]
    cover_html = (
        '<section class="cover">'
        + (f'<img class="mark" src="{html.escape(uri(mark))}" alt="{html.escape(brand_name)} mark">' if mark else "")
        + f'<div class="titles"><h1 class="brand">{html.escape(brand_name)}</h1>'
        + f'<p class="doc-title">{html.escape(doc_title)}</p>'
        + '<div class="meta">' + "".join(f"<div><b>{k}</b>{v}</div>" for k, v in meta_cells) + "</div>"
        + (f'<div class="use">{use}</div>' if use else "")
        + "</div></section>")

    toc = ""
    if chapters:
        rows = []
        for chapter in chapters:
            page = (page_numbers or {}).get(chapter["id"], "00")
            rows.append(f'<li><a href="#{chapter["id"]}"><span class="n">{chapter["no"]}</span>'
                        f'<span class="t">{chapter["inner"]}</span><span class="p">{page}</span></a></li>')
        toc = ('<section class="contents" id="contents"><div class="chapter-head"><span class="chapter-no">'
               f'{html.escape(doc_title)}</span><h2>Contents</h2></div>'
               + (f'<div class="about">{about}</div>' if about else "")
               + '<ol class="toc">' + "\n".join(rows) + "</ol></section>")
    elif about:
        toc = f'<section class="contents">{about}</section>'

    body = []
    for chapter in chapters:
        cls = "chapter flow" if continuous else "chapter"
        style = "" if continuous else f' style="page: {chapter["page"]}"'
        inner = "\n".join(b["html"] for b in chapter["blocks"])
        body.append(f'<section class="{cls}"{style}><header class="chapter-head"><span class="chapter-no">'
                    f'{chapter["no"]}</span><h2 id="{chapter["id"]}">{chapter["inner"]}</h2></header>\n{inner}\n</section>')

    meta = {"brand": brand_name, "doc": doc_title, "footer": f"{doc_title}" + (f" · {version}" if version else "")}
    css = stylesheet(meta, chapters, tokens, body_font, head_font, size, cover, fonts_css, theme_css, continuous)
    language = lang or brand.get("language") or brand.get("lang") or "en"
    if isinstance(language, list):
        language = language[0]
    document = (f'<!doctype html>\n<html lang="{html.escape(str(language))}">\n<head>\n<meta charset="utf-8">\n'
                f"<title>{html.escape(title)}</title>\n"
                '<meta name="generator" content="Inkset build_manual.py">\n'
                f"<style>{css}</style>\n</head>\n<body>\n{cover_html}\n{toc}\n" + "\n".join(body) + "\n</body>\n</html>\n")
    info = {"title": title, "brand": brand_name, "chapters": chapters, "families": body_names[:1] + head_names[:1],
            "supplied": supplied, "font_notes": font_notes}
    return document, info


def print_pdf(chrome, html_path, pdf_path, timeout=180):
    pdf_path = Path(pdf_path)
    if pdf_path.exists():
        pdf_path.unlink()
    with tempfile.TemporaryDirectory(prefix="inkset-chrome-") as profile:
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--disable-extensions", "--hide-scrollbars", f"--user-data-dir={profile}",
               "--no-pdf-header-footer", "--generate-pdf-document-outline",
               "--run-all-compositor-stages-before-draw", "--virtual-time-budget=10000",
               f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError("Chrome did not write the PDF:\n" + result.stderr[-2000:])


def chapter_pages(pdf_path, ids):
    """Page number (1-based) of each anchor id, read from the PDF's named destinations or outline."""
    pdf = PDF(Path(pdf_path).read_bytes())
    found = pdf.destinations()
    return {k: v for k, v in found.items() if k in ids}


def build(md_path, brand_path=None, out_dir=None, size="a4", theme=None, fonts_dir=None,
          continuous=False, cover="auto", make_pdf=True, chrome=None, lang=None, log=print, instances=None):
    md_path = Path(md_path).resolve()
    out_dir = Path(out_dir).resolve() if out_dir else md_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    if brand_path is None and (md_path.parent / "brand.json").exists():
        brand_path = md_path.parent / "brand.json"
    brand = json.loads(Path(brand_path).read_text(encoding="utf-8")) if brand_path else {}
    theme_css = Path(theme).read_text(encoding="utf-8") if theme else ""
    stem = md_path.stem
    html_path, pdf_path = out_dir / f"{stem}.html", out_dir / f"{stem}.pdf"
    kwargs = dict(brand=brand, brand_dir=Path(brand_path).resolve().parent if brand_path else None,
                  out_dir=out_dir, size=size, theme_css=theme_css, fonts_dir=fonts_dir,
                  continuous=continuous, cover=cover, lang=lang, instances=instances)
    document, info = build_html(md_path, **kwargs)
    html_path.write_text(document, encoding="utf-8")
    log(f"wrote {html_path}")
    for note in info["font_notes"]:
        log(f"note: {note}")
    if not make_pdf:
        return html_path, None, info
    chrome = find_chrome(chrome)
    if not chrome:
        raise RuntimeError("Chrome or Chromium not found. Install it, set CHROME=/path, or use --no-pdf "
                           "and print the HTML from a browser (A4, margins 'default', backgrounds on).")
    print_pdf(chrome, html_path, pdf_path)
    ids = {c["id"] for c in info["chapters"]}
    pages = {}
    for _ in range(3):  # number the contents, print again, confirm the numbers held
        found = chapter_pages(pdf_path, ids)
        if not ids or found == pages:
            break
        pages = found
        document, info = build_html(md_path, page_numbers={k: str(v) for k, v in pages.items()}, **kwargs)
        html_path.write_text(document, encoding="utf-8")
        print_pdf(chrome, html_path, pdf_path)
    missing = sorted(ids - set(pages))
    if missing:
        log("warning: no page found for " + ", ".join(missing) + "; their contents entries show 00")
    log(f"wrote {pdf_path}")
    pdf = PDF(pdf_path.read_bytes())
    used = {re.sub(r"[^a-z0-9]", "", f.lower()) for f in pdf.font_names()}
    drawn = sorted(pdf.type3_names())
    if drawn:
        log("note: Type 3 fonts in the PDF (" + ", ".join(drawn) + "): Chrome draws variable fonts as outlines. "
            "Use static instances (fontTools, or --instance 'Family:wght=600') for real embedded fonts.")
    for family in dict.fromkeys(info["families"]):
        key = re.sub(r"[^a-z0-9]", "", family.lower())
        if key and not any(name.startswith(key) for name in used):
            log(f"note: brand family '{family}' is not in the PDF; Chrome used a fallback. "
                "Install it or pass --fonts DIR with its files, then rebuild.")
    return html_path, pdf_path, info


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("manual", help="manual.md")
    parser.add_argument("--brand", help="brand.json (default: next to the manual, if present)")
    parser.add_argument("--out", help="output folder (default: next to the manual)")
    parser.add_argument("--size", choices=sorted(SIZES), default="a4")
    parser.add_argument("--theme", help="extra CSS appended after the built-in stylesheet")
    parser.add_argument("--fonts", help="folder of .ttf/.otf files to load with @font-face (embedded in the PDF)")
    parser.add_argument("--instance", action="append", metavar="FAMILY:AXIS=VALUE",
                        help="static instance to cut from a variable font, e.g. 'Zilla Slab:wght=700' (repeatable; needs fontTools)")
    parser.add_argument("--continuous", action="store_true", help="chapters flow on; no page break per H2")
    parser.add_argument("--cover", choices=["auto", "dark", "light", "none"], default="auto",
                        help="dark: ink ground with the negative file; light: paper ground with the positive")
    parser.add_argument("--lang", help="document language for hyphenation (default: brand.json or en)")
    parser.add_argument("--chrome", help="path to Chrome or Chromium")
    parser.add_argument("--no-pdf", action="store_true", help="write the HTML only")
    args = parser.parse_args(argv)
    try:
        build(args.manual, args.brand, args.out, args.size, args.theme, args.fonts, args.continuous,
              args.cover, not args.no_pdf, args.chrome, args.lang, instances=args.instance)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
