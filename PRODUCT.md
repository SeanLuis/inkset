# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS (plus a little vanilla JS) in `docs/`, served by GitHub Pages from `main`. No build step. Chosen by the user on 2026-12-11.

## Users

Designers and developers who already work with a coding agent (Claude Code, Codex, Cursor, Devin, Gemini CLI, Aider and others) and need a logo, an SVG master set or an identity manual. They arrive from GitHub, Product Hunt or a shared link and decide in a few seconds whether to install.

## Product Purpose

Inkset is a set of Markdown agent skills that make a coding agent follow the working method of an identity studio: brief, explore, grid, refine, SVG, system, manual and a final check. Each step has a measurable test and stops for the user's approval. Success: the agent delivers marks that are not the sector's obvious answer, SVG masters that pass a checker, and a manual someone else can apply without asking.

## Positioning

Process and tests, not a generator. One model of constants drives every master, construction sheet and manual figure, so the measurements on the sheet are the real ones. An SVG checker renders marks at 16, 24 and 32 px and finds closing counters. Works with any agent that reads Markdown.

## Operating Context

Installed from GitHub: `/plugin marketplace add SeanLuis/inkset` then `/plugin install inkset@inkset` in Claude Code; `codex plugin marketplace add SeanLuis/inkset` in Codex; `git clone` for other agents. 17 skills (`/inkset:new`, `logo`, `wordmark`, `symbol`, `manual`, `check`…). Python 3 scripts; headless Chrome optional for renders.

## Capabilities and Constraints

- Free to install and use, including client work. **Source-available (PolyForm Internal Use 1.0.0), never "open source".**
- Physical tests (thermal print, embossing, press colour, real devices, trademark clearance) were never done; never claim them.
- QR codes and barcodes in the examples are placeholders.
- DALBOR's stage 8 (PDF manual) is not done.

## Brand Commitments

- Name: Inkset. Wordmark: Archivo 800 outlines, −45/1000 em tracking (`assets/brand/inkset-wordmark.svg`, reversed variant). Keep it at least 24 px tall.
- All public content in English.
- The promo film sets the incumbent world: ink `#0B0C0D`, paper `#F3F3EF`, electric blue `#2E5BFF`, Archivo 400/800, construction lines.

## Evidence on Hand

- Promo film: `examples/process-video/renders/inkset-promo-24fps.mp4`, YouTube https://youtu.be/SmWw7IuXUNI; stills in `assets/readme/`.
- Fictional example identities with generators, masters and manuals: HANDOFF, DALBOR, Sietedientes, Viraje, Banco Vadal, OXBOW, Lido Brava, Tessera, Ostra, Umbral Sur, Kerv.
- No customers, testimonials, usage numbers or press. Do not invent them.
- Product Hunt launch scheduled 2026-12-12.

## Product Principles

1. Show the method working, not adjectives about it.
2. Every claim must be checkable in the repository.
3. Say what Inkset does not do.
4. Any agent, not one vendor.
