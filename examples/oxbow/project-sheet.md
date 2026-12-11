# Project sheet: OXBOW v1.0

Fictional brief, worked with the Inkset method (brief → sketch → grid → refine → svg → system → manual → check). Every measurement comes from [`generate.py`](generate.py).

| Item | Value |
| --- | --- |
| Official name, spelling and languages | OXBOW in the wordmark; "Oxbow" in running text. One word. English. |
| Organisation | River-freight cooperative: electric barges on a meandering river, cargo bikes for the last mile. |
| Audience, task and situation | Dock crews identify a barge from the quay at 40 m. Customers scan a shipping label. App users find the icon on a home screen. |
| Most demanding use | Thermal shipping label: 203 dpi, black only, 102 × 152 mm, smudge-prone. |
| Tier | Mark (one redrawn letter inside a typeset word). No detailed-SVG tier needed. |
| Material received | None. New identity. |
| Scope and destination | Wordmark (positive, reversed, one-colour, micro), mark for icon and favicon, app-icon layer, manual sheets, `brand.json`, manual. Folder `examples/oxbow/`. |
| Success criteria | (1) The name reads on a hull at 40 m in under 2 s. (2) Every counter survives a 203 dpi label at the stated minimum. (3) A 16 px favicon still belongs to OXBOW. |

## Obvious answer and generic-pattern check

Written down before sketching: an anchor or a wave beside a light, widely tracked geometric sans. It fits any port, ferry or logistics firm, so it fails the specificity test ("could this belong to another client in the sector?"). Also avoided: arrows for speed, cream + serif + terracotta palettes, and a default geometric sans in wide tracking.

## Routes ([sheet 01](sheets/oxbow_01_routes.svg))

| Route | Structural idea | Evidence | Decision |
| --- | --- | --- | --- |
| A. Lake in the bend | The second O's counter is redrawn as a horseshoe lake: an oxbow, cut off from the flow. | Reads as OXBOW at every size on the ladder. Below 84 px the band closes, but the micro file restores the font O. | Chosen (proposal by the studio; no client approval exists for a fictional brand). |
| B. Meander through the word | A white channel winds through all five letters. | The channel is 5 units at sheet scale; on a 203 dpi label it fills in. It also reads as a swoosh. | Rejected. |
| C. Container block | OX over BOW, stacked. | Splits the name into two words. At the same cap height it is twice as tall as a hull band allows. | Rejected. |

Invariant to keep during refinement: a uniform-width lake with round ends, neck opening up and to the right.

## Decisions and status

| Stage | Decision and reason | Evidence or file | Status |
| --- | --- | --- | --- |
| Type | Archivo 2.001 (SIL OFL 1.1), wght 900, wdth 118. A heavy grotesk with a slight extension. Hull reading at distance rewards weight and width. Archivo is open, has the axes and has no style borrowed from another brand. | `outlines/oxbow_wght900_wdth118.json` | Tested |
| Intervention | Second O only: "oxB**O**w", where the word bends. One letter changed keeps the name legible. | [sheet 02](sheets/oxbow_02_construction.svg) | Tested |
| Spacing | HarfBuzz shaping with the font's kerning, then by hand: B −18, O −10, W −6 font units. The X–B and B–O whites were wider than O–X. | sheet 02 | Proposed |
| Reversed | Outlined from wght 850. Stems −21 units; the lake band follows the larger counter (113 → 124 units). | [sheet 03](sheets/oxbow_03_refine.svg), `brand.json` variants | Proposed; judged on screen only |
| Micro | Below 84 px the lake band falls under 2 px. The micro wordmark restores the font O. The mark alone has its own micro file (band 0.40 × counter). | sheet 03, `previews/oxbow_reduction_1x.png` | Tested on screen |
| Palette | Freight high-visibility on cool neutrals. Signal Yellow is for fields, never for type on white (1.62:1). | [sheet 05](sheets/oxbow_05_colour.svg) | Proposed; print drawdown pending |

## Original measurements (font units, 1000/em)

| Variant | Visible box | Unit and origin | Geometry | Optical correction | Margin | Minimum |
| --- | --- | --- | --- | --- | --- | --- |
| Wordmark positive | 4704 × 712 | Baseline y = 0, y down; s = B stem = 240 | Lake: circle r 187 on the counter centre, band 113, end radius 57, opening 95° at −45° | Font overshoot kept: O +14 top, +12 bottom (2.0% of cap 686) | Ideal 2s, minimum 1s, from the ink | 84 px wide; 16 mm on a 203 dpi label |
| Wordmark reversed | Outlined at wght 850 | Same | Band 124 | Stems −21 | Same | 84 px |
| Wordmark micro | 4704 × 712 | Same | Font O, no lake | None | Same | 48 px |
| Mark (lake O) | 869 × 712 | Same | As the positive wordmark | None | 1s | 24 px wide |
| Mark micro | 869 × 712 | Same | Band 0.40 × counter, opening 110°, r 1.08 × half the counter | Wider lake | 1s | 12 px wide |

## Tests and delivery

| File and version | Use / ground | Real size | Observed result | Decision |
| --- | --- | --- | --- | --- |
| `oxbow_wordmark_positive_ink_v1.0.svg` | White, 1× screen | 48, 64, 84, 120, 160 px wide | The lake reads as a curl from 84 px. At 64 px it is a dark smudge in the O. | Switch at 84 px |
| `oxbow_wordmark_micro_ink_v1.0.svg` | White, 1× screen | 48 px | Five letters legible | Accept |
| All masters | Grey ground behind the file | 0.25× | Lake and counters are holes; the ground shows through | Accept |
| All masters | Rendered with nonzero and with even-odd fill | 0.25× | Pixel-identical. Holes do not depend on the fill rule. | Accept |
| Thermal label | 203 dpi printer | 16 mm | Not printed | **Pending**: print on the real label stock before release |
| Hull | Quay, 40 m | Cap 330 mm | Not tested | **Pending**: mock-up at 1:1 on site |

## Workshop critique

Requested typology: a wordmark. Its one derived part, the lake O, is used alone only as an app icon or favicon.

| Stage | Goal | What was seen, on which piece and at what size | Change tried | Evidence and decision |
| --- | --- | --- | --- | --- |
| Sketch | Lake reads as an oxbow, not a moon | First test: the island ellipse cut a crescent with pointed horns. At 120 px it read as a crescent moon. | Uniform band with round ends (a horseshoe) | Reads as a curved lake. Kept. |
| Refine | Lake survives small sizes | At 64 px the band is 1.5 px and turns grey | Micro wordmark with the font O | Switch at 84 px |
| Refine | Reversed looks as heavy as positive | Same weight looked bolder on Barge Black | wght 850 for reversed art | Kept. Pending print check. |
