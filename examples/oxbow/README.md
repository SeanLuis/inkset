# OXBOW

A fictional identity for a river-freight cooperative that runs electric barges on a meandering river and cargo bikes for the last mile. Dock crews identify a barge from the quay at 40 m, customers scan a shipping label, and app users find the icon on a home screen. The hardest use is a black-only thermal shipping label at 203 dpi. The identity is a wordmark with one redrawn letter; decisions and measurements are in the [project sheet](project-sheet.md).

![OXBOW construction sheet: the wordmark on its cap line and baseline with hand-kerning values, and the second O enlarged with the lake's circle, band and neck angle](previews/oxbow_02_construction.png)

## The wordmark

The obvious answer, an anchor or a wave beside a light geometric sans in wide tracking, was written down before sketching and avoided. Of three routes, a white channel winding through the word and an OX over BOW stack were rejected. The chosen route redraws one letter.

- The name is set in Archivo 2.001 at wght 900 and wdth 118, shaped with HarfBuzz and outlined. Hand kerning adds −18, −10 and −6 font units after the font's own kerning.
- The counter of the second O becomes a horseshoe lake: a band of uniform width with round ends, opening up and to the right toward the W. An oxbow lake is a river bend cut off from the flow.
- The reversed files are outlined from wght 850, so stems are 21 units thinner, and the lake band follows the wider counter (124 instead of 113 units).
- Below 84 px the lake band drops under 2 px, so a micro wordmark restores the font's plain O. The lake O alone is the mark for the app icon and favicon, with its own micro file.

## In this folder

| Path | Contents |
| --- | --- |
| [`generate.py`](generate.py) | The model. Writes masters, sheets, `brand.json` and, on request, the previews |
| [`geometry.py`](geometry.py) | Parses the font outlines, draws the lake and measures it |
| [`masters/`](masters/) | 8 SVG files: wordmark positive, reversed on paper and on signal, one-colour and micro; the mark and its micro; the app-icon layer |
| [`sheets/`](sheets/) | Manual sheets 01–08, from routes to applications |
| [`previews/`](previews/) | PNG renders of the sheets and the 1× and 2× reduction ladder |
| [`outlines/`](outlines/) | Frozen Archivo outlines at wght 900 and wght 850 |
| [`brand.json`](brand.json) | Palette, fonts, unit, clear space, files with minimum sizes and declared optical variants |

## Rebuild

```sh
python3 generate.py              # writes masters/, sheets/ and brand.json
python3 generate.py --previews   # also renders previews/*.png with headless Chrome
python3 generate.py --out DIR    # writes the same tree somewhere else
python3 ../../plugins/inkset/scripts/check_svg.py masters/*.svg --manifest brand.json --render
```

Python standard library only. The outlines were written once from Archivo with [`../_tools/outline_text.py`](../_tools/outline_text.py), so the generator never reads a font file.

## Manual

[manual.md](manual.md) is the editable source. [manual.pdf](manual.pdf) and [manual.html](manual.html) are built from it with Inkset's [`build_manual.py`](../../plugins/inkset/scripts/build_manual.py). It covers file choice, construction, optical variants, clear space, minimum sizes, colour, typography, co-branding, applications, misuse and production.

## Typefaces

- **Archivo** 2.001, SIL Open Font License 1.1. The wordmark source (outlined) and the display, body and label face.
- **IBM Plex Mono** Medium for manifests and label data. SIL Open Font License 1.1.

The wordmark is never set in live type, because the lake exists only in the files.

## Not tested yet

- A thermal label printed at 16 mm on the real stock.
- A hull mock-up at 1:1 read from 40 m. The 330 mm cap height comes from a sign-industry rule of thumb.
- Paint and vinyl drawdowns for Barge Black, Signal Yellow and Hull White. All print values are pending.
- The reversed art judged in paint, not only on screen.

The route choice is the studio's proposal; a fictional brand has no client approval. Signal Yellow is for fields only: as type on white it measures 1.62:1.
