# Project sheet: Ostra v1.0

See the [**Banco Vadal** redesign](banco-vadal/README.md) for the new name, artwork and application proposed for this brief.

Fictional brief, produced with Inkset as the plugin's example of a **detailed SVG** job. Geometry, counts and switch sizes below come from `emblem.py` and `generate.py`. When they change, regenerate and update this sheet.

| Item | Value |
| --- | --- |
| Official name, spelling, languages | **Ostra**, capital O. Full line: *Ostra · Ría de Vadal*. Spanish on product, English in this manual. |
| Audience, task, situation | Restaurant buyers and market stall staff pick a crate of Vadal oysters from a stack of other growers' crates at 1–2 m. Diners see the seal on the menu and on the sticker. |
| Hardest use | Hot-brand stamp on rough pine, one colour, about 40 mm wide, with the iron's own spread. Second hardest: 1-colour thermal neck tag at about 25 mm. |
| Material received | None. New identity. |
| Scope and destination | An integrated seal with a responsive set, one-ink and reversed files, an app icon, `brand.json` and a 9-sheet manual. Output: `examples/ostra/`. |
| Success criteria | (1) On a crate, the seal reads as *oyster* and *Ostra* at 1.5 m. (2) The one-ink stamp needs no colour to work. (3) Each tier is proven at its switch size on the reduction ladder. |

## Tier and estimate

| Tier | Why | Estimate | Fallback offered |
| --- | --- | --- | --- |
| Illustrated emblem | 12 inventory rows and 127 closed shapes in the full tier: a laid rope of 68 turns, engraved shell, two lines of arc text. | 6–8 h of drawing and checking | The simplified tier on its own: a ring, the shell with two lamellae and the name. That is a detailed mark at about 2–3 h, without the rope, plate shadows or the origin line. |

## Obvious answer, written down first

Most seafood brands use an open shell with a pearl. Anchors, generic wave badges and the vintage "EST." badge are the next most common answers. Near-miss caught in review: a rope of separate lozenges reads as a laurel wreath. Every route had to differ from these in *structure*, not only in finish. Sheet 01 records the result. During drawing one more cliché came up and was rejected: radial hatching turned the oyster into a scallop, which reads as the Camino de Santiago or a fuel station.

## Shape inventory

| Shape | Job | Level | z | Tone | Survives to tier | Thinnest part (full tier) |
| --- | --- | --- | --- | --- | --- | --- |
| Pearl field | Ground that lets the sticker sit on any surface | silhouette | 0 | hi | simplified | – |
| Rope, 2 strands, 68 turns | Frame; says *working coast*; laid rope, turns touch | primary | 1 | lo | full | groove 0.6u |
| Frame + inner ring | Hold the text band | secondary | 2 | lo | simplified | 0.75u |
| Tide lines (9 runs) | Place: the ría; they pass behind the shell | secondary | 3 | lo | simplified | 0.75u |
| Shell body | Silhouette mass | silhouette | 4 | mid | favicon | – |
| Shell outline | Frilled lip, 17 waves | primary | 5 | lo | simplified | 1.1u |
| Lamellae (5) | Stacked plates: oyster, not clam | secondary | 6 | lo | micro (1, as a cut) | 0.8u |
| Hinge | Bivalve beak | detail | 6 | lo | simplified | – |
| Plate shadows (9 runs) | Volume, light from upper left | texture | 7 | lo | full | 0.75u |
| OSTRA arc | Name | primary | 8 | lo | simplified | font stem |
| RÍA DE VADAL arc | Origin | detail | 8 | lo | full | 5u cap |
| Separators (2) | The one accent | detail | 8 | accent | simplified | – |

## Decisions and status

| Stage | Decision and reason | Evidence or file | Status |
| --- | --- | --- | --- |
| Explore | Seal route chosen over a stencil wordmark: the stencil gives no shellfish signal under 2 m. | `sheets/01-routes.svg` | proposal |
| Construct | The shell is drawn from 20 designed points. Lamellae are the outline scaled about a pole above the hinge, so every lamella ends on the outline. | `sheets/02-construction.svg` | proposal |
| Construct | Laid rope: 68 S-shaped turns at a 40° lay; strand width follows the local angle so the 0.6u groove where each strand passes behind its neighbour stays constant. | 8× window on sheet 02 | proposal |
| Refine | Radial ribs replaced by contour plate shadows, because they read as a scallop. | sheet 01, card 4 | proposal |
| Refine | Hairline floor. Full tier: every line ≥ 1.5 units, which is 1 px at 160 px. Simplified tier: 2u lines, 1 px at 64 px. | `sheets/04-tiers.svg` | tested on screen |
| Refine | The reversed file thins lines by 0.08–0.15u and opens rope grooves by 0.15u, because pearl lines on slate spread. | `brand.json` → files → reversed | proposal; compare on a print |
| Produce | `check_svg.py --render` on 20 files: 0 errors. | see the manual, "Production" | tested |

## Tests and delivery

| File | Use / ground | Real size | Observed | Decision |
| --- | --- | --- | --- | --- |
| `masters/ostra_emblem_micro_one-black.svg` | favicon, white | 24 px | lamella cut 1.26 px, reads | accept |
| `masters/ostra_emblem_micro_one-black.svg` | white | 16 px | cut 0.84 px, fuses | use the favicon file below 24 px |
| `masters/ostra_emblem_full_colour.svg` | white | 48 px | rope turns into a grey band, origin line illegible | ship the simplified tier from 64 px, micro below |
| `masters/ostra_emblem_full_one-black.svg` | pine, hot brand | 40 mm | **pending**: no physical proof | ask the brand-iron maker for a 30/40/60 mm test |

## Workshop critique

Requested typology: an integrated emblem. The seal is never split. Only the micro and favicon tiers stand in for it at small sizes. Decisive medium: hot brand on pine.

| Stage | Aim | Observation (own review, on screen) | Change tried | Evidence and decision |
| --- | --- | --- | --- | --- |
| Shell, round 1 | Read as an oyster | Tall outline + radial ribs read as a pinecone | Rounder 20-point outline, lamellae crowd toward the lip | sheet 02 · kept |
| Shell, round 2 | Not a scallop | Radial hatching makes a scallop | Contour shadows parallel to the plate edges | sheet 01 card 4 · kept |
| Rope, round 1 | Real interlace | Flat sine strands read as a harlequin chain | Helix model: front halves full width, back halves at 42 % | replaced in round 2 |
| Rope, round 2 | Read as rope in 1 s | Coordinator review: isolated lozenges read as a laurel wreath; over-under not perceptible at 8× | Laid-rope turns that touch, constant 0.6u groove, 40° lay; a fibre slit was tried and dropped (it read as a second groove) | sheet 02 8×, previews · kept |
| Micro | One carrying feature | One cut followed the growth line and read as a smile | Cut moved to the frilled lip, 6u wide, hinge hole dropped (closed at 24 px) | `check_svg` C-12 · kept |
