"""Editing: select, inspector, picker click and drag, move, free frame, undo, components, style, comments, pages, preview.

Run: python3 tests/test_edit.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report, pick_page, page_click  # noqa: E402
import json
from playwright.sync_api import sync_playwright
R = []
def check(name, cond, info=''): R.append((name, bool(cond), info))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def center(pg, node):
    return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const r=s.querySelector('[data-node="'+id+'"]').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2, r.left, r.top, r.right, r.bottom]; }""", node)
def drag(pg, x0, y0, x1, y1):
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0+10, y0+10, steps=3); pg.mouse.move(x1, y1, steps=8); pg.wait_for_timeout(50); pg.mouse.up(); pg.wait_for_timeout(150)
def click_node(pg, node):
    if not pg.evaluate("id => !!document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=\"'+id+'\"]')", node):
        R.append(('click_node ' + node, False, 'missing')); return
    c = center(pg, node); pg.mouse.click(c[0], c[1]); pg.wait_for_timeout(100)
def ls(pg, path): return pg.evaluate("p => JSON.parse(localStorage.getItem('mini-ui:'+p))", path)
def kids(pg, path, node):
    d = ls(pg, path)
    def find(n):
        if n.get('id') == node: return n
        for c in n.get('children', []):
            r = find(c)
            if r: return r
    return [c['id'] for c in find(d['root']).get('children', [])]
def problems(pg): return pg.eval_on_selector_all('#problems li', 'e => e.map(x => x.textContent)')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':1500,'height':1000})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(400)
    check('sample: no problems', problems(pg) == ['None'], problems(pg))
    H = 'pages/p_home'
    # select + inspector
    click_node(pg, 'hero-title')
    check('select: inspector heading', pg.text_content('#panel .insp-name') == 'heading')
    check('select: outline class', sh(pg, "return s.querySelector('[data-node=hero-title]').classList.contains('mui-sel')"))
    check('select: layer current', pg.text_content('#layers [aria-current=true]').startswith('heading'))
    pg.fill('#f-text', 'New title'); pg.press('#f-text', 'Tab'); pg.wait_for_timeout(300)
    check('edit text: canvas', sh(pg, "return s.querySelector('[data-node=hero-title]').textContent") == 'New title')
    check('edit text: stored', ls(pg, H)['root']['children'][1]['children'][0]['children'][0]['props']['text'] == 'New title')
    check('edit text: rev 2', ls(pg, H)['rev'] == 2, ls(pg, H)['rev'])
    # picker click adds after selection
    click_node(pg, 'hero-title')
    pg.click('#picker .pick:text-is("Button")'); pg.wait_for_timeout(300)
    hk = kids(pg, H, 'hero')
    check('picker click: after selection', hk[0] == 'hero-title' and hk[1].startswith('button-'), hk)
    check('picker click: new selected', pg.text_content('#panel .insp-name') == 'button')
    # drag from picker into grid (end of grid area)
    fc = center(pg, 'f3')
    pk = pg.locator('#picker .pick:text-is("Text")').bounding_box()
    drag(pg, pk['x']+10, pk['y']+10, fc[4]-3, fc[1])
    fk = kids(pg, H, 'features')
    check('drag new: into grid after f3', len(fk) == 4 and fk[3].startswith('text-'), fk)
    # move cta after more
    c1 = center(pg, 'cta'); c2 = center(pg, 'more')
    drag(pg, c1[0], c1[1], c2[4]-3, c2[1])
    ak = kids(pg, H, 'hero-actions')
    check('drag move: reorder', ak == ['more', 'cta'], ak)
    # frame move
    n = center(pg, 'board-note')
    drag(pg, n[2]+6, n[3]+6, n[2]+106, n[3]-14)
    bn = [c for c in ls(pg, H)['root']['children'][1]['children'][2]['children'] if c['id']=='board-note'][0]
    check('frame drag: x moved ~+100', 330 <= bn['props']['x_px'] <= 380, bn['props'])
    # nudge
    c = center(pg, 'board-note'); pg.mouse.click(c[2]+6, c[3]+6); pg.wait_for_timeout(100); x0 = bn['props']['x_px']
    pg.keyboard.press('ArrowRight'); pg.keyboard.press('Shift+ArrowRight'); pg.wait_for_timeout(300)
    bn2 = [c for c in ls(pg, H)['root']['children'][1]['children'][2]['children'] if c['id']=='board-note'][0]
    check('nudge: +11', bn2['props']['x_px'] == x0 + 11, (x0, bn2['props']))
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    bn3 = [c for c in ls(pg, H)['root']['children'][1]['children'][2]['children'] if c['id']=='board-note'][0]
    check('undo: merged nudges', bn3['props']['x_px'] == x0, bn3['props'])
    # delete / undo / redo
    c = center(pg, 'f2'); pg.mouse.click(c[2]+6, c[3]+6); pg.wait_for_timeout(100); pg.keyboard.press('Delete'); pg.wait_for_timeout(300)
    check('delete', 'f2' not in kids(pg, H, 'features'))
    pg.click('#undo'); pg.wait_for_timeout(300)
    check('undo delete', 'f2' in kids(pg, H, 'features'))
    pg.click('#redo'); pg.wait_for_timeout(300)
    check('redo delete', 'f2' not in kids(pg, H, 'features'))
    pg.click('#undo'); pg.wait_for_timeout(300)
    # duplicate, reorder
    c = center(pg, 'f1'); pg.mouse.click(c[2]+6, c[3]+6); pg.wait_for_timeout(100); pg.keyboard.press('Control+d'); pg.wait_for_timeout(300)
    fk = kids(pg, H, 'features')
    check('duplicate', fk[0] == 'f1' and fk[1].startswith('card-'), fk)
    pg.keyboard.press('Alt+ArrowUp'); pg.wait_for_timeout(300)
    fk2 = kids(pg, H, 'features')
    check('alt+up reorder', fk2[0].startswith('card-') and fk2[1] == 'f1', fk2)
    check('dup: unique ids, no problems', problems(pg) == ['None'], problems(pg))
    # make component
    c = center(pg, 'f1'); pg.mouse.click(c[2]+6, c[3]+6); pg.wait_for_timeout(100)
    pg.click('#panel button:has-text("Make component")'); pg.fill('#dlg-input', 'Feature card'); pg.click('#dlg-ok'); pg.wait_for_timeout(300)
    comps = ls(pg, 'ui/components')['items']
    check('make component: 2 comps', len(comps) == 2, list(comps))
    check('make component: instance selected', pg.text_content('#panel .insp-head .meta').startswith('instance') and pg.text_content('#panel .insp-name') == 'Feature card')
    pg.click('#panel button:has-text("Edit component")'); pg.wait_for_timeout(200)
    check('edit comp: banner', pg.is_visible('#comp-banner'))
    tid = [c for c in pg.eval_on_selector_all('#canvas-host >> nothing', 'e=>[]')] if False else None
    click_node(pg, 'f1-h'); pg.fill('#f-text', 'Shared'); pg.press('#f-text', 'Tab'); pg.wait_for_timeout(300)
    pg.click('#comp-done'); pg.wait_for_timeout(300)
    check('comp edit: shows on page', 'Shared' in sh(pg, "return s.querySelector('[data-node=features]').textContent"))
    # style
    click_node(pg, 'more')
    pg.click('.tabs button[data-tab=style]'); pg.wait_for_timeout(200)
    sel = pg.locator('#panel .rule').first.locator('select[aria-label="Property"]'); sel.select_option('background'); pg.wait_for_timeout(100)
    pg.fill('#panel input[aria-label="New value of background"]', '#ff0000'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('style: type rule applied', sh(pg, "return getComputedStyle(s.querySelector('[data-node=more]')).backgroundColor") == 'rgb(255, 0, 0)')
    tok = pg.locator('#panel .kv:has(.k[title="color.primary"]) input[type=text]'); tok.fill('#123456'); tok.press('Tab'); pg.wait_for_timeout(300)
    check('style: token change', sh(pg, "return getComputedStyle(s.querySelector('[data-node=cta]')).backgroundColor") == 'rgb(18, 52, 86)')
    pg.fill('#panel textarea.raw', '{bad'); pg.click('#panel button:has-text("Apply JSON")'); pg.wait_for_timeout(100)
    check('style: bad JSON error', 'Not valid JSON' in pg.text_content('#panel .ferr >> nth=-1'))
    # comments
    click_node(pg, 'cta')
    pg.click('.tabs button[data-tab=comments]'); pg.wait_for_timeout(200)
    pg.fill('#new-cm', 'Make this bigger'); pg.click('#panel button:has-text("Add comment")'); pg.wait_for_timeout(300)
    check('comment: pin', sh(pg, "return s.querySelectorAll('.mui-pin').length") == 1)
    check('comment: list', 'Make this bigger' in pg.text_content('#panel'))
    cid = [k for k in pg.evaluate("Object.keys(localStorage)") if k.startswith('mini-ui:comments/')]
    check('comment: stored waiting claude', len(cid)==1 and ls(pg, cid[0][8:])['waiting']=='claude', cid)
    pg.click('#panel .cm button:has-text("Reply")'); pg.wait_for_timeout(100)
    pg.fill('#panel .cm textarea', 'Also blue'); pg.click('#panel .cm button:has-text("Send")'); pg.wait_for_timeout(300)
    check('comment: reply', len(ls(pg, cid[0][8:])['replies']) == 1)
    pg.click('#panel .cm button:has-text("Resolve")'); pg.wait_for_timeout(300)
    check('comment: done hides pin', sh(pg, "return s.querySelectorAll('.mui-pin').length") == 0)
    pg.screenshot(path=tmp('m2-edit.png'))
    # pages
    page_click(pg, '#page-add'); pg.fill('#dlg-input', 'About'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    names = pg.eval_on_selector_all('#page-select option:not([disabled])', 'e=>e.map(x=>x.textContent)')
    check('page add', names == ['Home', 'Sign in', 'About'], names)
    pg.click('#picker .pick:text-is("Heading")'); pg.wait_for_timeout(300)
    check('page add: picker into root', sh(pg, "return s.querySelectorAll('h2').length") == 1)
    page_click(pg, '#page-del'); pg.click('#dlg-ok'); pg.wait_for_timeout(300)
    names = pg.eval_on_selector_all('#page-select option:not([disabled])', 'e=>e.map(x=>x.textContent)')
    check('page delete', names == ['Home', 'Sign in'], names)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(400)
    names = pg.eval_on_selector_all('#page-select option:not([disabled])', 'e=>e.map(x=>x.textContent)')
    check('page delete undo', names == ['Home', 'Sign in', 'About'], names)
    # preview
    pick_page(pg, label='Home'); pg.wait_for_timeout(200)
    pg.click('#preview'); pg.wait_for_timeout(200)
    click_node(pg, 'cta'); pg.wait_for_timeout(300)
    check('preview: link to login', pg.eval_on_selector('#page-select', 'e => e.selectedOptions[0] ? e.selectedOptions[0].textContent : null') == 'Sign in')
    click_node(pg, 'back'); pg.wait_for_timeout(300)
    check('preview: back home', pg.eval_on_selector('#page-select', 'e => e.selectedOptions[0] ? e.selectedOptions[0].textContent : null') == 'Home')
    pg.click('#pv-exit'); pg.wait_for_timeout(200)
    check('browser: no js errors', not errs, errs)

    # artifact mode
    pg2 = b.new_page(viewport={'width':1500,'height':1000})
    errs2 = []; pg2.on('pageerror', lambda e: errs2.append(str(e))); pg2.on('console', lambda m: m.type=='error' and errs2.append(m.text))
    pg2.add_init_script(MOCK); pg2.goto(URL); pg2.wait_for_timeout(300)
    check('artifact: mode', pg2.text_content('#mode') == 'artifact')
    pg2.click('#load-sample'); pg2.wait_for_timeout(400)
    check('artifact: stored', pg2.evaluate("__get('ui/pages')")['order'] == ['p_home','p_login'])
    # Claude writes a change
    d = pg2.evaluate("__get('pages/p_home')"); d['root']['children'][1]['children'][0]['children'][0]['props']['text'] = 'From Claude'; d['rev'] = 2; d['by'] = 'claude'
    pg2.evaluate("d => __set('pages/p_home', d)", d); pg2.wait_for_timeout(300)
    check('artifact: remote update', sh(pg2, "return s.querySelector('[data-node=hero-title]').textContent") == 'From Claude')
    pg2.evaluate("""() => __set('comments/c_claude1', {n:1,page:'p_home',node:'cta',kind:'question',text:'<b>Is</b> teal ok?',status:'open',waiting:'user',by:'claude',at:'2026-11-28T00:00:00Z',replies:[]})"""); pg2.wait_for_timeout(300)
    check('artifact: claude comment pin', sh(pg2, "return s.querySelector('.mui-pin.user') && s.querySelector('.mui-pin.user').textContent") == '#1')
    pg2.click('.tabs button[data-tab=comments]'); pg2.wait_for_timeout(200)
    check('artifact: comment as text', '<b>Is</b> teal ok?' in pg2.text_content('#panel') and '&lt;b&gt;Is&lt;/b&gt;' in pg2.inner_html('#panel'))
    click_node(pg2, 'more'); pg2.keyboard.press('Delete'); pg2.wait_for_timeout(300)
    check('artifact: delete written', 'more' not in json.dumps(pg2.evaluate("__get('pages/p_home')")))
    pg2.evaluate("() => __set('meta/schema', {version: 3})"); pg2.wait_for_timeout(300)
    click_node(pg2, 'cta'); pg2.keyboard.press('Delete'); pg2.wait_for_timeout(300)
    check('artifact: read-only blocks edit', 'cta' in json.dumps(pg2.evaluate("__get('pages/p_home')")))
    check('artifact: no js errors', not errs2, errs2)
    pg.set_viewport_size({'width': 720, 'height': 900}); pg.wait_for_timeout(200)
    pg.screenshot(path=tmp('m2-720.png'))
    b.close()
sys.exit(report(R))
