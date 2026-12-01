"""Turn the 7 wireframe screens into editable Figma layers.

1. extract  - render each wireframes-aap/_src page in headless Chrome at its exact size and measure every box,
              text run, input and icon (tools/figma/extract.js)        -> out/NN.json
2. preview  - redraw those measurements as plain HTML and pixel-diff them against the wireframe PNGs, so
              extraction errors are caught locally before any Figma call -> out/preview_NN.png + diff %
3. gen      - write the use_figma scripts (setup, one per screen, links) -> out/call_*.js

Usage: python tools/figma/build_figma.py <chrome.exe> [extract|preview|gen ...]

made by Akshay Agrawal, intern at DRL :)
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'wireframes-aap', '_src')
OUT = os.path.join(ROOT, 'tools', 'figma', 'out')
EXTRACT = open(os.path.join(ROOT, 'tools', 'figma', 'extract.js'), encoding='utf-8').read()
SCREENS = [('01-product-details', 1080, 'Product Details'), ('02-inputs-outputs', 1330, 'Inputs & Outputs'),
           ('03-safe-limits', 1080, 'Safe Limits'), ('04-starting-design', 1080, 'Starting Design'),
           ('05-results', 1080, 'Results'), ('06-model-next-runs', 1420, 'Model & Next Runs'),
           ('07-narrow-finish', 1080, 'Narrow & Finish')]


def chrome_run(chrome, args):
    return subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=10000'] + args,
                          capture_output=True, timeout=180, encoding='utf-8', errors='replace')


def measure_page(chrome, src_path, h):
    """Render one page at exactly 1920 x h and return extract.js's measurements."""
    page = open(src_path, encoding='utf-8').read()
    tmp = src_path[:-5] + '._measure.html'
    open(tmp, 'w', encoding='utf-8').write(page + '<script>' + EXTRACT + '</script>')
    ww, wh = 1920, h
    try:
        for _ in range(3):   # --dump-dom gives a slightly smaller viewport than --window-size; grow the window until it is exact
            res = chrome_run(chrome, ['--dump-dom', f'--window-size={ww},{wh}', 'file:///' + tmp.replace('\\', '/')])
            m = re.search(r'<script type="application/json" id="figma-dump">(.*?)</script>', res.stdout, re.S)
            if not m:
                sys.exit(f'{src_path}: no dump found\n{res.stderr[-800:]}')
            data = json.loads(m.group(1))
            if (data['W'], data['H']) == (1920, h):
                return data
            ww, wh = ww + 1920 - data['W'], wh + h - data['H']
        return data
    finally:
        os.remove(tmp)


def extract(chrome):
    for name, h, _ in SCREENS:
        data = measure_page(chrome, os.path.join(SRC, name + '.html'), h)
        json.dump(data, open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8'))
        kinds = {}
        for it in data['items']:
            kinds[it['t']] = kinds.get(it['t'], 0) + 1
        print(f'{name}: viewport {data["W"]}x{data["H"]}, {kinds}')


# ---------- preview: redraw the measurements as plain absolutely-positioned HTML
def css_rgba(c):
    return f'rgba({round(c[0] * 255)},{round(c[1] * 255)},{round(c[2] * 255)},{c[3]})'


def preview_html(data):
    W = 'font-family:"Open Sans",sans-serif;'
    out = [f'<!doctype html><html><head><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;700&display=swap">'
           f'<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{background:{css_rgba(data["bg"])};font-synthesis:none;text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased}}'
           f'div,span{{position:absolute}}.t{{white-space:pre;{W}}}.t span{{position:static}}.m{{white-space:pre-wrap}}</style></head><body>']
    order = [it for it in data['items'] if not it['nav']] + [it for it in data['items'] if it['nav']]
    for it in order:
        x, y = it['x'], it['y']
        if it['t'] == 'box':
            st = [f'left:{x}px;top:{y}px;width:{it["w"]}px;height:{it["h"]}px']
            if it['bg']:
                st.append(f'background:{css_rgba(it["bg"])}')
            if it['gr']:
                st.append('background:linear-gradient({}deg,{})'.format(it['gr']['a'], ','.join(f'{css_rgba(c)} {p * 100}%' for p, c in it['gr']['s'])))
            if it['bw']:
                st.append('border-style:solid;border-width:{}px {}px {}px {}px;border-color:{}'.format(*it['bw'], css_rgba(it['bc'])))
            st.append('border-radius:{}px {}px {}px {}px'.format(*it['rad']))
            if it['sh']:
                st.append('box-shadow:' + ','.join(f'{"inset " if s["i"] else ""}{s["x"]}px {s["y"]}px {s["b"]}px {s["sp"]}px {css_rgba(s["c"])}' for s in it['sh']))
            out.append(f'<div style="{";".join(st)}"></div>')
        elif it['t'] == 'svg':
            s = re.sub(r'<svg', f'<svg style="position:absolute;left:{x}px;top:{y}px"', it['s'], count=1)
            out.append(s)
        else:
            spans = ''.join(f'<span style="font-size:{r["fs"]}px;font-weight:{700 if r["fw"] >= 600 else 400};color:{css_rgba(r["c"])}">{esc(r["s"])}</span>' for r in it['runs'])
            w = f'width:{it["w"]}px;' if it['ml'] else ''
            if it['al'] == 'c' and not it['ml']:
                pos = f'left:{x + it["w"] / 2}px;transform:translateX(-50%);'
            elif it['al'] == 'r' and not it['ml']:
                pos = f'left:{x + it["w"]}px;transform:translateX(-100%);'
            else:
                pos = f'left:{x}px;'
            out.append(f'<div class="t{" m" if it["ml"] else ""}" style="{pos}top:{y}px;{w}line-height:{it["L"]}px">{spans}</div>')
    return ''.join(out) + '</body></html>'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def preview(chrome):
    from PIL import Image, ImageChops
    for name, h, _ in SCREENS:
        data = json.load(open(os.path.join(OUT, name + '.json'), encoding='utf-8'))
        p = os.path.join(OUT, 'preview_' + name + '.html')
        open(p, 'w', encoding='utf-8').write(preview_html(data))
        png = os.path.join(OUT, 'preview_' + name + '.png')
        chrome_run(chrome, ['--force-device-scale-factor=2', f'--window-size=1920,{h}', f'--screenshot={png}', 'file:///' + p.replace('\\', '/')])
        a = Image.open(os.path.join(ROOT, 'wireframes-aap', name + '.png')).convert('RGB')
        b = Image.open(png).convert('RGB')
        d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 60 else 0)
        print(f'{name}: {100 * sum(d.histogram()[255:]) / (a.width * a.height):.2f}% pixels differ')


# ---------- gen: compact data + a small interpreter that rebuilds it with the Figma Plugin API
JS_LIB = r'''const FR={family:'Open Sans',style:'Regular'},FB={family:'Open Sans',style:'Bold'};
await Promise.all([figma.loadFontAsync(FR),figma.loadFontAsync(FB)]);
const C=i=>PAL[i],P=i=>{const c=C(i);return{type:'SOLID',color:{r:c[0],g:c[1],b:c[2]},opacity:c[3]}};
function grad(g,w,h){const t=g[0]*Math.PI/180,s=Math.sin(t),c=Math.cos(t),L=Math.abs(w*s)+Math.abs(h*c),a=w*s/L,b=-h*c/L;
 const st=g[1].map(x=>[x[0],C(x[1])]).sort((x,y)=>x[0]-y[0]);
 const at=p=>{if(p<=st[0][0])return st[0][1];if(p>=st[st.length-1][0])return st[st.length-1][1];
  for(let i=0;i<st.length-1;i++){const[p0,c0]=st[i],[p1,c1]=st[i+1];if(p>=p0&&p<=p1){const f=(p-p0)/((p1-p0)||1);return c0.map((v,k)=>v+(c1[k]-v)*f)}}};
 const pts=[...new Set([0,...st.map(x=>x[0]).filter(p=>p>0&&p<1),1])];
 return{type:'GRADIENT_LINEAR',gradientTransform:[[a,b,0.5-a/2-b/2],[-b,a,0.5+b/2-a/2]],
  gradientStops:pts.map(p=>{const c=at(p);return{position:p,color:{r:c[0],g:c[1],b:c[2],a:c[3]}}})}}
function build(items,root,ox,oy,made){const at={0:[root,ox,oy]};
 for(const it of items){const[par,px,py]=at[it.p]||at[0];let n;
  if(it.t==='b'){n=figma.createFrame();par.appendChild(n);n.name=it.n;n.resize(Math.max(it.w,0.01),Math.max(it.h,0.01));
   const f=[];if(it.bg!==undefined)f.push(P(it.bg));if(it.gr)f.push(grad(it.gr,it.w,it.h));n.fills=f;n.clipsContent=!!it.cl;
   const r=it.r||[0,0,0,0];n.topLeftRadius=r[0];n.topRightRadius=r[1];n.bottomRightRadius=r[2];n.bottomLeftRadius=r[3];
   if(it.bw){n.strokes=[P(it.bc)];n.strokeAlign=it.ce?'CENTER':'INSIDE';n.strokeTopWeight=it.bw[0];n.strokeRightWeight=it.bw[1];n.strokeBottomWeight=it.bw[2];n.strokeLeftWeight=it.bw[3]}
   if(it.sh)n.effects=it.sh.map(s=>{const c=C(s[0]);return{type:s[5]?'INNER_SHADOW':'DROP_SHADOW',color:{r:c[0],g:c[1],b:c[2],a:c[3]},offset:{x:s[1],y:s[2]},radius:s[3],spread:s[4],visible:true,blendMode:'NORMAL'}});
   n.x=it.x-px;n.y=it.y-py;at[it.id]=[n,it.x,it.y]}
  else if(it.t==='s'){let s=it.s;if(it.hx){const[w,h,a]=it.hx;s=s.replace('__H__',a.map(q=>'<rect x="'+q[0]+'" y="'+q[1]+'" width="'+w+'" height="'+h+'" fill="#4c48f7" fill-opacity="'+q[2]+'"/>').join(''))}
   n=figma.createNodeFromSvg(s);par.appendChild(n);n.name=it.n;
   if(Math.abs(n.width-it.w)>0.5||Math.abs(n.height-it.h)>0.5)n.resize(it.w,it.h);n.x=it.x-px;n.y=it.y-py}
  else{n=figma.createText();n.fontName=FR;n.characters=it.ru.map(r=>r[0]).join('');n.lineHeight={unit:'PIXELS',value:it.L};
   let i=0;for(const r of it.ru){const j=i+r[0].length;n.setRangeFontName(i,j,r[2]>=600?FB:FR);n.setRangeFontSize(i,j,r[1]);n.setRangeFills(i,j,[P(r[3])]);i=j}
   par.appendChild(n);n.name=n.characters.slice(0,40);
   if(it.ml){n.resize(it.w+1,it.L);n.textAutoResize='HEIGHT'}else n.textAutoResize='WIDTH_AND_HEIGHT';
   let x=it.x;if(!it.ml&&it.al==='c')x=it.x+it.w/2-n.width/2;else if(!it.ml&&it.al==='r')x=it.x+it.w-n.width;n.x=x-px;n.y=it.y-py}
  made.push(n.id)}}
'''


def compact(items):
    """Short keys, palette-indexed colours; heat-map rects folded into a loop-friendly list."""
    pal, out = [], []

    def ci(c):
        c = [round(v, 3) for v in c[:3]] + [round(c[3], 3)]
        if c not in pal:
            pal.append(c)
        return pal.index(c)
    for it in items:
        if it['t'] == 'box':
            o = {'t': 'b', 'id': it['id'], 'p': it['p'], 'x': it['x'], 'y': it['y'], 'w': it['w'], 'h': it['h'], 'n': it['name']}
            if it['bg']:
                o['bg'] = ci(it['bg'])
            if it['gr']:
                o['gr'] = [it['gr']['a'], [[round(p, 4), ci(c)] for p, c in it['gr']['s']]]
            if it['bw']:
                o['bw'], o['bc'] = it['bw'], ci(it['bc'])
                if it['cell']:
                    o['ce'] = 1
            if any(it['rad']):
                o['r'] = it['rad']
            if it['sh']:
                o['sh'] = [[ci(s['c']), s['x'], s['y'], s['b'], s['sp'], 1 if s['i'] else 0] for s in it['sh']]
            if it['clip']:
                o['cl'] = 1
        elif it['t'] == 'svg':
            o = {'t': 's', 'p': it['p'], 'x': it['x'], 'y': it['y'], 'w': it['w'], 'h': it['h'], 'n': it['name'], 's': it['s']}
            if 'hx' in it:
                o['hx'] = it['hx']
        else:
            o = {'t': 't', 'p': it['p'], 'x': it['x'], 'y': it['y'], 'w': it['w'], 'L': it['L'],
                 'ru': [[r['s'], r['fs'], r['fw'], ci(r['c'])] for r in it['runs']]}
            if it['ml']:
                o['ml'] = 1
            if it['al'] != 'l':
                o['al'] = it['al']
        out.append(o)
    return pal, out


HEAT = re.compile(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="#4c48f7" fill-opacity="([\d.]+)"/>')


def shrink_svg(s):
    s = re.sub(r'\s+xmlns:xlink="[^"]*"', '', s)
    s = re.sub(r'(\d+\.\d)\d{2,}', r'\1', s)       # coordinates to 1 decimal; 2-decimal opacities are left alone
    return re.sub(r'>\s+<', '><', s)


def gen(_chrome=None):
    sizes = {}
    nav = None
    for k, (name, h, step) in enumerate(SCREENS):
        data = json.load(open(os.path.join(OUT, name + '.json'), encoding='utf-8'))
        for it in data['items']:
            if it['t'] == 'svg':
                it['s'] = shrink_svg(it['s'])
                cells = HEAT.findall(it['s'])
                if len(cells) > 20:      # heat map: send x, y, opacity only; Figma rebuilds the rects
                    assert len({(c[2], c[3]) for c in cells}) == 1
                    first = HEAT.search(it['s']).start()
                    it['s'] = HEAT.sub('', it['s'])
                    it['s'] = it['s'][:first] + '__H__' + it['s'][first:]
                    it['hx'] = [float(cells[0][2]), float(cells[0][3]), [[float(a), float(b), float(o)] for a, b, _, _, o in cells]]
        navs = [it for it in data['items'] if it['nav']]
        body = [it for it in data['items'] if not it['nav']]
        if nav is None:
            nav = navs
        pal, items = compact(body)
        code = (f'// screen {k + 1}: {step}\nconst PAL={json.dumps(pal, separators=(",", ":"))};\nconst D={json.dumps(items, separators=(",", ":"), ensure_ascii=False)};\n'
                + JS_LIB +
                "const F=await figma.getNodeByIdAsync('__FRAME__');const made=[];build(D,F,0,0,made);\n"
                "const nav=(await figma.getNodeByIdAsync('__NAV__')).createInstance();F.appendChild(nav);nav.x=__NAVX__;nav.y=__NAVY__;made.push(nav.id);\n"
                "return{frame:F.id,count:made.length,ids:made.slice(0,5)};")
        open(os.path.join(OUT, f'call_screen{k + 1}.js'), 'w', encoding='utf-8').write(code)
        sizes[name] = len(code)
    # setup: 7 frames in a section + the shared top bar as a component (built from screen 1)
    pal, items = compact(nav)
    navbox = next(it for it in nav if it['t'] == 'box' and it['name'] == 'nav.navbar')
    setup = (f'// setup\nconst PAL={json.dumps(pal, separators=(",", ":"))};\nconst D={json.dumps(items, separators=(",", ":"), ensure_ascii=False)};\n' + JS_LIB +
             'const fams=(await figma.listAvailableFontsAsync()).filter(f=>f.fontName.family==="Open Sans").map(f=>f.fontName.style);\n'
             f'const SCR={json.dumps([[s, h] for _, h, s in SCREENS])};\n'
             'const sec=figma.createSection();sec.name="Bayesian Method Optimization · wireframes";\n'
             'const frames=[];SCR.forEach(([s,h],i)=>{const f=figma.createFrame();sec.appendChild(f);f.name=(i+1)+" · "+s;f.resize(1920,h);'
             f'f.fills=[{{type:"SOLID",color:{{r:{json.load(open(os.path.join(OUT, SCREENS[0][0] + ".json")))["bg"][0]},g:{json.load(open(os.path.join(OUT, SCREENS[0][0] + ".json")))["bg"][1]},b:{json.load(open(os.path.join(OUT, SCREENS[0][0] + ".json")))["bg"][2]}}}}}];'
             'f.clipsContent=true;f.x=100+(i%4)*2120;f.y=100+Math.floor(i/4)*1620;frames.push(f.id)});\n'
             'sec.resizeWithoutConstraints(100+4*2120,100+2*1620);\n'
             f'const comp=figma.createComponent();comp.name="AAP top bar";comp.resize({navbox["w"]},{navbox["h"]});comp.fills=[];comp.x=0;comp.y=-400;\n'
             'comp.description="Top bar of the AAP Bayesian Method Optimization card. made by Akshay Agrawal, intern at DRL";\n'
             'const made=[];build(D,comp,0,0,made);\n'
             'return{fonts:fams,section:sec.id,frames,comp:comp.id,count:made.length};')
    open(os.path.join(OUT, 'call_setup.js'), 'w', encoding='utf-8').write(setup)
    sizes['setup'] = len(setup)
    print(json.dumps(sizes, indent=1), '\nnav box at', navbox['x'], navbox['y'])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    chrome = sys.argv[1]
    steps = sys.argv[2:] or ['extract', 'preview']
    for s in steps:
        {'extract': extract, 'preview': preview, 'gen': gen}[s](chrome)
