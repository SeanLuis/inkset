"""Check a PDF manual with the Python standard library.

    python3 check_pdf.py manual.pdf [--expect-size a4|letter] [--allow-unembedded]
                         [--render DIR [--dpi 50]] [--json]

Reads the file itself (no PDF library): page count, page size consistency,
fonts and whether each is embedded, text / vector / raster marks per page,
blank pages, title and language metadata, bookmarks, link annotations and size.

Exits 1 on: no pages, a blank page, a font that is not embedded (unless
--allow-unembedded), pages of different sizes, a size other than --expect-size,
or a file it cannot read. Warnings (sparse pages, no title, links to local files)
do not fail the run. A clean run is a floor: open the PDF and look at every page.

--render writes one PNG per page and contact.png into DIR, using pdftoppm
(poppler) or Ghostscript if installed, and Chrome for the contact sheet.
"""
import argparse
import base64
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zlib

WHITESPACE = b" \t\r\n\f\x00"
DELIMS = b"()<>[]{}/%"
NUMBER = re.compile(rb"[+-]?(?:\d+\.?\d*|\.\d+)")
REGULAR = re.compile(rb"[^\s()<>\[\]{}/%\x00]+")
REF_TAIL = re.compile(rb"\s+(\d+)\s+R(?![^\s()<>\[\]{}/%])")
OBJ = re.compile(rb"(?<![0-9])(\d+)\s+(\d+)\s+obj\b")
PAINT = {b"f", b"F", b"f*", b"B", b"B*", b"b", b"b*", b"S", b"s"}
SHOW = {b"Tj", b"TJ", b"'", b'"'}
PAGE_SIZES = {"A4": (595.28, 841.89), "Letter": (612, 792), "A3": (841.89, 1190.55),
              "A5": (419.53, 595.28), "Legal": (612, 1008), "Tabloid": (792, 1224)}


class Name(str):
    pass


class Keyword(str):
    pass


class Ref(tuple):
    @property
    def num(self):
        return self[0]


class Stream:
    def __init__(self, info, raw):
        self.info, self.raw = info, raw

    def get(self, key, default=None):
        return self.info.get(key, default)


class PDFError(Exception):
    pass


# ---- Parsing ------------------------------------------------------------------------------
def skip(data, i):
    n = len(data)
    while i < n:
        c = data[i]
        if c in WHITESPACE:
            i += 1
        elif c == 37:  # % comment
            while i < n and data[i] not in (10, 13):
                i += 1
        else:
            break
    return i


def literal(data, i):
    """Parse a (literal string) starting at data[i] == '('."""
    i, depth, out = i + 1, 1, bytearray()
    escapes = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12}
    while i < len(data):
        c = data[i]
        if c == 92:
            i += 1
            e = data[i] if i < len(data) else 0
            if e in escapes:
                out.append(escapes[e])
            elif 48 <= e <= 55:
                digits = re.match(rb"[0-7]{1,3}", data[i:i + 3]).group(0)
                out.append(int(digits, 8) & 255)
                i += len(digits) - 1
            elif e == 13:
                i += 1 if data[i + 1:i + 2] == b"\n" else 0
            elif e != 10:
                out.append(e)
        elif c == 40:
            depth += 1
            out.append(c)
        elif c == 41:
            depth -= 1
            if depth == 0:
                return bytes(out), i + 1
            out.append(c)
        else:
            out.append(c)
        i += 1
    raise PDFError("unterminated string")


def value(data, i):
    """Parse one PDF object at data[i:]; return (object, next index)."""
    i = skip(data, i)
    c = data[i:i + 1]
    if c == b"<":
        if data[i + 1:i + 2] == b"<":
            i, out = i + 2, {}
            while True:
                i = skip(data, i)
                if data[i:i + 2] == b">>":
                    return out, i + 2
                key, i = value(data, i)
                item, i = value(data, i)
                out[str(key)] = item
        end = data.index(b">", i)
        digits = re.sub(rb"\s", b"", data[i + 1:end])
        return bytes.fromhex((digits + b"0" * (len(digits) % 2)).decode()), end + 1
    if c == b"[":
        i, out = i + 1, []
        while True:
            i = skip(data, i)
            if data[i:i + 1] == b"]":
                return out, i + 1
            item, i = value(data, i)
            out.append(item)
    if c == b"(":
        return literal(data, i)
    if c == b"/":
        m = REGULAR.match(data, i + 1)
        raw = m.group(0) if m else b""
        name = re.sub(rb"#([0-9A-Fa-f]{2})", lambda h: bytes([int(h.group(1), 16)]), raw)
        return Name(name.decode("latin-1")), i + 1 + len(raw)
    m = NUMBER.match(data, i)
    if m:
        text = m.group(0)
        if b"." not in text:
            ref = REF_TAIL.match(data, m.end())
            if ref:
                return Ref((int(text), int(ref.group(1)))), ref.end()
            return int(text), m.end()
        return float(text), m.end()
    m = REGULAR.match(data, i)
    if not m:
        raise PDFError(f"unexpected byte at {i}")
    word = m.group(0)
    return {b"true": True, b"false": False, b"null": None}.get(word, Keyword(word.decode("latin-1"))), m.end()


def as_list(item):
    return item if isinstance(item, list) else [] if item is None else [item]


def text_string(raw):
    if not isinstance(raw, bytes):
        return str(raw) if raw is not None else None
    if raw[:2] == b"\xfe\xff":
        return raw[2:].decode("utf-16-be", "replace")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw[3:].decode("utf-8", "replace")
    return raw.decode("latin-1")


class PDF:
    """Enough of a PDF reader to inspect pages, fonts, marks, links and metadata."""

    def __init__(self, data):
        if not data.lstrip()[:5] == b"%PDF-":
            raise PDFError("not a PDF (no %PDF- header)")
        self.data = data
        self.version = data.lstrip()[5:8].decode("latin-1", "replace")
        self.offsets = {}
        for m in OBJ.finditer(data):
            self.offsets[int(m.group(1))] = m.end()  # later definitions win (incremental updates)
        self.cache, self.packed = {}, {}
        for num, offset in list(self.offsets.items()):
            if b"/ObjStm" in data[offset:offset + 400]:
                try:
                    self._unpack(num)
                except (PDFError, ValueError, IndexError, zlib.error):
                    continue
        self.trailer = self._trailer()
        if self.trailer.get("Encrypt") is not None:
            raise PDFError("encrypted PDF: contents cannot be inspected")

    # objects
    def _unpack(self, num):
        stream = self.get(num)
        if not isinstance(stream, Stream) or stream.get("Type") != "ObjStm":
            return
        body = self.decode(stream)
        first, count = self.resolve(stream.get("First")), self.resolve(stream.get("N"))
        header = [int(x) for x in body[:first].split()]
        for k in range(count):
            obj_num, rel = header[2 * k], header[2 * k + 1]
            if obj_num not in self.offsets:
                self.packed[obj_num] = (body, first + rel)

    def get(self, num):
        if num in self.cache:
            return self.cache[num]
        if num in self.offsets:
            data, i = self.data, self.offsets[num]
            obj, j = value(data, i)
            j = skip(data, j)
            if data[j:j + 6] == b"stream":
                j += 6
                j += 2 if data[j:j + 2] == b"\r\n" else 1 if data[j:j + 1] in (b"\n", b"\r") else 0
                length = self.resolve(obj.get("Length")) if isinstance(obj, dict) else None
                if isinstance(length, int) and data[j + length:j + length + 12].strip().startswith(b"endstream"):
                    raw = data[j:j + length]
                else:
                    end = data.find(b"endstream", j)
                    raw = data[j:end].rstrip(b"\r\n") if end > 0 else data[j:]
                obj = Stream(obj, raw)
        elif num in self.packed:
            body, i = self.packed[num]
            obj = value(body, i)[0]
        else:
            obj = None
        self.cache[num] = obj
        return obj

    def resolve(self, item, depth=0):
        while isinstance(item, Ref) and depth < 32:
            item, depth = self.get(item.num), depth + 1
        return item

    def decode(self, stream):
        data = stream.raw
        filters = as_list(self.resolve(stream.get("Filter")))
        parms = as_list(self.resolve(stream.get("DecodeParms")))
        for k, name in enumerate(filters):
            parm = self.resolve(parms[k]) if k < len(parms) else None
            if name in ("FlateDecode", "Fl"):
                try:
                    data = zlib.decompress(data)
                except zlib.error:
                    data = zlib.decompressobj().decompress(data)
                if isinstance(parm, dict) and (parm.get("Predictor") or 1) >= 10:
                    data = unpredict(data, parm.get("Columns") or 1, parm.get("Colors") or 1,
                                     parm.get("BitsPerComponent") or 8)
            elif name in ("ASCIIHexDecode", "AHx"):
                digits = re.sub(rb"\s", b"", data).rstrip(b">")
                data = bytes.fromhex((digits + b"0" * (len(digits) % 2)).decode())
            elif name in ("ASCII85Decode", "A85"):
                data = base64.a85decode(re.sub(rb"\s", b"", data).removeprefix(b"<~").removesuffix(b"~>"))
            else:
                raise PDFError(f"filter {name} not supported for inspection")
        return data

    def _trailer(self):
        at = self.data.rfind(b"trailer")
        trailer = {}
        if at >= 0:
            try:
                trailer = value(self.data, at + 7)[0]
            except (PDFError, ValueError, IndexError):
                trailer = {}
        if "Root" not in trailer:  # cross-reference streams carry the trailer keys
            for num in sorted(self.offsets, key=self.offsets.get, reverse=True):
                obj = self.get(num)
                if isinstance(obj, Stream) and obj.get("Type") == "XRef":
                    trailer = {**obj.info, **trailer}
                    break
        if "Root" not in trailer:
            for num in self.offsets:
                obj = self.get(num)
                if isinstance(obj, dict) and obj.get("Type") == "Catalog":
                    trailer["Root"] = Ref((num, 0))
                    break
        return trailer

    # structure
    @property
    def catalog(self):
        root = self.resolve(self.trailer.get("Root"))
        if not isinstance(root, dict):
            raise PDFError("no document catalog")
        return root

    def pages(self):
        out, seen = [], set()

        def walk(ref, inherited):
            node = self.resolve(ref)
            key = ref.num if isinstance(ref, Ref) else id(node)
            if not isinstance(node, dict) or key in seen:
                return
            seen.add(key)
            inherit = dict(inherited)
            for name in ("Resources", "MediaBox", "CropBox", "Rotate"):
                if name in node:
                    inherit[name] = node[name]
            if "Kids" in node:
                for kid in as_list(self.resolve(node["Kids"])):
                    walk(kid, inherit)
            else:
                out.append((ref, node, inherit))

        walk(self.catalog.get("Pages"), {})
        return out

    def info(self):
        info = self.resolve(self.trailer.get("Info"))
        return {k: text_string(self.resolve(v)) for k, v in info.items()} if isinstance(info, dict) else {}

    def page_index(self):
        return {ref.num: k + 1 for k, (ref, _, _) in enumerate(self.pages()) if isinstance(ref, Ref)}

    def destinations(self):
        """{anchor name or outline title: 1-based page} from /Dests, the /Names tree and the outline."""
        index, out = self.page_index(), {}

        def page_of(dest):
            dest = self.resolve(dest)
            if isinstance(dest, dict):
                dest = self.resolve(dest.get("D"))
            dest = as_list(dest)
            if dest and isinstance(dest[0], Ref):
                return index.get(dest[0].num)
            return None

        dests = self.resolve(self.catalog.get("Dests"))
        if isinstance(dests, dict):
            for name, dest in dests.items():
                page = page_of(dest)
                if page:
                    out[name] = page

        def tree(node, depth=0):
            node = self.resolve(node)
            if not isinstance(node, dict) or depth > 32:
                return
            pairs = as_list(self.resolve(node.get("Names")))
            for k in range(0, len(pairs) - 1, 2):
                page = page_of(pairs[k + 1])
                if page:
                    out.setdefault(text_string(pairs[k]), page)
            for kid in as_list(self.resolve(node.get("Kids"))):
                tree(kid, depth + 1)

        names = self.resolve(self.catalog.get("Names"))
        if isinstance(names, dict):
            tree(names.get("Dests"))
        return out

    def outline(self):
        items, seen = [], set()
        root = self.resolve(self.catalog.get("Outlines"))

        def walk(ref, depth):
            while ref is not None and isinstance(ref, Ref) and ref.num not in seen and depth < 16:
                seen.add(ref.num)
                node = self.resolve(ref)
                if not isinstance(node, dict):
                    return
                items.append((depth, text_string(self.resolve(node.get("Title")))))
                walk(node.get("First"), depth + 1)
                ref = node.get("Next")

        if isinstance(root, dict):
            walk(root.get("First"), 0)
        return items

    # fonts and marks
    def fonts_in(self, resources, seen=None):
        """{font object key: font dict} declared in resources, including inside form XObjects."""
        seen = set() if seen is None else seen
        resources, out = self.resolve(resources), {}
        if not isinstance(resources, dict):
            return out
        fonts = self.resolve(resources.get("Font"))
        if isinstance(fonts, dict):
            for ref in fonts.values():
                font = self.resolve(ref)
                if isinstance(font, dict):
                    out[ref.num if isinstance(ref, Ref) else id(font)] = font
        xobjects = self.resolve(resources.get("XObject"))
        if isinstance(xobjects, dict):
            for ref in xobjects.values():
                obj = self.resolve(ref)
                key = ref.num if isinstance(ref, Ref) else id(obj)
                if isinstance(obj, Stream) and obj.get("Subtype") == "Form" and key not in seen:
                    seen.add(key)
                    out.update(self.fonts_in(obj.get("Resources"), seen))
        return out

    def font_record(self, font):
        subtype = str(self.resolve(font.get("Subtype")) or "")
        descriptor = self.resolve(font.get("FontDescriptor"))
        base = self.resolve(font.get("BaseFont"))
        if base is None and isinstance(descriptor, dict):
            base = self.resolve(descriptor.get("FontName"))
        base = str(base or self.resolve(font.get("Name")) or "(unnamed)")
        if subtype == "Type0":
            descendants = as_list(self.resolve(font.get("DescendantFonts")))
            child = self.resolve(descendants[0]) if descendants else {}
            descriptor = self.resolve(child.get("FontDescriptor")) if isinstance(child, dict) else None
        embedded = subtype == "Type3" or (isinstance(descriptor, dict) and any(
            k in descriptor for k in ("FontFile", "FontFile2", "FontFile3")))
        name = re.sub(r"^[A-Z]{6}\+", "", base)
        return {"name": name, "subtype": subtype, "embedded": embedded, "subset": name != base}

    def type3_names(self):
        names = set()
        for _, _, inherit in self.pages():
            for font in self.fonts_in(inherit.get("Resources")).values():
                record = self.font_record(font)
                if record["subtype"] == "Type3":
                    names.add(record["name"])
        return names

    def font_names(self):
        names = set()
        for _, _, inherit in self.pages():
            for font in self.fonts_in(inherit.get("Resources")).values():
                names.add(self.font_record(font)["name"])
        return names

    def marks(self, content, resources, memo, depth=0):
        """Count text shows, path paints, images, shadings in a content stream (recursing into forms)."""
        counts = {"text": 0, "paths": 0, "images": 0, "shadings": 0}
        resources = self.resolve(resources) or {}
        xobjects = self.resolve(resources.get("XObject")) if isinstance(resources, dict) else None
        i, n, operands = 0, len(content), []
        while i < n:
            i = skip(content, i)
            if i >= n:
                break
            c = content[i:i + 1]
            try:
                if c in b"(<[/" or NUMBER.match(content, i):
                    item, i = value(content, i)
                    operands.append(item)
                    continue
            except (PDFError, ValueError, IndexError):
                i += 1
                continue
            m = REGULAR.match(content, i)
            if not m:
                i += 1
                continue
            op, i = m.group(0), m.end()
            if op in SHOW:
                counts["text"] += 1
            elif op in PAINT:
                counts["paths"] += 1
            elif op == b"sh":
                counts["shadings"] += 1
            elif op == b"BI":
                end = re.search(rb"\sEI(?=[\s]|$)", content[i:])
                i = i + end.end() if end else n
                counts["images"] += 1
            elif op == b"Do" and operands and isinstance(xobjects, dict):
                ref = xobjects.get(str(operands[-1]))
                obj = self.resolve(ref)
                if isinstance(obj, Stream):
                    if obj.get("Subtype") == "Image":
                        counts["images"] += 1
                    elif obj.get("Subtype") == "Form" and depth < 12:
                        key = ref.num if isinstance(ref, Ref) else id(obj)
                        if key not in memo:
                            memo[key] = {}
                            try:
                                memo[key] = self.marks(self.decode(obj), obj.get("Resources") or resources,
                                                       memo, depth + 1)
                            except (PDFError, zlib.error, ValueError):
                                memo[key] = {}
                        for k, v in memo[key].items():
                            counts[k] += v
            operands = []
        return counts

    def page_content(self, page):
        parts = []
        for ref in as_list(self.resolve(page.get("Contents"))):
            stream = self.resolve(ref)
            if isinstance(stream, Stream):
                parts.append(self.decode(stream))
        return b"\n".join(parts)


# ---- Report ----------------------------------------------------------------------------------
def size_name(width, height):
    for name, (w, h) in PAGE_SIZES.items():
        if abs(w - width) < 3 and abs(h - height) < 3:
            return f"{name} portrait"
        if abs(h - width) < 3 and abs(w - height) < 3:
            return f"{name} landscape"
    return "custom"


def inspect(path):
    data = Path(path).read_bytes()
    pdf = PDF(data)
    pages, fonts, memo = [], {}, {}
    for number, (ref, page, inherit) in enumerate(pdf.pages(), start=1):
        box = [float(pdf.resolve(v)) for v in as_list(pdf.resolve(inherit.get("MediaBox")))] or [0, 0, 612, 792]
        width, height = abs(box[2] - box[0]), abs(box[3] - box[1])
        if (pdf.resolve(inherit.get("Rotate")) or 0) % 180 == 90:
            width, height = height, width
        try:
            counts = pdf.marks(pdf.page_content(page), inherit.get("Resources"), memo)
            error = None
        except (PDFError, zlib.error, ValueError) as exc:
            counts, error = {"text": 0, "paths": 0, "images": 0, "shadings": 0}, str(exc)
        for key, font in pdf.fonts_in(inherit.get("Resources")).items():
            record = fonts.setdefault(key, pdf.font_record(font))
            record.setdefault("pages", []).append(number)
        links = {"internal": 0, "external": 0, "local": 0}
        local_targets = []
        for annot in as_list(pdf.resolve(page.get("Annots"))):
            annot = pdf.resolve(annot)
            if not isinstance(annot, dict) or annot.get("Subtype") != "Link":
                continue
            action = pdf.resolve(annot.get("A")) or {}
            kind = action.get("S") if isinstance(action, dict) else None
            uri = text_string(pdf.resolve(action.get("URI"))) if isinstance(action, dict) else None
            if annot.get("Dest") is not None or kind == "GoTo":
                links["internal"] += 1
            elif kind == "URI" and uri and re.match(r"(?i)(https?|mailto|tel):", uri):
                links["external"] += 1
            else:
                links["local"] += 1
                local_targets.append(uri or str(kind))
        pages.append({"page": number, "width_pt": round(width, 2), "height_pt": round(height, 2),
                      "marks": counts, "links": links, "local_links": local_targets, "error": error})
    meta = pdf.info()
    outline = pdf.outline()
    catalog = pdf.catalog
    mark_info = pdf.resolve(catalog.get("MarkInfo"))
    return {
        "file": str(path), "bytes": len(data), "version": pdf.version, "pages": pages,
        "fonts": sorted(fonts.values(), key=lambda f: f["name"]),
        "title": meta.get("Title"), "producer": meta.get("Producer"),
        "lang": text_string(pdf.resolve(catalog.get("Lang"))),
        "tagged": bool(isinstance(mark_info, dict) and mark_info.get("Marked")),
        "bookmarks": len(outline),
    }


def evaluate(report, expect_size=None, allow_unembedded=False):
    errors, warnings = [], []
    pages = report["pages"]
    if not pages:
        errors.append("the document has no pages")
    sizes = {}
    for page in pages:
        sizes.setdefault((round(page["width_pt"]), round(page["height_pt"])), []).append(page["page"])
    if len(sizes) > 1:
        detail = "; ".join(f"{w}×{h} pt on p. {fmt_pages(p)}" for (w, h), p in sizes.items())
        errors.append(f"page sizes differ: {detail}")
    if expect_size and pages:
        want = PAGE_SIZES["A4" if expect_size == "a4" else "Letter"]
        bad = [p["page"] for p in pages if not (abs(p["width_pt"] - want[0]) < 3 and abs(p["height_pt"] - want[1]) < 3)]
        if bad:
            errors.append(f"not {expect_size.upper()} portrait: p. {fmt_pages(bad)}")
    blank = [p["page"] for p in pages if not any(p["marks"].values())]
    if blank:
        errors.append(f"blank pages: p. {fmt_pages(blank)}")
    sparse = [p["page"] for p in pages if p["page"] not in blank and p["page"] > 1
              and p["marks"]["images"] == 0 and p["marks"]["shadings"] == 0
              and p["marks"]["text"] <= 4 and p["marks"]["paths"] <= 2]
    if sparse:
        warnings.append(f"sparse pages (running heads or a stray line only?): p. {fmt_pages(sparse)}")
    unreadable = [p["page"] for p in pages if p["error"]]
    if unreadable:
        errors.append(f"content could not be read: p. {fmt_pages(unreadable)}")
    loose = [f["name"] for f in report["fonts"] if not f["embedded"]]
    if loose:
        (warnings if allow_unembedded else errors).append("fonts not embedded: " + ", ".join(sorted(set(loose))))
    drawn = sorted({f["name"] for f in report["fonts"] if f["subtype"] == "Type3"})
    if drawn:
        warnings.append("Type 3 fonts (glyphs drawn as outlines; Chrome does this for variable fonts): "
                        + ", ".join(drawn) + ". Use static instances.")
    if not report["title"]:
        warnings.append("no document title (set <title> in the HTML or /Title in the PDF)")
    local = sorted({t for p in pages for t in p["local_links"]})
    if local:
        warnings.append(f"{len(local)} link(s) to local files, which break once the PDF is sent: " + ", ".join(local[:3]))
    return errors, warnings


def fmt_pages(numbers):
    numbers, out, k = sorted(numbers), [], 0
    while k < len(numbers):
        j = k
        while j + 1 < len(numbers) and numbers[j + 1] == numbers[j] + 1:
            j += 1
        out.append(str(numbers[k]) if j == k else f"{numbers[k]}–{numbers[j]}")
        k = j + 1
    return ", ".join(out)


def summary(report, errors, warnings):
    pages = report["pages"]
    first = pages[0] if pages else {"width_pt": 0, "height_pt": 0}
    w, h = first["width_pt"], first["height_pt"]
    head = (f"{Path(report['file']).name}: {len(pages)} pages, {size_name(w, h)} "
            f"{w / 72 * 25.4:.0f} × {h / 72 * 25.4:.0f} mm, {report['bytes'] / 1024:.0f} KB, PDF {report['version']}")
    embedded = [f for f in report["fonts"] if f["embedded"]]
    loose = [f for f in report["fonts"] if not f["embedded"]]
    names = sorted({f["name"] for f in report["fonts"]})
    vector = [p["page"] for p in pages if p["marks"]["paths"] or p["marks"]["shadings"]]
    raster = sum(p["marks"]["images"] for p in pages)
    links = {k: sum(p["links"][k] for p in pages) for k in ("internal", "external", "local")}
    blank = [p["page"] for p in pages if not any(p["marks"].values())]
    sizes = {(round(p["width_pt"]), round(p["height_pt"])) for p in pages}
    rows = [
        ("pages", f"{len(pages)}"),
        ("page sizes", f"{len(sizes)} distinct" + ("" if len(sizes) <= 1 else "  ERROR")),
        ("blank pages", f"{len(blank)}" + (f"  p. {fmt_pages(blank)}" if blank else "")),
        ("fonts", f"{len({f['name'] for f in embedded})} embedded, {len({f['name'] for f in loose})} not embedded"
                  f" ({len(report['fonts'])} font objects)" + (f": {', '.join(names)}" if names else "")),
        ("pages with text", f"{sum(1 for p in pages if p['marks']['text'])}"),
        ("pages with vector art", f"{len(vector)}"),
        ("raster images", f"{raster}"),
        ("links", f"{sum(links.values())} (internal {links['internal']}, external {links['external']}, local file {links['local']})"),
        ("bookmarks", f"{report['bookmarks']}"),
        ("title", f"\"{report['title']}\"" if report["title"] else "missing"),
        ("tagged / language", f"{'yes' if report['tagged'] else 'no'} / {report['lang'] or 'not set'}"),
    ]
    lines = [head] + [f"  {label:<22} {text}" for label, text in rows]
    lines += [f"  error: {e}" for e in errors] + [f"  warning: {w}" for w in warnings]
    lines.append(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return "\n".join(lines)


# ---- Rendering ---------------------------------------------------------------------------------
def find_chrome(explicit=None):
    candidates = [explicit, os.environ.get("CHROME"),
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Chromium.app/Contents/MacOS/Chromium",
                  "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]
    candidates += [shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium",
                                             "chromium-browser", "chrome")]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


def render(pdf_path, out_dir, dpi=50, chrome=None):
    """Rasterise every page; return (list of PNGs, contact sheet or None, note)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("page-*.png"):
        old.unlink()
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf_path), str(out_dir / "page")],
                       check=True, capture_output=True, timeout=300)
    elif shutil.which("gs"):
        subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=png16m", f"-r{dpi}",
                        "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
                        f"-sOutputFile={out_dir / 'page-%02d.png'}", str(pdf_path)],
                       check=True, capture_output=True, timeout=300)
    else:
        return [], None, ("no PDF rasteriser found (install poppler for pdftoppm, or Ghostscript); "
                          "open the PDF in a viewer and look at every page instead")
    pngs = sorted(out_dir.glob("page-*.png"), key=lambda p: int(re.findall(r"\d+", p.stem)[-1]))
    chrome = find_chrome(chrome)
    if not chrome or not pngs:
        return pngs, None, "pages rendered; Chrome not found, so no contact sheet"
    columns, thumb = 4, 260
    ratio = 1.414
    rows = -(-len(pngs) // columns)
    cell_h = int(thumb * ratio) + 26
    width, height = columns * (thumb + 16) + 16, rows * (cell_h + 16) + 16
    cells = "".join(f'<figure><img src="{p.resolve().as_uri()}"><figcaption>{k}</figcaption></figure>'
                    for k, p in enumerate(pngs, start=1))
    page = (f"<!doctype html><meta charset=utf-8><style>body{{margin:0;padding:8px;background:#8a8a8a;"
            f"display:grid;grid-template-columns:repeat({columns},{thumb}px);gap:16px;font:12px sans-serif;color:#fff}}"
            f"figure{{margin:8px}}img{{width:{thumb}px;display:block;box-shadow:0 1px 4px #0006;background:#fff}}"
            f"figcaption{{text-align:center;margin-top:4px}}</style>{cells}")
    sheet = out_dir / "contact.png"
    with tempfile.TemporaryDirectory(prefix="inkset-sheet-") as tmp:
        index = Path(tmp) / "sheet.html"
        index.write_text(page, encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        f"--user-data-dir={Path(tmp) / 'profile'}", "--allow-file-access-from-files",
                        f"--window-size={width},{height}", f"--screenshot={sheet}", index.as_uri()],
                       capture_output=True, timeout=120)
    return pngs, sheet if sheet.exists() else None, "rendered with " + ("pdftoppm" if shutil.which("pdftoppm") else "Ghostscript")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("pdf")
    parser.add_argument("--expect-size", choices=["a4", "letter"])
    parser.add_argument("--allow-unembedded", action="store_true", help="report unembedded fonts as a warning")
    parser.add_argument("--render", metavar="DIR", help="write page PNGs and contact.png here")
    parser.add_argument("--dpi", type=int, default=50)
    parser.add_argument("--chrome")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = inspect(args.pdf)
    except (OSError, PDFError, ValueError, IndexError, zlib.error) as error:
        print(f"{args.pdf}: cannot read: {error}")
        return 1
    errors, warnings = evaluate(report, args.expect_size, args.allow_unembedded)
    if args.render:
        try:
            pngs, sheet, note = render(args.pdf, args.render, args.dpi, args.chrome)
        except (subprocess.SubprocessError, OSError) as error:
            pngs, sheet, note = [], None, f"render failed: {error}"
        report["render"] = {"pages": [str(p) for p in pngs], "contact_sheet": str(sheet) if sheet else None,
                            "note": note}
    report["errors"], report["warnings"] = errors, warnings
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(summary(report, errors, warnings))
        if args.render:
            r = report["render"]
            print(f"  render: {len(r['pages'])} PNG(s) in {args.render}"
                  + (f", contact sheet {r['contact_sheet']}" if r["contact_sheet"] else "") + f" ({r['note']})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
