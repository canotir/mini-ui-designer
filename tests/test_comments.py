"""Comment mode: element and area comments, pins, filters, resolve and reopen.

Run: python3 tests/test_comments.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report  # noqa: E402
from playwright.sync_api import sync_playwright
R=[]
def check(n,c,i=''): R.append((n,bool(c),i))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def center(pg, node):
    return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const r=s.querySelector('[data-node="'+id+'"]').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2, r.left, r.top, r.right, r.bottom]; }""", node)
def comments(pg): return pg.evaluate("() => [...window.__store.keys()].filter(k => k.startsWith('comments/')).map(k => window.__get(k))")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    pg.click('#comment-mode'); pg.wait_for_timeout(200)
    check('mode on, comments tab', pg.get_attribute('#comment-mode','aria-pressed')=='true' and pg.get_attribute('.tabs button[data-tab=comments]','aria-selected')=='true')
    c=center(pg,'cta'); pg.mouse.click(c[0],c[1]); pg.wait_for_timeout(300)
    check('click element: textarea focused', pg.evaluate("document.activeElement.id")=='new-cm')
    check('click element: label', 'button "Get started"' in pg.text_content('#panel .new-cm'))
    pg.keyboard.type('Element note'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(300)
    cs=comments(pg)
    check('element comment stored', len(cs)==1 and cs[0]['node']=='cta' and cs[0].get('area') is None, cs)
    # area
    f1=center(pg,'f1'); f3=center(pg,'f3')
    pg.mouse.move(f1[2]-5,f1[3]-5); pg.mouse.down(); pg.mouse.move(f1[2]+20,f1[3]+20,steps=3); pg.mouse.move(f3[4]+5,f3[5]+5,steps=8)
    check('area draft drawn while dragging', sh(pg,"return s.querySelectorAll('.mui-area.draft').length")==1)
    pg.mouse.up(); pg.wait_for_timeout(300)
    check('area pending, label', 'the selected area' in pg.text_content('#panel .new-cm') and sh(pg,"return s.querySelectorAll('.mui-area.draft').length")==1)
    check('area: no move happened', 'f1' in str(pg.evaluate("__get('pages/p_home')")) )
    pg.keyboard.type('Cards need more air'); pg.click('#panel button:has-text("Add comment")'); pg.wait_for_timeout(300)
    cs=sorted(comments(pg), key=lambda c: c['n'])
    a=cs[1].get('area')
    root_w=sh(pg,"return s.querySelector('.mui-root').getBoundingClientRect().width")
    rl=sh(pg,"return s.querySelector('.mui-root').getBoundingClientRect().left")
    check('area comment stored', a and cs[1]['node'] is None and abs(a['x_pct']-(f1[2]-5-rl)/root_w*100)<0.3 and a['h_px']>100, (a, root_w))
    check('area outline + pin', sh(pg,"return s.querySelectorAll('.mui-area:not(.draft)').length")==1 and sh(pg,"return s.querySelectorAll('.mui-pin').length")==2)
    # pin position at area top right
    pin=sh(pg,"const p=[...s.querySelectorAll('.mui-pin')].find(x=>x.textContent==='#2').getBoundingClientRect(); return [p.right, p.top]")
    check('area pin at top right', abs(pin[0]-(f3[4]+5))<8, (pin, f3[4]+5))
    # resolve + filters
    pg.click('#panel .cm[data-cm] >> nth=0 >> button:has-text("Resolve")'); pg.wait_for_timeout(300)
    seg=pg.text_content('#panel .seg')
    check('filter counts', 'Open (1)' in seg and 'Resolved (1)' in seg and 'All (2)' in seg, seg)
    pg.click('#panel .seg button:has-text("Resolved")'); pg.wait_for_timeout(200)
    check('resolved list shows it', 'Element note' in pg.text_content('#panel') and 'Reopen' in pg.text_content('#panel'))
    pg.click('#panel .cm button:has-text("Reopen")'); pg.wait_for_timeout(300)
    check('reopen', 'Open (2)' in pg.text_content('#panel .seg'))
    # esc ends mode; then normal drag works
    pg.mouse.click(5,500); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('esc ends comment mode', pg.get_attribute('#comment-mode','aria-pressed')=='false')
    # hostile area
    pg.evaluate("() => __set('comments/c_bad', {n:9,page:'p_home',node:null,area:{x_pct:'1;}', y_px:-5, w_pct:500, h_px:1},kind:'note',text:'x',status:'open',by:'claude',replies:[]})"); pg.wait_for_timeout(300)
    check('bad area ignored, comment kept', sh(pg,"return [...s.querySelectorAll('.mui-pin')].some(x=>x.textContent==='#9')"))
    check('R2-7: bad area is a problem', 'area not valid' in '\n'.join(pg.eval_on_selector_all('#problems li','e=>e.map(x=>x.textContent)')))
    # R2-4: pending area cleared on page switch
    pg.click('#comment-mode'); pg.wait_for_timeout(100)
    f1=center(pg,'f1'); pg.mouse.move(f1[2]+5,f1[3]+5); pg.mouse.down(); pg.mouse.move(f1[2]+60,f1[3]+60,steps=5); pg.mouse.up(); pg.wait_for_timeout(300)
    pg.focus('#page-select'); pg.select_option('#page-select', label='Sign in'); pg.wait_for_timeout(300)
    check('R2-4: area cleared on page switch', 'the selected area' not in pg.text_content('#panel') and sh(pg,"return s.querySelectorAll('.mui-area').length")==0)
    pg.click('#comment-mode'); pg.wait_for_timeout(100)
    # R2-2: container from picker shows a visible copy
    pk=pg.locator('#picker .pick:text-is("Stack")').bounding_box()
    pg.mouse.move(pk['x']+5,pk['y']+5); pg.mouse.down(); pg.mouse.move(pk['x']+30,pk['y']+30,steps=3); pg.mouse.move(600,300,steps=6)
    gs=sh(pg,"const g=document.querySelector('#ghost-host').shadowRoot.querySelector('.mui-drag-ghost'); return g ? [g.getBoundingClientRect().width, g.getBoundingClientRect().height] : null")
    check('R2-2: empty container copy visible', gs and gs[0]>=100 and gs[1]>=36, gs)
    pg.keyboard.press('Escape'); pg.mouse.up(); pg.wait_for_timeout(200)
    pg.screenshot(path=tmp('t6.png'))
    check('no js errors', not errs, errs)
    b.close()
sys.exit(report(R))
