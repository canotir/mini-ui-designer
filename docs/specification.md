# Mini UI Designer: specification

Version: 0.2.0-dev. Date: 2026-12-05.

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

Mini UI Designer is a jelk package (`mini-ui`): one Claude skill that contains an HTML page, a UI designer. The page keeps a multi-page UI design in the artifact's project database. This document describes the goal, the design decisions, the behaviour of the page and the milestones. `references/integration.md` contains the data model and the rules that Claude uses in a project. If the two documents do not agree, the code and `references/integration.md` are correct.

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
| 12 | No minified build | The page stays readable and unminified (measured saving: small; the user does not notice it). |
| 13 | Feature set 2 | Multi-select and clipboard, wrap and unwrap, text on the canvas, layout panel, Claude's changes with undo, more element types, zoom and snapping, layer tools, starter blocks (M8–M12). Not now: persistent history, image upload, breakpoints, accessibility check, variants, interactions, touch. |
| 14 | Layout panel | Writes into the class rule of the container (a new class if it has none), so that layout and design stay separate. |
| 15 | Data model 2 | New types, layer fields and changesets. The page reads version 1 and writes version 2 at the first edit; a page of version 1 then opens the design read-only. |
| 16 | Editor layout (superseded by 21 and 26) | Left bar: what you add (page drop-down with buttons, Add, Blocks, Components, Problems). Right bar: tabs Inspect, Layers, Style, Comments, Activity. Both bars resizable; sections collapsible. Preview and Export in the top bar. |
| 17 | Viewport | A drop-down with common widths and a custom width (200 to 4000 px). |
| 18 | Guides | Guide lines of the user, stored in the page document (`guides`), the same for all viewers and for Claude; undo works. A guide change is a change of the page document: Activity undo then skips that page for an earlier change of Claude (as for any later edit). |
| 19 | Size in flow layout | Per element, field `size` `{w, h}`: px, `"fill"` or missing (fit the content), as in Figma. Only this element changes; the export writes an inline style. Free-frame children keep their props `w_px`, `h_px`. |
| 20 | Picking (web-builder model) | A click selects the deepest element. A press inside the selected element (not a frame) drags the selected element; a click there selects the inner one. The background of the page root or of an unselected free frame, and the area beside the page, start a marquee. |
| 21 | Bars and icon bar | Left: the panel bar with a vertical icon bar (as in VS Code): Inspect, Pages and layers, Style, Guides, Comments, Activity, Problems. Right: the picker bar (Add, Library). |
| 22 | Library | Blocks and Components merged: Templates (built-in and own, `ui/templates`) insert a copy; Components insert a linked instance; "Save as template" and "Detach". |
| 23 | Guides with % and colors | A guide is px or % (it keeps its fraction at any viewport), with a color from a palette of 6; presets ¼ ⅓ ½ ⅔ ¾; a Guides panel to edit, adjust and delete. |
| 24 | Typed style values | Each value is checked by the core whitelist and by the browser (`CSS.supports`) before it is saved; a bad value shows a message and is not saved. |
| 25 | Full-screen preview | Preview hides all bars; Esc or "Exit preview" ends it and returns to the start page. |
| 26 | Pages in Layers | The page menu is at the top of the Layers panel ("Pages and layers"), as in Figma; the toolbar shows the current page. |
| 27 | Consistency (M20) | One header line (40 px) for all bars; controls 28 px (small 24 px); one rename pattern (in place, prefilled); one delete pattern (no question where Undo restores it, a message with Undo; a question only for components and used tokens); one commit rule (one line: Enter or leaving saves, Esc cancels; several lines: Ctrl/Cmd+Enter or leaving saves, Enter is a new line); the same action groups for one or several elements; Problems as a panel of the icon bar with a count; dialogs with × in the header and the buttons in the footer; a ruler double-click opens the Guides panel; Style shows which token values it edits (Light or Dark). Structure kept (owner, 2026-11-29). |

## 1 Goal and scope

Claude makes a first draft of a UI design. The user selects elements from a picker, places, moves and deletes them on a canvas, styles them, and comments on them. Claude reads the comments and answers them. Version 1 has these functions:

- A canvas with 26 element types (section 3) in a shadow root. Viewport: Fill, common widths from 320 to 1920 px, or a custom width.
- Several pages with one shared design and shared components.
- Editing with the mouse and the keyboard, a layer tree, an inspector, a style panel, undo and redo.
- Comments on elements, areas and pages, with replies and "waiting for".
- Light and dark mode, preview mode with page links.
- Export as files or as one prototype file, in the page and in Node.
- Database sync, read-only mode for an unknown data model, and a browser-only mode without a database.

Not in version 1: overrides for component instances, responsive rules for each viewport, images from files or URLs, forms that send data, a code export to a framework.

## 2 Package

The repository layout follows the jelk package layout 2 (`docs/package-layout.md` in `canotir/jelk`). The skill folder is `skill/mini-ui/`; the installer zips this folder.

| Path in `skill/mini-ui/` | Content |
|---|---|
| `SKILL.md` | The skill `/mini-ui`. |
| `assets/index.html` | The page. `<script id="mui-core">`: pure code (data model constants, validators, style compiler, exporter). The second script: the editor. |
| `references/integration.md` | Data model and procedures for Claude. |
| `references/data-notes.md` | Changes of the data format. |
| `scripts/mui-export.js` | Runs the core block in Node and writes the export files. |
| `scripts/page_check.py` | The shared page script of jelk packages. |

The page carries `<meta name="jelk-package" content="mini-ui@<version>">` in line 6. `SKILL.md` carries the line `Jelk-package: mini-ui@<version>`. The two versions are always equal. Capabilities of the page: `{"db": {"rules": [{"path": "", "read": "view", "write": "owner"}]}, "user": {}}`.

## 3 Data model

Data model version 2. The full rules are in `references/integration.md`, sections 2 to 7 and 10.

| Path | Content |
|---|---|
| `meta/schema` | `{version: 1}` |
| `ui/style` | `tokens`, `dark`, `types`, `classes` |
| `ui/components` | `{items: {k_<id>: {name, root}}}` |
| `ui/templates` | `{items: {t_<id>: {name, root}}}`, optional: own templates (insert a copy) |
| `ui/pages` | `{order, items}` |
| `pages/<p_id>` | `{root, rev, by, at, guides?}`; `guides` `{x: [int], y: [int]}` is optional |
| `comments/<c_id>` | One comment with replies |
| `changesets/<cs_id>` | One change of Claude: documents before and after |

Element types: `stack`, `row`, `grid`, `frame`, `card`, `nav`, `list`, `heading`, `text`, `button`, `link`, `input`, `image`, `divider`, `themeswitch`, `instance`; since data model 2 also `select`, `checkbox`, `radio`, `toggle`, `textarea`, `table`, `tabs`, `badge`, `icon`, `modal`. Layer fields: `name`, `hidden`, `locked`; since M14 also `size` (data model 2, optional).

Safety rules of the page:

- It renders only the element types, props, CSS properties and value characters of the whitelist. All other data goes to the Problems list.
- All lookups in the tables use own keys only.
- Text goes into the editor with `textContent`, and into the export with HTML escaping.
- One page shows at most 20000 elements after the components are expanded.

## 4 Page behaviour

### 4.1 Layout of the editor

- Top bar: name, version, mode (artifact, browser, memory), status, Preview, Export.
- Left bar (panels, M15): a vertical icon bar (Inspect, Layers, Style, Guides, Comments, Activity; badges with the counts of open comments and changes; arrow keys move between the icons) and the selected panel with its title.
- Right bar (picker): sections Add (search, groups Layout, Content, Forms, type icons, one Tab stop with arrow keys), Library (Templates, Components). A click on a section header closes or opens it. Problems: a panel of the icon bar, with a red count badge (M20); page paths are shown as page names.
- Hover cards: on hover (350 ms) or keyboard focus, a card beside the picker shows the name, the group, a live preview in the current design (empty containers get sample content in the card only), a description and the settings.
- Center: toolbar (current page, viewport drop-down, zoom, Undo, Redo, Comment, Guides, ?, Dark), rulers and the canvas. Comment mode shows a banner over the canvas.
- Inspect: the layer name first, then type and id; the actions in groups Arrange (Move up, Move down, Select parent), Edit (Duplicate, Copy, Cut, Wrap, Unwrap, Detach), Reuse (Make or Edit component, Save as template, Add comment…), and Delete apart below a line. Several elements: the same groups; actions for one element only are off.
- Pages and layers (M19, icon Layers): on top the page menu (a drop-down, + to add a page, and ⋯ with Rename, Duplicate, Move up, Move down, Delete), below the layer tree of the page, as in Figma. The toolbar shows the current page (or component) as a button that opens this panel.
- Layers: an ARIA tree with collapse (▸ ▾), type icons, Hide and Lock icons, rename (double-click or F2), drag to reorder (before, after, or into a container), and the arrow keys (↑ ↓ move, → opens, ← closes or goes to the parent, Enter selects).
- Guides panel: the shown or hidden state (the toolbar Guides button switches it), Delete all; for each direction a field (px, %, or a fraction such as 1/3) with Add, presets ¼ ⅓ ½ ⅔ ¾, and a list with color, position (↑ ↓: 1 px or 0.1 %, Shift: 10 px or 1 %) and Delete. A row under the pointer marks its guide.
- Style: typed controls. Color: swatch, text and a token chooser. Lengths: text and a token chooser; a drag on the label changes the number (Shift: 10 steps). Fixed values and fonts: a drop-down and the text. A bad value shows a message and is not saved.
- Splitters between the bars and the canvas: drag (200 px to half the window; the canvas area keeps at least 320 px), arrow keys (16 px), `End` (widest), double-click or `Home` (default width: left 380 px, right 240 px). After a smaller window, the set width comes back when the window grows.
- Per viewer, in the browser storage: bar widths, closed sections, viewport, Guides on or off.
- Below 900 px the panel bar goes below the canvas (no splitters); below 640 px all bars stack.
- Accessibility: muted text at 4.5:1 or more, controls at least 24 px, a focusable canvas (Tab and Shift+Tab: next or previous element; Enter: into a container or edit the text; Esc: the parent), `?` opens the list of keys (⌘ on a Mac, else Ctrl).

### 4.2 Editing

- Click to select. `Esc` selects the parent. The root does not move and cannot be deleted.
- Picker: a click adds into the selected container or after the selected element; a drag drops at the line that the canvas shows. A copy of the element follows the cursor; the original stays dimmed.
- Drop rules: into a container (index from the pointer position), before or after an element (edge zones of 8 px), at x and y in a free frame. A child moved inside its own frame stays in it. Nothing is dropped inside a locked element (also a nested one): the drop goes before or after the outermost locked element.
- Keys: `Del`, `Ctrl+D`, `Alt+↑/↓`, arrows in a free frame (1 px, `Shift` 10 px), `Ctrl+Z`, `Ctrl+Shift+Z`, `Ctrl+C/X/V`, `Ctrl+G`, `Ctrl+Shift+G`, `Enter` (edit text), `Space` + drag (pan), `Ctrl` + `+` `-` `0` (zoom).
- Align (M17): for children of one free frame, align left, center, right, top, middle, bottom (several: to their box; one: to the frame) and distribute with equal gaps (3 or more). Alt + hover shows the distances in CSS px from the selection to the hovered element (to its inner edges if it holds the selection). At a fixed viewport, the canvas clips content that is wider, and a red label gives the overflow in px.
- M20: the page actions are in a ⋯ menu next to the page drop-down (Rename, Duplicate, Move up, Move down, Delete). The toolbar mode buttons (Comment, Guides, Dark) show their icon only below 1440 px. Library rows have icon buttons (rename, edit, delete). A style declaration takes two lines (property and ×, then the value). The empty states use one pattern: what is missing, then one way on. The Inspect button "Add comment…" opens the comment box for the selection; the toolbar Comment button is the comment mode.
- Review fixes (M15–M18): a child of a grid has no width handles and no W field (the grid columns set the width); a double-click on an instance opens its component; instances have a purple mark and a ◆ in the label; deleting a token that rules use asks first, and a message offers Undo; "Save as template" offers "Show"; new guides take the next palette color; a click in Add with nothing selected adds into the main content container; the overflow label sits above the canvas; the Comment-mode banner is neutral, at the top of the work area (M20); toggles have a light pressed style (not the look of the primary button); the DOM order follows the visual order, and the icon bar is one Tab stop; below 1440 px the default bar widths are 320 px and 230 px (M20).
- Preview (M18): full screen; only a bar with the page name and "Exit preview". Esc ends it and returns to the start page and selection.
- Activity (M18): the time is local (UTC in the title); "Before and after" lists the changed fields of each element or style rule.
- Delete shows a message "Deleted … · Undo" for 6 s. An empty page shows a hint. An element added by click scrolls into view. Text editing on the canvas puts the caret at the end.
- Selection marks (M14): the editor draws them on its own layer above the canvas (blue #1a6dff with a white halo), never in the design. The label below the selection shows the layer name or type and the size in CSS px. Hover: a thin mark.
- Resize (M14): 8 handles on a single selection (not the root, not locked, not in preview, comment mode or read-only; sides only if the element is at least 24 px). `Shift` keeps the ratio. Double-click a handle: its axes fit the content again. In flow, the handles write `size`; in a free frame, `w_px`/`w_pct`, `h_px` and, for the left and top handles, x and y (they stop at the frame edge). A frame's height is always its prop `h_px` (handle and Inspect); `size.h` is not used for a frame. Roots of pages and components get no size; the size of an instance applies. Moving an element out of a frame into flow keeps its width and height as `size`. Inspect, section Size: W and H, each Fit content, Fixed (px) or Fill. "Fill" CSS depends on the parent type (row and nav: flex; stack and modal: column), not on a class that changes the direction. Known gaps: resize does not snap to the grid or the guides; a multi-selection has no common box. Read-only: a click selects, nothing moves.
- Drag of the selected element (M14): a press inside the selected element drags the selected element (so a card moves by its text); a click without a drag selects the inner element. Not for a free frame: there a drag places the child.
- Marquee (M14): a drag from the background of the page root or of an unselected free frame, or from the area beside the page. It selects the children that the rectangle touches, of the smallest container that holds the whole rectangle. `Shift` adds them. A click on such a background selects the root or the frame.
- Free-frame drag: a label at the cursor shows x and y.
- Multi-select: `Shift` or `Ctrl` + click. A drag on a selected element moves all; a click without a drag selects only it. Wrap needs elements with the same parent. Into a frame, the elements from the frame of the grabbed element keep their offsets (one shared clamp at the top and left edge); the others go in a cascade. Unwrap of a frame inside a frame keeps the children where they were.
- Clipboard: in the page and in the browser storage of the viewer (also across pages and reloads); the system clipboard gets JSON text where the sandbox allows it. Elements from a frame keep x, y, width and height in px; a paste into a frame places them 16 px right and down. A paste checks the data as any other data and refuses a tree with any problem. `Ctrl+C` and `Ctrl+X` do nothing to elements while text is selected; a click on the canvas ends a text selection.
- `Enter` and `Space` on a button or link that has the keyboard focus activate it. A mouse click leaves no focus on a button.
- Text on the canvas: double-click or `Enter`. One-line texts (button, link, label) save on `Enter`; texts with lines (text, lists, table cells) save on `Ctrl`/`Cmd`+`Enter`, and `Enter` makes a new line; a click outside saves; `Esc` cancels (M20).
- Zoom 25–200 %. Free-frame drops snap to the guides and to the edges and centers of other children (6 px), else to an 8 px grid; `Alt` turns snapping off.
- Guides: drag from the top ruler (horizontal guide) or the left ruler (vertical guide). While you drag, a guide snaps to the edges and centers of the elements (6 px), else to the 8 px grid; `Alt` turns snapping off. Drag a guide to move it, or onto a ruler to delete it. Double-click a guide to type its position (empty: delete). A double-click on a ruler opens the Guides panel at the field for the same direction as a drag from that ruler (M20). A guide is 3 px wide to grab; a click next to it reaches the canvas. Guides outside the canvas are not drawn. Duplicate page copies the guides. Guides have no keyboard access yet (open point). Guides are not in the export and not in preview. The Guides button shows or hides them (hidden guides do not snap).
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

### 4.5a Changes of Claude

- Claude writes a changeset for each turn (`references/integration.md`, section 10). The Activity tab lists them, newest first, with the changes for each document (nodes added, removed and changed; style keys).
- Show selects the changed elements. Undo reads the documents from the store again after the dialog, writes `before` back for each document that still equals `after` and has a valid `before`, and names the others; Ctrl+Z redoes it. It refuses while an edit of one of these documents is being saved, and it never writes an older schema version.

### 4.6 Preview and theme

- Preview: buttons and links go to their target pages. A theme switch switches light and dark.

### 4.7 Export

- Export dialog: `prototype.html`, `style.css`, `index.html` and one file for each other page. Copy and Download for each file.
- The export uses the same core as `scripts/mui-export.js`. The output of the two is the same.

## 5 Rules for Claude

`references/integration.md` (rules, data model, first draft, comments) and `SKILL.md` (procedures of the skill).

## 6 Skill `/mini-ui`

Commands `new`, `open`, `list`, `update`, `review`, `export`. The skill publishes and updates the page from its own folder (`assets/index.html`). Before an update, it compares the published file with its own file and asks before each page. The user updates the skill with the installer prompt of the README.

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
| M8 | Multi-select, clipboard, wrap and unwrap | done |
| M9 | Text on the canvas, layout panel, layer tools | done |
| M10 | Element types of data model 2, starter blocks | done |
| M11 | Zoom, rulers, pan, snapping | done |
| M12 | Changesets of Claude, Activity, undo | done |
| M13 | Editor layout, viewport drop-down, guides | done |
| M14 | Direct manipulation: marks layer, resize, size field, drag of the selection, marquee | done |
| M15 | Swapped bars and icon bar; picker groups, search and hover cards; Library (templates, Detach); Guides panel with % and colors; Layers tree | done |
| M16 | Style controls (color, number with unit and scrubbing, fonts, drop-downs, validation) | done |
| M17 | Align, distribute, distance readouts (Alt), viewport overflow label | done |
| M18 | Full-screen preview, Activity diff with local time, contrast and 24 px targets, keyboard selection, 900 px breakpoint, shortcut sheet, delete toast, polish | done |

Tests: `tests/run_all.py` runs the package check and the browser tests with a mock database (Playwright, Chrome). Three clean-context reviews were done during development; their findings are covered by `test_safety.py`, `test_theme.py`, `test_comments.py` and `test_export_limits.py`.

## 8 Design notes and open points

- The page is above 100 KB. The publish tool makes Claude read the full file, so a publish or an update uses a large part of the chat context.
- Not tested: the real claude.ai database, touch input, browsers other than Chrome.
- Release: remove `-dev`, merge into `main`, tag (owner).
