---
name: status
description: Reviews the files of an identity project and recommends the Inkset command that will move it forward.
---

# Check a project's status

**Invoke:** `$inkset:status [path]` in Codex, `/inkset:status [path]` in Claude Code, or ask your agent to follow `skills/status/SKILL.md`.

Review the project at the given path, or the current project. Read the project sheet if there is one, the manual's table of contents and the linked files. If there are several brands and the context does not identify one, list their names so the user can choose.

Return a short table with item, status and evidence. Distinguish existing files from documented approvals. Name the first pending step and the specific command to resume it. If only the status was requested, the operation is read-only.

**Read as you need them.**
- [Project sheet](../../templates/project-sheet.md): the fields a complete project fills in
- [Manual template](../../templates/manual.md): the sections a finished manual has
