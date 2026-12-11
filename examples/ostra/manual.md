# Ostra · Identity manual · v1.0

**Intended use.** This manual is for the cooperative's packers, the brand-iron and label printers, market staff and anyone who designs a menu, a sticker or a van door for Ostra, an oyster growers' cooperative on the Ría de Vadal. Ostra and the ría are fictional; Inkset generated the brand as its detailed-SVG example. Every rule below gives a value, a unit, the edge it is measured from and the file it applies to. Edition 1.0, December 2026. The cooperative's communications lead keeps this manual up to date.

## Choose a file

| I need | File | Medium | Colour mode | Minimum size (ink width) | Grounds | Version |
| --- | --- | --- | --- | --- | --- | --- |
| Sticker, menu, web header | [`ostra_emblem_full_colour.svg`](masters/ostra_emblem_full_colour.svg) | screen, offset, digital print | sRGB (print values pending) | 160 px · 40 mm proposed | white, pearl, photo | 1.0 |
| Crate brand, rubber stamp | [`ostra_emblem_full_one-black.svg`](masters/ostra_emblem_full_one-black.svg) | hot brand, stamp, screen print | single paint | 40 mm proposed, pending proof | pine, kraft, white | 1.0 |
| Van door, dark packaging | [`ostra_emblem_full_reversed-pearl.svg`](masters/ostra_emblem_full_reversed-pearl.svg) | vinyl, print | sRGB | 160 px · 40 mm proposed | slate, kelp | 1.0 |
| Small web use, invoices | [`ostra_emblem_simplified_colour.svg`](masters/ostra_emblem_simplified_colour.svg) | screen, print | sRGB | 64 px · 18 mm proposed | white, pearl | 1.0 |
| Neck tag, thermal labels | [`ostra_emblem_simplified_one-black.svg`](masters/ostra_emblem_simplified_one-black.svg) | thermal, laser | single paint | 64 px · 18 mm proposed | white | 1.0 |
| Avatar, small icon | [`ostra_emblem_micro_colour.svg`](masters/ostra_emblem_micro_colour.svg) | screen | sRGB | 24 px | white, pearl | 1.0 |
| Favicon | [`ostra_emblem_favicon_one-black.svg`](masters/ostra_emblem_favicon_one-black.svg) | screen | single paint | 16 px | any light ground | 1.0 |
| App icon | [`ostra_icon_app-foreground.svg`](masters/ostra_icon_app-foreground.svg) + [`ostra_icon_app-background.svg`](masters/ostra_icon_app-background.svg); square: [`ostra_icon_app_1024.svg`](masters/ostra_icon_app_1024.svg) | iOS, Android, PWA | sRGB | 48 px launcher | own slate layer | 1.0 |

Machine-readable twin: [`brand.json`](brand.json). Everyone reproduces from these files. Nobody redraws the seal, separates its parts or builds a new lockup.

## Recognize the mark

![Three routes: the obvious answer, the chosen seal, a stencil wordmark and the rejected scallop](sheets/01-routes.svg)

The name is **Ostra**, with a capital O. The full line reads *Ostra · Ría de Vadal*, with the acute on the Í in every medium. The seal carries a closed, layered oyster lying over the tide lines of the ría. Its stacked, frilled lamellae are what make it an oyster rather than a clam or a scallop. A two-strand laid rope holds it all together: its turns touch, so it reads as one cord, never as a laurel wreath of separate leaves.

Alt text: "Ostra, Ría de Vadal" for the full and simplified seals. Use "Ostra" for the micro, favicon and app icon.

## Mark type and independence of its parts

Ostra is an **integrated emblem**: the rope, the rings, the shell and the two text arcs always reproduce as one unit. Never use the shell alone or the name alone in place of the seal. Below 64 px the seal is replaced by a whole tier that was drawn for that size. Those tiers are new drawings, not cut-outs of the seal.

For a straight name, for example on a crate stencil, set *OSTRA* in Zilla Slab Bold from the outlined file on sheet 07. It never stands next to the seal as a second logo.

## Construction and optics

![Construction: guides over the colour master and an 8× view of three rope crossings](sheets/02-construction.svg)

All measurements are in modules: 1u = 2 master units, and the seal is 120u across.

| Element | Value | Measured from |
| --- | --- | --- |
| Rope | centreline radius 54u, band 6u, lay 40° to the axis, 68 turns (strands A and B alternate) | seal centre |
| Rope grooves | each turn is the front half of a strand; it passes behind its neighbour at a constant 0.6u groove; strand width follows the lay so the groove never widens | neighbouring turn |
| Frame and inner ring | radius 50u and 37u, each 0.75u wide | seal centre |
| Name | OSTRA, cap 8u, baseline radius 39.5u, tracking 140/1000 on the mid-cap radius | seal centre |
| Origin line | RÍA DE VADAL, cap 5u, baseline radius 47u, tracking 200/1000 | seal centre |
| Shell | 20 designed points, tilted −12°, lip frill of 17 waves | hinge (umbo) |
| Lamellae | the outline scaled about a pole 13u above the hinge, at 0.91, 0.82, 0.72, 0.60 and 0.46 | pole |
| Plate shadows | contour lines 1.1u and 2.2u outside each lamella, on the side away from the light | lamella edge |

The light comes from the upper left. Shadows begin 20° to the right of the shell axis. Every engraving line ends on an edge (the outline or a lamella) or tapers to a point.

> The construction sheet is for large-format rebuilds and audits. For everything else, use the files in "Choose a file".

![Shape inventory, tone tokens with their one-ink collapse, and the seal in colour, as a stamp and desaturated](sheets/03-inventory.svg)

## Clear space

![Clear space measured in rope bands, ideal and minimum](sheets/05-clearspace.svg)

| Value | Multiple of X | X is | Measured from |
| --- | --- | --- | --- |
| Ideal | 2X (12u, 10 % of the seal's width) | the rope band, 6u | the rope's outer edge, on every side |
| Minimum | 1X (6u, 5 %) | the rope band | the same edge; use only where the ideal cannot fit, for example on the neck tag |

The master files are cropped tight to the ink. The clear space is not built into the files: add it when you place the seal.

## Minimum sizes and responsive set

![Four tiers and the reduction ladder with the right tier for each size, compared with the full tier forced at small sizes](sheets/04-tiers.svg)

| File | Screen minimum (ink width) | Print minimum | Below that, use | Evidence |
| --- | --- | --- | --- | --- |
| Full seal | 160 px | 40 mm, proposed | simplified | ladder: every line ≥ 1 px at 160 px |
| Simplified | 64 px | 18 mm, proposed | micro | ladder: 2u lines = 1 px at 64 px |
| Micro | 24 px | embroidery: ask the maker | favicon | `check_svg` render: lamella cut 1.26 px at 24 px |
| Favicon | 16 px | screen only | – | ring and silhouette only |

Print minimums are proposals until the brand-iron maker and the label printer return physical proofs.

## Colour

![Palette with contrast ratios and the value matrix](sheets/06-colour.svg)

**Value matrix.**

| Ground | File | Colour | Not allowed |
| --- | --- | --- | --- |
| White | full colour | slate, tidal slate, pearl field, orange separators | one-ink file without its field next to colour photos |
| Light (cool pearl) | full colour | as on white; the field merges with the ground | tinting the field |
| Medium (kelp) | full reversed | pearl lines, tidal-slate shell body | the colour file: slate on kelp is 1.89:1 |
| Dark (estuary slate) | full reversed | pearl lines, tidal-slate shell body | inverting the colour file (misuse 05) |
| Brand colour (buoy orange) | simplified one-ink | estuary slate only, no accent | the full seal: the rope fills in |
| Pine crate | full one-ink | burn (`#3A2518`) or black | any second colour |
| Photo | full colour, with its pearl field | as on white | the one-ink file directly on the image |

Logo-on-colour contrast: on solid grounds, the seal's ink must reach at least 3:1 against the ground. Ratios on sheet 06 are computed by `generate.py` with the WCAG 2.2 formula.

**Colour spec.**

| Role | sRGB hex | CMYK (profile) | Spot | Reference artefact per medium | Status |
| --- | --- | --- | --- | --- | --- |
| lo · Estuary Slate | #1D2B31 | pending | pending | approved print, to be made | proposed |
| mid · Tidal Slate | #5B7480 | pending | pending | approved print, to be made | proposed |
| hi · Cool Pearl | #E3E9E8 | pending | pending | approved print, to be made | proposed |
| accent · Buoy Orange | #E8582A | pending | pending | approved print, to be made | proposed |
| support · Kelp | #3E5A3C | pending | pending | approved print, to be made | proposed |
| burn | #3A2518 | – | – | stamp proof on pine | proposed |

**One-ink collapse.** The lo and accent tones become the ink. The mid tone (shell body) and the hi tone (pearl field) are removed, so the ground shows through. The stamp therefore keeps every line and loses only the fills.

## Typography

![The outlined name and origin line with sources, and the reading-type specimen](sheets/07-type.svg)

| Text role | Family, style and weight | Size / leading / unit | Spacing and width | Verified fallback |
| --- | --- | --- | --- | --- |
| Seal name | Zilla Slab Bold 1.1, SIL OFL; outlined | cap 8u on the arc | 140/1000; TR −20, RA −10 | not needed: outlines |
| Origin line | Archivo 2.001, wght 640, wdth 100, SIL OFL; outlined | cap 5u on the arc | 200/1000 | not needed: outlines |
| Crate label | Archivo Bold | 26 pt / 1.2 | 0 | Arial Narrow Bold: fits the same line |
| Tag and invoice text | Archivo Regular | 9–17 pt / 1.35 | 0 | Arial: accents and °C checked |
| Menu | Archivo Medium | 22 pt / 1.3 | 0 | Arial |

Both families are SIL OFL and can be redistributed with their licence. The seal ships as outlines, so it never depends on an installed font.

## Applications

![A pine crate with the hot brand, a thermal neck tag, a market sticker, a van door and avatars](sheets/09-applications.svg)

- **Crate side, pine.** Full seal in one ink, 40 mm (proposed). The lot number sits at least 2X from the rope.
- **Neck tag, thermal.** Simplified one-ink seal at 25 mm, minimum clear space, legal text in Archivo Regular.
- **Market sticker, 60 mm.** Full colour seal with its pearl field. Die-cut 2X outside the rope.
- **Van door.** Full reversed seal on estuary slate. The kelp band is not part of the seal.
- **Avatar.** At 120 px the simplified tier fills the circular crop, so the crop edge is the ring and there is one ring, not two. At 32 px the micro tier takes over; the favicon tier applies below 24 px.

## Misuse

![Ten plausible errors, each with its correction](sheets/08-misuse.svg)

| Error (figure) | Why it fails | Correction | File to use |
| --- | --- | --- | --- |
| 01 Stretched | distorts shell and rope | scale uniformly | any master |
| 02 Rotated | the name must read level | keep the seal upright | any master |
| 03 Recoloured rope | accent is reserved for the separators | slate rope | `ostra_emblem_full_colour.svg` |
| 04 Drop shadow | fills the rope gaps | flat on its ground | the file for the ground |
| 05 Inverted | lines bloat, body turns light | use the reversed file | `ostra_emblem_full_reversed-pearl.svg` |
| 06 Full tier at 32 px | rope and text turn grey | use micro below 64 px | `ostra_emblem_micro_colour.svg` |
| 07 Shell cut out | the seal is one unit | use the micro tier | `ostra_emblem_micro_colour.svg` |
| 08 One-ink on photo | lines vanish in the image | colour seal, with field | `ostra_emblem_full_colour.svg` |
| 09 Added "EST." badge | nothing joins the seal | remove it | any master |
| 10 Font swapped | the name is drawn art, not live text | use the outlined master | any master |

## Exceptions

The communications lead approves deviations. A request names the piece, the rule it breaks, why no standard file works, and includes a mock-up at real size. Approved exceptions are listed in this manual's change log with date and approver. Each one is reviewed at the next edition: it becomes a rule or it is withdrawn.

## Production, files and changes

- **Source.** `emblem.py` holds the model (every measurement). `generate.py` writes all masters, sheets and `brand.json`. Run `python3 generate.py`. The `outlines/*.json` files were written once from the OFL fonts with `examples/_tools/outline_text.py`.
- **Checks.** Run `python3 plugins/inkset/scripts/check_svg.py examples/ostra/masters/*.svg examples/ostra/sheets/*.svg --manifest examples/ostra/brand.json --render`.
  - The result is **0 errors**. All warnings were reviewed.
  - Most warnings are C-6: kinks under 2° caused by rounding coordinates to two decimals, and curvature heuristics on the frilled lip and the glyphs.
  - C-12 warns that the full tier fails below 160 px. That is expected, and it is why the tiers exist.
  - C-11 lists the declared variants (one-ink collapse, reversed optical file).
  - C-1 and C-3 warnings come from sheet 02's clipped 8× window and the deliberate stretch in misuse 01.
- **Pending physical tests.**
  - Stamp proof on pine at 30, 40 and 60 mm.
  - CMYK and spot values from an approved print.
  - Thermal printer test of the simplified tier at 25 mm.
- **Changes.** v1.0, December 2026: first edition. If the outline changes, regenerate and recheck every tier, the reduction ladder and sheets 02–09.
