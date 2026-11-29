"""Review 1 fixes: hostile keys, unsafe values, CSS comments, render loop, load gate, dialog, write order, frame edge, self components.

Run: python3 tests/test_safety.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report, pick_page, page_click  # noqa: E402
import json
from playwright.sync_api import sync_playwright
R=[]
def check(n,c,i=''): R.append((n,bool(c),i))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def problems(pg): return '\n'.join(pg.eval_on_selector_all('#problems li','e=>e.map(x=>x.textContent)'))
def setj(pg, path, js): pg.evaluate("([p,j]) => __set(p, JSON.parse(j))", [path, js])
def center(pg, node):
    return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const r=s.querySelector('[data-node="'+id+'"]').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2, r.left, r.top, r.right, r.bottom]; }""", node)
def fresh(b, pre=''):
    pg=b.new_page(viewport={'width':1500,'height':1000}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.add_init_script(pre + MOCK); pg.goto(URL); pg.wait_for_timeout(300); return pg, errs
def base(pg):
    setj(pg,'meta/schema','{"version":1}'); setj(pg,'ui/style','{}'); setj(pg,'ui/components','{"items":{}}')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    # F1 + F2: hostile keys
    pg,errs=fresh(b); base(pg)
    setj(pg,'pages/p_a','{"root":{"id":"r","type":"stack","children":[{"id":"a","type":"text","props":{"valueOf":1}},{"id":"b","type":"text","props":{"__proto__":1}},{"id":"c","type":"constructor"},{"id":"d","type":"text","props":{"toString":5}},{"id":"e","type":["text"]},{"id":"f","type":{"toString":1}},{"id":"ok","type":"text","props":{"text":"alive"}}]}}')
    setj(pg,'ui/pages','{"order":["p_a"],"items":{"p_a":{"name":"A"}}}')
    setj(pg,'ui/style','{"tokens":{"x.y":{"toString":1}},"types":{"constructor":{"color":"red"}}}')
    pg.wait_for_timeout(400)
    pr=problems(pg)
    check('F1: render alive', sh(pg,"return s.querySelector('[data-node=ok]').textContent")=='alive')
    check('F1: valueOf rejected', 'prop "valueOf" not allowed' in pr, pr)
    check('F1: __proto__ rejected', 'prop "__proto__" not allowed' in pr, pr)
    check('F1: constructor type rejected', 'unknown type "constructor"' in pr, pr)
    check('F1: toString prop rejected', 'prop "toString" not allowed' in pr)
    check('F1: array type rejected', sh(pg,"return !s.querySelector('[data-node=e]')"))
    check('F1: style type constructor rejected', 'ui/style: unknown type "constructor"' in pr, pr)
    click=center(pg,'ok'); pg.mouse.click(click[0],click[1]); pg.wait_for_timeout(100)
    pg.click('.tabs button[data-tab=style]'); pg.wait_for_timeout(200)
    check('F2: style tab with object token', 'Tokens' in pg.text_content('#panel'))
    setj(pg,'meta/schema','{"version":{"toString":1}}'); pg.wait_for_timeout(300)
    check('F2: bad schema read-only', pg.is_visible('#ro-banner') and 'no valid version' in pg.text_content('#ro-banner'))
    check('F2: no display error', 'Display error' not in pg.text_content('#status'), pg.text_content('#status'))
    setj(pg,'meta/schema','{"version":0}'); pg.wait_for_timeout(200)
    check('F12: version 0 read-only + problem', pg.is_visible('#ro-banner') and 'not an integer of 1' in problems(pg))
    setj(pg,'meta/schema','{"version":1}'); pg.wait_for_timeout(200)
    check('F12: version 1 editable', not pg.is_visible('#ro-banner'))
    # F3
    setj(pg,'ui/style','{"tokens":{"a":"red /*","b":"x */"},"types":{"text":{"color":"#00f"}},"classes":{"q":{"font-family":"\\"a\\n b\\""}}}'); pg.wait_for_timeout(300)
    pr=problems(pg)
    check('F3: comment rejected', 'token a: function or comment' in pr and 'token b: function or comment' in pr, pr)
    check('F3: newline rejected', 'classes.q font-family: character not allowed' in pr, pr)
    check('F3: later rule applies', sh(pg,"return getComputedStyle(s.querySelector('[data-node=ok]')).color")=='rgb(0, 0, 255)')
    # F11: key inside canvas input
    setj(pg,'pages/p_a','{"root":{"id":"r","type":"stack","children":[{"id":"t","type":"text","props":{"text":"T"}},{"id":"in","type":"input"}]}}'); pg.wait_for_timeout(300)
    c=center(pg,'t'); pg.mouse.click(c[0],c[1]); pg.wait_for_timeout(100)
    sh(pg,"s.querySelector('[data-node=in]').focus(); return 1"); pg.keyboard.press('Backspace'); pg.wait_for_timeout(300)
    check('F11: Backspace in canvas input keeps node', sh(pg,"return !!s.querySelector('[data-node=t]')"))
    # F10: invisible raw sibling
    setj(pg,'pages/p_a','{"root":{"id":"r","type":"stack","children":[{"id":"BAD","type":"text"},{"id":"a","type":"text","props":{"text":"A"}},{"id":"b","type":"text","props":{"text":"B"}}]}}'); pg.wait_for_timeout(300)
    bb=center(pg,'b'); pk=pg.locator('#picker .pick:text-is("Heading")').bounding_box()
    pg.mouse.move(pk['x']+5,pk['y']+5); pg.mouse.down(); pg.mouse.move(pk['x']+20,pk['y']+20,steps=3); pg.mouse.move(bb[0],bb[3]+3,steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    ids=[c['id'] for c in pg.evaluate("__get('pages/p_a')")['root']['children']]
    check('F10: drop before b with hidden sibling', ids[0]=='BAD' and ids[1]=='a' and ids[2].startswith('heading-') and ids[3]=='b', ids)
    c=center(pg,'b'); pg.mouse.click(c[0],c[1]); pg.wait_for_timeout(100)
    pg.keyboard.press('Alt+ArrowUp'); pg.wait_for_timeout(300)
    ids=[c['id'] for c in pg.evaluate("__get('pages/p_a')")['root']['children']]
    check('F10: Alt+Up skips nothing visible', ids[2]=='b', ids)
    check('F1-12: no js errors', not errs, errs)

    # F4: empty index, no render loop
    pg,errs=fresh(b); base(pg); setj(pg,'ui/pages','{"order":[]}'); pg.wait_for_timeout(400)
    n=pg.evaluate("""() => new Promise(res => { let n=0; const mo=new MutationObserver(()=>n++); mo.observe(document.querySelector('#panel'),{childList:true}); setTimeout(()=>{mo.disconnect();res(n)},1000); })""")
    check('F4: no render loop on empty index', n <= 1, n)
    # F5: edits before load
    pg,errs=fresh(b, "window.__delay={'ui/pages':2500};")
    pg.evaluate("() => { __set('meta/schema',{version:1}); __set('ui/style',{}); __set('ui/components',{items:{}}); __set('ui/pages',{order:['p_x'],items:{p_x:{name:'X'}}}); __set('pages/p_x',{root:{id:'r',type:'stack'}}); }")
    page_click(pg, '#page-add'); pg.wait_for_timeout(200)
    check('F5: add page refused while loading', 'Still loading' in pg.text_content('#status') and pg.is_hidden('#dlg'), pg.text_content('#status'))
    pg.wait_for_timeout(3000)
    check('F5: index intact after load', pg.evaluate("__get('ui/pages')")['order']==['p_x'])
    check('F5: no js errors', not errs, errs)
    # F6 + F7: dialog Enter on Cancel; write order
    pg,errs=fresh(b); pg.wait_for_timeout(200)
    pg.evaluate("() => { window.__log.length = 0; }")
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    log=pg.evaluate("window.__log")
    check('F7: ordered writes', log[:6]==['set ui/style','set ui/components','set pages/p_home','set pages/p_login','set ui/pages','set meta/schema'], log)
    page_click(pg, '#page-add'); pg.wait_for_timeout(100)   # a dialog (page delete has none since M20: Undo restores it)
    pg.fill('#dlg-input', 'Extra'); pg.focus('#dlg-cancel'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('F6: Enter on Cancel adds no page', pg.evaluate("__get('ui/pages')")['order']==['p_home','p_login'])
    pg.evaluate("() => { window.__log.length = 0; }")
    page_click(pg, '#page-del'); pg.wait_for_timeout(400)
    log=pg.evaluate("window.__log")
    check('F7: delete page: index first', log[:2]==['set ui/pages','del pages/p_home'], log)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(400)
    log=pg.evaluate("window.__log")
    check('F7: undo: page before index', log[2:4]==['set pages/p_home','set ui/pages'], log)
    # F8: frame edge
    pick_page(pg, label='Home'); pg.wait_for_timeout(300)
    a=center(pg,'board-img')
    pg.mouse.move(a[2]+4,a[3]+4); pg.mouse.down(); pg.mouse.move(a[2]+14,a[3]+14,steps=3); pg.mouse.move(a[2]+44,a[3]+2,steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    home=json.dumps(pg.evaluate("__get('pages/p_home')"))
    board=[c for c in pg.evaluate("__get('pages/p_home')")['root']['children'][1]['children'][2]['children'] if c['id']=='board-img']
    check('F8: stays in frame near edge', len(board)==1 and board[0]['props'].get('x_px',0)>=30, board)
    # F9: self instance
    pg.click('#comp-list .lnk:has-text("Edit")'); pg.wait_for_timeout(200)
    before=json.dumps(pg.evaluate("__get('ui/components')"))
    pg.click('#comp-list .pick'); pg.wait_for_timeout(300)
    check('F9: self instance refused', json.dumps(pg.evaluate("__get('ui/components')"))==before and 'cannot contain itself' in pg.text_content('#status'))
    check('F6-9: no js errors', not errs, errs)
    b.close()
sys.exit(report(R))
