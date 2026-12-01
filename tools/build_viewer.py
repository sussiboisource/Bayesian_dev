"""One offline viewer for the wireframes: a 'Click-through' prototype and an 'All screens' gallery.

The click-through places real HTML controls exactly over the screen images, using the measurements from
tools/figma/extract.js: every button works, fields take real typing, dropdowns open, the two column pickers swap the
chart, and the sidebar unlocks one step at a time. Frontend only; nothing is saved or sent.
Called from tools/build_aap_screens.py. made by Akshay Agrawal, intern at DRL :)
"""
import base64
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figma'))
import build_figma   # noqa: E402  (measure_page)

ALTS = {'04-starting-design--earlier': (3, 'earlier', '4b · Starting Design (earlier results)'),   # variant with its own layout and controls
        '04-starting-design--help': (3, 'help', '4 · Starting Design · Help (LHS vs FFF)'),
        '04-starting-design--earlier-help': (3, 'earlierhelp', None)}   # Help panel open; None = click-through only, not in the gallery
GALLERY_EXTRA = {   # other states, shown in the gallery after screen index (−1 = first); playable in figma-preview.html
    '00-experiments': (-1, '0 · Experiments (the list a scientist comes back to)'),
    '05-results--waiting': (3, '5 · Results, round 0 (waiting for the lab)'),
    '05-results--check': (4, '5c · Results (runs that need a decision)'),
    '05-results--round1-waiting': (5, '5 · Results, round 1 (waiting for the lab)'),
    '05-results--round1': (5, '5 · Results, round 1 (uploaded)'),
    '07-narrow-finish--not-met': (6, '7b · Finish (budget used, target not met)')}
STEPS = ['Product Details', 'Inputs & Outputs', 'Safe Limits', 'Starting Design', 'Results', 'Model & Next Runs', 'Narrow & Finish']
COLUMNS = ['C18', 'Phenyl-hexyl', 'Polar-embedded']
OPTIONS = {   # dropdown options by field label (options from the live AAP flow where known)
    'Vertical': ['API', 'Formulation'], 'Product': ['Product A', 'Product B', 'Product C'],
    'Stage': ['Screening', 'Optimization', 'Method Verification', 'Method Validation'],
    'Market': ['India', 'United States', 'Europe', 'Japan'], 'Test Name': ['Assay', 'Related Substances', 'Dissolution'],
    'Instrumentation': ['HPLC', 'UPLC', 'GC'], 'CPA': ['Critical pair resolution', 'Run time', 'Tailing factor', 'Back pressure', 'Plate count'],
    'Goal': ['Maximize', 'Minimize', 'Target', 'Must-pass'], 'Input': ['pH', 'Column temperature', 'Gradient time', 'Column'],
    'Condition': ['is above', 'is below', 'is', 'is not'], 'Value': COLUMNS, 'Column': COLUMNS,
    'Start from Earlier Runs': ['No', 'Yes'], 'No. of Starting Runs': ['1', '2', '3', '4', '5'], 'Runs per Round': ['1', '2', '3'],
    'Reason': ['Column limit', 'Instrument limit', 'Chemistry', 'Other'], 'Focus': ['Balanced', 'Best only', 'Explore'],
    'Starting Design': [{'v': 'Fast Flexible Filling', 'tag': 'recommended'},
                        {'v': 'Latin hypercube', 'dis': 'Not available: Column is categorical and 2 combinations are blocked'}]}


def hotspots(items):
    txt = [t for t in items if t['t'] == 'txt' and not t['nav']]
    joined = lambda t: ''.join(r['s'] for r in t['runs'])
    r4 = lambda it: [round(it['x'], 1), round(it['y'], 1), round(it['w'], 1), round(it['h'], 1)]
    hs = {'b': [], 'st': [], 'in': [], 'dd': []}
    for it in items:
        if it['t'] != 'box' or it['nav']:
            continue
        if it['name'].startswith('btn:') and it['x'] >= 320:
            hs['b'].append([it['name'][4:]] + r4(it))
        elif it['name'] == 'input.form-control':
            fb = next((b for b in items if b['t'] == 'box' and b['p'] == it['id'] and b['name'] == 'file-button'), None)
            t = next((t for t in txt if t['p'] == it['id']), None)
            if fb:
                hs['in'].append({'r': r4(it), 'file': round(fb['w'], 1)})
            else:
                ph = bool(t) and t['runs'][0]['c'][3] < 1          # grey = placeholder
                v = joined(t) if t else ''
                hs['in'].append({'r': r4(it), 'v': '' if ph else v, 'ph': v if ph else ''})
        elif it['name'] == 'div.pe-4':
            t = next((t for t in txt if t['p'] == it['id']), None)
            lab = next((l for l in txt if abs(l['x'] - it['x']) < 2 and 0 <= it['y'] - (l['y'] + l['L']) <= 14), None)
            hs['dd'].append({'r': r4(it), 'v': joined(t) if t else '', 'l': joined(lab).replace('*', '').strip() if lab else ''})
    for t in txt:
        if t['x'] < 320 and joined(t) in STEPS:
            hs['st'].append([STEPS.index(joined(t)), 8, round(t['y'] - 7.5, 1), 304, 34])
    return hs


def b64(path):
    return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()


def write(out, screens, variants, chrome, signature=''):
    if not chrome:
        print('viewer: no chrome given, skipped')
        return
    imgs, data = {}, []
    for i, (name, h) in enumerate(screens):
        imgs[name] = b64(os.path.join(out, name + '.png'))
        meas = build_figma.measure_page(chrome, os.path.join(out, '_src', name + '.html'), h)
        data.append({'name': name, 'step': STEPS[i], 'H': h, 'hs': hotspots(meas['items'])})
    for name, h in variants:
        imgs[name] = b64(os.path.join(out, name + '.png'))
        if name in ALTS:
            base, key, _ = ALTS[name]
            meas = build_figma.measure_page(chrome, os.path.join(out, '_src', name + '.html'), h)
            data[base].setdefault('alt', {})[key] = {'name': name, 'H': h, 'hs': hotspots(meas['items'])}
    extra = lambda i: [f'<section><h2>{t}</h2><img data-k="{n}" alt="{t}"></section>' for n, (b, t) in GALLERY_EXTRA.items() if b == i and n in imgs]
    sections = extra(-1)
    for i, d in enumerate(data):
        sections.append(f'<section id="s{i + 1}"><h2>{i + 1}. {d["step"]}</h2><img data-k="{d["name"]}" alt="{d["step"]} screen"></section>')
        for name, (base, key, title) in ALTS.items():
            if base == i and name in imgs and title:
                sections.append(f'<section><h2>{title}</h2><img data-k="{name}" alt="{title}"></section>')
        sections += extra(i)
    gallery = ''.join(sections)
    font = ''.join(re.findall(r'@font-face\{font-family:Open Sans;[^}]*\}', open(os.path.join(os.path.dirname(out), 'reference', 'aap-ui', 'product_details.original.html'), encoding='utf-8').read()))
    html = (TEMPLATE.replace('/*DATA*/', 'const IMG=' + json.dumps(imgs) + ';const SCR=' + json.dumps(data) + ';const OPTIONS=' + json.dumps(OPTIONS) + ';')
            .replace('<!--GALLERY-->', gallery).replace('<!--SIG-->', signature).replace('/*FONT*/', font)
            .replace('<!--LINKS-->', ''.join(f'<a href="#s{i + 1}">{i + 1} · {s}</a>' for i, s in enumerate(STEPS))))
    open(os.path.join(out, 'wireframes.html'), 'w', encoding='utf-8').write(html)
    print(f'wrote wireframes.html: {len(data)} screens, {len(variants)} column variants, '
          f'{sum(len(d["hs"]["b"]) for d in data)} buttons, {sum(len(d["hs"]["in"]) for d in data)} fields, {sum(len(d["hs"]["dd"]) for d in data)} dropdowns')


TEMPLATE = r'''<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Bayesian Card Wireframes</title>
<style>
/*FONT*/
:root{--s:1}
body{margin:0;background:#e9ecef;font:14px "Segoe UI",Arial,sans-serif;color:#212529}
nav{position:sticky;top:0;z-index:30;display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:10px 16px;background:#fff;border-bottom:1px solid #ccc}
nav b{margin-right:10px}nav button,nav a{padding:5px 12px;border-radius:4px;border:0;background:#f1f3f5;color:#212529;text-decoration:none;font:inherit;cursor:pointer}
nav .on{background:#0d6efd;color:#fff}nav .sep{width:1px;height:22px;background:#ccc;margin:0 6px}#links{display:none;gap:6px;flex-wrap:wrap}
.gal #links{display:flex}.gal #proto,.proto #gallery{display:none}#hint{color:#6c757d;font-size:12.5px;margin-left:auto}.gal #hint{display:none}
section{max-width:1920px;margin:16px auto;padding:0 16px;scroll-margin-top:60px}h2{font-size:16px;margin:0 0 8px}
section img,.stage img{width:100%;display:block}section img{box-shadow:0 1px 4px rgba(0,0,0,.25)}
#proto{max-width:1920px;margin:16px auto;padding:0 16px}.stage{position:relative;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.25);background:#fff}
.a-left{animation:inL .35s ease-in-out}.a-right{animation:inR .35s ease-in-out}.a-fade{animation:fade .25s ease-out}
@keyframes inL{from{transform:translateX(8%);opacity:0}to{transform:none;opacity:1}}@keyframes inR{from{transform:translateX(-8%);opacity:0}to{transform:none;opacity:1}}
@keyframes fade{from{opacity:.2}to{opacity:1}}
.hot{position:absolute;cursor:pointer;border-radius:999px;transition:background .15s}.hot:hover{background:rgba(255,255,255,.16);box-shadow:0 0 0 2px rgba(76,72,247,.25)}
.hot.step{border-radius:999px}.hot.step:hover{background:rgba(255,255,255,.12)}.hot.lock{cursor:not-allowed}.hot.lock:hover{background:none;box-shadow:none}
.fld{position:absolute;box-sizing:border-box;border:0;outline:0;margin:0;background:#fff;font-family:"Open Sans",sans-serif;color:#212529;border-radius:5px}
input.fld{font-size:calc(13px*var(--s));padding:0 0 0 calc(12px*var(--s))}input.fld::placeholder{color:rgba(33,37,41,.75)}
input.fld:focus{box-shadow:0 0 0 calc(1px*var(--s)) #bfbef5,0 0 0 calc(4px*var(--s)) #bfbef5}
.dd{font-size:calc(14.4px*var(--s));padding-left:calc(12.8px*var(--s));display:flex;align-items:center;cursor:pointer;white-space:nowrap;overflow:hidden}
.file{font-size:calc(13px*var(--s));padding-left:calc(12px*var(--s));display:flex;align-items:center;cursor:pointer;white-space:nowrap}
.list{position:absolute;z-index:10;background:#fff;border:1px solid #dee2e6;border-radius:6px;box-shadow:0 6px 18px rgba(0,0,0,.12);padding:calc(4px*var(--s));
  font-family:"Open Sans",sans-serif;font-size:calc(14.4px*var(--s));box-sizing:border-box}
.opt{padding:calc(6px*var(--s)) calc(8px*var(--s));border-radius:4px;cursor:pointer}.opt:hover{background:#f1f0ff}
.opt.sel{background:#ece9ff;color:#4c48f7;font-weight:700}.opt.dis{color:#adb5bd;cursor:not-allowed;background:none}
.opt small{display:block;color:#6c757d;font-size:.76em;font-weight:400}.tag{float:right;color:#30ab30;font-size:.76em;font-weight:700;margin:.2em 0 0 1em}
.toast{position:fixed;left:50%;top:70px;transform:translateX(-50%);z-index:50;width:460px;min-height:64px;background:#fff;border-radius:12px;
  box-shadow:0 8px 28px rgba(0,0,0,.18);display:flex;align-items:center;gap:12px;padding:10px 16px;box-sizing:border-box;font-family:"Open Sans",sans-serif;animation:fade .2s}
.toast i{flex:none;width:28px;height:28px;border-radius:14px;background:rgba(48,171,48,.15);color:#30ab30;font:700 15px/28px "Open Sans";text-align:center;font-style:normal}
.toast.warn i{background:#fff4d6;color:#8a6200}.toast b{display:block;font-size:13.6px}.toast span{font-size:12px;color:#6c757d}
.dim{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;animation:fade .2s}
.card{width:540px;background:#fff;border-radius:16px;box-shadow:0 8px 28px rgba(0,0,0,.18);padding:24px 28px 28px;font-family:"Open Sans",sans-serif}
.card h3{margin:0 0 12px;font-size:19.2px}.card p{margin:0 0 24px;font-size:13px;color:#495057;line-height:1.5}.card .row{display:flex;justify-content:flex-end;gap:16px}
.pill{min-width:150px;height:35px;border-radius:18px;font:500 13.6px "Open Sans";cursor:pointer;border:1px solid #4c48f7;background:#fff;color:#4c48f7}
.pill.go{border-color:rgba(255,255,255,.3);color:#fff;background:linear-gradient(135deg,#6900efbf,#4c48f7bf);box-shadow:0 4px 16px #4c48f740}
.track{height:8px;border-radius:4px;background:#e9ecef;overflow:hidden;margin-top:8px}.track div{height:100%;width:0;background:linear-gradient(90deg,#6900ef,#4c48f7);animation:fill 1.4s ease-in-out forwards}
@keyframes fill{to{width:100%}}
</style></head><body class=proto><!--SIG-->
<nav><b>Bayesian Method Optimization · wireframes</b><button id=tProto class=on>Click-through</button><button id=tGal>All screens</button>
<span class=sep></span><span id=links><!--LINKS--></span><span id=hint>Steps unlock one at a time · fields take real typing · nothing is saved</span></nav>
<div id=proto><div class=stage id=stage></div></div><div id=gallery><!--GALLERY--></div>
<script>
/*DATA*/
const STEPS=SCR.map(s=>s.step),stage=document.getElementById('stage');
let cur=0,maxStep=0,col={2:'C18',5:'Phenyl-hexyl'},alt={},prevAlt={};const vals={};   // typed/picked values survive moving between screens
const VARIANT={2:{'C18':'03-safe-limits','Phenyl-hexyl':'03-safe-limits--phenyl-hexyl','Polar-embedded':'03-safe-limits--polar-embedded'},
  5:{'Phenyl-hexyl':'06-model-next-runs','C18':'06-model-next-runs--c18','Polar-embedded':'06-model-next-runs--polar-embedded'}};
const view=i=>alt[i]&&SCR[i].alt?SCR[i].alt[alt[i]]:SCR[i];   // the import-results branch replaces step 4 with its own screen
const imgKey=i=>alt[i]?view(i).name:VARIANT[i]?VARIANT[i][col[i]]:SCR[i].name;
const FILES={3:['earlier_runs_2026-10.xlsx','· 4 runs read'],4:['results_round0.xlsx','· uploaded']};
const pct=(r,H)=>`left:${r[0]/19.2}%;top:${r[1]/H*100}%;width:${r[2]/19.2}%;height:${r[3]/H*100}%`;
const el=(tag,cls,style,parent)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(style)e.style.cssText=style;(parent||stage).appendChild(e);return e};
const scale=()=>document.documentElement.style.setProperty('--s',stage.clientWidth/1920);addEventListener('resize',scale);
function toast(t,s,warn){document.querySelectorAll('.toast').forEach(x=>x.remove());const d=el('div','toast'+(warn?' warn':''),'',document.body);
  d.innerHTML=`<i>${warn?'!':'✓'}</i><div><b>${t}</b><span>${s}</span></div>`;setTimeout(()=>d.remove(),1800)}
function dialog(t,p,goLabel,go){const d=el('div','dim','',document.body);d.innerHTML=`<div class=card><h3>${t}</h3><p>${p}</p><div class=row><button class=pill>Close</button><button class="pill go">${goLabel}</button></div></div>`;
  const [c,g]=d.querySelectorAll('button');c.onclick=()=>d.remove();g.onclick=()=>{d.remove();go()};d.onclick=e=>{if(e.target===d)d.remove()}}
function loading(){const d=el('div','dim','',document.body);d.innerHTML='<div class=card style="width:500px"><h3>Training the model…</h3><p style="margin:0">Fitting a Gaussian-process model to 5 runs (4 inputs, 4 outputs)</p><div class=track><div></div></div></div>';
  setTimeout(()=>{d.remove();go(5,'fade')},1500)}
const ACT={'Back':i=>go(i-1,'right'),'Proceed':i=>go(i+1,'left'),
  'Export Excel':()=>toast('Downloaded inputs_outputs.xlsx','3 inputs and 4 outputs, ready to fill in Excel'),
  'Upload Excel':()=>toast('Uploaded inputs_outputs.xlsx','3 continuous inputs, 1 categorical, 4 outputs read'),
  'Add Rule':()=>toast('Rule 3 added','Pick an input, a condition and a value'),
  'Download Excel':i=>i===3&&alt[3]?toast('Downloaded top_up_runs.xlsx','2 usable earlier runs + 3 top-up runs'):i===3?toast('Downloaded starting_runs.xlsx','5 starting runs, Fast Flexible Filling'):toast('Downloaded next_runs_round1.xlsx','3 suggested runs for round 1'),
  'Send to Empower':i=>i===3&&alt[3]?dialog('Send 3 top-up runs to Empower?','The 2 usable earlier runs are already in the model; only the 3 top-up runs in the gaps need to be run. This prototype then continues with the new-experiment example.','Send & continue',()=>go(4,'left'))
    :i===3?dialog('Send 5 starting runs to Empower?','A sequence with the 5 starting runs (pH, column temperature, gradient time, column) is created in Empower. Run it, then upload the export on the Results step.','Send & continue',()=>go(4,'left'))
    :dialog('Send 3 suggested runs to Empower?','Round 1 sequence: Exp 6 and 7 (best guesses) and Exp 8 (explore). In the real tool you upload these results on Results and the loop repeats; this prototype jumps ahead to the final round.','Send & continue',()=>go(6,'left')),
  'Train Model':()=>loading(),
  'Help':i=>{prevAlt[i]=alt[i];alt[i]=alt[i]==='earlier'?'earlierhelp':'help';render('fade')},'Close':i=>{alt[i]=prevAlt[i];render('fade')},
  'Add My Own Run':()=>toast('Exp 9 added','Type your own settings; they are checked against the limits'),
  'Download Report':()=>toast('Downloaded method_report.pdf','Best method, narrowed ranges and confirmation runs'),
  'Hand off to MODR':()=>toast('Handed off to MODR','Narrowed ranges sent as the starting space for MODR'),
  'Finish':()=>dialog('Method optimisation complete','Best method: pH 3.6, 33 °C, 22 min gradient, Phenyl-hexyl. Resolution 2.4 in 16.8 min, confirmed in 3 replicate runs.','Start new method',()=>{maxStep=0;go(0,'fade')})};
function closeLists(){stage.querySelectorAll('.list').forEach(x=>x.remove())}
function openList(i,d,box,H,key){closeLists();const opts=(OPTIONS[d.l]||[box.textContent]).map(o=>typeof o==='string'?{v:o}:o);
  const L=el('div','list',`left:${d.r[0]/19.2}%;top:${(d.r[1]+d.r[3]+4)/H*100}%;width:${d.r[2]/19.2}%`);
  for(const o of opts){const r=el('div','opt'+(o.v===box.textContent?' sel':'')+(o.dis?' dis':''),'',L);
    r.innerHTML=(o.tag?`<span class=tag>${o.tag}</span>`:'')+o.v+(o.dis?`<small>${o.dis}</small>`:'');
    r.onclick=e=>{e.stopPropagation();if(o.dis)return;box.textContent=o.v;vals[key]=o.v;closeLists();
      if(d.l==='No. of Starting Runs'&&o.v!=='5')toast('Starting design set to '+o.v+(o.v==='1'?' run':' runs'),'The run list and map are regenerated with this number; this prototype keeps the 5-run example');
      if(d.l==='Column'&&VARIANT[i]&&col[i]!==o.v){col[i]=o.v;render('fade')}
      if(d.l==='Start from Earlier Runs'&&SCR[i].alt){const a=o.v==='Yes'?'earlier':undefined;if(a!==alt[i]){alt[i]=a;render('fade')}}}}}
function render(anim){const i=cur,S=view(i),H=S.H,tag=alt[i]?'b':'';stage.innerHTML='';const img=el('img');img.src=IMG[imgKey(i)];img.alt=S.step+' screen';
  stage.className='stage'+(anim?' a-'+anim:'');scale();
  const help=/help$/.test(alt[i]||'');   // Help panel open: only its Close button works
  for(const [lab,...r] of S.hs.b){const a=ACT[lab];if(!a||(lab==='Back'&&i===0)||help!==(lab==='Close'))continue;const h=el('div','hot',pct(r,H));h.title=lab;h.onclick=()=>a(i)}
  if(help)return;
  for(const [k,...r] of S.hs.st){if(k===i)continue;const lock=k>maxStep;const h=el('div','hot step'+(lock?' lock':''),pct(r,H));
    h.title=lock?'Locked until the steps before it are done':STEPS[k];
    h.onclick=()=>lock?toast('Finish “'+STEPS[i]+'” first','Steps unlock one at a time, in order',true):go(k,'fade')}
  S.hs.in.forEach((f,n)=>{const r=f.r,inset=[r[0]+1,r[1]+1,r[2]-2,r[3]-2],key=i+tag+':in'+n,file=FILES[i]||['file.xlsx','· uploaded'];
    if(f.file){const fl=el('div','fld file',pct([r[0]+2+f.file,r[1]+1,r[2]-3-f.file,r[3]-2],H));fl.textContent='No file chosen';
      const done=()=>{fl.style.color='#212529';fl.innerHTML=file[0]+' <b style="color:#30ab30;margin-left:6px">'+file[1]+'</b>'};if(vals[key])done();
      el('div','hot',pct(r,H)+';border-radius:6px').onclick=()=>{fl.style.color='#6c757d';fl.textContent='Uploading '+file[0]+'…';
        setTimeout(()=>{vals[key]=1;done()},900)};return}
    const inp=el('input','fld',pct(inset,H));inp.value=vals[key]??f.v;inp.placeholder=f.ph;inp.oninput=()=>{vals[key]=inp.value}});
  S.hs.dd.forEach((d,n)=>{const r=d.r,key=i+tag+':dd'+n,picker=d.l==='Column'&&VARIANT[i];const box=el('div','fld dd',pct([r[0]+1,r[1]+1,r[2]-36,r[3]-2],H));
    box.textContent=picker?col[i]:d.l==='Start from Earlier Runs'?(alt[i]?'Yes':'No'):(vals[key]??d.v);
    const hit=el('div','hot',pct(r,H)+';border-radius:6px;background:none;box-shadow:none');hit.onclick=e=>{e.stopPropagation();
      stage.querySelector('.list')?closeLists():openList(i,d,box,H,key)}});
}
function go(k,anim){if(k<0||k>=SCR.length)return;cur=k;maxStep=Math.max(maxStep,k);closeLists();render(anim);scrollTo({top:0})}
addEventListener('click',closeLists);
// gallery mode
document.querySelectorAll('#gallery img').forEach(im=>im.src=IMG[im.dataset.k]);
const secs=[...document.querySelectorAll('section')],links=[...document.querySelectorAll('#links a')];
const curSec=()=>{let k=0;secs.forEach((e,i)=>{if(e.getBoundingClientRect().top<120)k=i});return k};
addEventListener('scroll',()=>{if(document.body.className==='gal'){const k=curSec();links.forEach((e,i)=>e.classList.toggle('on',i===k))}});
addEventListener('keydown',e=>{if(document.body.className!=='gal')return;const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();
  secs[Math.max(0,Math.min(secs.length-1,curSec()+d))].scrollIntoView()});
const mode=m=>{document.body.className=m;tProto.classList.toggle('on',m==='proto');tGal.classList.toggle('on',m==='gal');if(m==='proto')scale()};
tProto.onclick=()=>mode('proto');tGal.onclick=()=>mode('gal');
render();
</script></body></html>'''
