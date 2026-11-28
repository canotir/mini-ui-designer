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
    pg.select_option('#page-select', label='Sign in'); pg.wait_for_timeout(300)
    click(pg, 'login-h'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(300)
    k = kids(pg, 'login-stack', 'pages/p_login')
    check('paste on another page, after the selection', k[0] == 'login-h' and k[1].startswith('button-'), k)
    pg.select_option('#page-select', label='Home'); pg.wait_for_timeout(300)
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
    # layer tree (Layers tab): rename, hide, lock, search
    pg.click('.tabs button[data-tab="layers"]'); pg.wait_for_timeout(150)
    check('layers tab shows the tree, not the panel', pg.is_visible('#layers') and not pg.is_visible('#panel'))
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
    check('bad clipboard refused', 'not valid' in p3.text_content('#status'), p3.text_content('#status'))
    check('no js errors (page 3)', not e3, e3)
    # --- review 4 fixes: frames, clipboard positions, locked drops, keys
    p4 = b.new_page(viewport={"width": 1500, "height": 1000}); e4 = []
    p4.on('pageerror', lambda e: e4.append(str(e)))
    p4.add_init_script(MOCK); p4.goto(URL); p4.wait_for_timeout(300)
    p4.click('#load-sample'); p4.wait_for_timeout(500)
    d = doc(p4)
    btn = lambda i, x, y: {'id': i, 'type': 'button', 'props': {'text': i, 'x_px': x, 'y_px': y, 'w_px': 80, 'h_px': 40}}
    d['root']['children'] = [
        {'id': 'fa', 'type': 'frame', 'props': {'h_px': 300}, 'children': [btn('ba', 16, 24), btn('bb', 120, 80),
            {'id': 'fin', 'type': 'frame', 'props': {'x_px': 200, 'y_px': 150, 'w_px': 200, 'h_px': 100}, 'children': [btn('bc', 10, 20)]}]},
        {'id': 'fb', 'type': 'frame', 'props': {'h_px': 300}, 'children': []},
        {'id': 'lk', 'type': 'stack', 'locked': True, 'children': [{'id': 'lt', 'type': 'text', 'props': {'text': 'locked'}},
            {'id': 'li', 'type': 'stack', 'locked': True, 'children': [{'id': 'lt2', 'type': 'text', 'props': {'text': 'inner'}}]}]},
        {'id': 'ic', 'type': 'icon', 'props': {'name': 'star'}}]
    p4.evaluate("d => __set('pages/p_home', d)", d); p4.wait_for_timeout(500)
    xy = lambda i: (lambda n: [n['props'].get('x_px'), n['props'].get('y_px')])(find(doc(p4)['root'], i))
    # multi-drag in a frame keeps the relative positions
    click(p4, 'ba'); click(p4, 'bb', ['Shift'])
    a0 = box(p4, 'ba'); p4.mouse.move(a0[0] + 5, a0[1] + 5); p4.mouse.down()
    for k in range(1, 6): p4.mouse.move(a0[0] + 5 + 8 * k, a0[1] + 5 + 8 * k)
    p4.mouse.up(); p4.wait_for_timeout(400)
    pa, pb = xy('ba'), xy('bb')
    check('multi-drag in a frame keeps the offset', pa != [16, 24] and [pb[0] - pa[0], pb[1] - pa[1]] == [104, 56], (pa, pb))
    # copy from frame fa, paste into frame fb: positions kept (+16 px, DUP_OFFSET_px)
    click(p4, 'ba'); click(p4, 'bb', ['Shift']); p4.keyboard.press('Control+c')
    click(p4, 'fb', inset=4); p4.keyboard.press('Control+v'); p4.wait_for_timeout(400)
    ks = [find(doc(p4)['root'], k) for k in kids(p4, 'fb')]
    got = [[n['props']['x_px'], n['props']['y_px']] for n in ks]
    check('paste into a frame keeps positions', got == [[pa[0] + 16, pa[1] + 16], [pb[0] + 16, pb[1] + 16]], (got, pa, pb))
    check('paste keeps width and height', all(n['props'].get('w_px') == 80 and n['props'].get('h_px') == 40 for n in ks), ks)
    # unwrap a frame inside a frame: child at frame position + own position
    click(p4, 'bc'); p4.keyboard.press('Escape')   # Escape selects the parent frame
    p4.keyboard.press('Control+Shift+g'); p4.wait_for_timeout(400)
    check('unwrap frame in frame adds the offset', xy('bc') == [210, 170], xy('bc'))
    # a stored clipboard with a problem in the tree is not pasted
    p5 = b.new_page(viewport={"width": 1500, "height": 1000}); e5 = []
    p5.on('pageerror', lambda e: e5.append(str(e)))
    p5.add_init_script(MOCK); p5.goto(URL); p5.wait_for_timeout(300)
    p5.evaluate("() => localStorage.setItem('mini-ui:clipboard', JSON.stringify({v: 2, items: [{node: {id: 'okid', type: 'stack', children: [{id: 'x1', type: 'nosuchtype'}]}, geom: null}]}))")
    p5.click('#load-sample'); p5.wait_for_timeout(500)
    click(p5, 'hero-title'); p5.keyboard.press('Control+v'); p5.wait_for_timeout(200)
    check('clipboard with a bad child refused', 'not valid' in p5.text_content('#status'), p5.text_content('#status'))
    # no drop into a locked part
    click(p4, 'ba'); a0 = box(p4, 'ba'); t = box(p4, 'lt')
    p4.mouse.move(a0[0] + 5, a0[1] + 5); p4.mouse.down()
    for k in range(1, 8): p4.mouse.move(a0[0] + 5 + (t[0] + 4 - a0[0]) * k / 7, a0[1] + 5 + (t[1] + 4 - a0[1]) * k / 7)
    p4.mouse.up(); p4.wait_for_timeout(400)
    check('no drop into a locked part', kids(p4, 'lk') == ['lt', 'li'], kids(p4, 'lk'))
    a0 = box(p4, 'bb'); t = box(p4, 'lt2')
    p4.mouse.move(a0[0] + 5, a0[1] + 5); p4.mouse.down()
    for k in range(1, 8): p4.mouse.move(a0[0] + 5 + (t[0] + 4 - a0[0]) * k / 7, a0[1] + 5 + (t[1] + 4 - a0[1]) * k / 7)
    p4.mouse.up(); p4.wait_for_timeout(400)
    check('no drop into a nested locked part', kids(p4, 'lk') == ['lt', 'li'] and kids(p4, 'li') == ['lt2'], (kids(p4, 'lk'), kids(p4, 'li')))
    # the layer name does not change the icon prop "name"
    p4.evaluate("() => { const d = __get('pages/p_home'); const f = n => n.id === 'ic' ? n : (n.children || []).map(f).find(Boolean); f(d.root).props.name = 'star'; __set('pages/p_home', d); }"); p4.wait_for_timeout(300)
    p4.evaluate("() => { const d = __get('pages/p_home'); const f = n => n.id === 'ic' ? n : (n.children || []).map(f).find(Boolean); f(d.root).name = 'Logo'; __set('pages/p_home', d); }"); p4.wait_for_timeout(300)
    icn = find(doc(p4)['root'], 'ic')
    check('layer name and icon name are separate', icn.get('name') == 'Logo' and icn['props'].get('name') == 'star', icn)
    # keys: Enter on a focused toolbar button does not open the text editor; Ctrl+C keeps selected text
    click(p4, 'lt'); p4.keyboard.press('Escape')
    click(p4, 'ba'); p4.focus('.ed-tools button'); p4.keyboard.press('Enter'); p4.wait_for_timeout(200)
    check('Enter on a button: no text editor', not p4.is_visible('#inline-edit'))
    p4.keyboard.press('Escape')
    p4.evaluate("() => { localStorage.removeItem('mini-ui:clipboard'); const r = document.createRange(); r.selectNodeContents(document.querySelector('#status')); getSelection().removeAllRanges(); getSelection().addRange(r); }")
    click(p4, 'bb'); p4.evaluate("() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('h1, header, #status')); getSelection().removeAllRanges(); getSelection().addRange(r); }")
    p4.keyboard.press('Control+c'); p4.wait_for_timeout(100)
    check('Ctrl+C with selected text: no element copy', p4.evaluate("() => localStorage.getItem('mini-ui:clipboard')") is None)
    # an old text selection ends with a click on the canvas: Ctrl+C then copies the element
    click(p4, 'bb'); p4.keyboard.press('Control+c'); p4.wait_for_timeout(100)
    check('click on the canvas ends a text selection', p4.evaluate("() => localStorage.getItem('mini-ui:clipboard')") is not None)
    # Space pans after a mouse click on a panel tab
    p4.click('.tab:text-is("Style"), [role=tab]:text-is("Style"), button:text-is("Style")')
    p4.mouse.move(700, 500); p4.keyboard.down('Space'); p4.wait_for_timeout(100)
    check('Space pan-ready after a click on a tab', p4.evaluate("() => document.body.classList.contains('pan-ready')"))
    p4.keyboard.up('Space')
    check('no js errors (page 4)', not e4 and not e5, (e4, e5))
    b.close()
except Exception as e:  # a crash is a failed check, after the checks so far
    R.append(('test run', False, repr(e)[:300]))
sys.exit(report(R))
