---
name: refine
description: Reviews terminals, joins, finials, Bézier curves, counters, overshoot and optical corrections, including the reversed optical variant. Decides when a reduction variant is needed.
---

# Refine the outline

**Invoke:** `$inkset:refine` in Codex, `/inkset:refine` in Claude Code, or ask your agent to follow `skills/refine/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

**Input.** The editable master and its grid. Prepare a comparison copy with the same visible box. See the [geometry notebook](../../references/geometry.md).

1. On a copy, mark every open end, vertex, tangent and critical gap. Define a family of terminals (flat, round, bevelled or drawn) according to the gesture of the mark and the process. Note the axis or angle, and the radius where relevant.
2. Inspect at 8× zoom with nodes visible. At a smooth join, adjacent handles point along the same line in opposite directions from the node; anything between 1° and 8° off is a defect, not a style. Trace both sides of the join to catch jumps in curvature. At an intentional corner, make the handles independent. Remove nodes one at a time and compare the profile.
3. Look at reading size. Compare the weight of verticals and diagonals, apertures, and alignment with letter heights. Test a single correction per A/B pair: open an aperture, thin a join, or let a curve overshoot a reference line. Start round overshoot at 1–3% of the reference height and confirm it at use size. Record delta, direction and reason as a model constant.
4. Test positive and reversed on their real grounds. Deliver the reversed file as an optical variant (thinner knockouts, more open counters, blunter inner points where needed), the way IBM draws its reversed 8-bar, and declare the delta in `brand.json` so the checker accepts it. For absorbent inks, embroidery or cutting, ask for a test with the intended material and process.
5. Reduce around the first failure. Find out what disappears first, correct an optical copy, and compare both drawings at the same visible width. Define the usage range by the last legible size and the first observed failure. Record which tests remain outstanding.
6. Bound the work. Critique the render, fix in one batch, confirm once. **The last round may only remove or adjust shapes, never add new ones.** If the instinct is to draw something new, the problem is upstream: go back to the sketch.

**Output.** Refined master, before/after details, declared deltas and a criterion for choosing the micro version if there is one. Hand both geometries over to [SVG production](../svg/SKILL.md).

**Read as you need them.**
- [Geometry notebook](../../references/geometry.md): curves, fillets, terminals, compensations
- [Small sizes](../../references/small-sizes.md): overshoot, reversed deltas, micro protocol
- [Detailed SVG](../../references/detailed-svg.md): curves and line work in many-shape marks
- [Critique](../../references/critique.md): bounded rounds and severity
