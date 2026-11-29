"""Element types of data model 2 and starter blocks (M10): canvas, validator, export.

Run: python3 tests/test_elements.py   (Playwright for Python and Chrome; Node.js for the export tool)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report, pick_page, page_click  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

R = []
def check(n, c, i=''): R.append((n, bool(c), i))
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")
def problems(pg): return '\n'.join(pg.eval_on_selector_all('#problems li', 'e=>e.map(x=>x.textContent)'))
EVIL = '<img src=x onerror="window.__x=1">'
TREE = {'id': 'root', 'type': 'stack', 'children': [
    {'id': 'sel', 'type': 'select', 'props': {'label': 'Size', 'options': 'Small\n' + EVIL + '\nLarge'}},
    {'id': 'cb', 'type': 'checkbox', 'props': {'text': 'Agree ' + EVIL, 'checked': True}},
    {'id': 'r1', 'type': 'radio', 'props': {'text': 'A', 'group': 'g1', 'checked': True}},
    {'id': 'r2', 'type': 'radio', 'props': {'text': 'B', 'group': 'g1'}},
    {'id': 'tg', 'type': 'toggle', 'props': {'text': 'On', 'checked': True}},
    {'id': 'ta', 'type': 'textarea', 'props': {'placeholder': 'Write', 'rows': 5}},
    {'id': 'tb', 'type': 'table', 'props': {'cells': 'Name | Qty\nR1 | 10\n' + EVIL + ' | 2'}},
    {'id': 'tabs', 'type': 'tabs', 'props': {'items': 'One\nTwo\nThree', 'active': 1}},
    {'id': 'bd', 'type': 'badge', 'props': {'text': 'New'}},
    {'id': 'ic', 'type': 'icon', 'props': {'name': 'star', 'label': 'Favorite'}},
    {'id': 'md', 'type': 'modal', 'props': {'title': 'Confirm ' + EVIL}, 'children': [{'id': 'mt', 'type': 'text', 'props': {'text': 'Sure?'}}]},
    {'id': 'bad1', 'type': 'icon', 'props': {'name': 'constructor'}},
    {'id': 'bad2', 'type': 'radio', 'props': {'group': 'A B'}},
    {'id': 'bad3', 'type': 'select', 'props': {'options': 'x\n' * 60}},
    {'id': 'bad4', 'type': 'checkbox', 'props': {'checked': 'yes'}},
]}

try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1500, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(300)
    docs = {'meta/schema': {'version': 2}, 'ui/style': {}, 'ui/components': {'items': {}},
            'pages/p_a': {'root': TREE}, 'ui/pages': {'order': ['p_a'], 'items': {'p_a': {'name': 'A'}}}}
    for k, v in docs.items(): pg.evaluate("([k,v]) => __set(k,v)", [k, v])
    pg.wait_for_timeout(500)
    q = lambda sel: sh(pg, "return s.querySelector('" + sel + "') ? s.querySelector('" + sel + "').outerHTML : null")
    check('select: 3 options, escaped', sh(pg, "return s.querySelectorAll('[data-node=sel] option').length") == 3 and sh(pg, "return s.querySelectorAll('img').length") == 0)
    check('checkbox checked + text', sh(pg, "return s.querySelector('[data-node=cb] input').checked") and EVIL in sh(pg, "return s.querySelector('[data-node=cb]').textContent"))
    check('radio group', sh(pg, "return s.querySelector('[data-node=r1] input').name === s.querySelector('[data-node=r2] input').name"))
    check('toggle role switch', sh(pg, "return s.querySelector('[data-node=tg] input').getAttribute('role')") == 'switch')
    check('textarea rows', sh(pg, "return s.querySelector('[data-node=ta]').rows") == 5)
    check('table header and rows', sh(pg, "return s.querySelectorAll('[data-node=tb] th').length") == 2 and sh(pg, "return s.querySelectorAll('[data-node=tb] tbody tr').length") == 2)
    check('tabs active', sh(pg, "return [...s.querySelectorAll('[data-node=tabs] [role=tab]')].map(t => t.getAttribute('aria-selected')).join()") == 'false,true,false')
    check('icon svg path', sh(pg, "return !!s.querySelector('[data-node=ic] svg path')"))
    check('modal title and child', sh(pg, "return s.querySelector('[data-node=md] .mui-modal-title').textContent").startswith('Confirm') and sh(pg, "return !!s.querySelector('[data-node=md] [data-node=mt]')"))
    check('not pwned', not pg.evaluate("!!window.__x"))
    pr = problems(pg)
    for n in ['bad1', 'bad2', 'bad3', 'bad4']:
        check('bad value reported: ' + n, f'Page A › {n}: bad value' in pr, pr[:500])
    # picker adds each new type
    pick_page(pg, pg.eval_on_selector('#page-select', 'e => [...e.options].find(o => !o.disabled).value')); pg.wait_for_timeout(200)
    for label in ['Select', 'Checkbox', 'Radio', 'Toggle', 'Text area', 'Table', 'Tabs', 'Badge', 'Icon', 'Modal']:
        pg.evaluate("() => { document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=root]').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, composed: true, button: 0})); window.dispatchEvent(new PointerEvent('pointerup', {button: 0})); }")
        pg.click('#picker .pick:text-is("' + label + '")'); pg.wait_for_timeout(150)
    added = [c['type'] for c in pg.evaluate("__get('pages/p_a')")['root']['children'][-10:]]
    check('picker adds the 10 new types', added == ['select', 'checkbox', 'radio', 'toggle', 'textarea', 'table', 'tabs', 'badge', 'icon', 'modal'], added)
    # export with Node: escaped, all types present
    state = {'docs': pg.evaluate("() => Object.fromEntries([...window.__store.entries()])")}
    json.dump(state, open(tmp('el-state.json'), 'w'))
    r = subprocess.run(['node', EXPORT_TOOL, PAGE, tmp('el-state.json'), tmp('el-out')], capture_output=True, text=True)
    html = open(tmp('el-out/index.html')).read() if r.returncode == 0 else ''
    check('export: tool ok', r.returncode == 0, r.stderr[:300])
    check('export: escaped', '<img' not in html and '&lt;img' in html)
    for t in ['t-select', 't-checkbox', 't-radio', 't-toggle', 't-textarea', 't-table', 't-tabs', 't-badge', 't-icon', 't-modal']:
        check('export has ' + t, 'class="' + t in html)
    check('export: no bad nodes', 'data-node="bad1"' in html and 'constructor' not in html)
    # blocks
    pg.evaluate("() => __set('ui/style', {classes: {'hero-primary': {color: 'red'}}})"); pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('#canvas-host').shadowRoot.querySelector('[data-node=root]').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, composed: true, button: 0}))")
    for label in ['Navbar', 'Hero', 'Form', 'Card list']:
        pg.click('#blocks .pick:text-is("' + label + '")'); pg.wait_for_timeout(250)
    st = pg.evaluate("__get('ui/style')")['classes']
    check('blocks add their class rules', all(k in st for k in ['nb-bar', 'hero-block', 'form-block', 'cards-block', 'cards-body']), list(st))
    check('blocks keep an existing rule', st['hero-primary'] == {'color': 'red'}, st.get('hero-primary'))
    check('blocks: no problems', problems(pg).replace('\n', ' ').count('bad value') == 4, problems(pg)[:400])
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    check('undo of a block removes tree and rules', 'cards-block' not in pg.evaluate("__get('ui/style')")['classes'])
    check('no js errors', not errs, errs)
    b.close()
except Exception as e:
    R.append(('test run', False, repr(e)[:300]))
sys.exit(report(R))
