"""Batch 3 Figma update without rebuilding screens (keeps all existing interactions):
A  swap the 4 changed cards (screen 4 Run Map, screen 6 Model Summary + Suggested Next Runs, screen 7 Best Result by Run)
B  add screen 4b (earlier results imported) with its links, a toast and a dialog; link screen 4's Start-from field to it
C  rebuild the screen 6 column-picker card from the three measured column pages
Usage: python tools/figma/gen_batch3.py <chrome.exe>   -> tools/figma/out/batch3_A/B/C.js
made by Akshay Agrawal, intern at DRL :)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_figma as bf   # noqa: E402

SRC, OUT = bf.SRC, bf.OUT
FIDS = {'4': '1:6', '6': '1:8', '7': '1:9', '5': '1:7', '3': '1:5'}
chrome = sys.argv[1]


def measure(name, h):
    d = bf.measure_page(chrome, os.path.join(SRC, name + '.html'), h)
    for it in d['items']:
        if it['t'] == 'svg':
            it['s'] = bf.shrink_svg(it['s'])
            cells = bf.HEAT.findall(it['s'])
            if len(cells) > 20:
                first = bf.HEAT.search(it['s']).start()
                it['s'] = bf.HEAT.sub('', it['s'])
                it['s'] = it['s'][:first] + '__H__' + it['s'][first:]
                it['hx'] = [float(cells[0][2]), float(cells[0][3]), [[float(a), float(b), float(o)] for a, b, _, _, o in cells]]
    return d['items']


def subtree(items, title):
    """Items of the card whose title text is `title` (the card box first)."""
    boxes = {it['id']: it for it in items if it['t'] == 'box'}
    card = next(b for b in boxes.values() if b['name'] == 'div.card' and any(
        t['t'] == 'txt' and t['p'] == b['id'] and ''.join(r['s'] for r in t['runs']) == title for t in items))
    def inside(it):
        p = it['p'] if it['t'] != 'box' else it['id']
        while p:
            if p == card['id']:
                return True
            p = boxes[p]['p'] if p in boxes else 0
        return False
    return [it for it in items if inside(it)]


def js_data(items):
    pal, comp = bf.compact(items)
    return 'const PAL=' + json.dumps(pal, separators=(',', ':')) + ';const D=' + json.dumps(comp, separators=(',', ':'), ensure_ascii=False) + ';\n'


m4, m6, m7 = measure('04-starting-design', 1080), measure('06-model-next-runs', 1420), measure('07-narrow-finish', 1080)
m4b = measure('04-starting-design--earlier', 1330)
mcols = {'Phenyl-hexyl': m6, 'C18': measure('06-model-next-runs--c18', 1420), 'Polar-embedded': measure('06-model-next-runs--polar-embedded', 1420)}

SWAP = r'''async function swapCard(fid,title,items,pal){const F=await figma.getNodeByIdAsync(fid);const main=F.findOne(n=>n.name==='div.col-lg-10');
  const old=main.children.find(n=>n.type==='FRAME'&&n.name==='div.card'&&n.findOne(t=>t.type==='TEXT'&&t.characters===title));
  if(!old)throw Error('card not found: '+title);const idx=main.children.indexOf(old);old.remove();
  PAL=pal;const made=[];build(items,main,320,56,made);const card=await figma.getNodeByIdAsync(made[0]);main.insertChild(idx,card);return made.length}
'''
LIB = 'let PAL=[];\n' + bf.JS_LIB.replace('const C=i=>PAL[i]', 'const C=i=>PAL[i]')

# ---- A: card swaps
partsA = []
for key, fid, items, title in (('a', FIDS['4'], m4, 'Run Map'), ('b', FIDS['6'], m6, 'Model Summary · Round 1'),
                               ('c', FIDS['6'], m6, 'Suggested Next Runs'), ('d', FIDS['7'], m7, 'Best Result by Run')):
    pal, comp = bf.compact(subtree(items, title))
    partsA.append((title, fid, pal, comp))
A = ('// batch 3 A: swap changed cards (keeps every interaction). made by Akshay Agrawal, intern at DRL\n' + LIB + SWAP +
     'const out=[],errs=[];\n' +
     ''.join(f"try{{out.push({json.dumps(t)}+': '+await swapCard('{fid}',{json.dumps(t)},{json.dumps(c, separators=(',', ':'), ensure_ascii=False)},{json.dumps(p, separators=(',', ':'))}))}}catch(e){{errs.push(String(e).slice(0,150))}}\n"
             for t, fid, p, c in partsA) + 'return{out,errs};')

# ---- B: screen 4b frame + wiring
pal_b, comp_b = bf.compact([it for it in m4b if not it['nav']])
B = ('// batch 3 B: screen 4b (earlier results imported) + links. made by Akshay Agrawal, intern at DRL\n' +
     'const PAL=' + json.dumps(pal_b, separators=(',', ':')) + ';const D=' + json.dumps(comp_b, separators=(',', ':'), ensure_ascii=False) + ';\n' + bf.JS_LIB +
     open(os.path.join(os.path.dirname(__file__), 'batch3_B_tail.js'), encoding='utf-8').read())

# ---- C: picker card variants from the three measured pages
HEATP = {'Phenyl-hexyl': [0, 0, 1], 'C18': [-80, 87, 0.85], 'Polar-embedded': [187, -10, 0.6]}   # same as build_aap_screens.MAP_BY_COLUMN
cards = {}
for c, items in mcols.items():
    sub = subtree(items, 'Predicted Resolution Map')
    for it in sub:
        if it.get('hx'):
            del it['hx']
            it['hg'] = HEATP[c]          # Figma regenerates the heat cells from the formula (keeps the call small)
    pal, comp = bf.compact(sub)
    for it, src in zip(comp, sub):
        if 'hg' in src:
            it['hg'] = src['hg']
    cards[c] = (pal, comp)
HG = ("if(it.hg){const[hx,hy,hk]=it.hg,W=860,H=340,n=30,cw=(W-60)/n,ch=(H-50)/n;let r='';for(let i=0;i<n;i++)for(let j=0;j<n;j++){"
      "const x=(j+.5)/n,y=1-(i+.5)/n,v=Math.exp(-((x-.22)**2/.03+(y-.4)**2/.06)),cx=40+j*cw+hx,cy=10+i*ch+hy;"
      "if(v>.04&&40<=cx&&cx+cw<=W-20+.5&&10<=cy&&cy+ch<=H-40+.5)r+='<rect x=\"'+cx.toFixed(1)+'\" y=\"'+cy.toFixed(1)+'\" width=\"'+(cw+.3).toFixed(1)+'\" height=\"'+(ch+.3).toFixed(1)+'\" fill=\"#4c48f7\" fill-opacity=\"'+(.9*v*hk).toFixed(2)+'\"/>'}"
      "s=s.replace('__H__',r)}\n   ")
C = ('// batch 3 C: rebuild the screen 6 column-picker card from measured pages. made by Akshay Agrawal, intern at DRL\n' + LIB.replace('   n=figma.createNodeFromSvg(s);', '   ' + HG + 'n=figma.createNodeFromSvg(s);') +
     'const CARDS=' + json.dumps({c: {'pal': p, 'd': d} for c, (p, d) in cards.items()}, separators=(',', ':'), ensure_ascii=False) + ';\n' +
     open(os.path.join(os.path.dirname(__file__), 'batch3_C_tail.js'), encoding='utf-8').read())

for k, code in (('A', A), ('B', B), ('C', C)):
    open(os.path.join(OUT, f'batch3_{k}.js'), 'w', encoding='utf-8', newline='\n').write(code)
    print(k, len(code), 'chars')
