---
name: Inkset
description: Agent skills for logos, SVG masters and identity manuals, presented as a construction sheet.
colors:
  ink: "#0B0C0D"
  paper: "#F3F3EF"
  blue: "#2E5BFF"
  blue-deep: "#1F47E6"
  ink-2: "#4A4C50"
  paper-2: "#B9BBB5"
  white: "#FFFFFF"
  rule: "rgba(11, 12, 13, 0.16)"
typography:
  display:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(3.4rem, 9.6vw, 11rem)"
    fontWeight: 800
    lineHeight: 0.86
    letterSpacing: "-0.04em"
  headline:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(3rem, 8.2vw, 9rem)"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.035em"
  title-large:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(2.2rem, 5vw, 5.25rem)"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.035em"
  title:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(2rem, 3.6vw, 3.75rem)"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.035em"
  title-small:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(1.75rem, 2.6vw, 2.6rem)"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.035em"
  body-large:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(1.125rem, 1.5vw, 1.375rem)"
    fontWeight: 400
    lineHeight: 1.55
  body:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.55
  body-small:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  button:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "0.95rem"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "-0.01em"
  label:
    fontFamily: "ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "0.85rem"
    fontWeight: 400
    lineHeight: 1.4
spacing:
  pad: "clamp(1.25rem, 4vw, 4rem)"
  gap: "clamp(1rem, 2vw, 2rem)"
  block: "clamp(3rem, 6vw, 5rem)"
  band: "clamp(5rem, 12vw, 12rem)"
components:
  band-paper:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    padding: "clamp(5rem, 12vw, 12rem) clamp(1.25rem, 4vw, 4rem)"
  band-ink:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    padding: "clamp(5rem, 12vw, 12rem) clamp(1.25rem, 4vw, 4rem)"
  band-blue:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.white}"
    padding: "clamp(5rem, 12vw, 12rem) clamp(1.25rem, 4vw, 4rem)"
  install-line:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    padding: "1rem 1.15rem"
    width: "34rem"
  button-copy:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.white}"
    typography: "{typography.button}"
    padding: "0 1.25rem"
    width: "6.5rem"
  button-copy-hover:
    backgroundColor: "{colors.blue-deep}"
    textColor: "{colors.white}"
  button-copy-done:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
  step-numeral:
    textColor: "{colors.blue}"
    typography: "{typography.label}"
  nav-link:
    textColor: "{colors.ink}"
    typography: "{typography.body-small}"
---

# Design System: Inkset

## Overview

**Creative North Star: "The Construction Sheet"**

Inkset presents itself the way an identity studio presents a mark: on a dimensioned sheet, drawn from its master geometry, with the measurements printed beside it. The page is a sequence of full-bleed bands in three grounds (paper, ink, and one drenched electric blue), set on a 12-column grid and divided by 1px rules. Type does the heavy lifting: Archivo 800 at poster scale, tightly tracked and set solid, against Archivo 400 for reading and a system monospace for anything a person would copy or measure.

The world is inherited from the Inkset promo film and stays in it. Blue is the colour of construction: the axis and circles in the hero drawing, the cut lines, the step numerals, the one word that resolves the headline, the focus ring, and a single band drenched in it. Everything else is ink on paper or paper on ink. There are no shadows, no rounded containers, no gradients and no decorative imagery; the pictures are the work itself (construction sheets and applications from the worked examples).

Density is low and the scale contrast is extreme. A section usually holds one poster headline, one lede of under 40 characters per line, and one structured block (a numbered list, a definition index, a case grid). Motion is one authored moment: the hero construction draws itself line by line and the mark inks in last.

**Key Characteristics:**
- Three grounds only: paper, ink, and one blue field per page.
- Archivo in two weights, 400 and 800; monospace only for commands, measurements, numerals and captions.
- Headings set solid (line-height 0.84 to 0.92) with negative tracking.
- 12-column grid inside every band; 1px rules as the only structural lines.
- Flat and square: depth comes from changing ground, never from shadow.
- The construction drawing is generated from the real master, never hand-drawn.

## Colors

A near-black and a warm off-white carry the page; one saturated electric blue marks construction and is allowed to flood exactly one band.

### Primary
- **Construction Blue** (#2E5BFF): The line that builds things. Axis, circles and cuts in the construction figure; the step numerals 01 to 08; the word "line." in the hero headline; inline command emphasis on paper; the focus ring; the Copy button; the play disc on the film; and the one drenched band (Tests). On paper it measures 4.65:1, enough for text at body size and above.
- **Pressed Blue** (#1F47E6): Hover state of the Copy button only. White on it measures 6.77:1.

### Neutral
- **Press Ink** (#0B0C0D): Primary text on paper, the ground of reversed bands (film, model, skills, footer), the install line bar, the 1px and 2px ink rules that head a list or column, and the fill of the drawn mark.
- **Sheet Paper** (#F3F3EF): Page ground and primary text on ink. Warm, slightly yellow off-white; never pure white as a ground.
- **Graphite** (#4A4C50): Secondary text on paper (ledes, step descriptions, case body, captions). 7.7:1 on paper.
- **Fog** (#B9BBB5): Secondary text on ink (film note, skill descriptions, model body, footer small print, the `/inkset:` prefix). 10.1:1 on ink.
- **White** (#FFFFFF): Text on the blue field and on the Copy button (5.18:1 on blue). Used only on blue.
- **Rule** (ink at 16%): Hairline dividers between rows and above secondary blocks on paper.

### Named Rules
**The One Drenched Field Rule.** Blue floods one full band per page and no more. Everywhere else it is a line, a numeral, a single word or a control.

**The Three Grounds Rule.** Every band is paper, ink or blue. No tints, no grey cards, no gradients between them. Alternate grounds to separate sections; do not add boxes to separate content inside a band.

**The Blue Is Construction Rule.** Blue marks what is built or what acts: guides, cuts, numerals, the resolving word, focus, the primary control. It is never a decorative fill or a background wash behind text on paper.

## Typography

**Display Font:** Archivo 800 (with system-ui, sans-serif)
**Body Font:** Archivo 400 (with system-ui, sans-serif)
**Label/Mono Font:** ui-monospace, SF Mono, Menlo, Consolas, monospace

**Character:** One grotesque in two weights that sit far apart, so a heading reads as a poster and the body reads as a spec. The monospace is the drafting hand: it appears only where something is measured, numbered or meant to be copied.

Archivo is self-hosted as two static TTF files (400 and 800); the 800 is preloaded. Body text uses `font-kerning: normal` and `text-wrap: balance` on headings.

### Hierarchy
- **Display** (800, clamp(3.4rem, 9.6vw, 11rem), 0.86, -0.045em): The hero headline only.
- **Headline** (800, clamp(3rem, 8.2vw, 9rem), 0.92, -0.035em): Section headlines. The drenched blue band pushes its headline further (up to 12rem at 0.84) because it has nothing else to compete with; the One model headline runs smaller (up to 6.5rem) because it shares the row with a figure.
- **Title Large** (800, clamp(2.2rem, 5vw, 5.25rem), 0.92): The eight step names in the method list.
- **Title** (800, clamp(2rem, 3.6vw, 3.75rem), 0.92): Worked-example names in the two-up grid. Wide cases scale this up to 6rem.
- **Title Small** (800, clamp(1.75rem, 2.6vw, 2.6rem), 0.92): Install column heads and the closing Limits heading.
- **Body Large** (400, clamp(1.125rem, 1.5vw, 1.375rem), 1.55): Section ledes, capped at 38ch (52ch on the skills band). The hero lede is the same role at 1.45 leading and 40ch.
- **Body** (400, 1.125rem, 1.55): Reading text. Measures are capped between 34ch and 52ch; 44 to 46ch is the common value.
- **Body Small** (400, 1rem): Navigation, link rows, install notes, skill descriptions, the "Works with" line.
- **Button** (800, 0.95rem, 1, -0.01em): Copy buttons and the film play label (which scales to 1.35rem).
- **Label** (mono 400, 0.8 to 0.95rem): Commands, figure captions, size labels on the ladder, step numerals, notes with measurements. Inline `code` sits at 0.88em.

### Named Rules
**The Two Weights Rule.** Archivo appears at 400 or 800, nothing in between. Emphasis inside body text is 800 (`strong`), never a colour change alone.

**The Set Solid Rule.** Every Archivo 800 heading has line-height below 1 and negative tracking. Loose-leaded display type does not belong to this world.

**The Drafting Hand Rule.** Monospace is reserved for what is measured, numbered or copied. Never use it for prose, headings or decoration.

## Layout

Every band is full-bleed with a fluid side gutter (`pad`, 1.25 to 4rem) and generous vertical padding (`band`, 5 to 12rem). Inside each band, content sits on a 12-column grid with a fluid column gap (`gap`, 1 to 2rem). Common splits: headline 1 to 7 or 1 to 8 against text 7 to 12 or 9 to 12; image 8 columns against text 4, bottom-aligned, with a flipped variant; the step list as numeral (1) / name (2 to 6) / description (7 to 12). Between a section headline and its structured block the rhythm is `block` (3 to 5rem; the Work section stretches it to 6rem).

The hero fills the first viewport (up to 62rem tall) and splits headline left, construction drawing right, with the lede and the install line under the headline.

Breakpoints are 960px and 640px. At 960px every split collapses to full width, the hero stacks headline, drawing, body, and the nav shows only Install and GitHub. At 640px the case pairs go to one column, the skill index stacks term over description, and the install line tightens. Grid and flex children carry `min-width: 0` so long commands scroll inside their own bar instead of widening the page.

### Named Rules
**The Twelve Columns Rule.** Every band composes on the same 12 columns with the same gap. Asymmetric splits are expected; centred single columns are not.

## Elevation & Depth

Flat. The system has no box-shadows and no layered surfaces. Depth and separation come from changing ground (paper to ink to blue and back), from 1px rules, and from scale contrast in type. The only translucency is functional: the film poster sits at 78% opacity on black so the play control reads, and a command block on the blue band sits on ink at 22%.

### Named Rules
**The Flat Sheet Rule.** Nothing floats. If two things need separating, change the ground or draw a rule.

## Shapes

Square everywhere a container appears: bars, buttons, image wells, bands and the film frame all have 0 radius. Lines are the form language: 1px hairline rules between rows (ink at 16% on paper; paper at 14% between rows and 25 to 35% at the head of a block on ink; white at 45% on blue), a 1px solid ink rule at the head of the step list and the Limits block, and a 2px ink rule heading each install column.

Circles are not banned; they belong to geometry. They appear as construction circles and centre dots in the hero figure and as the blue play disc on the film. Small external-link arrows are drawn as 1.6-stroke SVG paths in the current text colour.

## Components

### Buttons
Blunt and functional: a coloured block attached to the thing it acts on.
- **Shape:** Square (0 radius), full height of its bar, minimum 6.5rem wide (5.25rem under 640px).
- **Primary (Copy):** Construction Blue ground, white Button type, 0 1.25rem padding, no border.
- **Hover:** Pressed Blue, over 0.3s on the shared ease.
- **Done:** For 1.8s after a successful copy the button turns paper with ink text and reads "Copied"; on failure it reads "Select and copy". Then it resets to "Copy".
- **Focus:** The global focus ring (3px solid blue, 3px offset).

### Install Line (signature)
The primary action on the page: an ink bar holding one command in paper-coloured monospace with a Copy button on its right edge. Max 34rem wide in the hero, full column width in the install grid. The command never wraps; it scrolls horizontally inside the bar. Several lines stack with 1rem between them.

### Links
- **Style:** Inherit the surrounding text colour; 1px underline with 0.2em offset.
- **Hover:** Underline thickens to 2px.
- **External:** A small drawn arrow follows the label.
- **Rows:** Related links sit in a wrapping flex row (gap 0.4 to 0.5rem vertical, 1.5 to 1.75rem horizontal) at Body Small.

### Navigation
The wordmark at 28px tall on the left (the brand floor is 24px), section links on the right at Body Small with no underline until hover. Under 960px only Install and GitHub remain. A skip link sits off-canvas and appears as an ink chip on focus.

### Step Row (signature)
Each of the eight method steps is a full-width 12-column row between rules: a blue monospace numeral, the step name at Title Large, and a Graphite description up to 46ch. Rows align on the baseline. On hover the step name turns blue.

### Worked-Example Case
- **Wide:** Image across 8 columns, text in 4, bottom-aligned, separated from the next case by a rule; the flip variant mirrors it.
- **Pair:** Two-up grid, image above text.
- **Content order:** Name (Title), a kind line in Archivo 800 at body size, a Graphite paragraph, a link row.
- **Image:** Square-cornered, clipped; on hover the image scales to 1.02 over 1.2s.

### Film Player
A 16:9 black frame with the poster at 78% opacity. A blue disc with a white play triangle and a Button-type label sits bottom-left. Hover lifts the poster to 92% and scales the disc to 1.06. Activation replaces the poster with a privacy-enhanced YouTube embed; nothing loads from YouTube before the click.

### Skill Index
A two-column definition list on ink, rows divided by paper hairlines. Each term is a paper monospace skill name with a Fog `/inkset:` prefix; the description is Fog Body Small. Collapses to one column at 960px and to term-over-description at 640px.

### Size Ladder
The mark at 128, 64, 32, 24 and 16 px in a bottom-aligned row on the blue band, each with a monospace size label, under a white hairline. It shows the checker's test as a picture.

### Construction Figure (signature)
The hero drawing is generated by `docs/_src/construction.py` from the HANDOFF master and inlined into the page. Guides use a 0.17-unit stroke: axis and circles in blue, tangents in ink at 32%, cuts in blue at 70%, centre dots as blue fills. Each guide draws itself with a stroke-dash animation (1.4s, staggered from 0.15s to 1.84s), and the mark inks in last at 2.1s. A monospace caption states the real measurements. Regenerate it from the script; never edit the inline SVG by hand.

### Motion
One easing for everything: `cubic-bezier(.16, 1, .3, 1)` (fast out, long settle). The hero headline and body rise 18px from a 6px blur over 1.1s (body delayed 0.25s), together with the construction draw. All of it is disabled under `prefers-reduced-motion`, where content is fully visible by default.

## Do's and Don'ts

### Do:
- **Do** build every band on paper, ink or blue, and give the page exactly one blue band.
- **Do** set headings in Archivo 800 with line-height below 1 and tracking between -0.035em and -0.045em.
- **Do** keep Archivo to 400 and 800, and put every command, measurement and numeral in the monospace.
- **Do** separate content with 1px rules and changes of ground.
- **Do** generate construction drawings and mark reductions from the master geometry, and print the real measurements beside them.
- **Do** use Graphite (#4A4C50) for secondary text on paper, Fog (#B9BBB5) on ink and white on blue.
- **Do** keep the primary action as an install line: command in an ink bar, blue Copy button attached.
- **Do** show the work itself (construction sheets, applications) as imagery.

### Don't:
- **Don't** add box-shadows, rounded containers or gradient fills.
- **Don't** use blue as a decorative wash or as a second filled band.
- **Don't** set blue text on ink; it measures 3.78:1. On ink, blue appears only as a filled shape (the play disc).
- **Don't** set secondary text on the blue band in a blue tint; the build's #DCE4FF measures 4.09:1 there. Use white.
- **Don't** use Archivo weights between 400 and 800, or loose-leaded display type.
- **Don't** hand-edit coordinates in the inlined construction SVG; change the generator and rerun it.
- **Don't** set the wordmark below 24px tall.
