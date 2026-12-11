# Tessera

A fictional identity for a mosaic conservation studio. Museum curators and site visitors need to recognise the studio on a hoarding from 10 m, clients find its reports in a shared folder by the cover mark, and followers see it as a 40 px avatar. The hardest uses are a 16 px favicon and a 2.4 m vinyl hoarding in raking daylight. It is a detailed symbol with a separate wordmark; the brief, shape inventory and accepted checker findings are in the [project sheet](project-sheet.md).

![Tessera plate 03: the shape inventory, the full, simplified and micro tiers, and the reduction ladder from 96 to 16 px with the tier to use at each size framed in gold](previews/03-tiers.png)

## The symbol

The obvious answer, a 3 × 3 grid of squares with one missing, was written down first, along with a Greek column and a laurel wreath. The chosen route is a round floor of glass tesserae with one empty socket in the border and a gold tile hanging just outside it, turned 14° as it is set. The studio fills losses; the mark shows the loss and the act of filling it.

- **Andamento.** The field rows curve out from the socket, so the floor points at the gold tile. An earlier centre outside the disc read as a rotated grid.
- **Joints.** Every joint is built from rays shifted by half a joint, so it stays exactly G wide on every curve.
- **Tiers.** The switch sizes are computed, not chosen by eye: `generate.py` picks the smallest size at which each tier's joint is still a whole pixel.

| Tier | Pieces | Joint | Use from |
| --- | --- | --- | --- |
| Full | 167 | 1.5u | 96 px |
| Simplified | 58 | 2.6u | 48 px |
| Micro | 10 | 8u | 16 px |

Reversed files open every joint by 0.3u. The wordmark is Alegreya Sans SC Medium, respaced, with the A drawn without its bar and a 92-unit tile in its counter. In the lockups the descriptor is locked to the width of the name.

## In this folder

| Path | Contents |
| --- | --- |
| [`generate.py`](generate.py) | The model. Writes every master, plate and `brand.json` |
| [`masters/`](masters/) | 18 SVG files: three tiers in lapis, reversed marble and one-colour tufa, plus gold foil for the full and simplified tiers; the wordmark; horizontal lockups (lapis, reversed, one-colour) and a stacked lockup; two app icon layers |
| [`sheets/`](sheets/) | Plates 01–08, from routes to applications |
| [`previews/`](previews/) | PNG renders of the plates and three contact sheets of the symbol at 16–96 px |
| [`outlines/`](outlines/) | Frozen outlines for the name and the descriptor |
| [`brand.json`](brand.json) | Palette, type, tiers, minimum sizes, optical variants and files |
| [`manual-theme.css`](manual-theme.css) | Extra print styles for the PDF: each landscape plate gets its own page, turned 90° |

## Rebuild

```sh
python3 generate.py              # writes masters/, sheets/ and brand.json
python3 generate.py --previews   # also renders previews/*.png with headless Chrome
python3 ../../plugins/inkset/scripts/check_svg.py masters/*.svg sheets/*.svg --manifest brand.json --render
```

Python standard library only. The wordmark outlines were frozen once from Alegreya Sans SC with [`../_tools/outline_text.py`](../_tools/outline_text.py); the generator never reads a font. The checker reports 0 errors. The warnings that remain, and why each is accepted, are listed in the project sheet.

## Manual

[manual.md](manual.md) is the editable source and [manual.pdf](manual.pdf) the printed edition, built with Inkset's [`build_manual.py`](../../plugins/inkset/scripts/build_manual.py) and `--theme manual-theme.css`. There is no HTML copy in this folder. The manual covers file choice, construction, clear space, the responsive set, colour, typography, co-branding, applications, misuse and production.

## Typefaces

All SIL Open Font License 1.1, from the Alegreya superfamily (Huerta Tipográfica):

- **Alegreya Sans SC** Medium 2.003 for the wordmark (outlined) and Regular for the descriptor.
- **Alegreya** for report titles, plate titles and running text.
- **Alegreya Sans** for labels, captions and interface text.

## Not tested yet

- CMYK and spot values for every colour. The palette is proposed from screen values only.
- A press proof of the 0.2 mm joint.
- A foil test of the simplified tier on the card stock.
- A vinyl sample of the hoarding at 1:1.
- A hand-hinted 16 px favicon raster. The micro SVG holds at 16 px, but its ring tiles land between pixels.

The route choice and type choice are recorded as proposals for a fictional client.
