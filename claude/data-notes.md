# Data notes

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

## 0.1.0-dev

First version. Data model version 1. No migration.

- Documents: `meta/schema` `{version: 1}`, `ui/style` (`tokens`, `dark`, `types`, `classes`), `ui/components` `{items}`, `ui/pages` `{order, items}`, `pages/<page id>` `{root, rev, by, at}`, `comments/<comment id>` (see `claude/integration.md`, sections 2 to 7).
- A page with a higher data model version, or with a `meta/schema` that is not valid, opens read-only. It writes nothing.
- The page writes whole documents. A step that changes several documents writes them in order (section 8 of `claude/integration.md`).
