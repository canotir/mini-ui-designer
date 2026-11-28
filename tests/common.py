"""Shared paths and helpers for the browser tests (Playwright for Python, headless Chrome).

This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, 'artifact', 'index.html')
URL = 'file://' + PAGE
MOCK_PATH = os.path.join(HERE, 'mock.js')
with open(MOCK_PATH, encoding='utf-8') as fh:
    MOCK = fh.read()
EXPORT_TOOL = os.path.join(ROOT, 'claude', 'mui-export.js')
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
