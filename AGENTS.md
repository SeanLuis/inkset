# Inkset for coding agents

This repository ships **Inkset**, a set of agent skills for designing logos, building SVG masters and writing identity manuals. Any agent that can read Markdown and run Python 3 can use it: Codex, Claude Code, Devin, Cursor, Gemini CLI, Aider, Windsurf and others.

## How to use the skills

Each skill is one file: `plugins/inkset/skills/<name>/SKILL.md`. When the user asks for identity work, open the matching skill and follow its numbered steps in this session. Start with `plugins/inkset/skills/help/SKILL.md` when unsure which one applies.

| The user asks for | Open |
| --- | --- |
| A full identity, or "a brand" | `skills/new/SKILL.md` |
| A logo | `skills/logo/SKILL.md` (it routes to wordmark, symbol or combination) |
| A detailed SVG, emblem, crest or illustrated mark | `skills/new/SKILL.md`, then `references/detailed-svg.md` |
| A brand manual or guidelines | `skills/manual/SKILL.md` |
| A review of existing logo files | `skills/check/SKILL.md` |
| To learn the process | `skills/method/SKILL.md` |

Paths above are relative to `plugins/inkset/`.

## Rules that apply to every skill

- Read the references a skill links to before drawing; they hold the measurable rules.
- Write SVG by generator (one model of constants, many outputs), not by hand-editing coordinates in several files.
- Render what you make and look at it: `python3 plugins/inkset/scripts/check_svg.py FILE.svg --render --sheet out.png`, then open the PNG. A clean checker run is a floor, not approval.
- Avoid the generic patterns listed in `plugins/inkset/references/critique.md`.
- Keep the user's names exactly as given. Label your own choices as proposals; never claim an approval or a physical test that did not happen.

## Checks before you finish

```sh
python3 plugins/inkset/scripts/check_svg.py path/to/*.svg
python3 plugins/inkset/scripts/check_links.py plugins/inkset
python3 -m unittest discover plugins/inkset/scripts/tests
```
