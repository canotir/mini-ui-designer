"""Selection, clipboard, wrap and unwrap (M8); text on the canvas, layout panel, layer tree (M9).

Run: python3 tests/test_select.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, MOCK, CHROME, report  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

R = []
def check(n, c, i=''): R.append((n, bool(c), i))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def box(pg, node): return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const e=s.querySelector('[data-node="'+id+'"]'); if (!e) return null; const r=e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }""", node)
def click(pg, node, mods=None, inset=6):
    b = box(pg, node)
    for m in mods or []: pg.keyboard.down(m)
    pg.mouse.click(b[0] + inset, b[1] + inset)
    for m in mods or []: pg.keyboard.up(m)
    pg.wait_for_timeout(120)
def doc(pg, path='pages/p_home'): return pg.evaluate("p => __get(p)", path)
def find(n, nid):
    if n.get('id') == nid: return n
    for c in n.get('children', []):
        r = find(c, nid)
        if r: return r
def kids(pg, nid, path='pages/p_home'): return [c['id'] for c in find(doc(pg, path)['root'], nid).get('children', [])]
def problems(pg): return '\n'.join(pg.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))

try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1500, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    check('schema version 2 after the sample', doc(pg, 'meta/schema')['version'] == 2)
    # --- M8 multi-select
    click(pg, 'f1'); click(pg, 'f2', ['Shift'])
    check('shift-click: 2 selected', '2 elements selected' in pg.text_content('#panel'))
    check('both marked', sh(pg, "return s.querySelectorAll('.mui-sel').length") == 2)
    pg.keyboard.press('Delete'); pg.wait_for_timeout(300)
    check('delete both', kids(pg, 'features') == ['f3'], kids(pg, 'features'))
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    check('undo restores both', kids(pg, 'features') == ['f1', 'f2', 'f3'])
    click(pg, 'f1'); click(pg, 'f3', ['Control']); pg.keyboard.press('Control+c'); pg.wait_for_timeout(100)
    click(pg, 'features', inset=2); pg.keyboard.press('Control+v'); pg.wait_for_timeout(300)
    k = kids(pg, 'features')
    check('paste 2 into the grid', len(k) == 5 and k[:3] == ['f1', 'f2', 'f3'], k)
    check('paste: no problems', problems(pg) == 'None', problems(pg))
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    click(pg, 'cta'); pg.keyboard.press('Control+c')
    pg.click('#page-list .row-btn:text-is("Sign in")'); pg.wait_for_timeout(300)
    click(pg, 'login-h'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(300)
    k = kids(pg, 'login-stack', 'pages/p_login')
    check('paste on another page, after the selection', k[0] == 'login-h' and k[1].startswith('button-'), k)
    pg.click('#page-list .row-btn:text-is("Home")'); pg.wait_for_timeout(300)
    # wrap / unwrap
    click(pg, 'cta'); click(pg, 'more', ['Shift']); pg.keyboard.press('Control+g'); pg.wait_for_timeout(300)
    k = kids(pg, 'hero-actions'); w = find(doc(pg)['root'], k[0]) if k else None
    check('wrap: one new stack with both', len(k) == 1 and w['type'] == 'stack' and [c['id'] for c in w['children']] == ['cta', 'more'], (k, w))
    pg.keyboard.press('Control+Shift+g'); pg.wait_for_timeout(300)
    check('unwrap restores', kids(pg, 'hero-actions') == ['cta', 'more'], kids(pg, 'hero-actions'))
    click(pg, 'cta'); click(pg, 'f1', ['Shift']); pg.keyboard.press('Control+g'); pg.wait_for_timeout(200)
    check('wrap: different parents refused', 'same parent' in pg.text_content('#status'))
    # multi-move
    click(pg, 'f1'); click(pg, 'f2', ['Shift'])
    a = box(pg, 'f1'); c = box(pg, 'f3')
    pg.mouse.move(a[0] + 6, a[1] + 6); pg.mouse.down(); pg.mouse.move(a[0] + 20, a[1] + 20, steps=3); pg.mouse.move(c[2] - 3, (c[1] + c[3]) / 2, steps=8); pg.mouse.up(); pg.wait_for_timeout(300)
    check('drag moves both, order kept', kids(pg, 'features') == ['f3', 'f1', 'f2'], kids(pg, 'features'))
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    # class on all
    click(pg, 'f1'); click(pg, 'f2', ['Shift'])
    pg.fill('#panel input[aria-label="Class name"]', 'hl'); pg.click('#panel .lnk:text-is("Add")'); pg.wait_for_timeout(300)
    check('class on all', all('hl' in find(doc(pg)['root'], i).get('class', '') for i in ['f1', 'f2']))
    # multi nudge in a frame
    click(pg, 'board-img'); click(pg, 'board-note', ['Shift'])
    x0 = [find(doc(pg)['root'], i)['props']['x_px'] for i in ['board-img', 'board-note']]
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300)
    x1 = [find(doc(pg)['root'], i)['props']['x_px'] for i in ['board-img', 'board-note']]
    check('nudge moves both', x1 == [x0[0] + 1, x0[1] + 1], (x0, x1))
    # --- M9 text on the canvas
    a = box(pg, 'hero-title'); pg.mouse.dblclick(a[0] + 10, a[1] + 10); pg.wait_for_timeout(200)
    check('double-click opens the editor', pg.is_visible('#inline-edit'))
    pg.keyboard.press('Control+a'); pg.keyboard.type('Hello canvas'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('enter saves the text', find(doc(pg)['root'], 'hero-title')['props']['text'] == 'Hello canvas' and not pg.is_visible('#inline-edit'))
    click(pg, 'hero-text'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    pg.keyboard.type('nope'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    check('esc cancels', find(doc(pg)['root'], 'hero-text')['props']['text'].startswith('Pages share'))
    # layout panel
    click(pg, 'cta'); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)   # Esc selects the parent: the row
    check('layout panel for a row', 'Layout' in pg.text_content('#panel') and pg.locator('#panel select[aria-label="Direction"]').count() == 1)
    pg.fill('#panel input[aria-label="gap"]', '24px'); pg.press('#panel input[aria-label="gap"]', 'Tab'); pg.wait_for_timeout(300)
    n = find(doc(pg)['root'], 'hero-actions'); cls = n.get('class', '').split()[0] if n.get('class') else ''
    check('gap makes a class and a rule', cls.startswith('row-') and doc(pg, 'ui/style')['classes'][cls]['gap'] == '24px', (n, cls))
    check('gap applied', sh(pg, "return getComputedStyle(s.querySelector('[data-node=hero-actions]')).columnGap") == '24px')
    pg.select_option('#panel select[aria-label="align-items"]', 'center'); pg.wait_for_timeout(300)
    check('align into the rule', doc(pg, 'ui/style')['classes'][cls].get('align-items') == 'center')
    pg.fill('#panel input[aria-label="padding"]', 'red;}'); pg.press('#panel input[aria-label="padding"]', 'Tab'); pg.wait_for_timeout(200)
    check('bad value refused', 'padding' not in doc(pg, 'ui/style')['classes'][cls] and 'Layout padding' in pg.text_content('#status'))
    pg.select_option('#panel select[aria-label="Direction"]', 'stack'); pg.wait_for_timeout(300)
    check('direction changes the type', find(doc(pg)['root'], 'hero-actions')['type'] == 'stack')
    # layer tree: rename, hide, lock, search
    row = pg.locator('#layers .layer[data-layer="cta"]')
    row.locator('.row-btn').dblclick(); pg.wait_for_timeout(150)
    pg.keyboard.type('Main CTA'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('rename sets the name', find(doc(pg)['root'], 'cta').get('name') == 'Main CTA' and pg.locator('#layers b:text-is("Main CTA")').count() == 1)
    r2 = pg.locator('#layers .layer[data-layer="f2"]'); r2.hover(); r2.locator('.lyr:text-is("Hide")').click(); pg.wait_for_timeout(300)
    check('hide: node hidden and not on the canvas', find(doc(pg)['root'], 'f2').get('hidden') is True and sh(pg, "return !s.querySelector('[data-node=f2]')"))
    r3 = pg.locator('#layers .layer[data-layer="hero"]'); r3.hover(); r3.locator('.lyr:text-is("Lock")').click(); pg.wait_for_timeout(300)
    check('lock: stored', find(doc(pg)['root'], 'hero').get('locked') is True)
    click(pg, 'hero-text')
    check('click on a locked child selects outside the locked part', pg.text_content('#layers [aria-current=true]').startswith('stack .page'), pg.text_content('#layers [aria-current=true]'))
    pg.fill('#layer-search', 'Comments'); pg.wait_for_timeout(300)
    rows = pg.eval_on_selector_all('#layers .row-btn', 'e=>e.map(x=>x.textContent)')
    check('search shows matches and their parents', any('Comments' in r for r in rows) and not any('Layout' in r for r in rows) and len(rows) < 10, rows)
    pg.fill('#layer-search', ''); pg.wait_for_timeout(200)
    pg.click('#export-open'); pg.wait_for_timeout(300)
    check('hidden element not exported', 'data-node="f2"' not in pg.input_value('#exp-text') and 'data-node="f1"' in pg.input_value('#exp-text'))
    pg.keyboard.press('Escape')
    check('no js errors', not errs, errs)
    # bad clipboard (a new page: the in-page clipboard is empty, the stored one is bad)
    p3 = b.new_page(viewport={"width": 1500, "height": 1000}); e3 = []
    p3.on('pageerror', lambda e: e3.append(str(e)))
    p3.add_init_script(MOCK); p3.goto(URL); p3.wait_for_timeout(300)
    p3.evaluate("() => localStorage.setItem('mini-ui:clipboard', JSON.stringify([{id:'Bad id', type:'script'}]))")
    p3.click('#load-sample'); p3.wait_for_timeout(500)
    click(p3, 'hero-title'); p3.keyboard.press('Control+v'); p3.wait_for_timeout(200)
    check('bad clipboard refused', 'clipboard is empty' in p3.text_content('#status'), p3.text_content('#status'))
    check('no js errors (page 3)', not e3, e3)
    b.close()
except Exception as e:  # a crash is a failed check, after the checks so far
    R.append(('test run', False, repr(e)[:300]))
sys.exit(report(R))
