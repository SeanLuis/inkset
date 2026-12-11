---
name: svg
description: Prepares vector masters and self-contained SVG logo files from one model. Handles viewBox, arcs, holes, one-color and reversed variants, file naming, brand.json, export, and a render-and-check loop with the Inkset checker.
---

# Produce SVG files

**Invoke:** `$inkset:svg` in Codex, `/inkset:svg` in Claude Code, or ask your agent to follow `skills/svg/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

**Input.** A confirmed outline, colors and variants, or a file to clean up. For crests, emblems, interlaced monograms or anything with more than eight shapes, follow [detailed SVG](../../references/detailed-svg.md) from its step 1. For a reproducible example, examine the [generator](../../examples/umbral-sur/generate.py).

1. Keep one generator or editable source with a model block: unit, named constants, derived values, coordinate precision. Every file and every number printed on a sheet comes out of it. Keep any copy with type converted to outlines separate from the master, and keep the font's family, version and license.
2. Compute the viewBox from the ink box plus the declared padding; never type it. Document whether it encloses only the ink or includes a margin. An icon family may share a common canvas; measure the ink size after scaling. Inspect strokes that protrude by half their width and miter spikes at joins.
3. Use primitives for simple geometry and closed subpaths for cutouts. Set fill-rule explicitly when there are holes. Counters are holes: never paint paper-coloured shapes over the ink, and never fake an over-under with a white stroke. Export color, one-color and reversed versions as requested. The reversed file reveals the background through its holes and is an optical variant with a declared delta, not an inversion ([small sizes](../../references/small-sizes.md) §5).
4. Distribution files are filled outlines: one paint per colour role, no transforms, no opacity or blend tricks, no live text, no grid or invisible working objects, no editor metadata. Embed essential styles. Name them `brand_role_variant_colour_size_version.svg` and write `brand.json` from the same model ([manual rules](../../references/manual-rules.md) §9–10).
5. Render and check. Run the [checker](../../scripts/check_svg.py) on each file with its role: `python3 scripts/check_svg.py FILE --role master|positive|negative|one-color|icon --precision 2 --manifest brand.json --render --sheet out/contact.png --zoom auto`. For icons add `--sizes 16,24,32,48 --grid 1`; add `--json` when another tool reads the result.
6. Open every PNG it writes, including the 8× crops of the tightest gaps and sharpest corners. Write the visual critique before reading the text report ([critique](../../references/critique.md)). Fix all findings in one batch, run once more, then stop. A clean report is a floor, not approval. Record accepted warnings and their reason in the project sheet.
7. If a vector PDF is requested, open the export and check type, box and separations appropriate to the process. For PNG, set the actual width/height and check transparency at 1× and 2×. For the web, document the alt text in its context of use.

**Output.** Master, distribution SVGs, `brand.json`, contact sheet, agreed derived sizes and notes for applying the versions. Continue with [system](../system/SKILL.md) or the [final check](../check/SKILL.md).

**Read as you need them.**
- [SVG recipes](../../references/svg.md): paths, holes, viewBox, accessibility, checker flags
- [Detailed SVG](../../references/detailed-svg.md): tiers, shape inventory, interlace, tone collapse, fault table
- [Small sizes](../../references/small-sizes.md): pixel snapping, reversed deltas, platform icons
- [Critique](../../references/critique.md): read the render before the checker
- [Manual rules](../../references/manual-rules.md): file naming, delivery matrix, brand.json
