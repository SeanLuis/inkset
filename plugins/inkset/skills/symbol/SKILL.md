---
name: symbol
description: Designs and tests a symbol, standalone mark or monogram for an avatar, icon, app icon, sign or seal. Evaluates specificity, silhouette, keylines and counters at actual size, and delivers platform-ready icon files.
---

# Design the symbol

**Invoke:** `$inkset:symbol [brand, use or master]` in Codex, `/inkset:symbol [brand, use or master]` in Claude Code, or ask your agent to follow `skills/symbol/SKILL.md`.

Determine the concept, the smallest medium and the presentation context. If there is already an approved wordmark, use it as a reference for proportions and character. Name the tier (mark, detailed mark, illustrated emblem); for the detailed tiers, follow [detailed SVG](../../references/detailed-svg.md).

1. State what must be distinguishable at a glance and which fact from the brief carries it. Write down the obvious symbol for the sector first, then explore a figurative translation, an abstract one or a monogram that differ from it in structure. Describe the visual operation behind each alternative.
2. Compare silhouettes in black at the same height. Remove details one by one to discover which one carries recognition. Check for resemblance to symbols in the context of use and against the [generic list](../../references/critique.md).
3. Build the outline and its holes. Measure the narrowest channel and mark the centers, axes or tangents that actually explain the figure. Place the symbol on a keyline grid (live area plus padding; circle, square and rectangle keylines) so its optical mass matches neighbouring icons. Keep the grid as a working layer.
4. Test the isolated symbol in its final container. If a 32 px canvas reserves 4 px per side, the ink has 24 px. Observe it at that size, repeat one step below, and record what merges or is lost. Snap axis-aligned edges to whole pixels at 16, 24 and 32 px.
5. Compare positive and reversed and, where relevant, circular crop, one-color and physical fabrication. If a micro version is needed, change only the features that failed and document the switching point.
6. Deliver a clean symbol, a reversed optical variant, a compact or micro variant where appropriate and a reduction sheet. For app and web icons, also export unmasked square layers (Apple 1024 px), Android 108 dp layers with the logo inside 66 dp plus a monochrome layer, and a maskable icon inside the 40% circle; check them with `check_svg.py --role icon`. State when the symbol may be used alone. To pair it with the name, open [combination mark](../combination/SKILL.md).

**Critique.** Distinguish recognizing the figure from knowing which organization it belongs to. Only attribute results to people when that test has actually been carried out. Use the [workshop method](../../references/workshop-method.md) to record evidence and decisions.

**Read as you need them.**
- [Small sizes](../../references/small-sizes.md): keylines, pixel snapping, platform containers
- [Critique](../../references/critique.md): specificity and the generic list
- [Detailed SVG](../../references/detailed-svg.md): crests, emblems, responsive tiers
- [Geometry notebook](../../references/geometry.md): constructions and terminals
