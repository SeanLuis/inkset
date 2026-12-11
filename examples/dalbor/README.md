# DALBOR

A fictional identity for a company that traces each lot of fruit and vegetables from the plot to the shop. It records the grower, the harvest date, treatments, warehouses, trucks and temperature. Its clients are cooperatives and independent growers; its buyers are European retail buying groups. The brief came in Spanish and was run through Inkset's eight gated stages, with the client approving or rejecting each one.

![DALBOR: lockups, case label, punnet label, app icon, dashboard, pallet label and the symbol's construction](overview.png)

## How the case worked

Each stage ended with a stop and a client decision, recorded in the [project sheet](project-sheet.md). Every file comes from one generator.

| Stage | What was done | Client decision |
| --- | --- | --- |
| 1 · Brief | Five audiences, from a gloved grower in full sun to a certification auditor. The hardest medium is a one-ink direct-thermal label read at 2 m. The obvious answer for the sector is written down first: a leaf with network nodes in a ring | Accepted |
| 2 · Name | About 115 coined names under a phone rule: easy to say in English, German and French, no spelling needed. Checked against `.com` and `.eu` whois, web use, and a TMview search of the first results page. DALBOR passed | Delegated to the agency |
| 3 · Routes | First pass: Counterfoil, two halves keyed by a stepped seam (tamper evidence). Approved, then **rejected at stage 5**: "¿qué significa eso así cuadrado y en zigzag?" All of its files were deleted, and the lesson was written down: if a meaning needs explaining, it fails the 2-second read. Second pass: Furrow, Crate, and Fruit with label | Route 1, Furrow, chosen against the agency's recommendation |
| 4 · Symbol | A variant study showed that vertical rows read as letters ("IIL"). The client accepted that risk and chose variant F | Approved |
| 5 · Wordmark | Atkinson Hyperlegible Next, chosen over Barlow and IBM Plex Sans beside the symbol. One redrawn letter: the L turns like the symbol's last row | Approved |
| 6 · System | Sector map of 8 competitors, a palette by role, contrast and colour-vision checks, negatives as optical variants, clear space and minimum sizes | Approved |
| 7 · Applications | Case and pallet thermal labels, a punnet label with a QR, an app icon set and a dashboard. Text overflow spotted by the client was fixed and re-rendered | Approved |
| 8 · Manual | Pending | — |

## The mark

![Symbol construction: three 2 m rows, 1 m paths, the last row turns on C (9, 5) with R 3 m and r 1 m](symbol/construction.png)

Three rows of a field seen from above. The last row turns and leaves the field: each lot is followed out of its plot. The symbol is 8 modules tall, so at 16, 24 and 32 px the module is 2, 3 and 4 px. Every straight edge lands on a whole pixel, and one master serves all three sizes. The only curves are the two arcs of the turn, both on one centre. [Reduction](symbol/reduction.png) · [Variant study](symbol/variants.png)

The wordmark is Atkinson Hyperlegible Next 700, outlined. Its L turns into its foot with the symbol's ratios: inner radius 0.5 stem, outer 1.5 stem. The tracking is the smallest step that makes the white between letters at least as wide as the thinnest bar, so ink and gaps survive the same thermal bleed. In the horizontal lockup, the name sits on the symbol's ground line and the tail runs into it. [Wordmark](logotype/wordmark.png) · [Lockups](logotype/lockups.png) · [Reduction and thermal simulation](logotype/reduction.png)

## The system

| Role | Colour | Why |
| --- | --- | --- |
| Ink | Furrow `#291C15` | Turned soil, the symbol's subject |
| Paper | Label white `#FFFFFF` | The thermal label stock, not cream |
| Signal | Crate orange `#DA6600` | Hi-vis workwear orange; no competitor on the sector map uses orange |

- **Contrast:** ink on paper 16.5:1, ink on the signal 4.63:1, signal on paper 3.57:1 (graphics only). All pairs stay distinct in the three colour-vision simulations.
- **Negatives:** each symbol edge moves in by 1/16 m, and the word drops to weight 650.
- **Type:** Atkinson Hyperlegible Next and Mono, SIL OFL 1.1, with the font files in [`fonts/`](fonts/).
- **Clear space:** one row of the symbol, 2X ideal and 1X minimum.
- **Minimum sizes:**

| File | Screen | Thermal 203 dpi |
| --- | --- | --- |
| Symbol | 16 px | 3 mm |
| Horizontal lockup | 24 px | 5 mm |
| Stacked lockup | 40 px | 10 mm |

[Colour](system/colour.png) · [Type](system/type.png) · [Clear space and minimums](system/clear-space.png) · [Negatives](system/negative.png) · [`brand.json`](brand.json)

## Applications

| Piece | Sheet |
| --- | --- |
| Case label, 100 × 70 mm, one ink, designed and simulated print | [case-label.png](applications/case-label.png) |
| Pallet label, GS1 logistic label A6 | [pallet-label.png](applications/pallet-label.png) |
| Punnet top label with the consumer QR | [pack.png](applications/pack.png) |
| App icon, Android and maskable layers, favicons | [icons.png](applications/icons.png) · [files](icons/) |
| Buyer and auditor dashboard | [dashboard.png](applications/dashboard.png) |

Sample data throughout. QR codes and barcodes are random placeholders, not scannable codes.

## Not tested yet

- A real 203 dpi print of the labels.
- A scan test with real GS1 data.
- The crate emboss.
- Print colours (CMYK, spot, drawdown).
- Negatives on dark fabric.
- The icon on real devices.
- Professional trademark clearance in classes 9, 35, 39 and 42.

The manual (stage 8) is not written yet.

## Rebuild

```sh
python3 generate.py          # every stage
python3 generate.py 7        # one stage: 3, 4, 5, 6, 7 or readme
```

Python standard library only. Headless Chrome renders the PNG files. The wordmark outlines in [`outlines/`](outlines/) were written once with [`../_tools/outline_text.py`](../_tools/outline_text.py) (fontTools and HarfBuzz), so the generator never reads a font file. Check the masters with:

```sh
python3 ../../plugins/inkset/scripts/check_svg.py masters/*.svg --manifest brand.json --render
```
