# Typography: how to select and set identity type

Select type by the job it must do, then by voice, then by licence. This reference is the procedure and the numbers; licensing, versions and the provenance record are in [type sources](type-sources.md), and the step-by-step skill is [type](../skills/type/SKILL.md). The perceptual principles behind the tests are in [design principles](design-principles.md).

## 1. Function first: write the job sheet

Before looking at a single typeface, write one line per text role the system must carry:

| Question | Why it decides | Example answer |
| --- | --- | --- |
| Reading distance and size | Small sizes and distance need large x-height, open apertures, low contrast | Plaque read at 3 m; captions at 8 pt; avatar label at 12 px |
| Medium | Screen rendering, uncoated paper gain, embroidery, signage vinyl, engraving | Offset uncoated + web + laser-cut steel |
| Languages and scripts | Coverage, accents, punctuation, numerals | Spanish, Portuguese, Guaraní names (ñ, ã, g̃) |
| Text length | Display face vs reading face | 2–6 word headlines; 400-word programme notes |
| Data | Figures, tables, prices, dates | Timetables, tabular figures, fractions |
| Who sets it | A designer with a licence, or volunteers in a word processor | Volunteers in Google Docs → the face must exist there or have a named substitute |

The last row matters most for identity: a face nobody downstream can use is replaced by Arial the first week.

## 2. Classification and voice

Classification is a vocabulary for comparing candidates, not a recipe ([Lupton, *Thinking with Type*](https://thinkingwithtype.com/)):

| Family | Structure | Typical voice | Watch for |
| --- | --- | --- | --- |
| Humanist sans | Calligraphic stress, open apertures (Frutiger, Gill, Source Sans) | Civic, legible, warm | Can look generic if untuned |
| Grotesque / neo-grotesque | Closed apertures, uniform stroke (Helvetica, Akzidenz) | Neutral, institutional | Poor at small sizes and distance (c, e, a close up) |
| Geometric sans | Circle and line construction (Futura, Avenir) | Modern, constructed | Round o and narrow a/s clash; the most overused wordmark default |
| Old-style / transitional serif | Bracketed serifs, moderate contrast (Garamond, Baskerville) | Literary, established | Contrast fails in reversed small text |
| Didone | Extreme contrast, vertical stress (Bodoni, Didot) | Fashion, luxury | Hairlines vanish below ~14 pt and on screen |
| Slab | Heavy serifs, low contrast (Clarendon, Rockwell) | Mechanical, durable | Heavy texture in long text |
| Monospace | Fixed widths | Technical, typewritten | Wide; poor for running text |

Voice is a hypothesis: set the client's real headline in three candidates and ask which matches the brief's nouns, not its adjectives.

## 3. Letterform tests for small sizes, distance and screens

- **x-height.** As a ratio of cap height, 0.70–0.75 reads well at small sizes; below about 0.65 needs larger settings. Compare candidates **at equal x-height**, not equal point size.
- **Aperture.** Open c, e, a, s survive blur, distance and ink gain (Frutiger drew his face for the Charles de Gaulle airport signs on this principle).
- **Stroke contrast.** Thin hairlines disappear in reversed text, on uncoated paper and below 9 pt. For signage and reversed use, prefer low contrast.
- **Disambiguation.** Set `Il1| O0o rn m cl d 5S 8B 6b 9g` in each candidate. Distinct I/l/1 and O/0 matter for codes, URLs and room numbers. Atkinson Hyperlegible (Braille Institute) was drawn around this test.
- **Spacing and width.** Slightly loose, normal-width text survives small sizes better than condensed or tight text.
- **Distance rule of thumb.** In sign practice, about 25 mm of cap height per 3 m of viewing distance gives comfortable reading for upper and lower case, and legibility falls away beyond roughly four times that distance. Treat these as starting points and test a printed sample at the real distance and light.

## 4. Pairing: contrast of role, not fashion

- **One family first.** A family with 3–4 weights, italics and (ideally) optical sizes often covers headline, body, caption and data. Add a second family only for a function the first cannot do.
- **When you pair,** contrast in one strong dimension (structure: serif vs sans; or width; or weight) and match in another (x-height, proportion, date of design or construction logic). Two faces that differ slightly look like a mistake.
- **Limit:** two families for most identities, three only with a data/monospace role.
- **Wordmark face vs reading face.** Keep them separate in the system. The wordmark is artwork from outlines ([type sources](type-sources.md)); the reading face is software people install.

## 5. Licence and provenance (check before falling in love)

Record for each family: version (from the font's `name` table), source, licence, and the uses it covers. Typical uses to verify, each often licensed separately in commercial EULAs:

| Use | What to check |
| --- | --- |
| Desktop | Number of users or devices |
| Web (`@font-face`) | Page views per month, self-hosting allowed |
| App embedding | Per app, per platform |
| PDF embedding | Usually allowed for print/preview; editable embedding may not be |
| Logo / artwork | Conversion to outlines and modification for a mark |
| Server / dynamic generation | Generating images or PDFs on a server |
| Broadcast, ePub, signage fabrication | Often separate |

SIL OFL 1.1 families allow all of the above, including embedding and modification; a modified font cannot reuse a Reserved Font Name ([OFL FAQ](https://openfontlicense.org/ofl-faq/)). Commercial terms vary: read the EULA or ask the foundry, and write the answer down.

## 6. Coverage, metrics and features

- **Glyph coverage.** Set a test string with the project's real names, every accent of each language, currency, quotes and dashes, in a stack with a conspicuous fallback (`font-family: "Candidate", "Courier New"`): any glyph that falls back shows in the wrong face. Spanish: "¿Qué cambió? Íñigo, pingüino, año, «Ñuñoa» — 1.º, 2.ª". Portuguese: "ação, irmã, pôr". Polish: "Łódź, źdźbło". Turkish: "İstanbul, ılık".
- **Vertical metrics.** Families with different ascent/descent produce different line boxes; buttons and table rows jump when the fallback loads. Compare `hhea`/`OS/2` metrics and, on the web, align fallbacks with `size-adjust`, `ascent-override` and `descent-override` ([Google Fonts guide to metrics](https://googlefonts.github.io/gf-guide/metrics.html)).
- **Optical sizes.** Text cuts have more x-height, lower contrast and looser spacing than display cuts. Use the `opsz` axis or the matching cut for each size range ([OpenType `opsz`](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_opsz)).
- **Numerals.** Lining figures (`lnum`) for headings and UI; old-style (`onum`) in literary running text; **tabular** (`tnum`) in tables, prices, timetables and anything that must align; slashed zero (`zero`) for codes; `frac`, `case` (case-sensitive punctuation for all caps), `smcp`/`c2sc` real small caps. Confirm each feature exists in the font, not just in CSS.

## 7. Setting: size, measure, leading, tracking

- **Measure.** 45–75 characters per line for running text, about 66 as the comfortable centre ([Bringhurst, *The Elements of Typographic Style*](https://en.wikipedia.org/wiki/The_Elements_of_Typographic_Style) §2.1.2; [Butterick, line length](https://practicaltypography.com/line-length.html)). Captions and notes 35–50. Wider columns need more leading.
- **Leading.** Running text 1.3–1.5 × size; display 1.0–1.15; all caps a little more than mixed case. WCAG 2.2 requires that layouts survive users raising line height to 1.5 and paragraph spacing to 2 × size ([SC 1.4.12](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)).
- **Size.** Print body 9–11 pt; captions 7–8 pt; web body 16–18 px; signage by distance (§3).
- **Tracking.** All caps and small caps +5 to +12% of the em (50–120 units); text below 9 pt +1 to +3%; display above 36 pt −1 to −3%. Never track lowercase running text for style.
- **Alignment.** Flush left, ragged right by default; justify only with hyphenation and a measure of 60+ characters. Hang punctuation where the tool allows.

## 8. Hierarchy scales

Start from a ratio, then adjust by eye and by content ([Tim Brown, *More Meaningful Typography*](https://alistapart.com/article/more-meaningful-typography/)):

| Ratio | Name | Feel | Example from 10 pt |
| --- | --- | --- | --- |
| 1.125 | Major second | Dense UI, documents | 10 · 11.25 · 12.7 · 14.2 |
| 1.2 | Minor third | Most manuals and sites | 10 · 12 · 14.4 · 17.3 · 20.7 |
| 1.25 | Major third | Editorial | 10 · 12.5 · 15.6 · 19.5 · 24.4 |
| 1.333 | Perfect fourth | Posters, landing pages | 10 · 13.3 · 17.8 · 23.7 · 31.6 |
| 1.5 / 1.618 | Fifth / golden | Strong display contrast | 10 · 15 · 22.5 · 33.8 |

- Three or four levels are usually enough; distinguish each by **at least two** of size, weight, case, colour or space. A level that differs by one step of a 1.125 scale alone is invisible.
- Round to the medium (whole px on screen, half points in print) and record the final numbers, not the ratio.
- The ratio is a starting point. A name like "Umbral Sur" set at 40 pt beside a 17 pt subtitle is judged on the page, not on the arithmetic.

## 9. Over-used defaults (justify or avoid)

These are excellent faces that appear in so many AI-generated and template designs that they signal "nobody chose": **Inter, Roboto, Open Sans, Lato, Montserrat, Poppins, Raleway, Nunito, DM Sans, Manrope, Space Grotesk, Satoshi, Playfair Display, Fraunces, Cormorant, Libre Baskerville**, and Georgia or Times as an "editorial" display. A geometric sans in wide tracking is the most common generic wordmark ([critique](critique.md) §5). Each can be earned by the job sheet (Inter for a dense product UI with tabular data, for example); write the sentence that earns it.

Where to look instead: foundries' trial fonts, Google Fonts filtered by the job (x-height, width, opsz), Velvetyne, Collletttivo, Omnibus-Type, Production Type, Klim, Commercial Type, Dinamo, Grilli, TypeTogether (strong Latin-American and multi-script coverage). Licence first (§5).

## 10. Wordmark from a typeface vs drawn

Start from a licensed typeface, set and space the word, convert to outlines, then make structural changes on named glyphs ([type sources](type-sources.md)). Draw from nothing only for monograms or when a letterer supplies drawings. Either way, keep the reading face separate from the wordmark.

## 11. Deliverable

- **Specimen** at real sizes on each medium, with the test strings of §6 and a paragraph at the chosen measure.
- **Style table:** role, family, style/weight, size/leading/unit per medium, tracking, features (`tnum`, `case`), max measure, colour role, fallback.
- **Provenance table** ([type sources](type-sources.md)): version, source, licence, uses covered, files distributed or not.
- **Fallback test:** the same page with the fallback stack, noting what changed (line breaks, widths, glyphs).
- **A substitution rule** for people without the font: "In Google Docs and Word use [X] at the same sizes; never use [Y]."
