# Mini UI Designer

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human.

A UI designer in one HTML file. It runs in a browser, or as a claude.ai artifact with a project database. Claude makes a first draft. You select elements, place them on a canvas, and comment on them.

Status: **0.1.0-dev, milestone 1 of 7**. The page renders designs. Editing on the canvas comes in milestone 2.

## Concept

- **Layout and design are separate.** Each page is a tree of elements (structure and text only). One shared style document holds the tokens and rules for all pages.
- **Multi-page.** All pages use the same design and the same components.
- **Flow layout.** Stacks, rows and grids. A "free frame" places its children with x and y.
- **Safe rendering.** The page renders only known element types, props and CSS properties. Text never goes into the page as HTML.

The data model is in [`docs/data-model.md`](docs/data-model.md).

## Setup

- **Browser:** open `index.html`. The design goes into `localStorage` of that browser.
- **claude.ai artifact:** publish `index.html` as an artifact with a database. Later, the jelk package `mini-ui` does this (milestone 6).

## Use (milestone 1)

1. Open the page. With no design, click **Load sample design**, or ask Claude for a first draft.
2. Select a page in the left panel.
3. Select a viewport width: Fill, 360 px, 768 px or 1280 px.
4. Read the **Problems** list. It shows all data that the page did not accept.

## Milestones

| # | Content | Status |
|---|---|---|
| 1 | Data model, validator, renderer, pages | ✅ |
| 2 | Picker, select, add, delete, move, layer tree | open |
| 3 | Inspector, style panel, components | open |
| 4 | Comments attached to elements | open |
| 5 | Page links and preview mode | open |
| 6 | `/mini-ui` skill and jelk package | open |
| 7 | Export: HTML + CSS, single-file prototype, Mini Code | open |

## Tests

No tests in the repository yet.

## License

MIT. See [`LICENSE`](LICENSE). No external code, fonts or images.

## AI disclosure

This project is developed with AI support (Claude, Anthropic). A human examines all changes.
