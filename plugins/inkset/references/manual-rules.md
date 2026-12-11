# Manual rules that people can apply

A rule is usable when it gives a **value, a unit, the edge it is measured from and the file it applies to**. "Leave generous space around the logo" fails that test; "clear space = 1X on every side, X = cap height of the wordmark, measured from the ink, applies to every lockup file" passes. Each section below gives the rule, the source that shows it in practice, and what to write in the manual. Sources are summarised in [manuals](manuals.md).

## 1. Clear space: one unit, two values

- Take the unit from the mark itself so it can be measured on any reproduction: IBM uses the logo's height, Atlassian the capital A of the wordmark, TfL a quarter of the roundel's bar width.
- Give an **ideal** and a **minimum** value (Atlassian). Typical starting point: ideal 1X, minimum 0.5X. Test both next to text, a page edge and a photo before fixing them.
- Measure from the ink, not from the SVG canvas. If the distribution file includes built-in padding, state it and subtract it.
- Draw the rule on a clear-space sheet made from the same master path, with X shown as the actual part of the mark it comes from.

## 2. Minimum sizes per file and per lockup

- Every file has its own minimum: symbol, wordmark, horizontal lockup, stacked lockup, lockup with tagline. Atlassian gives its strapline lockup its own floor ("don't scale below 280 px wide").
- State what is measured (ink width, cap height, lockup width), in px for screen and mm for print, and the evidence (ladder render, printed sample).
- Lockups with small text are size-specific art. NASA's manual asks for lockups to be used at the size shown, because scaling alters the typography. Ship fixed-size or optical-size variants rather than one scalable file.
- Below the smallest tested size, name the fallback file (micro variant, symbol alone).

## 3. Colour by background value

A value matrix is easier to use than a list of approved pairs. NASA set logo colour by the ground's value: on white, red plus black; on very light grounds, black; on dark grounds, white only; on medium values, black or white, never red.

| Ground | Allowed file | Colour | Not allowed |
| --- | --- | --- | --- |
| White | positive | brand ink + accent | – |
| Light (L* > 80) | one-color | ink | accent alone |
| Medium (L* 40–80) | one-color or negative | ink or paper, whichever reaches the contrast floor | accent |
| Dark (L* < 40) | negative | paper | positive |
| Brand colour | negative | paper | ink on accent |
| Photo | negative or positive on a plate | chosen per image at the logo's position | logo over busy detail |

- Express logo-on-colour contrast in palette steps (IBM: foreground and background at least five steps apart on its scale) or as a ratio such as ≥ 3:1. The L* thresholds above are starting values; recalibrate them to the brand palette.
- **Colour spec block per colour:** role, sRGB hex, CMYK with the profile it was converted under, spot reference, and the reference artefact per medium (Pantone chip, physical swatch, approved print). Each value carries a status: *proposed / measured / approved by [person, date]*. NASA ships a physical swatch for visual matching in any medium.

## 4. The misuse page

- Show 8–12 **plausible** errors, the ones a real person will make, each beside its correction and the file to use instead. Implausible errors (logo upside down in neon) waste the page.
- Draw them from the recurring lists: stretch or squash; recolour outside the matrix; outline the letters; add a drop shadow, glow or gradient; place inside a container shape the brand does not use; change letter-spacing or weight; rebuild the lockup with a different gap; put over a busy photo; rotate or set on a vertical axis; use a light tint of the logo on white; add a tagline to the lockup; combine with other graphics. (IBM lists 12 misuses, NASA 9, Atlassian forbids extra containers and changed tile radii.)
- Render each misuse from the master by transformation in the generator, so the error is exact and the correction beside it is the real file.

## 5. Co-branding

- Equal **visual weight**, not equal size (IBM). A dense wordmark next to a light one needs less height to match it. Judge at the size of use.
- Align to the partner logotype's cap height or to its optical centre. Separate the two with a divider or a gap of at least the larger clear-space value.
- State the relationship in text ("in partnership with", "supported by") rather than implying endorsement by proximity. Never put the brand in the masthead of a third party's piece (IBM).
- Who appears first, and on which side, is a rule. Write it with an example for the longest partner name.

## 6. Role separation and fixed assets

- Some marks have a reserved role. NASA's seal is ceremonial and never appears next to the logotype; mission patches occupy their own space. Write which marks never appear together.
- Users never compose their own lockups or take official assets apart (Atlassian). The symbol is used alone only where the context already names the brand, or where clearance makes the lockup impossible.
- Spelling of the name is a rule too: capitalisation, one word or two, accents (Mailchimp prints its own). Include alt text per lockup.

## 7. Never redraw

- Everyone reproduces from the supplied files. NASA's manual says to reproduce from the supplied art, and gives a grid drawing only for large applications such as signage.
- State on the construction page that the grid is for large-format rebuilds and audits. Everyone else uses the files in the delivery matrix.

## 8. Exception procedure

The NYCTA manual (Vignelli and Noorda, Unimark, 1970) included a process for deviating from the standards. Write one paragraph:

- who may approve a deviation (role, not just a name);
- what the request contains (the piece, the rule it breaks, why the standard file does not work, a mock-up);
- where approved exceptions are recorded (a change log in the manual, a row in the project sheet) and when they are reviewed for adoption into the standard.

## 9. Delivery matrix and file naming

Name files `brand_role_variant_colour_size_version.ext`, lowercase, no spaces:

- `umbralsur_symbol_positive_ink_v1.2.svg`
- `umbralsur_symbol_negative_paper_v1.2.svg`
- `umbralsur_symbol_micro_ink_16px_v1.2.svg`
- `umbralsur_lockup-horizontal_positive_ink_v1.2.pdf`

| File | Use | Medium | Colour mode | Minimum size | Ground | Version |
| --- | --- | --- | --- | --- | --- | --- |
| `…_symbol_positive_ink_v1.2.svg` | Web, slides | screen | sRGB | 24 px ink width | white, light | 1.2 |
| `…_symbol_one-color_ink_v1.2.pdf` | Stationery | offset | spot / CMYK | 8 mm | white, light | 1.2 |
| `…_symbol_negative_paper_v1.2.svg` | Dark UI, video | screen | sRGB | 28 px | dark, brand | 1.2 |
| `…_symbol_one-color_ink_v1.2.svg` | Vinyl, laser, embroidery | cut / stitch | single paint, outlines only | per supplier test | any matrix ground | 1.2 |

Put this table where the reader chooses a file (NYCTA's rule: information at the point of decision), at the start of the manual.

## 10. brand.json

Emit a machine-readable twin of the manual from the generator, so developers and agents apply the identity without reading a PDF (after Anthropic's brand-guidelines skill, which expresses a brand as named colour roles and font roles with fallbacks).

```json
{
  "brand": "umbralsur", "version": "1.2",
  "unit": {"name": "u", "viewbox_units": 4, "defined_by": "band thickness / 2"},
  "palette": [{"role": "ink", "hex": "#174B45", "cmyk": null, "spot": null, "status": "proposed"}],
  "type": [{"role": "wordmark", "family": "…", "version": "…", "license": "OFL-1.1", "fallback": "…"}],
  "clear_space_u": {"ideal": 4, "minimum": 2},
  "files": [{"path": "umbralsur_symbol_positive_ink_v1.2.svg", "role": "positive", "min_size": {"value": 24, "unit": "px", "measured": "ink width"}, "grounds": ["white", "light"]}],
  "variants": {"negative": {"optical_delta": "strokes −0.25u", "reason": "light on dark spreads"}}
}
```

`check_svg.py --manifest brand.json` compares file colours with the palette roles and accepts only the geometry differences declared under `variants`. Unknown values are `null` with a status, never guessed.

## Typography sources

Wordmarks and identity type start from a licensed face. See [type sources](type-sources.md).
