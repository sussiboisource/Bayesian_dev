"""Render a deck .md as a standalone, navigable HTML deck (light theme).
Each `## Slide N` becomes one slide; `Chart:` blocks are drawn with Chart.js from the table that follows them;
speaker notes collapse; `Layout:` lines are hidden behind a "design notes" toggle.

made by Akshay Agrawal, intern at DRL :)"""
import html
import json
import re
import sys

import markdown

SRC = sys.argv[1] if len(sys.argv) > 1 else 'decks/2026-11-01_Choosing_First_Runs/deck.md'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'decks/2026-11-01_Choosing_First_Runs/deck.html'
md = markdown.Markdown(extensions=['tables'])


def num(v):
    m = re.search(r'[-+−]?\d+(?:\.\d+)?', v.replace('−', '-'))
    return float(m.group().replace('−', '-')) if m else None


def parse_table(block):
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in block.strip().splitlines()
            if l.strip().startswith('|') and not re.match(r'^\|[\s\-|:]+\|$', l.strip())]
    return rows[0], rows[1:]


def chart_spec(desc, table):
    head, rows = parse_table(table)
    d = desc.lower()
    H = [h.lower() for h in head]
    nums = lambda v: [float(x.replace('−', '-')) for x in re.findall(r'[-+−]?\d+(?:\.\d+)?', v)]
    vcol = lambda v: '#0f7a6b' if 'better' in v.lower() or 'faster' in v.lower() else ('#c0392b' if 'worse' in v.lower() or 'slower' in v.lower() else '#9aa39e')
    if 'runs per input' in H:                                   # range / dot chart per source
        i = H.index('runs per input')
        keep = [r for r in rows if nums(r[i])]
        data = [[min(nums(r[i])[:2]), max(nums(r[i])[:2])] if len(nums(r[i])) > 1 else [0, nums(r[i])[0]] for r in keep]
        return dict(type='bar', labels=[r[0] for r in keep], horizontal=True, height=300,
                    series=[dict(label='Starting runs per input', data=data, colors=['#0f7a6b'] * len(data))])
    if any('95% ci' in h for h in H) or ('95% ci low' in H):    # CI bars coloured by verdict
        if '95% ci low' in H:
            lo, hi, vi = H.index('95% ci low'), H.index('95% ci high'), H.index('verdict')
            data = [[num(r[lo]), num(r[hi])] for r in rows]
            labels = [r[0] for r in rows]
        else:
            ci_i = next(i for i, h in enumerate(H) if '95% ci' in h)
            vi = H.index('verdict')
            data = [nums(r[ci_i])[1:3] for r in rows]
            labels = [' · '.join(r[:3]) for r in rows]
        return dict(type='bar', labels=labels, horizontal=True, height=max(300, 22 * len(rows)),
                    series=[dict(label=head[ci_i] if '95% ci low' not in H else '95% CI of the difference vs random',
                                 data=data, colors=[vcol(r[vi]) for r in rows])])
    if any(h.startswith('pass by run') for h in H):             # pass / true best over run checkpoints
        pi = next(i for i, h in enumerate(H) if h.startswith('pass by run'))
        ti = next(i for i, h in enumerate(H) if h.startswith('at true best'))
        xs = [re.findall(r'\d+', head[pi])[-1]] + head[pi + 1:ti]
        series = []
        for r in rows:
            lab = r[0].split(' (')[0] + ' · ' + r[1]
            series.append(dict(label=lab + ' · pass', data=[num(v) for v in r[pi:ti]]))
            series.append(dict(label=lab + ' · true best', data=[num(v) for v in r[ti:ti + len(xs)]], dash=True))
        return dict(type='line', labels=xs, series=series, horizontal=False)
    if head[0].lower().startswith('run'):                       # line chart: header = x values, rows = series
        xs = head[1:]
        series = [dict(label=r[0], data=[num(v) for v in r[1:]]) for r in rows]
        return dict(type='line', labels=xs, series=series, horizontal=False)
    if 'starting runs' in head[0].lower() and len(head) > 2:    # small multi-line chart
        return dict(type='line', labels=[r[0] for r in rows],
                    series=[dict(label=h, data=[num(r[i]) for r in rows]) for i, h in enumerate(head[1:], 1)], horizontal=False)
    numeric = [i for i in range(1, len(head)) if all(num(r[i]) is not None for r in rows if i < len(r))]
    if 'error bar' in d or 'difference vs random' in ' '.join(head).lower():
        numeric = numeric[:1]
    if 'dumbbell' in d:
        numeric = numeric[:2]
    series = [dict(label=head[i], data=[num(r[i]) for r in rows]) for i in numeric]
    return dict(type='bar', labels=[r[0] for r in rows], series=series, horizontal='horizontal' in d or 'dumbbell' in d or 'dot' in d)


def render_slide(n, body, charts):
    blocks = [b for b in re.split(r'\n\s*\n', body.strip()) if b.strip() and b.strip() != '---']
    notes, out, i = '', [], 0
    if n == 1:
        eyebrow, title, sub = blocks[0], blocks[1], blocks[2]
        i = 3
    else:
        eyebrow, title, sub = '', blocks[0], blocks[1]
        i = 2
    while i < len(blocks):
        b = blocks[i].strip()
        if b.startswith('**Speaker notes:**'):
            notes = ' '.join(x.strip() for x in blocks[i + 1:])
            break
        if b.startswith('Layout:'):
            out.append(f'<p class="design">{html.escape(b)}</p>')
        elif b.startswith('Chart:'):
            j = i + 1
            while j < len(blocks) and not blocks[j].lstrip().startswith('|'):
                j += 1
            if j < len(blocks):
                cid = f'c{len(charts)}'
                charts[cid] = chart_spec(b, blocks[j])
                out.append(f'<p class="design">{html.escape(b)}</p><div class="chart" style="height:{charts[cid].get("height", 320)}px"><canvas id="{cid}"></canvas></div>')
                out.append('<details class="data"><summary>Chart data</summary>' + md.reset().convert(blocks[j]) + '</details>')
                i = j
        elif b.startswith('Sources:'):
            out.append(f'<p class="sources">{html.escape(b)}</p>')
        elif re.match(r'^[^|\n]{2,80}?\s{3}\S', b) and '\n' not in b:   # "Heading   text" callout lines
            h, t = re.split(r'\s{3,}', b, maxsplit=1)
            out.append(f'<p class="callout"><b>{html.escape(h)}</b> {md.reset().convert(t)[3:-4]}</p>')
        else:
            out.append(md.reset().convert(b))
        i += 1
    notes_html = f'<details class="notes"><summary>Speaker notes</summary><p>{html.escape(notes)}</p></details>' if notes else ''
    eb = f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ''
    return (f'<section class="slide" id="s{n}" data-n="{n}">{eb}<div class="num">Slide {n}</div>'
            f'<h2>{html.escape(title)}</h2><p class="sub">{html.escape(sub)}</p><div class="content">{"".join(out)}</div>{notes_html}</section>')


src = open(SRC, encoding='utf-8').read()
if '## Appendix A' in src:
    src = src[src.index('## Appendix A'):src.index('## Appendix B')]
    src = src[src.index('\n# ') + 1:].rstrip().rstrip('-').rstrip() + '\n'
doc_title = src.splitlines()[0].lstrip('# ').strip()
intro, rest = src.split('\n## Slide 1\n', 1)
parts = re.split(r'(?m)^## Slide (\d+)\n', '## Slide 1\n' + rest)
charts, slides, toc = {}, [], []
for k in range(1, len(parts), 2):
    n, body = int(parts[k]), parts[k + 1]
    slides.append(render_slide(n, body, charts))
    t = re.split(r'\n\s*\n', body.strip())[1 if n == 1 else 0].strip()
    toc.append(f'<li><a href="#s{n}" data-n="{n}"><span>{n}</span>{html.escape(t)}</a></li>')
guide = md.reset().convert(intro.split('\n', 1)[1])

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bayesian Findings Deck</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
:root {{ --bg:#f5f6f3; --surface:#fff; --fg:#1d2421; --muted:#56605b; --line:#d9ddd9; --accent:#0f7a6b; --accent2:#b0651b; --soft:#eef3f1;
  --display:"Newsreader",Georgia,serif; --body:"IBM Plex Sans",system-ui,sans-serif; --mono:"IBM Plex Mono",ui-monospace,monospace; color-scheme:light; }}
* {{ box-sizing:border-box }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:15px/1.55 var(--body); }}
.app {{ display:grid; grid-template-columns:300px 1fr; min-height:100vh; }}
nav {{ position:sticky; top:0; height:100vh; overflow:auto; background:var(--surface); border-right:1px solid var(--line); padding:18px 12px; }}
nav h1 {{ font:600 17px/1.25 var(--display); margin:0 6px 12px; }}
nav ol {{ list-style:none; margin:0; padding:0; }}
nav a {{ display:flex; gap:8px; padding:6px 8px; border-radius:6px; color:var(--fg); text-decoration:none; font-size:13px; line-height:1.3; }}
nav a span {{ font:500 11px var(--mono); color:var(--muted); min-width:20px; padding-top:1px; }}
nav a:hover {{ background:var(--soft); }} nav a.on {{ background:var(--accent); color:#fff; }} nav a.on span {{ color:#d8efe9; }}
.tools {{ display:flex; gap:6px; flex-wrap:wrap; margin:0 6px 14px; }}
button {{ font:500 12px var(--body); border:1px solid var(--line); background:var(--surface); color:var(--fg); border-radius:6px; padding:5px 9px; cursor:pointer; }}
button:hover {{ border-color:var(--accent); }}
main {{ padding:28px max(16px,3vw) 80px; max-width:1180px; width:100%; }}
.slide {{ display:none; background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:28px 32px; margin-bottom:24px; }}
.slide.show {{ display:block; }} body.all .slide {{ display:block; }}
.eyebrow {{ font:500 12px var(--mono); letter-spacing:.06em; text-transform:uppercase; color:var(--muted); margin-bottom:6px; }}
.num {{ font:500 11px var(--mono); color:var(--accent2); }}
.slide h2 {{ font:600 clamp(22px,2.6vw,30px)/1.15 var(--display); margin:4px 0 6px; text-wrap:balance; }}
.sub {{ color:var(--muted); margin:0 0 18px; font-size:15px; }}
.content table {{ border-collapse:collapse; width:100%; font-size:13px; margin:8px 0 14px; display:block; overflow-x:auto; }}
.content th, .content td {{ text-align:left; padding:6px 9px; border-bottom:1px solid var(--line); vertical-align:top; }}
.content th {{ font:500 11px var(--mono); text-transform:uppercase; letter-spacing:.03em; color:var(--muted); background:var(--soft); }}
.content p {{ margin:6px 0; }}
.callout {{ border-left:3px solid var(--accent); background:var(--soft); padding:7px 12px; border-radius:0 6px 6px 0; }}
.design {{ display:none; font-size:12px; color:var(--muted); font-style:italic; border:1px dashed var(--line); padding:6px 10px; border-radius:6px; }}
body.design-on .design {{ display:block; }}
.chart {{ position:relative; height:320px; margin:10px 0 4px; }}
.sources {{ font:12px var(--mono); color:var(--muted); border-top:1px solid var(--line); padding-top:8px; margin-top:14px; }}
details {{ margin-top:10px; }} summary {{ cursor:pointer; font-weight:500; color:var(--accent); font-size:13px; }}
details.notes p {{ background:#fbf7f1; border:1px solid #efe2cf; padding:10px 12px; border-radius:6px; font-size:14px; }}
.pager {{ position:fixed; right:20px; bottom:18px; display:flex; gap:8px; align-items:center; background:var(--surface); border:1px solid var(--line); border-radius:8px; padding:6px 8px; box-shadow:0 2px 8px rgba(0,0,0,.06); }}
.pager span {{ font:12px var(--mono); color:var(--muted); min-width:56px; text-align:center; }}
.guide {{ font-size:13px; }}
@media (max-width:820px) {{ .app {{ grid-template-columns:1fr; }} nav {{ position:static; height:auto; max-height:40vh; }} .slide {{ padding:18px; }} }}
</style></head>
<body><div class="app">
<nav aria-label="Slides"><h1>{html.escape(doc_title)}</h1>
<div class="tools"><button id="all">Show all slides</button><button id="dn">Design notes</button><button id="gd">Generator guide</button></div>
<ol>{''.join(toc)}</ol></nav>
<main><section class="slide" id="guide"><div class="num">For the deck generator</div><h2>Instructions and source codes</h2><div class="content guide">{guide}</div></section>
{''.join(slides)}</main></div>
<div class="pager"><button id="prev" aria-label="Previous slide">←</button><span id="pos"></span><button id="next" aria-label="Next slide">→</button></div>
<script>
const CH = {json.dumps(charts)};
const COLORS = ['#0f7a6b', '#9aa39e', '#b0651b', '#3b6fb6', '#8a4f9e', '#c2410c', '#4d7c0f'];
const made = {{}};
function pick(label, i) {{
  const l = label.toLowerCase(), k = /hard|complex/.test(l) ? 2 : /medium/.test(l) ? 1 : 0;
  if (l.includes('black-box')) return ['#6b7570', '#9aa39e', '#c4cac6'][k];
  if (l.includes('retention')) return ['#0f7a6b', '#b0651b', '#3b6fb6'][k];
  return COLORS[i % 7];
}}
function draw(sec) {{
  sec.querySelectorAll('canvas').forEach(cv => {{
    if (made[cv.id] || !window.Chart) return;
    const s = CH[cv.id];
    made[cv.id] = new Chart(cv, {{ type: s.type, data: {{ labels: s.labels, datasets: s.series.map((d, i) => ({{
        label: d.label, data: d.data, borderColor: d.colors || pick(d.label, i), backgroundColor: d.colors || (pick(d.label, i) + (s.type === 'line' ? '' : 'cc')),
        borderDash: d.dash ? [6, 4] : [], spanGaps: true, tension: .25, pointRadius: 2 }})) }},
      options: {{ maintainAspectRatio: false, indexAxis: s.horizontal ? 'y' : 'x', plugins: {{ legend: {{ position: 'bottom' }} }},
        scales: {{ x: {{ grid: {{ color: '#eceeec' }} }}, y: {{ grid: {{ color: '#eceeec' }} }} }} }} }});
  }});
}}
const slides = [...document.querySelectorAll('main .slide')];
let cur = 1;
function go(i) {{
  cur = Math.max(0, Math.min(slides.length - 1, i));
  slides.forEach((s, k) => s.classList.toggle('show', k === cur));
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', +a.dataset.n === +slides[cur].dataset.n));
  document.getElementById('pos').textContent = slides[cur].dataset.n ? cur + ' / ' + (slides.length - 1) : 'guide';
  draw(slides[cur]);
  try {{ history.replaceState(null, '', '#' + slides[cur].id); }} catch (e) {{}}
  if (!document.body.classList.contains('all')) window.scrollTo(0, 0);
}}
document.querySelectorAll('nav a').forEach(a => a.addEventListener('click', e => {{
  e.preventDefault(); const t = document.getElementById(a.getAttribute('href').slice(1));
  if (document.body.classList.contains('all')) {{ t.scrollIntoView({{ behavior: 'smooth' }}); draw(t); }} else go(slides.indexOf(t)); }}));
document.getElementById('prev').onclick = () => go(cur - 1);
document.getElementById('next').onclick = () => go(cur + 1);
document.getElementById('all').onclick = e => {{ const on = document.body.classList.toggle('all');
  e.target.textContent = on ? 'One slide at a time' : 'Show all slides'; if (on) slides.forEach(draw); }};
document.getElementById('dn').onclick = () => document.body.classList.toggle('design-on');
document.getElementById('gd').onclick = () => go(0);
document.addEventListener('keydown', e => {{ if (e.key === 'ArrowRight' || e.key === 'PageDown') go(cur + 1);
  if (e.key === 'ArrowLeft' || e.key === 'PageUp') go(cur - 1); }});
window.addEventListener('hashchange', () => {{ const i = slides.findIndex(s => '#' + s.id === location.hash); if (i >= 0 && i !== cur) go(i); }});
const start = slides.findIndex(s => '#' + s.id === location.hash);
go(start >= 0 ? start : 1);
</script></body></html>'''
open(OUT, 'w', encoding='utf-8').write(page)
print('wrote', OUT, len(slides), 'slides,', len(charts), 'charts')
