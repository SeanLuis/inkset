# Ostra

A fictional identity for an oyster growers' cooperative on the Ría de Vadal, an estuary that is also fictional. Restaurant buyers and market staff pick a crate of Vadal oysters from a stack of other growers' crates at 1–2 m, and diners see the seal on menus and stickers. The hardest use is a one-colour hot-brand stamp on rough pine, about 40 mm wide. This is Inkset's example of a **detailed SVG** job; the brief, shape inventory and decisions are in the [project sheet](project-sheet.md).

![The Ostra seal in colour: a laid rope ring, OSTRA on the upper arc, an engraved oyster over tide lines, RÍA DE VADAL on the lower arc](previews/emblem-full-colour.png)

## The seal

The obvious answers for seafood, an open shell with a pearl, an anchor, a wave badge or a vintage "EST." badge, were written down first. The seal is an integrated emblem and is never split; smaller tiers stand in for it at small sizes.

- **Rope.** A laid rope of 68 S-shaped turns at a 40° lay. Strand width follows the local angle, so the 0.6u groove where one strand passes behind the next stays constant.
- **Shell.** Drawn from 20 designed points with a frilled lip of 17 waves. Five lamellae are the outline scaled about a pole above the hinge, so each one ends on the outline. Contour plate shadows replaced radial ribs, which turned the oyster into a scallop.
- **Lettering.** OSTRA and RÍA DE VADAL are set on arcs from outlined type. Two small separators carry the one accent colour.
- **Reversed.** Lines thin by 0.08–0.15u and rope grooves open by 0.15u, because pearl lines on slate spread.

## Tiers

| Tier | Use from | Contents |
| --- | --- | --- |
| Full | 160 px | Every shape, including the rope, plate shadows and origin line |
| Simplified | 64 px | No rope, plate shadows or origin line |
| Micro | 24 px | One cut at the frilled lip carries the shell |
| Favicon | 16 px | Ring and silhouette only; below 24 px the micro cut fuses |

The switch sizes come from a hairline floor and are shown on the reduction ladder of [sheet 04](sheets/04-tiers.svg).

## In this folder

| Path | Contents |
| --- | --- |
| [`emblem.py`](emblem.py) | The geometry model: every measurement of the seal |
| [`generate.py`](generate.py) | Composes the model into masters, sheets and `brand.json` |
| [`masters/`](masters/) | 11 SVG files: full, simplified and micro in colour and one ink, the one-ink favicon, the reversed full seal and three app icon files |
| [`sheets/`](sheets/) | Manual sheets 01–09, from routes to applications |
| [`previews/`](previews/) | PNG renders of the sheets and of the full colour seal |
| [`outlines/`](outlines/) | Frozen outlines for the name, the arc lines and the sheet titles |
| [`brand.json`](brand.json) | Palette, type, tiers, files and pending tests |
| [`banco-vadal/`](banco-vadal/README.md) | A later redesign of the same brief, see below |

## Rebuild

```sh
python3 generate.py    # writes masters/, sheets/ and brand.json next to this file
python3 ../../plugins/inkset/scripts/check_svg.py masters/*.svg sheets/*.svg --manifest brand.json --render
```

Python standard library only. The `outlines/*.json` files were written once from the fonts with [`../_tools/outline_text.py`](../_tools/outline_text.py). The project sheet records 0 errors from the checker on 20 files; the manual explains the warnings that remain.

## Manual

[manual.md](manual.md) is the editable source. [manual.pdf](manual.pdf) and [manual.html](manual.html) are built from it with Inkset's [`build_manual.py`](../../plugins/inkset/scripts/build_manual.py). It covers file choice, construction, clear space, the responsive set, colour, typography, applications, misuse and production.

## Typefaces

- **Zilla Slab** Bold 1.1 for the seal name, outlined. SIL Open Font License 1.1.
- **Archivo** 2.001 at weight 640 for the origin line, outlined. Archivo Regular, Medium and Bold for labels, menus and invoices. SIL Open Font License 1.1.

The seal ships as outlines, so it never depends on an installed font.

## Banco Vadal

[`banco-vadal/`](banco-vadal/README.md) holds a second proposal for the same cooperative, linked from the top of the project sheet. It renames the brand **Banco Vadal**, after the oyster bed and the estuary, and builds it around a harvest ticket whose detachable stub keeps the lot number on both halves. It has its own generator, masters and `brand.json`. Its README is in Spanish.

## Not tested yet

- A stamp proof on pine at 30, 40 and 60 mm.
- CMYK and spot values from an approved print. Every colour is a proposal.
- A thermal printer test of the simplified tier at 25 mm.
- The reversed file on a real print.

The critique rounds in the project sheet were judged on screen. Print minimums in the manual are proposals until physical proofs come back.
