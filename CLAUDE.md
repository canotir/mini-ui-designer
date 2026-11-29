# CLAUDE.md – mini-ui

Read this file before you start a task. It contains the rules for agents in this repository.

## Overview
mini-ui is a jelk package: Mini UI Designer, a UI designer in one HTML file, plus a skill. The page stores a multi-page UI design (page trees, one shared style, components, comments) in the project database of a claude.ai artifact.

## Structure
- `artifact/index.html`: the full page (HTML, CSS and JavaScript). The block `<script id="mui-core">` holds the pure code: data model constants, validators, style compiler and exporter. It uses no DOM. The second script is the editor.
- `claude/mui-export.js`: runs the core block in Node and writes the export files (Node.js standard library only).
- `claude/integration.md`: data model and procedures for Claude in a project. `claude/data-notes.md`: changes of the data format.
- `skill/SKILL.md`: the Claude skill `/mini-ui` that creates, opens, lists, reviews and exports Mini UI Designer artifacts. jelk installs and updates the page and the skill as one package. The skill never updates an artifact or itself.
- `jelk.json`: the package manifest for jelk.
- `tests/`: browser tests, database mock, export and package tests, screenshot script.
- `docs/specification.md`: the specification. `docs/screenshots/`: the pictures in the README.

## Hardware
None.

## Commands
- Run: open `artifact/index.html` in a browser (browser-only mode, no database).
- Browser tests: `python3 tests/run_all.py`, or one file of `tests/test_*.py` (need Playwright for Python and Chrome; `CHROME` sets the browser path).
- Package checks: `python3 tests/test_package.py` (set `JELK_REPO` to a clone of `canotir/jelk-repo` for the full jelk check).
- Screenshots: `python3 tests/make_screenshots.py`.
- Export of a state file: `node claude/mui-export.js artifact/index.html STATE.json OUT/`.
- Build: none.

## Tools
- Languages: HTML, CSS, JavaScript (ES2020, no framework, no build step), Python 3 for tests (standard library and Playwright only).
- Formatter and linter: none at this time.
- Tests: the Python scripts in `tests/`.
- Branch model: `main` plus `dev`. Work on `dev` (owner decision 2026-11-28).
- Version scheme: Semantic Versioning (MAJOR.MINOR.PATCH), tags `vX.Y.Z`.

## Project rules
- Keep the page in one file. Do not add external code, fonts or images.
- Keep the core block free of DOM use. The page and `claude/mui-export.js` must give the same export. Run `tests/test_export.py`.
- Write all data from the database with `textContent` or attributes in the editor, and with `escHtml` in the export, never as HTML.
- Look up the tables (`NODE_TYPES`, props, CSS properties) with own keys only (`own`, `typeSpec`).
- After a change of the page, run `python3 tests/make_screenshots.py` and examine the pictures before you commit them.
- Do not put artifact IDs, links or personal data into the repository.
- Change `claude/integration.md` and `docs/specification.md` when you change the data model or the behaviour of the page. Add an entry to `claude/data-notes.md` for each change of the data format.

## Release
The version number is in these locations. Change all of them for each release.

| File | Location | Example |
|------|----------|---------|
| `artifact/index.html` | `<meta name="jelk-package" content="mini-ui@…">` (line 6), `<meta name="mini-ui-version">` (line 7), the header comment (line 10) and `const APP_VERSION` | `mini-ui@0.1.0` |
| `jelk.json` | Field `version` | `"version": "0.1.0"` |
| `skill/SKILL.md` | Lines `Skill version: …` and `Jelk-package: mini-ui@…`. Change them for each release, also if the skill did not change. | `Skill version: 0.1.0` |
| `claude/integration.md` | Line `Version: …` | `Version: 0.1.0.` |
| `claude/data-notes.md` | Heading of the version | `## 0.1.0` |
| `CHANGELOG.md` | New heading at the top | `## 0.1.0 – 2026-11-28` |
| `README.md` | Line `Status: version …` | `version 0.1.0` |
| `docs/specification.md` | Line `Version: …` | `Version: 0.1.0.` |

On the `dev` branch, the versions have the suffix `-dev` (for example `0.2.0-dev`). For a release, remove the suffix before you merge into `main`. The skill uses only release tags, so it never installs a branch.

Procedure:

1. Change the version in all locations in the table.
2. Make sure that the commands in `skill/SKILL.md` and in `README.md` agree.
3. To find old version numbers, run `grep -rn "0\.1\.0" README.md jelk.json claude skill artifact docs` (use the old version).
4. Run all tests. Commit. Get approval, then push.
5. The owner creates the release and the tag on GitHub, with the target `main`. The tag must point to the commit that contains the new version numbers. The git proxy of Claude sessions blocks tag pushes.
6. jelk registry entry: in `canotir/jelk-repo`, a separate change with its own approval. The repository must be public first, because jelk fetches without credentials.

## Deviations
- This repository has no GLOBAL_AGENTS.md and no separate AGENTS.md. All agent rules are in this file, as in Mini Code and mini-spice.
- `docs/screenshots/*.png` are generated binary files in the repository. Reason: the owner wants screenshots in the README. Keep each file under 250 KB.
- `artifact/index.html` is above 100 KB (jelk shows a size warning). Mini Code has the same warning.
- The exported page script uses `location.assign` for button links. It runs only in an exported design, never in the editor.
- jelk flags `page: external URL www.w3.org`: the SVG namespace `http://www.w3.org/2000/svg` of the icons. It is an identifier for `createElementNS` and the exported SVG; the page loads nothing from it.
