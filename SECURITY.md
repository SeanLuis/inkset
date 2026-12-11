# Security policy

Inkset is a set of Markdown skills and Python scripts that run on your machine. The scripts read SVG files and, optionally, start a local headless Chrome to render them. They make no network calls of their own.

## Reporting a vulnerability

Do not open a public issue. Report privately through **GitHub's "Report a vulnerability"** button on this repository's Security tab (private security advisory). Include:

- the affected file or script, and the version or commit;
- the steps to reproduce, with a minimal file if one is needed;
- what an attacker could do.

You will get an answer within 7 days. Please allow time for a fix before disclosing it publicly.

## Scope

- In scope: `plugins/inkset/scripts/` (for example, a crafted SVG that makes the checker read or write outside the paths it was given) and instructions in the skills that could lead an agent to run unsafe commands.
- Out of scope: the agents themselves (Claude Code, Codex and others), Chrome, and third-party services.
