# Tessera · Identity manual · v1.0

**Intended use.** This manual is for the studio's conservators and project leads, and for the printers, sign makers and web developers who reproduce the Tessera identity on site hoardings, condition reports, stationery and screens. It applies from December 2026. The studio director keeps it up to date. Tessera is a fictional mosaic conservation studio, made as a worked example of the Inkset plugin. Every rule states a value, a unit, the edge it is measured from and the file it applies to. Every number comes from generate.py: change the model there and regenerate, never edit a number by hand.

## Choose a file

Pick the file here first. The value matrix under Colour says which ground each file belongs on.

All files live in `masters/` and are sRGB SVG, cropped to the ink. Print colour values are still pending (see Colour). Sizes are disc diameters: the width of the round mark, without the lifted tile.

| I need | File | Smallest disc | Grounds |
| --- | --- | --- | --- |
| Hoardings, report covers: 96 px or 16 mm and up | `tessera_symbol_full_lapis.svg` | 96 px · 16 mm | marble, white, mortar |
| The same on a dark ground | `tessera_symbol_full-negative_marble.svg` | 96 px · 16 mm | lapis, tufa, black |
| Headers, stationery, avatars: 48–95 px | `tessera_symbol_simplified_lapis.svg` | 48 px · 10 mm | light |
| The same on a dark ground | `tessera_symbol_simplified-negative_marble.svg` | 48 px · 10 mm | dark |
| Favicons, small avatars: 16–47 px | `tessera_symbol_micro_lapis.svg` | 16 px · 5 mm | light |
| The same on a dark ground | `tessera_symbol_micro-negative_marble.svg` | 16 px | dark |
| One colour: tags, stamps, thermal print, etching | `tessera_symbol_<tier>-one-color_tufa.svg` | as the tier | mid grey, stone, photo |
| Gold foil on the card | `tessera_symbol_<tier>-foil_gold.svg` (full, simplified) | 16 mm · 10 mm | lapis deep stock |
| Symbol and name | `tessera_lockup_horizontal_lapis.svg` | 96 px · 18 mm | light |
| Symbol and name, dark ground | `tessera_lockup_horizontal-negative_marble.svg` | 96 px · 18 mm | dark |
| Symbol and name, one colour | `tessera_lockup_horizontal-one-color_tufa.svg` | 96 px · 18 mm | light |
| Square formats | `tessera_lockup_stacked_lapis.svg` | 96 px | light |
| The name alone, for running heads | `tessera_name_wordmark_tufa.svg` | 12 px cap height (proposed) | light |
| App icon: two unmasked layers | `tessera_appicon-background_1024_lapis.svg` and `tessera_appicon-foreground_1024_marble.svg` | 1024 px layers | the system applies the mask |

The machine-readable twin is `brand.json`: palette roles, type roles, the model, clear space, tiers and the role of every file. Everyone reproduces from these files. Nobody redraws the mark or builds a new lockup.

## Recognize the mark

The name is **Tessera**: one word, capital T, never TESSERA in running text (the wordmark's capitals are the drawing, not the spelling). The mark is a disc of glass tesserae with one tile missing from the border ring at the upper right. That tile hangs just outside its socket, turned 14° and in smalti gold, as if a conservator were setting it back. The rows of the field ripple out from that socket, the way a mosaicist lays tesserae along the line of the work (*andamento*). The brief fact it carries: the studio's job is filling losses in old floors, and the loss is the subject of the mark.

Alt text: "Tessera" for the symbol alone; "Tessera, mosaic conservation" for a lockup; empty alt when the name is already written next to it.

![The four routes drawn before the mark was chosen](sheets/01-routes.svg)

## Mark type and independence of its parts

Tessera is a **symbol-first** identity. The symbol works alone wherever the studio is already named nearby: hoardings, report covers, avatars, the favicon. The name is a separate wordmark, drawn from Alegreya Sans SC with its A redrawn. Symbol and name combine only in the supplied lockups. The descriptor "Mosaic conservation" appears only inside the horizontal and stacked lockups, set to the exact width of the name.

The symbol comes in three tiers. Each is drawn by the same model with fewer, larger tiles, not scaled down from the tier above:

| Tier | Pieces | Joint | Use from | What it drops |
| --- | --- | --- | --- | --- |
| Full | 167 | 1.5u | 96 px disc | nothing |
| Simplified | 58 | 2.6u | 48–95 px | tonal variation reads as texture only; fewer rows |
| Micro | 10 | 8u | 16–47 px | the field; keeps ring, socket and gold tile |

## Construction and optics

> The construction grid is for large-format rebuilds and audits. For everything else, use the files in "Choose a file".

Unit: 1u = 1 viewBox unit of the masters. Origin: the disc centre; x to the right, y down.

| Element | Value (full tier) |
| --- | --- |
| Disc radius R | 60u |
| Border ring | 42 tiles, 7u deep, cut on rays from the centre |
| Field tiles | 7u, laid in rows of pitch 8.5u; alternate rows shift half a tile |
| Joint G | 1.5u everywhere: both sides of a joint are rays shifted by ±0.75u |
| Andamento centre | the socket, on the ray at −45°, at R − T/2 from the centre |
| The tile being set | lifted 1.15 tile depths out of its socket, turned 14° |
| Cut pieces | pieces under 10% of a whole tile are left out; the joint around the field stays 1.5u |

Optical compensation: the reversed files open every joint by **0.3u**. Light glass on a dark ground spreads and narrows the dark joints; with the delta a reversed joint is 1.44 px wide at a 96 px disc instead of 1.2 px. The delta is declared in `brand.json` under `variants`.

![Construction plate: disc, ring, field, andamento centre and the tile being set](sheets/02-construction.svg)

## Clear space

| Value | Multiple of X | X is | Measured from |
| --- | --- | --- | --- |
| Ideal | 1X | D/4, a quarter of the disc diameter (30u) | the ink on every side, lifted tile included |
| Minimum | 0.5X | D/8 (15u), about two ring tiles | the same; only where the ideal cannot fit |

The lockups take X from their own disc. The masters are cropped to the ink, so the component that holds them supplies the space.

![Clear space around the symbol and the lockup, and the minimum sizes](sheets/04-space.svg)

## Minimum sizes and responsive set

The switch sizes are computed, not chosen: `generate.py` takes the smallest step of the ladder (512, 256, 128, 96, 64, 48, 32, 24, 16 px) at which a tier's joint is still at least 1 px wide on screen.

| File or lockup | Screen minimum | Print minimum | Below that, use | Evidence |
| --- | --- | --- | --- | --- |
| Symbol, full | 96 px disc (joint 1.2 px) | 16 mm | simplified | ladder render; `check_svg.py --render` |
| Symbol, simplified | 48 px (joint 1.0 px) | 10 mm | micro | ladder render |
| Symbol, micro | 16 px (joint 1.1 px) | 5 mm | nothing smaller | ladder render |
| Horizontal lockup | 96 px disc | 18 mm | symbol alone | descriptor small caps ≥ 6 px / 1.2 mm |

Print minimums are **proposed**: a 0.2 mm joint floor (5 mm absolute floor) and a 1.2 mm descriptor. They need a press proof on the report paper and the hoarding vinyl before approval.

![Shape inventory, the three tiers and the reduction ladder at true size](sheets/03-tiers.svg)

## Colour

**Value matrix.**

| Ground | File | Colour | Not allowed |
| --- | --- | --- | --- |
| Marble or white | positive | lapis tiles, gold tile | one-colour gold |
| Lime mortar | positive | lapis tiles, gold tile | reversed |
| Mid grey, stone, photo | one-colour | marble, on a plain area of the photo | full colour over detail |
| Lapis | negative | marble tiles, gold tile | positive (contrast 1.4:1) |
| Tufa or black | negative | marble tiles, gold tile | positive |
| Gold foil | one-colour | lapis deep | gold on gold |

Logo-on-colour contrast: the tile colour and the ground must be at least 3:1 apart. Marble on lapis deep is 13.7:1; gold on lapis deep is 5.9:1. Gold on marble is 2.3:1, so gold never carries text and never stands alone on a light ground.

**Colour spec.**

| Role | sRGB hex | CMYK (profile) | Spot | Reference artefact | Status |
| --- | --- | --- | --- | --- | --- |
| Lapis: main tiles, primary ink | #1F3B7A | pending | pending | glass smalti sample | proposed |
| Azurite: tonal variation, one field tile in four | #2F4F97 | pending | pending | — | proposed |
| Lapis deep: border ring, dark grounds | #13244D | pending | pending | — | proposed |
| Smalti gold: the tile being set, foil | #C79A3B | n/a | foil, to choose | gold leaf smalti sample | proposed |
| Lime mortar: light ground | #D7D9D4 | pending | pending | mortar sample from site | proposed |
| Marble: paper, reversed tiles | #F3F4F1 | paper white | — | report paper | proposed |
| Tufa: text, one-colour | #2F2D2B | pending | pending | — | proposed |

**One-ink collapse.** Lapis, azurite and lapis deep become the single ink. The gold tile becomes the ink too: its position carries it. The joints are holes, so the ground shows through. No colour file uses opacity, gradients or blend modes.

![Palette, value matrix and one-ink collapse](sheets/05-colour.svg)

## Typography

**Wordmark.** Alegreya Sans SC Medium, version 2.003 (Huerta Tipográfica, SIL Open Font License 1.1). The outlines were frozen once with `examples/_tools/outline_text.py` into `outlines/name.json`. Modifications: pair spacing in font units TE +50, ES +74, SS +70, SE +74, ER +72, RA +38; the A loses its bar, and one 92-unit tessera sits in the counter, turned 14° like the tile being set. The descriptor is Alegreya Sans SC Regular with +80 tracking, sized so it is exactly as wide as the name.

| Text role | Family, style and weight | Size / leading / unit | Spacing and width | Verified fallback |
| --- | --- | --- | --- | --- |
| Report title | Alegreya Regular | 32 / 38 pt | default; up to 60 characters | Palatino Linotype, Palatino |
| Section | Alegreya Italic | 22 / 28 pt | default | Palatino Italic |
| Body | Alegreya Regular | 10.5 / 15 pt print; 16 / 24 px screen | 60–75 characters per line | Palatino, Georgia |
| Caption | Alegreya Sans Regular | 8.5 / 12 pt; 13 px | default | Gill Sans, Calibri |
| Label | Alegreya Sans Medium, capitals | 8 pt; 12 px | +1.6 tracking | Gill Sans |

All three families are under the SIL OFL 1.1 and may be embedded in PDFs and web pages. The glyph check covers Íñigo, pingüino, Ελληνικά (site names in Greek), 1:5 scale notation and the en dash in 1–3%.

![The name set, spaced and redrawn; the reading type](sheets/06-type.svg)

## Co-branding

Museums and archaeological services usually lead. Tessera appears as a contractor: in the partner's footer, after the text "Conservation by". Use the horizontal lockup at the same **visual weight** as the partner's logotype, not the same height. Because the mosaic disc is dense, it needs less height than a light wordmark. Align the name's cap height with the partner's cap height. Keep a gap of at least the larger of the two clear spaces, or a 1 px tufa rule centred in that gap. Example with a long partner name: "Servicio de Patrimonio Arqueológico de la Provincia | Conservation by Tessera".

## Applications

- **Site hoarding**, 2400 × 1200 mm: full tier, reversed, on lapis deep. It is the one place where the whole field is seen at once.
- **Report cover**, A4: simplified tier, positive, top left, disc about 55 mm.
- **Card**, 85 × 55 mm: simplified tier in gold foil on lapis deep. The back carries the wordmark in tufa with the gold tile.
- **Avatar**: the ladder picks the tier for the visible disc, which is 66% of the circle: simplified at 136 px, micro at 48 px and below, and no avatar smaller than 25 px (the disc would fall under 16 px).
- **Object tag**: one colour, thermal print, simplified tier.
- **Favicon**: micro tier at 16 px.

![Applications: site hoarding, report cover, card with gold foil, avatars, tag, browser tab, signature](sheets/08-applications.svg)

## Misuse

| Error | Why it fails | Correction | File to use |
| --- | --- | --- | --- |
| 01 Stretched | Ovals the disc and skews every joint | Scale proportionally | any master |
| 02 Socket filled in | Removes the loss, which is the idea | Keep the gold tile lifted | `tessera_symbol_full_lapis.svg` |
| 03 Full tier at 24 px | Joints under 1 px turn the field grey | Use the micro tier below 48 px | `tessera_symbol_micro_lapis.svg` |
| 04 Rotated | The socket and the gold tile leave the upper right | Never rotate | any master |
| 05 Gold field | Gold stops marking one tile | Gold is one tile, or foil for the whole mark | `…-foil_gold.svg` on lapis deep |
| 06 Joints faked with white lines | White strokes show on every non-white ground | Joints are holes; use the reversed file | `…-negative_marble.svg` |
| 07 Inside a container | Adds a shape the brand does not use | The disc is already the shape | positive on a light ground |
| 08 Drop shadow | Breaks the flat glass | Flat, always | any master |
| 09 Lockup rebuilt | Wrong typeface, wrong gap | Use the lockup file | `tessera_lockup_horizontal_lapis.svg` |
| 10 Positive on lapis | Lapis on lapis is 1.4:1 | Use the reversed file | `tessera_lockup_horizontal-negative_marble.svg` |

![Ten plausible mistakes beside their fixes](sheets/07-misuse.svg)

## Exceptions

The studio director approves any deviation. A request names the piece, the rule it breaks, why the standard file does not work, and includes a mock-up at real size. Approved exceptions are logged at the end of this chapter with date and reason. They are reviewed at each version of the manual, and adopted as a standard if the same request comes up twice.

| Date | Piece | Rule broken | Approved by | Reason |
| --- | --- | --- | --- | --- |
| — | — | — | — | No exceptions yet |

## Production, files and changes

- **Source.** `generate.py` holds the model and writes every master, every plate and `brand.json`. Run `python3 generate.py --previews` (Python 3, standard library; Chrome for the previews). `outlines/*.json` holds the frozen glyph outlines.
- **Checks.** `python3 ../../plugins/inkset/scripts/check_svg.py masters/*.svg sheets/*.svg --manifest brand.json --render` reports 0 errors. Accepted warnings are listed in `project-sheet.md`.
- **Pending physical tests:** CMYK and spot values for every colour, a press proof of the 0.2 mm joint, a foil test of the simplified tier on the card stock, and a vinyl sample of the hoarding at 1:1.
- **Pending digital work:** a hand-hinted 16 px favicon raster. The micro SVG holds at 16 px, but its ring tiles land between pixels.
- **Change log.** v1.0, December 2026: first edition.
