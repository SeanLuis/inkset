# From drawing to SVG file

## An outline open to the background

This fragment draws a thick arch from two arcs and two legs. The path returns to its starting point with Z. The color seen under the arch belongs to the background.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96">
  <title>Arch with a side threshold</title>
  <path fill="#174B45"
        d="M8 88 V48 A40 40 0 0 1 88 48 V72 H80 V48
           A32 32 0 0 0 16 48 V88 Z"/>
</svg>
```

M places the pen; V and H set absolute coordinates. Each A takes the radii, rotation, large-arc flag, sweep flag and end point. The outer arc rises from the left. The inner arc is traced back in the opposite direction. For a full circle, use a circle element or two arcs with different endpoints. [SVG paths](https://www.w3.org/TR/SVG2/paths.html)

## Holes, strokes and canvas

- To punch a 20×20 window into a 40×40 rectangle, use `<path fill-rule="evenodd" d="M0 0H40V40H0Z M10 10H30V30H10Z"/>`. With `nonzero`, a hole depends on the relative direction of its subpaths. Reopen the file after any boolean operation.
- For a line-based mark, set the stroke width, cap and join. A centered 8-unit stroke extends 4 units on each side of the path along straight segments. Check each spike separately. Expand the stroke on a copy when the supplier requires outlines. Compare before and after at the same size.
- Specify `viewBox="minX minY width height"`. If the master includes a reserved area on the canvas, state how much and how to count it. When fitting into a container, use uniform scaling; check the result if the container has a different aspect ratio.
- For icons that inherit color in inline SVG, distribute a variant using `currentColor` and document that integration. An SVG loaded as an external image has its own styling context. For artwork distributed to third parties, an explicit fill ensures it opens in the expected color.

## Accessible use and portability

In HTML, an image that identifies the brand on its own can use `<img src="symbol.svg" alt="Umbral Sur">`. If the same link already shows the name as text, use `alt=""` to avoid repetition. For an informative SVG inserted inline, link a title or description through a unique ID and `aria-labelledby`. Avoid repeating the same ID across instances. On a technical sheet, accompany the figure with the measurements in text.

Keep the master, the self-contained SVG and its derivatives separate. If there are masks, clipping paths, filters or gradients, test in the target viewer. The copy for physical cutting may need resolved joins, closed curves and a single color. An sRGB SVG and an approved printed proof serve different purposes; agree on the output artwork and its color conditions with the supplier.

## Check by rendering

Structure lint is not enough; a file can pass every rule and still close a counter at 16 px. Run the checker with the file's role and render it:

```sh
python3 scripts/check_svg.py out/*.svg --role one-color --precision 2 --manifest brand.json --render --sheet out/contact.png --zoom auto
```

Roles: `master`, `positive`, `negative`, `one-color`, `icon`, `sheet`. Add `--sizes 16,24,32,48` and `--grid 1` for icons, `--json` for a machine-readable report. Open every PNG it writes, critique them first ([critique](critique.md)), fix in one batch, confirm once. For marks with many shapes, tones or interlacing, follow [detailed SVG](detailed-svg.md).
