---
name: logo
description: Creates or redraws a logo, lettering, symbol or detailed crest, with a primary lockup and an icon when requested. Use it for briefs centered on the mark itself, including revisions of legacy marks.
---

# Design a logo

**Invoke:** `$inkset:logo` in Codex, `/inkset:logo` in Claude Code, or ask your agent to follow `skills/logo/SKILL.md`. Treat what follows as the brief. If there is an existing master and a specific correction, make that correction first. Use proper names exactly as given.

If the typology is defined, open and follow its path: [wordmark](../wordmark/SKILL.md) for a drawn name, [symbol](../symbol/SKILL.md) for a standalone mark, or [combination](../combination/SKILL.md) for a lockup that combines both parts. If the client simply says "logo", let the medium and the reading requirement decide. To teach the differences, open the [workshop method](../../references/workshop-method.md).

1. Gather the name, primary use, smallest size, and any files whose format must be preserved. If they are already in the brief, work with them. Name the tier (mark / detailed mark / illustrated emblem). For the detailed tiers follow [detailed SVG](../../references/detailed-svg.md); for the emblem tier, give an estimate and a simpler fallback before drawing.
2. For a new brand, write the sector's obvious answer, then compare structurally different routes with [sketch](../sketch/SKILL.md). For a revision, prepare variants of the detail in question and compare them within the full word. When redrawing a legacy mark, test line weight, terminals and negative space separately and across applications (the three levers of Aicher's Lufthansa redraw).
3. Settle the composition before adding color. If the initial is already the symbol, test integrating it into the name and extracting it as an icon. Check how the name reads aloud and the spacing around the special letter.
4. Apply [grid](../grid/SKILL.md) and [refine](../refine/SKILL.md) as the drawing requires. Produce the outputs with [svg](../svg/SKILL.md), including its render-and-check loop.
5. Deliver the lockup, the reversed optical variant, the icon where applicable, and a contact sheet. Critique and check with [check](../check/SKILL.md). For a revision, also replace any previews and rules that depended on the previous drawing.

**Read as you need them.**
- [Critique](../../references/critique.md): specificity first, generic list
- [Detailed SVG](../../references/detailed-svg.md): crests, emblems, interlace, tone collapse
- [Small sizes](../../references/small-sizes.md): reductions, icons, reversed files
- [Type sources](../../references/type-sources.md): starting a wordmark from a licensed face
