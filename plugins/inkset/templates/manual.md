# [Brand] · Identity manual · [version]

**Intended use.** [Audience, media, date and person responsible for updates.] Every rule below states a value, a unit, the edge it is measured from and the file it applies to. Rule patterns and sources: [manual rules](../references/manual-rules.md).

<!-- PDF build. This file is the editable source. The H1 ("Brand · Title · version") and the paragraph above become the cover; any paragraph after it opens the contents page; each H2 becomes a chapter with its own page and running head. Build and verify:
     python3 scripts/build_manual.py manual.md --brand brand.json      (A4; --size letter, --fonts DIR, --theme extra.css, --continuous)
     python3 scripts/check_pdf.py manual.pdf --expect-size a4 --render out/pages
     Open out/pages/contact.png and every page before delivering. Put a lone image on its own line to get a numbered figure; its alt text is the caption. Delete this comment. -->

## Choose a file

Put this table where the reader makes the choice. Names follow `brand_role_variant_colour_size_version.ext`.

| I need | File | Medium | Colour mode | Minimum size (what is measured) | Grounds | Version |
| --- | --- | --- | --- | --- | --- | --- |
| [application] | [`brand_symbol_positive_ink_v1.0.svg`] | [screen / offset / screen-print / vinyl / embroidery] | [sRGB / CMYK / spot / single paint] | [value, unit, ink width or cap height] | [from the value matrix] | [v] |

Machine-readable twin: [`brand.json`]. Everyone reproduces from these files. Nobody redraws the mark or composes a new lockup.

## Recognize the mark

[One-color master. Exact name and its spelling rule (capitalisation, one word or two, accents). The feature that gives the mark its identity and the brief fact it carries. When to bring in the wordmark. Alt text per lockup.]

## Mark type and independence of its parts

[Identify the parts that exist, when each use is allowed and which master applies. If text and image form an integrated mark, illustrate the complete composition. Name any mark with a reserved role (seal, badge) and where it never appears.]

## Construction and optics

[Sheet built from the same master path. Origin, unit, axes, shapes, dimensions and an enlarged junction. Name the edge each measurement starts from, and any compensation (overshoot, reversed-file delta). Numbers on the sheet come from the model.]

> The construction grid is for large-format rebuilds and audits. For everything else, use the files in "Choose a file".

## Clear space

| Value | Multiple of X | X is | Measured from |
| --- | --- | --- | --- |
| Ideal | [e.g. 1X] | [a visible part of the mark: cap height, band width] | [the ink, every side] |
| Minimum | [e.g. 0.5X] | [same] | [same; only where the ideal cannot fit] |

[Clear-space sheet drawn from the master, with X shown on the mark. If a distribution file includes built-in padding, say how much and subtract it.]

## Minimum sizes and responsive set

| File or lockup | Screen minimum | Print minimum | Below that, use | Evidence |
| --- | --- | --- | --- | --- |
| [symbol / wordmark / lockup / lockup with tagline] | [px, what is measured] | [mm] | [micro variant / symbol alone] | [ladder render, printed sample, or pending] |

[Reduction ladder at actual size. Lockups with small type are size-specific art: ship them at fixed sizes.]

## Colour

**Value matrix.**

| Ground | File | Colour | Not allowed |
| --- | --- | --- | --- |
| White | [positive] | [ink + accent] | [ ] |
| Light | [ ] | [ ] | [ ] |
| Medium | [ ] | [ ] | [ ] |
| Dark | [negative] | [paper] | [ ] |
| Brand colour | [ ] | [ ] | [ ] |
| Photo | [ ] | [chosen at the logo's position] | [busy detail] |

Logo-on-colour contrast: [palette steps or minimum ratio].

**Colour spec.** Selection procedure, OKLCH conversion and CVD matrices: [colour](../references/colour.md).

| Role | sRGB hex | OKLCH | CMYK (profile) | Spot | Reference artefact per medium | Contrast pairs | CVD check | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [ink] | [value] | [L C h] | [value or pending] | [value or pending] | [swatch, chip, approved print] | [on paper n:1] | [pass, or the pair that merges and its second code] | [proposed / measured / approved by whom, date] |

One-colour mapping: [each role → ink, paper, tint or pattern]. Dark variant: [composed values, not inverted].

## Typography

[Specimen with accents and figures, hierarchy, weights, availability and license terms. Wordmark typeface: family, version, license and modifications ([type sources](../references/type-sources.md)). Why these faces: the job sheet in [typography](../references/typography.md) §1. Substitution rule for people without the fonts.]

| Text role | Family, style and weight | Size / leading / unit | Spacing and width | Verified fallback |
| --- | --- | --- | --- | --- |
| [headline, body or label] | [value] | [value per medium] | [measurement] | [result] |

## Co-branding

[Equal visual weight, not equal size. Alignment to the partner's cap height or optical centre. Order and side. Separation (divider or gap ≥ the larger clear space). The relationship stated in text. Example with the longest partner name.]

## Applications

[Two uses from the brief, where relevant. Show real content and dimensions.]

## Misuse

[8–12 plausible errors. Each one rendered from the master, beside its correction and the file to use.]

| Error (figure) | Why it fails | Correction (figure) | File to use |
| --- | --- | --- | --- |
| [stretched lockup] | [changes the drawing's proportions] | [scaled uniformly] | [`brand_lockup-horizontal_positive_ink_v1.0.svg`] |

## Exceptions

[Who may approve a deviation (role). What a request contains: the piece, the rule it breaks, why the standard file does not work, a mock-up. Where approved exceptions are recorded and when they are reviewed for adoption.]

## Production, files and changes

[Outstanding physical tests, location of the editable source and generator, change log. For each change, list which files and rules are affected. Do not attribute approvals without evidence.]
