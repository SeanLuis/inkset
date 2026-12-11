# Detailed SVG masters

For crests, ornamented monograms, illustrated emblems and mascots. A simple mark can skip this file; anything with more than eight shapes, interlacing or several tones follows it end to end. The production discipline is adapted from the Anatomy skill (`SKILL.md` workflow, `references/craft.md`, `references/verify.md`), whose subject is isometric figures, not marks. Inkset reverses one of its rules: Anatomy wants more detail as you zoom in, a mark has to *shed* detail gracefully as it shrinks.

The loop: **tier → model → shape inventory → one generator → z-list with real gaps → tone tokens with one-ink collapse → render, crop, check → read the PNGs → one fix batch → stop.**

## 1. Size the job before drawing

| Tier | Shapes | Tones | Typical brief | Budget |
| --- | --- | --- | --- | --- |
| Mark | 1–8 | 1, plus optional accent | Symbol, monogram, wordmark detail | under 1 h of drawing |
| Detailed mark | 10–60 | 2–3 plus accent | Crest, seal, monogram with ornament, badge | 2–4 h |
| Illustrated emblem | 60+ | 3–4 plus accent | Mascot, heraldic achievement, engraved emblem | 6 h or more |

- Write the tier in the project sheet before the first path. Count shapes from the inventory (§3), not from a guess.
- For the emblem tier, give an estimate and offer the detailed-mark version first, listing what the full emblem adds (for example "+ hatched shading on the mantling, + 14 feathers"). Start the full emblem only when the brief confirms it. (Anatomy sizes its jobs the same way: Figure, Hero, Epic.)
- Run `date` at the start of each step. If a step takes twice its share of the budget, stop and report what is slowing it down.
- Every detailed mark ships as a **responsive set** (§9). A crest with no simplified tier is unfinished.

## 2. One model block

All geometry comes from named constants at the top of the generator. Nothing is typed twice.

```python
U = 4                       # 1u in viewBox units; every dimension below is in u
R_OUTER, R_INNER = 30*U, 26*U
STRAND, GAP = 2*U, 1*U      # interlace strand width and the cut around crossings
HAIRLINE = 0.75*U           # thinnest line allowed in the full tier (see §7)
OVERSHOOT = 0.02            # fraction of cap/ink height for round forms (small-sizes.md §4)
PRECISION = 2               # decimals in the master; 0 for pixel-grid icons
```

- Derived values are expressions (`RING = R_OUTER - R_INNER`), never retyped numbers.
- The viewBox is computed from the ink bounding box plus the declared padding. It is never typed by hand.
- Text on sheets and in the manual comes out of the model through a formatter such as `fmt_u(v) -> "7.5u"`. If the sheet says "radius 30u" while the constant says 28, the manual lies. Anatomy calls this "truth first": one pure model that the readout and the caption both read.
- Round every coordinate in one place, at output, to `PRECISION`. `check_svg.py --precision 2` flags any number that escaped.

## 3. Shape inventory before geometry

Write this table in the project sheet before drawing. Each row is one shape or one family of repeated shapes.

| Shape | Job (what it tells the viewer) | Level | z | Tone | Survives to tier | Thinnest part |
| --- | --- | --- | --- | --- | --- | --- |
| Shield outline | Silhouette, reads at 16 px | silhouette | 0 | lo | monogram | 2u |
| Oak leaves (×6) | Place: the oak in the town square | secondary | 3 | mid | simplified | 1u |
| Bark hatching | Texture on the trunk | texture | 5 | collapse→hatch | full | 0.75u |

- Levels, from first cut to last: **silhouette → primary masses → secondary forms → counters → detail → texture.** A shape survives to a smaller tier only if everything above it survives too.
- A shape without a job is cut. "It looked empty" is not a job; empty is often the counter that makes the silhouette read.
- If the inventory has fewer than 10 rows, this is a mark: go back to the [geometry notebook](geometry.md).

## 4. One generator, many views

One function emits the geometry. Every other file places it:

- master (colour), positive, one-color, negative, and each responsive tier;
- construction sheet (guides overlaid on the *same* path), reduction ladder, clear-space sheet, contact sheet, `brand.json`.

Sheets place the master with `<use>` or a `transform` and never redraw it. A construction drawing redrawn by hand drifts from the master within two revisions. The [Umbral Sur generator](../examples/umbral-sur/generate.py) is the minimal example of this pattern.

## 5. Interlace, over-under and overlaps

- Keep an explicit **z-list**: every crossing gets a row `(over, under, crossing id)`. Draw back to front.
- A crossing is real geometry. Cut the under-strand into two pieces that stop `GAP` short of the over-strand's edges. Never fake it with a white or paper-coloured stroke on top: that stroke is invisible on white paper and shows as a light line on kraft, a photo, a coloured ground and the negative file.
- `GAP` must stay at least 1 px at the smallest size where the interlace is used. If it falls below, that tier drops the interlace (§9) instead of fattening the gap everywhere.
- Same-colour shapes that touch are unioned before export (cutters, embroidery and some PDF RIPs see every overlap). `check_svg.py --render` probes overlaps by rendering same-colour shapes at 50% opacity.
- Counters are holes, not paper-coloured patches. In one-color and negative files a white shape is an error (`check_svg.py` C-9).
- Set `fill-rule` explicitly. If a hole appears under `evenodd` and closes under `nonzero`, the hole depends on winding direction: rebuild it as a properly wound subpath.

## 6. Tone tokens and the one-ink collapse

Use 3–4 tonal steps plus **one** accent, each defined once as a token (after Anatomy `craft.md` §4: `lo`, `mid`, `hi` and a single lit accent).

| Token | Role | Colour file | One-ink collapse | Negative (composed) |
| --- | --- | --- | --- | --- |
| `lo` | Silhouette, primary masses | ink | ink | paper |
| `mid` | Secondary forms | ink at a lighter step | hatch, 45°, pitch 3× line width | hatch, pitch widened 10% |
| `hi` | Highlights | lightest step | hole (ground shows) | ink-coloured ground shows |
| `accent` | One focal detail | brand accent | ink, or removed if it was decoration | paper |

- Every tone needs a collapse rule before the colour version is approved. Without one, the one-color file gets improvised at delivery.
- Adjacent steps must separate in greyscale. Render the colour master desaturated in the contact sheet; if two steps merge, they are one step.
- Do not use opacity, gradients or blend modes to make tones in distribution files; they fail in vinyl, embroidery, screen print and many RIPs.
- The dark version is composed, not inverted: check every collapse rule again on the dark ground (IBM draws its reversed 8-bar separately for the same reason; see [manuals](manuals.md)).

## 7. Line work

- **Hairline floor:** at the switch size of each tier (§9), the thinnest line is ≥ 1 px on screen. In units: `min_line_u ≥ ink_width_u / ink_width_px`. For print, take the floor from the printer's or embroiderer's spec. Do not invent print minimums.
- Every engraving line, hatch and inner contour ends on an edge or tapers to a point. A line that stops in mid-air reads as a mistake (Anatomy `craft.md` §2). Deliberate free ends carry `data-free="end"` so the checker skips them.
- Hatching has a declared angle and pitch, and pitch ≥ 2.5× the line width so it does not fill in when reduced.
- Distribution files are filled outlines. Keep stroked line work only in the editable source; expand it and compare at the same size before export.

## 8. Curves

- Circles and arcs use `<circle>` or the `A` command. A Bézier quarter-circle uses handles of 0.5523·r. Never approximate a curve with a polyline.
- Put nodes at extrema (horizontal and vertical tangents) and at inflections. More nodes than that usually means ripples.
- At a smooth node the incoming and outgoing tangents differ by 0°. Between 1° and 8° the checker flags "almost smooth": make it smooth or make it a clear corner.
- Arc radius ≥ half the chord; SVG silently enlarges a radius that is too small and the shape moves.
- More in the [geometry notebook](geometry.md) §3.

## 9. Responsive set

| Tier file | Keeps | Drops | Switch size (from the ladder) |
| --- | --- | --- | --- |
| `…_full` | everything in the inventory | – | ≥ the size where the hairline floor holds |
| `…_simplified` | silhouette, primary, secondary, counters | texture, hatch, fine detail | until the first counter closes |
| `…_monogram` | silhouette plus one carrying feature | everything else | favicon, avatar, 16–32 px |

- The switch sizes come from a reduction ladder (512, 256, 128, 96, 64, 48, 32, 24, 16 px) rendered from the real files, never from intuition. MIT's micro logo is the model ([manuals](manuals.md)).
- Each tier is drawn from the same model with shapes removed or merged. It is not a scaled-down copy of the full tier. Details in [small sizes](small-sizes.md) §7.

## 10. Verification loop

1. Render first: `python3 scripts/check_svg.py out/*.svg --role master --render --sheet out/contact.png --zoom auto --manifest brand.json`. The contact sheet shows sizes × backgrounds; `--zoom auto` writes 8× crops of the tightest gaps and sharpest corners.
2. Open and read **every** PNG. Write the visual critique (see [critique](critique.md)) before reading the checker's text output, so it does not anchor your judgment.
3. Read the checker report. Each line names a failure class and a count.
4. Fix everything in one batch. Run once more to confirm. Then stop. If something still fails, report it rather than starting round three (bounded rounds, after Impeccable).
5. A clean checker run is a floor, not approval. Silencing a check with a stand-in shape counts as a bug.

## 11. You see → fix

| You see | Fix |
| --- | --- |
| A thin light line along every crossing on a dark or kraft ground | White-stroke over-under. Cut real gaps into the under-strand (§5). |
| A counter turns solid at 32 px | The counter is narrower than 1 px there. Open it in the simplified tier, or move that tier's switch size up. |
| The one-color file looks like a blot | Tones collapsed to ink without hatches or holes. Write the collapse table (§6). |
| Hatching turns into a grey smear | Pitch too tight for the size. Increase pitch or drop the hatch from that tier. |
| A "smooth" curve shows a bump at 8× | Handles not colinear, or a jump in curvature. Align handles; even out handle lengths on both sides of the node. |
| A line stops in mid-air | It must end on an edge or taper. Extend it, or mark `data-free="end"` if intended. |
| The sheet says 30u, the master measures 28u | A number was typed. Format sheet text from the model (§2). |
| Shapes darken where they overlap in the 50% probe | Unresolved overlap. Union same-colour shapes. |
| The emblem is muddy at the size it is actually used | Wrong tier for the context. Ship the simplified or monogram tier there. |
| A hole disappears when fill-rule changes | Winding-dependent hole. Rewind the subpath or set `fill-rule` explicitly and rebuild. |
