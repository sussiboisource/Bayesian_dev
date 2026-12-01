"""Build replay-results/report.html from the replay result files.   Run: python -I backend/report.py

made by Akshay Agrawal, intern at DRL
"""

import html
import json
import os
import re
from math import comb

import numpy as np
from scipy.stats import wilcoxon

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "replay-results")
SIGNATURE = "<!-- made by Akshay Agrawal, intern at DRL -->"


def read(name):
    """-> (runs list with None = not found, budget, pool size, good count) or None if missing."""
    path = os.path.join(RES, name + ".txt")
    if not os.path.exists(path):
        return None
    text = open(path, encoding="utf-8").read()
    runs = [None if v == "None" else int(v) for v in re.findall(r"^repeat \d+/\d+: first good run at (\w+)", text, re.M)]
    if not runs and (m := re.search(r"^v1 per repeat: \[(.*)\]", text, re.M)):  # older result format
        runs = [None if v.strip() == "None" else int(v) for v in m.group(1).split(",")]
    head = re.search(r"(\d+) real runs, (\d+) good; budget (\d+)", text)
    if not runs or not head:
        return None
    pool, good, budget = map(int, head.groups())
    return runs, budget, pool, good


def curve(runs, budget):
    return [100 * np.mean([r is not None and r <= k for r in runs]) for k in range(1, budget + 1)]


def random_curve(pool, good, budget):  # chance a random order has a good run within k picks
    return [100 * (1 - comb(pool - good, k) / comb(pool, k)) for k in range(1, budget + 1)]


def stats(runs, budget):
    solved = [r for r in runs if r is not None]
    return {
        "median": float(np.median([r if r is not None else budget + 1 for r in runs])),
        "w8": 100 * np.mean([r is not None and r <= 8 for r in runs]),
        "w12": 100 * np.mean([r is not None and r <= 12 for r in runs]),
        "wb": 100 * len(solved) / len(runs),
        "n": len(runs),
    }


def random_stats(pool, good, budget):
    c = random_curve(pool, good, max(budget, 12))
    med = next(k + 1 for k, v in enumerate(c) if v >= 50)
    return {"median": float(med), "w8": c[7], "w12": c[11], "wb": c[budget - 1], "n": None}


def chart(cid, title, series, budget, note):
    """Step chart: % of repeats that reached a good run within k runs. series: [(label, color, values)]."""
    w, h, l, r, t, b = 640, 300, 44, 16, 12, 36
    x = lambda k: l + (k - 1) / (budget - 1) * (w - l - r)  # noqa: E731
    y = lambda v: t + (100 - v) / 100 * (h - t - b)  # noqa: E731
    grid = "".join(f'<line x1="{l}" x2="{w - r}" y1="{y(v)}" y2="{y(v)}" class="grid"/><text x="{l - 6}" y="{y(v) + 4}" class="tick" text-anchor="end">{v}%</text>' for v in (0, 25, 50, 75, 100))
    xt = "".join(f'<text x="{x(k)}" y="{h - b + 16}" class="tick" text-anchor="middle">{k}</text>' for k in range(1, budget + 1) if k in (1, 5, 8, 12, 16, 20, 25, 30) and k <= budget)
    paths = ""
    for label, color, vals in series:
        d = f"M{x(1)},{y(vals[0])}" + "".join(f"H{x(k + 1)}V{y(vals[k])}" for k in range(1, len(vals)))
        dash = ' stroke-dasharray="5 4"' if label.startswith("Random picking") else ""
        paths += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2"{dash}/>'
    legend = "".join(f'<span class="key"><i style="background:{c}"></i>{html.escape(lb)}</span>' for lb, c, _ in series)
    data = json.dumps({"budget": budget, "series": [[lb, c, [round(v) for v in vals]] for lb, c, vals in series]})
    return f"""
<figure class="chart" id="{cid}" data-chart='{html.escape(data)}'>
  <figcaption><b>{html.escape(title)}</b><span>{html.escape(note)}</span></figcaption>
  <div class="legend">{legend}</div>
  <div class="plot"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}">
    {grid}{xt}<text x="{(l + w - r) / 2}" y="{h - 4}" class="tick" text-anchor="middle">runs used (starting runs included)</text>
    {paths}<line class="cross" y1="{t}" y2="{h - b}" x1="-10" x2="-10"/>
    <rect x="{l}" y="{t}" width="{w - l - r}" height="{h - t - b}" fill="transparent" class="hit" data-l="{l}" data-w="{w - l - r}"/>
  </svg><div class="tip" hidden></div></div>
</figure>"""


def table(rows, budget):
    head = f"<tr><th>Method</th><th>Median runs to a good run</th><th>Within 8</th><th>Within 12</th><th>Within {budget}</th><th>Repeats</th></tr>"
    body = "".join(
        f"<tr><td>{html.escape(lb)}</td><td>{s['median']:.0f}</td><td>{s['w8']:.0f}%</td><td>{s['w12']:.0f}%</td>"
        f"<td>{s['wb']:.0f}%</td><td>{s['n'] or 'exact'}</td></tr>" for lb, s in rows)
    return f'<table class="data">{head}{body}</table>'


COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#6250d6"]  # validated categorical slots 1-3 + 7
GRAY = "#8a8985"


def dataset_section(ds, title, intro, kinds):
    series, rows, budget, base = [], [], None, None
    for k, (kind, label) in enumerate(kinds):
        got = read(f"{ds}_{kind}")
        if got is None:
            continue
        runs, budget, pool, good = got
        base = (pool, good)
        series.append((label, COLORS[k], curve(runs, budget)))
        rows.append((label, stats(runs, budget)))
    if not series:
        return f"<section><h2>{html.escape(title)}</h2><p class='muted'>Still running.</p></section>"
    pool, good = base
    series.append(("Random picking (no model)", GRAY, random_curve(pool, good, budget)))
    rows.append(("Random picking (no model)", random_stats(pool, good, budget)))
    return f"""<section><h2>{html.escape(title)}</h2><p>{intro}</p>
{chart(ds, "Share of repeats that reached a good run", series, budget, f"{pool} real runs, {good} good · higher and further left is better")}
{table(rows, budget)}</section>"""


def variants_section():
    names = [("fff_f50", "Old default: qLogEI, one model per output, must-pass filter at 50 %"), ("fff_nei", "qLogNEI (built for noisy results)"),
             ("fff_ucb", "qUCB, beta 1 (explores more)"), ("fff_nofilter", "Must-pass filter off (NEW DEFAULT)"), ("fff_f20", "Must-pass filter at 20 %"),
             ("fff_single", "One model on the combined score (no filter)")]
    got = {k: read(f"dixon_{k}") for k, _ in names}
    if got["fff_f50"] is None:
        return ""
    base, budget = got["fff_f50"][0], got["fff_f50"][1]
    rows = ""
    for k, label in names:
        if got[k] is None:
            rows += f"<tr><td>{html.escape(label)}</td><td colspan='4' class='muted'>still running</td></tr>"
            continue
        runs = got[k][0]
        ref = got["fff_nofilter"][0] if k == "fff_single" and got["fff_nofilter"] else base
        a = np.array([r if r is not None else budget + 1 for r in runs])
        b = np.array([r if r is not None else budget + 1 for r in ref])
        diff = float(np.mean(a - b))
        p = wilcoxon(a, b).pvalue if k != "fff_f50" and np.any(a != b) else None
        s = stats(runs, budget)
        vs = "–" if k == "fff_f50" else f"{diff:+.1f} runs, " + (f"p = {p:.2f}" if p >= 0.001 else "p < 0.001") if p is not None else "identical"
        rows += f"<tr><td>{html.escape(label)}</td><td>{s['median']:.0f}</td><td>{s['w8']:.0f}%</td><td>{s['w12']:.0f}%</td><td>{vs}</td></tr>"
    return f"""<section><h2>Model tweaks, tested on real data</h2>
<p>Same 30 FFF starts on the Dixon data for every tweak, so each repeat is compared with itself.
"vs old default" = average extra runs (negative = faster) and the paired Wilcoxon p-value; p below 0.05 would be a real difference.
The single-model row is compared with "filter off", since it cannot use the filter.</p>
<table class="data"><tr><th>Tweak</th><th>Median runs</th><th>Within 8</th><th>Within 12</th><th>vs old default</th></tr>{rows}</table>
{VARIANT_VERDICT}</section>"""


def batch_section():
    one, three = read("dixon_fff"), read("dixon_fff_b3")
    if one is None or three is None:
        return ""
    budget = one[1]
    # same metric for both: runs used by the end of the round that found a good run; rounds = lab visits
    r1 = [None if r is None else max(r, 5) for r in one[0]]
    r3 = three[0]
    rounds = lambda r, b: None if r is None else 1 + -(-(r - 5) // b)  # noqa: E731
    rows = ""
    for label, runs, b in [("1 run per round", r1, 1), ("3 runs per round", r3, 3)]:
        rr = [rounds(r, b) for r in runs]
        med_runs = np.median([r if r is not None else budget + 1 for r in runs])
        med_rounds = np.median([r if r is not None else 99 for r in rr])
        rows += (f"<tr><td>{label}</td><td>{med_runs:.0f}</td><td>{med_rounds:.0f}</td>"
                 f"<td>{100 * np.mean([r is not None and r <= 12 for r in runs]):.0f}%</td><td>{100 * np.mean([r is not None for r in runs]):.0f}%</td></tr>")
    return f"""<section><h2>One run per round, or a batch of 3?</h2>
<p>Open question C3: labs queue runs overnight, but one run at a time lets the model learn after each run.
Same 30 FFF starts on the Dixon data. A round is one lab visit: run, bring results back, get the next suggestions (the 5 starting runs count as round 1).</p>
<table class="data"><tr><th>Mode</th><th>Median runs used</th><th>Median rounds</th><th>Within 12 runs</th><th>Within {budget} runs</th></tr>{rows}</table>
{BATCH_VERDICT}</section>"""


# ---- narrative (written after reading the results) ----
BATCH_VERDICT = ("<p><b>Reading:</b> batches of 3 cost about 3 more runs but save about one lab round. "
                 "So: one run per round when runs or sample are costly; a batch of 3 when lab days are the bottleneck "
                 "(overnight queues). Keep it the scientist's choice, as on screen 6.</p>")
HEADLINE = "v1 finds a passing HPLC method on real lab data, every time, within the run budget."
HERO = [("100 %", "of repeats found a good run within the run budget, on both real data sets, with every start type (random picking: 79–95 %)"),
        ("3 runs", "median extra runs v1 needed on the HPLC separation data once the starting runs missed (random picking: about 6)"),
        ("4", "real problems the real data exposed, all fixed, plus one default changed on evidence")]
NEW = [
    "<b>Run sheet download</b> (<code>GET /runsheet</code>): an Excel file with the settings filled in and empty result columns, the scientist's results template.",
    "<b>Results upload from the sheet</b> (<code>POST /results/file</code>, Excel or CSV): empty rows are reported as still waiting; runs done at different settings than planned are listed and the actual settings are used.",
    "<b>Accept / edit / skip</b> each suggestion, and <b>add your own run</b>; edit and skip need a reason, edited settings must be allowed (ranges, steps, blocked rules). Every decision lands in the history.",
    "<b>Confirm the best run</b> (<code>POST /confirm</code>): 1–3 repeats of the best measured run, then a verdict, confirmed or not; the experiment finishes only on a confirmed, measured best (the interviews' “is it actual or predicted?”).",
    "<b>Which inputs matter</b>: share of each input per output, returned once there are 2 × inputs + 1 runs, labelled “early estimate”.",
    "<b>Must-pass filter off by default</b>, decided on real data (see the model tweaks below).",
    "<b>Real-data replays</b> (<code>backend/replay.py</code>) on two public data sets, with random / LHS / FFF starts and model tweaks.",
]
BUGS = [
    "A run exactly at a must-pass limit (e.g. exactly 7 peaks) scored 0 although it passes, so on Dixon every run scored 0 and the model had nothing to learn from.",
    "When every untried setting looked likely to fail a limit, the filter plus “never repeat a run” left nothing to suggest and v1 crashed. It now drops the filter for that round.",
    "An experiment with a single goal crashed (BayBE's combined score needs 2+ outputs). It now uses that output's own score.",
    "Also: v1 could re-suggest a setting already run. It now never does (repeats belong to the confirm step).",
]
VARIANT_VERDICT = ("<p><b>Kept:</b> qLogEI and one model per output (qUCB and the single model were clearly worse; qLogNEI made no difference). "
                   "<b>Changed:</b> the must-pass filter is now off by default. It was never better and cost runs in 6 of 30 repeats; "
                   "a failing run already scores 0, so the model steers away from likely failures by itself. "
                   "Every suggestion still shows its chance to pass, and the filter stays as a setting for a hard safety cut (e.g. pressure). "
                   "One data set only, so this is a lean, not a law.</p>")
CAVEATS = [
    "Starting designs: FFF beat LHS on Dixon, LHS beat FFF on Olympus. Dixon's pool is crowded near the best (it favours whatever lands there); Olympus is the fairer pool, and it backs the decided rule (LHS when all inputs are continuous). The model matters more than the starting design.",
    "Pool replays only let v1 pick among runs someone really did. Dixon's 40 runs were mostly chosen near the best by Dixon's own optimizer, which makes random picking unusually strong there.",
    "Olympus is a robotic sample-handling task with 6 inputs (v1's limit is 3), not a separation, so it tests the engine, not the chemistry.",
    "Neither data set is DRL's. The real check is still 1–2 internal API cases replayed the same way (ask the scientist for the self-optimizing cases).",
]
NEXT = [
    "Get 1–2 real DRL method-development cases and replay them with <code>backend/replay.py</code> (only a CSV is needed).",
    "Confirm with the backend developer: AAP stack, login, Postgres, where the engine runs (S5).",
    "Wire the AAP screens to the API (screens 4–7 map to design / runsheet / results / train).",
]


def build():
    arch = """AAP frontend (Bayesian card, screens 0–7)
        │  REST / JSON
        ▼
backend/api.py ─ FastAPI + Pydantic checks
  experiments · design · runsheet · results(/file) · train · planned/{no} · runs · confirm · history
        │
        ▼
backend/optimizer.py ─ grid + blocked rules · LHS / FFF · goals → score
                       must-pass filter · importance · best run · stop rule
        │
        ▼
BayBE 0.15 → BoTorch / GPyTorch / PyTorch (one Gaussian process per output)
        │
        ▼
SQLite (setup + model state + history per experiment) → Postgres later"""
    kinds = [("random", "v1, random starts"), ("lhs", "v1, LHS starts"), ("fff", "v1, FFF starts")]
    dixon = dataset_section("dixon", "Real data 1 · Dixon et al. 2024, HPLC separation",
                            "40 real runs from a Leeds/Pfizer study (3 inputs: start %B, isocratic hold, gradient time). "
                            "Good = the paper's own goal: all 7 peaks, critical-pair Rs ≥ 2, last peak ≤ 6 min (4 of 40 runs). "
                            "v1 may only pick runs that were really done; picking one reads its real result. 30 repeats per line.", kinds)
    olympus = dataset_section("olympus", "Real data 2 · Olympus HPLC (Häse, Aspuru-Guzik et al.)",
                              "1,386 real runs of a robotic HPLC sampling system (6 inputs), maximise peak area; settings measured more than once "
                              "are averaged, leaving 1,007 distinct settings. Good = top 5 % peak area. 20 repeats per line. "
                              "This is the fairer test of starting designs: a large, spread-out pool.", kinds)
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)  # noqa: E731
    hero = "".join(f'<div class="stat"><b>{v}</b><span>{html.escape(t)}</span></div>' for v, t in HERO)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>v1 overnight report · Bayesian Method Optimization</title><style>{CSS}</style></head><body>
{SIGNATURE}
<main class="viz-root">
<header><p class="eyebrow">Bayesian Method Optimization · v1 backend · overnight report</p>
<h1>{html.escape(HEADLINE)}</h1><div class="hero">{hero}</div></header>
<section><h2>Built overnight</h2><ul>{li(NEW)}</ul></section>
{dixon}{olympus}{variants_section()}{batch_section()}
<section><h2>Bugs the real data caught</h2><ul>{li(BUGS)}</ul></section>
<section><h2>Architecture and stack</h2><pre>{html.escape(arch)}</pre>
<p>Python 3.13 · FastAPI 0.138 + Pydantic 2 · BayBE 0.15.0 (Apache-2.0) · BoTorch 0.18 / PyTorch 2.12 CPU (MIT/BSD) ·
NumPy, pandas, SciPy, scikit-learn, openpyxl · SQLite → Postgres. No GPU; one round takes about 10 s.
Run it: <code>uvicorn api:app --app-dir backend --reload</code>, then open <code>http://127.0.0.1:8000/docs</code>.</p></section>
<section><h2>How far to trust this</h2><ul>{li(CAVEATS)}</ul></section>
<section><h2>Next</h2><ol>{li(NEXT)}</ol></section>
</main><script>{JS}</script></body></html>"""
    page = page.replace('<table class="data">', '<div class="scroll"><table class="data">').replace("</table>", "</table></div>")
    out = os.path.join(RES, "report.html")
    open(out, "w", encoding="utf-8").write(page)
    return out


CSS = """
.viz-root{--surface-1:#fcfcfb;--surface-2:#f3f2ef;--text-primary:#0b0b0b;--text-secondary:#52514e;--muted:#8a8985;--line:#e4e2dd;
 color-scheme:light;background:var(--surface-1);color:var(--text-primary)}
@media (prefers-color-scheme:dark){.viz-root{color-scheme:dark;--surface-1:#1a1a19;--surface-2:#242422;--text-primary:#f0efec;--text-secondary:#c3c2b7;--muted:#8f8e88;--line:#383835}}
html,body{margin:0;background:#fcfcfb}@media (prefers-color-scheme:dark){html,body{background:#1a1a19}}
main{max-width:860px;margin:0 auto;padding:40px 24px 80px;font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
h1{font-size:30px;line-height:1.2;margin:6px 0 22px;letter-spacing:-.01em}h2{font-size:20px;margin:42px 0 10px}
.eyebrow{color:var(--text-secondary);font-size:13px;letter-spacing:.04em;text-transform:uppercase;margin:0}
.hero{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.stat{background:var(--surface-2);border-radius:10px;padding:16px}
.stat b{display:block;font-size:30px}.stat span{color:var(--text-secondary);font-size:14px}
p,li{color:var(--text-primary)}.muted{color:var(--muted)}code{font-size:.9em;background:var(--surface-2);padding:1px 5px;border-radius:4px}
pre{background:var(--surface-2);padding:14px;border-radius:8px;overflow:auto;font-size:13px;line-height:1.4}
table.data{border-collapse:collapse;width:100%;font-size:14px;margin-top:10px;font-variant-numeric:tabular-nums}
table.data th,table.data td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line)}table.data th{color:var(--text-secondary);font-weight:600}
.chart{margin:16px 0 0}.chart figcaption{display:flex;flex-direction:column}.chart figcaption span{color:var(--text-secondary);font-size:14px}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin:8px 0;font-size:14px;color:var(--text-secondary)}
.key i{display:inline-block;width:14px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
.plot{position:relative}svg{width:100%;height:auto;display:block}.grid{stroke:var(--line);stroke-width:1}
.tick{fill:var(--muted);font-size:11px}.cross{stroke:var(--muted);stroke-width:1}
.tip{position:absolute;pointer-events:none;background:var(--surface-1);border:1px solid var(--line);border-radius:8px;padding:8px 10px;font-size:13px;box-shadow:0 4px 14px rgba(0,0,0,.12);white-space:nowrap}
.tip i{display:inline-block;width:10px;height:3px;margin-right:6px;vertical-align:middle;border-radius:2px}
.scroll{overflow-x:auto}@media (max-width:640px){.hero{grid-template-columns:1fr}main{padding:24px 14px 60px}}
"""

JS = """
document.querySelectorAll('.chart').forEach(fig=>{
  const d=JSON.parse(fig.dataset.chart),svg=fig.querySelector('svg'),hit=fig.querySelector('.hit'),tip=fig.querySelector('.tip'),cross=fig.querySelector('.cross');
  const l=+hit.dataset.l,w=+hit.dataset.w;
  const show=e=>{const pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;const p=pt.matrixTransform(svg.getScreenCTM().inverse());
    const k=Math.min(d.budget,Math.max(1,Math.round((p.x-l)/w*(d.budget-1))+1)),x=l+(k-1)/(d.budget-1)*w;
    cross.setAttribute('x1',x);cross.setAttribute('x2',x);
    tip.innerHTML='<b>within '+k+' runs</b><br>'+d.series.map(s=>'<i style="background:'+s[1]+'"></i>'+s[0]+': '+s[2][k-1]+'%').join('<br>');
    tip.hidden=false;const r=fig.querySelector('.plot').getBoundingClientRect();let left=e.clientX-r.left+14;if(left+tip.offsetWidth>r.width)left=e.clientX-r.left-tip.offsetWidth-14;
    tip.style.left=left+'px';tip.style.top=(e.clientY-r.top-10)+'px';};
  hit.addEventListener('mousemove',show);hit.addEventListener('mouseleave',()=>{tip.hidden=true;cross.setAttribute('x1',-10);cross.setAttribute('x2',-10);});
});
"""

if __name__ == "__main__":
    print(build())
