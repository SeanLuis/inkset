# Contributing to Inkset

Thanks for helping. Inkset is source-available (see [`LICENSING.md`](LICENSING.md)), so contributions follow a few rules that keep the project in one piece.

## Before you start

- **Open an issue first** for anything larger than a typo: a new skill, a new reference, a change to the checker or a new example. Say what problem it solves and how you will test it.
- **Bug reports** need the command or skill used, the agent (Claude Code, Codex, other), what you expected and what happened. For the checker, attach the SVG file and the full output.

## How the repository works

Read [`AGENTS.md`](AGENTS.md) first. The rules that matter most:

- Content in the repository is in **English**: skills, references, examples and commit messages.
- SVG is written **by a generator**: one model of constants, many outputs. Do not hand-edit coordinates in several files.
- **Render what you make and look at it.** A clean checker run is a floor, not an approval.
- Avoid the generic patterns listed in `plugins/inkset/references/critique.md`.
- **Never claim a test that did not happen**: printing, embossing, a user test or a trademark search.
- Do not add third-party assets (fonts, images, audio, logos of real companies) without a licence that allows redistribution. Name the source and licence in [`NOTICE`](NOTICE).

## Checks before a pull request

```sh
python3 plugins/inkset/scripts/check_svg.py path/to/*.svg
python3 plugins/inkset/scripts/check_links.py plugins/inkset
python3 -m unittest discover plugins/inkset/scripts/tests
```

If you change an example, run its `generate.py` and commit the regenerated files.

## Pull requests

- One topic per pull request, with a short description of what changed and how you checked it.
- Every pull request is reviewed by the code owner (see [`.github/CODEOWNERS`](.github/CODEOWNERS)) before it is merged.

## Licence of contributions

By opening a pull request, you confirm that:

1. the contribution is your own work, or you have the right to submit it;
2. you grant the maintainer (Sean Rodriguez, [SeanLuis](https://github.com/SeanLuis)) a perpetual, worldwide, irrevocable, royalty-free licence to use, modify, sublicense and distribute your contribution as part of Inkset, under the current licence or any future one;
3. you keep the copyright in your contribution.

This grant is what allows a source-available project to accept outside work. Without it, the pull request cannot be merged.

## Conduct

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).
