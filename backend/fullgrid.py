"""Full-grid blind test of v1: a results database holds the outcome of EVERY allowed combination of
inputs; v1 sees only the list of allowed settings (no results), picks runs one at a time, and each pick
is answered by looking that setting up in the database (the "lab"). Because every combination is known,
we know exactly how many good settings exist and where the true best is.

made by Akshay Agrawal, intern at DRL

The database is computed with the standard gradient reversed-phase HPLC retention model
(linear solvent strength, Snyder): log k = log kw - S*phi, closed-form retention under
initial hold + linear gradient to 95 % + hold, dwell time, peak width from plate count,
resolution between neighbouring peaks. Temperature (van't Hoff-like shift per compound),
pH (acids/bases with pKa: ionised form less retained) and column (second column changes
selectivity) add inputs 4, 5 and 6. Each test sample is a drug + impurities mix with
randomly drawn, realistic compound parameters; each stored result carries fixed lab noise.

Inputs (practical steps): organic start 5-60 % step 5, hold 0-10 min step 1, gradient time 1-10 min
step 1 [3 inputs, 1,320 settings]; + temperature 25-55 C step 5 [4: 9,240]; + pH 2.5-7.0 step 0.5
[5: 92,400]; + column A/B [6: 184,800]. Fixed: pH 3.0, 30 C, column A when not an input.
Good run = all peaks found, critical Rs >= 2.0 (usual pharma target), last peak <= 10 min.
Near-best run = v1 score >= 95 % of the best score in the database.

GOALS=spec (env): Rs >= 2 as a must-pass and run time as the goal, i.e. the good-run rule as stated; default
"tradeoff" (Rs and run time traded off, H/M). START=lhs3|fff5|half4|half5 (env) tests another starting design.
Results: fullgrid/results[_GOALS][_START].txt.
GRID=real (env): real compounds (Liege 2022, CC BY 4.0): retention per buffer fitted from 2 measured runs, 3-4 inputs.
GRID=lab (env): DRL's own measured 64-run grid: `labsheet` prints the run sheet, `labload <xlsx> <peaks>` loads it.
Run: python -I backend/fullgrid.py build                   # writes fullgrid/truth.db
     python -I backend/fullgrid.py run <inputs> <sample> <repeat> [budget]   # one blind run
"""

import os
import sqlite3
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import optimizer as opt  # noqa: E402
from replay import start_runs  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fullgrid")
DB = os.path.join(ROOT, "truth.db")
T0, TD, PLATES, PHI_END = 0.5, 0.3, 8000, 0.95  # dead time, dwell time (min), plate count, final organic
RS_GOOD, NOISE = 2.0, 0.003  # good-run Rs; retention noise (0.3 % rsd)
LAST_LO, LAST_GOOD, LAST_HI = 4, 10.0, 15  # last peak: ideal, good-run limit, worst (min)
N_SAMPLES = 6

INPUTS = [
    {"name": "organic_start_pct", "type": "continuous", "lo": 5, "hi": 60, "step": 5},
    {"name": "hold_min", "type": "continuous", "lo": 0, "hi": 10, "step": 1},
    {"name": "gradient_min", "type": "continuous", "lo": 1, "hi": 10, "step": 1},
    {"name": "temp_c", "type": "continuous", "lo": 25, "hi": 55, "step": 5},
    {"name": "ph", "type": "continuous", "lo": 2.5, "hi": 7.0, "step": 0.5},
    {"name": "column", "type": "categorical", "levels": ["A", "B"]},
]
FIXED = {"temp_c": 30.0, "ph": 3.0, "column": "A"}
SIZES = (3, 4, 5, 6)

GRID = os.environ.get("GRID", "model")  # model: invented compounds; real: real compounds (Liege 2022 data)
LIEGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "papers", "liege2022", "Summary.xlsx")
BUFFERS = ["pH 2.7", "pH 3.5", "pH 5.0", "pH 6.5", "pH 8.0"]  # the 5 measured buffers (file labels 2, 3.5, 5, 6.5, 8)
if GRID == "real":
    DB = os.path.join(ROOT, "real.db")
    T0, TD = 2.165, 3.0  # uracil t0 in the data; dwell 0.9 mL at 0.3 mL/min (ASSUMED: typical Alliance 2695)
    LAST_LO, LAST_GOOD, LAST_HI = 10, 30.0, 45
    INPUTS = [
        {"name": "organic_start_pct", "type": "continuous", "lo": 0, "hi": 40, "step": 5},
        {"name": "hold_min", "type": "continuous", "lo": 0, "hi": 10, "step": 1},
        {"name": "gradient_min", "type": "continuous", "lo": 10, "hi": 60, "step": 5},
        {"name": "buffer", "type": "categorical", "levels": BUFFERS},
    ]
    FIXED = {"buffer": "pH 2.7"}
    SIZES = (3, 4)

# DRL's own measured grid: 4 x 4 x 4 = 64 real runs of ONE sample. Set these to the method's real ranges before
# printing the sheet (`labsheet`), run every row, then `labload <filled.xlsx> <expected peaks>`; test with GRID=lab.
LAB_INPUTS = [
    {"name": "organic_start_pct", "type": "continuous", "lo": 5, "hi": 50, "step": 15},
    {"name": "hold_min", "type": "continuous", "lo": 0, "hi": 6, "step": 2},
    {"name": "gradient_min", "type": "continuous", "lo": 5, "hi": 20, "step": 5},
]
LAB_LAST = (8, 20.0, 30)  # last peak: ideal, good-run limit, worst (min)
LAB_SHEET = os.path.join(ROOT, "drl_grid_runsheet.xlsx")
if GRID == "lab":
    DB = os.path.join(ROOT, "lab.db")
    INPUTS, SIZES = LAB_INPUTS, (3,)
    LAST_LO, LAST_GOOD, LAST_HI = LAB_LAST


GOALS = os.environ.get("GOALS", "tradeoff")  # tradeoff: Rs and run time traded off; spec: Rs >= 2 is a must-pass
START = os.environ.get("START", "")  # starting design to test, e.g. lhs3, fff5, half4, half5; "" = the decided rule, 5 runs


def half_fraction(st, pool, repeat, n):
    """3 continuous inputs: 2^(3-1) corners (C = +-AB, alternating by repeat), plus the centre when n = 5."""
    inputs, sign = st["inputs"], 1 if repeat % 2 == 0 else -1
    lv = [opt._levels(i) for i in inputs]
    rows = [[l[0] if x < 0 else l[-1] for l, x in zip(lv, (a, b, sign * a * b))] for a in (-1, 1) for b in (-1, 1)]
    rows += [[l[len(l) // 2] for l in lv]] if n == 5 else []
    design = pd.DataFrame(rows, columns=[i["name"] for i in inputs])
    return [int(i) for i in pool.reset_index().merge(design)["index"]]


def setup(n_inputs, n_peaks):
    if GOALS == "spec":  # the good-run rule stated as the scientist would: limits as must-pass, run time as the goal
        return {
            "inputs": INPUTS[:n_inputs],
            "outputs": [
                {"name": "critical_resolution", "goal": "must_pass", "min": RS_GOOD},
                {"name": "last_peak_min", "goal": "min", "lo": LAST_LO, "hi": LAST_GOOD, "importance": "H"},
                {"name": "peaks_found", "goal": "must_pass", "min": n_peaks},
            ],
        }
    return {
        "inputs": INPUTS[:n_inputs],
        "outputs": [
            {"name": "critical_resolution", "goal": "max", "lo": 0.5, "hi": 2.0, "importance": "H"},
            {"name": "last_peak_min", "goal": "min", "lo": LAST_LO, "hi": LAST_HI, "importance": "M"},
            {"name": "peaks_found", "goal": "must_pass", "min": n_peaks},
        ],
    }


def sample(seed):
    """Drug + impurities: one main compound, impurities spread around it, some near-twins (hard pairs)."""
    rng = np.random.default_rng(1000 + seed)
    n = int(rng.integers(7, 11))
    logkw = np.r_[2.8, rng.uniform(1.6, 4.0, n - 1)]
    twins = rng.choice(np.arange(1, n), size=2, replace=False)
    logkw[twins] = logkw[(twins + 1) % n] + rng.normal(0, 0.08, 2)  # structurally close impurities
    s = 1.2 + 0.95 * logkw + rng.normal(0, 0.25, n)
    kind = rng.choice(["neutral", "acid", "base"], n, p=[0.3, 0.3, 0.4])
    return {
        "logkw": logkw, "S": s, "kind": kind,
        "pka": np.where(kind == "acid", rng.uniform(2.5, 6.0, n), rng.uniform(3.5, 8.0, n)),
        "drop": rng.uniform(0.8, 1.5, n),  # ionised form: log kw lower by this much
        "temp": rng.normal(0.010, 0.003, n),  # log kw change per degree C
        "colB_shift": rng.normal(0.1, 0.15, n), "colB_S": rng.normal(1.0, 0.03, n),
    }


def simulate(methods, mix, seed=0):
    """Results for every method row: peaks_found, critical_resolution, last_peak_min."""
    m = {k: methods[k].to_numpy()[:, None] if k in methods else None for k in [i["name"] for i in INPUTS]}
    temp = m["temp_c"] if m["temp_c"] is not None else FIXED["temp_c"]
    ph = m["ph"] if m["ph"] is not None else FIXED["ph"]
    col_b = (m["column"] == "B") if m["column"] is not None else False
    acid, base = mix["kind"] == "acid", mix["kind"] == "base"
    ionised = np.where(acid, 1 / (1 + 10 ** (mix["pka"] - ph)), np.where(base, 1 / (1 + 10 ** (ph - mix["pka"])), 0.0))
    kw = 10 ** mix["logkw"] * (1 - ionised) + 10 ** (mix["logkw"] - mix["drop"]) * ionised
    logkw = np.log10(kw) - mix["temp"] * (temp - 30) + np.where(col_b, mix["colB_shift"], 0.0)
    s = mix["S"] * np.where(col_b, mix["colB_S"], 1.0)
    phi0, hold, tg = m["organic_start_pct"] / 100, m["hold_min"], m["gradient_min"]
    tau, k_elute = elute(logkw, s, phi0, hold, tg, T0, TD)
    return chromatogram(tau, k_elute, T0, seed)


def real_fits():
    """Real compounds: log kw and S per buffer, fitted exactly from each compound's two measured gradient runs
    (20 and 60 min, 0-95 % MeOH), the standard two-run scouting fit. Kept: compounds that fit cleanly at all
    5 buffers and are retained past the dwell (otherwise S cannot be known). Cached in fullgrid/real_fits.csv."""
    cache = os.path.join(ROOT, "real_fits.csv")
    if os.path.exists(cache):
        return pd.read_csv(cache)
    from scipy.optimize import least_squares
    d = pd.read_excel(LIEGE)
    d = d[d["compound"] != "uracil"]
    w = d.groupby(["compound", "pH_target", "gradient_time"])["retention_time_corrected"].mean().unstack().dropna()
    rows = []
    for (c, ph), r in w.iterrows():
        obs = np.array([r[20], r[60]])

        def err(p):
            return np.array([elute(p[0], p[1], 0.0, 0.0, tg, T0, TD)[0] for tg in (20, 60)]).ravel() + T0 - obs

        fit = min((least_squares(err, g, bounds=([-1, 0.5], [9, 15])) for g in [(1, 2), (2, 3), (3, 4), (4, 5), (5, 7)]),
                  key=lambda x: x.cost)
        rows.append({"compound": c, "buffer": BUFFERS[sorted(w.index.levels[1]).index(ph)], "tr20": r[20], "tr60": r[60],
                     "logkw": fit.x[0], "S": fit.x[1], "max_err_min": np.abs(fit.fun).max()})
    f = pd.DataFrame(rows)
    f["clean"] = (f["max_err_min"] < 0.05) & (f["tr20"] > T0 + TD + 0.3)
    keep = f.groupby("compound")["clean"].transform("all") & (f.groupby("compound")["clean"].transform("size") == 5)
    f = f[keep].sort_values(["compound", "buffer"]).reset_index(drop=True)
    os.makedirs(ROOT, exist_ok=True)
    f.to_csv(cache, index=False)
    return f


def real_sample(seed, n=8):
    """n real compounds picked at random from the cleanly fitted ones; arrays are (buffer x compound)."""
    f = real_fits()
    names = sorted(np.random.default_rng(2000 + seed).choice(f["compound"].unique(), n, replace=False))
    sub = f[f["compound"].isin(names)]
    return {"names": names,
            "logkw": sub.pivot(index="buffer", columns="compound", values="logkw").loc[BUFFERS, names].to_numpy(),
            "S": sub.pivot(index="buffer", columns="compound", values="S").loc[BUFFERS, names].to_numpy()}


def simulate_real(methods, mix, seed=0):
    b = methods["buffer"].map(BUFFERS.index).to_numpy() if "buffer" in methods else np.full(len(methods), BUFFERS.index(FIXED["buffer"]))
    col = lambda k: methods[k].to_numpy()[:, None]  # noqa: E731
    tau, k_elute = elute(mix["logkw"][b], mix["S"][b], col("organic_start_pct") / 100, col("hold_min"), col("gradient_min"), T0, TD)
    return chromatogram(tau, k_elute, T0, seed)


def elute(logkw, s, phi0, hold, tg, t0, td):
    """Closed-form LSS retention under hold at phi0, linear gradient to 95 % in tg, then hold.
    Returns time spent retained (tR - t0) and k at elution. Arrays broadcast (methods x compounds)."""
    ta = td + hold  # gradient reaches the column inlet after hold + dwell
    k0 = 10 ** (logkw - s * phi0)
    done_iso = ta / (t0 * k0)  # fraction of the column crossed before the gradient arrives
    slope = (PHI_END - phi0) / tg
    a = s * np.log(10)
    rest = 1 - done_iso
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        phi_star = np.log10(10 ** (s * phi0) + rest * t0 * 10 ** logkw * a * slope) / s
        t_grad = ta + (phi_star - phi0) / slope
        rest2 = rest - (10 ** (s * PHI_END) - 10 ** (s * phi0)) / (t0 * 10 ** logkw * a * slope)
    k_end = 10 ** (logkw - s * PHI_END)
    t_end = ta + tg + rest2 * t0 * k_end
    iso, in_grad = done_iso >= 1, phi_star <= PHI_END
    tau = np.where(iso, t0 * k0, np.where(in_grad, t_grad, t_end))
    k_elute = np.where(iso, k0, np.where(in_grad, 10 ** (logkw - s * np.minimum(phi_star, PHI_END)), k_end))
    return tau, k_elute


def chromatogram(tau, k_elute, t0, seed):
    """Peaks -> what the lab reports: peaks_found, critical_resolution, last_peak_min (with fixed lab noise)."""
    rng = np.random.default_rng(seed)
    tr = (tau + t0) * (1 + rng.normal(0, NOISE, tau.shape))  # fixed lab noise per stored result
    sigma = t0 * (1 + k_elute) / np.sqrt(PLATES) * (1 + rng.normal(0, 0.03, tau.shape))
    order = np.argsort(tr, axis=1)
    tr, sigma = np.take_along_axis(tr, order, 1), np.take_along_axis(sigma, order, 1)
    rs = (tr[:, 1:] - tr[:, :-1]) / (2 * (sigma[:, 1:] + sigma[:, :-1]))
    visible = tr > 1.2 * t0  # peaks inside the solvent front are lost
    separate = np.c_[np.ones(len(tr), bool), rs >= 0.5]  # a peak merged into its neighbour is not counted
    return pd.DataFrame({
        "peaks_found": (visible & separate).sum(1),
        "critical_resolution": rs.min(1).round(3),
        "last_peak_min": tr[:, -1].round(3),
    })


def table(n_inputs, k):
    return f"s{k}_in{n_inputs}"


def good_mask(df, n_peaks):
    return ((df["peaks_found"] == n_peaks) & (df["critical_resolution"] >= RS_GOOD) & (df["last_peak_min"] <= LAST_GOOD)).to_numpy()


def build():
    os.makedirs(ROOT, exist_ok=True)
    con = sqlite3.connect(DB)
    kept, seed = [], 0
    make, sim = (real_sample, simulate_real) if GRID == "real" else (sample, simulate)
    while len(kept) < N_SAMPLES:  # keep samples that are neither impossible nor easy with 3 inputs
        mix = make(seed)
        n = mix["logkw"].shape[-1]
        grid = opt.candidates(setup(3, n))
        g = good_mask(sim(grid, mix, seed), n).mean()
        if 0.002 <= g <= 0.08:
            kept.append(seed)
        seed += 1
    rows = []
    for k, sd in enumerate(kept):
        mix = make(sd)
        n = mix["logkw"].shape[-1]
        for n_in in SIZES:
            st = setup(n_in, n)
            grid = opt.candidates(st)
            res = pd.concat([grid, sim(grid, mix, sd * 10 + n_in)], axis=1)
            res.to_sql(table(n_in, k), con, if_exists="replace", index=False)
            score = opt.make_campaign(st, cands=grid).objective.transform(res, allow_extra=True).iloc[:, 0]
            rows.append({"sample": k, "mix_seed": sd, "compounds": ", ".join(mix.get("names", [])), "peaks": n, "inputs": n_in, "settings": len(res),
                         "good": int(good_mask(res, n).sum()), "best_score": float(score.max()),
                         "near_best": int((score >= 0.95 * score.max()).sum())})
            print(rows[-1], flush=True)
    pd.DataFrame(rows).to_sql("summary", con, if_exists="replace", index=False)
    con.close()


def truth_scores(con, n_inputs, k, st):
    """v1's score for every setting in the database (used only to grade, never shown to v1)."""
    res = pd.read_sql(f"select * from {table(n_inputs, k)}", con)
    return opt.make_campaign(st, cands=opt.candidates(st)).objective.transform(res, allow_extra=True).iloc[:, 0].to_numpy()


def run(n_inputs, k, repeat, budget=30):
    """One blind run. Returns runs to the first good run and to the first near-best run (None = not within budget)."""
    con = sqlite3.connect(DB)
    info = pd.read_sql(f"select * from summary where sample={k} and inputs={n_inputs}", con).iloc[0]
    st = setup(n_inputs, int(info["peaks"]))
    names = [i["name"] for i in st["inputs"]]
    outs = [o["name"] for o in st["outputs"]]
    pool = opt.candidates(st)  # what v1 is allowed to know: the settings, never the results
    best_score = truth_scores(con, n_inputs, k, st).max()

    def lab(rows):  # run = look the setting up in the database
        got = [pd.read_sql(f"select * from {table(n_inputs, k)} where " + " and ".join(f"{c} = ?" for c in names), con,
                           params=[r[c] if isinstance(r[c], str) else float(r[c]) for c in names]) for r in rows]
        return pd.concat(got, ignore_index=True)

    campaign = opt.make_campaign(st, cands=pool)
    kind, n = (START[:-1], int(START[-1])) if START else (
        "lhs" if all(i["type"] == "continuous" for i in st["inputs"]) else "fff", 5)  # default: the decided rule
    picked = half_fraction(st, pool, repeat, n) if kind == "half" else start_runs(kind, st, pool, repeat, n)
    assert len(set(picked)) == n
    done = lab(pool.iloc[picked].to_dict("records"))
    campaign.add_measurements(done[names + outs])
    first_good = first_best = None
    while True:
        score = campaign.objective.transform(done, allow_extra=True).iloc[:, 0].to_numpy()
        g = good_mask(done, int(info["peaks"]))
        b = score >= 0.95 * best_score
        first_good = first_good or (int(np.argmax(g)) + 1 if g.any() else None)
        first_best = first_best or (int(np.argmax(b)) + 1 if b.any() else None)
        if (first_good and first_best) or len(done) >= budget:
            break
        nxt = opt.suggest(campaign, st, 1, seed=repeat, cands=pool)
        new = lab(nxt[names].to_dict("records"))
        campaign.add_measurements(new[names + outs])
        done = pd.concat([done, new], ignore_index=True)
    con.close()
    return first_good, first_best


RESULTS = os.path.join(ROOT, ("" if GRID == "model" else f"{GRID}_") + "results"
                       + "".join(f"_{x}" for x in (GOALS, START) if x and x != "tradeoff") + ".txt")


def summary(path=RESULTS, cuts=(8, 10, 12, 15, 20, 30)):
    """Chance of a good / near-best run within N runs, v1 vs random picking (exact, from the database counts)."""
    con = sqlite3.connect(DB)
    info = pd.read_sql("select * from summary", con).set_index(["inputs", "sample"])
    for (n_in, k), row in info.iterrows():  # near-best count under the goals being tested
        sc = truth_scores(con, n_in, k, setup(n_in, int(row["peaks"])))
        info.loc[(n_in, k), "near_best"] = int((sc >= 0.95 * sc.max()).sum())
    con.close()
    rows = [line.translate(str.maketrans("[],", "   ")).split() for line in open(path) if line.startswith("[")]  # "[3, 1, 0] 17 None"
    res = pd.DataFrame([[int(x) for x in r[:3]] + [float(x) if x != "None" else 99.0 for x in r[3:]] for r in rows],
                       columns=["inputs", "sample", "repeat", "good", "best"])

    def rand(n, count, total):  # chance random picking hits one of `count` in n draws without repeats
        return 1 - np.prod([(total - count - i) / (total - i) for i in range(n)])

    print(f"goals: {GOALS}")
    for n_in, grp in res.groupby("inputs"):
        print(f"\n{n_in} inputs: {len(grp)} blind runs, {info.loc[n_in, 'settings'].iloc[0]:,} settings, "
              f"good settings {100 * (info.loc[n_in, 'good'] / info.loc[n_in, 'settings']).mean():.1f} % on average")
        for col, cnt in (("good", "good"), ("best", "near_best")):
            v = grp[col]  # 99 = not found within the budget of 30
            r = [np.mean([rand(c, info.loc[(n_in, s), cnt], info.loc[(n_in, s), "settings"]) for s in grp["sample"]]) for c in cuts]
            print(f"  {col:4s} v1     median {np.median(v):g} | " + " | ".join(f"<={c}: {np.mean(v <= c):.0%}" for c in cuts))
            print(f"  {col:4s} random            | " + " | ".join(f"<={c}: {x:.0%}" for c, x in zip(cuts, r)))


def labsheet():
    """Run sheet for the real grid: every combination once, in random order (so drift is not mistaken for an effect)."""
    grid = opt.candidates({"inputs": LAB_INPUTS}).sample(frac=1, random_state=0).reset_index(drop=True)
    grid.insert(0, "run_order", range(1, len(grid) + 1))
    for c in ("peaks_found", "critical_resolution", "last_peak_min", "notes"):
        grid[c] = None
    os.makedirs(ROOT, exist_ok=True)
    grid.to_excel(LAB_SHEET, index=False)
    print(f"{len(grid)} runs -> {LAB_SHEET}")


def labload(path, n_peaks):
    """Filled sheet -> fullgrid/lab.db as sample 0 with 3 inputs, so `GRID=lab ... run 3 0 <repeat> 20` works."""
    names = [i["name"] for i in LAB_INPUTS]
    outs = ["peaks_found", "critical_resolution", "last_peak_min"]
    d = pd.read_excel(path)
    missing = d[d[outs].isna().any(axis=1)]
    if len(missing):
        raise SystemExit(f"{len(missing)} rows still have no results (run_order {missing['run_order'].tolist()[:10]}...)")
    want = opt.candidates({"inputs": LAB_INPUTS})
    if len(d) != len(want) or len(d.merge(want, on=names)) != len(want):
        raise SystemExit("the sheet's settings do not cover every grid combination exactly once")
    st = setup(3, n_peaks)
    score = opt.make_campaign(st, cands=want).objective.transform(d, allow_extra=True).iloc[:, 0]
    con = sqlite3.connect(DB)
    d[names + outs].to_sql(table(3, 0), con, if_exists="replace", index=False)
    pd.DataFrame([{"sample": 0, "mix_seed": -1, "compounds": "DRL sample", "peaks": n_peaks, "inputs": 3,
                   "settings": len(d), "good": int(good_mask(d, n_peaks).sum()), "best_score": float(score.max()),
                   "near_best": int((score >= 0.95 * score.max()).sum())}]).to_sql("summary", con, if_exists="replace", index=False)
    con.close()
    print(f"loaded {len(d)} runs; good runs: {int(good_mask(d, n_peaks).sum())}")


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build()
    elif sys.argv[1] == "labsheet":
        labsheet()
    elif sys.argv[1] == "labload":
        labload(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "summary":
        summary()
    else:
        import torch
        torch.set_num_threads(2)
        a = [int(x) for x in sys.argv[2:]]
        print(a, *run(*a), flush=True)
