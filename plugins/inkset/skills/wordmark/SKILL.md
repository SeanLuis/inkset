---
name: wordmark
description: Designs or corrects a wordmark from a licensed typeface converted to outlines and customised. Works on letter structure, overshoot, optical spacing, the spelling rule and how the whole word reads.
---

# Design the wordmark

**Invoke:** `$inkset:wordmark [name or file]` in Codex, `/inkset:wordmark [name or file]` in Claude Code, or ask your agent to follow `skills/wordmark/SKILL.md`.

**Input.** Literal spelling, capitalization, languages, critical medium and any existing master. The [workshop method](../../references/workshop-method.md) lets you compare the brief against the other typologies.

1. Write the word exactly as it will be published. Mark repeated letters, difficult pairs, symbols, accents and descenders. If there is an emblematic initial, test it as the first letter of the word.
2. Start from a licensed typeface, never from a homemade alphabet. Set the name in three candidate families at the same cap height and compare the letters that carry it. Check that the license allows outlining and modification (SIL OFL families do), then set, kern and track the word in type before converting to outlines. Draw letters from nothing only when the brief supplies a letterer's drawing. Record family, version, source, license and every modification ([type sources](../../references/type-sources.md)).
3. On the outlines, draw the baseline, the cap height, and the x-height where there are lowercase letters. Define the reference stroke weight, counters and terminals, and make the structural change that makes the word the client's (a cut, a joined pair, a width). A default geometric sans with wide tracking and no structural change is generic ([critique](../../references/critique.md)). Start overshoot at 1–3% of cap height and confirm at actual size. Record overshoot and the spelling rule (capitalisation, one word or two, accents) as manual rules, as Mailchimp does.
4. Adjust the overall spacing first. Then review each pair within the full word. In "Vela", look at the white space the diagonal of the V leaves in front of the e, and compare it with "el" and "la". Save the before and after at identical scale.
5. Show the word in one color and reversed in the narrowest destination. Read the full name, check accents, and note where the first counter closes up or letters become confusable. If a reader takes part, record their literal reading.
6. Deliver the editable setting, the word converted to outlines and a usage sample. If a standalone initial is required, link it as a variant. For variable product text, continue with [typography](../type/SKILL.md).

**Exit criterion.** The distribution file preserves the spelling and opens with the same appearance without relying on a locally installed font. Attach evidence of legibility at the committed size. Apply the [SVG check](../svg/SKILL.md).

**Read as you need them.**
- [Type sources](../../references/type-sources.md): licensed starting point and provenance record
- [Critique](../../references/critique.md): generic wordmark patterns
- [Small sizes](../../references/small-sizes.md) §4: overshoot
- [Geometry notebook](../../references/geometry.md): terminals and compensations
