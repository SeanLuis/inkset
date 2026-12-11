# Geometry and terminals notebook

## 1. Choose a unit that can be rebuilt

Work in drawing units. Define the origin and axes; in SVG, by default, x increases to the right and y downward. Note the ink box and the canvas. If the ink occupies 80 units within a 96-unit canvas and you export at 24 px wide, the symbol appears at 20 px. Use the same scale to measure a horizontal gap. For a slanted channel, measure perpendicular to its edges.

In the [Umbral Sur case](../examples/umbral-sur/manual.md), u equals 4 units. The larger arc has a radius of 10u; the thickness is 2u; the channel between the bands, 2u. A draftsperson can place both outlines with a compass and two verticals. In a hand-drawn wordmark, perhaps only the x-height and the cut of the finials repeat. Document those relationships and leave the curves free.

## 2. Choose the guide family

| Observed structure | Construction | What to check |
| --- | --- | --- |
| Orthogonal stems or pixels | Verticals and horizontals at the points that fix widths and gaps | Visible weight and spacing between stems at actual size |
| Repeated diagonals | A direction v and its normal. Offset the line along the normal to thicken it | Two parallel lines offset only in x can produce an unexpected perpendicular thickness |
| Arcs with a common center | Center C, outer radius R and inner radius R−t | R>t; the radial gap matches the gap between the tangent lines |
| Organic shape or lettering | Baseline, x-height, ascenders, contrast axes and inflection points | Rhythm between letters and continuity of curves; preserve expressive asymmetries |

**Tangency exercise.** For a vertical at x=8 and an outer semicircle centered at (48,48) with radius 40, the left junction is at (8,48). The radius there is horizontal and the tangent vertical. The right junction is at (88,48). Joining to (88,46) with a vertical after the arc creates a backtrack; zooming in reveals the double edge.

**Rounding a vertex.** For two segments meeting at an interior angle θ, a circular fillet of radius r starts on each side at a distance d = r / tan(θ/2) from the vertex. At 90° and r=4, both points are 4 units away. If two fillets on the same edge consume more length than is available, reduce the radius or change the construction. Place the center at the intersection of the inner parallels offset by r.

## 3. Build the curve

- For a circle or arc of known radius, use a primitive or the A command. If the master needs a cubic Bézier, a quarter circle of radius r is approximated with tangent handles of length 0.552285·r. For r=20 the length is approximately 11.046. This is an approximation with four control points per segment.
- In a cubic P0, P1, P2, P3, the initial tangent follows P1−P0 and the final tangent P3−P2. Align the handles on both sides of a smooth join. Alignment guarantees a shared direction when the handles have positive length; an abrupt change in curvature can still produce a shoulder.
- Place nodes at endpoints, inflections or deliberate changes of direction you need to control. Check the curve through its silhouette and its horizontal mirror image. An extra node that barely shifts the outline can introduce a ripple after simplification.
- To merge pieces of the same color, resolve the boolean operations on a copy and zoom in on the intersections. Check that the holes are truly transparent by placing them over a colored background.

## 4. Choose the terminal

| Terminal | How it is built | Common failure and fix |
| --- | --- | --- |
| Flat | The perpendicular cut coincides with the last point of the stroke path (`butt`) | If two segments must meet, compare their expanded outlines to eliminate hairline cracks |
| Extended square | `square` extends the tip by half the stroke width | Subtract that length from the path if the visible end must land on a dimension |
| Round | `round` adds a semicircle of radius t/2 | Measure the length tip to tip; the path dimension ends earlier |
| Oblique | Build a closed outline and cut both edges with the same line | Check that the thin corner survives reduction and cutting |
| Pointed, rounded or bevelled at a vertex | Choose `stroke-linejoin` miter, round or bevel | A miter spike lengthens as the angle closes. Adjust miterlimit and check the join after expanding |

A terminal is the end of an open path. A vertex joins segments; a closed path can have vertices and no stroke terminals at all. A logo built from fills can draw the same silhouette as one built from stroke terminals: the tips simply become part of the perimeter.

## 5. Record an optical compensation

Overlay the geometric and the adjusted version with the same alignment. Describe the feature, original coordinate, delta and reading context. For example: "The top curve sat low next to the flat E; it was raised 0.6 units in copy B. At 32 px both read as aligned." Keep copy A and the test at the stated size. If the adjustment only works at small sizes, define a variant with a tested threshold.

For overshoot, start at 1–3% of the cap or ink height (FontLab gives 6–20 units on a 1000-unit em) and confirm it at use size next to a flat form. Store the value as a model constant, not as a nudged coordinate. Small-size rules, keylines and pixel snapping are in [small sizes](small-sizes.md); crests and emblems with many shapes follow [detailed SVG](detailed-svg.md).
