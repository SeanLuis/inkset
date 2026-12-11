# Small sizes, keylines and platform containers

A mark is judged at the smallest size it is used, not at the size it was drawn. This file gives starting numbers for that range (favicons, avatars, app icons, UI) and the platform rules that frame it. Measure on the project's own files; the numbers here are where to start, not results.

## 1. Measure the visible size, not the canvas

- Visible size = ink box × export scale. A 96-unit canvas with 80 units of ink exported at 24 px shows the mark at 20 px. A 32 px canvas that reserves 4 px per side leaves 24 px of ink.
- Convert every critical dimension to pixels at each target size: `px = units × (export_px / canvas_units)`. List the narrowest channel, thinnest stroke and smallest counter in a table per size.
- Worked example ([Umbral Sur](../examples/umbral-sur/manual.md)): u = 4 units and the ink is 80 units wide. The 2u channel is 8 units. At 16 px of ink, 8 × 16/80 = 1.6 px: right at the edge. At 12 px it is 1.2 px and needs a micro variant.

| Size (ink px) | Channel 2u | Band 2u | Verdict |
| --- | --- | --- | --- |
| 32 | 3.2 px | 3.2 px | safe |
| 16 | 1.6 px | 1.6 px | snap to pixels, test |
| 12 | 1.2 px | 1.2 px | micro variant |

- Below 1 px a feature is not drawn; it is antialiased into grey. Between 1 and 1.5 px it survives only if it sits on whole pixels (§3).
- `check_svg.py --sizes 16,24,32,48 --render` reports the rendered ink box and the minimum gap and stroke in px at each size, and flags counters that close compared with a 512 px reference.

## 2. Keylines and the live area

Material system icons are a good public baseline ([Material system icons](https://m2.material.io/design/iconography/system-icons.html)):

| Rule | Material value | How Inkset uses it |
| --- | --- | --- |
| Canvas / live area / padding | 24 × 24 dp, 20 × 20 live, 2 dp padding (dense: 20 canvas, 16 live) | The symbol's ink stays inside the live area at icon sizes |
| Keyline shapes | Circle Ø20, square 18 × 18, portrait 16 × 20, landscape 20 × 16 | Choose the keyline that matches the symbol's footprint, so a round mark and a square mark carry the same optical mass |
| Stroke | 2 dp throughout | One stroke weight per icon family |
| Corners | Exterior radius 2 dp; interior corners square; no rounding on parts ≤ 2 dp wide | Rounded interiors fill in at small sizes |
| Coordinates | Integers ("on pixel") | See §3 |

Optical corrections are allowed when they reuse the base geometry (Material's example: a 1.5 dp stroke where curves crowd). A correction that invents a new shape belongs in a micro variant (§7).

## 3. Pixel snapping

- At each target size, axis-aligned edges land on whole pixels. An edge at x = 10.5 px renders as a two-pixel grey smear. `check_svg.py --grid 1 --sizes 16,24,32` flags edges that land on half pixels.
- Stroke widths and gaps are whole pixels at the target size: 1, 2 or 3 px, never 1.4.
- A single master cannot be on-pixel at 16, 24 and 32 px unless its unit divides all three. If it cannot, draw a hand-hinted 16 px (and often 24 px) file on an integer grid instead of scaling the master.
- Curves cannot snap. Place their extrema on pixel boundaries so the flat-ish part of the curve sits on whole pixels.

## 4. Overshoot and optical alignment

- Round and pointed forms overshoot the baseline and the cap or ink height so they look aligned with flat forms. Start at **1–3% of the reference height**. FontLab gives a typical overshoot of 6–20 units on a 1000-unit em; wide designs take more, ultra-condensed designs less ([FontLab, letter heights](https://help.fontlab.com/fontlab/8/tutorials/calfonts/3.%20Fitting%20and%20Spacing/03a%20Setting%20Your%20Letter%20Heights/)).
- Confirm the value at use size next to a flat form. Record it in the model as a constant (`OVERSHOOT = 0.02`), never as a nudged coordinate.
- At 16–24 px an overshoot smaller than 0.5 px vanishes or turns into a blurred row. The hinted micro file usually removes it and aligns to the pixel grid.
- Circles look smaller than squares of the same width. On a shared keyline, a circle takes the larger keyline (Material: Ø20 against an 18 square).

## 5. Positive and reversed

Light on dark looks heavier than dark on light: light spreads into the dark ground on screen and in print. IBM draws its reversed 8-bar separately, with thinner white stripes and blunter counter points than the positive ([IBM 8-bar](https://www.ibm.com/design/language/ibm-logos/8-bar/)).

- Ship `negative.svg` as an **optical variant**, not an inverted copy. Thin knockouts and open counters by a measured delta. Start at 3–6% of the stroke width and judge side by side at the minimum size, on the real dark ground.
- Declare the delta in the model and in `brand.json` (`"negative": {"optical_delta": "strokes −0.25u", "reason": "…"}`) so `check_svg.py --manifest` accepts the geometry difference.
- Re-check the reversed file at its own minimum size. It is often larger than the positive's.

## 6. Platform containers

| Platform | Canvas and safe zone | What to deliver |
| --- | --- | --- |
| Apple app icon ([HIG](https://developer.apple.com/design/human-interface-guidelines/app-icons)) | 1024 × 1024 px for iOS, iPadOS and macOS; watchOS 1088 × 1088; tvOS 800 × 480 | **Unmasked square layers.** The system applies the corner mask; pre-masked art gets jagged edges. Primary content centred, no thin lines or sharp corners, no text unless essential. Check default, dark, clear and tinted looks. |
| Android adaptive ([docs](https://developer.android.com/develop/ui/views/launch/icon_design_adaptive)) | 108 × 108 dp layers. Logo 48–66 dp; only the inner 66 dp is always visible; 18 dp per side is reserved for masks and motion | Foreground and background layers, plus a **monochrome** layer for themed icons |
| Web maskable icon ([W3C manifest §2.3](https://www.w3.org/TR/appmanifest/)) | Safe zone = centred circle with radius 40% of the shorter side | 192 and 512 px PNG marked `purpose: maskable` |
| Favicon | 16 and 32 px raster plus an SVG favicon | Hinted 16 px file (§3); the SVG favicon may use `prefers-color-scheme` to swap to the negative |
| Avatar | Circle crop of a square | Keep ink inside the inscribed circle with ≥ 8% margin; test the crop at 32 and 40 px |

`check_svg.py --role icon` checks ink against these safe zones when the targets are declared.

## 7. Micro variant protocol

1. Build the reduction ladder from the real file: 512, 256, 128, 96, 64, 48, 32, 24, 16 px, on every approved background.
2. Find the **first failure**: the largest size at which something merges, closes or vanishes. Name it ("the 2u channel closes at 20 px").
3. Change only what failed: widen that channel, drop that detail, snap that edge. Keep silhouette and proportions.
4. Compare master and micro at the same visible width, side by side, at the failure size and one step above.
5. Ship the micro as a separate file (`brand_symbol_micro_16px_v1.2.svg`) with its switch size written in the manual and in `brand.json`.
6. Record the change as a delta in the project sheet: feature, original value, new value, reason, size tested.

## You see → fix

| You see | Fix |
| --- | --- |
| A hairline vanishes below 32 px | Micro variant: thicken it to 1 px at that size, or drop it |
| A counter fills in | Open the aperture in the micro file; move the switch size up if it still fails |
| The reversed mark looks bold | Thin the knockout by a measured delta (§5) |
| Blurry edges at 16 px | Snap axis-aligned edges to whole pixels; hint a dedicated 16 px file |
| The app icon looks small next to others | Ink outside the keyline mass; scale to the platform keyline, keep the safe zone |
| The avatar crop clips the mark | Ink outside the inscribed circle; reduce scale or use the monogram tier |
