# Mini UI Designer

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human.

A UI designer in one HTML file. It runs in a browser, or as a claude.ai artifact with a project database. Claude makes a first draft. You select elements from a picker, place, move and delete them on a canvas, style them, and comment on them. Claude reads the comments and answers them.

Status: **0.1.0-dev, milestones 1–7 of 7**.

## Concept

- **Layout and design are separate.** Each page is a tree of elements (structure and text only). One shared style document holds the tokens and rules for all pages.
- **Multi-page.** All pages use the same design and the same components.
- **Flow layout.** Stacks, rows and grids. A "free frame" places its children with x and y.
- **Safe rendering.** The page renders only known element types, props and CSS properties. Text never goes into the page as HTML.

The data model is in [`docs/data-model.md`](docs/data-model.md).

## Setup

- **Browser:** open `index.html`. The design goes into `localStorage` of that browser.
- **Export without a browser:** `node tools/mui-export.js index.html state.json out/` (Node.js, no packages). `state.json` holds the database documents: `{"docs": {"<path>": <data>}}`.
- **claude.ai artifact (jelk):** after the first release, install the package with `/jelk install mini-ui`. Then use the skill:

| Command | Action |
|---|---|
| `/mini-ui new` | Make a new Mini UI Designer artifact, with a first draft by Claude if you want one. |
| `/mini-ui open` | Continue the work in one artifact. |
| `/mini-ui list` | Show your Mini UI Designer artifacts. |
| `/mini-ui review` | Claude works on the open comments that wait for Claude. |
| `/mini-ui export` | Claude exports the design as files, as one prototype file, or into a Mini Code project. |

jelk updates the page and the skill together (`/jelk update mini-ui`).
- **claude.ai artifact (by hand):** publish `index.html` as an artifact, and declare the capabilities `{"db": {"rules": [{"path": "", "read": "view", "write": "owner"}]}, "user": {}}`.

## Use

| Task | How |
|---|---|
| Start | Ask Claude for a first draft, add a page (**Pages › + Add**), or click **Load sample design**. |
| Select | Click an element on the canvas or in **Layers**. **Esc** selects the parent. |
| Add | Click an item in **Add**: it goes into the selected container, or after the selected element. Or drag it onto the canvas. |
| Move | Drag an element. A line shows the drop place. In a free frame, the drop place sets x and y. **Alt+↑/↓** moves it earlier or later. Arrow keys move a free-frame child by 1 px (**Shift**: 10 px). |
| Delete, duplicate | **Del**, **Ctrl+D**, or the buttons in **Inspect**. |
| Undo | **Ctrl+Z**, redo **Ctrl+Shift+Z**. Comments are not part of undo. |
| Edit | **Inspect**: text and other props, classes, frame position. |
| Style | **Style**: rules for the type and the classes of the selection, tokens, or all style data as JSON. |
| Components | Select an element, then **Make component**. Place it from **Components**. **Edit** changes it on all pages. |
| Comment | **Comment** in the toolbar: click an element, or drag over an area, then write the comment. Without the mode: select an element, then use the **Comments** tab. A pin shows each open comment on the canvas. **Resolve** closes a comment; **Open / Resolved / All** filters the list. |
| Preview | **Preview**: click links and buttons to go to their target pages. |
| Viewport | Fill, 360 px, 768 px or 1280 px. |
| Free frame units | Select the frame, then **Child x and width in**: px, or % of the frame width. % follows the viewport width. y and height stay in px. |
| Light and dark | The editor follows your system setting. **Dark** in the toolbar shows the design in dark mode; the token list then edits the dark values. Add a **Theme switch** to the menu bar of your design: in Preview it switches the mode. |
| Problems | The list shows all data that the page did not accept. |
| Export | **Export** in the toolbar: a single-file prototype (`prototype.html`, the pages switch with the links), or `index.html` + one file for each other page + `style.css`. Copy or Download each file (in claude.ai, Download can be blocked). For a Mini Code project, use `/mini-ui export`. |

## Milestones

| # | Content | Status |
|---|---|---|
| 1 | Data model, validator, renderer, pages | ✅ |
| 2 | Picker, select, add, delete, move, layer tree, undo | ✅ |
| 3 | Inspector, style panel, components | ✅ |
| 4 | Comments attached to elements | ✅ |
| 5 | Page links and preview mode | ✅ |
| 6 | `/mini-ui` skill and jelk package (`jelk.json`, `skills/mini-ui/SKILL.md`) | ✅ (registry entry after the first release) |
| 7 | Export: HTML + CSS, single-file prototype, Mini Code (`tools/mui-export.js`) | ✅ |

## Tests

No tests in the repository yet.

## License

MIT. See [`LICENSE`](LICENSE). No external code, fonts or images.

## AI disclosure

This project is developed with AI support (Claude, Anthropic). A human examines all changes.
