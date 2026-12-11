---
name: grid
description: Builds or documents logo grids with modules, axes, shapes, radii, tangents and dimensions from one model. Use it to turn a silhouette into a reproducible drawing.
---

# Build the grid

**Invoke:** `$inkset:grid` in Codex, `/inkset:grid` in Claude Code, or ask your agent to follow `skills/grid/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

**Input.** The chosen silhouette or official file, and the target unit. Read the [geometry notebook](../../references/geometry.md) for constructions and the [worked example](../../examples/umbral-sur/manual.md) to see dimensions on a master.

1. Define the visible box, origin, axis direction and unit. As the module, try the width of a stem, a distance repeated between elements, or an exact fraction of the height. Pick the one that explains the most decisions with the fewest exceptions. For hand-drawn lettering, reference lines and local measurements may be enough.
2. Choose an orthogonal grid if widths and alignments govern; an angular one if an inclination repeats; a radial one if a center controls the arcs. For a combination, name the function of each family of guides. Remove any guide that does not locate a verifiable edge, center, tangent, gap or endpoint.
3. List each piece with its operation, coordinates and dimension. Distinguish intersection, union and subtraction. Define which holes go through to the background and which are openings connected to the outside. For ten or more shapes, write the shape inventory first ([detailed SVG](../../references/detailed-svg.md) §3).
4. Write the model block (unit, constants, derived values, precision), then draw the envelope, the voids, and the joins last. Use the same model to output both the master and the sheet. Sheet text that states a measurement is formatted from the model constants, never typed. On a received asset, keep the outline and overlay only the relationships that were actually measured.
5. Dimension the module, relevant radii, thicknesses, cut angle and minimum gap. Add keys that locate each measurement and explain the optical adjustments. Keep guides, mark and annotations on separate layers.
6. Hide the guides and compare the result with the chosen silhouette at the same size. Check by overlay that the outline on the sheet matches the master. Have someone else rebuild at least one junction from the dimensions, or simulate it in an empty file.

**Output.** Editable model, table of measurements, one-color master and construction sheet. Pass the junction areas on to [refinement](../refine/SKILL.md).

**Read as you need them.**
- [Geometry notebook](../../references/geometry.md): guide families, tangency, fillets, terminals
- [Detailed SVG](../../references/detailed-svg.md): model block and shape inventory
- [Manual rules](../../references/manual-rules.md) §7: what the construction page is for
