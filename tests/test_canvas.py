"""Canvas tools (M11): zoom, rulers, pan, snapping. Changes of Claude (M12): Activity, undo, conflicts,
schema upgrade, hostile changesets.

Run: python3 tests/test_canvas.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, MOCK, CHROME, report  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

R = []
def check(n, c, i=''): R.append((n, bool(c), i))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def box(pg, node): return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const e=s.querySelector('[data-node="'+id+'"]'); if (!e) return null; const r=e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }""", node)
def doc(pg, path='pages/p_home'): return pg.evaluate("p => __get(p)", path)
def find(n, nid):
    if n.get('id') == nid: return n
    for c in n.get('children', []):
        r = find(c, nid)
        if r: return r
def problems(pg): return '\n'.join(pg.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))
def drag(pg, x0, y0, x1, y1, alt=False, check_mid=None):
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0 + 8, y0 + 8, steps=2)
    if alt: pg.keyboard.down('Alt')
    pg.mouse.move(x1, y1, steps=8); pg.wait_for_timeout(60)
    mid = check_mid() if check_mid else None
    pg.mouse.up()
    if alt: pg.keyboard.up('Alt')
    pg.wait_for_timeout(250)
    return mid

try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1500, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    # --- zoom
    pg.click('#zoom button[data-z="+"]'); pg.wait_for_timeout(200)
    check('zoom in to 110 %', pg.text_content('#zoom-val') == '110%' and 'scale(1.1)' in pg.evaluate("document.querySelector('#canvas-host').style.transform"))
    pg.click('#zoom button[data-z="1"]'); pg.wait_for_timeout(150)
    for _ in range(3): pg.click('#zoom button[data-z="-"]')
    pg.wait_for_timeout(200)
    z = pg.evaluate("parseFloat(document.querySelector('#zoom-val').textContent) / 100")
    check('zoom out to 67 %', abs(z - 0.67) < 0.001, z)
    hw = pg.evaluate("[document.querySelector('#canvas-host').offsetWidth, document.querySelector('#canvas-host').offsetHeight]")
    sz = pg.evaluate("[document.querySelector('#sizer').offsetWidth, document.querySelector('#sizer').offsetHeight]")
    check('sizer = design size x zoom', abs(sz[0] - hw[0] * z) < 2 and abs(sz[1] - hw[1] * z) < 2, (hw, sz))
    check('rulers have labels', pg.locator('#ruler-top span').count() > 3 and pg.locator('#ruler-left span').count() > 3)
    # drag in a free frame under zoom: screen px / zoom = CSS px, snapped to 8 px
    n0 = find(doc(pg)['root'], 'board-note')['props']['x_px']
    a = box(pg, 'board-note')
    drag(pg, a[0] + 6, a[1] + 6, a[0] + 6 + 67, a[1] + 6, alt=True)
    n1 = find(doc(pg)['root'], 'board-note')['props']['x_px']
    check('zoomed drag: 67 screen px = 100 CSS px (Alt: no snap)', abs((n1 - n0) - 100) <= 2, (n0, n1))
    pg.click('#zoom button[data-z="1"]'); pg.wait_for_timeout(200)
    a = box(pg, 'board-note')
    drag(pg, a[0] + 6, a[1] + 6, a[0] + 6 + 37, a[1] + 6 + 5)
    p2 = find(doc(pg)['root'], 'board-note')['props']
    check('grid snap: multiples of 8', p2['x_px'] % 8 == 0 and p2['y_px'] % 8 == 0, p2)
    # edge snap to the image's right edge (x = 320) with a guide line
    img = box(pg, 'board-img'); a = box(pg, 'board-note')
    tgt = img[2] + 3 - (a[0] - (a[0] + 6)) - 6   # pointer so that the note's left edge lands 3 px right of the image's right edge
    mid = drag(pg, a[0] + 6, a[1] + 6, img[2] + 3 + 6, a[1] + 6, check_mid=lambda: pg.evaluate("getComputedStyle(document.querySelector('#guide-x')).display"))
    p3 = find(doc(pg)['root'], 'board-note')['props']
    check('edge snap to a sibling (x = 320)', p3['x_px'] == 320, p3)
    check('guide line during the snap', mid == 'block', mid)
    # pin position under zoom
    pg.click('#zoom button[data-z="-"]'); pg.wait_for_timeout(150); pg.click('#zoom button[data-z="-"]'); pg.wait_for_timeout(200)
    pg.click('#comment-mode'); c = box(pg, 'cta'); pg.mouse.click(c[0] + 5, c[1] + 5); pg.wait_for_timeout(200)
    pg.keyboard.type('zoomed'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(300); pg.keyboard.press('Escape')
    pin = sh(pg, "const r = s.querySelector('.mui-pin').getBoundingClientRect(); return [r.left, r.right, r.top]")
    c = box(pg, 'cta')
    check('pin at the element under zoom', c[0] <= pin[1] and pin[0] <= c[2] + 4 and abs(pin[2] - (c[1] - 8 * 0.9 * 0.75)) < 12, (pin, c))
    # fit and pan
    pg.click('#vp button[data-vp="1280"]'); pg.wait_for_timeout(150); pg.click('#zoom button[data-z="1"]'); pg.wait_for_timeout(150)
    pg.click('#zoom button[data-z="fit"]'); pg.wait_for_timeout(250)
    zf = pg.evaluate("parseFloat(document.querySelector('#zoom-val').textContent) / 100")
    check('fit makes 1280 px fit', zf < 1 and pg.evaluate("document.querySelector('#sizer').offsetWidth") <= pg.evaluate("document.querySelector('.ed-scroll').clientWidth"), zf)
    for _ in range(6): pg.click('#zoom button[data-z="+"]')
    pg.wait_for_timeout(250)
    sc0 = pg.evaluate("document.querySelector('.ed-scroll').scrollLeft")
    pg.mouse.move(900, 500); pg.keyboard.down('Space'); pg.mouse.down(); pg.mouse.move(700, 500, steps=5); pg.mouse.up(); pg.keyboard.up('Space'); pg.wait_for_timeout(150)
    sc1 = pg.evaluate("document.querySelector('.ed-scroll').scrollLeft")
    check('space + drag pans', sc1 - sc0 >= 150, (sc0, sc1))
    pg.mouse.move(900, 500); pg.keyboard.down('Control'); pg.mouse.wheel(0, 200); pg.keyboard.up('Control'); pg.wait_for_timeout(200)
    check('ctrl + wheel zooms out', pg.text_content('#zoom-val') != '200%', pg.text_content('#zoom-val'))
    pg.click('#vp button[data-vp="0"]'); pg.click('#zoom button[data-z="1"]'); pg.wait_for_timeout(250)
    # --- M12: a change of Claude
    before = doc(pg); after = copy.deepcopy(before)
    find(after['root'], 'hero-title')['props']['text'] = 'From Claude'
    after['root']['children'][1]['children'][0]['children'].append({'id': 'claude-new', 'type': 'text', 'props': {'text': 'New line'}})
    after['rev'] += 1; after['by'] = 'claude'
    st_before = doc(pg, 'ui/style'); st_after = copy.deepcopy(st_before); st_after['tokens']['color.primary'] = '#aa0000'
    pg.evaluate("([a, s]) => { __set('pages/p_home', a); __set('ui/style', s); }", [after, st_after])
    pg.evaluate("""([b, a, sb, sa]) => __set('changesets/cs_1', {at: '2026-11-28T20:00:00Z', by: 'claude', summary: 'Retitle the hero <b>x</b>',
      comments: [], state: 'applied', items: [{path: 'pages/p_home', before: b, after: a}, {path: 'ui/style', before: sb, after: sa}]})""", [before, after, st_before, st_after])
    pg.wait_for_timeout(400)
    check('activity count', pg.text_content('#cs-count') == '(1)', pg.text_content('#cs-count'))
    pg.click('.tabs button[data-tab=activity]'); pg.wait_for_timeout(200)
    t = pg.text_content('#panel')
    check('activity lists the change', 'Retitle the hero <b>x</b>' in t and '1 added, 0 removed, 1 changed' in t and 'tokens.color.primary' in t, t[:400])
    pg.click('#panel .cs button:has-text("Show")'); pg.wait_for_timeout(300)
    check('show selects the changed nodes', sh(pg, "return s.querySelectorAll('.mui-sel').length") == 2)
    pg.click('#panel .cs button:has-text("Undo this change")'); pg.wait_for_timeout(150); pg.click('#dlg-ok'); pg.wait_for_timeout(500)
    check('undo restores the page and the style', find(doc(pg)['root'], 'hero-title')['props']['text'] == 'Design the layout. Style it once.' and doc(pg, 'ui/style')['tokens']['color.primary'] == '#0e7c86')
    check('changeset marked undone', doc(pg, 'changesets/cs_1')['state'] == 'undone')
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(400)
    check('ctrl+z redoes the change of Claude', find(doc(pg)['root'], 'hero-title')['props']['text'] == 'From Claude')
    # conflict: the user changed the page after Claude
    pg.evaluate("""([b, a, sb, sa]) => __set('changesets/cs_2', {at: '2026-11-28T21:00:00Z', by: 'claude', summary: 'Second', state: 'applied',
      items: [{path: 'pages/p_home', before: b, after: a}, {path: 'ui/style', before: sb, after: sa}]})""", [before, after, st_before, doc(pg, 'ui/style')])
    pg.wait_for_timeout(300)
    c = box(pg, 'more'); pg.mouse.click(c[0] + 4, c[1] + 4); pg.keyboard.press('Delete'); pg.wait_for_timeout(400)
    pg.click('.tabs button[data-tab=activity]'); pg.wait_for_timeout(200)
    pg.locator('#panel .cs[data-cs=cs_2] button:has-text("Undo this change")').click(); pg.wait_for_timeout(200)
    msg = pg.text_content('#dlg-text')
    check('conflict named in the dialog', '1 of 2 documents changed' in msg and 'Page Home' in msg, msg)
    pg.click('#dlg-ok'); pg.wait_for_timeout(500)
    check('conflict: the page is kept, the other one undone', 'more' not in json.dumps(doc(pg)) and doc(pg, 'ui/style')['tokens']['color.primary'] == '#0e7c86')
    check('undo notes name the skipped document', 'pages/p_home' in doc(pg, 'changesets/cs_2').get('undoNotes', ''))
    # hostile changesets
    pg.evaluate("() => __set('changesets/cs_bad', {at: 'x', items: [{path: 'comments/c_x', before: null, after: {}}]})")
    pg.evaluate("() => __set('changesets/Bad', {items: []})")
    pg.wait_for_timeout(300)
    pr = problems(pg)
    check('bad changesets reported', 'changesets/cs_bad: not a valid changeset' in pr and 'changesets/Bad: not a valid changeset' in pr, pr[-300:])
    # schema upgrade of a version 1 design
    pg.evaluate("() => __set('meta/schema', {version: 1})"); pg.wait_for_timeout(300)
    check('version 1 opens editable', not pg.is_visible('#ro-banner'))
    c = box(pg, 'hero-text'); pg.mouse.click(c[0] + 4, c[1] + 4); pg.keyboard.press('Control+d'); pg.wait_for_timeout(500)
    check('first edit writes version 2', doc(pg, 'meta/schema')['version'] == 2)
    check('no js errors', not errs, errs)
    b.close()
except Exception as e:
    R.append(('test run', False, repr(e)[:400]))
sys.exit(report(R))
