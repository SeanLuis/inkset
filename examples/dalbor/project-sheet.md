# Project sheet · DALBOR · v1.0 (stage 7, applications)

Folder renamed to `examples/dalbor/` after the name choice. The client brief was received in Spanish on 2026-12-11. Several lines arrived garbled; the reconstruction below is a proposal awaiting confirmation.

| Item | Value |
| --- | --- |
| Official name, spelling and languages | Not chosen yet. Coined or abstract, 1–2 syllables, easy to say in English, German and French, spellable by phone without letter-by-letter dictation. Not Spanish, not descriptive (no agro, farm, track, trace, field…). |
| Audience, task and situation | (1) Grower logging a harvest on a tablet, full sun, often gloved. (2) Warehouse lead printing case and pallet labels. (3) Central-buying auditor at a desktop. (4) Consumer scanning a pack code for a few seconds on a phone. (5) Certification auditor who must trust the data was not altered. |
| Most demanding use | Direct-thermal label, one ink (black on paper), possibly badly printed, read at 2 m in a warehouse, dirty or wet. Second: beside a GS1 QR on a small consumer pack. Third: 16 px favicon. |
| Material received | Text brief only. No existing name, mark, colour or typeface. |
| Scope and destination | Name, symbol, wordmark, visual system, applications (thermal case/pallet label, QR pack, app icon, dashboard screen) and a tested PDF manual, in 8 gated stages. Output: `examples/agri-traceability/` (to be renamed). |
| Success criterion | See "Tests" below. Owner of approvals: the client. Nothing here is approved yet. |
| Tier | Mark (1–8 shapes). Combination mark: symbol and wordmark drawn as separate masters, because the app icon and favicon need the symbol alone and the labels need the name. Estimate: n.a. for this tier. Fallback: n.a. |
| Typeface source (wordmark) | Atkinson Hyperlegible Next 2.001, wght 700 (Braille Institute, SIL OFL 1.1, Google Fonts `AtkinsonHyperlegibleNext[wght].ttf`), HarfBuzz kern, outlines in `outlines/dalbor_atkinson-next-700.json`. One glyph redrawn (L). |

## Brief lines received garbled, reconstructed

| As received | Proposed reading |
| --- | --- |
| "Tiene que funcionar a una tintesencial." | Must work in one ink; [colour is not essential / nothing essential depends on colour]. |
| "La versión principal no puede or es un apoyo." | The main version cannot depend on colour; colour is support. |
| "nada que den símbolo cultural local" | Nothing that depends on a local cultural symbol. |
| "Antes de dta obvia para este encargo y asegúrate…" | Before drawing, write the obvious answer for this brief and make sure proposals move away from it in structure, not only finish. |
| "Para y espera mi aprobación al f" | Stop and wait for approval at the end of each stage. |
| Stage 3 "tres direcciones dructura" | Three directions different in structure, compared in black at the same height, with a recommendation. |
| Stage 4 "en negrrucción completa y medidasgeneradas desde el modelo" | In black, with full construction and measurements generated from the model, plus the 16/24/32 px reduction test. No applications yet. |
| Stage 6 "color con contra licencia libre" | Colour with checked contrast, typography with a free licence, clear space and minimum sizes. |
| Stage 7 "etiqueta té palé" | Thermal label for case and pallet. |
| Stage 8 "us entrega de archivos" | Tested PDF manual [content lost] and file delivery. |
| "Inuedan pendientes (impresióntérmica real, relieve en caja)" | State which tests remain pending (real thermal print, crate embossing) and do not claim them as done. |

## Research notes (consulted 2026-12-11)

| Source | Finding | Design consequence (inference, flagged) |
| --- | --- | --- |
| GS1 UK, *QR codes powered by GS1, design guidelines* — [link](https://www.gs1uk.org/standards-services/get-market-ready/qr-codes-powered-by-gs1/design-guidelines) | Quiet zone of 4 modules (X) on all sides; the "GS1" text sits outside it, above the top-left corner. | Our mark must sit outside the 4X quiet zone and must not take the "small label above the corner" slot, or it reads as part of the code. |
| GS1, *2D barcode creation and printing playbook* — [link](https://ref.gs1.org/sme-guidance/2d-barcode-creation-and-printing-playbook/) · GS1 *2D colour guide* (2025) — [link](https://ref.gs1.org/docs/2025/GS1-2D-colour-guide-i10-f-25-02-10) | Module geometry is fixed; colour rules for 2D symbols. | No square-module, pixel-grid or finder-pattern structure in our symbol: on a pack it would read as a fourth finder square or a second code. To be read in full before stage 7. |
| GLOBALG.A.P., *Trademarks policy FAQ* (2023) — [link](https://documents.globalgap.org/documents/230531_GG_Trademarks_Policy_FAQ_en.pdf) · *What is the GGN label* — [link](https://www.globalgap.org/news-and-press/what-is-ggn-label) | GLOBALG.A.P. logos never go on consumer packaging; consumer-facing claims use the separately licensed GGN label with a 13-digit farm number. | On pack, we sit beside a licensed certification label. Our mark must not look like a seal (round badge, check mark, ring of text, number field) or it implies a certification we do not grant. |
| Zebra ZD411d, *General media and print specifications* — [link](https://docs.zebra.com/us/en/printers/desktop/zd411d-direct-thermal-link-os-printer/types-of-thermal-media/general-media-and-print-specifications.html) · Zebra ZT510 print specs — [link](https://docs.zebra.com/us/en/printers/industrial/zt510-industrial-printer-user-guide/c-zt510-ug-specifications/r-zt510-ug-printing-specifications.html) | 203 dpi dot pitch 0.125 mm; direct-thermal media fades with heat and sunlight. | Inference: thinnest ink and narrowest gap ≥ 3 dots (≈0.4 mm) at the label size, so one missing or smeared dot row cannot close a gap. To be confirmed on a real printer. |
| Uline, *More information on barcode printers* — [link](https://www.uline.ca/barcode_more.htm) · Barcode Factory, *203, 300 or 600 dpi* — [link](https://barcodefactory.com/solutions/thermal-printers/203,300,600dpi-label-printer) | Direct thermal is "temporary, less crisp", scratches and yellows; thin strokes fill in when reversed. | No reversed (white-on-black) mark on thermal labels. Positive only, solid shapes. |
| IFCO asset information sheet (via Central Texas Food Bank) — [link](https://centraltexasfoodbank.org/media/809/download) · US patent 8418914 — [link](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8418914) | Pooled crates carry the pool owner's embossed logo; laser marking on plastic varies with resin and colour and marks only the surface. | Pooled crates (IFCO, Euro Pool) likely cannot carry our mark; owned crates can. The relief version must survive as silhouette only, with no fine counters. Physical test pending. |
| FreshPlaza, *Making fresh produce data travel with the product* — [link](https://www.freshplaza.com/europe/article/9877043/making-fresh-produce-data-travel-with-the-product-from-harvest-to-retail/) · FreshPlaza, Growers United / JEM-id — [link](https://www.freshplaza.com/europe/article/9335739/new-project-gives-dutch-coop-optimum-traceability/) · Aptean fresh produce — [link](https://www.aptean.com/en-GB/industries/food-and-beverage/fresh-produce-and-farming) · GS1 *Traceability for fresh fruits and vegetables* — [link](https://ref.gs1.org/guidelines/fruit-veg/1.2.0/) | Category is crowded with ERP and track-and-trace vendors; the shared unit of the domain is the lot/batch passing between custodians (grower → packhouse → transport → retail). | Visual look-alikes to collect at the same height in stage 3 (not yet compared). |

## Against the generic

| Check | Answer |
| --- | --- |
| Obvious answer for this sector, written before sketching | A leaf or sprout whose veins become connected nodes or a route line, often in a circle, shield or rounded square, sometimes with a check mark or location pin; set in a geometric sans with "-trace"/"-chain" in the name, green or blue. Blockchain variant: hexagon, cube or chain link. |
| How each route must differ | In structure (operation, silhouette or idea), not finish. Also must not be a square module grid (reads as QR) or a round badge (reads as a certification seal). |
| Brief fact the chosen mark carries | First pass (tamper evidence, stepped seam) rejected. Second pass: pending the client's choice |
| Brief facts a mark could carry (candidates, stage 1) | The lot as an unbroken unit across hand-overs; the hand-over itself; the continuous temperature record; evidence that cannot be altered afterwards; one record per lot from plot to shelf. |
| Generic-pattern check (critique §5) | Control: leaf + nodes + ring (three defaults). A: none present. B: none on the list, but first read is the letter N. C: default geometric sans letters with no structural change (listed default) |
| Closest look-alike in the sector | Not yet compared against real competitor marks at the same height: pending for stage 4. Look-alikes noticed: A ~ pixel glyph / QR fragment; B ~ letter N; C ~ "db" (database, decibel, DB rail) |

## Tests (defined before drawing)

| # | Medium and background | Size or distance | Feature that must survive |
| --- | --- | --- | --- |
| T1 | Simulated 203 dpi direct thermal, black on white, one dot row dropped and 1-dot bleed, smudge | Mark at the label's committed height, viewed as at 2 m | Silhouette and its carrying feature are identifiable; no gap closes. Real print pending. |
| T2 | Consumer pack, beside a GS1 QR and a GGN-style label | Mark at the same height as the QR's quiet-zone side, ~10–12 mm | Nobody reads the mark as part of the code or as a certification seal. |
| T3 | Screen | 16, 24, 32 px; light and dark; app icon in platform masks | Carrying feature still distinct at 16 px; one-colour themed icon works. |
| T4 | Name, phone | Said once in EN, DE, FR | Listener writes it correctly without a spelling. To be run with real speakers; until then reasoned per letter. |

## Decisions and status

| Stage | Decision and reason | Evidence or file | Status |
| --- | --- | --- | --- |
| 1 Brief | Tier: mark; typology: combination mark. Garbled lines read as proposed above | This sheet | Accepted by client 2026-12-11 ("ok continúa"); open questions unanswered, defaults used |
| 2 Name | DALBOR | "Stage 2 — name" below | Client delegated the choice ("usa cualquiera", 2026-12-11); DALBOR taken on the agency recommendation. Legal clearance pending |
| 3 Routes | First pass: route A, Counterfoil | deleted | Approved 2026-12-11 ("Sí"), later rejected by the client; deleted |
| 3 Routes, second pass | Route 1, Furrow | `routes/routes-sheet.png` | Chosen by client 2026-12-11 ("me voy por la 1") against the agency's recommendation (route 3); risk of a letter reading accepted |
| 4 Symbol | Route A symbol | deleted | Rejected 2026-12-11 |
| 4 Symbol, second pass | Variant F: 3 rows of 2 m, 1 m paths, the last row turns out (R 3 m, r 1 m) | `masters/dalbor-symbol.svg`, `symbol/construction.png`, `symbol/reduction.png` | Approved by client 2026-12-11 ("si continua") |
| 5 Wordmark and lockups | Barlow SemiBold lockups for route A | deleted | Rejected with route A |
| 5 Wordmark and lockups, second pass | Atkinson Hyperlegible Next 700, L turned like the symbol's row, +45 u; horizontal (caps 4 m on the symbol's baseline, gap 3 m) and stacked (caps 3 m, gap 2 m) | `masters/dalbor-wordmark.svg`, `masters/dalbor-lockup-*.svg`, `logotype/*.png` | Approved by client 2026-12-11 ("si dale") |
| 6 System | Furrow ink, Label white paper, Crate orange signal; negatives as optical variants; Atkinson Hyperlegible Next and Mono; clear space X = one row, ideal 2X, min 1X; minimums per file | `system/*.png`, `brand.json`, `masters/*-negative.svg`, `masters/*-furrow.svg` | Approved by client 2026-12-11 ("continua") |
| 7 Applications | Case label, pallet label, punnet label with QR, app icon set and favicons, dashboard | `applications/*.png`, `icons/` | Approved by client 2026-12-11 ("ya ahora si, perfecto") |

## Stage 2 — name (2026-12-11)

Defaults used because the stage-1 questions were not answered: .eu as primary domain (.com not required), registers searched through TMview (EUIPO, national EU offices, UKIPO and others), classes of interest 9 (software), 42 (SaaS), 35 and 39, plus food classes 29–33 for confusion with produce brands.

### Phone rule (T4, reasoned, not yet tested with speakers)

Only letters that are pronounced and spelled the same way by English, German and French listeners: B D L M N P R T, A and O, E in a closed syllable. Excluded: C/K/Q (spelling ambiguity in English), G before e/i, J, V, W, Z, H, TH, CH, U, final -e, nasal -an/-en/-on endings (French spelling ambiguity), double letters.

### Funnel

| Step | What was done | Result |
| --- | --- | --- |
| 1 | ≈115 coined names generated under the phone rule; meaning check in EN, DE, FR, ES, IT, NL, Nordic and Slavic languages from knowledge | Dropped e.g. MELTA (melt, a cold-chain failure), PALTA (Spanish avocado), MARBO and DARBO (food brands), PELTOR-like BELTOR (3M ear defenders), TARDEL (French *tard*, late) |
| 2 | `.com` lookup at whois.verisign-grs.com; `.eu` lookup at whois.eu | Every candidate's .com is registered (owner and price unknown). About 30 had a free .eu |
| 3 | Web search for exact-name use in food, agriculture, software | DELBA: food manufacturer (45 products on fddb.info). TRADO: 2022 Dubai supply-chain platform. AMBO: Romanian software house, Indian listed food company |
| 4 | TMview "contains" search, first results page, exact and near names | LONTA: EUIPO 018873266, cl. 35/36, registered. TOLBA: EUIPO, cl. 35/42, registered 2026. OLBAR: Spain OEPM, cl. 30/32/33/43, registered 2024. DORBA: Spain cl. 33. DORLAN: crowded in food classes outside the EU, DE cl. 5 |

### Shortlist

| Name | Say it | Character and reasoning | .eu | Web use found | TMview (live marks with the exact name) | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| **DALBOR** (recommended) | DAL-bor, stress on first syllable in EN/DE; French stresses the last, spelling unchanged | Sounds like a maker's or place name, the way the machinery brands farmers trust are surnames (Fendt, Claas, Lely). Nordic *dal* = valley, Slavic *bor* = pine wood: land words, not sector words. Two closed syllables, hard D and B: firm on a bad phone line. Lowercase has three ascenders (d, l, b) and the mirror pair d/b: a strong word shape at 2 m | free | none | Korea, filed 2025, cl. 35 (outside target markets) | Low. Rare Polish surname; close to the Slavic given name Dalibor |
| **PELDA** | PEL-da | Lighter, open final vowel: friendlier for the consumer reading it beside a QR, and short under an app icon. Hungarian *példa* means "example" (benign) | free | none | UK cl. 7 (machines, 2025); US cl. 9 (2017); Romania cl. 3; EU cl. 9/11 expired | Medium if the company ever enters the US; low in the EU |
| **TAMLO** | TAM-lo | Neutral, round, easy for all three languages to say | free | none | US and Canada cl. 9/16/41 (2011); EU none live | Medium: French listeners may spell the final -o as -ot or -eau; US/CA cl. 9 |

### What this check is not

Not a legal clearance. TMview was read on its first results page with a "contains" search; phonetic and visual similarity searches, company registers (Companies House, Handelsregister, Infogreffe), app stores and social handles were not checked. No trade-mark filing was made or assumed. The phone test with real speakers is pending.

Sources: [TMview](https://www.tmdn.org/tmview/) · whois.verisign-grs.com · whois.eu · [fddb.info, Delba](https://fddb.info/db/de/hersteller/delba/index.html) · [Zoftwarehub, TRADO](https://zoftwarehub.com/products/trado/overview) · [Ambo Agritec](https://www.thecompanycheck.com/company/b/ambo-agritec/oba8h79w64s9ppdjw) · [Ambo software](https://backuplive.ambo.ro/?p=1562)

## Stages 3–5, first pass — rejected and deleted (2026-12-11)

Route A (Counterfoil: a block split by a stepped seam into two offset halves) was carried through symbol (stage 4) and wordmark and lockups (stage 5). The client then rejected it: "el logotipo nunca me convenció, está raro, ¿qué significa eso así cuadrado y en zigzag?". Reading: the meaning (tamper evidence) did not come through without explanation, and the square, stepped drawing read as odd. That fails the 2-second read, so the work goes back to concept (stage 3). At the client's request ("si falla, borra eso") the route sheet, masters, construction, reduction, wordmark and lockup files were deleted.

Lessons carried into the new routes:
- The first read must carry the meaning without a caption; abstract metaphors (tally stick, counterfoil) need explaining and fail.
- Avoid a pixel or zigzag look: the client reads it as strange, not technical.
- Treat "Sí" to a route as a go-ahead to draw, and confirm the reading with the client before building the system on it.

## Stage 3, second pass — routes (2026-12-11)

Procedure: `plugins/inkset/skills/sketch/SKILL.md` and `references/critique.md`. The plugin's slash commands did not load in this session, so the SKILL.md files were followed directly, as `AGENTS.md` describes. Files: `generate.py`, `routes/route-1-furrow.svg`, `routes/route-2-crate.svg`, `routes/route-3-fruit.svg`, `routes/routes-sheet.svg|png`. The control is still the obvious answer: a leaf with nodes in a ring.

Visual critique, written before reading the checker:

| Row | 1 · Furrow | 2 · Crate | 3 · Fruit with label |
| --- | --- | --- | --- |
| Brief fact | Each lot followed out of its plot | The lot (the crate) is the unit, and the brand is embossed on it | The record travels on the produce to the shelf (the fruit sticker the consumer sees) |
| 2-second read | The letters "llL". The field is not read | A box with a handle; also a form, list or server icon | An apple; second read, a white spot (sticker or highlight) |
| Specificity | Fails: it reads as letters, not a field | Weak: the outline is a rounded rectangle, a container | Mixed: fruit is the sector's own noun, and an apple silhouette recalls Apple Inc.; the sticker is the specific part |
| Beside QR and seal | Distinct | A black square beside the QR's square finders: risk of confusion | Distinct: round but not a ring, so it does not read as a seal |
| Thermal simulation | Survives | Survives; vents stay open | Survives; the sticker stays open |
| Checker 16 px (read after) | Thinnest ink 2.63 px, gap 2.00 px | Ink and gap 2.00 px, 3/3 counters open | Thinnest ink 1.33 px (stalk), sticker open |
| Verdict | Drop (P0: fails the read) | Keep as an option; the container is a P1 to solve | Strongest read; Apple look-alike is a P1 to check and fix |

**Recommendation (proposal):** route 3, if the client wants a mark that reads at once and feels like the field. Before building it: move away from the apple silhouette (a less generic fruit outline, or no stalk), and make the sticker unmistakable (its typical oval, set at an angle). Route 2 is the alternative if the client prefers the warehouse and crate world.

Checker (`--role one-color --sizes 16,24,32 --render`): 0 errors. Warnings: generic title id (all three), and winding-dependent holes on routes 2 and 3 (to clean up in the master).

## Stage 4, second pass — route 1 variant study (2026-12-11)

Client chose route 1, Furrow ("me voy por la 1"), after the agency flagged that its sketch read as letters. Following `skills/symbol/SKILL.md` step 2, the same invariant (field rows; the last row leaves the field) was drawn in six versions on an 8-module height. File: `symbol/variants.svg|png`, generated by `generate.py`.

| Variant | 2-second read (agency, not a user test) |
| --- | --- |
| Sketch, 3 round rows | "llL", letters |
| B, 4 rows of 1 m, flat ends | "IIIL"; at 16 px also a barcode |
| F, 3 rows of 2 m, gap 1 m, flat ends | "IIL", letters; the most solid mass at 16 px |
| G, as F with round ends | "IIL", letters |
| H, horizontal rows cut by a slanted plot edge | No longer letters; reads as a stepped pyramid or hill with a base line |
| I, as H with the plot as a parallelogram | A pyramid or hat |

Finding: with vertical rows, the turn of the last row draws an L and the rows become letters. Horizontal rows remove the letter reading but bring in pyramid or hill readings. No variant reads as "field" at once. Per `critique.md` §1 (bounded rounds), this P0 is reported to the client instead of looping.

**Client choice: F** ("me voy por F3, continúa"), read as variant F with its 3 rows. The client accepts the abstract, letter-like reading: the mark is learnt through use, not understood as a field at first sight.

## Stage 4, second pass — symbol F (2026-12-11)

Procedure: `skills/grid/SKILL.md`, `skills/symbol/SKILL.md`, `references/small-sizes.md`.

**Grid.** The ink is 8 modules tall, so the module is 2, 3 and 4 px at 16, 24 and 32 px and every straight edge lands on a whole pixel. One master, no hinted micro file. Width 11 m.

**Measurements (from the model).** Three rows of 2 m with 1 m paths, straight ends. The third row runs down to y = 5 and turns on C (9, 5) with concentric arcs R 3 m and r 1 m, so the row stays 2 m through the turn. The tail runs flat to x = 11 m. Thinnest ink 2 m; narrowest white 1 m. Only two curves, both on C.

**Critique (before checker).** 2-second read: "IIL", a letter-like sign. That risk is accepted by the client. Strengths: very solid at 16 px, and one clean curve that carries the movement. Issues: P1, the letter reading ("IIL") and no field reading without context; P2, the turn is antialiased at 16 px (3 grey steps); comparison beside three real sector marks still pending.

**Checker** (`--role one-color --sizes 16,24,32 --grid 12 --render`): 0 errors, 0 warnings. Thinnest ink 3.95 / 5.93 / 7.91 px and narrowest gap 1.98 / 2.97 / 3.96 px at 16 / 24 / 32 px; ink 59%. Contact sheet: `symbol/master-contact.png`.

**Pending, not done:** reversed variant (stage 6); comparison beside real sector marks; 203 dpi thermal print; crate emboss.

## Stage 5, second pass — wordmark and lockups (2026-12-11)

Procedure: `skills/wordmark`, `skills/combination`, `references/typography.md`, `references/small-sizes.md`.

**Family (study: `logotype/families.png`).** Barlow SemiBold, IBM Plex Sans 600 and Atkinson Hyperlegible Next 600 were each set beside symbol F with the same cap height, gap and baseline. Atkinson is chosen. Its wide, round caps contrast with the symbol's vertical bars, where Barlow's narrow caps repeat them. The same family has a monospaced cut with a slashed zero and distinct I, l, 1, so one family covers the wordmark and the lot codes (`typography.md` §4, "one family first"). Plex reads as corporate technology.

**Structural change.** The L is redrawn so its stem turns into the foot like the symbol's last row: inner radius 0.5 stem and outer 1.5 stem, as r 1 m and R 3 m on the symbol's 2 m row. The outer arc is elliptical so the stem (146 u) and foot (128 u) keep the font's own weights through the turn. All other letters are the font's. Weight 700 is chosen over 600 (compared on `logotype/wordmark.png`) for thermal robustness.

**Spacing.** +45 u after each letter, the smallest 5 u step that makes the narrowest white between letters (BO 116 u) at least the word's thinnest bar (113 u). Ink and white then reach the 3-dot thermal rule at the same size. The generator asserts it.

**Lockups.** Horizontal (primary): caps 4 m with the baseline on the symbol's ground line, so the tail runs into the name; gap 3 m; 38.43 × 8 m. Tested caps 4 and 5 m against gaps 2 and 3 m: with a 2 m gap the D joins the rows, and with 5 m caps the word competes with the symbol. Stacked: caps 3 m (tested against 4 m), gap 2 m, word centred.

**Checker.** Masters 0 errors. Horizontal at 24/32/48 px: counters 6/6, thinnest ink 2.02/2.69/4.04 px. Stacked at 40/64/96 px: 0 errors (counters close at 16 and 24 px, below its minimum). The O's font overshoot makes the lockup files 0.07 m taller than the symbol.

**Measured minimums (inputs for stage 6).** Symbol: 16 px screen, 3 mm thermal. Horizontal: 24 px, 5 mm (simulation: fails at 4 mm, passes at 5 mm). Stacked: 40 px, 10 mm. Below a lockup's minimum, use the symbol alone.

**Spelling rule (proposal).** DALBOR in capitals in the wordmark; Dalbor in running text; no ® or ™ until a registration exists.

**Pending, not done:** colour, reading and data type, clear space, reversed versions and minimums as rules (stage 6); a real thermal print of the lockup at 5 mm; crate emboss of the stacked lockup.

## Stage 6 — system (2026-12-11)

Procedure: `skills/system`, `references/colour.md`, `references/typography.md`, `references/manual-rules.md`, `references/small-sizes.md`. Sheets: `system/colour.png`, `system/negative.png`, `system/type.png`, `system/clear-space.png`. Machine-readable twin: `brand.json`.

**Sector map.** Main site colours of 8 traceability and agri-software firms, read with Firecrawl's branding extraction on 2026-12-11: TE-FOOD, FoodLogiQ (Trustwell), Farmforce, Agricolus, Cropin, iFoodDS, TELUS Agriculture (muddyboots.com redirects there) and Trace One. Greens appear in 5 of 8; teal, cyan or blue in 6; navy in 3; yellow in 2. No orange and no dark warm brown. These are site CSS colours, not logo files.

**Palette (proposal).**

| Role | Name | sRGB | OKLCH | Noun from the brief | Status |
| --- | --- | --- | --- | --- | --- |
| Ink | Furrow | `#291C15` | 0.24 0.024 49 | Turned soil of the rows, the symbol's own subject | Proposed; print pending a drawdown |
| Paper | Label white | `#FFFFFF` | 1 0 — | The thermal label stock; plain white, not cream | Proposed |
| Signal | Crate orange | `#DA6600` | 0.64 0.169 50 | Hi-vis workwear and warehouse safety orange; unused in the sector map | Proposed; print pending a drawdown |
| One ink | Black | `#000000` | 0 0 — | Thermal labels, emboss, stamps | Fixed by the medium |

Neutral ramp: 8 steps on the soil hue, chroma tapering to 0.003 at the light end so it never turns pink or cream. Status colours are for the dashboard only: always with an icon and label, and never the signal. Dark UI: ground `#1B110C`, text `#EDE6E3`, signal `#ED8641`.

**Contrast (WCAG 2.2, from the hex values).**

| Pair | Ratio | Needs | Use |
| --- | --- | --- | --- |
| ink on paper | 16.52:1 | 4.5:1 | text |
| ink on signal | 4.63:1 | 4.5:1 | text on the signal |
| signal on paper | 3.57:1 | 3.0:1 | graphics, large areas (not text) |
| neutral-6 on paper | 5.07:1 | 4.5:1 | captions |
| dark-text on dark-ground | 15.04:1 | 4.5:1 | dark UI text |
| dark-signal on dark-ground | 7.14:1 | 3.0:1 | dark UI graphics |
| paper on ink | 16.52:1 | 4.5:1 | negative files on ink |

**Colour vision** (Machado 2009, severity 1.0), ΔE_OK between roles; every pair needs ≥ 0.10:

| Pair | Protanopia | Deuteranopia | Tritanopia |
| --- | --- | --- | --- |
| ink / signal | 0.35 | 0.43 | 0.44 |
| signal / paper | 0.45 | 0.37 | 0.41 |
| ink / paper | 0.77 | 0.76 | 0.76 |

**Value matrix.** White, light and medium neutrals, and Crate orange: the positive in Furrow. Furrow and the dark neutrals: the negative in Label white. Photographs: the negative on a Furrow plate. The signal is never the logo colour. One-ink media (thermal, emboss, stamp) use the positive in black or the single available ink.

**Negatives.** These are optical variants, not inverted copies. Every symbol edge moves in by 0.0625 m (3% of the 2 m row per side), and the word is outlined from wght 650 instead of 700 with the same tracking. Negatives keep the positive's viewBox, so swapping files never moves a layout. Declared in `brand.json`; the checker accepts the delta (`--manifest`: 0 errors, 0 warnings). Judged on screen only; dark fabric and banners need a printed sample.

**Type.** Atkinson Hyperlegible Next for reading and UI, and Atkinson Hyperlegible Mono for data and lot codes (slashed zero; distinct I, l and 1). Both are by the Braille Institute under SIL OFL 1.1; files and licences are in `fonts/`, and both are on Google Fonts for staff. Style table and fallbacks are on `system/type.png` and in `brand.json`. Thermal text: cap height ≥ 2.5 mm (20 dots), so bars are ≥ 3 dots. The wordmark stays outlined artwork.

**Clear space.** X = one row of the symbol (2 m) in the file used. Ideal 2X, minimum 1X, measured from the ink on every side; the files have no built-in margin. Beside a QR, the QR keeps its own 4-module quiet zone: the logo's clear space may touch it, never overlap.

**Minimum sizes (rules).** Ink height of the file:

| File | Screen | Thermal 203 dpi | Below it |
| --- | --- | --- | --- |
| Symbol | 16 px | 3 mm | — |
| Horizontal lockup | 24 px | 5 mm | Symbol |
| Stacked lockup | 40 px | 10 mm | Horizontal or symbol |

Print and emboss minimums are starting values marked "to test". The negative minimum is not measured yet.

**Checker.** Masters with the manifest: 10 files, 0 errors, 0 warnings. Sheets: 0 errors (live text by design).

**Pending, not done:** CMYK, spot and physical swatches (need the client's printer, stock and a drawdown); a printed sample of the negatives on dark fabric; the negative minimum; a real thermal print; crate emboss; a check of the sector map against logo files rather than site CSS.

## Stage 7 — applications (2026-12-11)

Procedure: `skills/system` step 6, `references/small-sizes.md` §6 (platform containers), `references/manual-rules.md`. Sample data throughout; QR codes and barcodes are random placeholders, not scannable codes. Run `python3 generate.py 7` to rebuild only this stage.

| Piece | File | Key decisions |
| --- | --- | --- |
| Case label, 100 × 70 mm, 203 dpi, one ink | `applications/case-label.png` | Lockup 6 mm tall (48 dots, module 6 dots). Lot code in Mono, 48 dots (cap ≈ 4.3 mm). QR 22 mm with its quiet zone inside the label; the rule stops before the quiet zone. GS1-128 strip at the foot. Designed and simulated print side by side |
| Pallet label, GS1 logistic label A6 | `applications/pallet-label.png` | Free-format top (lockup 8 mm, shipper), human-readable middle, barcodes at the foot with the SSCC last |
| Punnet top label, 90 × 60 mm, 3 inks | `applications/pack.png` | QR 18 mm with its quiet zone inside the label; symbol 4 mm under it with a short call to action; generic certification label in its own corner (test T2); signal used once |
| App icon set | `applications/icons.png`, `icons/` | Crate orange tile with the Furrow symbol (4.63:1). Apple unmasked 1024; Android 108 dp foreground, background and monochrome layers; maskable 512; favicon SVG (white in dark mode) and 16/32 px files with a 1 px and 2 px module |
| Buyer and auditor dashboard, 1440 × 900 | `applications/dashboard.png` | Negative lockup 28 px in the header (minimum 24 px); journey from plot to shop as one line; temperature chart with the 2–4 °C band; status with icon and label; the signal only on the main action |

**Review.** Rendered and read before showing. The client spotted text spilling out ("se desbordan los textos"); fixed and re-rendered:
- Pack: the product lines and the call to action ran under the QR, and the band text ran past the label. Rebuilt on a two-column grid in mm.
- Icons: two captions overlapped, and the magnified favicon ran off the sheet.
- Dashboard: the first journey label ran past the card edge.
- Case label: the QR quiet zone ran past the label edge and the rule crossed it.

Also corrected a claim: the 4.3 mm lot code is read at arm's length, not at 2 m. At 2 m it would need a cap of about 17 mm (25 mm per 3 m), which does not fit a case label; to discuss with the client.

**Checker.** Icon layers with `--manifest`: 0 errors. Android foreground 28.3% and maskable 37.2% of the side from the centre (limits 30.6% and 40%). Warnings: the platform layers are not pixel-snapped at 16–32 px (the system scales them; the favicon files are the snapped ones), and the 16 px favicon is off centre by 1 px (11 px of ink in 16 cannot centre on whole pixels). Sheets: 0 errors.

**Pending, not done:** real 203 dpi prints of both labels; a scan test with real codes (needs the client's GS1 company prefix and data); pack print on the real film or board; the icon on real devices with themed icons; the consumer page behind the QR (not in scope).
