# CLAUDE.md – mini-ui

Read this file before you start a task. It contains the rules for agents in this repository.

## Overview
mini-ui is a jelk package: one Claude skill that contains Mini UI Designer, a UI designer in one HTML file. The page stores a multi-page UI design (page trees, one shared style, components, comments) in the project database of a claude.ai artifact.

## Structure
The repository follows the jelk package layout 2 (`docs/package-layout.md` in `canotir/jelk`).
- `skill/mini-ui/`: the skill folder. The installer prompt zips exactly this folder. Put no other files into it. `tests/test_package.py` checks the file list.
  - `SKILL.md`: the skill `/mini-ui` (new, open, list, update, review, export).
  - `assets/index.html`: the full page (HTML, CSS and JavaScript). The block `<script id="mui-core">` holds the pure code: data model constants, validators, style compiler and exporter. It uses no DOM. The second script is the editor.
  - `references/integration.md`: data model and procedures for Claude in a project. `references/data-notes.md`: changes of the data format.
  - `scripts/mui-export.js`: runs the core block in Node and writes the export files (Node.js standard library only).
  - `scripts/page_check.py`: the shared page script of all jelk packages. Do not change it here. Change it in all four repositories together.
- `tests/`: browser tests, database mock, export and package tests, screenshot script.
- `docs/specification.md`: the specification. `docs/screenshots/`: the pictures in the README.

## Hardware
None.

## Commands
- Run: open `skill/mini-ui/assets/index.html` in a browser (browser-only mode, no database).
- Browser tests: `python3 tests/run_all.py`, or one file of `tests/test_*.py` (need Playwright for Python and Chrome; `CHROME` sets the browser path).
- Package checks: `python3 tests/test_package.py`.
- Page script: `python3 skill/mini-ui/scripts/page_check.py`.
- Screenshots: `python3 tests/make_screenshots.py`.
- Export of a state file: `node skill/mini-ui/scripts/mui-export.js skill/mini-ui/assets/index.html STATE.json OUT/`.
- Build: none.

## Tools
- Languages: HTML, CSS, JavaScript (ES2020, no framework, no build step), Python 3 for tests (standard library and Playwright only).
- Formatter and linter: none at this time.
- Tests: the Python scripts in `tests/`.
- Branch model: `main` plus `dev`. Work on `dev` (owner decision 2026-11-28).
- Version scheme: Semantic Versioning (MAJOR.MINOR.PATCH), tags `vX.Y.Z`.

## Project rules
- Keep the page in one file. Do not add external code, fonts or images.
- Keep the core block free of DOM use. The page and `scripts/mui-export.js` must give the same export. Run `tests/test_export.py`.
- Write all data from the database with `textContent` or attributes in the editor, and with `escHtml` in the export, never as HTML.
- Look up the tables (`NODE_TYPES`, props, CSS properties) with own keys only (`own`, `typeSpec`).
- After a change of the page, run `python3 tests/make_screenshots.py` and examine the pictures before you commit them.
- Do not put artifact IDs, links or personal data into the repository.
- Change `references/integration.md` and `docs/specification.md` when you change the data model or the behaviour of the page. Add an entry to `references/data-notes.md` for each change of the data format.

## Release
The version number is in these locations. Change all of them for each release.

| File | Location | Example |
|------|----------|---------|
| `skill/mini-ui/assets/index.html` | `<meta name="jelk-package" content="mini-ui@…">` (line 6), `<meta name="mini-ui-version">` (line 7), the header comment (line 10) and `const APP_VERSION` | `mini-ui@0.2.0` |
| `skill/mini-ui/SKILL.md` | Line `Jelk-package: mini-ui@…`. Change it for each release, also if the skill did not change. | `Jelk-package: mini-ui@0.2.0` |
| `skill/mini-ui/references/integration.md` | Line `Version: …` | `Version: 0.2.0.` |
| `skill/mini-ui/references/data-notes.md` | Heading of the version | `## 0.2.0` |
| `CHANGELOG.md` | New heading at the top | `## 0.2.0 – 2026-12-06` |
| `README.md` | Line `Status: version …` | `version 0.2.0` |
| `docs/specification.md` | Line `Version: …` | `Version: 0.2.0.` |

The installer prompt in the README has no version number: it takes the newest release tag.

On the `dev` branch, the versions have the suffix `-dev` (for example `0.2.0-dev`). For a release, remove the suffix before you merge into `main`. The installer prompt uses only release tags, so it never installs a branch.

Procedure:

1. Change the version in all locations in the table.
2. Make sure that the commands in `skill/mini-ui/SKILL.md` and in the section "Skill commands" of `README.md` agree.
3. To find old version numbers, run `grep -rn "0\.1\.0" README.md skill docs` (use the old version).
4. Run all tests (`python3 tests/run_all.py`). Commit. Get approval, then push.
5. The owner creates the release and the tag on GitHub, with the target `main`. The tag must point to the commit that contains the new version numbers. The git proxy of Claude sessions blocks tag pushes.

## Deviations
- This repository has no GLOBAL_AGENTS.md and no separate AGENTS.md. All agent rules are in this file, as in Mini Code and mini-spice.
- `docs/screenshots/*.png` are generated binary files in the repository. Reason: the owner wants screenshots in the README. Keep each file under 250 KB.
- `skill/mini-ui/assets/index.html` is above 100 KB. The publish tool makes Claude read the full file. Mini Code has the same limit.
- The exported page script uses `location.assign` for button links. It runs only in an exported design, never in the editor.
- The page contains the URL `www.w3.org`: the SVG namespace `http://www.w3.org/2000/svg` of the icons. It is an identifier for `createElementNS` and the exported SVG; the page loads nothing from it.
