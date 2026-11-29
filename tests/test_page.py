"""Page and validator: render, pages, viewports, XSS, CSS injection, read-only mode (milestone 1).

Run: python3 tests/test_page.py   (Playwright for Python and Chrome)
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, PAGE, MOCK, CHROME, EXPORT_TOOL, tmp, report, pick_page, page_click  # noqa: E402
import json, sys
from playwright.sync_api import sync_playwright
R = []
def check(name, cond, info=''):
    R.append((name, bool(cond), info))
def problems(pg): return pg.eval_on_selector_all('#problems li', 'els => els.map(e => e.textContent)')
def sh(pg, js): return pg.evaluate("() => { const s = document.querySelector('#canvas-host').shadowRoot; " + js + " }")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    # --- browser mode
    pg = b.new_page(viewport={'width':1400,'height':900})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.goto(URL); pg.wait_for_timeout(300)
    check('browser: mode', pg.text_content('#mode') == 'browser', pg.text_content('#mode'))
    check('browser: empty state', pg.is_visible('#empty'))
    pg.click('#load-sample'); pg.wait_for_timeout(400)
    names = pg.eval_on_selector_all('#page-select option:not([disabled])', 'e => e.map(x=>x.textContent)')
    check('browser: 2 pages', names == ['Home','Sign in'], names)
    check('browser: no problems', problems(pg) == ['None'], problems(pg))
    check('home: h1 text', sh(pg, "return s.querySelector('h1').textContent") == 'Design the layout. Style it once.')
    check('home: header instance', sh(pg, "return !!s.querySelector('[data-instance=k_header] .t-nav')"))
    check('home: grid 3 cols', '3' in sh(pg, "return s.querySelector('[data-node=features]').style.gridTemplateColumns"))
    check('frame: note left 260px', sh(pg, "return getComputedStyle(s.querySelector('[data-node=board-note]')).left") == '260px')
    check('token resolved', sh(pg, "return getComputedStyle(s.querySelector('[data-node=cta]')).backgroundColor") == 'rgb(14, 124, 134)')
    pg.screenshot(path=tmp('home.png'))
    pick_page(pg, label='Sign in'); pg.wait_for_timeout(300)
    check('login: 2 inputs', sh(pg, "return s.querySelectorAll('input').length") == 2)
    check('login: password type', sh(pg, "return s.querySelector('[data-node=pw]').type") == 'password')
    pg.select_option('#vp', '360'); pg.wait_for_timeout(200)
    check('viewport 360', pg.evaluate("document.querySelector('#canvas-host').getBoundingClientRect().width") == 360)
    pg.screenshot(path=tmp('login360.png'))
    pg.reload(); pg.wait_for_timeout(400)
    check('reload: remembers page', pg.eval_on_selector('#page-select', 'e => e.selectedOptions[0] ? e.selectedOptions[0].textContent : null') == 'Sign in')
    check('browser: no js errors', not errs, errs)

    # --- artifact mode with mock, hostile data
    pg2 = b.new_page(viewport={'width':1400,'height':900})
    errs2 = []; pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.add_init_script(MOCK)
    pg2.goto(URL); pg2.wait_for_timeout(300)
    check('artifact: mode', pg2.text_content('#mode') == 'artifact')
    evil = {
      'ui/style': {'tokens': {'c.a': 'red', 'BAD': 'x', 'c.u': 'url(http://x)'},
                   'types': {'text': {'color': '{c.a}', 'position': 'fixed', 'background': 'red;}</style><script>alert(1)</script>'},
                             'script': {'color': 'red'}},
                   'classes': {'x:hover': {'color': '{nope}'}, 'Bad Class': {'color':'red'}, 'q': {'font-family': '"Arial'}}},
      'ui/components': {'items': {'k_loop': {'name': 'Loop', 'root': {'id': 'l', 'type': 'stack', 'children': [{'id':'li','type':'instance','props':{'ref':'k_loop'}}]}}}},
      'pages/p_a': {'root': {'id': 'r', 'type': 'stack', 'children': [
          {'id': 't1', 'type': 'text', 'class': 'ok Evil"', 'props': {'text': '<img src=x onerror="window.__pwned=1">', 'onclick': 'x'}},
          {'id': 't1', 'type': 'text'},
          {'id': 's', 'type': 'script'},
          {'id': 'h', 'type': 'heading', 'props': {'level': 9, 'text': 'H'}},
          {'id': 'in', 'type': 'instance', 'props': {'ref': 'k_loop'}},
          {'id': 'miss', 'type': 'instance', 'props': {'ref': 'k_none'}},
          {'id': 'leaf', 'type': 'text', 'children': []},
          {'id': 'g', 'type': 'grid', 'props': {'cols': '3); background:url(x'}},
        ]}, 'rev': 1, 'by': 'claude', 'at': '2026-11-28T00:00:00Z'},
      'ui/pages': {'order': ['p_a', 'p_a', 'BAD'], 'items': {'p_a': {'name': '<b>A</b>'}}},
      'meta/schema': {'version': 1},
    }
    for k, v in evil.items(): pg2.evaluate("([k,v]) => window.__set(k,v)", [k, v])
    pg2.wait_for_timeout(400)
    pr = problems(pg2)
    css = sh(pg2, "return s.querySelectorAll('style')[1].textContent")
    check('xss: no img element', sh(pg2, "return s.querySelectorAll('img').length") == 0)
    check('xss: not pwned', not pg2.evaluate("!!window.__pwned"))
    check('xss: text as text', '<img' in sh(pg2, "return s.querySelector('[data-node=t1]').textContent"))
    check('xss: page name as text', pg2.eval_on_selector('#page-select option:not([disabled])', 'e => e.textContent') == '<b>A</b>')
    check('css: no url/script/position', all(x not in css for x in ['url', 'script', 'position', '<', 'nope', 'Arial']), css)
    check('css: token var used', 'color:var(--t-c-a)' in css, css)
    check('loop: error box', 'contains itself' in sh(pg2, "return s.querySelector('[data-node=in]').textContent"))
    check('missing comp: error box', 'Unknown component' in sh(pg2, "return s.querySelector('[data-node=miss]').textContent"))
    check('heading level 9 dropped -> h2', sh(pg2, "return s.querySelector('[data-node=h]').tagName") == 'H2')
    check('grid bad cols ignored', sh(pg2, "return s.querySelector('[data-node=g]').style.gridTemplateColumns") == 'repeat(2, minmax(0px, 1fr))')
    joined = '\n'.join(pr)
    for needle in ['bad token name', 'token c.u', 'property "position"', 'character not allowed', 'unknown type "script"',
                   'unknown token "nope"', 'bad class key', 'unbalanced quotes', 'duplicate node id', 'prop "onclick"', 'bad class name',
                   'bad value for "level"', 'has no children', 'duplicate page', 'bad page id']:
        check('problem: ' + needle, needle in joined)
    pg2.screenshot(path=tmp('evil.png'))
    # read-only
    pg2.evaluate("() => window.__set('meta/schema', {version: 3})"); pg2.wait_for_timeout(300)
    check('schema 3 (newer): banner', pg2.is_visible('#ro-banner'))
    check('artifact: no js errors', not errs2, errs2)
    b.close()

sys.exit(report(R))
