# Design principles as tests

The laws of visual organisation are useful only when they become a check an agent can run on a mark, a page or a manual and report as pass or fail. Each section states the principle in one line, the test, what failure looks like, and where it shows up in [critique](critique.md). Colour-specific tests are in [colour](colour.md); type-specific ones in [typography](typography.md).

**Sources** (paraphrased): Max Wertheimer, "Laws of organization in perceptual forms" (1923; [English translation](https://psychclassics.yorku.ca/Wertheimer/Forms/forms.htm)); Kurt Koffka, *Principles of Gestalt Psychology* (1935); Wagemans et al., "A century of Gestalt psychology in visual perception" ([Psychological Bulletin, 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3482144/)); Rudolf Arnheim, *Art and Visual Perception* (1954, rev. 1974); Josef Müller-Brockmann, *Grid Systems in Graphic Design* (1981); Josef Albers, *Interaction of Color* (1963); Johannes Itten, *The Art of Color* (1961); Robert Bringhurst, *The Elements of Typographic Style* (1992–2012); Ellen Lupton, [*Thinking with Type*](https://thinkingwithtype.com/); Paul Rand, "Logos, Flags, and Escutcheons" (1991) in *Design, Form, and Chaos* (1993); Adrian Frutiger, *Signs and Symbols* (1989); Jan Tschichold, *The New Typography* (1928); Walter Tracy, *Letters of Credit* (1986); Robin Williams, *The Non-Designer's Design Book* (contrast, repetition, alignment, proximity).

## How to run the tests

Render first (contact sheet, page PNGs), write the visual critique, then go through this list ([critique](critique.md) §1). Use the cheapest physical proxies an agent has: **blur** (Gaussian 4–8 px on a page, 1–2 px on a 48 px mark) for structure, **greyscale** for value, **thumbnail** (page at 120 px wide) for hierarchy, **flip** (mirror horizontally) for balance, **silhouette** (fill every shape in black) for figure–ground. Each failure is reported with severity, location and fix.

## 1. Gestalt grouping

| Principle | One line | Test | Failure |
| --- | --- | --- | --- |
| Figure–ground | The eye separates a shape from its field; ambiguous cases flip | Silhouette fill; view reversed on the dark ground | The counter reads as the figure by accident, or the mark becomes a blob |
| Proximity | Things close together are read as a group | Measure gaps: within a group ≤ ½ the gap between groups | A caption equidistant from two figures; a lockup gap equal to the clear space |
| Similarity | Things that look alike (shape, colour, size, weight) belong together | List elements that share a style; do they share a meaning? | Links and emphasis in the same colour; two unrelated items in the accent |
| Closure | The eye completes incomplete forms | Blur; does the implied shape hold at minimum size? | A gap meant to read as a doorway closes at 16 px, or opens so far the form falls apart |
| Continuity | The eye follows smooth paths over angular ones | Trace the main stroke; does it continue through crossings? | Kinks at joins; an interlace where the "over" strand breaks direction |
| Common fate | Elements that move or point together are grouped | For motion and arrows: same direction = same group | Animated parts of a mark that drift apart in timing |
| Prägnanz | Perception settles on the simplest stable reading | Ask for the first word that names the shape after 2 s | The first reading is a container or a cliché, not the idea |

Grouping is strong evidence, not mathematics: Wagemans et al. review a century of results showing the laws interact and compete. When two pull in opposite directions (similar colour, far apart), the stronger cue wins; test, do not assume.

## 2. Hierarchy

- **One focal point** per page or piece; at most **three levels** of emphasis (primary, secondary, everything else).
- **Test:** thumbnail at 120 px wide and greyscale. Write down the order in which elements are seen. It must match the intended reading order. Repeat after a blur.
- **Failure:** two elements compete for first (size close, both in accent); the logo is the loudest thing on every page of the manual; everything is bold.
- **Fix:** increase the difference on two dimensions at once (size and weight, or size and space), not a little on one.

## 3. Contrast

Contrast is how difference is made visible: **size, weight, value, colour, texture, space, direction**. If two things are different, make them clearly different; if they are the same, make them identical (Williams). A near-miss (16 vs 17 pt, two greys 5% apart) reads as an error.

- **Test:** for each pair of adjacent levels, list the dimensions that differ. Fewer than two, or a ratio below about 1.25 in size, is a fail.
- **Value contrast** is measured ([colour](colour.md) §2, §6): 4.5:1 for text, 3:1 for meaningful non-text.

## 4. Alignment and grids

- **Principle:** every element sits on a line shared with something else; the grid makes the shared lines explicit (Müller-Brockmann). Tschichold's asymmetric typography showed that alignment, not symmetry, creates order.
- **Manual grid:** A4 with 18–20 mm side margins, 12 columns, gutter equal to the leading (about 4–5 mm), a baseline grid equal to the body leading, and fixed zones for rule, figure and caption. Figures span 6, 8 or 12 columns; text 6–8 (45–75 characters, [typography](typography.md) §7).
- **Mark grid:** a unit u from the drawing (band width, stem), all dimensions as multiples of u ([geometry](geometry.md)).
- **Test:** overlay column lines on the page PNG; count distinct left edges. More than 3–4 per page, or edges 1–2 mm apart, is a fail. For a mark, list dimensions not expressible in u (each needs a stated optical reason).

## 5. Proximity and white space

- White space is structure, not leftover. Space between groups ≥ 2 × space within groups; space around the mark ≥ the declared clear space.
- **Test:** measure the gaps in the render. Label each "within" or "between". Flag any within-gap ≥ a between-gap.
- **Failure:** evenly spaced everything (no grouping), or the clear space eaten by a neighbouring element.

## 6. Repetition and consistency

- The same decision is made the same way everywhere: one scale for all construction figures, one caption style, one rule weight, one way of writing measurements (value, unit, edge, file).
- **Test:** inventory the styles in the manual (rule weights, caption sizes, figure scales, colours). Every variant needs a reason. Two caption sizes with no reason is a P2.

## 7. Balance and visual weight

- **Visual weight** rises with size, darkness, saturation (warm saturated hues weigh more), isolation, texture/complexity and position (higher and further from the centre weighs more) (Arnheim).
- **Symmetric balance** is stable and formal; **asymmetric balance** is dynamic and needs a counterweight (a small dark element balances a large light one).
- **Test:** mirror the image; if the mirrored version feels more or less stable, the original leans. On a mark: compute the ink centroid and compare with the geometric centre of the bounding box; report the offset as % of width and say whether it is intended.
- **Co-branding:** match visual weight (ink area × darkness), not height ([manual rules](manual-rules.md)).

## 8. Optical corrections

What is measured equal does not look equal. Each correction is a declared delta in the model, checked at use size ([refine](../skills/refine/SKILL.md), [small sizes](small-sizes.md)).

| Effect | Correction | Starting value |
| --- | --- | --- |
| Round and pointed forms look smaller than flat ones of the same height | Overshoot past baseline and cap height | 1–3% of cap height (6–20 units per 1000 em, FontLab) |
| A circle looks smaller than a square of equal height | Enlarge the circle | Material keylines: circle Ø20 vs square 18 on a 24 grid (≈ 11%) |
| Horizontals look thicker than verticals of equal width | Thin the horizontals | 5–15% thinner (compare the bar of H with its stems in any grotesque) |
| The geometric centre looks low | Place the optical centre above it | 3–5% of the height above centre |
| Light on dark spreads (irradiation) | Thin the reversed strokes | 2–8% of stroke width, by test; IBM's reversed 8-bar logo |
| Acute joins fill in at small sizes | Ink traps, open the crotch | Visible at 8× and at minimum size |
| Thin parts vanish before thick parts on reduction | Micro variant with heavier hairlines | Switch size proven by the ladder |

## 9. Scale, proportion and the golden ratio

- Proportion systems (modular scales, √2 paper, the unit u) are useful because they **reduce arbitrary decisions**, not because a ratio is beautiful in itself.
- **The golden ratio is a myth-prone tool.** Many published "golden" constructions of famous logos are drawn after the fact over a finished mark; most measured claims about Parthenons and faces do not hold (George Markowsky, "Misconceptions about the golden ratio", *College Mathematics Journal*, 1992). Use 1.618 as one candidate ratio if it helps; never cite it as a justification. If a manual shows golden circles, say whether they generated the drawing or were fitted afterwards.
- **Test:** every proportion in the construction sheet has a source: a unit, a measured feature, or an optical correction.

## 10. Rhythm

- Repetition with controlled variation: regular (equal intervals), alternating, progressive (growing steps, e.g. a type scale or reduction ladder).
- **Test:** in a page sequence of the manual, do chapter openers, figure pages and tables recur in a pattern? In a lockup, are the intervals between letters, symbol and name in a readable rhythm (no single gap twice the others without a reason)?

## 11. Simplicity, reduction and memorability (marks)

Paul Rand judged a mark by its distinctiveness, visibility, usability, memorability, universality, durability and timelessness, and insisted that a logo identifies rather than explains. Frutiger traced how signs reduce to their essentials. As tests:

| Quality | Test | Pass |
| --- | --- | --- |
| Distinctive | Specificity verdict beside three sector marks ([critique](critique.md) §2) | It does not slot in unnoticed |
| Simple | Count shapes and distinct stroke widths; describe it in one sentence | ≤ 8 shapes for a mark tier; one sentence a stranger could draw from |
| Memorable | Show it for 10 s, hide it, redraw from memory (another agent or person) | The carrying feature survives in the redraw |
| Scalable | Reduction ladder down to the declared minimum and below ([small sizes](small-sizes.md)) | Feature survives at the minimum; the next size down fails as predicted |
| Reproducible | One-colour, negative, embroidery/stamp proxy (blur + threshold) | Same identity in every variant |
| Timeless-ish | Remove trend markers (gradient, glow, current default fonts) | Still the same mark without them |

## 12. Legibility vs readability

- **Legibility** is whether characters and shapes can be told apart (a property of the letterform and the mark): disambiguation strings, minimum sizes, aperture.
- **Readability** is whether a text can be read comfortably for its length (a property of the setting): measure, leading, size, contrast, hierarchy (Tracy).
- A legible face can be set unreadably (8 pt on a 180-character measure); a readable layout cannot rescue an illegible face at 10 px. Test both, separately.

## 13. From principle to critique entry

| Principle | Check in critique | Typical severity |
| --- | --- | --- |
| Figure–ground, closure | Silhouette and blur at minimum size | P0 if the carrying feature is lost at the committed minimum |
| Prägnanz, simplicity | 2-second read; one-sentence description | P0 if the first read is the sector cliché |
| Hierarchy | Thumbnail order matches reading order | P1 when the reader's first action (choose a file) is not first |
| Contrast | Adjacent levels differ in ≥ 2 dimensions; text ≥ 4.5:1 | P1 for text below threshold; P2 for near-miss levels |
| Alignment | ≤ 3–4 left edges per page; all on the grid | P2 |
| Proximity | Within-gap < ½ between-gap | P2; P1 if a caption attaches to the wrong figure |
| Repetition | One style per decision | P2 |
| Balance | Mirror test; centroid offset declared | P2; P1 in co-branding when weights differ visibly |
| Optical corrections | Deltas declared and visible at use size | P2; P1 for a reversed file that looks bold |
| Proportion | Every ratio has a source | P3; P2 for golden-ratio claims fitted after the fact |
| Legibility / readability | Disambiguation string; measure 45–75 | P1 for codes and signage; P2 elsewhere |
| Colour interaction | Swatch approved on every ground | P1 when a role fails on an approved ground |
