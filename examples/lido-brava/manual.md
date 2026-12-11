# Lido Brava · Identity manual · v1.1

**Intended use.** For the city's sports department, sign makers, printers and the app team who apply the Lido Brava identity on signs, print, merchandise and screens. Edition 1.1, December 2026. The identity owner is the Lido Brava manager (role); send exceptions to that role. Lido Brava is a fictional seawater pool, built as an example for Inkset. Every rule below states a value, a unit, the edge it is measured from and the file it applies to.

## Choose a file

Pick a file from this table. Nobody redraws the mark or builds a new lockup. Names follow `brand_role_variant_colour_size_version.svg`. All files are in [masters/](masters/). The machine-readable twin is [brand.json](brand.json).

| I need | File | Minimum and grounds |
| --- | --- | --- |
| Name and symbol, everyday | `lidobrava_lockup-horizontal_positive_blue_v1.1.svg` | 24 px or 7 mm tall. Tile White, white, light photo |
| The same on a dark or coloured field | `lidobrava_lockup-horizontal_reversed_tile_v1.1.svg` | 24 px or 7 mm tall. Lido Blue, Deep End, Lifeguard Red, dark photo |
| A narrow or square space | `lidobrava_lockup-two-line_positive_blue_v1.1.svg` | 32 px or 9 mm tall. As above |
| A centred format (cap, bag) | `lidobrava_lockup-stacked_reversed_tile_v1.1.svg` | Symbol 48 px or 14 mm tall. Red, Blue, Deep End |
| The symbol alone | `lidobrava_symbol_positive_blue_v1.1.svg` | 32 px tall. Below that, the micro |
| The symbol below 32 px | `lidobrava_symbol-micro_positive_blue_16px_v1.1.svg` | 16 px, crisp on whole pixels |
| One paint only | `lidobrava_*_onecolor_black_v1.1.svg` | As the lockup. White or light grounds |
| App icon, single layer | `lidobrava_appicon_unmasked_blue_1024px_v1.1.svg` | Supplied unmasked |
| App icon, Android layers | `lidobrava_appicon-foreground_reversed_tile_1024px_v1.1.svg` | Background layer: flat #0A6EBD |

**Delivery matrix.** Every file is version 1.1.

| File family | Medium | Colour mode |
| --- | --- | --- |
| positive and reversed lockups | screen, offset, enamel | sRGB; CMYK and spot proposed |
| stacked reversed | silicone, screen-print | single paint |
| one-colour | stamps, engraving, any single ink | single paint |
| micro, app icons | screen | sRGB |

## Recognize the mark

![Three routes and the obvious answer, with route A selected](sheets/01-explore.svg)

The symbol is a pool ladder seen from the water. Two rails rise out of the pool, crook outward over the edge and come down onto the deck. The coping, the stone edge of the pool, runs behind them and is cut either side of each rail, so the rails visibly pass in front of it and over it. Two rungs stand in the water below. The coping does the work a wave would do: it says "pool edge" without a cliché.

The name is **LIDO BRAVA**: two words, set in capitals in the drawn name. In running text, write "Lido Brava". The drawn name is an outline file, never typed. Alt text: `Lido Brava` for any lockup. For the symbol alone, use `Lido Brava` when it is the only identifier, and `alt=""` when the name is already next to it as text.

## Mark type and independence of its parts

Lido Brava is a combination mark. The symbol and the name are separate drawings, and each may appear alone:

- **Symbol alone:** app icon, avatar, wayfinding pictograms (the ladder doubles as the "pool access" sign on site), and any place where the name is already in text nearby.
- **Name alone:** never as a logo. Use a lockup. In text, type "Lido Brava" in the reading face.
- **Lockups:** horizontal is the primary. Two-line is for narrow or square spaces. Stacked is for centred formats.

## Construction and optics

![Construction of the symbol on its unit grid, with the measurement table](sheets/02-construction.svg)

Origin is the top-left corner of the ink box, x to the right, y down, 1u = 1 viewBox unit. The ink box is a 32 × 32u square and the viewBox is tight to the ink. Every straight edge is on a whole unit, so the master is on-pixel at 32 px.

| Feature | Value | Measured from |
| --- | --- | --- |
| Rail, rung and coping thickness (R) | 3u | edge to edge |
| Rail centrelines | x 10.5 and 21.5 (8u of water between the rails) | origin |
| Crooks | centreline radius 3.5u (outer 5u, inner 2u), centres (7, 5) and (25, 5), turning outward | origin |
| Deck anchors | centrelines x 3.5 and 28.5, standing on the coping | origin |
| Coping | band y 10–13, running 2u beyond the anchors on each side | origin |
| Coping cuts | 1u either side of each rail; the middle piece floats behind the rails | the rail edge |
| Rungs | centrelines y 19.5 and 26.5 (7u pitch), in the water | origin |
| Name in the horizontal lockup | cap line on the coping top (y 10), baseline on the underside of the first rung (y 21): cap height 11u, centred on the symbol | symbol ink top |
| Gap, symbol to name | 6u (2R) from the end of the coping to the L | coping end |

> The construction grid is for large-format rebuilds and audits. For everything else, use the files in "Choose a file".

## Clear space

![Three lockups with ideal and minimum clear space, and the minimum-size table](sheets/04-lockups-clearspace.svg)

X is R, one rail of the symbol (3u). Because R is part of the mark, it scales with any reproduction.

| Value | Multiple of X | X is | Measured from |
| --- | --- | --- | --- |
| Ideal | 3R (9u, the hook's outer diameter) | one rail width | the ink, every side |
| Minimum | 1R (3u) | same | the ink, every side; only where the ideal cannot fit |

The SVG files have no built-in padding. The layout provides the clear space.

## Minimum sizes and responsive set

![Reduction ladder, micro drawing on its pixel grid, reversed optical variant and print ladder](sheets/03-refine-reduce.svg)

| File or lockup | Screen minimum | Print minimum | Below that, use | Evidence |
| --- | --- | --- | --- | --- |
| Symbol | 32 px tall | 9 mm (proposed) | the micro drawing | Ladder render at 1×: the 1u coping cuts fill in at 24 px and the ladder becomes a cross |
| Symbol, micro | 16 px tall | 5 mm (proposed) | nothing smaller | 16 px pixel-grid render |
| Horizontal lockup | 24 px tall | 7 mm (proposed) | the symbol alone | Render at 1×; print pending |
| Two-line lockup | 32 px tall | 9 mm (proposed) | the horizontal lockup | Render at 1×; print pending |
| Stacked lockup | 48 px symbol height | 14 mm (proposed) | the symbol alone | Render at 1×; silicone test pending |

The micro is a separate drawing, not a scaled master. On a 16 px grid it keeps both crooks, the deck ends of the coping, the 1 px cuts and two rungs, and drops the middle coping piece. Every edge lands on a whole pixel at 16 px. Between 16 and 31 px the micro scales and is crisp only at 16 px. Use the master at 32 px and above.

The reversed files are drawn, not inverted. Their rails, rungs and coping are 2.82u instead of 3u (−6 %); centrelines stay, so the cuts and counters open slightly and the name uses the Medium cut, because light on Deep End spreads and looks heavier at the same geometry.

## Colour

![Colour roles with contrast ratios, and the value matrix](sheets/05-colour-value.svg)

**Value matrix.** Choose the mark colour by how light or dark the ground is.

| Ground | File | Colour | Not allowed |
| --- | --- | --- | --- |
| White, Tile White | positive | Lido Blue (4.85:1 on Tile White) | Lane Yellow, Grout |
| Light (light photo, Grout, pale sky) | positive or one-colour | Deep End | Lido Blue on Grout (3.5:1 is too weak for the name) |
| Medium (Lido Blue, Lifeguard Red) | reversed | Tile White (4.85:1 on Blue, 3.94:1 on Red) | Blue on Red (1.2:1), Red on Blue |
| Dark (Deep End, dark photo) | reversed | Tile White (13.4:1) | Lido Blue on Deep End (2.75:1) |
| Lane Yellow | positive or one-colour | Deep End (8.7:1) | Tile White (1.5:1), Lifeguard Red |
| Photo | positive or reversed, chosen where the mark sits | the ground under the mark decides | busy detail under the mark: put it on a flat field |

Logo-on-colour contrast: at least 3:1 between the mark and the ground directly under it (WCAG 2.2, 1.4.11, non-text graphics). Text of the reading face needs 4.5:1.

**Colour spec.**

| Role | sRGB hex | CMYK (profile) | Spot | Reference artefact per medium | Status |
| --- | --- | --- | --- | --- | --- |
| Lido Blue: mark, app icon field | #0A6EBD | 95 50 0 0 (FOGRA39, proposed) | PANTONE 2186 C (proposed) | Screen: this hex. Print: approved press proof, pending | Proposed |
| Deep End: signs, text, dark fields | #0B2A4A | 100 75 30 45 (proposed) | PANTONE 2965 C (proposed) | Enamel: RAL sample to be chosen against the proof | Proposed |
| Tile White: ground, reversed mark | #F2F6F7 | 3 0 1 0 or paper white | n.a. | Paper white on print | Proposed |
| Lifeguard Red: safety, caps | #E23B2E | 0 85 80 0 (proposed) | PANTONE 7625 C (proposed) | Silicone: supplier colour chip, pending | Proposed |
| Lane Yellow: highlights | #F4C21B | 0 22 95 0 (proposed) | PANTONE 123 C (proposed) | Enamel and vinyl: supplier sample | Proposed |
| Grout: rules, tables | #C9D3D8 | 20 8 8 0 (proposed) | n.a. | Screen only for now | Proposed |

Red is reserved for safety notices and swim caps. A red Lido Brava mark on a white ground reads as a warning.

## Typography

![Type specimen and role table](sheets/06-typography.svg)

Barlow Condensed is used for signs, numbers and labels; Barlow for paragraphs and screen text. Both are by Jeremy Tribby and released under the SIL Open Font License 1.1, version 1.408, from [github.com/google/fonts](https://github.com/google/fonts/tree/main/ofl/barlowcondensed). The OFL allows use and redistribution with the licence. Barlow's forms come from Californian highway and transit lettering, which suits an outdoor municipal facility read from a distance.

| Text role | Family, style and weight | Size / leading / unit | Spacing and width | Verified fallback |
| --- | --- | --- | --- | --- |
| Sign heading | Barlow Condensed SemiBold, capitals | cap height ≥ 60 mm on signs | +1 % | Arial Narrow Bold (wider: check line length) |
| Timetable | Barlow Condensed Medium, capitals | 32 / 40 px; 80 mm cap on the lane board | +2 % | Arial Narrow |
| Screen heading | Barlow SemiBold | 28 / 34 px | 0 | Arial Bold |
| Body | Barlow Regular | 18 / 28 px, 60–70 characters a line | 0 | Arial |
| Label | Barlow Condensed SemiBold, capitals | 14 / 18 px | +8 % | Arial Narrow Bold |

The name in the lockups is an outline drawn from Barlow Condensed SemiBold and re-spaced: tracking +26/1000, word space −64/1000, pairs LI −10, AV +6, VA +6, RA −4. Typed in the font, the name comes out looser and loses its alignment to the coping and the first rung. Always use the file.

## Co-branding

With the city council or a sponsor:

- Use the horizontal lockup.
- Match **visual weight**, not width. Set the partner logo so its cap height or main mass equals the Lido Brava name's cap height (11u at lockup scale, 34 % of the symbol).
- Align both to the same baseline.
- Separate the two with a Grout vertical rule, keeping a gap of at least the ideal clear space (3R) on each side.
- Lido Brava sits on the left when the pool is the host; the council on the left on council-wide material.
- State the relationship in text ("A City of Brava facility").
- Test with the longest partner name before approving a layout.

## Applications

![Entrance sign, swim cap, wristband, lane timetable and app icon](sheets/08-applications.svg)

| Piece | Size | File | Notes |
| --- | --- | --- | --- |
| Entrance sign | 2400 × 600 mm enamel, Deep End | lockup-horizontal reversed | Lockup height 300 mm (half the panel), name cap 103 mm; a Lane Yellow panel shows the water temperature |
| Swim cap | silicone, one paint | lockup-stacked reversed | White on Lifeguard Red; print test pending |
| Wristband | 250 × 25 mm, Lido Blue | lockup-horizontal reversed | Lockup 14 mm tall, twice the minimum |
| Lane timetable | 1200 × 450 mm | lockup-horizontal reversed | Barlow Condensed Medium; Lane Yellow marks the session in progress |
| App icon | 1024 px unmasked, plus a foreground layer | appicon, appicon-foreground | Symbol 47 % of the canvas (Android 66 dp circle, 40 % maskable circle). At 40 px the symbol would be 19 px tall, so the 16 px micro is used |

## Misuse

![Ten plausible errors, each with its fix](sheets/07-misuse.svg)

| Error (figure) | Why it fails | Correction | File to use |
| --- | --- | --- | --- |
| 01 Stretched | Changes the rails, hooks and the name's proportions | Scale both axes together | any lockup |
| 02 Rounded ends | The flat cuts and the coping gaps are part of the drawing; a rounded stroke fills the gaps and the rails stop passing in front of the edge | Use the file as supplied | symbol positive |
| 03 Micro used large | The micro has no middle coping piece; large, the rails look like goal posts | Micro only below 32 px | symbol positive |
| 04 Name dropped | The name's cap line belongs on the coping top; dropped, the lockup sags | Use the lockup file | lockup-horizontal |
| 05 Red mark | Red is reserved for safety notices | Lido Blue or Deep End | lockup-horizontal positive |
| 06 Outlined | Hairlines vanish at small sizes and the mark loses mass | Solid fills only | any |
| 07 Wave added | The coping already says pool edge; a wave makes it generic | Remove the wave | symbol positive |
| 08 Inside a circle | A container shrinks the mark and hides the hooks | No containers; keep the clear space | symbol positive |
| 09 Tilted | The rails must stand upright to read as a ladder | Always upright | any |
| 10 Typed name | Typed Barlow is looser and misses the coping alignment | Use the outline lockup | lockup-horizontal |

## Exceptions

The Lido Brava manager approves any deviation from this manual. Send a request that contains:

- the piece
- the rule it breaks
- why no standard file works
- a mock-up at real size

Approved exceptions go into the change log below with the date and approver. Every January, review them for adoption into the next edition. A sign maker who meets a case not covered here stops and asks. They do not improvise.

## Production, files and changes

- **Source:** [`generate.py`](generate.py) (Python 3 standard library) writes every master, sheet and `brand.json` from one model. Type outlines are in [`outlines/`](outlines/). They were built once from the OFL fonts with [`tools/build_atlas.py`](tools/build_atlas.py) and `examples/_tools/outline_text.py`, which need `fonttools` and `uharfbuzz`. Font files are not distributed here.
- **Regenerate:** run `python3 generate.py`, then `python3 ../../plugins/inkset/scripts/check_svg.py --manifest brand.json masters/*.svg sheets/*.svg`. Add `--render` for the pixel probes: `brand.json` declares each file's role, family, optical variant and minimum size, so counters are judged at the size the file is allowed to be used. The contact sheets for the symbol and the micro are in [previews/](previews/).
- **Checker, v1.1 run:** 0 errors on 18 masters and 8 sheets, structural and render probes, with the manifest. Accepted warnings:

  | Warning | Reason it is accepted |
  | --- | --- |
  | C-5 tiny segments, C-6 almost-smooth nodes in the name | These are Barlow's own small corner roundings, about 5/1000 em. They are kept exactly as the type designer drew them. |
  | C-11 reversed lockups differ from the positive | Declared optical variant: the rails are thinner and the name is set in the Medium cut. |
  | C-12 gaps under 1 px below 32 px in the master | Expected. This is why the micro takes over below 32 px. |
  | C-4 app-icon edges between pixels at 16–48 px | The 1024 px files are never shown that small. Small icon sizes use the micro. |
  | C-9 on the composite app icon | The symbol sits on its own Lido Blue field by design. The foreground layer is delivered separately. |
  | C-8 and C-10 on sheets | Sheets show simulated photo grounds and white panels. The layer ids `ground`, `guides`, `mark` and `annotations` are a fixed contract for animation. |
  | C-3 on sheet 07 | Misuse 01, "Stretched", is drawn stretched on purpose. |

- **Pending physical tests:**
  - press proof for every CMYK and Pantone reference
  - enamel sign read at 10 and 30 m
  - silicone cap print
  - wristband print at 14 mm
  - print minimum sizes

  Until these are done, every print value in this manual is a proposal.
- **Change log:**
  - 1.1 (December 2026): symbol redrawn after review. The 1.0 ladder (crooks turning inward onto short anchors, with a 2u "refraction" shift under a waterline) failed two tests. It read as a Hangul syllable (ㄱ over ㅂ, like 깁), and at 16–48 px the shift looked like misregistration. The ladder now crooks outward over a coping edge, and the name centres on the symbol. Before and after: [previews/before-v0-hero.png](previews/before-v0-hero.png), [previews/hero.png](previews/hero.png). Every master was regenerated, so file names moved to `_v1.1`.
  - 1.0 (December 2026): first edition, withdrawn.

  A change to the symbol outline affects every master, sheets 01–08, the micro switch size and `brand.json`.
