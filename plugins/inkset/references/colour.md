# Colour: how to select and specify a brand palette

A palette is a set of decisions about **value, role and reproduction**, not a mood board. This reference gives the order in which to decide, the numbers to check and the table to deliver. The value matrix and logo-on-colour rules live in [manual rules](manual-rules.md) §3; the generic palettes are flagged in [critique](critique.md) §5. Principles behind the tests: [design principles](design-principles.md).

## 1. The procedure, in order

1. **Read the brief for material, not mood.** List the physical and cultural things the brand already lives among: the building, the uniform, the product, the paper, the street, the regional pigment, the trade's tools. "Trustworthy and modern" selects nothing; "bookcloth spines, index cards and a date stamp" selects three colours. Write each candidate as *noun → colour → reason*.
2. **Map the sector before choosing.** Collect 8–12 marks from direct competitors and the category's default (banks blue, eco green, health teal, fintech purple, food red/yellow). Plot their main colour by hue and lightness (OKLCH, §3). Pick a position the sector does not crowd, or take a crowded hue and differ in value or chroma on purpose. Record the map in the project sheet.
3. **Name roles before swatches.** Typical roles:

| Role | Job | Typical count |
| --- | --- | --- |
| Ink | The mark, text, the default foreground | 1 |
| Paper | The default ground | 1 |
| Signal / accent | One thing per layout that must be seen first | 1, used in < 10% of an area |
| Support | Secondary grounds, illustration, charts | 1–3 |
| Neutral ramp | Rules, captions, UI surfaces | 5–9 steps |
| Status | Success, warning, error, info (product UI only) | 4, never the brand accent |

   A colour without a role is decoration and will be misused. The accent never carries body text unless it passes 4.5:1 on its ground.
4. **Fix the value structure first.** Decide which roles are dark, middle and light before choosing hues. Test in greyscale (desaturate the layout, or squint): the hierarchy must survive. Two roles that must be told apart by colour-blind readers, photocopies or one-ink jobs need a lightness gap: **ΔL ≥ 0.20** in OKLCH gives roughly 2:1, **ΔL ≈ 0.30** roughly 3:1.
5. **Then choose hue and chroma.** Use harmony models (§4) to generate options, never as the reason. Lower chroma as lightness approaches 0 or 1; very high chroma at L 0.5–0.7 is where sRGB and CMYK disagree most (§7).
6. **Test on every approved ground** (§5): white, paper, the brand colour, a mid-tone, a dark ground and a real photograph. Same swatch, different grounds, different colour.
7. **Check access and deficiency** (§6), then **print reality** (§7), then compose the **dark variant** (§8).
8. **Write the spec table** (§9) with a status per value. Nothing becomes "approved" without a named person and a physical reference for print.

## 2. Value first

- **Squint / greyscale test.** Convert a layout to greyscale (`filter: grayscale(1)` in a browser, or OKLCH L only). If the focal point disappears, the palette relies on hue alone.
- **One-colour collapse.** Every role must map to ink, paper or a tint/pattern in a one-ink job (stamp, fax, engraving, newspaper). Write the mapping now; it is the one-color file's rule.
- **Value steps between ink and ground.** WCAG ratio and OKLCH L are related but not the same: ratio uses relative luminance Y, L is roughly the cube root of Y. As a working conversion, 4.5:1 against white needs Y ≤ 0.183 (L ≈ 0.57); 3:1 needs Y ≤ 0.30 (L ≈ 0.67); 7:1 needs Y ≤ 0.10 (L ≈ 0.47).
- **Background value matrix.** NASA's 1975 standard set the logo colour by the ground's value (light, medium, dark, brand colour, photo), not by listing pairs. Use that matrix for the logo and for text ([manual rules](manual-rules.md) §3; [NHB 1430.2](https://www.nasa.gov/wp-content/uploads/2015/01/nasa_graphics_manual_nhb_1430-2_jan_1976.pdf)).

## 3. Perceptual spaces: build in OKLCH

HSL lightness is not perceived lightness: `hsl(60 100% 50%)` (yellow) and `hsl(240 100% 50%)` (blue) share L = 50% yet differ by about 8:1 in contrast. Build ramps and compare roles in **OKLab / OKLCH** (Björn Ottosson, [A perceptual color space for image processing](https://bottosson.github.io/posts/oklab/), 2020; standardised in [CSS Color 4](https://www.w3.org/TR/css-color-4/#ok-lab)).

- **L** 0–1 (perceived lightness), **C** chroma (0 to about 0.37 in sRGB), **h** hue angle in degrees.
- **Ramps.** Fix the hue (drift it 5–15° toward yellow in the lights and toward blue in the darks if it looks dead), step L evenly (for example 0.97, 0.92, 0.84, 0.74, 0.64, 0.54, 0.44, 0.34, 0.24), and taper C toward both ends (a bell, peaking near the step that is the brand colour). Clip to sRGB and check the clipped values, not the intended ones.
- **Comparing roles.** ΔE in OKLab (Euclidean distance) of about 0.02 is a just-noticeable difference; two roles meant to be distinct should differ by **ΔE ≥ 0.10**, and by **ΔL ≥ 0.20** as well if they must survive greyscale.
- **Conversion, stdlib Python** (sRGB hex → OKLCH), enough to fill the spec table:

```python
def oklch(hexv):
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5))
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return round(L, 3), round(math.hypot(A, B), 3), round(math.degrees(math.atan2(B, A)) % 360)
```

## 4. Harmony models are generators, not reasons

Measured on the OKLCH hue circle (not the painter's RYB wheel):

| Model | Hue relation | Use it to | Risk |
| --- | --- | --- | --- |
| Monochrome | One hue, value steps | Quiet systems, strong marks | Flat without one value jump |
| Analogous | Neighbours within ±30° | Material palettes (wood, clay, leaf) | Muddy if values are close |
| Complementary | 180° | One signal against a ground | Vibration at equal value and high chroma |
| Split complementary | 180° ± 30° | A softer signal pair | Three competing accents |
| Triadic | 120° apart | Wayfinding codes, children's brands | Toy-like unless one hue dominates |

- **Proportion beats hue choice.** Let one role dominate area, one support, one signal (60/30/10 is an interior-design heuristic, a starting split, not a law). Itten's "contrast of extension" makes the same point: bright hues need less area (Johannes Itten, *The Art of Color*, 1961; [overview](https://en.wikipedia.org/wiki/Johannes_Itten)). Treat Itten's colour wheel, harmonies and "seasonal" colour types as historical and subjective; his RYB wheel is not perceptual.
- **Equal value + high chroma + complementary hue = vibration** at edges. Separate such pairs by value, a neutral line, or space.

## 5. Interaction: the same colour is never the same

Josef Albers showed that one colour reads as two on different grounds, and two colours as one ([*Interaction of Color*, Yale, 1963](https://yalebooks.yale.edu/book/9780300179354/interaction-of-color/)). Consequences for an identity:

- **Simultaneous contrast.** A grey on green looks pinkish; an accent looks lighter on a dark ground and darker on a light one. Approve swatches **on the grounds where they will live**, at the size they will be used.
- **Area and size.** Small areas look darker and less saturated than the chip; large areas look brighter. Approve a signage colour from a large sample, a UI colour at 16 px.
- **Grounds to test, always:** white, the paper role, the brand colour, a mid-grey (L 0.6), a dark ground (L 0.2), a busy photograph and, for print, the actual substrate (kraft, uncoated, coloured stock).
- **Irradiation.** Light marks on dark grounds look bolder and larger; the reversed file needs thinner strokes ([small sizes](small-sizes.md), [design principles](design-principles.md) §8).

## 6. Accessibility and colour-vision deficiency

- **WCAG 2.2 thresholds:** text 4.5:1, large text (≥ 24 px, or ≥ 18.66 px bold) 3:1 ([SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)); icons, focus rings, chart lines and input borders 3:1 against adjacent colours ([SC 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)); colour is never the only carrier of meaning ([SC 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)). Logotypes are exempt from 1.4.3; their legibility is still a brief requirement.
- **Ratio:** `(L1 + 0.05) / (L2 + 0.05)` with relative luminance `Y = 0.2126 R + 0.7152 G + 0.0722 B` on linearised sRGB.
- **Deficiency is common.** Red–green deficiency affects roughly 1 in 12 men and 1 in 200 women of Northern European descent. Pairs that differ only by red–green hue (red/green status, orange/olive, purple/blue) collapse.
- **Simulate, then fix with value or shape.** Linearise sRGB, multiply by the matrix, clamp, re-encode. Severity-1.0 matrices from [Machado, Oliveira and Fernandes (2009)](https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html):

```
protanopia    [ 0.152286  1.052583 -0.204868] [ 0.114503  0.786281  0.099216] [-0.003882 -0.048116  1.051998]
deuteranopia  [ 0.367322  0.860646 -0.227968] [ 0.280085  0.672501  0.047413] [-0.011820  0.042940  0.968881]
tritanopia    [ 1.255528 -0.076749 -0.178779] [-0.078411  0.930809  0.147602] [ 0.004733  0.691367  0.303900]
```

  Pass: every pair that must be distinguished keeps ΔE_OK ≥ 0.10 (or ≥ 3:1) in all three simulations, or carries a second code (label, icon, pattern, position).
- **Charts and maps** need an ordered ramp (one hue, L steps) or a deficiency-safe categorical set; check them with the same matrices.

## 7. Print reality

- **Gamut.** sRGB's saturated greens, cyans, oranges and violets fall outside offset CMYK; `#00C853` will print duller. Choose the print value first for print-led brands, or accept and document a visible difference between screen and paper.
- **Specify by condition, not by "CMYK".** A CMYK value means nothing without its profile: e.g. FOGRA39/FOGRA51 (PSO Coated v3) for coated sheetfed in Europe, GRACoL 2013 (CRPC6) in the US, PSO Uncoated v3 (FOGRA52) for uncoated. Convert with the profile, then proof.
- **Spot colours.** A Pantone number is a physical ink. Coated (C) and uncoated (U) versions of the same number look different; approve each from the printed guide on the target stock, never from a screen. Record the guide edition.
- **Ink limits.** Total area coverage commonly about 300–340% for coated sheetfed, lower for uncoated and newsprint (ask the printer). **Rich black** for large areas, for example C60 M40 Y40 K100 (240%); small text and hairlines in K100 only, to avoid registration fringes.
- **Tolerance.** Agree a delta with the printer (ΔE2000 ≤ 2–3 on solids is a common acceptance target) and name the reference: drawdown, approved press sheet or physical swatch. NASA's standard used a physical swatch as the colour reference in every medium.
- **One-colour, embroidery, vinyl, paint.** Each medium has its own reference system (thread chart, vinyl range, RAL/NCS paint). Pick the nearest physical match and record it as a separate row.

## 8. Dark mode and reversed use are composed, not inverted

- Inverting lightness breaks hue (brown becomes blue-grey) and makes accents glare. Recompose: ground around L 0.16–0.22 (pure black behind light text causes halation and smearing on OLED screens), text around L 0.90–0.94 (not pure white), accents raised in L by 0.05–0.15 and lowered in C so they do not glow.
- Re-run every contrast pair; status colours often need separate dark values.
- The logo on dark uses the negative file (an optical variant, see [small sizes](small-sizes.md)), never the positive recoloured.

## 9. Deliverable: the colour spec

| Role | Name | sRGB hex | OKLCH | CMYK (profile) | Spot / physical | Contrast pairs | CVD check | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ink | [noun from the brief] | `#…` | `L C h` | [value, profile] or pending | [Pantone C/U, guide edition] or pending | [on paper 8.8:1, on white 9.6:1] | [pass / fails with …] | proposed / measured / approved by [role, date] |

Also deliver: the value matrix (which file and colour on which ground), the one-colour mapping, the neutral ramp with L steps, the dark-variant values, `brand.json` palette entries with the same numbers, and the sector map.

## 10. Generic palettes to avoid unless the brief earns them

| Default | Why it is generic |
| --- | --- |
| Cream ground (~`#F4F1EA`), serif display, terracotta/clay accent (~`#D97757`) | The most common AI "editorial" look ([critique](critique.md) §5) |
| Indigo–violet gradient (~`#6366F1` → `#8B5CF6`) on white | Default SaaS and AI-product look |
| Near-black with one acid green or vermilion | Second most common AI palette |
| Teal + orange | Film-poster and stock-template default |
| Pastel set (mint, peach, lilac, baby blue) at equal value | "Friendly app" default; fails greyscale and contrast |
| Corporate blue + grey | Banking/consulting default; invisible in its sector |
| Sector literalism: green for eco, blue for health/water, red for food | The noun of the sector, not the client |

Earned means a sentence in the manual: "cream because the client's archive boxes are that card; checked against the sector map, where nobody else uses it".

## 11. Worked example: Umbral Sur (a neighbourhood reading room)

Brief nouns: bookcloth spines, index cards, the date stamp. Sector map: libraries crowd in blue, red and black-on-white; deep green at low chroma is uncrowded and reads as cloth.

| Role | Name | sRGB | OKLCH | On paper | Note |
| --- | --- | --- | --- | --- | --- |
| Ink | Bookcloth green | `#1F4D3F` | 0.383 0.056 171 | 8.8:1 | Low chroma keeps it cloth, not "eco" |
| Paper | Index-card white | `#F4F6F3` | 0.971 0.004 135 | — | A hint of the ink's hue, not cream |
| Annotation | Date-stamp violet | `#5A3E9B` | 0.445 0.145 294 | 7.4:1 | Guides and callouts only |
| One ink | Black | `#000000` | 0 0 — | 19.3:1 | Stamps, photocopies |

Findings the procedure surfaces: ink and violet differ by hue, not value (1.19:1, ΔL 0.06), so in greyscale or a photocopy a violet callout on a green mark disappears. Under protanopia both simulate to dark blue-grey/blue (`#4B483E` vs `#00519E`, ΔE_OK 0.16), still distinct by hue but not by value. Rule written into the manual: the violet never touches the ink; callouts sit on paper and are always labelled. CMYK and spot values stay *pending* until a swatch is approved on the final stock.
