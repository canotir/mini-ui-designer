"""Guide lines, viewport drop-down, resizable bars, sections, page drop-down (M13).

Run: python3 tests/test_guides.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, MOCK, CHROME, report, pick_page, page_click  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

R = []
def check(n, c, i=''): R.append((n, bool(c), i))
def box(pg, node): return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const e=s.querySelector('[data-node="'+id+'"]'); if (!e) return null; const r=e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }""", node)
def rect(pg, sel): return pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }", sel)
def doc(pg, path='pages/p_home'): return pg.evaluate("p => __get(p)", path)
def _flat(g):  # {px: n} (default color) -> n; other guides stay objects
    return g['px'] if isinstance(g, dict) and set(g) == {'px'} else g
def guides(pg, path='pages/p_home'):
    g = (doc(pg, path) or {}).get('guides', {'x': [], 'y': []})
    return {k: [_flat(v) for v in g.get(k, [])] for k in ('x', 'y')}
def find(n, nid):
    if n.get('id') == nid: return n
    for c in n.get('children', []):
        r = find(c, nid)
        if r: return r
def problems(pg): return '\n'.join(pg.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))
def drag(pg, x0, y0, x1, y1, alt=False):
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.2, steps=2)
    if alt: pg.keyboard.down('Alt')
    pg.mouse.move(x1, y1, steps=8); pg.wait_for_timeout(60)
    pg.mouse.up()
    if alt: pg.keyboard.up('Alt')
    pg.wait_for_timeout(300)

try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1500, 'height': 1000})
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    sz = rect(pg, '#sizer'); top = rect(pg, '#ruler-top'); left = rect(pg, '#ruler-left')
    # --- new guides from the rulers
    drag(pg, sz[0] + 300, top[1] + 9, sz[0] + 300, sz[1] + 203)
    g = guides(pg)
    check('top ruler: horizontal guide, snapped', len(g['y']) == 1 and g['x'] == [], g)
    y1 = g['y'][0] if g['y'] else None
    drag(pg, left[0] + 9, sz[1] + 300, sz[0] + 101, sz[1] + 300, alt=True)
    g = guides(pg)
    check('left ruler with Alt: vertical guide, no snap', g['x'] == [101], g)
    check('guides drawn', pg.locator('#guides .ug.x').count() == 1 and pg.locator('#guides .ug.y').count() == 1)
    # --- exact value: double-click a guide
    gx = rect(pg, '#guides .ug.x')
    pg.mouse.dblclick(gx[0], sz[1] + 400); pg.wait_for_timeout(150)
    check('double-click opens the value dialog', pg.is_visible('#dlg-input') and pg.input_value('#dlg-input') == '101')
    pg.fill('#dlg-input', '123'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('exact value saved', guides(pg)['x'] == [123], guides(pg))
    pg.mouse.dblclick(rect(pg, '#guides .ug.x')[0], sz[1] + 400); pg.wait_for_timeout(150)
    pg.fill('#dlg-input', '12x'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    check('bad value refused', guides(pg)['x'] == [123] and 'whole number' in pg.text_content('#status'))
    # double-click on the left ruler: the Guides panel, at the field for a vertical guide (as a drag from it)
    lr = rect(pg, '#ruler-left'); pg.mouse.dblclick(lr[0] + 9, sz[1] + 250); pg.wait_for_timeout(200)
    check('ruler double-click: guide field focused', pg.evaluate("document.activeElement.getAttribute('aria-label')") == 'New vertical guide position', pg.evaluate("document.activeElement.getAttribute('aria-label')"))
    pg.keyboard.type('640'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    pg.click('.tabs button[data-tab=inspect]'); pg.wait_for_timeout(100)
    check('ruler double-click adds a guide', guides(pg)['x'] == [123, {'px': 640, 'color': 'green'}], guides(pg))
    # --- move and delete
    gy = rect(pg, '#guides .ug.y')
    drag(pg, sz[0] + 500, gy[1], sz[0] + 500, gy[1] + 80, alt=True)
    check('drag moves the guide', guides(pg)['y'] == [y1 + 80], (y1, guides(pg)))
    gy = rect(pg, '#guides .ug.y')
    drag(pg, sz[0] + 500, gy[1], sz[0] + 500, top[1] + 5)
    check('drag onto the ruler deletes', guides(pg)['y'] == [], guides(pg))
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    check('undo restores the guide', guides(pg)['y'] == [y1 + 80], guides(pg))
    # --- snapping in a free frame to a guide
    img = box(pg, 'board-img')
    fr_left = pg.evaluate("""() => { const s=document.querySelector('#canvas-host').shadowRoot; const f=s.querySelector('[data-node="board-img"]').parentElement.closest('[data-node]'); return f.getBoundingClientRect().left + f.clientLeft; }""")
    gpos = round(fr_left - sz[0]) + 141   # canvas px: 141 px right of the frame's inner left edge
    pg.mouse.dblclick(rect(pg, '#guides .ug.x')[0], sz[1] + 400); pg.wait_for_timeout(150)
    pg.fill('#dlg-input', str(gpos)); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    a = box(pg, 'board-note')
    drag(pg, a[0] + 6, a[1] + 6, sz[0] + gpos + 3 + 6, a[1] + 6)
    n = find(doc(pg)['root'], 'board-note')['props']
    check('frame child snaps to a user guide', n['x_px'] == 141, (n, gpos))
    # --- toggle and stored state
    pg.click('#show-guides'); pg.wait_for_timeout(200)
    check('Guides off: lines hidden', pg.locator('#guides .ug').count() == 0 and pg.get_attribute('#show-guides', 'aria-pressed') == 'false')
    pg.reload(); pg.wait_for_timeout(500); pg.click('#load-sample'); pg.wait_for_timeout(500)   # the test store is empty after a reload
    check('Guides off kept after reload', pg.get_attribute('#show-guides', 'aria-pressed') == 'false')
    pg.click('#show-guides'); pg.wait_for_timeout(200)
    sz = rect(pg, '#sizer')
    pg.click('.tabs button[data-tab=guides]'); pg.fill('#guides-pane input[aria-label="New vertical guide position"]', '250'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('Guides on again', pg.locator('#guides .ug').count() == 1 and guides(pg)['x'] == [250], guides(pg))
    pg.click('#preview'); pg.wait_for_timeout(200)
    check('no guides in preview', pg.locator('#guides .ug').count() == 0)
    pg.click('#pv-exit'); pg.wait_for_timeout(200)
    pg.click('#export-open'); pg.wait_for_timeout(300)
    check('guides not in the export', 'guide' not in pg.input_value('#exp-text').lower())
    pg.keyboard.press('Escape')
    # --- hostile guide data
    d = doc(pg); d['guides'] = {'x': [10, -5, 'a', 1.5, 10], 'y': 'no', '__proto__': [1]}
    pg.evaluate("d => __set('pages/p_home', d)", d); pg.wait_for_timeout(300)
    pr = problems(pg)
    check('bad guides: problems listed', 'guides.x: bad value' in pr and 'guides.y must be a list' in pr, pr)
    check('bad guides: valid one kept', pg.locator('#guides .ug.x').count() == 1 and pg.locator('#guides .ug.y').count() == 0)
    # --- viewport drop-down
    pg.select_option('#vp', '1024'); pg.wait_for_timeout(200)
    check('viewport 1024', pg.evaluate("document.querySelector('#canvas-host').offsetWidth") == 1024)
    pg.select_option('#vp', '-1'); pg.wait_for_timeout(100)
    check('custom: field shown', pg.is_visible('#vp-custom'))
    pg.fill('#vp-custom', '555'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    check('custom width 555', pg.evaluate("document.querySelector('#canvas-host').offsetWidth") == 555)
    pg.fill('#vp-custom', '50'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    check('custom too small refused', pg.evaluate("document.querySelector('#canvas-host').offsetWidth") == 555 and 'Width' in pg.text_content('#status'))
    # --- bars: resize, keys, reset, max
    sl = rect(pg, '#split-left')
    drag(pg, sl[0] + 2, 500, sl[0] + 102, 500)
    w = pg.evaluate("document.querySelector('.ed-right').getBoundingClientRect().width")   # panel bar, now on the left
    check('left bar resized by drag', abs(w - 480) <= 2, w)
    pg.focus('#split-right'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(100)
    w = pg.evaluate("document.querySelector('.ed-left').getBoundingClientRect().width")   # picker bar, now on the right
    check('right bar: arrow key widens', abs(w - 256) <= 2, w)
    sr_ = rect(pg, '#split-right')
    drag(pg, sr_[0] + 2, 500, 10, 500)
    w = pg.evaluate("document.querySelector('.ed-left').getBoundingClientRect().width")
    check('right bar: max (half window or room for the canvas)', abs(w - min(750, 1500 - 480 - 320 - 10)) <= 2, w)
    # --- sections
    pg.click('.sec[data-sec=add] .sec-t'); pg.wait_for_timeout(100)
    check('section closes', not pg.is_visible('#picker'))
    pg.reload(); pg.wait_for_timeout(500); pg.click('#load-sample'); pg.wait_for_timeout(500)
    w = pg.evaluate("document.querySelector('.ed-right').getBoundingClientRect().width")
    check('kept after reload: width, closed section, viewport', abs(w - 480) <= 2 and not pg.is_visible('#picker')
          and pg.input_value('#vp') == '-1' and pg.input_value('#vp-custom') == '555', (w, pg.input_value('#vp')))
    pg.dblclick('#split-left'); pg.wait_for_timeout(100)
    w = pg.evaluate("document.querySelector('.ed-right').getBoundingClientRect().width")
    check('double-click: default width', abs(w - 380) <= 2, w)
    pg.click('.sec[data-sec=add] .sec-t'); pg.wait_for_timeout(100)
    check('section opens', pg.is_visible('#picker'))
    # --- page drop-down
    check('page drop-down: first page, Up off, Down on', pg.input_value('#page-select') == 'p_home'
          and pg.is_disabled('#page-up') and not pg.is_disabled('#page-down'))
    page_click(pg, '#page-down'); pg.wait_for_timeout(300)
    check('Down moves the page', doc(pg, 'ui/pages')['order'] == ['p_login', 'p_home'])
    check('Preview and Export in the top bar', pg.locator('header.ed-bar #preview').count() == 1 and pg.locator('header.ed-bar #export-open').count() == 1)
    # --- review fixes (new page)
    p2 = b.new_page(viewport={'width': 1500, 'height': 1000}); e2 = []
    p2.on('pageerror', lambda e: e2.append(str(e)))
    p2.add_init_script(MOCK); p2.goto(URL); p2.wait_for_timeout(300)
    p2.click('#load-sample'); p2.wait_for_timeout(500)
    cta = box(p2, 'cta'); sz = rect(p2, '#sizer')
    gx = round(cta[0] - sz[0])
    d = doc(p2); d['guides'] = {'x': [gx], 'y': [100]}
    p2.evaluate("d => __set('pages/p_home', d)", d); p2.wait_for_timeout(400)
    # a click 3 px inside an element at a guide reaches the element
    p2.mouse.click(cta[0] + 3, (cta[1] + cta[3]) / 2); p2.wait_for_timeout(200)
    check('click next to a guide selects the element', 'id cta' in p2.text_content('#panel'), p2.text_content('#panel')[:80])
    # a render during a guide drag does not break the drag
    gy = rect(p2, '#guides .ug.y')
    p2.mouse.move(sz[0] + 600, gy[1]); p2.mouse.down(); p2.mouse.move(sz[0] + 600, gy[1] + 30, steps=4)
    d = doc(p2); d['rev'] = d.get('rev', 1) + 1
    p2.evaluate("d => __set('pages/p_home', d)", d); p2.wait_for_timeout(200)
    p2.keyboard.down('Alt'); p2.mouse.move(sz[0] + 600, gy[1] + 60, steps=4); p2.mouse.up(); p2.keyboard.up('Alt'); p2.wait_for_timeout(300)
    check('render during a guide drag: move kept', guides(p2)['y'] == [160], guides(p2))
    check('render during a guide drag: tip hidden', p2.evaluate("getComputedStyle(document.querySelector('#guide-tip')).display") == 'none')
    # guides far outside the canvas do not stretch the work area
    d = doc(p2); d['guides'] = {'x': [gx, 10000], 'y': [160, 10000]}
    p2.evaluate("d => __set('pages/p_home', d)", d); p2.wait_for_timeout(300)
    sw = p2.evaluate("[document.querySelector('.ed-scroll').scrollWidth, document.querySelector('.ed-scroll').scrollHeight]")
    check('far guides do not stretch the scroll area', sw[0] < 3000 and sw[1] < 3000, sw)
    # duplicate page keeps the guides
    page_click(p2, '#page-dup'); p2.wait_for_timeout(400)
    nid = p2.input_value('#page-select')
    check('duplicate page copies the guides', nid != 'p_home' and guides(p2, ) is not None and guides(p2, 'pages/' + nid) == {'x': [gx, 10000], 'y': [160, 10000]}, guides(p2, 'pages/' + nid))
    pick_page(p2, 'p_home'); p2.wait_for_timeout(300)
    # component view: no guides
    p2.click('#comp-list .lnk:has-text("Edit")'); p2.wait_for_timeout(300)
    check('component view: no guides', p2.locator('#guides .ug').count() == 0)
    p2.click('#comp-done'); p2.wait_for_timeout(300)
    # tabs: arrow keys
    p2.focus('.tabs button[data-tab=inspect]'); p2.keyboard.press('ArrowRight'); p2.wait_for_timeout(150)
    check('arrow key on a tab: next tab', p2.get_attribute('.tabs button[data-tab=layers]', 'aria-selected') == 'true')
    # custom viewport without a value: back to the current width
    p2.select_option('#vp', '-1'); p2.fill('#vp-custom', ''); p2.focus('#show-guides'); p2.wait_for_timeout(150)
    check('custom without value: back to Fill', p2.input_value('#vp') == '0' and not p2.is_visible('#vp-custom'))
    # two wide bars leave room for the canvas
    p2.set_viewport_size({'width': 1150, 'height': 900}); p2.wait_for_timeout(200)
    p2.focus('#split-left'); p2.keyboard.press('End'); p2.focus('#split-right'); p2.keyboard.press('End'); p2.wait_for_timeout(200)
    ww = p2.evaluate("document.querySelector('.ed-work').getBoundingClientRect().width")
    check('both bars at max: canvas area at least 320 px', ww >= 318, ww)
    check('no js errors (page 2)', not e2, e2)
    # --- hostile layout storage
    pg.evaluate("() => localStorage.setItem('mini-ui:layout-2', JSON.stringify({left: 'x; width: 9999px', right: -4, closed: ['<b>', 1], viewport: 99999}))")
    pg.reload(); pg.wait_for_timeout(700)
    w = pg.evaluate("[document.querySelector('.ed-left').getBoundingClientRect().width, document.querySelector('.ed-right').getBoundingClientRect().width]")
    check('bad stored layout: defaults', abs(w[0] - 240) <= 2 and abs(w[1] - 380) <= 2 and pg.input_value('#vp') == '0', w)
    check('no js errors', not errs, errs)
    b.close()
except Exception as e:  # a crash is a failed check, after the checks so far
    R.append(('test run', False, repr(e)[:300]))
sys.exit(report(R))
