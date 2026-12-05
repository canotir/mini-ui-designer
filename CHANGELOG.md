# Changelog

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

## 1.0.0 – 2026-12-05

The version goes to 1.0.0 for all four jelk packages at the same time (owner decision 2026-12-05). The new package layout is the first stable layout.

### Changed
- New layout (jelk package layout 2): the skill folder `skill/mini-ui/` contains the skill, the page (`assets/index.html`), the rules for Claude (`references/`), the export tool (`scripts/mui-export.js`) and the page script (`scripts/page_check.py`). Moved from `artifact/`, `claude/` and `skill/SKILL.md`.
- The skill publishes the page from its own folder and uses its own export tool. It does not clone the repository.
- README: the new section "Install or update" has a one-prompt installer. The section "Skill commands" has the command table.
- Skill description: at most 200 characters (limit of claude.ai).
- `tests/test_package.py` checks the skill folder, the versions, the skill file and the README. It no longer uses the jelk registry tools.

### Added
- `/mini-ui update`: updates the selected older pages to the version of the skill. It asks before each page. After the publish, it compares the page on claude.ai with its own file. The data stays.
- `scripts/page_check.py`: prints the version and the SHA-256 of the page, compares them with a published page, and makes the copy for the publish tool.

### Removed
- `jelk.json`. jelk no longer installs or updates packages.
- The skill line `Skill version`. The line `Jelk-package` is the only version of the skill.
- The publish label `jelk:mini-ui@X.Y.Z`. The label is now `mini-ui@X.Y.Z`.

## 0.1.0 – 2026-11-29

The first release. It contains the milestones M1 to M20: the page, the data model, the skill, the jelk package, the export, direct editing on the canvas, the editor layout and the UX rounds.

### Added

- UI designer in one HTML file. Runs as a claude.ai artifact with a project database, or in a browser with `localStorage`.
- Data model version 1 (`claude/integration.md`): shared style (`ui/style`), components, page index, one document for each page tree, comments. Layout and design are separate.
- 16 node types: stack, row, grid, free frame, card, nav, list, heading, text, button, link, input, image, divider, theme switch, component instance.
- Whitelist validation of all data: node types, props, class and token names, CSS properties and CSS value characters. Text goes in as text only. Problems list.
- Canvas in a shadow root. Viewports Fill, 360 px, 768 px, 1280 px.
- Picker: click to add after the selection, or drag onto the canvas. A copy of the element follows the cursor during a drag; a line shows the drop place.
- Select, move, delete, duplicate, reorder. Layer tree. Keys: Del, Ctrl+D, Alt+arrows, arrows in a free frame, Esc, Ctrl+Z, Ctrl+Shift+Z.
- Free frames place children with x and y, in px or in % of the frame width.
- Pages: add, rename, duplicate, reorder, delete. Undo and redo, also for steps that change several documents. Multi-document steps write in order.
- Inspector: props, classes, frame position. Style panel: rules for the type and the classes of the selection, tokens, all style data as JSON.
- Light and dark: the editor follows the system setting. The canvas has a Dark switch and dark token values. A theme switch element switches the design in preview mode.
- Components: make from a selection, place, edit on all pages, rename, delete. A component cannot contain itself.
- Comments on an element, an area or a page. Comment mode in the toolbar. Pins on the canvas. Replies, resolve, reopen, delete, "waiting for". Filters Open, Resolved, All.
- Page links (`target`) and preview mode that follows them.
- Read-only mode for an unknown data model version.
- Skill `/mini-ui` (`skill/SKILL.md`) with `new`, `open`, `list` and `review`. Updates go only through jelk: `/mini-ui update` and `/mini-ui update-skill` tell the user to use `/jelk update mini-ui`.
- jelk manifest `jelk.json`.
- Repository layout as in mini-spice: `artifact/`, `skill/`, `claude/` (integration, data notes, export tool), `docs/specification.md`, `docs/screenshots/`, `tests/`, `CLAUDE.md`, `NOTICE.md`.
- Tests (`tests/run_all.py`): package checks, and browser tests with a mock database for the page, editing, safety, light and dark mode, comments and export.
- Export (M7): Export dialog with a single-file prototype and HTML + CSS files (Copy, Download). The exported design keeps light and dark mode: the system setting, or the choice of the theme switch. `claude/mui-export.js` makes the same files in Node from the database documents. The pure code (data model, validators, style compiler, exporter) is in `<script id="mui-core">`.
- Multi-select (Shift or Ctrl + click, also in the layer tree): delete, duplicate, move, nudge and add or remove a class for all selected elements. Copy, cut and paste (`Ctrl+C`, `Ctrl+X`, `Ctrl+V`), also between pages and components. Wrap in a stack, row or card (`Ctrl+G`), unwrap (`Ctrl+Shift+G`). (M8)
- Text on the canvas: double-click or `Enter` edits the text, `Enter` saves, `Esc` cancels. Layout panel for containers: direction, gap, padding, alignment, wrap; it writes into the class rule of the container. Layer tree: rename, hide, lock, search. (M9)
- Element types `select`, `checkbox`, `radio`, `toggle`, `textarea`, `table`, `tabs`, `badge`, `icon` (own 16-icon set), `modal`. Starter blocks: navbar, hero, form, card list. (M10)
- Zoom 25–200 % (buttons, `Ctrl` + wheel, `Ctrl` + `+` `-` `0`), Fit, rulers, pan (`Space` + drag, middle button), snapping in free frames to an 8 px grid and to the edges of other children, with guide lines (`Alt`: no snapping). (M11)
- Changesets of Claude (`changesets/<id>`) and an Activity tab: summary, the changes for each document, Show, and Undo with a check for later changes. (M12)
- Consistency and alignment (M20): one header line, 28 px controls, rename in place, delete with an Undo message, one commit rule (one line: Enter; several lines: Ctrl/Cmd+Enter), the same actions for one or several elements, Problems as a panel of the icon bar, page actions in a ⋯ menu, dialogs with ×, Light/Dark switch in Style, icon buttons in lists, clearer empty states and terms.
- Page menu moved into the Layers panel ("Pages and layers"); a page button in the toolbar shows the current page and opens it (M19).
- UX milestones M15–M18: panel bar on the left with a VS Code-style icon bar, picker on the right; picker groups, search, type icons and hover cards with a live preview; Library with own templates (`ui/templates`, Save as template) and Detach; Guides panel with px or % guides, colors, presets and fine steps; Layers tree with collapse, drag and arrow keys; typed style controls with validation and scrubbing; align and distribute; Alt distances; viewport overflow label; full-screen preview; Activity before and after with local time; contrast and 24 px targets; keyboard selection on the canvas; shortcut sheet; delete toast with Undo.
- Direct manipulation (M14): selection and hover marks on an editor layer with a name and size label; 8 resize handles (Shift keeps the ratio, double-click fits the content); field `size` for elements in flow and a Size section in Inspect; a press inside the selected element drags it; marquee selection; x and y label during a free-frame drag.
- Editor layout: page drop-down with real buttons (Add, Rename, Duplicate, ↑, ↓, Delete); collapsible sections in the left bar; Layers as a tab in the right bar; resizable bars (drag, arrow keys, double-click for the default width); clearer borders and section headers; Preview and Export in the top bar. Viewport drop-down with common widths and a custom width. Guide lines from the rulers, saved in the page document (`guides`), with snapping, exact values and undo. (M13)
- Data model version 2. The page reads version 1 and writes version 2 at the first edit.
- Limit of 20000 elements for one page after the components are expanded, on the canvas and in the export.
- Skill command `/mini-ui export`: files, prototype, or a Mini Code project through the `/mini-code` skill.
