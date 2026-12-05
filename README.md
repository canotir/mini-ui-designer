# Mini UI Designer

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

Mini UI Designer is a UI designer in one HTML file. It runs as a claude.ai artifact with a project database. The page keeps a multi-page UI design in the database: one tree of elements for each page, and one shared design for all pages. Claude makes a first draft. You select elements from a picker, place, move and delete them on a canvas, style them, and comment on them. Claude reads the comments and answers them. Mini UI Designer is a jelk package (`mini-ui`): one Claude skill that contains the page.

You can use Mini UI Designer in two modes:

- **Claude artifact mode.** The skill `mini-ui` publishes the page as an artifact on claude.ai with a project database. Then you and Claude work on the same design: Claude writes drafts, changes pages and the design, and replies to your comments. Refer to [Install or update](#install-or-update).
- **Browser-only mode.** Open `skill/mini-ui/assets/index.html` in a browser. The design stays in the storage of your browser, and Claude cannot read it.

Status: version 0.2.0-dev. The specification is in [docs/specification.md](docs/specification.md). Claude follows [skill/mini-ui/references/integration.md](skill/mini-ui/references/integration.md).

## Install or update

Send this prompt to Claude in a chat on claude.ai. The chat must have a shell that can reach GitHub. Use the same prompt for an update of the skill.

```text
Install or update the Claude skill mini-ui from https://github.com/canotir/mini-ui-designer.
1. Find the newest release tag vX.Y.Z (no suffix) with git ls-remote. Clone this tag into a new, empty folder. Do not use a branch.
2. Check that skill/mini-ui/SKILL.md exists and has the line "Jelk-package: mini-ui@X.Y.Z" with the version of the tag. If not, tell me and stop.
3. Make the file mini-ui.skill: a ZIP file of the folder skill/mini-ui, with the folder mini-ui/ at the top level.
4. Send me the file. Tell me the version and the files in it.
```

Then do these steps:

1. Save the skill from the file card. If the card cannot save skills, download the file and upload it in **Customize > Skills**. If the upload refuses the extension `.skill`, rename the file to `mini-ui.zip`.
2. Type `/mini-ui new` to publish a new Mini UI Designer page, or `/mini-ui update` to update your pages. Your designs stay.

Read `CHANGELOG.md` before an update. A prompt cannot save a skill for you. You always save it yourself.

> [!NOTE]
> Up to version 0.1.0, the jelk package manager installed this package. jelk no longer installs or updates packages. Your pages and their data stay. Install the skill with the prompt above, then type `/mini-ui update`. The old skill tells you to use `/jelk update mini-ui`: do not use this command anymore.

The skill [jelk](https://github.com/canotir/jelk) shows all your jelk packages and their versions on one page.

## Skill commands

The skill folder is `skill/mini-ui/`. It contains the skill (`SKILL.md`), the page (`assets/index.html`), the rules for Claude (`references/`), the export tool (`scripts/mui-export.js`) and the page script (`scripts/page_check.py`).

| Command | Function |
|---|---|
| `/mini-ui new` | Publish a new Mini UI Designer page with its database, and write a first draft if you want one |
| `/mini-ui open` | Show the status of one design and continue the work |
| `/mini-ui list` | List your Mini UI Designer pages and their versions, compared with the skill. Changes nothing |
| `/mini-ui update` | Update your Mini UI Designer pages to the version of the skill. Asks before each page. Your designs stay |
| `/mini-ui review` | Work on the open comments that wait for Claude, and reply to each |
| `/mini-ui export` | Export a design as files, as one prototype file, or into a Mini Code project |
| `/mini-ui` | Ask which of the commands above you want |

The skill publishes only its own page, without changes. It updates only pages that are older than the skill, and it asks before each page. The update replaces the page file: changes that you made to the page file yourself are lost. After each publish, the skill compares the page on claude.ai with its own file. `references/integration.md` tells Claude how to read and change a design.

## Use

| Key or control | Function |
|---|---|
| Click | Select an element on the canvas or in **Layers** |
| `Esc` | Select the parent. End the comment mode. Cancel a drag. |
| **Add** (click) | Add an element into the selected container, or after the selected element |
| **Add** (drag), drag on the canvas | Add or move an element. A copy follows the cursor; a line shows the drop place. |
| `Del`, `Ctrl+D` | Delete, duplicate |
| `Alt+↑` `Alt+↓` | Move the selection earlier or later |
| Arrow keys | Move a free-frame child by 1 px (`Shift`: 10 px) |
| `Ctrl+Z`, `Ctrl+Shift+Z` | Undo, redo. Comments are not part of undo. |
| `Shift` or `Ctrl` + click | Select several elements (also in **Layers**). A drag moves all of them. |
| Drag a handle of the selection | Resize. `Shift` keeps the ratio. Double-click a handle: fit the content again. **Inspect → Size**: W and H as Fit content, Fixed or Fill. |
| Drag inside the selected element | Move the selected element (for example a card by its text). A click there selects the inner element. |
| Drag on the page background, an unselected free frame or beside the page | Marquee: select the elements that the rectangle touches |
| `Ctrl+C`, `Ctrl+X`, `Ctrl+V` | Copy, cut, paste. Also between pages and components. |
| `Ctrl+G`, `Ctrl+Shift+G` | Wrap the selection in a container, unwrap a container |
| Double-click, `Enter` | Edit the text on the canvas. One-line texts save on `Enter`; texts with lines save on `Ctrl`+`Enter` (⌘+`Enter` on a Mac), where `Enter` makes a new line. A click outside saves, `Esc` cancels. In the panels: one-line fields save on `Enter`, text boxes on `Ctrl`+`Enter`. |
| Zoom buttons, `Ctrl` + wheel, `Ctrl` + `+` `-` `0` | Zoom 25–200 %. **Fit** fits the width. |
| `Space` + drag, middle button | Move the view |
| `Alt` during a drag | No snapping in a free frame |
| **Comment** | Comment mode: click an element, or drag over an area. `Ctrl+Enter` sends. |
| **Dark** | Show the design in dark mode. The token list then edits the dark values. |
| **Preview** | Buttons and links go to their pages. The theme switch switches light and dark. |
| **Export** | Prototype file, or HTML files and `style.css`. Copy or Download each file. |
| Viewport drop-down | Width of the canvas: Fill, common widths from 320 to 1920 px, or **Custom…** (200 to 4000 px) |
| Drag from a ruler | Add a guide line. It snaps to element edges and centers, else to 8 px (`Alt`: no snap). Drag it onto a ruler to delete it. |
| Double-click a guide | Type its exact position (empty: delete) |
| Double-click a ruler | Open the Guides panel at the field for a new guide of that direction |
| **Guides** | Show or hide the guide lines |
| Drag the border of a bar | Change the width of the left or right bar. Double-click: default width. |

- **Layout and design are separate.** An element has a type, text and class names. Its look comes from the shared style: rules for each type, rules for each class (also `:hover`, `:focus`, `:active`), and tokens such as `{color.primary}`.
- **Inspect** edits the text and the other properties of the selection, its classes, and its position in a free frame. **Style** edits the rules and the tokens, or all style data as JSON.
- **Free frames** place their children with x and y. Select the frame and set **Child x and width in** to px, or to % of the frame width. % follows the width of the viewport.
- **Layout panel** (Inspect, for containers): direction, gap, padding, alignment and wrap. It writes into the class rule of the container, so the layout stays in the shared design.
- **Left bar:** an icon bar (as in VS Code) for the panels **Inspect**, **Pages and layers**, **Style**, **Guides**, **Comments**, **Activity** and **Problems**. **Right bar:** **Add** (search, groups, hover cards with a live preview) and **Library**. Click a section header to close or open it. Press **?** for all keys.
- **Layers:** a tree. Click ▸ to open or close a branch, drag a row to move the element, double-click or F2 to rename. Arrow keys move through the tree. The eye and lock icons hide and lock. The search box filters the layers.
- **Library:** **Templates** insert a copy (built-in: navbar, hero, form, card list; your own: select an element, then **Save as template**). **Components** insert a linked instance; **Detach** in Inspect turns an instance into a plain copy.
- **Guides panel:** add guides by value (240, 50% or 1/3) or with the presets ¼ ⅓ ½ ⅔ ¾. A % guide keeps its fraction at any viewport. Each guide has a color, a numeric field (↑ ↓ for fine steps) and Delete.
- **Style:** colors have a swatch and a token chooser; drag the label of a number (for example padding) to change it. A value that the browser does not accept is not saved.
- **Align:** select children of one free frame, then align or distribute them in Inspect. Hold **Alt** over another element to see the distances.
- **Preview** fills the window. **Esc** or **Exit preview** ends it.
- **Activity** lists the changes of Claude: a summary, what changed on each page, **Show** and **Undo this change**. Undo skips a document that changed later and says so.
- **Free frames** snap to your guides and to the edges of the other children (with a guide line), else to an 8 px grid. Guides are saved with the page.
- **Components:** select an element, then **Make component**. Place it from **Components**. **Edit** changes it on all pages.
- **Pages:** in **Pages and layers**, select a page in the drop-down. **+** adds a page; **⋯** has Rename, Duplicate, Move up, Move down and Delete. The page button in the toolbar opens this panel.
- **Comments:** a pin on the canvas shows each open comment. Reply, **Resolve** or **Reopen**. The filters show open, resolved and all comments. A new comment waits for Claude.
- **Problems** lists all data that the page did not accept.
- The editor follows the light or dark setting of your system. Add a **Theme** element (a light/dark switch) to the menu bar of your design: in Preview and in the export, it switches the design between light and dark.

## Screenshots

Screenshots of the page, made with headless Chrome from `tests/make_screenshots.py`. They show the sample design.

![The editor with the sample design: the page drop-down, the picker, the canvas with a selected button, and the inspector](docs/screenshots/editor-sample.png)

*The sample design with two guide lines. Left: the icon bar and the Inspect panel of the selected button. Right: the page drop-down, the element picker and the Library.*

![The Style tab: the rules for the type button and the class btn-primary, and the tokens](docs/screenshots/style-panel.png)

*Style: the rules for the type and the classes of the selection, and the tokens of the shared design.*

![Comment mode: a numbered pin on a button, a marked area around three cards, and the comments panel](docs/screenshots/comments.png)

*Comments on an element (#1) and on a marked area (#2). Refer to a comment as `#n` in the chat.*

![The Activity tab: a change of Claude with its summary, the changes on the page, Show and Undo this change](docs/screenshots/activity.png)

*Activity: each change of Claude, with what changed on each page, and Undo.*

![The editor in dark mode, with the design in dark mode and a selected card in a free frame](docs/screenshots/dark.png)

*Dark mode: the editor follows the system setting. The Dark switch shows the design with its dark token values.*

![The export dialog: the single-file prototype, style.css and one HTML file for each page](docs/screenshots/export.png)

*Export: a single-file prototype, or one HTML file for each page plus `style.css`.*

## Export for Claude

`skill/mini-ui/scripts/mui-export.js` makes the same files as the Export dialog of the page:

```sh
node skill/mini-ui/scripts/mui-export.js skill/mini-ui/assets/index.html state.json out/
```

`state.json` holds the database documents: `{"docs": {"<path>": <data>, …}}` with `meta/schema`, `ui/style`, `ui/components`, `ui/pages` and every `pages/<id>`. The tool writes `index.html` (the first page), one file for each other page, `style.css` and `prototype.html`. It needs Node.js and no packages.

## Limits

- Component instances have no overrides: a change to a component changes all its instances.
- Images are placeholders. The page loads no image files or URLs.
- No persistent history of a page: undo works in one session; the Activity tab can undo a change of Claude.
- Tabs and modals are static (no interactions in the preview).
- No rules for each viewport: free frames in % follow the width, flow layout wraps.
- Two people who edit the same page at the same time: the last write wins.
- Browser-only mode keeps the design in the local storage of one browser. Other devices cannot see it. Export the design to keep a copy.
- The publish tool makes Claude read the full page file (about 355 KB). A publish or an update uses a large part of the chat context. Start an update in a new chat.

## Tests

```sh
python3 tests/run_all.py              # all files below
python3 tests/test_package.py         # skill folder, versions, skill file and README
python3 tests/test_page.py            # page and validator (Playwright, Chrome)
python3 tests/test_edit.py            # editing, components, style, comments, pages, preview
python3 tests/test_safety.py          # hostile data, load gate, write order, dialog
python3 tests/test_theme.py           # light and dark mode, frame units, drag preview
python3 tests/test_comments.py        # comment mode, areas, filters
python3 tests/test_export.py          # export dialog, files, prototype, Node tool
python3 tests/test_export_limits.py   # element budget, nested instances, file names, tool errors
python3 tests/test_select.py          # multi-select, clipboard, wrap, text on the canvas, layout panel, layers
python3 tests/test_elements.py        # element types of data model 2, starter blocks
python3 tests/test_canvas.py          # zoom, rulers, pan, snapping, changes of Claude, data model upgrade
python3 tests/test_guides.py          # guides, viewport drop-down, bars, sections, page drop-down
python3 tests/test_direct.py          # selection marks, resize, size fields, drag of the selection, marquee
python3 tests/test_ux.py              # icon bar, picker, Library, Guides panel, Layers tree, style controls, align, preview, keys
```

The browser tests use a mock of the database (`tests/mock.js`). `CHROME` sets the path of the browser.

Last run (2026-11-29, UTC, version 0.1.0): 42 of 42 in `test_page.py`, 47 of 47 in `test_edit.py`, 30 of 30 in `test_safety.py`, 29 of 29 in `test_theme.py`, 19 of 19 in `test_comments.py`, 19 of 19 in `test_export.py`, 14 of 14 in `test_export_limits.py`, 46 of 46 in `test_select.py`, 33 of 33 in `test_elements.py`, 25 of 25 in `test_canvas.py`, 45 of 45 in `test_guides.py` and 41 of 41 in `test_direct.py` and 88 of 88 in `test_ux.py` passed. Not tested: the real claude.ai database, touch input, browsers other than Chrome.

Last run (2026-12-05, UTC, version 0.2.0-dev, after the move into the skill folder): 21 of 21 checks in `test_package.py`, 42 of 42 in `test_page.py`, 47 of 47 in `test_edit.py`, 30 of 30 in `test_safety.py`, 29 of 29 in `test_theme.py`, 19 of 19 in `test_comments.py`, 19 of 19 in `test_export.py`, 14 of 14 in `test_export_limits.py`, 46 of 46 in `test_select.py`, 33 of 33 in `test_elements.py`, 25 of 25 in `test_canvas.py`, 45 of 45 in `test_guides.py`, 41 of 41 in `test_direct.py` and 88 of 88 in `test_ux.py` passed. Not tested: the skill commands in a live claude.ai chat.

## Disclaimer

Mini UI Designer is an independent hobby project. It is not affiliated with, sponsored by or endorsed by Anthropic.

## License

MIT. Refer to [LICENSE](LICENSE). The page uses no external code, fonts or images. Refer to [NOTICE.md](NOTICE.md).

## AI disclosure

This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human.

- Claude (Anthropic) wrote most of the specification, the code, the tests and the documentation.
- A human specified the requirements, tested the designer and examined the result.
- Claude made the screenshots automatically with a headless browser. They show sample content. They are not edited.
- Commits with AI support have the trailer `Assisted-by: Claude (Anthropic)`.
- Examine the code and the exported designs before you use them for important work.
