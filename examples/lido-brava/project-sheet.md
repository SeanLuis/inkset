# Project sheet · Lido Brava v1.1

See the [**Viraje** redesign](viraje/README.md) for the new name, artwork and application proposed for this brief.

Fictional brief, written to exercise Inkset end to end. Every measurement lives in [`generate.py`](generate.py); this sheet records decisions and evidence.

| Item | Value |
| --- | --- |
| Official name, spelling and languages | LIDO BRAVA, two words, always capitals in the drawn name. In running text: "Lido Brava". Spanish and English signage; no accents in the name. |
| Audience, task and situation | Swimmers and passers-by on the coastal path must recognise the city's seawater pool from the promenade (sign at 10–30 m), find their session on the lane board, and pick the app from a phone grid. |
| Most demanding use | App icon at 40 px with the symbol 24 px tall; wristband 250 × 25 mm with a 14 mm lockup; one-colour silicone print on a swim cap. |
| Material received | None. New identity. |
| Scope and destination | Symbol, name, three lockups, reversed and one-colour files, micro drawing, app icon, manual sheets 01–08, `brand.json`. Output: `examples/lido-brava/`. |
| Success criterion | In 2 seconds at 32 px the symbol reads as a pool ladder, not as a letter in any script; at 16 px the micro keeps rails, crooks and two rungs on whole pixels; the name is legible on the wristband. |
| Tier | Mark (one compound path plus the middle coping piece: 2 rails, 2 crooks, 2 rungs, coping). Estimate: 1 h of drawing. No fallback needed. |
| Typeface source (name) | Barlow Condensed SemiBold 1.408 (Jeremy Tribby, SIL OFL 1.1), outlined with `examples/_tools/outline_text.py`; re-spaced: track +26/1000, word space −64/1000, pairs LI −10, AV +6, VA +6, RA −4. Reversed lockups use the Medium cut. |

## Against the generic

| Check | Answer |
| --- | --- |
| Obvious answer for this sector, written before sketching | Sun over a wave; a swimmer pictogram. Drawn on sheet 01 and rejected. |
| How each route differs from it in structure | v1.1 routes are three ladders in different views: A front, crooks outward over the coping; B side view over the wall; C three-quarter, two profiles. (v1.0 explored a lane rope and a tile monogram; both were weaker than any ladder.) None uses a wave or a figure. |
| Brief fact the chosen mark carries | A lido is a pool with an edge you climb over → the rails crook over a coping that is cut around them. |
| Generic-pattern check ([critique](../../plugins/inkset/references/critique.md)) | No initial-in-a-circle, no wave, no swoosh. Palette is cool (Tile White #F2F6F7, not cream); no serif display. Condensed grotesk is earned by signage (Barlow derives from Californian highway and transit lettering). |
| Closest look-alike in the sector | Generic "pool ladder" pictograms (two rails, three rungs, water lines). Difference at use size: no water lines; the coping band cut around the rails; flat-cut ends. |
| Script resemblance (critique pass) | v1.0 read as the Hangul syllable 깁 (ㄱ over ㅂ). v1.1: route C rejected for resembling CJK 甘 / 冊; route A checked against Latin, CJK, Hangul and Devanagari headline forms with no match at 24–120 px. Second reader still to confirm. |

## Decisions and status

| Stage | Decision and reason | Evidence or file | Status |
| --- | --- | --- | --- |
| Explore (v1.0) | Pool ladder over lane rope and tile monogram. | [before-v0-hero.png](previews/before-v0-hero.png) | Superseded |
| Review (v1.0) | Rejected: reads as Hangul 깁; the 2u refraction shift reads as misregistration at 16–48 px; the symbol hung half its height below the name. | [before-v0-construction.png](previews/before-v0-construction.png) | Done |
| Explore (v1.1) | Three ladders at 120 and 24 px: A front with coping (chosen), B side view (a cane at 24 px), C three-quarter (CJK resemblance). | [review-ladder-variants.png](previews/review-ladder-variants.png), [sheets/01-explore.svg](sheets/01-explore.svg) | Proposed (fictional client) |
| Grid | 32 × 32u square, rail 3u, crooks R 3.5u, coping y 10–13 cut 1u around each rail, rungs at 19.5 / 26.5. Straight edges on whole units: on-pixel at 32 px. | [sheets/02-construction.svg](sheets/02-construction.svg) | Tested on screen |
| Lockup | Name cap line on the coping top, baseline under the first rung: cap 11u, centred on the symbol; gap 6u from the coping end. | [sheets/04-lockups-clearspace.svg](sheets/04-lockups-clearspace.svg) | Done |
| Reduce | First failure: coping cuts 0.75 px at 24 px, coping fuses with the rails. Micro drawn on a 16 px grid without the middle coping piece; switch below 32 px. | [sheets/03-refine-reduce.svg](sheets/03-refine-reduce.svg) | Tested on screen at 1× |
| Reversed | Rails, rungs and coping 3 → 2.82u (−6 %), name in Medium. | `masters/*_reversed_tile_v1.1.svg` | Judged on screen; print pending |
| Colour | Lido Blue 4.85:1 on Tile White; Tile White 13.4:1 on Deep End, 3.9:1 on Red (graphic, ≥ 3:1). | [sheets/05-colour-value.svg](sheets/05-colour-value.svg), `brand.json` | Computed (WCAG 2.2 formula) |
| Print | CMYK and Pantone references are proposals. | `brand.json` → `palette[].print` | Pending press proof |

## Master measurements

| Variant | Ink box | Module and origin | Geometry and terminal | Optical correction | Clear space | Minimum |
| --- | --- | --- | --- | --- | --- | --- |
| Symbol | 0, 0, 32, 32 | 1u = 1 unit, origin top left, y down | Rail 3u; crook R 3.5u (outer 5, inner 2); rails at x 10.5 / 21.5; coping y 10–13; flat cuts | Coping cut 1u; reversed −0.18u | Ideal 9u (3 R), minimum 3u (1 R) | 32 px tall; micro below |
| Micro | 0, 0, 16, 16 | 1 unit = 1 px at 16 px | Rail 2 px, crook R 1.5 px, coping y 5–7, rungs at y 9 and 13 | No middle coping piece | Same rule, R = 2 px | 16 px tall |
| Horizontal lockup | 0, 0, 101.75, 32 | as symbol | Name cap 11u, cap line y 10, baseline y 21 | Name centred on the symbol | 9u / 3u | 24 px tall |

## Tests and delivery

| File and version | Use / ground | Real size | Observed result | Decision |
| --- | --- | --- | --- | --- |
| `lidobrava_symbol_positive_blue_v1.1.svg` | Tile White, 1× | 32 px tall | Crooks, coping cuts and both rungs separate; edges crisp | Accept |
| same | Tile White, 1× | 24 px tall | Coping cuts fill in; rails and coping fuse into a cross | Use micro |
| `lidobrava_symbol-micro_positive_blue_16px_v1.1.svg` | Tile White and Lido Blue, 1× | 16 px | Crooks, deck ends, 1 px cuts and both rungs on whole pixels | Accept |
| `lidobrava_lockup-horizontal_reversed_tile_v1.1.svg` | Lido Blue wristband | 14 mm tall (screen simulation) | Name legible; physical print not tested | Pending print |

Next stage: physical tests (enamel sign at 10 and 30 m, silicone cap print, wristband print at 14 mm). If the outline changes, regenerate with `python3 generate.py` and re-check the ladder, the micro switch size and every sheet.
