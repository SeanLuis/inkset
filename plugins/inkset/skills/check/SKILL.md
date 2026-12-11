---
name: check
description: Critiques and audits an identity kit and its manual before delivery. Renders the files, judges specificity and reading at actual size first, then runs the SVG checker, the PDF checker, link check and manual-rule checks, and reports findings as P0–P3.
---

# Verify the delivery

**Invoke:** `$inkset:check` in Codex, `/inkset:check` in Claude Code, or ask your agent to follow `skills/check/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

**Input.** The folder the client will receive, the manual format and the planned applications. Run the test from a clean copy of the delivery.

**Order matters.** Render the contact sheet first (`check_svg.py --render --sheet out/contact.png --zoom auto`) and write the visual critique of it: the specificity verdict, the 2-second read, 2–3 strengths and 3–5 issues ([critique](../../references/critique.md)). Run the checker second. Then report what each found alone, as P0–P3.

| Check | Method | Expected evidence |
| --- | --- | --- |
| Specificity | Place the mark beside three marks from the sector at the same height. Compare with the generic list. | The feature that belongs to this brief, or a P0 |
| Geometry | Overlay the master and the outline used on the sheet, at the same scale and origin. Zoom in on terminals, joins and gaps. | A match, or an identified optical delta |
| File | Run the [checker](../../scripts/check_svg.py) on every final SVG with its `--role` and `--manifest brand.json`; open it in a second viewer. | Zero errors per class, read PNGs, accepted warnings with reasons |
| Variants | Compare positive, one-color and negative geometry. | Identical, or different only as declared in `brand.json` |
| Scale | Render at the stated minimums and the next size down (`--sizes`). Measure the ink box; test on every ground in the value matrix. | Sample image, chosen version and the first feature to fail |
| Rules | Read every manual rule. | Each states value, unit, the edge it is measured from and the file |
| Application | Build a piece using only the manual. Measure margin, alignment and legibility. | A third party can pick the file and reproduce the piece |
| Reproduction | For print or fabrication, check the profile and separations, or print a measured sample at 100%. | Substrate, process and result; without a sample, leave the physical minimum outstanding |
| Principles | Run the [design-principle tests](../../references/design-principles.md) on the mark and on manual pages: silhouette, blur, greyscale, thumbnail order, mirror. Check the palette against [colour](../../references/colour.md) §6 (contrast, three CVD simulations). | Each failure mapped to a critique entry with severity |
| PDF manual | Run `scripts/check_pdf.py manual.pdf --expect-size a4 --render out/pages`, then open `contact.png` and each page PNG. | 0 errors (no blank page, fonts embedded, one page size), contents numbers that match, no split figure or table row |
| Delivery | Run `scripts/check_links.py` (or open every relative link) from the copied folder. Check file names against the naming rule, versions, sources and font licenses. | Inventory consistent with the manual and `brand.json` |

Report each failure with severity, file, context, visible effect and fix. Fix within the scope of the brief in one batch, re-run the affected checks once, then stop and report what remains. A clean checker run is a floor, not approval. Distinguish verified output, proposal and pending test. A human approval only counts if the responsible person actually gave it.

**Final handoff.** Summarize where the master, the SVGs, `brand.json`, the manual, the examples and the test log are. Name the next decision only if it requires external input.

**Read as you need them.**
- [Critique](../../references/critique.md): protocol, specificity, generic list, severity
- [SVG recipes](../../references/svg.md): checker flags and roles
- [Small sizes](../../references/small-sizes.md): ladders, safe zones, fault table
- [Manual rules](../../references/manual-rules.md): what a complete rule contains
- [Design principles](../../references/design-principles.md), [colour](../../references/colour.md), [typography](../../references/typography.md): the tests behind the critique
