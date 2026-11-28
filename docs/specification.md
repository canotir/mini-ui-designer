# Mini UI Designer: specification

Version: 0.1.0-dev. Date: 2026-11-28.

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

Mini UI Designer is a jelk package (`mini-ui`): one HTML page that is a UI designer, plus a skill. The page keeps a multi-page UI design in the artifact's project database. This document describes the goal, the design decisions, the behaviour of the page and the milestones. `claude/integration.md` contains the data model and the rules that Claude uses in a project. If the two documents do not agree, the code and `claude/integration.md` are correct.

## Design decisions

Owner decisions of 2026-11-28:

| # | Topic | Decision |
|---|---|---|
| 1 | Layout model | Flow layout (stack, row, grid; drag to reorder) plus an optional free frame with x and y. |
| 2 | Layout and design | Separate. Page trees hold structure and text; one shared `ui/style` holds all look (tokens, type rules, class rules). |
| 3 | Shared parts | Components: defined once, placed as instances. No overrides for each instance. |
| 4 | Page links | A `target` prop on buttons and links. Preview mode follows the links. |
| 5 | Export | HTML + CSS files, a single-file prototype, and a Mini Code project through the skill. |
| 6 | Reuse | Copy and adapt Mini Code parts (comments, collaboration ideas) into the single file. |
| 7 | Names | Repository `canotir/mini-ui-designer`, package and skill `mini-ui`. Layout as in mini-spice. |
| 8 | Free-frame units | For each frame `px` or `pct`: x and width in px or in % of the frame width. y and height stay in px. |
| 9 | Light and dark | The editor follows the system setting. The design has a manual switch: a Dark switch in the editor toolbar, dark token values, and a `themeswitch` element for the menu bar of the design. The export keeps both modes. |
| 10 | Drag | A copy of the dragged element follows the cursor. |
| 11 | Comments | Comment mode: a comment on an element or on a marked area. Filters Open, Resolved, All. |

## 1 Goal and scope

Claude makes a first draft of a UI design. The user selects elements from a picker, places, moves and deletes them on a canvas, styles them, and comments on them. Claude reads the comments and answers them. Version 1 has these functions:

- A canvas with 16 element types (section 3) in a shadow root, and the viewport widths Fill, 360 px, 768 px and 1280 px.
- Several pages with one shared design and shared components.
- Editing with the mouse and the keyboard, a layer tree, an inspector, a style panel, undo and redo.
- Comments on elements, areas and pages, with replies and "waiting for".
- Light and dark mode, preview mode with page links.
- Export as files or as one prototype file, in the page and in Node.
- Database sync, read-only mode for an unknown data model, and a browser-only mode without a database.

Not in version 1: overrides for component instances, responsive rules for each viewport, images from files or URLs, forms that send data, a code export to a framework.

## 2 Package

| Path | Content |
|---|---|
| `artifact/index.html` | The page. `<script id="mui-core">`: pure code (data model constants, validators, style compiler, exporter). The second script: the editor. |
| `claude/integration.md` | Data model and procedures for Claude. |
| `claude/data-notes.md` | Changes of the data format. |
| `claude/mui-export.js` | Runs the core block in Node and writes the export files. |
| `skill/SKILL.md` | The skill `/mini-ui`. |
| `jelk.json` | The manifest. Capabilities: `{"db": {"rules": [{"path": "", "read": "view", "write": "owner"}]}, "user": {}}`. |

The page carries `<meta name="jelk-package" content="mini-ui@<version>">` in line 6.

## 3 Data model

Data model version 1. The full rules are in `claude/integration.md`, sections 2 to 7.

| Path | Content |
|---|---|
| `meta/schema` | `{version: 1}` |
| `ui/style` | `tokens`, `dark`, `types`, `classes` |
| `ui/components` | `{items: {k_<id>: {name, root}}}` |
| `ui/pages` | `{order, items}` |
| `pages/<p_id>` | `{root, rev, by, at}` |
| `comments/<c_id>` | One comment with replies |

Element types: `stack`, `row`, `grid`, `frame`, `card`, `nav`, `list`, `heading`, `text`, `button`, `link`, `input`, `image`, `divider`, `themeswitch`, `instance`.

Safety rules of the page:

- It renders only the element types, props, CSS properties and value characters of the whitelist. All other data goes to the Problems list.
- All lookups in the tables use own keys only.
- Text goes into the editor with `textContent`, and into the export with HTML escaping.
- One page shows at most 20000 elements after the components are expanded.

## 4 Page behaviour

### 4.1 Layout of the editor

- Top bar: name, version, mode (artifact, browser, memory), status.
- Left panel: pages, picker (Add), components, layers, problems.
- Center: toolbar (viewports, Undo, Redo, Comment, Dark, Preview, Export) and the canvas.
- Right panel: tabs Inspect, Style, Comments.
- Below 1100 px the right panel goes below the canvas; below 640 px all panels stack.

### 4.2 Editing

- Click to select. `Esc` selects the parent. The root does not move and cannot be deleted.
- Picker: a click adds into the selected container or after the selected element; a drag drops at the line that the canvas shows. A copy of the element follows the cursor; the original stays dimmed.
- Drop rules: into a container (index from the pointer position), before or after an element (edge zones of 8 px), at x and y in a free frame. A child moved inside its own frame stays in it.
- Keys: `Del`, `Ctrl+D`, `Alt+↑/↓`, arrows in a free frame (1 px, `Shift` 10 px), `Ctrl+Z`, `Ctrl+Shift+Z`.
- Undo and redo cover the design documents. A step that changes several documents is one undo step, and its writes go out in order.
- The page writes one document at a time, only the newest state, and reads it back after the write. Edits wait until the shared documents are loaded.

### 4.3 Style

- Style tab: rules for the type and the classes of the selection, the tokens, and all style data as JSON.
- With Dark on, the token list edits the dark values.

### 4.4 Components

- Make a component from a selection; place it from the Components list; edit it in its own view. A component cannot contain itself.

### 4.5 Comments

- Comment mode: a click on an element, or a drag over an area. A pin on the canvas shows each open comment.
- Replies, resolve, reopen, delete. A new comment and a reply of the user wait for Claude.

### 4.6 Preview and theme

- Preview: buttons and links go to their target pages. A theme switch switches light and dark.

### 4.7 Export

- Export dialog: `prototype.html`, `style.css`, `index.html` and one file for each other page. Copy and Download for each file.
- The export uses the same core as `claude/mui-export.js`. The output of the two is the same.

## 5 Rules for Claude

`claude/integration.md` (rules, data model, first draft, comments) and `skill/SKILL.md` (procedures of the skill).

## 6 Skill `/mini-ui`

Commands `new`, `open`, `list`, `review`, `export`. Updates only through jelk (`/jelk update mini-ui`). The skill uses only release tags.

## 7 Milestones and tests

| # | Content | State |
|---|---|---|
| M1 | Data model, validator, renderer, pages | done |
| M2 | Picker, select, add, delete, move, layer tree, undo | done |
| M3 | Inspector, style panel, components | done |
| M4 | Comments on elements and areas | done |
| M5 | Page links and preview mode | done |
| M6 | Skill and jelk package | done |
| M7 | Export | done |

Tests: `tests/run_all.py` runs the package check and the browser tests with a mock database (Playwright, Chrome). Three clean-context reviews were done during development; their findings are covered by `test_safety.py`, `test_theme.py`, `test_comments.py` and `test_export_limits.py`.

## 8 Design notes and open points

- The page is above 100 KB. jelk shows a size warning, as for Mini Code.
- Not tested: the real claude.ai database, touch input, browsers other than Chrome.
- Release: remove `-dev`, merge into `main`, tag (owner), make the repository public, then the jelk registry entry.
