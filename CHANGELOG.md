# Changelog

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

## 0.1.0-dev – unreleased

The first version. It contains the milestones M1 to M7: the page, the data model, the skill, the jelk package and the export.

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
- Limit of 20000 elements for one page after the components are expanded, on the canvas and in the export.
- Skill command `/mini-ui export`: files, prototype, or a Mini Code project through the `/mini-code` skill.
