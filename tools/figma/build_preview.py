"""HTML staging copy of the Figma prototype -> wireframes-aap/figma-preview.html (one offline file).

Each Figma frame is the live HTML page it was measured from (wireframes-aap/_src), and every interaction, overlay and
transition comes from flow.py with Figma's own numbers. Change pages or flow.py, rebuild, check here, then publish.
The "Pending for Figma" panel lists what changed since the last publish (pages by content, behaviours by value).

  python tools/figma/build_preview.py                    # rebuild the preview
  python tools/figma/build_preview.py --mark-published   # after a Figma batch: everything now counts as published
made by Akshay Agrawal, intern at DRL :)
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flow   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'wireframes-aap', '_src')
OUT = os.path.join(ROOT, 'wireframes-aap', 'figma-preview.html')
PUB = os.path.join(HERE, 'published.json')


def md5(x):
    return hashlib.md5(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]


names = [f['src'] for f in flow.FRAMES] + flow.EXTRA_PAGES
heads, bodies = set(), {}
for n in names:
    s = open(os.path.join(SRC, n + '.html'), encoding='utf-8').read()
    i = s.rfind('<body>')   # the builder's own body; the saved AAP head has an earlier <body> before its CSS
    heads.add(s[:i])
    bodies[n] = s[i:]
if len(heads) != 1:
    sys.exit('pages no longer share one <head>; store heads per page in build_preview.py')
head = heads.pop()

now = {'pages': {n: md5(b) for n, b in bodies.items()}, 'items': {i: md5(v) for i, v in flow.items()}}
if '--mark-published' in sys.argv:
    json.dump(now, open(PUB, 'w', encoding='utf-8'), indent=1)
    print('marked published:', len(now['pages']), 'pages,', len(now['items']), 'behaviours')
pub = json.load(open(PUB, encoding='utf-8')) if os.path.exists(PUB) else {'pages': {}, 'items': {}}
pending = {'pages': [n for n, h in now['pages'].items() if pub['pages'].get(n) != h],
           'items': [i for i, h in now['items'].items() if pub['items'].get(i) != h],
           'removed': [i for i in pub['items'] if i not in now['items']]}

spec = {k: getattr(flow, k) for k in ('STEPS', 'T', 'FRAMES', 'START', 'SIDE', 'TOASTS', 'DIALOGS', 'LOADING', 'BUTTONS', 'TOPBAR',
                                      'TYPING', 'UPLOADS', 'DROPDOWNS', 'SWITCHES', 'PICKERS')}
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
data = 'const HEAD=%s;const PAGES=%s;const F=%s;const PENDING=%s;' % (js(head), js(bodies), js(spec), js(pending))
open(OUT, 'w', encoding='utf-8', newline='\n').write(open(os.path.join(HERE, 'preview_template.html'), encoding='utf-8').read().replace('/*DATA*/', data))
print('wrote %s: %d frames, %d KB; pending for Figma: %d pages, %d behaviours%s' % (
    os.path.relpath(OUT, ROOT), len(flow.FRAMES), os.path.getsize(OUT) // 1024, len(pending['pages']), len(pending['items']),
    (', %d removed' % len(pending['removed'])) if pending['removed'] else ''))
for k in ('pages', 'items', 'removed'):
    for x in pending[k]:
        print('  pending', k[:-1] if k != 'removed' else 'removed', x)
