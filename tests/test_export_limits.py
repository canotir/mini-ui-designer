"""Export limits: component expansion budget, nested instances, heights, file names, placeholder links, tool errors.

Run: python3 tests/test_export_limits.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report  # noqa: E402
import json, subprocess, pathlib, shutil, time, re
from playwright.sync_api import sync_playwright
TOOL=['node', EXPORT_TOOL, PAGE]
W=pathlib.Path(tmp('limits')); W.mkdir()
R=[]
def check(n,c,i=''): R.append((n,bool(c),i))
def run(docs, name):
    sp=W/(name+'.json'); sp.write_text(json.dumps({'docs':docs})); out=W/name
    t=time.time(); r=subprocess.run(TOOL+[str(sp),str(out)],capture_output=True,text=True,timeout=120); return r, out, time.time()-t
base={'meta/schema':{'version':1},'ui/style':{}}
# 1 bomb
items={}
for i in range(4):
    kids=[{'id':'i%d'%j,'type':'instance','props':{'ref':'k_c%d'%(i+1)}} for j in range(300)] if i<3 else [{'id':'t','type':'text','props':{'text':'x'}}]
    items['k_c%d'%i]={'name':'c%d'%i,'root':{'id':'r','type':'stack','children':kids}}
docs=dict(base, **{'ui/components':{'items':items},'ui/pages':{'order':['p_a'],'items':{'p_a':{'name':'A'}}},
   'pages/p_a':{'root':{'id':'root','type':'stack','children':[{'id':'b','type':'instance','props':{'ref':'k_c0'}}]}}})
r,out,dt=run(docs,'bomb')
check('bomb: tool ends fast', r.returncode==0 and dt<30, (r.returncode, dt, r.stderr[-300:]))
check('bomb: problem reported', 'more than 20000 elements' in r.stderr, r.stderr[-300:])
check('bomb: output bounded', (out/'index.html').stat().st_size < 3_000_000 if (out/'index.html').exists() else False)
# 2,3,4 nested instance in frame, heights, ids
docs=dict(base, **{'ui/components':{'items':{'k_a':{'name':'A','root':{'id':'ia','type':'instance','props':{'ref':'k_b'}}},
     'k_b':{'name':'B','root':{'id':'tb','type':'text','props':{'text':'B'}}},
     'k_f':{'name':'F','root':{'id':'fr','type':'frame','props':{'h_px':50},'children':[]}}}},
  'ui/pages':{'order':['p_a','p_b','p_c'],'items':{'p_a':{'name':'Über uns'},'p_b':{'name':'Ünïcödé ﬁle'},'p_c':{'name':'Über uns'}}},
  'pages/p_a':{'root':{'id':'root','type':'stack','children':[{'id':'fr0','type':'frame','props':{'h_px':300},'children':[
      {'id':'inst1','type':'instance','props':{'ref':'k_a','x_px':40,'y_px':30}},
      {'id':'inst2','type':'instance','props':{'ref':'k_f','x_px':5,'y_px':5,'h_px':99}}]},
      {'id':'ph','type':'link','props':{'text':'Placeholder'}}]}},
  'pages/p_b':{'root':{'id':'root','type':'stack','children':[{'id':'go','type':'link','props':{'text':'Go','target':'p_c'}}]}},
  'pages/p_c':{'root':{'id':'root','type':'stack','children':[]}}})
r,out,_=run(docs,'nest')
html=(out/'index.html').read_text() if (out/'index.html').exists() else ''
m=re.search(r'<p class="([^"]*)" data-node="inst1" style="([^"]*)"', html)
check('nested instance keeps mui-free', m and 'mui-free' in m.group(1) and 'left:40px' in m.group(2), html[:600])
m2=re.search(r'data-node="inst2" style="([^"]*)"', html)
check('instance height wins', m2 and m2.group(1).index('height:99px') > m2.group(1).index('height:50px'), m2 and m2.group(1))
check('slug without split marks', sorted(p.name for p in out.iterdir())==['index.html','prototype.html','style.css','uber-uns.html','unicode-file.html'], sorted(p.name for p in out.iterdir()))
# 8 placeholder link in the prototype; 7 tool errors
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    pg=b.new_page(); pg.goto('file://'+str(out/'prototype.html')+'#p-unicode-file'); pg.wait_for_timeout(200)
    vis=lambda: pg.evaluate("[...document.querySelectorAll('.mui-page')].filter(s=>!s.hidden).map(s=>s.id)")
    pg.click('#page-unicode-file a:has-text("Go")'); pg.wait_for_timeout(200)
    check('proto: link to uber-uns', vis()==['page-uber-uns'], vis())
    pg.goto('file://'+str(out/'prototype.html')+'#p-unicode-file'); pg.wait_for_timeout(200)
    pg.evaluate("location.hash='#p-index'"); pg.wait_for_timeout(200)
    pg.click('#page-index a:has-text("Placeholder")'); pg.wait_for_timeout(200)
    check('proto: placeholder link stays', vis()==['page-index'] and pg.url.endswith('#p-index'), (vis(), pg.url))
    bomb=json.loads((W/'bomb.json').read_text())['docs']
    pc=b.new_page(); errs=[]; pc.on('pageerror', lambda e: errs.append(str(e)))
    pc.add_init_script(MOCK); pc.goto(URL); pc.wait_for_timeout(300)
    t0=time.time()
    for k,v in bomb.items(): pc.evaluate("([k,v])=>__set(k,v)", [k,v])
    pc.wait_for_timeout(1500)
    pr='\n'.join(pc.eval_on_selector_all('#problems li','e=>e.map(x=>x.textContent)'))
    n=pc.evaluate("document.querySelector('#canvas-host').shadowRoot.querySelectorAll('*').length")
    check('canvas bomb: bounded + problem', 'Canvas: more than 20000' in pr and n < 25000 and time.time()-t0 < 20, (n, pr[:200]))
    check('canvas bomb: no js errors', not errs, errs)
    b.close()
for bad, want in [('null', 'must be an object'), ('[1]', 'must be an object'), ('{bad', 'not valid JSON')]:
    sp=W/'bad.json'; sp.write_text(bad); r=subprocess.run(TOOL+[str(sp),str(W/'x')],capture_output=True,text=True)
    check('tool error for '+bad, r.returncode==1 and want in r.stderr and 'Error:' not in r.stderr.split('\n')[0][:6], (r.returncode, r.stderr[:200]))
r=subprocess.run(TOOL+['/nope.json',str(W/'x')],capture_output=True,text=True)
check('tool error for missing file', r.returncode==1 and 'Cannot read' in r.stderr, r.stderr[:200])
sys.exit(report(R))
