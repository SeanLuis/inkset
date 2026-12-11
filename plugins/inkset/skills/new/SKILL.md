---
name: new
description: Coordinates the design of a complete identity, a wordmark with its manual, a detailed crest or emblem, or a redesign. Names the job's tier first, can start from an existing master and resume at a specific stage.
---

# Run an identity project

**Invoke:** `$inkset:new` in Codex, `/inkset:new` in Claude Code, or ask your agent to follow `skills/new/SKILL.md`. Treat the text that follows as the brief, including any files it mentions. If invoked without arguments, work from the current project sheet and ask only for the essential input that is missing.

First determine what the person receiving the work needs to be able to do. If they want the complete identity, produce the files in the project workspace and work through this table. If they want a specific intervention, enter at the corresponding row. To use a stage, open the linked SKILL.md and follow its instructions in the same session. Each specialist skill can also be invoked on its own.

| Stage | When to enter | Output the next stage uses |
| --- | --- | --- |
| [Brief and research](../brief/SKILL.md) | New brand or uncertain scope | Project sheet, tier, annotated references, constraints and success tests |
| [Concept and silhouette](../sketch/SKILL.md) | No design route yet | The obvious answer written down, structurally different sketches and the reason for the selection |
| [Grid and drawing](../grid/SKILL.md) | There is a silhouette or a master to measure | Model, shape inventory where needed, outline and dimensioned sheet |
| [Terminals and optics](../refine/SKILL.md) | The outline is already recognizable | Refined drawing, deltas and an actual-size comparison |
| [Production SVG](../svg/SKILL.md) | Stable drawings exist, or an SVG needs review | Masters, `brand.json`, contact sheet and a clean checker run |
| [System and applications](../system/SKILL.md) | A usable mark exists | Lockups, value matrix, typography and rules per medium |
| [Editorial manual](../manual/SKILL.md) | Decisions need to be handed over to third parties | Illustrated manual in the agreed format |
| [Verification and delivery](../check/SKILL.md) | The kit has files to open and apply | Critique, tested inventory and concrete limitations |

## Choose the production path

Read the [workshop method](../../references/workshop-method.md). After the brief, choose [wordmark](../wordmark/SKILL.md), [symbol](../symbol/SKILL.md) or [combination mark](../combination/SKILL.md) depending on what must be read and used separately. If the brief covers variable text, use [typography](../type/SKILL.md) before composing applications. For a teaching request, follow [method](../method/SKILL.md) and adapt the exercise to the current stage.

## Running the project

1. Gather the masters and copy the [project sheet](../../templates/project-sheet.md) into the project. Write the scope in one sentence. **Name the tier:** mark (1–8 shapes), detailed mark (crest, seal, ornamented monogram, 10–60 shapes) or illustrated emblem (60+). Detailed requests follow [detailed SVG](../../references/detailed-svg.md); for the emblem tier, give an estimate and offer a simpler fallback before drawing.
2. If an approved mark already exists and the only request is to document it, measure its master and skip exploration and redrawing. If there is only a bitmap, label the measurements as estimated and distinguish a reconstruction from an original. Never invent approvals.
3. If a missing fact would change the meaning of the name or how the mark is used, ask for it. For reversible decisions, adopt an explicit assumption and move forward with tests. Record the chosen direction as a proposal when the choice is yours.
4. Before any drawing leaves exploration, write the obvious answer for the sector and pass the specificity test in [critique](../../references/critique.md). Generic output is a P0, however clean.
5. At the end of each stage, note the output path, version, decision, evidence and next input. When resuming, read that row and open the file. If a test fails, go back to the step that controls the cause (gap closed up → optics; text too long → lockup; looks like the sector → sketch).
6. Scale to the scope. For a digital symbol, a master, a reduction, a background and a usage sheet may be enough. For a multilingual family, add lockup hierarchies, long translations, a channel matrix and version control. The [Umbral Sur](../../examples/umbral-sur/manual.md) example shows the workflow for a tightly scoped brief.

To add a new medium, add an application row with dimensions, reading distance, background, process and test. If it requires a new drawing, give it its own identifier and update the file table, `brand.json` and the manual.

**Read as you need them.**
- [Workshop method](../../references/workshop-method.md) · [Critique](../../references/critique.md) · [Detailed SVG](../../references/detailed-svg.md)
- [Small sizes](../../references/small-sizes.md) · [Manual rules](../../references/manual-rules.md) · [Manuals](../../references/manuals.md)
