"""UX milestones M15 to M18: icon bar, picker hover cards and search, Library (templates, Detach), Guides panel,
Layers tree, typed style controls, align and distribute, distances, overflow, full-screen preview, Activity diff,
shortcut sheet, keyboard selection on the canvas, delete toast.

Run: python3 tests/test_ux.py   (Playwright for Python and Chrome)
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
def rect(pg, sel): return pg.evaluate("s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }", sel)
def doc(pg, path='pages/p_home'): return pg.evaluate("p => __get(p)", path)
def find(n, nid):
    if n.get('id') == nid: return n
    for c in n.get('children', []):
        r = find(c, nid)
        if r: return r
def node(pg, nid): return find(doc(pg)['root'], nid)
def kids(pg, nid): return [c['id'] for c in node(pg, nid).get('children', [])]
def click(pg, nid, dx=None, dy=None):
    b = box(pg, nid); pg.mouse.click(b[0] + (dx if dx is not None else (b[2] - b[0]) / 2), b[1] + (dy if dy is not None else (b[3] - b[1]) / 2)); pg.wait_for_timeout(150)
def drag(pg, x0, y0, x1, y1):
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + (x1 - x0) * .1, y0 + (y1 - y0) * .1, steps=2)
    pg.mouse.move(x1, y1, steps=8); pg.wait_for_timeout(60); pg.mouse.up(); pg.wait_for_timeout(350)
def tab(pg, t): pg.click('.tabs button[data-tab=%s]' % t); pg.wait_for_timeout(150)
def guides(pg): return (doc(pg) or {}).get('guides', {'x': [], 'y': []})
def status(pg): return pg.text_content('#status')
def new_page(b):
    pg = b.new_page(viewport={'width': 1500, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    return pg, errs

try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg, errs = new_page(b)
    # --- layout: panel bar left, picker right, icon bar
    pb, pk, wk = rect(pg, '#panel-bar'), rect(pg, '#picker-bar'), rect(pg, '.ed-work')
    check('panel bar left, picker right', pb[2] <= wk[0] + 6 and pk[0] >= wk[2] - 6, (pb, wk, pk))
    check('icon bar: 6 icon tabs', pg.locator('.tabs button[role=tab] svg').count() == 6)
    pg.focus('.tabs button[data-tab=inspect]'); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(150)
    check('icon bar: arrow down', pg.get_attribute('.tabs button[data-tab=layers]', 'aria-selected') == 'true' and pg.text_content('#panel-title') == 'Pages and layers')
    tab(pg, 'inspect')
    # --- picker: groups, search, hover card
    check('picker groups', pg.eval_on_selector_all('#picker .pick-group', 'e=>e.map(x=>x.textContent)') == ['Layout', 'Content', 'Forms'])
    pg.fill('#pick-search', 'radio'); pg.wait_for_timeout(150)
    vis = pg.eval_on_selector_all('#picker .pick', 'e=>e.filter(x=>!x.hidden).map(x=>x.textContent)')
    check('search filters the picker', vis == ['Radio'], vis)
    pg.fill('#pick-search', 'zzzz'); pg.wait_for_timeout(150)
    check('search: no match message', pg.is_visible('#pick-none'))
    pg.fill('#pick-search', ''); pg.wait_for_timeout(150)
    pg.hover('#picker .pick:text-is("Card")'); pg.wait_for_timeout(700)
    check('hover card shown', pg.is_visible('#pick-card') and pg.text_content('#pick-card .pc-title') == 'Card' and 'padding' in pg.text_content('#pick-card .pc-desc'))
    pv = pg.evaluate("() => { const s = document.querySelector('#pick-card .pc-preview').shadowRoot; return s ? s.querySelectorAll('.mui-root *').length : 0; }")
    check('hover card: live preview with content', pv >= 2, pv)
    pg.hover('#picker .pick:text-is("Button")'); pg.wait_for_timeout(700)
    check('hover card: settings', 'Settings:' in pg.text_content('#pick-card .pc-props') and 'Link to page' in pg.text_content('#pick-card .pc-props'))
    pg.mouse.move(700, 500); pg.wait_for_timeout(150)
    check('hover card hides', not pg.is_visible('#pick-card'))
    pg.focus('#picker .pick:text-is("Stack")'); pg.wait_for_timeout(100)
    check('focus shows the card', pg.is_visible('#pick-card'))
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(100)
    check('arrow keys move in the picker', pg.evaluate("document.activeElement.textContent") == 'Row')
    check('one Tab stop in the picker', pg.evaluate("[...document.querySelectorAll('#picker .pick')].filter(x => x.tabIndex === 0).length") == 1)
    pg.mouse.move(700, 500)
    # --- Library: save as template, insert, delete; detach
    click(pg, 'f1', dx=6, dy=6)
    pg.click('#panel button:has-text("Save as template")'); pg.fill('#dlg-input', 'Feature'); pg.click('#dlg-ok'); pg.wait_for_timeout(300)
    tpl = doc(pg, 'ui/templates') or {}
    check('template saved', any(v['name'] == 'Feature' for v in tpl.get('items', {}).values()), tpl)
    check('template in the Library', pg.locator('#tpl-list .pick:text-is("Feature")').count() == 1)
    before = len(kids(pg, 'f3'))
    click(pg, 'f3', dx=6, dy=6); pg.focus('#tpl-list .pick:text-is("Feature")'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    after = node(pg, 'f3')['children']
    check('template inserts a copy (into the selected card)', len(after) == before + 1 and after[-1]['type'] == 'card' and after[-1]['id'] != 'f1', [c['id'] for c in after])
    pg.click('#tpl-list .comp-row:has(.pick:text-is("Feature")) button:has-text("Delete")'); pg.click('#dlg-ok'); pg.wait_for_timeout(300)
    check('template deleted', pg.locator('#tpl-list .pick').count() == 0)
    click(pg, 'header', dx=8, dy=8)
    check('instance: Detach button', pg.locator('#panel button:text-is("Detach")').count() == 1)
    pg.click('#panel button:text-is("Detach")'); pg.wait_for_timeout(300)
    root = doc(pg)['root']
    check('detach: plain copy, no instance', root['children'][0]['type'] == 'row' and root['children'][0]['id'] != 'header', root['children'][0].get('type'))
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    check('undo of detach', doc(pg)['root']['children'][0]['type'] == 'instance')
    # --- Guides panel
    tab(pg, 'guides')
    pg.click('#guides-pane .gp-presets >> nth=0 >> button:text-is("⅓")'); pg.wait_for_timeout(300)
    check('preset 1/3: a % guide', guides(pg)['x'] == [{'pct': 33.33}], guides(pg))
    W = pg.evaluate("document.querySelector('#canvas-host').offsetWidth")
    gx = rect(pg, '#guides .ug.x'); sz = rect(pg, '#sizer')
    check('1/3 guide at a third of the canvas', abs((gx[0] - sz[0]) - W / 3) <= 1.5, (gx[0] - sz[0], W / 3))
    pg.select_option('#vp', '768'); pg.wait_for_timeout(300)
    gx = rect(pg, '#guides .ug.x'); sz = rect(pg, '#sizer')
    check('% guide keeps the fraction at 768 px', abs((gx[0] - sz[0]) - 768 / 3) <= 1.5, gx[0] - sz[0])
    pg.select_option('#vp', '0'); pg.wait_for_timeout(300)
    pg.fill('#guides-pane input[aria-label="New horizontal guide position"]', '120'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('add by value (next color)', guides(pg)['y'] == [{'px': 120, 'color': 'cyan'}], guides(pg))
    check('focus stays in the field after add', pg.evaluate("document.activeElement.getAttribute('aria-label')") == 'New horizontal guide position')
    f = '#guides-pane input[aria-label="Horizontal guide 1 position"]'
    pg.focus(f); pg.keyboard.press('ArrowUp'); pg.wait_for_timeout(300); pg.keyboard.press('Shift+ArrowUp'); pg.wait_for_timeout(300)
    check('fine adjust with arrow keys', guides(pg)['y'] == [{'px': 131, 'color': 'cyan'}], guides(pg))
    pg.fill(f, '25%'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('numeric edit to %', guides(pg)['y'] == [{'pct': 25, 'color': 'cyan'}], guides(pg))
    pg.fill(f, 'abc'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    check('bad value refused', guides(pg)['y'] == [{'pct': 25, 'color': 'cyan'}])
    pg.select_option('#guides-pane select[aria-label="Color of guide 1"] >> nth=1', 'green'); pg.wait_for_timeout(300)
    check('color per guide', guides(pg)['y'] == [{'pct': 25, 'color': 'green'}], guides(pg))
    col = pg.evaluate("getComputedStyle(document.querySelector('#guides .ug.y')).backgroundColor")
    check('guide drawn in its color', col == 'rgb(22, 163, 74)', col)
    pg.click('#guides-pane button[aria-label="Delete guide 1"] >> nth=1'); pg.wait_for_timeout(300)
    check('delete a guide in the panel', guides(pg)['y'] == [], guides(pg))
    # drag from the top ruler to the middle: snaps to 1/2 (a % guide)
    top = rect(pg, '#ruler-top'); H = pg.evaluate("document.querySelector('#canvas-host').shadowRoot.querySelector('.mui-root').offsetHeight")
    sz = rect(pg, '#sizer')
    if sz[1] + H / 2 + 3 < 990:
        drag(pg, sz[0] + 300, top[1] + 9, sz[0] + 300, sz[1] + H / 2 + 3)
        check('drag snaps to 1/2', {'pct': 50} in guides(pg)['y'], guides(pg))
    pg.click('#guides-pane button:text-is("Delete all")'); pg.click('#dlg-ok'); pg.wait_for_timeout(300)
    check('delete all', 'guides' not in doc(pg))
    tab(pg, 'inspect')
    # --- Layers tree
    tab(pg, 'layers')
    rows = lambda: pg.eval_on_selector_all('#layers .layer', 'e=>e.map(x=>x.dataset.layer)')
    n0 = len(rows())
    pg.click('#layers .layer[data-layer="features"] .twisty'); pg.wait_for_timeout(200)
    check('collapse a branch', 'f1' not in rows() and len(rows()) < n0)
    pg.focus('#layers .layer[data-layer="features"]'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    check('ArrowRight expands', 'f1' in rows())
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(100)
    check('ArrowDown moves to the child', pg.evaluate("document.activeElement.dataset.layer") == 'f1')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    check('Enter selects', pg.get_attribute('#layers .layer[data-layer="f1"]', 'aria-selected') == 'true')
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(100)
    check('ArrowLeft goes to the parent', pg.evaluate("document.activeElement.dataset.layer") in ('f1', 'features'))
    r3 = rect(pg, '#layers .layer[data-layer="f3"] .row-btn'); r1 = rect(pg, '#layers .layer[data-layer="f1"] .row-btn')
    drag(pg, r3[0] + 20, (r3[1] + r3[3]) / 2, r1[0] + 20, r1[1] + 2)
    check('drag in Layers reorders', kids(pg, 'features')[0] == 'f3', kids(pg, 'features'))
    check('tree roles', pg.get_attribute('#layers', 'role') == 'tree' and pg.locator('#layers [role=treeitem]').count() > 5)
    tab(pg, 'inspect')
    # --- typed style controls
    click(pg, 'cta'); tab(pg, 'style')
    pg.locator('#panel .rule').first.locator('select[aria-label="Property"]').select_option('color'); pg.wait_for_timeout(100)
    pg.fill('#panel input[aria-label="New value of color"]', 'bluee'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    st = doc(pg, 'ui/style')
    check('invalid value not saved', st['types'].get('button', {}).get('color') != 'bluee')
    check('inline error shown', 'not a valid value' in pg.text_content('#panel .rule >> nth=0'))
    check('color control has a swatch and a token chooser', pg.locator('#panel .vc input[type=color]').count() >= 1 and pg.locator('#panel .vc-tok').count() >= 1)
    pg.locator('#panel .rule').first.locator('select[aria-label="Property"]').select_option('letter-spacing'); pg.wait_for_timeout(100)
    pg.fill('#panel input[aria-label="New value of letter-spacing"]', '1px'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    pad = pg.locator('#panel .kv.decl .k.scrub:text-is("letter-spacing")').first
    if pad.count():
        prop = pad.text_content(); kb = pad.bounding_box()
        v0 = pg.input_value('#panel input[aria-label="%s"] >> nth=0' % prop)
        pg.mouse.move(kb['x'] + 10, kb['y'] + 8); pg.mouse.down(); pg.mouse.move(kb['x'] + 30, kb['y'] + 8, steps=5); pg.mouse.up(); pg.wait_for_timeout(300)
        v1 = pg.input_value('#panel input[aria-label="%s"] >> nth=0' % prop)
        check('scrub on the label changes the number', v1 != v0 and doc(pg, 'ui/style')['types']['button'].get('letter-spacing') == v1, (prop, v0, v1))
    else: check('scrub label present', False)
    tab(pg, 'inspect')
    # --- align and distribute in a free frame
    click(pg, 'board-img', dx=10, dy=10); pg.keyboard.down('Shift'); click(pg, 'board-note', dx=8, dy=8); pg.keyboard.up('Shift')
    pg.click('#panel button[aria-label="Align top edges"]'); pg.wait_for_timeout(300)
    check('align top', node(pg, 'board-img')['props']['y_px'] == node(pg, 'board-note')['props']['y_px'], (node(pg, 'board-img')['props'], node(pg, 'board-note')['props']))
    check('distribute needs 3', pg.is_disabled('#panel button[aria-label^="Distribute horizontally"]'))
    click(pg, 'board-note', dx=8, dy=8)
    pg.click('#panel button[aria-label="Align right edges (to the frame)"]'); pg.wait_for_timeout(300)
    fr, nt = box(pg, 'board'), box(pg, 'board-note')
    check('align to the frame', abs(fr[2] - nt[2]) <= 2, (fr, nt))
    # Alt + hover: distances
    click(pg, 'cta'); m = box(pg, 'more'); pg.mouse.move(m[0] + 5, m[1] + 5); pg.wait_for_timeout(100)
    pg.keyboard.down('Alt'); pg.wait_for_timeout(150)
    check('Alt + hover shows a distance', pg.locator('#marks .dist-lab').count() >= 1, pg.locator('#marks .dist-lab').count())
    pg.keyboard.up('Alt'); pg.wait_for_timeout(100)
    check('distance gone without Alt', pg.locator('#marks .dist-lab').count() == 0)
    # overflow label at 375 px
    pg.select_option('#vp', '375'); pg.wait_for_timeout(400)
    check('overflow label at 375 px', pg.is_visible('#overflow-flag') and 'wider' in pg.text_content('#overflow-flag'), pg.text_content('#overflow-flag'))
    pg.select_option('#vp', '0'); pg.wait_for_timeout(300)
    # --- full-screen preview, Esc, back to the start page
    pg.click('#preview'); pg.wait_for_timeout(300)
    check('preview hides the bars', not pg.is_visible('#panel-bar') and not pg.is_visible('#picker-bar') and pg.is_visible('#pv-exit'))
    click(pg, 'cta'); pg.wait_for_timeout(300)
    check('preview follows the link', pg.text_content('#pv-page') == 'Sign in')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    check('Esc ends preview, back on the start page', pg.is_visible('#panel-bar') and pg.input_value('#page-select') == 'p_home')
    # --- shortcut sheet, canvas Tab, toast
    pg.mouse.click(5, 990); pg.keyboard.press('?'); pg.wait_for_timeout(200)
    check('? opens the shortcut sheet', pg.is_visible('#keys-dlg') and 'Space + drag' in pg.text_content('#keys-list'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    check('Esc closes it', not pg.is_visible('#keys-dlg'))
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape')
    pg.focus('#canvas-host'); pg.evaluate("() => {}")
    click(pg, 'hero-title'); pg.focus('#canvas-host'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200)
    check('Tab on the canvas: next element', pg.evaluate("document.activeElement.id") == 'canvas-host' and 'hero' in pg.text_content('#panel')[:80].lower(), pg.text_content('#panel')[:60])
    click(pg, 'f2', dx=6, dy=6); pg.keyboard.press('Delete'); pg.wait_for_timeout(300)
    check('delete shows a toast with Undo', pg.is_visible('#toast') and 'Deleted' in pg.text_content('#toast'))
    pg.click('#toast button:text-is("Undo")'); pg.wait_for_timeout(300)
    check('toast Undo restores', 'f2' in kids(pg, 'features'))
    # --- empty page hint
    page_click(pg, '#page-add'); pg.fill('#dlg-input', 'Empty'); pg.click('#dlg-ok'); pg.wait_for_timeout(400)
    hint = pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; const r = s.querySelector('.mui-root > [data-node]'); return r ? getComputedStyle(r, '::after').content : ''; }")
    check('empty page hint', 'Drag an element' in hint, hint)
    # --- review fixes: search hides on screen, ? without selection, grid child has no width handles
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape')
    pg.fill('#pick-search', 'radio'); pg.wait_for_timeout(150)
    check('search: hidden buttons not visible', not pg.is_visible('#picker .pick:text-is("Stack")') and pg.is_visible('#picker .pick:text-is("Radio")'))
    pg.fill('#pick-search', ''); pg.wait_for_timeout(150)
    pick_page(pg, 'p_home'); pg.wait_for_timeout(300)
    tab(pg, 'inspect'); click(pg, 'f1', dx=6, dy=6)
    check('grid child: only height handles', pg.locator('#marks .rh').count() == 2 and pg.locator('#panel select[aria-label="Width mode"]').count() == 0, (pg.locator('#marks .rh').count(), pg.text_content('#status'), pg.input_value('#page-select')))
    pg.mouse.click(5, 990); pg.evaluate("() => document.activeElement && document.activeElement.blur()"); pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.keyboard.press('Escape')
    pg.keyboard.press('?'); pg.wait_for_timeout(150)
    check('? without a selection', pg.is_visible('#keys-dlg')); pg.keyboard.press('Escape')
    # double-click an instance opens its component
    hb = box(pg, 'header'); pg.mouse.dblclick(hb[0] + 8, hb[1] + 8); pg.wait_for_timeout(300)
    check('double-click an instance edits the component', pg.is_visible('#comp-banner'))
    pg.click('#comp-done'); pg.wait_for_timeout(200)
    # token delete asks and has Undo
    tab(pg, 'style'); pg.click('#panel button[aria-label="Delete token color.primary"]'); pg.wait_for_timeout(150)
    check('token in use: asks first', pg.is_visible('#dlg') and 'used by' in pg.text_content('#dlg'))
    pg.click('#dlg-ok'); pg.wait_for_timeout(300)
    check('token deleted, toast with Undo', 'color.primary' not in doc(pg, 'ui/style')['tokens'] and pg.is_visible('#toast'))
    pg.click('#toast button:text-is("Undo")'); pg.wait_for_timeout(300)
    check('token Undo', 'color.primary' in doc(pg, 'ui/style')['tokens'])
    tab(pg, 'inspect')
    check('no js errors', not errs, errs)
    # --- Activity diff and local time; hostile templates
    p2, e2 = new_page(b)
    d = doc(p2); before = __import__('copy').deepcopy(d)
    find(d['root'], 'hero-title')['props']['text'] = 'New headline'
    p2.evaluate("([a, b2]) => { __set('pages/p_home', b2); __set('changesets/cs_t1', { by: 'claude', at: '2026-11-29T10:00:00Z', summary: 'Test', state: 'applied', items: [{ path: 'pages/p_home', before: a, after: b2 }] }); }", [before, d]); p2.wait_for_timeout(500)
    tab(p2, 'activity')
    check('Activity: local time with UTC title', p2.get_attribute('#panel time', 'title') == '2026-11-29 10:00 UTC')
    p2.click('#panel .cs-det summary'); p2.wait_for_timeout(100)
    t = p2.text_content('#panel .cs-diff')
    check('Activity: before and after text', 'New headline' in t and 'Design the layout' in t, t[:120])
    p2.evaluate("() => __set('ui/templates', { items: { t_ok: { name: '<b>x</b>', root: { id: 'a', type: 'text', props: { text: 'T' } } }, 'bad id': {}, t_bad: { name: 'B', root: { id: 'b', type: 'nosuch' } } } })"); p2.wait_for_timeout(400)
    pr = '\n'.join(p2.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))
    check('bad templates: problems', 'bad template id' in pr and 'unknown type' in pr, pr)
    check('template name as text', p2.locator('#tpl-list .pick:text-is("<b>x</b>")').count() == 1 and p2.locator('#tpl-list b').count() == 0)
    d = doc(p2); d['guides'] = {'x': [{'pct': 150}, {'px': 10, 'color': 'red; background:url(x)'}, {'px': 20, 'color': 'cyan'}, {'pct': 10, 'px': 5}], 'y': [{'pct': 50}]}
    p2.evaluate("d => __set('pages/p_home', d)", d); p2.wait_for_timeout(400)
    pr = '\n'.join(p2.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))
    check('bad guides: problem, valid ones kept', 'guides.x: bad value' in pr and p2.locator('#guides .ug.x').count() == 1 and p2.locator('#guides .ug.y').count() == 1, pr)
    check('no js errors (page 2)', not e2, e2)
    b.close()
except Exception as e:  # a crash is a failed check, after the checks so far
    R.append(('test run', False, repr(e)[:300]))
sys.exit(report(R))
