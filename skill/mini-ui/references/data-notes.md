# Data notes

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

## 0.2.0 (unreleased)

No change to the data. The page moved into the skill folder.

## 0.1.0

First version. Data model version 2. The page reads designs of data model version 1 (development versions) as they are, and writes version 2 at the first edit. No data is deleted.

- New optional document `ui/templates` `{items: {t_<id>: {name, root}}}` (M15).
- Guides: each guide is `{px}` or `{pct}` with an optional `color`; plain numbers stay valid as `{px}` (M15).
- Nodes can have `size` `{w, h}` (optional; each a whole number of px 1 to 10000 or `"fill"`). No schema change: an older page ignores the field.
- Page documents can have `guides` `{x: [guide], y: [guide]}` (optional, max. 50 for each axis); a guide is a whole number of px (first form) or, since M15, `{px}` or `{pct}` with an optional `color`. Pages without `guides` have no guides. No schema change: an older page ignores the field.
- Version 2 adds: the element types `select`, `checkbox`, `radio`, `toggle`, `textarea`, `table`, `tabs`, `badge`, `icon`, `modal`; the layer fields `name`, `hidden`, `locked`; the collection `changesets/<id>`; the CSS property `flex-wrap`.
- Documents: `meta/schema` `{version: 2}`, `ui/style` (`tokens`, `dark`, `types`, `classes`), `ui/components` `{items}`, `ui/pages` `{order, items}`, `pages/<page id>` `{root, rev, by, at}` and optional `guides`, `comments/<comment id>` (see `references/integration.md`, sections 2 to 7).
- A page with a higher data model version, or with a `meta/schema` that is not valid, opens read-only. It writes nothing.
- The page writes whole documents. A step that changes several documents writes them in order (section 8 of `references/integration.md`).
