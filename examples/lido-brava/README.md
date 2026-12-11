# Lido Brava

A fictional identity for a city seawater pool. Swimmers and passers-by on the coastal path need to recognise the pool from the promenade, find their session on the lane board and pick the app from a phone grid. The hardest uses in the brief are an app icon with a 24 px symbol, a 14 mm lockup on a wristband and a one-colour silicone print on a swim cap. The brief was written to run Inkset end to end; decisions and evidence are recorded in the [project sheet](project-sheet.md).

![Lido Brava: the pool-ladder symbol beside the name in Lido Blue on Tile White, and the reversed symbol with its two small sizes on Deep End](previews/hero.png)

## The mark

The obvious answer for the sector, a sun over a wave or a swimmer pictogram, was drawn first on sheet 01 and rejected. The symbol is a pool ladder seen from the water. Two rails rise, crook outward over the coping and come down onto the deck. The coping band is cut 1u on each side of a rail, so the rails visibly pass over the edge. Two rungs stand in the water below.

- The master is a 32 × 32u square with a 3u rail, so every straight edge lands on a whole pixel at 32 px.
- Below 32 px the coping cuts fill in. A separate micro drawing on a 16 px grid drops the middle coping piece and keeps rails, crooks and both rungs on whole pixels.
- The name is Barlow Condensed SemiBold, outlined and re-spaced. In the horizontal lockup its cap line sits on the top of the coping and its baseline under the first rung.
- Reversed files thin the rails, rungs and coping from 3u to 2.82u and set the name in the Medium cut.

This is version 1.1. Version 1.0 was withdrawn: it read as the Hangul syllable 깁, and a 2u "refraction" shift looked like misregistration at 16–48 px. [Before](previews/before-v0-hero.png) · [Ladder variants](previews/review-ladder-variants.png)

## In this folder

| Path | Contents |
| --- | --- |
| [`generate.py`](generate.py) | The model. Writes every master, sheet and `brand.json` |
| [`masters/`](masters/) | 18 SVG files: symbol, micro, name, horizontal, two-line and stacked lockups, app icon. Positive blue, reversed and one-colour black |
| [`sheets/`](sheets/) | Manual sheets 01–08, from routes to applications |
| [`previews/`](previews/) | PNG renders of the sheets, contact sheets for the symbol and the micro, and the v1.0 before images |
| [`outlines/`](outlines/) | Frozen glyph outlines and caption atlases in JSON |
| [`tools/build_atlas.py`](tools/build_atlas.py) | Builds the caption atlases from a font file (fonttools and uharfbuzz) |
| [`brand.json`](brand.json) | Palette, type, clear space, minimum sizes and the file list |
| [`viraje/`](viraje/README.md) | A later redesign of the same brief, see below |

## Rebuild

```sh
python3 generate.py              # writes masters/, sheets/ and brand.json here
python3 generate.py --out DIR    # writes the same tree somewhere else
python3 ../../plugins/inkset/scripts/check_svg.py --manifest brand.json masters/*.svg sheets/*.svg --render
```

Python standard library only. The type comes from `outlines/*.json`, built once with [`tools/build_atlas.py`](tools/build_atlas.py) and [`../_tools/outline_text.py`](../_tools/outline_text.py), so the generator never reads a font file. Font files are not distributed here.

## Manual

[manual.md](manual.md) is the editable source. [manual.pdf](manual.pdf) and [manual.html](manual.html) are built from it with Inkset's [`build_manual.py`](../../plugins/inkset/scripts/build_manual.py). It covers file choice, construction, clear space, minimum sizes per lockup, colour, typography, co-branding, applications, misuse and production.

## Typefaces

- **Barlow Condensed** 1.408, SemiBold for the name and Medium for the reversed lockups. Jeremy Tribby, SIL Open Font License 1.1. Used for signs, numbers, labels and headings.
- **Barlow** 1.408, Regular and SemiBold, for paragraphs and screen text. SIL Open Font License 1.1.

The name ships as outlines, so no master depends on an installed font.

## Viraje

[`viraje/`](viraje/README.md) holds a second proposal for the same brief, linked from the top of the project sheet. It replaces the name with **Viraje**, the turn a swimmer makes at the wall, and the ladder with two paths turning about one point. Its application is a lane board. It has its own generator, masters and `brand.json`, and its name starts from Archivo 800. Its README is in Spanish.

## Not tested yet

- Press proof of every CMYK and Pantone reference. The print values in `brand.json` are proposals.
- Print minimum sizes, including the wristband at 14 mm.
- An enamel sign read at 10 and 30 m.
- The silicone swim-cap print.
- A second reader for the script-resemblance check.
- No trademark search is recorded for the name.

The contrast figures (Lido Blue 4.85:1 on Tile White, Tile White 13.4:1 on Deep End) are computed with the WCAG 2.2 formula, not measured on a sign.
