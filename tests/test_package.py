"""Package checks: jelk.json, versions, skill file, paths (jelk specification 0.1, section 2).

Run: python3 tests/test_package.py   (Python standard library only)
With JELK_REPO=<clone of canotir/jelk-repo>, it also runs the checks of the jelk registry tools
(validate_manifest, check_parts, C12 patterns, content flags) on the files of this repository.
This content was generated with AI support (Claude, Anthropic) and subsequently checked and,
where necessary, revised by a human.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = 'mini-ui'
REPO_URL = 'https://github.com/canotir/mini-ui-designer'
SKILL_MAX_BYTES = 20 * 1024            # jelk specification, section 2.5
META_TAG_MAX_LINE = 15                 # jelk specification, section 2.4
DESCRIPTION_MAX_CHARS = 200            # jelk specification, section 2.2
CAPABILITIES = {'db': {'rules': [{'path': '', 'read': 'view', 'write': 'owner'}]}, 'user': {}}
# The source link in the skill, and the SVG namespace of the icons (an identifier, not a network request).
EXPECTED_FLAGS = ['page: external URL www.w3.org', 'skill: contains URLs']
results = []


def check(name, cond, info=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + (f'  [{info}]' if info and not cond else ''))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as fh:
        return fh.read()


def main():
    man = json.loads(read('jelk.json'))
    ver = man.get('version', '')
    check('manifest schema 1 and name', man.get('jelk') == 1 and man.get('name') == NAME)
    check('manifest version is SemVer', re.fullmatch(r'\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?', ver), ver)
    d = man.get('description', '')
    check('description: short, printable, no links, no brackets', len(d) <= DESCRIPTION_MAX_CHARS and d.isprintable() and 'http' not in d and not re.search(r'[<>\[\]()]', d), d)
    check('license MIT', man.get('license') == 'MIT')
    art = man['parts']['artifact']
    paths = [art['entry'], *art['files'], *art.get('claudeDocs', []), art['dataNotes'], man['parts']['skill']['path'], 'LICENSE', 'CHANGELOG.md']
    missing = [p for p in paths if not os.path.isfile(os.path.join(ROOT, p))]
    check('every path in the manifest exists, and LICENSE and CHANGELOG.md', not missing, missing)
    check('entry is artifact/index.html and listed in files', art['entry'] == 'artifact/index.html' and art['entry'] in art['files'])
    check('capabilities as in the spec', art.get('capabilities') == CAPABILITIES, art.get('capabilities'))
    check('no connectors, only the parts artifact and skill', art.get('connectors') == [] and sorted(man['parts']) == ['artifact', 'skill'])

    page = read(art['entry'])
    head = page.split('\n')[:META_TAG_MAX_LINE]
    tag = [l for l in head if 'name="jelk-package"' in l]
    check('meta tag within the first 15 lines', len(tag) == 1)
    m = re.search(r'content="mini-ui@([^"]+)"', tag[0]) if tag else None
    check('meta tag version equals manifest version', m and m.group(1) == ver, m and m.group(1))
    check('mini-ui-version meta tag equals manifest version', f'<meta name="mini-ui-version" content="{ver}">' in page)
    m = re.search(r"const APP_VERSION = '([^']+)';", page)
    check('page APP_VERSION equals manifest version', m and m.group(1) == ver, m and m.group(1))
    check('header comment has the version', f'Mini UI Designer {ver}.' in '\n'.join(page.split('\n')[:15]))
    check('page core block exists', '<script id="mui-core">' in page)

    skill = read(man['parts']['skill']['path'])
    size = len(skill.encode('utf-8'))
    check('skill file is at most 20 KB', size <= SKILL_MAX_BYTES, size)
    check('skill name equals package name', re.search(r'^name: "mini-ui"$', skill, re.M) is not None)
    lines = [l for l in skill.split('\n') if l.startswith('Jelk-package:')]
    check('skill has exactly one Jelk-package line', lines == [f'Jelk-package: {NAME}@{ver}'], lines)
    check('skill version equals manifest version', f'Skill version: {ver}' in skill)
    check('skill names the repository', REPO_URL in skill)
    for p in ['artifact/index.html', 'claude/integration.md', 'claude/mui-export.js']:
        check('skill uses the path ' + p, p in skill)

    check('integration doc version equals manifest version', f'Version: {ver}.' in read('claude/integration.md'))
    check('specification version equals manifest version', f'Version: {ver}.' in read('docs/specification.md'))
    check('changelog has an entry for the version', re.search(r'^## ' + re.escape(ver) + r' ', read('CHANGELOG.md'), re.M) is not None)
    check('data notes have an entry for the version', f'## {ver}' in read(art['dataNotes']))
    check('README status names the version', f'Status: version {ver}' in read('README.md'))
    readme = read('README.md')
    for cmd in ['new', 'open', 'list', 'review', 'export']:
        check(f'README and skill both list /mini-ui {cmd}', f'/mini-ui {cmd}' in readme and f'/mini-ui {cmd}' in skill)

    r = subprocess.run(['node', '--check', os.path.join(ROOT, 'claude', 'mui-export.js')], capture_output=True, text=True)
    check('claude/mui-export.js syntax', r.returncode == 0, r.stderr[:200])

    jelk = os.environ.get('JELK_REPO')
    if jelk:
        sys.path.insert(0, os.path.join(jelk, 'tools'))
        import jelk_core as core  # noqa: E402  (the registry's own checks)
        try:
            core.validate_manifest(man)
            blobs = {p: open(os.path.join(ROOT, p), 'rb').read() for p in core.manifest_paths(man, True)}
            core.check_parts(man, blobs, True)
            ok, info = True, ''
        except Exception as e:  # the checker reports a problem as an exception
            ok, info = False, str(e)
        check('jelk_core: manifest and parts', ok, info)
        if ok:
            c12 = [f for t in core.text_blocks(man, blobs) for f in core.c12_findings(t, NAME)]
            check('jelk_core: no C12 findings', not c12, c12)
            flags = core.compute_flags(man, blobs)
            check('jelk_core: only the expected flags', flags == EXPECTED_FLAGS, flags)
    else:
        print('SKIP jelk_core checks (set JELK_REPO to a clone of canotir/jelk-repo)')

    n = sum(r for _, r in results)
    print(f'{n}/{len(results)} passed')
    return 0 if n == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
