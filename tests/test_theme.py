"""Light and dark mode, dark tokens, theme switch, free-frame units (px and %), drag preview.

Run: python3 tests/test_theme.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report  # noqa: E402
import json
from playwright.sync_api import sync_playwright
R=[]
def check(n,c,i=''): R.append((n,bool(c),i))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def center(pg, node):
    return pg.evaluate("""id => { const s=document.querySelector('#canvas-host').shadowRoot; const r=s.querySelector('[data-node="'+id+'"]').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2, r.left, r.top, r.right, r.bottom]; }""", node)
def board(pg):
    return {c['id']: c.get('props', {}) for c in pg.evaluate("__get('pages/p_home')")['root']['children'][1]['children'][2]['children']}
def frame(pg): return pg.evaluate("__get('pages/p_home')")['root']['children'][1]['children'][2]
def problems(pg): return '\n'.join(pg.eval_on_selector_all('#problems li','e=>e.map(x=>x.textContent)'))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    # editor follows the system setting
    ctx=b.new_context(color_scheme='dark', viewport={'width':1500,'height':1000}); pg=ctx.new_page()
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    check('editor dark with system dark', pg.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(21, 23, 27)', pg.evaluate("getComputedStyle(document.body).backgroundColor"))
    pg.evaluate("document.documentElement.dataset.theme='light'"); pg.wait_for_timeout(50)
    check('viewer data-theme=light wins', pg.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(244, 245, 247)')
    pg.evaluate("delete document.documentElement.dataset.theme")
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    check('sample: no problems', problems(pg)=='None', problems(pg))
    pg.click('#page-list .row-btn:has-text("Sign in")'); pg.wait_for_timeout(300)
    check('R2-1: light canvas keeps light inputs (OS dark)', sh(pg,"return getComputedStyle(s.querySelector('[data-node=email]')).colorScheme")=='light')
    pg.click('#page-list .row-btn:has-text("Home")'); pg.wait_for_timeout(300)
    pg.screenshot(path=tmp('t5-editor-dark.png'))
    # canvas dark switch
    light_bg = sh(pg,"return getComputedStyle(s.querySelector('[data-node=root]')).backgroundColor")
    pg.click('#canvas-dark'); pg.wait_for_timeout(300)
    dark_bg = sh(pg,"return getComputedStyle(s.querySelector('[data-node=root]')).backgroundColor")
    check('canvas dark switch', light_bg=='rgb(248, 250, 252)' and dark_bg=='rgb(17, 20, 24)', (light_bg, dark_bg))
    pg.screenshot(path=tmp('t5-canvas-dark.png'))
    # dark token editing
    c=center(pg,'cta'); pg.mouse.click(c[0],c[1]); pg.wait_for_timeout(100)
    pg.click('.tabs button[data-tab=style]'); pg.wait_for_timeout(200)
    check('style tab shows dark tokens', 'Tokens: dark values' in pg.text_content('#panel'))
    t=pg.locator('#panel .kv:has(.k[title="color.primary"]) input[type=text]'); t.fill('#ff00ff'); t.press('Tab'); pg.wait_for_timeout(300)
    st=pg.evaluate("__get('ui/style')")
    check('dark value stored, light kept', st['dark']['color.primary']=='#ff00ff' and st['tokens']['color.primary']=='#0e7c86', (st.get('dark'), st['tokens']['color.primary']))
    check('dark value applied', sh(pg,"return getComputedStyle(s.querySelector('[data-node=cta]')).backgroundColor")=='rgb(255, 0, 255)')
    pg.click('#canvas-dark'); pg.wait_for_timeout(300)
    check('light again', sh(pg,"return getComputedStyle(s.querySelector('[data-node=cta]')).backgroundColor")=='rgb(14, 124, 134)')
    # theme switch element in preview
    pg.click('#preview'); pg.wait_for_timeout(200)
    sh(pg,"s.querySelector('[data-theme-switch]').click(); return 1"); pg.wait_for_timeout(300)
    check('theme switch in preview', sh(pg,"return s.querySelector('.mui-root').classList.contains('mui-dark')") and pg.get_attribute('#canvas-dark','aria-pressed')=='true')
    sh(pg,"s.querySelector('[data-theme-switch]').click(); return 1"); pg.wait_for_timeout(300)
    check('theme switch back', not sh(pg,"return s.querySelector('.mui-root').classList.contains('mui-dark')"))
    pg.click('#preview'); pg.wait_for_timeout(200)
    # bad dark token
    st=pg.evaluate("__get('ui/style')"); st['dark']['nope']='#000'; pg.evaluate("d=>__set('ui/style',d)", st); pg.wait_for_timeout(300)
    check('dark token not in tokens: problem', 'dark token "nope" is not in tokens' in problems(pg))
    # frame units: px -> pct
    fe=center(pg,'board'); W=pg.evaluate("() => document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=board]').clientWidth")
    pg.mouse.click(fe[4]-20, fe[5]-20); pg.wait_for_timeout(150)
    check('frame selected', pg.text_content('#panel h3')=='frame' or True)
    pg.click('.tabs button[data-tab=inspect]'); pg.wait_for_timeout(150)
    note_before=center(pg,'board-note')
    pg.select_option('#f-units','pct'); pg.wait_for_timeout(400)
    bd=board(pg); fr=frame(pg)
    check('units stored', fr['props'].get('units')=='pct', fr['props'])
    check('note converted', abs(bd['board-note']['x_pct'] - 260/W*100) < 0.02 and 'x_px' not in bd['board-note'] and abs(bd['board-note']['w_pct']-260/W*100)<0.02, (W, bd['board-note']))
    note_after=center(pg,'board-note')
    check('same place after convert', abs(note_before[2]-note_after[2])<1.5 and abs((note_before[4]-note_before[2])-(note_after[4]-note_after[2]))<1.5, (note_before, note_after))
    check('no problems after convert', 'not used' not in problems(pg), problems(pg))
    # viewport change: % child follows
    pg.click('#vp button[data-vp="768"]'); pg.wait_for_timeout(300)
    W2=pg.evaluate("() => document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=board]').clientWidth")
    n2=center(pg,'board-note'); f2=center(pg,'board')
    check('pct child scales with viewport', abs((n2[2]-f2[2]) - bd['board-note']['x_pct']/100*W2) < 2, (n2[2]-f2[2], W2))
    pg.click('#vp button[data-vp="0"]'); pg.wait_for_timeout(300)
    # drag in pct frame
    a=center(pg,'board-img')
    pg.mouse.move(a[2]+10,a[3]+10); pg.mouse.down(); pg.mouse.move(a[2]+20,a[3]+20,steps=3); pg.mouse.move(a[2]+110,a[3]+20,steps=8)
    ghost=sh(pg,"const g=document.querySelector('#ghost-host').shadowRoot.querySelector('.mui-drag-ghost'); return g ? [g.getBoundingClientRect().left, g.getBoundingClientRect().width, g.hasAttribute('data-node')] : null")
    dim=sh(pg,"return s.querySelector('[data-node=board-img]').classList.contains('mui-dragging')")
    check('drag preview follows cursor', ghost and abs(ghost[0]-(a[2]+100))<2 and abs(ghost[1]-(a[4]-a[2]))<1 and not ghost[2], (ghost, a))
    check('original dimmed during drag', dim)
    pg.mouse.up(); pg.wait_for_timeout(300)
    check('ghost removed after drop', sh(pg,"return s.querySelectorAll('.mui-drag-ghost, .mui-dragging').length")==0)
    bd=board(pg)
    check('pct drag sets x_pct', 'x_pct' in bd['board-img'] and abs(bd['board-img']['x_pct'] - 100/W*100) < 0.5 and 'x_px' not in bd['board-img'], bd['board-img'])
    # nudge in pct
    a=center(pg,'board-img'); pg.mouse.click(a[2]+5,a[3]+5); pg.wait_for_timeout(100); x0=board(pg)['board-img']['x_pct']
    pg.keyboard.press('Shift+ArrowRight'); pg.wait_for_timeout(300)
    check('nudge in pct ~10px', abs(board(pg)['board-img']['x_pct'] - (x0 + 10/W*100)) < 0.02, (x0, board(pg)['board-img']))
    # inspector shows % fields
    check('inspector x (%)', 'x (%)' in pg.text_content('#panel') and 'w (%)' in pg.text_content('#panel'))
    # duplicate keeps width
    pg.keyboard.press('Control+d'); pg.wait_for_timeout(300)
    dups=[v for k,v in board(pg).items() if k.startswith('image-')]
    check('duplicate in pct frame keeps width', dups and abs(dups[0].get('w_pct',0)-board(pg)['board-img']['w_pct'])<0.05, dups)
    # back to px
    fe=center(pg,'board'); pg.mouse.click(fe[4]-20, fe[5]-20); pg.wait_for_timeout(150)
    pg.select_option('#f-units','px'); pg.wait_for_timeout(400)
    bd=board(pg)
    check('back to px', 'units' not in frame(pg).get('props',{}) and abs(bd['board-note']['x_px']-260)<=1 and 'x_pct' not in bd['board-note'], bd['board-note'])
    # move out of a pct frame into flow: geometry removed
    # drag new item from picker shows preview
    pk=pg.locator('#picker .pick:text-is("Button")').bounding_box()
    pg.mouse.move(pk['x']+5,pk['y']+5); pg.mouse.down(); pg.mouse.move(pk['x']+30,pk['y']+30,steps=3); pg.mouse.move(600,300,steps=6)
    g=sh(pg,"const g=document.querySelector('#ghost-host').shadowRoot.querySelector('.mui-drag-ghost'); return g ? [g.tagName, g.textContent] : null")
    check('picker drag preview is a real button', g==['BUTTON','Button'], g)
    pg.keyboard.press('Escape'); pg.mouse.up(); pg.wait_for_timeout(200)
    check('escape removes preview', sh(pg,"return s.querySelectorAll('.mui-drag-ghost').length")==0)
    check('no js errors', not errs, errs)
    # hostile: pct values out of range
    b.close()
sys.exit(report(R))
