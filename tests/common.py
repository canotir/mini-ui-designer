"""Shared paths and helpers for the browser tests (Playwright for Python, headless Chrome).

This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, 'skill', 'mini-ui', 'assets', 'index.html')
URL = 'file://' + PAGE
MOCK_PATH = os.path.join(HERE, 'mock.js')
with open(MOCK_PATH, encoding='utf-8') as fh:
    MOCK = fh.read()
EXPORT_TOOL = os.path.join(ROOT, 'skill', 'mini-ui', 'scripts', 'mui-export.js')
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
TMP = tempfile.mkdtemp(prefix='mini-ui-test-')   # screenshots and export output of one run


def tmp(name):
    return os.path.join(TMP, name)


def report(results):
    """Print the results and return the exit code: 0 if all checks passed."""
    for name, ok, info in results:
        print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(info)[:300]))
    n = sum(1 for r in results if r[1])
    print(f'\n{n}/{len(results)} passed')
    return 0 if n == len(results) else 1


# The page controls are in the Layers panel (M19). These helpers open it, act, and go back
# to the panel that was open before (pick_page), or stay in Layers (page_click: a dialog may follow).
def _tab(pg):
    return pg.evaluate("() => { const b = document.querySelector('.tabs [aria-selected=true]'); return b ? b.dataset.tab : 'inspect'; }")


def pick_page(pg, value=None, label=None):
    prev = _tab(pg)
    pg.click('.tabs button[data-tab=layers]'); pg.wait_for_timeout(80)
    if label is not None:
        pg.select_option('#page-select', label=label)
    else:
        pg.select_option('#page-select', value)
    pg.wait_for_timeout(150)
    if prev != 'layers':
        pg.click('.tabs button[data-tab=%s]' % prev); pg.wait_for_timeout(80)


def page_click(pg, selector):
    pg.click('.tabs button[data-tab=layers]'); pg.wait_for_timeout(80)
    if selector in ('#page-rename', '#page-dup', '#page-up', '#page-down', '#page-del'):   # items of the page menu (M20)
        pg.click('#page-more'); pg.wait_for_timeout(80)
    pg.click(selector)
