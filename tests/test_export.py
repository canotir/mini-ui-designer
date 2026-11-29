"""Export: dialog, files and prototype in a browser, Node tool output equals the dialog.

Run: python3 tests/test_export.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report  # noqa: E402
import json, os, subprocess, shutil, pathlib
from playwright.sync_api import sync_playwright
OUT=pathlib.Path(tmp('export-out')); OUT.mkdir()
R=[]
def check(n,c,i=''): R.append((n,bool(c),i))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1400,'height':900}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    pg.click('#load-sample'); pg.wait_for_timeout(500)
    # hostile text + % frame in the design
    d=pg.evaluate("__get('pages/p_home')")
    d['root']['children'][1]['children'][0]['children'][1]['props']['text']='</script><script>window.__x=1</script> & "q"'
    d['root']['children'][1]['children'][2]['props']['units']='pct'
    for c in d['root']['children'][1]['children'][2]['children']:
        c['props'].pop('x_px',None); w=c['props'].pop('w_px',None); c['props']['x_pct']=10
        if w: c['props']['w_pct']=30
    # sizes in flow (M14): a row child, a stack child, an instance, a frame
    def walk(n):
        yield n
        for c in n.get('children', []): yield from walk(c)
    byid = {n['id']: n for n in walk(d['root'])}
    byid['more']['size'] = {'w': 'fill', 'h': 44}
    byid['hero-title']['size'] = {'w': 480}
    byid['header']['size'] = {'w': 900, 'h': 'fill'}
    pg.evaluate("d=>__set('pages/p_home',d)", d); pg.wait_for_timeout(300)
    pg.click('#export-open'); pg.wait_for_timeout(400)
    names=pg.eval_on_selector_all('#exp-files .fn','e=>e.map(x=>x.textContent)')
    check('dialog files', names==['prototype.html','style.css','index.html','sign-in.html'], names)
    check('dialog meta no problems', 'No problems' in pg.text_content('#exp-meta'), pg.text_content('#exp-meta'))
    items=pg.evaluate("() => { const out={}; for (const li of document.querySelectorAll('#exp-files li')) { li.querySelector('.fn').click(); out[li.querySelector('.fn').textContent]=document.querySelector('#exp-text').value; } return out; }")
    for k,v in items.items(): (OUT/k).write_text(v)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    check('escape closes', pg.is_hidden('#export'))
    state={'docs': pg.evaluate("() => Object.fromEntries([...window.__store.entries()])")}
    json.dump(state, open(tmp('state.json'),'w'))
    check('editor no js errors', not errs, errs)
    # node tool
    nd=pathlib.Path(tmp('export-node'))
    r=subprocess.run(['node', EXPORT_TOOL, PAGE, tmp('state.json'), str(nd)],capture_output=True,text=True)
    check('node tool exit 0', r.returncode==0, r.stderr)
    same=all((nd/k).read_text()==v for k,v in items.items())
    check('node output equals dialog', same, sorted(os.listdir(nd)))
    # exported files in a browser
    pe=b.new_page(viewport={'width':1200,'height':900}); e2=[]
    pe.on('pageerror', lambda e: e2.append(str(e)))
    pe.goto('file://'+str(OUT/'index.html')); pe.wait_for_timeout(200)
    check('files: escaped text', not pe.evaluate("!!window.__x") and '</script><script>' in pe.text_content('[data-node=hero-text]'))
    check('files: style applied', pe.evaluate("getComputedStyle(document.querySelector('[data-node=cta]')).backgroundColor")=='rgb(14, 124, 134)')
    fw=pe.evaluate("document.querySelector('[data-node=board]').clientWidth"); nl=pe.evaluate("document.querySelector('[data-node=board-note]').offsetLeft")
    check('files: % frame child', abs(nl-0.1*fw)<1.5, (nl,fw))
    pe.click('[data-theme-switch]'); pe.wait_for_timeout(100)
    check('files: theme switch dark', pe.evaluate("document.getElementById('mui-root').classList.contains('mui-dark')") and pe.evaluate("getComputedStyle(document.querySelector('[data-node=root]')).backgroundColor")=='rgb(17, 20, 24)')
    pe.reload(); pe.wait_for_timeout(200)
    check('files: theme remembered', pe.evaluate("document.getElementById('mui-root').classList.contains('mui-dark')"))
    pe.click('[data-node=cta]'); pe.wait_for_timeout(300)
    check('files: button link to page', pe.url.endswith('/sign-in.html'), pe.url)
    pe.click('a:has-text("Back to home")'); pe.wait_for_timeout(300)
    check('files: link back', pe.url.endswith('/index.html'))
    check('files: no js errors', not e2, e2)
    # prototype
    pp=b.new_page(viewport={'width':1200,'height':900}); e3=[]
    pp.on('pageerror', lambda e: e3.append(str(e)))
    pp.goto('file://'+str(OUT/'prototype.html')); pp.wait_for_timeout(200)
    vis=lambda: pp.evaluate("[...document.querySelectorAll('.mui-page')].filter(s=>!s.hidden).map(s=>s.id)")
    check('proto: first page shown', vis()==['page-index'], vis())
    pp.click('#page-index [data-node=cta]'); pp.wait_for_timeout(200)
    check('proto: button goes to sign-in', vis()==['page-sign-in'] and pp.url.endswith('#p-sign-in'), (vis(), pp.url))
    pp.click('#page-sign-in a:has-text("Back to home")'); pp.wait_for_timeout(200)
    check('proto: link back', vis()==['page-index'])
    check('proto: one css, no external refs', 'href="style.css"' not in (OUT/'prototype.html').read_text() and 'http' not in (OUT/'prototype.html').read_text().replace('http://www.w3','').split('<script>')[0])
    check('proto: no js errors', not e3, e3)
    pp.screenshot(path=tmp('t7-proto.png'))
    b.close()
sys.exit(report(R))
