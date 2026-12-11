---
name: system
description: Defines lockups, ideal and minimum clear space, minimum sizes, a colour value matrix, typography, backgrounds, co-branding and digital or print applications.
---

# Compose the visual system

**Invoke:** `$inkset:system` in Codex, `/inkset:system` in Claude Code, or ask your agent to follow `skills/system/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

**Input.** The mark, the literal name, and the media and languages in the brief. Use the [project sheet](../../templates/project-sheet.md) to tie measurements to masters. Every rule you set states a value, a unit, the edge it is measured from and the file it applies to.

To fix the symbol/name relationship, use the masters from [combination](../combination/SKILL.md). To set text styles, run [type](../type/SKILL.md) and reuse its specimen in the applications.

1. **Lockup.** Compose symbol and name. Fix the visible height, gap and alignment line. Adjust optically using difficult pairs (AV, Ta), accents and real descenders. Try a long and a compact lockup if there are different containers. For sub-brands or languages, test the longest name, and define reading order, permitted line breaks and the precedence of the master brand.
2. **Clear space.** Choose a visible part of the mark as the unit X (cap height, band width, logo height) and measure from the edge of the ink on each side. Give an **ideal** and a **minimum** value, both as multiples of X. Place neighboring text, an edge and a photo at each distance. If the lockup loses its separation, repeat with more space. If the SVG already includes an internal margin, subtract it when composing the piece.
3. **Minimum sizes.** Identify what is being measured (symbol width, letter height or lockup width) for each file and each lockup type. Build a size ladder in px for screen and another in mm for print. Observe at actual size and at viewing distance. A result at 2× does not replace the test at 1×. Link each minimum to the file that meets it and name the fallback below it. Lockups with small type ship at fixed sizes.
4. **Colour.** Select with the [colour procedure](../../references/colour.md): nouns from the brief (materials, places, objects), a sector map, roles before swatches (ink, paper, signal, support, neutral ramp, status), value structure first (greyscale test, ΔL between roles), then hue and chroma in OKLCH; test each role on every approved ground (Albers) and through the three colour-vision simulations. Build a value matrix (white, light, medium, dark, brand colour, photo) naming the file and colour allowed on each ground, and define logo-on-colour contrast in palette steps or as a ratio. For web, record sRGB and HEX; for print, specify the physical swatch, ICC profile, substrate and process before fixing CMYK or spot values, each with a status (proposed, measured, approved by whom). If these are pending, say so. If the palette lands on cream, serif and terracotta, justify it from the brief or change it ([critique](../../references/critique.md) §5).
5. **Typography.** Select with the [typography procedure](../../references/typography.md): the job sheet (distance, medium, languages, who sets it) before any candidate, one family before two, licence before love. Define family, weight, size, leading, measure, tracking, numerals and an available fallback. Check figures, accents, opening punctuation and glyphs for each language. Document the license terms for using and distributing the font files. Keep the typeface of the name separate from the reading typeface.
6. **Applications.** Build the pieces in the brief with realistic content. On an avatar, check circular cropping and recognition; on a poster, hierarchy at a distance. In co-branding, match visual weight rather than size, align to the partner's cap height, state the relationship in text, and fix order and separation. Include an extreme application that could fail. Judge every piece with the [design-principle tests](../../references/design-principles.md): one focal point, hierarchy in the thumbnail, alignment to the grid, proximity, balance.
7. **Accessible reading.** For interface text, measure contrast against the effective background, including over photographs. WCAG 2.2 AA requires 4.5:1 for normal text and 3:1 for large text. The criterion makes an exception for text that is part of a logo. Document its legibility anyway, and test controls, labels and editorial text separately. [Success Criterion 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

**Output.** Selection table by medium, master compositions, value matrix, `brand.json` entries and examples for [producing the manual](../manual/SKILL.md).

**Read as you need them.**
- [Manual rules](../../references/manual-rules.md): clear space, minimums, value matrix, co-branding
- [Manuals](../../references/manuals.md): how NASA, IBM, Atlassian and others wrote these rules
- [Small sizes](../../references/small-sizes.md): ladders, reversed files, platform icons
- [Colour](../../references/colour.md): selection procedure, OKLCH ramps, CVD matrices, print reality, spec table
- [Typography](../../references/typography.md): job sheet, letterform tests, pairing, scales, over-used defaults
- [Design principles](../../references/design-principles.md): Gestalt, hierarchy, grid, balance, optical corrections as tests
- [Type sources](../../references/type-sources.md): licensing and provenance
