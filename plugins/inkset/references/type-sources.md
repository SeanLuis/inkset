# Type sources for wordmarks and identity type

This page covers provenance and licensing. How to choose the faces in the first place (job sheet, letterform tests, pairing, scales, over-used defaults) is in [typography](typography.md).

## Start from a licensed typeface, never a homemade alphabet

An agent drawing letters from scratch produces uneven stems, wobbly curves, inconsistent overshoot and spacing that no amount of refinement fixes. A professional typeface has already solved those problems across hundreds of glyphs. Start there.

1. **Choose a family whose structure fits the brief.** Compare three candidates on the actual name at the same cap height. Look at the letters that carry the name (the R of "Roque", the accented Í), not at the alphabet sample.
2. **Check the license before drawing.** The license must allow conversion to outlines and modification for a logo. Families under the [SIL Open Font License 1.1](https://openfontlicense.org/) allow this; the OFL's restrictions apply to redistributing the font software, not to outlined artwork. Commercial licenses vary: read the EULA's logo or "artwork" clause, or ask the foundry. Do not use a font you cannot license for this purpose.
3. **Set the word, then convert to outlines.** Kern and track it in the font first. Convert to outlines only when the spacing is right in type.
4. **Customise on the outlines.** Typical moves: cut a terminal, join two letters into a ligature, open a counter, adjust one letter's width, add the brand's feature. Each change is a delta on a named glyph, measured in u, done on a copy so the unmodified setting stays available for comparison.
5. **Record the provenance** in the project sheet and in `brand.json`:

| Field | Example |
| --- | --- |
| Family and style | Instrument Sans SemiBold |
| Version | 1.000 (from the font's `name` table, not the website) |
| Source | Google Fonts download, 2026-12-10 |
| License | SIL OFL 1.1 |
| Modifications | "R": leg shortened 0.5u and cut at 30°; "Í": accent moved 0.25u right; tracking +20/1000 |
| Editable source | `src/wordmark_setting.svg` (live text) and `src/wordmark_outlines.svg` |

## When custom lettering is right

Draw letters from nothing only when the brief supplies a letterer's drawing to trace, or when the name is two or three letters and the drawing is a monogram rather than an alphabet. Even then, borrow proportions (stem/x-height ratio, overshoot, contrast axis) from a reference family and write them down.

## Avoid the default

A geometric sans in wide tracking is the most common generic wordmark (see [critique](critique.md)). If the brief earns a geometric sans, change something structural: width, a joined pair, a cut. Tracking and weight alone do not make it the client's.

## Identity type for running text

Set by the [type skill](../skills/type/SKILL.md) using the selection procedure in [typography](typography.md). Record the same fields (family, version, source, license, fallback) for every family the system distributes, and keep the wordmark's face separate from the reading face.
