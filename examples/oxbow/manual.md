# OXBOW · Identity manual · v1.0

**Intended use.** This manual is for the people who reproduce the OXBOW name: barge painters and sign makers, the warehouse team printing shipping labels, the app team and outside agencies. It covers the wordmark, its derived mark, colour, type and four applications. Edition 1.0, December 2026. Fictional brand, generated as an Inkset example. The brand owner role is "Communications lead, OXBOW cooperative". Every rule gives a value, a unit, the edge it is measured from and the file it applies to.

## Choose a file

| I need | File | Medium | Colour mode | Minimum size (what is measured) | Grounds | Version |
| --- | --- | --- | --- | --- | --- | --- |
| The name on screens and print | [`oxbow_wordmark_positive_ink_v1.0.svg`](masters/oxbow_wordmark_positive_ink_v1.0.svg) | Screen, offset, vinyl | sRGB; print pending | 84 px or 16 mm ink width | White, light, Signal Yellow | 1.0 |
| The name on dark grounds | [`oxbow_wordmark_reversed_paper_v1.0.svg`](masters/oxbow_wordmark_reversed_paper_v1.0.svg) | Screen, hull paint, vinyl | sRGB; paint match pending | 84 px ink width | Barge Black, Silt, ink panel on photos | 1.0 |
| High-visibility name on black | [`oxbow_wordmark_reversed_signal_v1.0.svg`](masters/oxbow_wordmark_reversed_signal_v1.0.svg) | Hull bands, safety signs | sRGB; paint match pending | 84 px ink width | Barge Black only | 1.0 |
| Shipping labels and black-only print | [`oxbow_wordmark_one-color_black_v1.0.svg`](masters/oxbow_wordmark_one-color_black_v1.0.svg) | Thermal, laser, stamps | Single paint, #000000 | 16 mm ink width at 203 dpi | White | 1.0 |
| The name below 84 px | [`oxbow_wordmark_micro_ink_v1.0.svg`](masters/oxbow_wordmark_micro_ink_v1.0.svg) | Screen | sRGB | 48 px ink width | As the positive | 1.0 |
| A square mark (app, social, favicon ≥ 24 px) | [`oxbow_mark_positive_ink_v1.0.svg`](masters/oxbow_mark_positive_ink_v1.0.svg) | Screen | sRGB | 24 px ink width | Signal Yellow, white | 1.0 |
| Favicon 12–23 px | [`oxbow_mark_micro_ink_v1.0.svg`](masters/oxbow_mark_micro_ink_v1.0.svg) | Screen | sRGB | 12 px ink width | Signal Yellow | 1.0 |
| App icon | [`oxbow_app-icon_layer_signal_1024px_v1.0.svg`](masters/oxbow_app-icon_layer_signal_1024px_v1.0.svg) | iOS, Android, web manifest | sRGB | 1024 px canvas, unmasked | Platform mask applied by the system | 1.0 |

Machine-readable twin: [`brand.json`](brand.json). Everyone reproduces from these files. Nobody redraws the name, retypes it in a font or builds a new lockup. Every master's viewBox is tight to the ink: the file has no built-in clear space, so the layout supplies it.

## Recognize the mark

![OXBOW wordmark, positive](masters/oxbow_wordmark_positive_ink_v1.0.svg)

The name is the identity. It is set in capitals and always spelled OXBOW. In running text, write "Oxbow". One letter carries the idea. The counter of the second O is redrawn as a horseshoe lake with round ends. An oxbow forms when a river bend is cut off from the flow, which is the shape of the cooperative's river. The lake opens up and to the right, toward the W: downstream in reading order.

Alt text: "OXBOW" for the wordmark and "OXBOW" for the mark alone. Use `alt=""` when the name already appears as text next to it.

## Mark type and independence of its parts

OXBOW is a wordmark with one derived part.

- **Wordmark.** The primary signature. It is never paired with a symbol.
- **Mark** (the lake O alone). Only for square containers where the name does not fit: the app icon, favicons and social avatars. It never appears next to the wordmark on the same surface.

![Three routes and the obvious answer](sheets/oxbow_01_routes.svg)

## Construction and optics

> The construction grid is for large-format rebuilds and audits. For everything else, use the files in "Choose a file".

![Construction of the bend](sheets/oxbow_02_construction.svg)

The source is Archivo 2.001 (SIL Open Font License 1.1), wght 900, wdth 118. It is shaped with HarfBuzz and outlined. Units are font units, 1000 per em, with the baseline at y = 0.

| Element | Value |
| --- | --- |
| Cap height | 686 |
| O overshoot (from Archivo, kept) | +14 above the cap line, +12 below the baseline: 2.0% of cap height |
| s (unit for clear space) | Stem of the B: 240, from its outer left edge to the left edge of its counters |
| Lake outer bank | Circle on the original counter's centre, r 187 |
| Lake band | 113, uniform, = 0.30 × counter width |
| Lake ends | Round, radius 57 |
| Lake opening | 95° between the centres of the two ends, centred at −45° (up and right) |
| Hand kerning after shaping | B −18, O −10, W −6 |

## Optical variants

![Refine: optics and the switch](sheets/oxbow_03_refine.svg)

- **Reversed art is redrawn, not inverted.** Light on dark spreads. The reversed files are outlined from Archivo wght 850, which makes every stem 21 units thinner. The lake band follows the wider counter: 124 instead of 113. Use `oxbow_wordmark_reversed_*` on every dark ground. Never invert the positive file.
- **Micro wordmark.** Below 84 px ink width, the lake band is under 2 px and fills in. Use `oxbow_wordmark_micro`, which has the font's own O.
- **Micro mark.** The mark alone needs a 3 px lake band, so `oxbow_mark_positive` is used from 24 px. From 12 to 23 px use `oxbow_mark_micro`, which has a band of 0.40 × the counter and a wider opening.

## Clear space

| Value | Multiple of s | s is | Measured from |
| --- | --- | --- | --- |
| Ideal | 2s | Stem of the B (34.9% of cap height) | The ink, on every side |
| Minimum | 1s | Same | The ink, on every side. Only for hull bands, label headers and app bars. |

![Clear space and minimum sizes](sheets/oxbow_04_clearspace.svg)

## Minimum sizes and responsive set

| File | Screen minimum | Print minimum | Below that, use | Evidence |
| --- | --- | --- | --- | --- |
| Wordmark positive and reversed | 84 px ink width | 16 mm ink width at 203 dpi (lake band ≥ 3 dots) | Wordmark micro | Screen ladder rendered at 1×; label print **pending** |
| Wordmark micro | 48 px ink width | 18 mm | The mark alone, in square containers only | Screen ladder at 1× |
| Mark positive | 24 px ink width | Not for print below 10 mm | Mark micro | Computed from the 3 px band rule; ladder at 1× |
| Mark micro | 12 px ink width | Not for print | Nothing smaller | Computed |
| Hull wordmark | Cap height 330 mm for reading at 40 m, word ≈ 2260 mm long | Same | Not applicable | Sign-industry rule of thumb (1 in of cap height per 10 ft). **Pending** a 1:1 mock-up on the quay. |

Real-pixel ladder: ![Reduction ladder at 1x](previews/oxbow_reduction_1x.svg)

## Colour

![Colour by value](sheets/oxbow_05_colour.svg)

**Value matrix.** Choose the file by how light the ground is.

| Ground | File | Colour | Not allowed |
| --- | --- | --- | --- |
| White | Positive | Barge Black (17.85:1) | Signal Yellow (1.62:1) |
| Light (River Fog) | Positive | Barge Black (13.73:1) | Silt, Survey Blue |
| Medium (Silt) | Reversed | Hull White (5.48:1) | Barge Black, Signal Yellow |
| Dark (Barge Black) | Reversed | Hull White (16.6:1) or Signal Yellow (11.03:1) | Survey Blue (2.9:1) |
| Brand colour (Signal Yellow) | Positive | Barge Black (11.03:1) | Hull White, Survey Blue |
| Photo | Reversed, on a Barge Black panel | Hull White | Directly on water, foliage or machinery |

Logo-on-colour floor: 3:1 between the wordmark and its ground. Interface and editorial text on the same grounds meets WCAG 2.2 AA, 4.5:1.

**Colour spec.**

| Role | Name | sRGB hex | CMYK (profile) | Spot | Reference artefact | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ink | Barge Black | #14181B | Pending | Pending | Approved hull paint panel (to be made) | Proposed |
| signal | Signal Yellow | #FFC20E | Pending | Pending | Vinyl swatch on cargo box | Proposed |
| survey | Survey Blue | #2557D6 | Pending | Pending | Screen only | Proposed |
| silt | Silt | #5B6762 | Pending | Pending | Screen only | Proposed |
| fog | River Fog | #DCE3E4 | Pending | Pending | Screen only | Proposed |
| paper | Hull White | #F5F7F7 | Pending | Pending | Hull paint panel (to be made) | Proposed |

No print value is guessed. CMYK, spot and paint references are fixed only after a drawdown on the real substrate.

## Typography

![Typography](sheets/oxbow_06_type.svg)

| Text role | Family, style and weight | Size / leading / unit | Spacing and width | Verified fallback |
| --- | --- | --- | --- | --- |
| Display | Archivo ExtraBold (800), wdth 112 | 32/36 px; 28/32 pt | 0 | Helvetica Neue Bold, then Arial Bold: checked on sheet 06 |
| Body | Archivo Regular (400), wdth 100 | 17/26 px; 10/14 pt | 0 | Helvetica Neue, then Arial |
| Data (manifests, labels) | IBM Plex Mono Medium (500) | 15/22 px; 8/11 pt | 0 | Menlo, then Consolas |
| Label | Archivo Bold (700), wdth 125, capitals | 13 px; 7 pt | +8% tracking | Arial Bold |

Archivo and IBM Plex Mono are SIL OFL 1.1 and free to embed and redistribute. Sources are listed in [`brand.json`](brand.json). The wordmark is never set in live type, because the lake exists only in the files.

## Co-branding

The OXBOW wordmark carries the same visual weight as the partner's logo, not the same size. Align its cap line and baseline with the partner's cap height. Keep a gap of at least 2s, or the partner's larger clear space, between the two, or place a 1s-wide Silt rule in the middle of that gap. State the relationship in text, for example "Delivered by OXBOW". The OXBOW mark (the lake O alone) is never used in co-branding.

## Applications

![Applications](sheets/oxbow_08_applications.svg)

| Application | Size | File | Rule |
| --- | --- | --- | --- |
| Hull side | Cap height 330 mm | Reversed, Hull White | Centre the name between the Signal Yellow sheer band and the waterline, with 2s clear to each |
| Thermal shipping label | 102 × 152 mm, 203 dpi | One-colour black | At least 16 mm wide, top left, with a 2-dot rule beneath |
| Cargo-bike box | 900 × 480 mm vinyl | Positive, Barge Black on Signal Yellow | Ideal clear space; data line in IBM Plex Mono |
| App icon | 1024 px unmasked layer | App-icon layer | Mark at 56% of the canvas, inside the maskable 40% circle. The platform applies the corner mask. |

## Misuse

![Misuse, each with its fix](sheets/oxbow_07_misuse.svg)

| Error | Why it fails | Correction | File to use |
| --- | --- | --- | --- |
| 01 Stretched to fit | Changes the letter proportions | Scale uniformly, to a size from the minimum table | Positive |
| 02 Outlined letters | Loses the weight that makes it legible at 40 m | Solid ink | Positive or reversed |
| 03 Re-spaced wide | Breaks the word into letters | Spacing is fixed in the master | Positive |
| 04 Font O at full size | Drops the lake, which is the idea | Micro only below 84 px | Positive |
| 05 Lake filled with "water" | The lake is a hole. A fill is a new colour and a new shape. | Let the ground show through | Positive |
| 06 Yellow on white | 1.62:1, invisible on labels and screens | Barge Black on white | Positive |
| 07 Drop shadow | Blurs the lake and the counters | Flat colour | Positive |
| 08 Rotated with the hull | Reads as sinking and fights the sheer line | Horizontal, parallel to the waterline | Reversed |
| 09 Anchor added | Back to the generic answer | The name alone | Positive |
| 10 Retyped in a font | No lake, wrong spacing | Use the files | Any master |
| 11 Lake mirrored | The opening points upstream | Opening up and to the right | Positive |
| 12 On a busy photo | Counters disappear into detail | Reversed on a Barge Black panel | Reversed |

## Exceptions

Only the communications lead may approve a deviation. A request states:

- the piece and its dimensions;
- the rule it breaks;
- why no standard file works;
- a mock-up at 1:1 or at the real reading distance.

Approved exceptions are logged in `CHANGELOG` beside the manual, with date and approver. They are reviewed at the next edition: one that has been approved twice becomes a rule or a new file.

## Production, files and changes

| File | Format | Destination | Version | Evidence |
| --- | --- | --- | --- | --- |
| `masters/*.svg` | SVG, outlines only, no live text, fill rule independent | Every medium | 1.0 | Inkset `check_svg.py`: 0 errors. Even-odd and nonzero renders are identical. |
| `sheets/*.svg` | Manual pages, live text (fallback fonts) | This manual | 1.0 | Rendered to `previews/*.png` and reviewed at 100% |
| `brand.json` | Palette, fonts, unit, clear space, files with minimum sizes, declared optical variants | Developers, agents, `check_svg.py --manifest` | 1.0 | Generated |
| `generate.py`, `geometry.py`, `outlines/*.json` | Standard-library Python and frozen outlines | Editable source | 1.0 | `python3 generate.py --previews` rebuilds everything |

**Pending physical tests:**

- Thermal label printed at 16 mm on the real stock.
- Hull mock-up at 1:1 read from 40 m.
- Paint and vinyl drawdowns for Barge Black, Signal Yellow and Hull White.
- Reversed art judged in paint, not only on screen.

**Changing the drawing.** If the lake geometry changes, regenerate. Then check the reversed and micro thresholds, the minimum-size table, the app-icon layer and every sheet again.
