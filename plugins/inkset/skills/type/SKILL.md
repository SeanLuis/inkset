---
name: type
description: Defines an identity's typography, from selection and licensing to hierarchy, spacing, languages and specimens on real media.
---

# Design the identity typography

**Invoke:** `$inkset:type [brand, language and medium]` in Codex, `/inkset:type [brand, language and medium]` in Claude Code, or ask your agent to follow `skills/type/SKILL.md`.

Identify which texts someone else will have to set after receiving the system. To draw or adjust a single brand word, go in through [wordmark](../wordmark/SKILL.md).

1. **Inventory.** Gather long headlines, paragraphs, labels, figures, dates and characters from the languages actually used. State background, width and reading distance. If the destination is an interface, add the narrowest button and a state with numbers or symbols.
2. **Selection.** Write the job sheet first (distance, medium, languages, text length, data, who sets it), then compare 3 candidates using the same sample at equal x-height. Look at apertures, stroke contrast, ascender length, figures and symbols, and set the disambiguation string `Il1| O0o rn m cl d 5S 8B`. Justify any face on the over-used list ([typography](../../references/typography.md) §9) from the job sheet, or replace it. First test how many roles the weights of a single family can cover. Justify any additional family by the function it serves.
3. **Coverage and provenance.** Record family, version (from the font file), license, actual weights, the variable axes you will use, where it was obtained, known usage or redistribution permissions and a viable substitute. Verify with names and words from the project. For Spanish, "Íñigo", "pingüino" and "¿Qué cambió?" make useful tests.
4. **Spacing.** Set the overall rhythm of headlines with tracking. Review specific pairs with kerning when the format allows that control. In running text, test size, leading and column width together (45–75 characters; caps tracked +5 to +12%). Compare the same paragraph at two measures and look at breaks, tight lines and reading continuity.
5. **Hierarchy.** Start from a modular ratio (1.2 or 1.25 for manuals), adjust by eye, and separate each of at most 3–4 levels by two dimensions (size and weight, size and space). Compose a piece with final or equivalent content. For each role, record family, style, weight, size, leading, spacing, unit and medium. For example, take a long headline, a subtitle and a button from the same screen. Change the headline and check whether the button stays visible.
6. **Tests.** Render a specimen with those roles and note at what size and on which medium you reviewed it. Switch to the fallback font and check accents, breaks, readability and background. If there is a print version, leave the paper test pending until it can be inspected.
7. **Delivery.** Save the specimen, style table, font sources and an application example. Distribute font files according to the confirmed permissions. Carry the rules over to the [manual](../manual/SKILL.md).

**Exit criterion.** A third party can replace the headline and body text while keeping the hierarchy and the content legible. Record the test in the [project sheet](../../templates/project-sheet.md). The typography bibliography is in the [workshop method](../../references/workshop-method.md).

**Read as you need them.**
- [Typography](../../references/typography.md): job sheet, letterform tests, pairing, licence uses, metrics, numerals, scales, over-used defaults
- [Type sources](../../references/type-sources.md): licenses, versions, provenance record
- [Design principles](../../references/design-principles.md) §2–3, §12: hierarchy, contrast, legibility vs readability
- [Manual rules](../../references/manual-rules.md) §10: type roles in brand.json
- [Workshop method](../../references/workshop-method.md): typography bibliography
