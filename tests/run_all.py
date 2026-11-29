"""Run all test files of tests/ and print one line for each.

Run: python3 tests/run_all.py
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['test_package.py', 'test_page.py', 'test_edit.py', 'test_safety.py', 'test_theme.py',
         'test_comments.py', 'test_export.py', 'test_export_limits.py', 'test_select.py', 'test_elements.py',
         'test_canvas.py', 'test_guides.py', 'test_direct.py', 'test_ux.py']
TIMEOUT_S = 600   # per file

failed = 0
for f in FILES:
    r = subprocess.run([sys.executable, os.path.join(HERE, f)], capture_output=True, text=True, timeout=TIMEOUT_S)
    last = (r.stdout.strip().split('\n') or [''])[-1]
    print(f'{"ok  " if r.returncode == 0 else "FAIL"} {f}: {last}')
    if r.returncode != 0:
        failed += 1
        print(r.stdout[-1500:], r.stderr[-1500:], sep='\n')
sys.exit(1 if failed else 0)
