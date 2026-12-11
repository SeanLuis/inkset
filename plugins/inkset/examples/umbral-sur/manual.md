# Umbral Sur · Symbol manual · 2.0

**Intended use.** Staff and volunteers of Umbral Sur, a fictional neighbourhood reading room, plus the sign maker and whoever runs its social accounts. This edition covers the symbol only; the name is set in text beside it. Updated by the room's design lead. Fictional case for the Inkset plugin.

**The brief in one line.** A person on the pavement recognises the entrance, and a follower finds the programme from a 40 px avatar. The two arcs are two successive doorways; the stepped feet on the right are the step from one room into the next.

## Choose a file

| I need | File | Size, background and condition |
| --- | --- | --- |
| The symbol on paper or a light wall | [symbol.svg](symbol.svg) | Ink width 24 px or more on screen. Bookcloth green on index-card white |
| The symbol on bookcloth green | [negative.svg](negative.svg) | Optical variant with thinner bands. Never recolour `symbol.svg` instead |
| One ink: stamp, photocopy, laser engraving | [one-color.svg](one-color.svg) | Black or any single ink on a light ground |
| An avatar or favicon smaller than 24 px of ink | [symbol-micro.svg](symbol-micro.svg) | Wider band and channel, so each stays at least 2 px at 16 px |
| To change a measurement | [generate.py](generate.py) | Edit the MODEL block, regenerate everything, rerun the checks |
| Values for code or another tool | [brand.json](brand.json) | Palette, unit, clear space, minimum sizes, file roles |

## Recognise the mark

Two concentric arches stand on a common base. The right foot of each arch stops short, and the outer one stops higher, so the pair reads as a step through two doorways. That step is the feature to protect. A copy that evens out the feet, fills the channel or rotates the mark has lost it.

## Construction

![Two concentric arches on a 4-unit grid with radii, band, channel and step dimensions](construction.svg)

The grid is for audits and large-format rebuilds, such as a cut-metal sign. Everyone else uses the files above and never redraws the mark.

| Element | Value | Measured from |
| --- | --- | --- |
| Module u | 4 master units | — |
| Centre of all four semicircles | (48, 48) | Master origin, top left |
| Outer radii | 10u and 6u | Centre |
| Band thickness and channel width | 2u each | Edge to edge, radially |
| Right feet, outer and inner | 4u and 2u above the base | Base line y = 88 |
| Ink box | (8, 8) to (88, 88) | The delivered SVG is cropped to it |

To rebuild a join, start at (8, 88), rise to (8, 48) and draw the radius-40 semicircle to (88, 48). Drop to y = 72 and return 8 units. Rise along x = 80, then follow the radius-32 arc back. At each join the radius is horizontal and the straight is vertical, so the curve meets the stem with no kink.

## Variants and minimum sizes

![Master and micro symbol from 12 to 48 px](reductions.svg)

| File | Use when the ink width is | Why |
| --- | --- | --- |
| `symbol.svg` | 24 px or more; 8 mm or more in print (pending a print proof) | At 16 px the 2u channel is only 1.6 px and its edges blur |
| `symbol-micro.svg` | 12 to 23 px | Band and channel widen from 8 to 10 units, so each stays at 2 px at 16 px |
| `negative.svg` | Any size on a dark ground | Each inner radius moves out by 0.5 units, because light ink on dark spreads |

View the ladder at 560 px wide and 100% zoom, so one SVG unit equals one CSS pixel. The 8 mm print minimum is a proposal. Confirm it with a proof on the final paper and process before it becomes a rule.

## Clear space

![Ideal, minimum and too-tight clear space measured from the ink](clearspace.svg)

- **Ideal:** keep 2u (one band) of empty space on every side, measured from the ink.
- **Minimum:** 1u, for crowded interfaces only, such as a toolbar or a dense footer.
- The clean SVG stops at the ink. The component that holds it must add the clear space; at 40 px of ink, add 4 px per side for the ideal.

## Colour

| Role | sRGB | Contrast on index-card white | Use |
| --- | --- | --- | --- |
| Bookcloth green · ink | `#1F4D3F` | 8.8:1 | The mark, text, plaque and avatar grounds |
| Index-card white · paper | `#F4F6F3` | — | Light grounds and the negative mark |
| Date-stamp violet · annotation | `#5A3E9B` | 7.4:1 | Guides and callouts on sheets only, never the mark |
| One ink | `#000000` | 19.3:1 | Stamps, photocopies, engraving |

**By background value:** on white or a light ground, use `symbol.svg`. On bookcloth green or any dark ground, use `negative.svg`. On a mid-value ground or a busy photo, place the mark on a flat paper or ink panel first. The CMYK and spot equivalents need a printed swatch approved on the final stock, so they are not specified yet.

The sheets are set in Atkinson Hyperlegible (SIL OFL), chosen for a reading room whose users include people with low vision. They fall back to Segoe UI, Helvetica Neue or Arial. The delivery includes no font files.

## Misuse

![Six common errors, each with the file or rule that fixes it](misuse.svg)

Every error has a fix: scale uniformly; use `symbol.svg` instead of a filled channel; use `one-color.svg` instead of an outline; put the mark on ink or paper only; keep the feet pointing down; and never use the annotation violet for the mark.

**Exceptions.** Ask the design lead before any use these pages do not cover. An approved exception goes into the change log below with its date, the piece and the reason, so the next person can find the precedent.

## Applications

![Entrance plaque and circular avatar on bookcloth green](applications.svg)

The plaque is 440 × 156 units with a 72-unit negative mark. The text block starts 28 units right of the mark and is left-aligned. On the 140-unit avatar the mark is 70 units, half the diameter, so a 48 px avatar still gives 24 px of ink. That is the master's minimum, so no micro file is needed at that size.

## Delivery and changes

| File | Medium | Minimum | Background | Version |
| --- | --- | --- | --- | --- |
| symbol.svg | Screen, print | 24 px / 8 mm (proposal) | Paper | 2.0 |
| negative.svg | Screen, print | 24 px / 8 mm (proposal) | Ink | 2.0 |
| symbol-micro.svg | Screen | 12 px | Paper | 2.0 |
| one-color.svg | Stamp, photocopy, engraving | Proof pending | Light | 2.0 |

**Pending physical tests:** the print minimum, the plaque material and reading distance, and the CMYK and spot matches. None of these has been checked on a real sample.

**Change log.** 2.0: palette taken from the brief (bookcloth, index card, date stamp) instead of a generic cream and terracotta; micro and optical negative variants; sheet captions generated from the model; misuse page; `brand.json`. 1.0: first edition.
