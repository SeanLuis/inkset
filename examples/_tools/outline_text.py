"""Convert a word set in a licensed font into SVG outline data for a wordmark.

The brand generators in this folder are Python standard library only. They never
read font files: they read the JSON that this tool writes once, so the wordmark
geometry is frozen, reviewable in Git and independent of the fonts installed on
the machine that opens the SVG.

Requirements (only for this tool): pip install fonttools uharfbuzz

    python3 outline_text.py FONT.ttf "OXBOW" --var wght=860 --var wdth=112 \
        --features kern --out ../oxbow/outlines/oxbow.json

Output units are font units with the baseline at y = 0 and y pointing down (SVG
convention). Each glyph keeps its own path so a generator can move, replace or
redraw a single letter. Shaping goes through HarfBuzz, so kerning and ligatures
come from the font itself; record any manual spacing change in the generator.
"""
import argparse
import json
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

NAME_IDS = {"family": 1, "style": 2, "version": 5, "license": 13, "license_url": 14, "copyright": 0}


def name_record(font, name_id):
    record = font["name"].getName(name_id, 3, 1, 0x409) or font["name"].getName(name_id, 1, 0, 0)
    return str(record) if record else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("font", type=Path)
    parser.add_argument("text")
    parser.add_argument("--var", action="append", default=[], help="axis=value, e.g. wght=700")
    parser.add_argument("--features", default="kern,liga", help="comma list of OpenType features")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    axes = {k: float(v) for k, v in (item.split("=") for item in args.var)}
    font = TTFont(args.font)
    source = {key: name_record(font, nid) for key, nid in NAME_IDS.items()}
    source["family"] = name_record(font, 16) or source["family"]   # typographic family
    if axes and "fvar" in font:
        font = instantiateVariableFont(font, axes)

    blob = hb.Blob.from_file_path(str(args.font))
    hb_font = hb.Font(hb.Face(blob))
    if axes:
        hb_font.set_variations(axes)
    buf = hb.Buffer()
    buf.add_str(args.text)
    buf.guess_segment_properties()
    features = {f: True for f in args.features.split(",") if f}
    hb.shape(hb_font, buf, features)

    glyph_set = font.getGlyphSet()
    order = font.getGlyphOrder()
    os2 = font["OS/2"]
    x, glyphs = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        pen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        glyph_set[name].draw(TransformPen(pen, (1, 0, 0, -1, x + pos.x_offset, -pos.y_offset)))
        glyphs.append({"char": args.text[info.cluster], "glyph": name, "x": x + pos.x_offset,
                       "advance": pos.x_advance, "d": pen.getCommands()})
        x += pos.x_advance

    data = {
        "text": args.text,
        "source": source,
        "file": args.font.name,
        "axes": axes,
        "features": sorted(features),
        "units_per_em": font["head"].unitsPerEm,
        "metrics": {"ascender": os2.sTypoAscender, "descender": os2.sTypoDescender,
                    "cap_height": getattr(os2, "sCapHeight", None), "x_height": getattr(os2, "sxHeight", None)},
        "advance": x,
        "glyphs": glyphs,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{args.out}: {len(glyphs)} glyphs, advance {x} units")


if __name__ == "__main__":
    main()
