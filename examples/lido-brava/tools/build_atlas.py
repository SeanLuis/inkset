"""Build glyph atlases so the sheets set their captions in the brand typefaces
without depending on installed fonts. Requires: pip install fonttools uharfbuzz

    python3 tools/build_atlas.py FONT.ttf --out outlines/atlas-barlow-regular.json

The atlas holds, per character, the advance width and the outline (font units,
baseline at 0, y down) plus every non-zero kerning pair HarfBuzz applies between
the characters of the set. generate.py lays out text from it with the standard
library only. Captions on sheets are therefore paths, exactly like the masters.
"""
import argparse
import json
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

CHARSET = "".join(chr(c) for c in range(32, 127)) + "·×–—−’“”→←↑↓°éáíóúñÉÁÑ≥≤±"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("font", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    font = TTFont(args.font)
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"]
    chars = [c for c in CHARSET if ord(c) in cmap]
    fmt = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    glyphs = {}
    for c in chars:
        name = cmap[ord(c)]
        pen = SVGPathPen(glyph_set, ntos=fmt)
        glyph_set[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
        glyphs[c] = {"advance": hmtx[name][0], "d": pen.getCommands()}
    hb_font = hb.Font(hb.Face(hb.Blob.from_file_path(str(args.font))))
    kerning = {}
    for a in chars:
        for b in chars:
            if a == " " or b == " ":
                continue
            buf = hb.Buffer()
            buf.add_str(a + b)
            buf.guess_segment_properties()
            hb.shape(hb_font, buf, {"kern": True, "liga": False})
            first = buf.glyph_positions[0].x_advance
            delta = first - glyphs[a]["advance"]
            if delta:
                kerning[a + b] = delta
    name = font["name"]
    data = {
        "family": str(name.getName(16, 3, 1, 0x409) or name.getName(1, 3, 1, 0x409)),
        "style": str(name.getName(17, 3, 1, 0x409) or name.getName(2, 3, 1, 0x409)),
        "version": str(name.getName(5, 3, 1, 0x409)),
        "license": "SIL Open Font License 1.1",
        "units_per_em": font["head"].unitsPerEm,
        "cap_height": font["OS/2"].sCapHeight,
        "x_height": font["OS/2"].sxHeight,
        "glyphs": glyphs,
        "kerning": kerning,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"{args.out}: {len(glyphs)} glyphs, {len(kerning)} kerning pairs")


if __name__ == "__main__":
    main()
