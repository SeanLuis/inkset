# KERV

A proposed track-and-field brand. *Kerv* is a coined spelling of *curve*: the bend of the track, where a 400 m race starts. Stage one shows the symbol in one ink with its construction; applications come after the symbol is approved.

![KERV symbol in black beside its construction: three lanes, staggered starts, one finish line](symbol-study.png)

## The idea

The obvious answer for a sports brand is a swoosh, speed lines or a running figure. Two references point elsewhere:

- **adidas** took its stripes from a working part of the shoe, the side reinforcement, and made that part the identity.
- **Nike**'s Swoosh is one silhouette that implies movement without drawing an athlete.

KERV takes a working part of the sport. On a curved track every lane must run the same distance, so outer lanes start further round the bend: the staggered start. The symbol is that rule, drawn exactly. Three lanes leave from staggered starts, run their share of the bend and meet one finish line.

## Construction

All geometry comes from [`generate.py`](generate.py); the sheet's figures are formatted from the same constants.

1. Centre C is the centre of the bend. Lanes are 4 u wide with a 2 u lane line between them; the inner lane's inner radius is 5 u.
2. The inner lane sweeps a half turn (180°) on its centre line (radius 7 u). Every other lane sweeps the same arc length: sweep × centre radius = 1260. That gives 96.9° for lane two (centre radius 13 u) and 66.3° for lane three (centre radius 19 u).
3. Each start is a radial cut. Every lane then runs a common 9 u straight to one vertical finish line.

The master is one path with three closed contours: [`masters/kerv-symbol.svg`](masters/kerv-symbol.svg).

## Checked

`check_svg.py --render` on the master: 0 errors, 0 warnings. At 16 px the narrowest lane line measures 1.06 px and the thinnest ink 2.12 px; at 24 px, 1.59 px and 3.18 px. The proposed minimum is 16 px; a micro version is not needed yet. Physical reproduction is untested.

**Name.** KERV is used by technology companies (video advertising, IT services); no sportswear or athletics brand by that name was found in a web search. A trademark search in classes 25 and 28 has not been done.
