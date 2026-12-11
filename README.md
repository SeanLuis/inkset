<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/inkset-wordmark-reversed.svg">
    <img src="assets/brand/inkset-wordmark.svg" alt="Inkset" width="340">
  </picture>
</h1>

<p align="center"><strong>Agent skills for designing logos, building production SVG masters and writing identity manuals that someone else can apply without asking you.</strong></p>

<p align="center">
  <a href="examples/process-video/renders/inkset-promo-24fps.mp4"><img src="assets/readme/inkset-promo.webp" alt="Inkset promo: one line becomes the HANDOFF mark, the eight steps cut past, and eight more identities are drawn stroke by stroke" width="100%"></a>
  <br><sub>Silent preview. <a href="examples/process-video/renders/inkset-promo-24fps.mp4">Watch the 48-second film with sound</a>.</sub>
</p>

Inkset works with any coding agent that reads Markdown skills: **Claude Code**, **Codex**, **Devin**, **Cursor**, **Gemini CLI**, **Aider** and others. It follows the working method of an identity studio: brief, explore, grid, refine, SVG, system, manual and a final check, with a measurable test at every step.

## What you get

- **17 skills**, from a full identity project (`new`) down to single tasks such as drawing a wordmark, spacing a lockup or auditing a delivery kit.
- **Detailed SVG discipline**: one model of constants drives the masters and every sheet. Interlaced shapes get real gaps rather than white strokes, each tone has a one-colour fallback, and you render and zoom until the checker is clean.
- **Manual rules taken from strong public guidelines** (NASA 1975, IBM, TfL, MIT, Atlassian, Material, Apple HIG): ideal and minimum clear space, minimum size per lockup, a colour matrix by background value, a misuse page, a delivery matrix and an exception procedure.
- **A critique protocol** that catches generic output before delivery: look first, check second, rank issues P0 to P3, and test against a list of generic patterns.
- **An SVG checker**: Python 3 only, with an optional headless-Chrome render. It finds counters that close at small sizes, viewBox and ink mismatches, fake counters and strokes that should be outlines, and it writes contact sheets.
- **Worked examples** with generators, masters, sheets and manuals.

## Install

Inkset installs straight from this GitHub repository. It is not listed in any plugin directory: the repository is its own source, and updating means pulling it again.

### Claude Code

```text
/plugin marketplace add SeanLuis/inkset
/plugin install inkset@inkset
```

The first line registers this repository as a plugin source; the second installs Inkset from it. Then type `/inkset:help`. To update, run `/plugin marketplace update inkset`.

### Codex

```sh
codex plugin marketplace add SeanLuis/inkset
codex plugin add inkset@inkset
```

Then type `$inkset:help` in a new chat. To update, run `codex plugin marketplace upgrade inkset`.

### Any other agent (Devin, Cursor, Gemini CLI, Aider, Windsurf…)

```sh
git clone https://github.com/SeanLuis/inkset.git
```

Clone it into your workspace or add it as a knowledge source. [`AGENTS.md`](AGENTS.md) tells the agent where the skills are and how to run the checks. Then ask in plain words, for example: *"Follow plugins/inkset/skills/logo/SKILL.md and design a wordmark for Roque."* To update, run `git pull`.

### From a local clone

Point either agent at the folder instead of the GitHub path: `/plugin marketplace add ./inkset` in Claude Code, or `codex plugin marketplace add ./inkset` in Codex.

## Commands

| Skill | Claude Code | Codex | What it does |
| --- | --- | --- | --- |
| [help](plugins/inkset/skills/help/SKILL.md) | `/inkset:help` | `$inkset:help` | List the skills with examples |
| [new](plugins/inkset/skills/new/SKILL.md) | `/inkset:new` | `$inkset:new` | Run a whole identity project through to the manual |
| [logo](plugins/inkset/skills/logo/SKILL.md) | `/inkset:logo` | `$inkset:logo` | Create or redraw a logo and its usage files |
| [method](plugins/inkset/skills/method/SKILL.md) | `/inkset:method` | `$inkset:method` | Learn or plan the process step by step |
| [brief](plugins/inkset/skills/brief/SKILL.md) | `/inkset:brief` | `$inkset:brief` | Define the brief and its tests |
| [sketch](plugins/inkset/skills/sketch/SKILL.md) | `/inkset:sketch` | `$inkset:sketch` | Compare structurally different routes |
| [wordmark](plugins/inkset/skills/wordmark/SKILL.md) | `/inkset:wordmark` | `$inkset:wordmark` | Draw a wordmark and tune how it reads |
| [symbol](plugins/inkset/skills/symbol/SKILL.md) | `/inkset:symbol` | `$inkset:symbol` | Build and test a stand-alone symbol |
| [combination](plugins/inkset/skills/combination/SKILL.md) | `/inkset:combination` | `$inkset:combination` | Compose symbol and name as lockups or an integrated mark |
| [grid](plugins/inkset/skills/grid/SKILL.md) | `/inkset:grid` | `$inkset:grid` | Build a dimensioned construction grid |
| [refine](plugins/inkset/skills/refine/SKILL.md) | `/inkset:refine` | `$inkset:refine` | Adjust curves, terminals, counters and optical variants |
| [svg](plugins/inkset/skills/svg/SKILL.md) | `/inkset:svg` | `$inkset:svg` | Produce and verify SVG masters |
| [type](plugins/inkset/skills/type/SKILL.md) | `/inkset:type` | `$inkset:type` | Choose typefaces, set hierarchies and produce the specimen |
| [system](plugins/inkset/skills/system/SKILL.md) | `/inkset:system` | `$inkset:system` | Define lockups, colour, type and applications |
| [manual](plugins/inkset/skills/manual/SKILL.md) | `/inkset:manual` | `$inkset:manual` | Write the identity manual |
| [check](plugins/inkset/skills/check/SKILL.md) | `/inkset:check` | `$inkset:check` | Audit a delivery kit before handing it over |
| [status](plugins/inkset/skills/status/SKILL.md) | `/inkset:status` | `$inkset:status` | See what exists, what is missing and how to resume |

Put the brief after the command: `/inkset:logo Roque. Draw a single R and prepare the sidebar icon.`

## See it work

<table>
  <tr>
    <th width="33%">Construction</th>
    <th width="33%">The mark at work</th>
    <th width="33%">Every brand, stroke by stroke</th>
  </tr>
  <tr>
    <td width="33%"><a href="examples/process-video/renders/inkset-promo-24fps.mp4"><img src="assets/readme/film-construction.jpg" alt="HANDOFF tilted 1:3 on its construction grid: arcs, tangents and 45° cuts for both pieces" width="100%"></a></td>
    <td width="33%"><a href="examples/process-video/renders/inkset-promo-24fps.mp4"><img src="assets/readme/film-field.jpg" alt="The HANDOFF mark repeated as a field on electric blue" width="100%"></a></td>
    <td width="33%"><a href="examples/process-video/renders/inkset-promo-24fps.mp4"><img src="assets/readme/film-brand.jpg" alt="Sietedientes, drawn stroke by stroke and filled on its plum ground" width="100%"></a></td>
  </tr>
</table>

[Watch the 48-second promo](examples/process-video/renders/inkset-promo-24fps.mp4) (1080p, 24 fps, with sound). One line becomes a construction, the HANDOFF mark is built from its real model and acts out a relay exchange, the eight steps cut past, and eight more identities are drawn stroke by stroke from their own master files. The video is a [HyperFrames](https://hyperframes.heygen.com) project in [`examples/process-video/`](examples/process-video/): open it in the HyperFrames Studio to scrub through it or edit it.

## Examples

![Nine identities made with Inkset: HANDOFF, Viraje, Banco Vadal, Sietedientes, OXBOW, Lido Brava, Tessera, Ostra and Umbral Sur](assets/readme/identities.png)

### Sietedientes · hand-cranked music boxes

[![Sietedientes music box in plum and brass beside its seven-note tune card](examples/sietedientes/application.png)](examples/sietedientes/README.md)

A bird’s wing doubles as the seven teeth of a tuned comb. One model draws the mark, its measured grid and a 16 px reduction. The tune card and its audio share the same seven notes. [Case study](examples/sietedientes/README.md) · [Construction grid](examples/sietedientes/construction.png) · [Listen to Alba](examples/sietedientes/alba.wav)

### DALBOR · lot traceability for fruit and vegetables

[![DALBOR lockups, thermal case label, punnet label with QR, app icon, dashboard, pallet label and the symbol's construction](examples/dalbor/overview.png)](examples/dalbor/README.md)

A full run of `/inkset:new`, with every stage gated by the client. Three field rows; the last one turns out of the field, the way each lot is followed out of its plot. The case keeps its failure on record. The first route, a keyed counterfoil, was approved and then rejected two stages later because its meaning needed explaining. Its files were deleted, the lesson went into the project sheet, and the work went back to the sketch stage.

How it runs:

1. The brief names the hardest medium first: a one-ink thermal label read at 2 m.
2. Names are checked against whois and TMview.
3. Routes are compared with the sector's obvious answer.
4. The symbol is drawn on an 8-module height, so it lands on whole pixels at 16, 24 and 32 px.
5. The wordmark's tracking is set by the thermal-bleed rule.
6. Colour comes from a sector map of 8 competitors.
7. Labels are tested in a simulated 203 dpi print.

[Case study](examples/dalbor/README.md) · [Project sheet](examples/dalbor/project-sheet.md) · [`brand.json`](examples/dalbor/brand.json)

### Redesigns

Two redesigns revisit briefs from the original collection. Each links the naming decision to a piece someone would actually use.

| [Viraje](examples/lido-brava/viraje/README.md) · municipal seawater pool | [Banco Vadal](examples/ostra/banco-vadal/README.md) · oyster growers’ co-op |
| --- | --- |
| [![Viraje lane board with a coral turn diagram, lane 04 and the open-swim session](examples/lido-brava/viraje/lane-board.png)](examples/lido-brava/viraje/README.md) | [![Banco Vadal harvest ticket with an engraved oyster and a detachable lot stub](examples/ostra/banco-vadal/harvest-ticket.png)](examples/ostra/banco-vadal/README.md) |
| *Viraje* is the turn at the end of a lap. Two paths share a turning point. On the lane board they become a circulation diagram next to the lane number. [Editable board](examples/lido-brava/viraje/lane-board.svg) | *Banco* names the oyster bed and *Vadal* its estuary. Growth lines from the large shell engraving become two broad cuts in the stamp. The lot number stays on both halves of the harvest ticket. [Flat ticket](examples/ostra/banco-vadal/ticket-artwork.svg) |

### Original identities

These four fictional cases each include a generator, SVG masters, manual sheets, a `brand.json` and an identity manual in Markdown and PDF.

| Identity | Type of mark | What it shows | Manual |
| --- | --- | --- | --- |
| [OXBOW](examples/oxbow/) · river-freight co-op | Wordmark | Archivo outlines with one redrawn letter, a reversed optical variant, a micro switch at 84 px, colour chosen by background value | [PDF](examples/oxbow/manual.pdf) · [MD](examples/oxbow/manual.md) |
| [Lido Brava](examples/lido-brava/) · city seawater pool | Combination mark | Pool-ladder symbol on whole units, three lockups, a 16 px micro, minimum size per lockup | [PDF](examples/lido-brava/manual.pdf) · [MD](examples/lido-brava/manual.md) |
| [Tessera](examples/tessera/) · mosaic conservators | Detailed symbol | 167 tiles from one model, three tiers whose switch sizes come from a 1 px joint rule, gold foil collapse | [PDF](examples/tessera/manual.pdf) · [MD](examples/tessera/manual.md) |
| [Ostra](examples/ostra/) · oyster growers' co-op | Detailed emblem | Laid rope with real over-under grooves, a shell built from one point model, lettering set on arcs, a one-ink crate stamp | [PDF](examples/ostra/manual.pdf) · [MD](examples/ostra/manual.md) |

| | |
| --- | --- |
| ![OXBOW applications](examples/oxbow/previews/oxbow_08_applications.png) | ![Lido Brava applications](examples/lido-brava/previews/08-applications.png) |
| ![Tessera construction](examples/tessera/previews/02-construction.png) | ![Ostra construction](examples/ostra/previews/02-construction.png) |

The plugin ships two smaller reference cases:

| Example | Type of mark | What it shows |
| --- | --- | --- |
| [Umbral Sur](plugins/inkset/examples/umbral-sur/manual.md) | Symbol | The compact case: one model, construction sheet, micro and reversed optical variants, misuse page, [PDF manual](plugins/inkset/examples/umbral-sur/manual.pdf) |
| [Vela](plugins/inkset/examples/typologies/vela.svg) | Typologies | Wordmark, symbol and combination mark built from the same masters |

The example brands are fictional. Their sheets use live text in OFL typefaces (Archivo, Barlow, Alegreya, Zilla Slab); install those fonts to see the sheets as designed. DALBOR's sheets load Atkinson Hyperlegible from its own `fonts/` folder. The PDFs embed the fonts they use.

## Verify

Python 3 is enough. Chrome is optional and enables the render checks.

```sh
python3 plugins/inkset/examples/umbral-sur/generate.py --out /tmp/umbral-sur
python3 plugins/inkset/scripts/check_svg.py /tmp/umbral-sur/*.svg --render --sheet /tmp/umbral-sur/contact.png
python3 plugins/inkset/scripts/check_links.py plugins/inkset
python3 -m unittest discover plugins/inkset/scripts/tests
```

The checker exits with 1 on structural errors and 0 otherwise. A clean run is a floor, not an approval: open the contact sheet and look at it.

## Repository layout

```text
AGENTS.md                      how any agent finds and uses the skills
.claude-plugin/                Claude Code marketplace
.agents/plugins/               Codex marketplace
plugins/inkset/
  skills/<name>/SKILL.md       one skill per step or deliverable
  references/                  method, geometry, SVG, detailed SVG, small sizes, manual rules, critique
  templates/                   project sheet and manual structure
  scripts/                     SVG checker, link checker, tests
  examples/                    Umbral Sur and the typology sheet
  evals/                       evaluation prompts with verifiable criteria
examples/                      complete fictional identities and the process video
```

## Extend Inkset

To add a skill, create `plugins/inkset/skills/<name>/SKILL.md` with `name` and `description` frontmatter. Give it an input, a procedure, the output it must produce and the skill that consumes that output. Link it from `new` and `help`, and add an eval to `plugins/inkset/evals/evals.json`. For a release, bump the version in `plugin.json`, `.codex-plugin/plugin.json` and `.claude-plugin/plugin.json`, record it in `CHANGELOG.md`, and regenerate the examples from an empty folder.

## License

Inkset is **source-available, not open source**. You can install it and use it for your own and your clients' work, change it for your own use, and keep everything you make with it. Skill and plugin directories may list it and offer it for free installation, unmodified and with credit. You cannot sell it, republish a modified version or bundle it into another product. The terms are in [`LICENSE.md`](LICENSE.md) (PolyForm Internal Use License 1.0.0), with a plain-language summary in [`LICENSING.md`](LICENSING.md). The name and wordmark are covered by [`TRADEMARKS.md`](TRADEMARKS.md), and third-party fonts and audio keep their own licences ([`NOTICE`](NOTICE)).

Contributions are welcome under [`CONTRIBUTING.md`](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Report security issues privately, as described in [`SECURITY.md`](SECURITY.md).

## Credits

The Inkset wordmark is Archivo 800 (SIL Open Font License) converted to outlines with −45/1000 em tracking, the same drawing that closes the film. The files are [`assets/brand/inkset-wordmark.svg`](assets/brand/inkset-wordmark.svg) and its [reversed version](assets/brand/inkset-wordmark-reversed.svg); keep it at least 24 px tall, where its narrowest counter stays open.

The construction-from-one-model approach and the render-and-zoom verification loop are adapted from the Anatomy skill. The critique protocol draws on Impeccable. Manual rules cite their public sources in [`references/manuals.md`](plugins/inkset/references/manuals.md). Wordmarks in the examples start from SIL Open Font License typefaces, credited in each manual.
