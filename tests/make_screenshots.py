"""Make the README screenshots in docs/screenshots/ (headless Chrome, mock database).

Run: python3 tests/make_screenshots.py   (needs Playwright for Python and Chrome, as the browser tests)
The pictures show the real page with the sample design. Examine them before you commit them.
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, MOCK, CHROME, ROOT  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'screenshots')
VIEWPORT_PX = {'width': 1280, 'height': 760}
LOAD_MS = 400          # the page connects to the mock database
UI_MS = 300            # a render or a dialog draws
MAX_BYTES = 250 * 1024  # rule in CLAUDE.md
SHADOW = "() => { const s = document.querySelector('#canvas-host').shadowRoot; %s }"


def box(pg, node):
    return pg.evaluate(SHADOW % ("const r = s.querySelector('[data-node=\"%s\"]').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom];" % node))


def open_page(b, scheme='light'):
    ctx = b.new_context(viewport=VIEWPORT_PX, color_scheme=scheme, device_scale_factor=1)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK)
    pg.goto(URL)
    pg.wait_for_timeout(LOAD_MS)
    pg.click('#load-sample')
    pg.wait_for_timeout(UI_MS)
    return pg, errs


def shot(pg, name, clip=None):
    pg.mouse.move(5, 740)   # no hover mark on the canvas
    pg.wait_for_timeout(UI_MS)
    path = os.path.join(OUT, name)
    pg.screenshot(path=path, clip=clip)
    size = os.path.getsize(path)
    print(f'{name}: {size} bytes' + ('  TOO LARGE' if size > MAX_BYTES else ''))
    return size <= MAX_BYTES


def main():
    os.makedirs(OUT, exist_ok=True)
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        # 1 The editor with the sample design, guides and a selected button.
        pg, errs = open_page(b)
        # Two guide lines of the user (the left content edge and the top of the cards).
        pg.evaluate("() => { const d = __get('pages/p_home'); d.guides = {x: [40], y: [264]}; __set('pages/p_home', d); }")
        pg.wait_for_timeout(UI_MS)
        x0, y0, x1, y1 = box(pg, 'cta')
        pg.mouse.click((x0 + x1) / 2, (y0 + y1) / 2)
        ok &= shot(pg, 'editor-sample.png')
        # 2 The Style tab for the selection.
        pg.click('.tabs button[data-tab=style]')
        ok &= shot(pg, 'style-panel.png')
        # 3 Comments on an element and on an area.
        pg.click('#comment-mode')
        x0, y0, x1, y1 = box(pg, 'cta')
        pg.mouse.click((x0 + x1) / 2, (y0 + y1) / 2)
        pg.wait_for_timeout(UI_MS)
        pg.keyboard.type('Make the main button larger.')
        pg.keyboard.press('Control+Enter')
        pg.wait_for_timeout(UI_MS)
        a = box(pg, 'f1')
        c = box(pg, 'f3')
        pg.mouse.move(a[0] - 6, a[1] - 6)
        pg.mouse.down()
        pg.mouse.move(a[0] + 30, a[1] + 30, steps=4)
        pg.mouse.move(c[2] + 6, c[3] + 6, steps=8)
        pg.mouse.up()
        pg.wait_for_timeout(UI_MS)
        pg.keyboard.type('More space between the cards.')
        pg.keyboard.press('Control+Enter')
        pg.wait_for_timeout(UI_MS)
        pg.keyboard.press('Escape')
        ok &= shot(pg, 'comments.png')
        # 4 The export dialog.
        pg.click('#export-open')
        pg.wait_for_timeout(UI_MS)
        ok &= shot(pg, 'export.png', clip=pg.locator('.exp-box').bounding_box())
        ok &= not errs
        # 5 Activity: a change of Claude, with the changes for each document.
        pg.keyboard.press('Escape')
        pg.evaluate("""() => { const b = __get('pages/p_home'); const a = JSON.parse(JSON.stringify(b));
          a.root.children[1].children[0].children[0].props.text = 'Design it. Style it once.'; a.rev++; a.by = 'claude';
          __set('pages/p_home', a);
          __set('changesets/cs_demo', { at: '2026-11-28T21:00:00Z', by: 'claude', state: 'applied',
            summary: 'Shorter headline, as asked in comment #1.', items: [{ path: 'pages/p_home', before: b, after: a }] }); }""")
        pg.wait_for_timeout(UI_MS)
        pg.click('.tabs button[data-tab=activity]')
        ok &= shot(pg, 'activity.png')
        # 6 Dark mode: the editor follows the system, the canvas uses the Dark switch.
        pg2, errs2 = open_page(b, scheme='dark')
        pg2.click('#canvas-dark')
        x0, y0, x1, y1 = box(pg2, 'board-note')
        pg2.mouse.click(x0 + 6, y0 + 6)
        ok &= shot(pg2, 'dark.png')
        ok &= not errs2
        b.close()
    print('ok' if ok else 'FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
