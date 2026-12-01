"""Every v1 test in one page: replay-results/all-tests.html.   Run: python -I backend/alltests.py

made by Akshay Agrawal, intern at DRL

Reads replay-results/*.txt (pool replays on real lab data) and fullgrid/*results*.txt (blind full-grid tests).
Needs fullgrid/truth.db and fullgrid/real.db for the grid tests' counts (rebuild: see README.md).
"""

import html
import importlib
import os
import re

import numpy as np
import pandas as pd

import report as rp

ROOT = rp.ROOT
FG = os.path.join(ROOT, "fullgrid")
CUTS = (5, 8, 10, 12, 15, 20, 30)


def fg_module(grid, goals):  # fullgrid reads GRID / GOALS at import time
    os.environ["GRID"], os.environ["GOALS"], os.environ["START"] = grid, goals, ""
    import fullgrid
    return importlib.reload(fullgrid)


def grid_counts(grid, goals):
    """Per (inputs, sample): settings, good, near-best counts under these goals, peaks, compound names."""
    fg = fg_module(grid, goals)
    con = fg.sqlite3.connect(fg.DB)
    info = pd.read_sql("select * from summary", con)
    nb = []
    for _, r in info.iterrows():
        sc = fg.truth_scores(con, int(r["inputs"]), int(r["sample"]), fg.setup(int(r["inputs"]), int(r["peaks"])))
        nb.append(int((sc >= 0.95 * sc.max()).sum()))
    con.close()
    info["near_best"] = nb
    return info.set_index(["inputs", "sample"])


def grid_runs(name):
    rows = [ln.translate(str.maketrans("[],", "   ")).split() for ln in open(os.path.join(FG, name)) if ln.startswith("[")]
    return pd.DataFrame([[int(x) for x in r[:3]] + [None if x == "None" else int(x) for x in r[3:]] for r in rows],
                        columns=["inputs", "sample", "repeat", "good", "best"])


def rand_curve(counts, total, budget):  # exact chance random picking hits one of `counts` within k runs
    return [100 * (1 - np.prod([(total - counts - i) / (total - i) for i in range(k)])) for k in range(1, budget + 1)]


def within(runs, k):
    return 100 * np.mean([r is not None and r <= k for r in runs])


def median(runs, budget):
    m = np.median([r if r is not None else budget + 1 for r in runs])
    return f"{m:.0f}" if m <= budget else f"&gt;{budget}"


def cell(r, budget):
    return "<td class='miss'>–</td>" if r is None else (f"<td><b>{r}</b></td>" if r <= 8 else f"<td>{r}</td>")


# ---------- every test configuration, as summary rows ----------
SUMMARY = []  # (group, test, data, inputs, settings, good share, start, goals, repeats, budget, v1 runs, random curve)


def pool_tests():
    """Pool replays on real lab data: v1 may only pick runs that were really done."""
    out = []
    specs = [
        ("dixon_random", "A1", "Dixon: random starts", "random", "trade-off, must-pass peaks"),
        ("dixon_lhs", "A1", "Dixon: LHS starts", "LHS 5", "trade-off, must-pass peaks"),
        ("dixon_fff", "A1", "Dixon: FFF starts", "FFF 5", "trade-off, must-pass peaks"),
        ("olympus_random", "A2", "Olympus: random starts", "random", "max peak area"),
        ("olympus_lhs", "A2", "Olympus: LHS starts", "LHS 5", "max peak area"),
        ("olympus_fff", "A2", "Olympus: FFF starts", "FFF 5", "max peak area"),
        ("dixon_fff_f50", "A3", "Tweak: must-pass filter 50 % (old default)", "FFF 5", "trade-off"),
        ("dixon_fff_nei", "A3", "Tweak: qLogNEI", "FFF 5", "trade-off"),
        ("dixon_fff_ucb", "A3", "Tweak: qUCB (explores more)", "FFF 5", "trade-off"),
        ("dixon_fff_nofilter", "A3", "Tweak: filter off (new default)", "FFF 5", "trade-off"),
        ("dixon_fff_f20", "A3", "Tweak: must-pass filter 20 %", "FFF 5", "trade-off"),
        ("dixon_fff_single", "A3", "Tweak: one model on the combined score", "FFF 5", "trade-off"),
        ("dixon_fff_b3", "A4", "Batch of 3 runs per round", "FFF 5", "trade-off"),
    ]
    for f, grp, label, start, goals in specs:
        got = rp.read(f)
        if got is None:
            continue
        runs, budget, pool, good = got
        data, n_in = ("Dixon 2024 (real, 40 runs)", 3) if f.startswith("dixon") else ("Olympus HPLC (real, 1,007 settings)", 6)
        out.append({"group": grp, "test": label, "data": data, "inputs": n_in, "settings": pool, "good": 100 * good / pool,
                    "start": start, "goals": goals, "budget": budget, "runs": runs, "rand": rp.random_curve(pool, good, budget)})
    return out


def grid_tests():
    out, details = [], []
    plan = [  # (group, file, grid, goals, start label, test label)
        ("B1", "results.txt", "model", "tradeoff", None, "Simulated compounds, goals as a trade-off"),
        ("B2", "results_spec.txt", "model", "spec", None, "Simulated compounds, Rs ≥ 2 as a must-pass"),
        ("B3", "results_spec_fff5.txt", "model", "spec", "FFF 5", "Start design: FFF 5"),
        ("B3", "results_spec_half5.txt", "model", "spec", "4 corners + centre", "Start design: 4 corners + centre"),
        ("B3", "results_spec_half4.txt", "model", "spec", "4 corners", "Start design: 4 corners"),
        ("B3", "results_spec_lhs3.txt", "model", "spec", "LHS 3", "Start design: LHS 3"),
        ("C1", "real_results_spec.txt", "real", "spec", None, "Real compounds, Rs ≥ 2 as a must-pass"),
    ]
    counts = {}
    for grp, f, grid, goals, start, label in plan:
        if not os.path.exists(os.path.join(FG, f)):
            continue
        if (grid, goals) not in counts:
            counts[(grid, goals)] = grid_counts(grid, goals)
        info, res = counts[(grid, goals)], grid_runs(f)
        for n_in, g in res.groupby("inputs"):
            sub = info.loc[n_in]
            settings = int(sub["settings"].iloc[0])
            budget = 30
            rand = np.mean([rand_curve(int(sub.loc[s, "good"]), settings, budget) for s in g["sample"]], axis=0)
            rand_b = np.mean([rand_curve(int(sub.loc[s, "near_best"]), settings, budget) for s in g["sample"]], axis=0)
            st = start or ("LHS 5" if n_in < 6 and not (grid == "real" and n_in == 4) else "FFF 5")
            row = {"group": grp, "test": f"{label}, {n_in} inputs", "data": "Real compounds (Liège 2022)" if grid == "real" else "Simulated (invented compounds)",
                   "inputs": n_in, "settings": settings, "good": 100 * float((sub["good"] / sub["settings"]).mean()), "start": st,
                   "goals": "Rs ≥ 2 must-pass, min run time" if goals == "spec" else "max Rs (H) vs min run time (M)", "budget": budget,
                   "runs": [None if pd.isna(x) else int(x) for x in g.sort_values(["sample", "repeat"])["good"]],
                   "best": [None if pd.isna(x) else int(x) for x in g.sort_values(["sample", "repeat"])["best"]],
                   "rand": list(rand), "rand_best": list(rand_b)}
            out.append(row)
            details.append((row, g, sub))
    return out, details


# ---------- page ----------
GROUPS = {
    "A1": ("A1 · Real lab data: Dixon 2024 HPLC separation",
           "40 real runs (Leeds/Pfizer): 3 inputs (start %B, isocratic hold, gradient time), outputs critical Rs, last peak, peaks found. "
           "<b>Good</b> = the paper's goal: all 7 peaks, Rs ≥ 2, last peak ≤ 6 min (4 of the 40 runs). v1 may only pick runs that were really done. "
           "30 repeats, budget 20. Filter off (current default)."),
    "A2": ("A2 · Real lab data: Olympus robotic HPLC",
           "1,007 distinct real settings of a robotic HPLC sampling system (6 inputs, one output: peak area). <b>Good</b> = top 5 % peak area. "
           "20 repeats, budget 30. Not a separation: tests the engine, not the chemistry."),
    "A3": ("A3 · Model tweaks (Dixon, same 30 FFF starts each)",
           "Each tweak replays the same 30 starts, so every repeat is compared with itself. Budget 20. "
           "Kept: qLogEI + one model per output, must-pass filter off."),
    "A4": ("A4 · One run per round vs a batch of 3 (Dixon)",
           "Batch of 3: the count is runs used by the end of the round that found the good run (the lab runs the whole round)."),
    "B1": ("B1 · Full grid, simulated compounds, goals as a trade-off",
           "A database with the result of EVERY allowed setting (standard retention equations; 6 invented drug + impurity mixes). "
           "v1 sees only the allowed settings; each pick is looked up in the database. <b>Good</b> = all peaks, Rs ≥ 2, last peak ≤ 10 min. "
           "<b>Near-best</b> = score ≥ 95 % of the true best. 6 samples × 5 repeats, budget 30. Goals given to v1: maximise Rs (High) vs minimise run time (Medium). "
           "This let v1 trade Rs 1.8 for speed, so it often missed the Rs ≥ 2 rule."),
    "B2": ("B2 · Full grid, simulated compounds, Rs ≥ 2 stated as a must-pass",
           "Same databases as B1, goals stated as the scientist would: Rs ≥ 2 and all peaks as must-pass limits, run time as the goal."),
    "B3": ("B3 · Starting designs (simulated, 3 inputs, Rs ≥ 2 must-pass)",
           "Same 3-input database; only the starting design changes. Baseline = LHS 5 (B2, 3 inputs), the decided default, which is kept for now."),
    "C1": ("C1 · Full grid, REAL compounds (Liège 2022 data)",
           "46 real drug-like compounds with retention measured at 5 buffers × 2 gradients (CC BY 4.0). Each compound's behaviour is fitted from its "
           "two measured runs per buffer, then the full grid is computed. 6 mixes of 8 real compounds. <b>Good</b> = all 8 peaks, Rs ≥ 2, last peak ≤ 30 min. "
           "4th input = buffer (one of the 5 measured pH values), so FFF starts by the decided rule. Dwell volume 0.9 mL assumed."),
}

FINDINGS = [
    "<b>On real lab data v1 always got there:</b> a good run within the budget in 100 % of repeats on Dixon and Olympus, with every start type (random picking 79–95 %).",
    "<b>Model settings are settled by evidence:</b> qLogEI with one model per output; qUCB and the single combined model were clearly worse; the must-pass filter is off (it cost runs).",
    "<b>Batch of 3 per round</b> costs about 3 more runs and saves about 1 lab round: a scientist's choice.",
    "<b>How goals are entered matters:</b> stating Rs ≥ 2 as a must-pass (not as something to trade off) raised 3-input success within 30 runs from 77 % to 87 %.",
    "<b>Starting design is the weak spot for the first 8 runs (simulated, 3 inputs):</b> FFF 67 % and corners + centre 60 % vs LHS 20 %. LHS stays the default for now.",
    "<b>On real compounds, 3 inputs:</b> good run within 8 runs 53 %, within 12 runs 80 %, within 30 runs 100 % (random picking 22 / 31 / 56 %).",
    "<b>More inputs did not raise the run budget much:</b> with 4–6 inputs v1 reached a good run by run 8 in about 40–60 % of cases, though the settings grew up to 140×.",
    "<b>The 8-run target is met about half the time at best</b>; v1 reliably finds a passing method in about 12–20 runs.",
]


DATA_KIND = {  # is the data real?
    "A": "<b>Real</b>: every result measured in a lab",
    "B": "<b>Simulated</b>: invented compounds, results computed",
    "C": "<b>Semi-real</b>: real compounds and measured behaviour; results at untested settings computed",
}
PRACTICE = {  # were the experiments set up the way a normal HPLC scientist would?
    "A1": ("Partly", "Real separation runs, the paper's own goal (all peaks, Rs ≥ 2, short run). But v1 could only choose among 40 runs already made, mostly near the best."),
    "A2": ("No", "Real runs, but sample-injection settings scored on peak area: not method development."),
    "A3": ("Partly", "As A1."),
    "A4": ("Partly", "As A1."),
    "B1": ("No", "Goals entered as a trade-off (more Rs vs shorter run); a scientist states Rs ≥ 2 as a hard limit."),
    "B2": ("Mostly", "Practical ranges and steps, goals as a scientist states them (all peaks, Rs ≥ 2, then shortest run). Compounds invented."),
    "B3": ("Mostly", "As B2; only the starting design changes."),
    "C1": ("Mostly", "Real compounds, scientist-style goals, real buffers. Only the 5 measured buffers; dwell volume assumed."),
}
NOT_MODELLED = ("Not modelled in any test: peak identity tracking (which peak is which between runs), tailing and plate-count limits, "
                "back-pressure limits, replicate injections and system suitability, column re-equilibration time.")


def summary_table(rows):
    head = ("<tr><th>#</th><th>Test</th><th>Data</th><th>Real or simulated?</th><th>Done as an HPLC scientist would?</th>"
            "<th>Inputs</th><th>Settings</th><th>Good settings</th><th>Start</th>"
            "<th>Runs</th><th>Median</th><th>In starts</th><th>≤ 8</th><th>≤ 12</th><th>≤ 20</th><th>≤ budget</th>"
            "<th>Random ≤ 8</th><th>Random ≤ 12</th><th>Random ≤ budget</th></tr>")
    body = ""
    for r in rows:
        b, rr = r["budget"], r["rand"]
        verdict, why = PRACTICE[r["group"]]
        body += (f"<tr><td>{r['group']}</td><td>{html.escape(r['test'])}</td><td>{html.escape(r['data'])}</td>"
                 f"<td class='wide'>{DATA_KIND[r['group'][0]]}</td><td class='wide'><b>{verdict}</b>: {html.escape(why)}</td><td>{r['inputs']}</td>"
                 f"<td>{r['settings']:,}</td><td>{r['good']:.1f} %</td><td>{r['start']}</td><td>{len(r['runs'])}</td>"
                 f"<td>{median(r['runs'], b)}</td><td>{within(r['runs'], 5):.0f} %</td><td><b>{within(r['runs'], 8):.0f} %</b></td>"
                 f"<td>{within(r['runs'], 12):.0f} %</td><td>{within(r['runs'], 20):.0f} %</td><td>{within(r['runs'], b):.0f} % (≤{b})</td>"
                 f"<td>{rr[7]:.0f} %</td><td>{rr[11]:.0f} %</td><td>{rr[b - 1]:.0f} %</td></tr>")
    return f'<table class="data">{head}{body}</table>'


def cuts_table(rows, key="runs", rkey="rand"):
    head = "<tr><th>Test</th>" + "".join(f"<th>≤ {c}</th>" for c in CUTS) + "<th>Median</th></tr>"
    body = ""
    for r in rows:
        b = r["budget"]
        cs = [c for c in CUTS if c <= b]
        body += (f"<tr><td>v1 · {html.escape(r['test'])}</td>" + "".join(f"<td>{within(r[key], c):.0f} %</td>" for c in cs)
                 + "<td></td>" * (len(CUTS) - len(cs)) + f"<td>{median(r[key], b)}</td></tr>")
        body += (f"<tr class='rand'><td>random picking</td>" + "".join(f"<td>{r[rkey][c - 1]:.0f} %</td>" for c in cs)
                 + "<td></td>" * (len(CUTS) - len(cs)) + "<td></td></tr>")
    return f'<table class="data">{head}{body}</table>'


def pool_detail(rows):
    n = max(len(r["runs"]) for r in rows)
    head = "<tr><th>Test</th>" + "".join(f"<th>{i}</th>" for i in range(1, n + 1)) + "</tr>"
    body = "".join(f"<tr><td>{html.escape(r['test'])}</td>" + "".join(cell(x, r["budget"]) for x in r["runs"]) + "</tr>" for r in rows)
    return f'<p class="muted">Run number of the first good run in each repeat (repeat 1 … {n}). <b>Bold</b> = within 8 runs; – = not within the budget.</p><table class="data runs">{head}{body}</table>'


def grid_detail(row, g, sub):
    head = "<tr><th>Sample</th><th>Peaks</th><th>Good / near-best settings</th>" + "".join(f"<th>Repeat {i + 1}</th>" for i in range(5)) + "</tr>"
    body = ""
    for s, gs in g.groupby("sample"):
        name = sub.loc[s, "compounds"] if "compounds" in sub.columns and isinstance(sub.loc[s, "compounds"], str) and sub.loc[s, "compounds"] else f"mix {s + 1}"
        cells = ""
        for _, x in gs.sort_values("repeat").iterrows():
            gd = "–" if pd.isna(x["good"]) else (f"<b>{int(x['good'])}</b>" if x["good"] <= 8 else str(int(x["good"])))
            bs = "–" if pd.isna(x["best"]) else str(int(x["best"]))
            cells += f"<td>{gd} / {bs}</td>"
        body += (f"<tr><td>{html.escape(str(name))}</td><td>{int(sub.loc[s, 'peaks'])}</td>"
                 f"<td>{int(sub.loc[s, 'good']):,} / {int(sub.loc[s, 'near_best']):,} of {int(sub.loc[s, 'settings']):,}</td>{cells}</tr>")
    return (f"<details><summary>Every run: {html.escape(row['test'])}</summary>"
            f"<p class='muted'>Each cell: run number of the first good run / first near-best run. <b>Bold</b> = good within 8; – = not within 30.</p>"
            f'<table class="data runs">{head}{body}</table></details>')


def build():
    pools = pool_tests()
    grids, details = grid_tests()
    allrows = pools + grids
    sections = ""
    for grp, (title, intro) in GROUPS.items():
        rows = [r for r in allrows if r["group"] == grp]
        if not rows:
            continue
        body = f"<section><h2>{html.escape(title)}</h2><p>{intro}</p>"
        if grp in ("A1", "A2", "B3"):  # one shared random line
            series = [(r["test"].split(": ")[-1], rp.COLORS[i], rp.curve(r["runs"], r["budget"])) for i, r in enumerate(rows[:4])]
            if grp == "B3":
                base = next(r for r in grids if r["group"] == "B2" and r["inputs"] == 3)
                series = [("LHS 5 (default)", rp.COLORS[0], rp.curve(base["runs"], 30))] + [
                    (r["test"].split(": ")[-1].split(",")[0], rp.COLORS[i + 1], rp.curve(r["runs"], 30)) for i, r in enumerate(rows[:3])]
                rows = [base] + rows
            series.append(("Random picking (no model)", rp.GRAY, rows[0]["rand"]))
            body += rp.chart(grp.lower(), "Share of repeats with a good run within N runs", series, rows[0]["budget"], "higher and further left is better")
        elif grp in ("B1", "B2", "C1"):
            series = [(f"{r['inputs']} inputs", rp.COLORS[i], rp.curve(r["runs"], 30)) for i, r in enumerate(rows)]
            body += rp.chart(grp.lower(), "v1: share of runs with a good run within N runs", series, 30, "random picking differs per input count: see the table")
        body += "<h3>Chance of a good run within N runs</h3>" + cuts_table(rows)
        if grp.startswith(("B", "C")):
            body += "<h3>Chance of a near-best run within N runs</h3>" + cuts_table(rows, "best", "rand_best")
            for row, g, sub in details:
                if row["group"] == grp:
                    body += grid_detail(row, g, sub)
        else:
            body += "<h3>Every run</h3>" + pool_detail(rows)
        sections += body + "</section>"
    sections += ("<section><h2>D · DRL real grid (prepared, not run)</h2><p>Run sheet <code>fullgrid/drl_grid_runsheet.xlsx</code>: "
                 "4 × 4 × 4 = 64 real runs of one DRL sample, in random order. Set the real ranges in <code>LAB_INPUTS</code> first. "
                 "Load with <code>GRID=lab python -I backend/fullgrid.py labload &lt;filled.xlsx&gt; &lt;peaks&gt;</code>, then the same blind test. "
                 "This will be the only test where every result is really measured.</p></section>")
    li = "".join(f"<li>{x}</li>" for x in FINDINGS)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Every v1 test · Bayesian Method Optimization</title><style>{rp.CSS}{CSS}</style></head><body>
{rp.SIGNATURE}
<main class="viz-root">
<header><p class="eyebrow">Bayesian Method Optimization · v1 · every test so far</p>
<h1>{len(allrows)} test set-ups, {sum(len(r['runs']) for r in allrows):,} blind runs</h1>
<p>Run counts always include the 5 starting runs. <b>Good run</b> differs per data set (stated in each section). Random picking is exact, worked out from how many
good settings exist. A run counts as "found" only if the good run was among the runs actually made.</p></header>
<section><h2>What the testing shows</h2><ul>{li}</ul></section>
<section><h2>All tests at a glance</h2>{summary_table(allrows)}<p class="muted">{NOT_MODELLED}</p></section>
{sections}
<section><h2>How far to trust this</h2><ul>
<li>A: real lab results, but v1 could only pick runs that had been done; Dixon's 40 runs were mostly near the best already (random picking is unusually strong there).</li>
<li>B: every setting known, but the chemistry is invented and computed with textbook equations.</li>
<li>C: real compounds and real measured behaviour, computed between measured points; dwell volume assumed.</li>
<li>6 samples per grid test: treat percentages as roughly ± 15 %. Random picking is a weak opponent; an experienced scientist does better.</li>
</ul></section>
</main><script>{rp.JS}</script></body></html>"""
    page = page.replace('<table class="data', '<div class="scroll"><table class="data').replace("</table>", "</table></div>")
    out = os.path.join(rp.RES, "all-tests.html")
    open(out, "w", encoding="utf-8").write(page)
    return out


CSS = """
main{max-width:1100px}h3{font-size:16px;margin:22px 0 4px}
table.runs td,table.runs th{padding:5px 6px;text-align:center}table.runs td:first-child,table.runs th:first-child{text-align:left}
td.miss{color:var(--muted)}td.wide{min-width:220px}tr.rand td{color:var(--text-secondary)}
details{margin:12px 0}summary{cursor:pointer;color:var(--text-secondary);font-size:14px}
"""

if __name__ == "__main__":
    print(build())
