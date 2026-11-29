# NOTICE

> This content was generated with AI support (Claude, Anthropic) and subsequently checked and, where necessary, revised by a human. Examine it before use.

## Shipped with the package

| Resource | Use | License |
|---|---|---|
| Own code: `artifact/index.html`, `claude/mui-export.js`, tests | Designer, exporter, tests | MIT (this repository) |
| Sample design and Claude's draft content | Example data in the page and the tests | MIT (this repository) |
| `tests/mock.js` | Mock of the project database, based on the Mini Code test mock (github.com/canotir/mini-code-editor) | MIT |

The page uses no external code, fonts or images. Exported designs use no external code, fonts or images either.

## Used only for development and tests (not shipped)

| Resource | Use | License |
|---|---|---|
| Playwright for Python | Browser tests and screenshots | Apache-2.0 |
| Google Chrome (headless) | Browser tests and screenshots | Proprietary binary (Chromium source: BSD-3-Clause). Not distributed. |
| Node.js | Runs `claude/mui-export.js` and syntax checks in the tests | MIT |
| jelk registry tools (github.com/canotir/jelk-repo, `tools/jelk_core.py`) | Optional package check in `tests/test_package.py` | MIT |
