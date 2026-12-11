# Project sheet · Tessera v1.0

Fictional brief, produced with the Inkset plugin as a worked example. Every value below is printed or checked by `generate.py`.

| Item | Value |
| --- | --- |
| Official name, spelling and languages | Tessera: one word, capital T. English and Spanish documents, Greek site names in reports |
| Audience, task and situation | Museum curators and site visitors must recognise the studio on a hoarding from 10 m. Clients find its reports in a shared folder by the cover mark. Followers recognise it as a 40 px avatar |
| Most demanding use | Favicon and avatar: a 16 px disc on screen. Also a 2.4 m vinyl hoarding seen in raking daylight |
| Material received | None: new identity |
| Scope and destination | Symbol (three tiers), wordmark, two lockups, app icon layers, eight plates, manual. Output: `examples/tessera/` |
| Success criterion | The 2-second read names "mosaic" and "one tile being set". The joint stays at least 1 px at each tier's switch size. A third party can choose the right file from "Choose a file" alone |
| Tier | Detailed mark: 6 shape families, 167 pieces in the full tier. Estimate 3 h. Fallback offered: the simplified tier (58 pieces) as the only master |
| Typeface source (wordmark) | Alegreya Sans SC Medium 2.003, Huerta Tipográfica, SIL OFL 1.1. Respaced; the A redrawn without its bar and with a 92-unit tile in the counter |

## Against the generic

| Check | Answer |
| --- | --- |
| Obvious answer for this sector, written before sketching | "A 3 × 3 grid of squares with one missing." Also on the list: a Greek column, a laurel wreath |
| How each route differs from it in structure | A: a disc laid in curved rows, with a loss in the border and a tile being set. B: one row of tiles on an S-curve, a line rather than a field. C: a T built from tiles, a letter rather than a floor |
| Brief fact the chosen mark carries | The studio fills losses → the one empty socket and the gold tile hanging outside it. Andamento (rows follow the work) → the rows ripple out from the loss |
| Generic-pattern check ([critique](../../plugins/inkset/references/critique.md) §5) | No initial in a container, no swoosh or orbit. The palette is not cream with terracotta: lapis, azurite, smalti gold and lime mortar come from the material the studio treats. The wordmark is not a geometric sans in wide tracking: it is a humanist small-cap face with one letter redrawn |
| Closest look-alike in the sector | Generic "mosaic tile" stock icons (square grids). At 48 px Tessera reads as a round floor with a gap, which none of them do |

## Shape inventory

| Shape | Job | Level | z | Tone (one-ink collapse) | Survives to tier | Thinnest part |
| --- | --- | --- | --- | --- | --- | --- |
| Disc silhouette | Reads as one round object at 16 px | silhouette | 0 | — | micro | — |
| Border ring (41 tiles, 1 socket) | Frames the floor; the socket is cut from it | primary | 1 | lapis deep → ink | micro (9 tiles) | joint 1.5u |
| Empty socket | The loss: the studio's subject | counter | — | hole | micro | 7u |
| Field rows (13 rows, 125 pieces) | Andamento: rows that follow the work | secondary | 2 | lapis → ink | simplified (7 rows) | joint 1.5u; cut pieces ≥ 10% of a tile |
| Tonal variation (one field tile in four) | Hand-laid glass, never two tiles alike | texture | 2 | azurite → ink | full | — |
| Lifted gold tile | The act of restoration | primary | 3 | smalti gold → ink | micro | 7u |

## Decisions and status

| Stage | Decision and reason | Evidence or file | Status |
| --- | --- | --- | --- |
| Explore | Route A over B and C: only A says *restoration*, not just *mosaic* | `sheets/01-routes.svg` | proposal (fictional client) |
| Construct | Rows first ran around a point outside the disc (a fan); moved to the socket so the field points at the gold tile | `sheets/02-construction.svg` | tested |
| Construct | Joints built from rays shifted by ±G/2, so the joint stays exactly G on every curve | 8× detail on plate 02 | tested |
| Refine | Micro tier redrawn as ring, socket and tile only, after a 3-tile field read as noise at 24 px | `sheets/03-tiers.svg` | tested |
| Refine | Reversed files open joints by 0.3u | `masters/*-negative_marble.svg` | tested on screen; print pending |
| Type | Alegreya Sans SC chosen over Tenor Sans, Belleza and Marcellus (Marcellus is Trajan-like, which the brief bans). It shares a superfamily with the report face, Alegreya | `sheets/06-type.svg` | proposal |
| Type | Descriptor width locked to the name's width | lockup masters | tested |
| System | Switch sizes computed from a 1 px joint floor: 96 / 48 / 16 px | `brand.json` → `tiers` | tested |
| Production | App icon split into background and foreground layers after C-16 failed on the baked square | `masters/tessera_appicon-*` | tested |

## Master measurements

| Variant | Visible box | Module and origin | Geometry and terminal | Optical correction | Margin | Minimum and measured unit |
| --- | --- | --- | --- | --- | --- | --- |
| Full | −59.98, −59.98, 119.96, 119.96 | 1u; disc centre; y down | R 60u, T 7u, F 7u, G 1.5u, N 42; straight-cut tesserae | none | tight to ink | 96 px / 16 mm disc |
| Simplified | same box | same | T 11u, F 12u, G 2.6u, N 26 | none | tight | 48 px / 10 mm |
| Micro | same box | same | T 19u, G 8u, N 10, no field | none | tight | 16 px / 5 mm |
| Reversed (all tiers) | same box | same | as the tier | joints +0.3u | tight | as the tier |

## Tests and delivery

| File and version | Use / background | Actual size | Observed result | Decision |
| --- | --- | --- | --- | --- |
| `tessera_symbol_full_lapis.svg` | white, 1× | 96 px | Every joint visible; the gold tile reads first | accept |
| `tessera_symbol_full_lapis.svg` | white, 1× | 48 px and below | The field turns to a grainy grey; the ring holds | use simplified |
| `tessera_symbol_simplified_lapis.svg` | white, 1× | 48 px | Rows and gold tile distinct; joint about 1 px | accept |
| `tessera_symbol_micro_lapis.svg` | white and grey, 1× | 16 px | Dotted ring and a gold point; the ring tiles fall between pixels | accept; hinted 16 px raster pending |
| Positive files | lapis and black grounds | all | The ring disappears (1.4:1) | forbidden by the value matrix |
| Contact sheets | `previews/contact-sheet-*.png` | 16–96 px | read cell by cell, including the 8× crops | — |

## Workshop critique

Requested typology, independent parts and deciding medium: a symbol that can stand alone, with a separate wordmark; the favicon decides the smallest tier.

| Stage | What it had to achieve | What was observed, on which piece and at what size | Change tested | Evidence and decision |
| --- | --- | --- | --- | --- |
| Specificity | Belong only to a conservation studio | The control (3 × 3 grid) fits any tiling firm. Route A carries the loss and the act of setting | — | Route A kept |
| 2-second read | Read the idea, not the container | First "blue mosaic disc", second "the gold tile" | — | pass |
| Field | Rows must look laid, not gridded | With a distant centre the field read as a rotated grid (own observation, 480 px preview) | andamento centre moved onto the socket | rows now curve visibly around the loss |
| Small sizes | Hold at 16 px | Micro with a 3-tile field: three blobs at 24 px | field dropped from micro | ring + socket + tile only |
| Lockup | Name and descriptor as one block | The descriptor ran about half again as wide as the name | width locked to the name | lockup masters |

## Accepted findings

| Finding (checker class or critique issue) | File | Reason it is accepted | Who decided |
| --- | --- | --- | --- |
| C-6 almost-smooth nodes (2–8°) | symbol masters | Cut tesserae follow the 42-sided field: deliberate corners of 8.6° and less, invisible at use size | proposal |
| C-6 almost-smooth nodes | lockups, wordmark | Kinks are in Alegreya Sans SC's own drawing (chiselled terminals); not edited | proposal |
| C-5 short segments (< 0.67u) | full and simplified symbols | Cut pieces against the field edge; tidied above 0.5u, the rest change no visible pixel | proposal |
| C-10 heavy files | full-tier symbols and lockups | 167 pieces is the detailed tier by design; the simplified and micro tiers exist for weight-sensitive uses | proposal |
| C-9 fake-counter heuristic | reversed files, app icon foreground | The heuristic compares bounding boxes: marble tiles sit beside mortar-tone tiles, never on top of them. The C-14 overlap probe reports no overlaps | proposal |
| C-12 gaps under 1 px at 16–48 px | full-tier files | By design: the full tier is used from 96 px; the ladder hands over to simplified and micro | proposal |
| C-11 negative geometry differs | `*-negative_marble.svg` | Declared optical variant: joints +0.3u (`brand.json`) | proposal |
| C-1 ink outside the viewBox | `sheets/02-construction.svg` | The andamento guide circles are clipped to the disc with a clipPath; the checker measures them unclipped | proposal |
| C-3 non-uniform scale | `sheets/07-misuse.svg` | It is misuse 01, "Stretched", drawn on purpose | proposal |
| C-8 colours outside the palette | sheets | Plate rules, card tints and the misuse examples; no master uses them | proposal |
