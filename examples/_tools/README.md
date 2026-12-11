# Shared tools

Python helpers used by the example generators in [`examples/`](../). They hold plumbing, not design: layouts, colours and type choices live in each brand's own `generate.py`. Generators add this folder to `sys.path` and import from it.

## `svglib.py`

Low-level helpers, Python standard library only. Every brand generator in `examples/` imports it.

- `num` formats a coordinate with a fixed maximum precision and no trailing zeros.
- `svg_doc` wraps markup in a standalone SVG with an accessible name.
- `Outline` loads the glyph outlines written by `outline_text.py`.
- `luminance` and `contrast` compute WCAG 2.2 relative luminance and contrast ratios from sRGB hex colours.
- `write` writes a `{relative path: text}` map under a folder and returns the sorted paths.
- `polar` returns the point at a radius and angle in degrees from a centre.
- `transform_path` applies a point function to absolute M/L/H/V/C/Q/Z path data, as fontTools writes it.

## `outline_text.py`

Turns a word set in a licensed font into SVG outline data for a wordmark, and writes it as JSON. It shapes the text with HarfBuzz, so kerning and ligatures come from the font, and keeps one path per glyph so a generator can move, replace or redraw a single letter. Units are font units with the baseline at y = 0 and y pointing down.

This is the only tool here with dependencies (`pip install fonttools uharfbuzz`). It runs once per wordmark; the generators read the JSON it writes and never open a font file, so the wordmark geometry stays frozen and reviewable in Git.

```sh
python3 outline_text.py FONT.ttf "OXBOW" --var wght=860 --var wdth=112 \
    --features kern --out ../oxbow/outlines/oxbow.json
```

`--var` sets a variable-font axis and can repeat. `--features` takes a comma list of OpenType features (default `kern,liga`). Record any manual spacing change in the generator, not in the JSON.

## `specimen.py`

Places frozen outline lettering and prepares stand-alone artwork for the shorter case studies (Sietedientes, Viraje and Banco Vadal). It has small builders for paths, rectangles, groups and lines of type, `fit` and `name_at` to scale outline lettering into a given width, and `save_case`, which writes the masters, the sheets and a `brand.json` manifest with each file's role, minimum size and any declared optical variant. Standard library only; it builds on `svglib.py`.
