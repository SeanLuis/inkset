---
name: help
description: Lists Inkset's commands and references, how to invoke them in each coding agent, and usage examples. Use it when the user asks for guidance on the plugin.
---

# Inkset commands

**Invoke:** `$inkset:help` in Codex, `/inkset:help` in Claude Code, or ask your agent to follow `skills/help/SKILL.md`. Inkset works in any coding agent that can read Markdown and write files. Every command is a `SKILL.md` file under `skills/`.

| Agent | How to invoke a command (example: `new`) |
| --- | --- |
| Codex | `$inkset:new [brief]` |
| Claude Code | `/inkset:new [brief]` |
| Any other agent (Cursor, Gemini CLI, Devin, …) | "Follow `skills/new/SKILL.md` from the Inkset plugin. Brief: …", or load the skill through the agent's own skills or rules mechanism |

Show the command table below in the user's language. If a topic is given, open the corresponding stage, explain what it needs and give an example using the current project. Provide help without creating files.

| Command (`skills/<name>/SKILL.md`) | Result |
| --- | --- |
| `help` | Browse the commands and examples. |
| [`new`](../new/SKILL.md) | Take a complete identity project, crest or redesign all the way to the manual. Names the tier first. |
| [`logo`](../logo/SKILL.md) | Create or redraw a logo with its working files. |
| [`method`](../method/SKILL.md) | Follow the workshop method step by step and choose the deliverable. |
| [`wordmark`](../wordmark/SKILL.md) | Build a wordmark from a licensed typeface and tune how it reads. |
| [`symbol`](../symbol/SKILL.md) | Build and test a standalone symbol, including app icons and favicons. |
| [`combination`](../combination/SKILL.md) | Compose symbol and name as a combination mark or an integrated mark. |
| [`type`](../type/SKILL.md) | Select typefaces, define hierarchies and produce the specimen. |
| [`brief`](../brief/SKILL.md) | Define the brief, the tier and the tests. |
| [`sketch`](../sketch/SKILL.md) | Write the obvious answer, then compare structurally different routes. |
| [`grid`](../grid/SKILL.md) | Build a dimensioned grid from one model. |
| [`refine`](../refine/SKILL.md) | Adjust curves, terminals, counters, overshoot and the reversed variant. |
| [`svg`](../svg/SKILL.md) | Prepare SVG masters and `brand.json`, render them and run the checker. |
| [`system`](../system/SKILL.md) | Define lockups, clear space, value matrix, typography and applications. |
| [`manual`](../manual/SKILL.md) | Produce the usage manual, misuse page and delivery matrix, delivered as a tested PDF (`scripts/build_manual.py`, `scripts/check_pdf.py`) with its editable Markdown. |
| [`check`](../check/SKILL.md) | Critique and verify a delivery kit. |
| [`status`](../status/SKILL.md) | See what exists, what is missing and how to resume the project. |

**Examples** (Codex syntax; use `/inkset:` in Claude Code or name the skill file elsewhere)

- `$inkset:logo Roque. Integrate the initial into the name and deliver the icon separately.`
- `$inkset:new A detailed crest for the Villanueva rowing club, with a favicon.`
- `$inkset:grid Document this SVG and mark its optical corrections.`
- `$inkset:manual Umbral Sur, A4 PDF for the sign maker and the social media volunteer.`

**Read as you need them.**
- [Workshop method](../../references/workshop-method.md) · [Critique](../../references/critique.md) · [Detailed SVG](../../references/detailed-svg.md) · [Small sizes](../../references/small-sizes.md) · [Manual rules](../../references/manual-rules.md) · [Manuals](../../references/manuals.md) · [Colour](../../references/colour.md) · [Typography](../../references/typography.md) · [Design principles](../../references/design-principles.md) · [Type sources](../../references/type-sources.md) · [Geometry](../../references/geometry.md) · [SVG recipes](../../references/svg.md)
