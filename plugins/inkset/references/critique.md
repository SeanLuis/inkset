# Critique: how to judge a mark before anyone else does

Generic output is the failure Inkset exists to prevent. A mark that is clean, balanced and correctly exported can still be worthless if it could belong to anyone. This protocol puts that question first and keeps the mechanical checks from drowning it out. It adapts Impeccable's critique method (`reference/critique.md`: unanchored design review before the detector, a specificity verdict first, P0–P3 severity, bounded rounds) and the AI-default clusters listed in the frontend-design skill.

## 1. The protocol

1. **Render first.** Produce the contact sheet (`check_svg.py --render --sheet`) or the comparison sheet. Critique pixels, not source code.
2. **Write the visual critique before reading any checker output.** Detector output anchors judgment: once you have read "0 errors" you will see a finished mark. Write sections 2–5 below and the principle checks in §9, save them, then run or read `check_svg.py` (or `check_pdf.py` for a manual).
3. **Synthesise.** Merge both into one list. Say what each caught that the other missed (the checker finds a closed counter at 16 px; only the eye finds that the mark looks like a bank's).
4. **Fix in one batch, confirm once, stop.** At most one fix round plus one confirmation round per critique. If a P0 survives, report it and ask; do not loop.
5. **Record accepted findings** in the project sheet with a reason ("asymmetric padding: declared, the arch leans right on purpose"). An accepted finding is not raised again.

Match the stage. In exploration, critique the idea and its structure; do not polish nodes. At final, critique execution and reproduction; do not reopen the concept unless it fails the specificity test.

## 2. Specificity verdict (always first)

Answer in one sentence each:

- **Could this mark belong to another client in the same sector?** Put it next to three real marks from the sector at the same height. If it slots in unnoticed, it fails. A hexagon for a software firm, a leaf for an organic grocer and a tooth for a dentist all fail.
- **What in this mark comes from this brief and nowhere else?** Name the feature and the fact from the brief it carries (the archive's threshold, the founder's river, the street grid of the neighbourhood). "Modern and clean" is not a fact.
- **Would the client recognise their own mark among ten?** If the answer needs the name next to it, the symbol is not doing the work yet.

A mark that fails specificity is P0 regardless of execution.

## 3. The 2-second read

Show the mark for 2 seconds at its main use size (not at 512 px). Write down what you saw first, then what you saw second. If the first read is the container (circle, square, shield) rather than the idea, the container is too strong. If the first read is "a logo" with no content, the idea has no carrying feature.

## 4. Strengths and issues

- **2–3 strengths**, specific enough to keep through revisions ("the 2u channel is the threshold; keep it").
- **3–5 issues**, each with severity, location, size at which it shows, and a proposed fix.

| Severity | Meaning | Examples |
| --- | --- | --- |
| P0 | Blocks delivery | Fails specificity; name misspelt; counter closes at the committed minimum; fake white counters in the one-color file |
| P1 | Must fix before final | Reversed file looks bold; generic-default palette not earned by the brief; lockup gap inconsistent across files |
| P2 | Should fix | Almost-smooth node visible at 8×; asymmetric padding undeclared; overshoot not confirmed at use size |
| P3 | Polish | Excess decimals; editor metadata; id prefixes |

Scores are honest. A first route rarely deserves better than "promising with two P1s".

## 5. The generic-mark list

Each item is a **default**, not a ban: the brief's own words can earn it. Reaching for one when nothing in the brief asked for it means nobody decided.

| Default | Why it is generic |
| --- | --- |
| An initial inside a circle or rounded square | The container does the work; any name fits inside |
| Abstract swoosh, orbit or ring around the mark | Signals "dynamic" or "global" for any sector |
| Gradient-mesh "spark", star or sparkle | The current shorthand for AI and tech products |
| Hexagon, cube or connected nodes for anything technical | Sector cliché |
| Leaf for green, lightbulb for ideas, three ascending bars for growth, speech bubble for communication | The literal noun of the sector |
| A heart, hands or a house drawn with a single line for care, community or property | Same |
| Wordmark in a default geometric sans with wide tracking and no structural change | The typeface does the work; nothing belongs to the client |
| **Cream ground near #F4F1EA, high-contrast serif display, terracotta or clay accent near #D97757** | The most common AI "editorial" palette. The frontend-design skill names it as the first cluster of AI-generated design |
| Near-black ground with one acid-green or vermilion accent | Second most common AI palette |
| Monoline outline icon set as the mark | Reads as UI, not identity |

## 6. Write the obvious answer first

Before sketching, write down in one line the mark most people would make for this brief ("a book with a door for an archive"). Then:

- every route must differ from it **in structure**: a different operation, silhouette or idea, not a different finish;
- palette, weight, corner radius and tracking changes are finish. A route that differs only in finish is the obvious answer;
- keep the obvious answer on the comparison sheet as the control. If a route is not clearly more specific than the control, drop it.

## 7. Why these rules exist

Rules with reasons get followed. Add the origin to any rule you introduce.

- **Specificity first.** Inkset's users reported monotonous, generic marks that looked interchangeable between briefs. Execution checks passed; the work still failed.
- **Cream + serif + terracotta flagged.** The plugin's own flagship example shipped with paper `#F7F3E9`, accent `#A24429` and a Georgia display, which is the AI cluster above. Any brief that uses those choices now has to justify them in the manual.
- **No white strokes for over-under.** A white stroke is invisible on white and shows as a light line on kraft, photos, coloured grounds and the negative file (see [detailed SVG](detailed-svg.md) §5).
- **Critique before checker.** A tool that reports zero errors makes a reviewer see a finished job. Impeccable runs the design review and the detector separately for this reason.
- **Bounded rounds.** Open-ended loops turn refinement into decoration. canvas-design's last pass refines and does not add; Inkset's last round may only remove or adjust shapes.
- **Render at use size.** A 512 px preview hides every failure that matters at 16–48 px ([small sizes](small-sizes.md)).

## 8. Critique output template

```
Stage: exploration | build | final
Specificity: pass/fail. [feature] carries [brief fact]. Closest sector look-alike: [name].
2-second read: first [..], second [..].
Strengths: 1. .. 2. ..
Issues: [P0–P3] [where] [size] [fix]
Principles (§9): [test → pass/fail] for figure–ground, hierarchy, contrast, alignment, proximity, balance, optics, colour on every ground.
Checker (read after the above): [classes and counts]. Caught only by checker: [..]. Caught only by eye: [..].
Next: one fix batch; confirm once.
```

## 9. Principles as checks

The laws of visual organisation become findings only when each is a test with a pass condition. Run them on the rendered mark, the contact sheet and the manual's page PNGs; the full list with sources is in [design principles](design-principles.md), colour tests in [colour](colour.md), type tests in [typography](typography.md).

| Principle | Test on the render | Fails when | Usual severity |
| --- | --- | --- | --- |
| Figure–ground, closure | Silhouette fill; blur at the committed minimum | The carrying feature (gap, counter, step) closes or the mark becomes a blob | P0 at the committed minimum |
| Prägnanz, simplicity | 2-second read; describe it in one sentence; redraw from memory after 10 s | First read is the container or the sector cliché; the redraw loses the feature | P0–P1 |
| Hierarchy | Page thumbnail at 120 px in greyscale; list what is seen first, second, third | Order differs from the reader's task (the file selector is not first) | P1 |
| Contrast | Adjacent levels differ in ≥ 2 of size, weight, value, colour, space; text ≥ 4.5:1 | Near-miss sizes or greys; text below threshold | P1 text, P2 levels |
| Alignment, grid | Overlay the columns; count left edges per page | More than 3–4 edges, or edges 1–2 mm apart | P2 |
| Proximity | Label gaps within/between groups | A within-gap ≥ a between-gap; a caption nearer the wrong figure | P2, P1 if it misleads |
| Repetition | Inventory rule weights, caption styles, figure scales | Variants without a reason | P2 |
| Balance | Mirror the image; ink centroid vs box centre | Undeclared lean; co-brand weights visibly unequal | P2, P1 in co-branding |
| Optical corrections | Compare at use size: overshoot, circle vs square, reversed stroke, optical centre | Round forms look small, reversed file looks bold, mark sits low | P2, P1 for the reversed file |
| Colour interaction | Each role on white, paper, brand colour, mid-grey, dark, photo; greyscale; protan/deutan/tritan simulation | A role fails on an approved ground, or two roles merge in greyscale or simulation without a second code | P1 |
| Legibility vs readability | `Il1| O0o rn m` string at minimum size; measure 45–75 characters | Ambiguous codes or room numbers; 100+ character lines in the manual | P1 for codes and signage, P2 elsewhere |
| Proportion | Each construction ratio has a source (unit, feature, correction) | Golden-ratio overlays fitted after the fact presented as method | P2–P3 |
