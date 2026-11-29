"""Direct manipulation (M14): selection marks, resize handles, size fields, drag of the selected element, marquee.

Run: python3 tests/test_direct.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, MOCK, CHROME, report  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

R = []
def check(n, c, i=''): R.append((n, bool(c), i))
def box(pg, node): return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const e=s.querySelector('[data-node="'+id+'"]'); if (!e) return null; const r=e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }""", node)
def rect(pg, sel): return pg.evaluate("s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }", sel)
def doc(pg, path='pages/p_home'): return pg.evaluate("p => __get(p)", path)
def find(n, nid):
    if n.get('id') == nid: return n
    for c in n.get('children', []):
        r = find(c, nid)
        if r: return r
def node(pg, nid): return find(doc(pg)['root'], nid)
def kids(pg, nid): return [c['id'] for c in node(pg, nid).get('children', [])]
def click(pg, nid, dx=None, dy=None, mods=None):
    b = box(pg, nid); x = b[0] + (dx if dx is not None else (b[2] - b[0]) / 2); y = b[1] + (dy if dy is not None else (b[3] - b[1]) / 2)
    for m in mods or []: pg.keyboard.down(m)
    pg.mouse.click(x, y)
    for m in mods or []: pg.keyboard.up(m)
    pg.wait_for_timeout(150)
def drag(pg, x0, y0, x1, y1, shift=False):
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + (x1 - x0) * .1, y0 + (y1 - y0) * .1, steps=2)
    if shift: pg.keyboard.down('Shift')
    pg.mouse.move(x1, y1, steps=8); pg.wait_for_timeout(60); pg.mouse.up()
    if shift: pg.keyboard.up('Shift')
    pg.wait_for_timeout(350)
def handle(pg, d): return rect(pg, '#marks .rh[data-dir="%s"]' % d)
def selected(pg): return pg.evaluate("() => [...document.querySelectorAll('#marks .mk.sel')].length")

try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1500, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    # --- marks
    click(pg, 'cta'); c = box(pg, 'cta'); m = rect(pg, '#marks .mk.sel')
    check('selection mark on the editor layer', m and all(abs(m[i] - c[i]) <= 1 for i in range(4)), (m, c))
    check('no outline in the design', pg.evaluate("() => getComputedStyle(document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=cta]')).outlineStyle") == 'none')
    lab = pg.text_content('#marks .mk-lab')
    check('label: name and size', lab.startswith('button · ') and ' × ' in lab, lab)
    check('8 handles', pg.locator('#marks .rh').count() == 8)
    pg.mouse.move(*[(box(pg, 'hero-title')[0] + 20), (box(pg, 'hero-title')[1] + 10)]); pg.wait_for_timeout(100)
    check('hover mark', pg.locator('#marks .mk.hov').count() == 1)
    # --- resize in flow (e handle) -> size.w
    w0 = round(c[2] - c[0]); e_ = handle(pg, 'e')
    drag(pg, (e_[0] + e_[2]) / 2, (e_[1] + e_[3]) / 2, (e_[0] + e_[2]) / 2 + 40, (e_[1] + e_[3]) / 2)
    n = node(pg, 'cta')
    check('flow resize writes size.w', n.get('size', {}).get('w') == w0 + 40, (n.get('size'), w0))
    check('element is wider', abs((box(pg, 'cta')[2] - box(pg, 'cta')[0]) - (w0 + 40)) <= 1)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    check('undo of a resize', 'size' not in node(pg, 'cta'), node(pg, 'cta'))
    # Shift on a corner keeps the ratio
    click(pg, 'cta'); c = box(pg, 'cta'); se = handle(pg, 'se'); W, H = c[2] - c[0], c[3] - c[1]
    drag(pg, (se[0] + se[2]) / 2, (se[1] + se[3]) / 2, (se[0] + se[2]) / 2 + 60, (se[1] + se[3]) / 2 + 5, shift=True)
    sz = node(pg, 'cta').get('size', {})
    check('Shift keeps the ratio', sz.get('w') and sz.get('h') and abs(sz['w'] / sz['h'] - W / H) < 0.05, (sz, W / H))
    # double-click a handle: fit the content again
    e_ = handle(pg, 'e'); pg.mouse.dblclick((e_[0] + e_[2]) / 2, (e_[1] + e_[3]) / 2); pg.wait_for_timeout(300)
    check('double-click e: width fits again', 'w' not in node(pg, 'cta').get('size', {}), node(pg, 'cta').get('size'))
    # --- Size fields
    pg.select_option('#panel select[aria-label="Width mode"]', 'fixed'); pg.wait_for_timeout(200)
    pg.fill('#panel input[aria-label="Width in px"]', '200'); pg.keyboard.press('Tab'); pg.wait_for_timeout(300)
    check('W fixed 200', node(pg, 'cta').get('size', {}).get('w') == 200 and abs((box(pg, 'cta')[2] - box(pg, 'cta')[0]) - 200) <= 1, node(pg, 'cta').get('size'))
    pg.fill('#panel input[aria-label="Width in px"]', '0'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200)
    check('W 0 refused', node(pg, 'cta').get('size', {}).get('w') == 200 and 'Size' in pg.text_content('#status'))
    pg.click('#export-open'); pg.wait_for_timeout(300)
    check('export writes the size', 'width:200px' in pg.input_value('#exp-text'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    click(pg, 'f1-t'); pg.select_option('#panel select[aria-label="Width mode"]', 'fill'); pg.wait_for_timeout(300)
    t, f = box(pg, 'f1-t'), box(pg, 'f1')
    check('W fill', node(pg, 'f1-t')['size'] == {'w': 'fill'}, node(pg, 'f1-t'))
    # --- resize in a free frame (nw handle moves x and y)
    click(pg, 'board-note', dx=8, dy=8); bn0 = node(pg, 'board-note')['props']; nw = handle(pg, 'nw')
    drag(pg, (nw[0] + nw[2]) / 2, (nw[1] + nw[3]) / 2, (nw[0] + nw[2]) / 2 - 20, (nw[1] + nw[3]) / 2 - 10)
    bn = node(pg, 'board-note')['props']
    check('frame resize nw: x, y, w', bn['x_px'] == bn0['x_px'] - 20 and bn['y_px'] == bn0['y_px'] - 10 and bn['w_px'] == bn0['w_px'] + 20, (bn0, bn))
    check('frame child has no size field', 'size' not in node(pg, 'board-note'))
    # --- drag the selected element by its inner text
    click(pg, 'f1', dx=6, dy=6)
    t = box(pg, 'f1-t'); f3 = box(pg, 'f3')
    drag(pg, t[0] + 10, t[1] + 5, f3[2] - 4, (f3[1] + f3[3]) / 2)
    check('drag inside the selected card moves the card', kids(pg, 'features') == ['f2', 'f3', 'f1'] and 'f1-t' in kids(pg, 'f1'), (kids(pg, 'features'), kids(pg, 'f1')))
    click(pg, 'f1', dx=6, dy=6); click(pg, 'f1-t')
    check('click inside the selected card selects the inner one', 'TEXT' in pg.text_content('#panel').upper()[:40], pg.text_content('#panel')[:40])
    # --- marquee in a free frame: touches both children
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape')
    fr = box(pg, 'board'); img = box(pg, 'board-img'); note = box(pg, 'board-note')
    drag(pg, fr[2] - 8, fr[3] - 8, img[2] - 20, note[1] + 10)
    check('marquee selects the touched children', selected(pg) == 2, selected(pg))
    check('marquee: 2 selected in the panel', '2 elements' in pg.text_content('#panel') or '2 selected' in pg.text_content('#panel') or '2 selected' in pg.text_content('#status'), pg.text_content('#status'))
    # click on the frame background selects the frame
    pg.mouse.click(fr[2] - 8, fr[3] - 8); pg.wait_for_timeout(150)
    check('click on the frame background selects it', 'FRAME' in pg.text_content('#panel').upper()[:40])
    # a drag on the selected frame moves it (no marquee)
    before = kids(pg, 'main')
    ftop = box(pg, 'features')
    drag(pg, fr[2] - 8, fr[3] - 8, (ftop[0] + ftop[2]) / 2, ftop[1] + 3)
    check('selected frame moves (no marquee)', kids(pg, 'main') != before and node(pg, 'board') is not None, (before, kids(pg, 'main')))
    # --- read-only: no handles
    pg.evaluate("() => { const d = __get('meta/schema'); d.version = 99; __set('meta/schema', d); }"); pg.wait_for_timeout(400)
    click(pg, 'cta')
    check('read-only: no handles', pg.locator('#marks .rh').count() == 0)
    # --- review fixes (fresh page)
    p3 = b.new_page(viewport={'width': 1500, 'height': 1000}); e3 = []
    p3.on('pageerror', lambda e: e3.append(str(e)))
    p3.add_init_script(MOCK); p3.goto(URL); p3.wait_for_timeout(300); p3.click('#load-sample'); p3.wait_for_timeout(500)
    # zoom 50 %: the handle writes CSS px
    p3.keyboard.press('Control+-'); p3.keyboard.press('Control+-'); p3.wait_for_timeout(300)
    z = p3.evaluate("() => parseFloat(document.querySelector('#zoom-val').textContent) / 100")
    click(p3, 'cta'); c = box(p3, 'cta'); w0 = round((c[2] - c[0]) / z); e_ = handle(p3, 'e')
    drag(p3, (e_[0] + e_[2]) / 2, (e_[1] + e_[3]) / 2, (e_[0] + e_[2]) / 2 + 40 * z, (e_[1] + e_[3]) / 2)
    check('zoom: resize in CSS px', z < 1 and abs(node(p3, 'cta')['size']['w'] - (w0 + 40)) <= 1, (z, w0, node(p3, 'cta').get('size')))
    p3.keyboard.press('Control+0'); p3.wait_for_timeout(300)
    # Escape during a resize restores the element
    click(p3, 'cta'); c = box(p3, 'cta'); e_ = handle(p3, 'e'); before = node(p3, 'cta').get('size')
    p3.mouse.move((e_[0] + e_[2]) / 2, (e_[1] + e_[3]) / 2); p3.mouse.down(); p3.mouse.move((e_[0] + e_[2]) / 2 + 80, (e_[1] + e_[3]) / 2, steps=5)
    p3.keyboard.press('Escape'); p3.mouse.up(); p3.wait_for_timeout(300)
    check('Escape cancels a resize', node(p3, 'cta').get('size') == before and abs((box(p3, 'cta')[2] - box(p3, 'cta')[0]) - (c[2] - c[0])) <= 1)
    # a render during a resize keeps the live preview
    e_ = handle(p3, 'e'); p3.mouse.move((e_[0] + e_[2]) / 2, (e_[1] + e_[3]) / 2); p3.mouse.down(); p3.mouse.move((e_[0] + e_[2]) / 2 + 30, (e_[1] + e_[3]) / 2, steps=4)
    d = doc(p3); d['rev'] = d.get('rev', 1) + 1; p3.evaluate("d => __set('pages/p_home', d)", d); p3.wait_for_timeout(200)
    p3.mouse.move((e_[0] + e_[2]) / 2 + 60, (e_[1] + e_[3]) / 2, steps=4); p3.wait_for_timeout(100)
    live = box(p3, 'cta'); p3.mouse.up(); p3.wait_for_timeout(300)
    check('render during a resize: preview kept', abs((live[2] - live[0]) - node(p3, 'cta')['size']['w']) <= 1, (live, node(p3, 'cta').get('size')))
    # frame in flow: H is its h_px (no H in Size), the s handle writes h_px
    fr = box(p3, 'board'); p3.mouse.click(fr[2] - 6, fr[3] - 6); p3.wait_for_timeout(150)
    check('frame: no H in Size', p3.locator('#panel select[aria-label="Height mode"]').count() == 0 and p3.locator('#panel select[aria-label="Width mode"]').count() == 1)
    s_ = handle(p3, 's'); h0 = node(p3, 'board')['props']['h_px']
    drag(p3, (s_[0] + s_[2]) / 2, (s_[1] + s_[3]) / 2, (s_[0] + s_[2]) / 2, (s_[1] + s_[3]) / 2 + 50)
    check('frame: s handle writes h_px', node(p3, 'board')['props']['h_px'] == h0 + 50 and 'h' not in node(p3, 'board').get('size', {}), node(p3, 'board'))
    # w handle in a frame stops at the frame edge
    click(p3, 'board-note', dx=8, dy=8); bn0 = node(p3, 'board-note')['props']; w_ = handle(p3, 'w')
    drag(p3, (w_[0] + w_[2]) / 2, (w_[1] + w_[3]) / 2, (w_[0] + w_[2]) / 2 - bn0['x_px'] - 200, (w_[1] + w_[3]) / 2)
    bn = node(p3, 'board-note')['props']
    check('w handle stops at the frame edge', bn['x_px'] == 0 and bn['w_px'] == bn0['w_px'] + bn0['x_px'], (bn0, bn))
    # out of the frame into flow: the size stays
    bnb = box(p3, 'board-note'); ht = box(p3, 'hero-title')
    drag(p3, bnb[0] + 10, bnb[1] + 10, (ht[0] + ht[2]) / 2, ht[3] - 3)
    n = node(p3, 'board-note')
    check('frame -> flow keeps the width as size', n and n.get('size', {}).get('w') == bn['w_px'] and 'x_px' not in n.get('props', {}), n)
    # export with size on a row child and on an instance
    d = doc(p3); find(d['root'], 'more')['size'] = {'w': 'fill'}; find(d['root'], 'header')['size'] = {'w': 640}
    p3.evaluate("d => __set('pages/p_home', d)", d); p3.wait_for_timeout(300)
    p3.click('#export-open'); p3.wait_for_timeout(300)
    txt = p3.input_value('#exp-text')
    check('export: fill in a row', 'flex:1 1 0px;min-width:0;' in txt, txt[:200])
    hw = p3.evaluate("() => document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=header]').getBoundingClientRect().width")
    check('instance size on the canvas', abs(hw - 640) <= 1, hw)
    p3.keyboard.press('Escape')
    # preview and comment mode: no handles
    click(p3, 'cta'); p3.click('#comment-mode'); p3.wait_for_timeout(200)
    check('comment mode: no handles', p3.locator('#marks .rh').count() == 0)
    p3.click('#comment-mode'); p3.click('#preview'); p3.wait_for_timeout(200)
    check('preview: no marks', p3.locator('#marks > *').count() == 0)
    p3.click('#pv-exit'); p3.wait_for_timeout(200)
    # marquee beside the page, and Shift adds
    p3.select_option('#vp', '768'); p3.wait_for_timeout(300)
    f1, f2 = box(p3, 'f1'), box(p3, 'f2')
    host = rect(p3, '#canvas-host')
    drag(p3, host[2] + 30, f1[1] + 10, f1[2] - 10, f1[1] + 20)
    check('marquee from beside the page', selected(p3) >= 1, selected(p3))
    n1 = selected(p3)
    p3.keyboard.down('Shift'); drag(p3, host[2] + 30, (f2[1] + f2[3]) / 2 + 200, host[2] - 5, (f2[1] + f2[3]) / 2 + 210); p3.keyboard.up('Shift')
    check('Shift + marquee keeps the selection', selected(p3) >= n1, (n1, selected(p3)))
    # read-only: a click selects the inner element
    p3.select_option('#vp', '0'); p3.wait_for_timeout(300)
    p3.evaluate("() => { const d = __get('meta/schema'); d.version = 99; __set('meta/schema', d); }"); p3.wait_for_timeout(400)
    p3.click('.tabs button[data-tab=inspect]'); click(p3, 'f1', dx=6, dy=6); click(p3, 'f1-t')
    check('read-only: click selects the inner element', p3.is_visible('#ro-banner') and 'TEXT' in p3.text_content('#panel').upper()[:40], p3.text_content('#panel')[:40])
    check('no js errors (page 3)', not e3, e3)
    # --- hostile size data
    pg2 = b.new_page(viewport={'width': 1500, 'height': 1000}); e2 = []
    pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.add_init_script(MOCK); pg2.goto(URL); pg2.wait_for_timeout(300); pg2.click('#load-sample'); pg2.wait_for_timeout(500)
    d = doc(pg2); find(d['root'], 'cta')['size'] = {'w': '100px;color:red', 'h': -3, '__proto__': {'w': 5}}
    find(d['root'], 'hero-title')['size'] = 'big'
    pg2.evaluate("d => __set('pages/p_home', d)", d); pg2.wait_for_timeout(400)
    pr = '\n'.join(pg2.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))
    check('bad size: problems listed', 'size.w' in pr and 'size.h' in pr and 'size is not an object' in pr, pr)
    st = pg2.evaluate("() => document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=cta]').getAttribute('style') || ''")
    check('bad size: no style written', 'red' not in st and 'width' not in st, st)
    check('no js errors', not errs and not e2, (errs, e2))
    b.close()
except Exception as e:  # a crash is a failed check, after the checks so far
    R.append(('test run', False, repr(e)[:300]))
sys.exit(report(R))
