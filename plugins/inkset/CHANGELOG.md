# Changelog

## 3.0.0 (2026-12-10)

### Changed

- The whole plugin is now in English: skills, references, templates and examples.
- Files and folders were renamed to English paths: for example `references/geometry.md`, `references/manuals.md`, `references/svg.md`, `references/workshop-method.md`, `templates/manual.md` and `templates/project-sheet.md`. Update any links into 2.x paths.
- The skills no longer assume one agent. Each starts with a neutral invocation line (`$inkset:x` in Codex, `/inkset:x` in Claude Code, or "follow `skills/x/SKILL.md`" in any other agent). `help` has the full per-agent table.
- Every skill ends with a "Read as you need them" list of its references.

### Added: references

- `references/detailed-svg.md`: tiers (mark, detailed mark, illustrated emblem) with estimates and a fallback, a model block, the shape inventory, one generator for every view, z-lists and real gaps for interlacing, tone tokens with a one-ink collapse, line-work and curve rules, the responsive set, the verification loop and a fault table. Production discipline adapted from the Anatomy skill.
- `references/small-sizes.md`: visible size, keylines (Material), pixel snapping, overshoot starting ranges (FontLab), reversed optical variants (IBM), platform containers (Apple, Android adaptive, W3C maskable, favicon, avatar) and the micro-variant protocol.
- `references/manual-rules.md`: ideal and minimum clear space, minimums per lockup, the colour value matrix (NASA), contrast in palette steps (IBM), the misuse page, co-branding by visual weight, role separation, "never redraw", an exception procedure (NYCTA), the delivery matrix, file naming and `brand.json`.
- `references/critique.md`: render first and critique before reading the checker, the specificity test, the 2-second read, P0–P3 severity, bounded rounds, the generic-mark list (including the cream + serif + terracotta palette and default geometric-sans wordmarks), "write the obvious answer first" and the reason behind each rule. Adapted from Impeccable and frontend-design.
- `references/type-sources.md`: wordmarks start from a licensed typeface (for example SIL OFL families), converted to outlines and customised, with family, version, license and modifications recorded.
- `references/manuals.md` now also covers NASA (1975), IBM 8-bar, Atlassian, Mailchimp, NYCTA/Unimark and Lufthansa/Aicher, plus Material icons, Apple app icons, Android adaptive icons and W3C maskable icons.

- `references/colour.md`: how to select a palette, in order: nouns from the brief, a sector map, roles before swatches, value structure first (greyscale test, ΔL between roles), hue and chroma in OKLCH (with a stdlib conversion), harmony models as generators, Albers' interaction on every approved ground, WCAG 2.2 contrast (text, non-text, colour not the only code), colour-vision simulation with the Machado 2009 matrices, print reality (gamut, profiles, coated/uncoated spot, ink limits, rich black, tolerance), dark mode composed not inverted, generic palettes to avoid, the colour spec table and a worked example (Umbral Sur).
- `references/typography.md`: selection by function (job sheet: distance, medium, languages, who sets it), classification and voice, letterform tests for small sizes and distance (x-height, aperture, contrast, disambiguation string), pairing by contrast of role, licence uses, glyph coverage and vertical metrics, optical sizes and numerals, measure, leading and tracking, modular scales, over-used defaults to justify or avoid. Linked both ways with `type-sources.md`.
- `references/design-principles.md`: Gestalt grouping, hierarchy, contrast, alignment and grids, proximity, repetition, balance and visual weight, optical corrections with starting values, proportion (and the golden ratio as a post-hoc myth), rhythm, Rand's qualities as tests, legibility vs readability, and a table mapping each principle to a critique entry and severity. Sources: Wertheimer, Koffka, Arnheim, Müller-Brockmann, Albers, Itten (with caveats), Bringhurst, Lupton, Rand, Frutiger, Tschichold, Tracy.

### Changed: skills and templates

- `new`, `logo` and `brief` name the tier before drawing and send detailed requests to `detailed-svg.md`. `logo` adds the three levers for redrawing a legacy mark: line weight, terminals and negative space.
- `sketch` writes down the sector's obvious answer first and keeps it as a control. Every route must differ from it in structure.
- `svg` and `check` add the render loop (contact sheet, 8× crops, read every PNG), roles, `brand.json`, file naming and a one-batch fix limit. `check` puts the visual critique before the checker and adds checks for specificity, variants and rules.
- `refine` adds overshoot starting values, the reversed file as a declared optical variant, and a last round that may only remove or adjust shapes.
- `symbol` adds keyline grids, pixel snapping and platform icon deliverables. `system` adds ideal and minimum clear space, the value matrix and co-branding by visual weight. `manual` adds the misuse page, the exception procedure, the delivery matrix and the rule that the construction grid is only for large-format rebuilds. `wordmark` starts from a licensed typeface and records overshoot and the spelling rule. `grid` formats sheet text from the model.
- `templates/manual.md` adds sections for clear space (ideal and minimum), the value matrix, the colour spec with status, the misuse page, co-branding, exceptions, and the delivery matrix with naming. `templates/project-sheet.md` adds the tier, an "against the generic" block (obvious answer, generic-pattern check), the shape inventory and accepted findings.

- `manual` delivers a PDF by default, with its Markdown and HTML as the editable source: build with `build_manual.py`, verify with `check_pdf.py`, look at every rendered page, fix and rebuild. `system` selects colour and type with the new procedures and judges applications with the principle tests. `type` starts from a job sheet, a disambiguation string and a modular ratio. `check` adds rows for the principle tests and the PDF manual. `help` lists the PDF tooling and the new references. `critique.md` adds §9, principles as checks. `templates/manual.md` explains the PDF build and widens the colour spec (OKLCH, contrast pairs, CVD check, one-colour mapping, dark variant).

### Added: tooling and evals

- `scripts/check_svg.py` has been rewritten from a structural lint into a geometry and render checker. It adds `--role master|positive|negative|one-color|icon|sheet`, `--sizes`, `--grid`, `--precision`, `--manifest brand.json`, `--render` (headless Chrome), `--sheet`, `--zoom auto` and `--json`.
- `scripts/check_links.py` resolves every relative link in the plugin's Markdown.
- `scripts/build_manual.py` turns `manual.md` (+ `brand.json`, optional `--theme` CSS and `--fonts` folder) into print HTML and a PDF through headless Chrome: a stdlib Markdown converter, A4 or Letter, a cover from the H1 and the intended-use paragraph, contents with real page numbers (read back from the PDF and printed again), one chapter per H2 with a running head, `n / N` folios, figures and table rows kept whole, SVG kept vector, local links printed as text so no local path leaks into the PDF. It reads `brand.json` type roles in any shape (role dicts, strings, lists with `role`, metadata keys ignored), loads `files` listed per role, cuts static instances of variable fonts with fontTools when available (`--instance 'Family:wght=600'`), and reports brand families that did not reach the PDF and Type 3 fonts.
- `scripts/check_pdf.py` reads a PDF with the standard library: pages, page-size consistency, fonts and embedding, text, vector and raster marks per page, blank and sparse pages, title, language, tagging, bookmarks and links. Fails on no pages, blank pages, unembedded fonts, mixed sizes or a wrong `--expect-size`; warns on Type 3 fonts (variable fonts printed by Chrome). `--render DIR` writes page PNGs (pdftoppm or Ghostscript) and a contact sheet.
- `scripts/tests/test_manual_pdf.py`: the converter construct by construct, brand tokens, the checker on hand-made PDFs, and an end-to-end build of the Umbral Sur manual (skipped without Chrome).
- `evals/evals.json`: five evals (an accented wordmark, a detailed crest, documenting a raster logo, an app-icon and favicon set, a co-branded manual), each with criteria that can be checked.
