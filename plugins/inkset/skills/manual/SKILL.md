---
name: manual
description: Designs and writes illustrated identity manuals, from a one-page usage sheet to multi-brand guidelines, with a file selector, construction, value matrix, misuse page, exception procedure, delivery matrix and brand.json, delivered as a tested PDF built from editable Markdown.
---

# Produce the identity manual

**Invoke:** `$inkset:manual` in Codex, `/inkset:manual` in Claude Code, or ask your agent to follow `skills/manual/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

**Input.** Decision sheet, masters and applications. If the client has only supplied a logo, document its provenance, measure what can be observed and flag any new rules as proposals. If the only source is a bitmap, mark every measurement as an estimate. Work in the requested format. If none is specified, deliver a **PDF** plus its editable source: the Markdown (with images and relative links) and the HTML it prints from.

1. Define the reader and the task. A printer needs to identify the artwork, ink and size. A social media editor needs to choose the variant, background and crop. Place the file selector (the delivery matrix) at the beginning, where the choice is made.
2. Open the [editorial template](../../templates/manual.md). Group chapters by the decisions the reader makes. Keep a navigable table of contents in long manuals, and a quick-reference page when there are several channels.
3. Design the page with margins, columns and fixed zones for rule, evidence and caption. As a starting point, try two columns on the technical sheet (wide drawing, dimensions alongside) and a single column on mobile. Keep one scale for every construction and reduction figure, with the figure filling about 60% of its panel.
4. Build each rule from a verb, a value, a unit, the edge it is measured from, the file, the figure and an example in context. Clear space has an ideal and a minimum; colour uses a value matrix. The misuse page shows 8–12 plausible errors rendered from the master, each beside its correction and the file to use. Users never compose their own lockups; the manual says who may approve an exception and where it is recorded.
5. On the construction page, reuse the master outline and print numbers formatted from the model. Label optical exceptions next to the affected area. State that the construction grid is for large-format rebuilds and audits; everyone else uses the files. The [Umbral Sur example](../../examples/umbral-sur/manual.md) presents a reproducible sheet.
6. On the delivery page, link specific files named `brand_role_variant_colour_size_version.ext`, with medium, colour mode, minimum size and ground for each, and link `brand.json`. Add a contact or responsible role if known, the date, a change log and outstanding tests. Do not attribute approvals without evidence.
7. **Build the PDF:** `python3 scripts/build_manual.py manual.md --brand brand.json` (headless Chrome; `--size letter`, `--theme extra.css`, `--fonts DIR` to embed brand fonts, `--continuous` for short manuals). It makes the cover from the H1 and first paragraph, contents with real page numbers, one chapter per H2 with running heads and `n / N` folios, and keeps SVG figures vector. Fonts come from the system, from `files` listed under each role in `brand.json` "type" (`display`, `reading`, … as a family string or `{family, fallback, weights, files}`), or from `--fonts DIR`. If it reports a brand family missing from the PDF, supply the files; never ship a fallback silently.
   **Variable fonts.** Chrome prints them as Type 3 drawings (`check_pdf.py` warns). With fontTools importable (`pip install fonttools`), the build cuts static instances itself for the weights in `brand.json` plus 400 and 700, and `--instance 'Zilla Slab:wght=700'` adds more. Without it, cut them by hand, pinning every axis, and pass the folder: `fonttools varLib.instancer ZillaSlab-VF.ttf wght=700 -o fonts/ZillaSlab-Bold.ttf` (add `wdth=100` etc. for each extra axis).
8. **Verify, look, fix, rebuild.** Run `python3 scripts/check_pdf.py manual.pdf --expect-size a4 --render out/pages` (zero pages, blank pages, unembedded fonts and mixed sizes fail). Then open `contact.png` and every page PNG: cover, contents numbers, running heads, figures and table rows not split, crops, glyphs, captions. Fix the Markdown or the theme and rebuild until clean; a clean check is a floor, not approval. Run `scripts/check_links.py` on the source. For press, confirm format, margins and bleed with the printer (the build has no bleed or crop marks); for screen, check reading order and image descriptions.

## From masters to rules

| Master or output | What the manual turns into a usable instruction |
| --- | --- |
| [Wordmark](../wordmark/SKILL.md) | The exact spelling as a rule, the typeface source and license, and how legibility changes below the tested size. |
| [Symbol](../symbol/SKILL.md) | When it may appear alone and which file corresponds to each tested range, including micro and platform icons. |
| [Combination mark](../combination/SKILL.md) | Proportion, gap and alignment reference. Whether the parts may be used separately. |
| [Typography](../type/SKILL.md) | Specimen, style table, substitutions and a test with new content. |

**Transfer test.** Choose a task the recipient will actually perform, such as building a header with a two-line title. From a clean copy, select the right file, apply the margin, replace the text and export the piece. Record the page consulted, the rule that was missing and the fix. State whether a third party carried out the task or whether it was a self-review.

**Output.** A manual ready for the reader's task, editable where agreed, `brand.json`, and a list of linked files for [verification](../check/SKILL.md).

**Read as you need them.**
- [Manual rules](../../references/manual-rules.md): every rule pattern, misuse list, naming, brand.json
- [Manuals](../../references/manuals.md): primary sources and what each solves
- [Editorial template](../../templates/manual.md)
- [Colour](../../references/colour.md) and [typography](../../references/typography.md): the spec tables the manual prints
- [Design principles](../../references/design-principles.md): hierarchy, grid and proximity tests for the pages themselves
- [Workshop method](../../references/workshop-method.md): the sequence and its sources
